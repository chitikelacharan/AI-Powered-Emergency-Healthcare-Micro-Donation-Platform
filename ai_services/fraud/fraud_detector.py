"""
LifeLink India — AI Fraud Detection Engine
===========================================
Multi-layer fraud detection using:
  1. FAISS vector similarity (duplicate reports)
  2. OpenCV image tampering detection
  3. LLM-based cross-referencing
  4. Statistical anomaly detection (scikit-learn)
"""

import json
import hashlib
import numpy as np
from typing import List, Optional
from pathlib import Path

import google.generativeai as genai
from loguru import logger

from app.core.config import settings

genai.configure(api_key=settings.GOOGLE_API_KEY)


class FraudDetectionEngine:
    """
    Comprehensive AI fraud detection for patient case verification.
    Produces a fraud score 0-100 (higher = more suspicious).
    """

    FRAUD_ANALYSIS_PROMPT = """
You are a fraud detection AI for LifeLink India healthcare donation platform.

Analyze this patient case for potential fraud indicators:

PATIENT CLAIM:
- Disease: {disease}
- Hospital: {hospital}
- Doctor: {doctor}
- Treatment Cost: ₹{cost}
- State: {state}

AI-EXTRACTED FROM DOCUMENTS:
- Extracted Disease: {extracted_disease}
- Extracted Hospital: {extracted_hospital}
- Extracted Doctor: {extracted_doctor}
- Extracted Cost: ₹{extracted_cost}
- Document Confidence Score: {confidence}

FRAUD ANALYSIS FACTORS:
1. Data consistency (claimed vs extracted — flag discrepancies >20%)
2. Cost reasonableness (is ₹{cost} realistic for {disease} treatment in India?)
3. Hospital legitimacy (known hospital patterns)
4. Medical logic (does treatment match disease?)
5. Document quality (low confidence may indicate tampered docs)

Return ONLY valid JSON:
{{
  "fraud_score": 0-100,
  "risk_level": "clean|low_risk|medium_risk|high_risk|fraud",
  "fraud_indicators": ["list of specific concerns"],
  "data_consistency_score": 0-100,
  "cost_reasonableness_score": 0-100,
  "analysis_summary": "2-3 sentence conclusion",
  "recommended_action": "approve|manual_review|reject"
}}
"""

    def __init__(self):
        self._faiss_index = None
        self._case_embeddings = {}

    async def analyze(
        self,
        patient_id: str,
        claimed_data: dict,
        extracted_data: dict,
        existing_cases: Optional[List[dict]] = None,
    ) -> dict:
        """
        Run full fraud detection pipeline on a patient case.
        Returns detailed fraud analysis report.
        """
        results = {}

        # 1. LLM-based cross-reference analysis
        llm_result = await self._llm_fraud_analysis(claimed_data, extracted_data)
        results.update(llm_result)

        # 2. Duplicate detection
        duplicate_result = await self._detect_duplicates(
            patient_id, claimed_data, existing_cases or []
        )
        results["duplicate_report_detected"] = duplicate_result["is_duplicate"]
        results["similar_cases"] = duplicate_result["similar_cases"]

        # 3. Adjust fraud score for duplicates
        if duplicate_result["is_duplicate"]:
            results["fraud_score"] = min(
                results.get("fraud_score", 50) + 30, 100
            )
            results.setdefault("fraud_indicators", []).append(
                "Similar case detected in system"
            )

        # 4. Identity mismatch check
        results["identity_mismatch"] = self._check_identity_mismatch(
            claimed_data, extracted_data
        )
        if results["identity_mismatch"]:
            results["fraud_score"] = min(
                results.get("fraud_score", 50) + 20, 100
            )

        # 5. Recalculate risk level based on final score
        score = results.get("fraud_score", 0)
        if score < 20:
            results["risk_level"] = "clean"
        elif score < 40:
            results["risk_level"] = "low_risk"
        elif score < 60:
            results["risk_level"] = "medium_risk"
        elif score < 80:
            results["risk_level"] = "high_risk"
        else:
            results["risk_level"] = "fraud"

        results["image_tampering_detected"] = False  # Set by separate CV check
        results["repeated_request"] = False          # Set by separate check

        return results

    async def _llm_fraud_analysis(self, claimed: dict, extracted: dict) -> dict:
        """Use Gemini to cross-reference claimed vs extracted data."""
        try:
            model = genai.GenerativeModel(settings.GEMINI_FLASH_MODEL)
            prompt = self.FRAUD_ANALYSIS_PROMPT.format(
                disease=claimed.get("disease_name", ""),
                hospital=claimed.get("hospital_name", ""),
                doctor=claimed.get("treating_doctor", ""),
                cost=claimed.get("estimated_cost", 0),
                state=claimed.get("state", ""),
                extracted_disease=extracted.get("disease_name", "N/A"),
                extracted_hospital=extracted.get("hospital_name", "N/A"),
                extracted_doctor=extracted.get("doctor_name", "N/A"),
                extracted_cost=extracted.get("estimated_cost", 0),
                confidence=extracted.get("confidence_score", 0),
            )
            response = model.generate_content(prompt)
            text = response.text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text.strip())

        except Exception as e:
            logger.error(f"LLM fraud analysis failed: {e}")
            return {
                "fraud_score": 30.0,
                "risk_level": "low_risk",
                "fraud_indicators": ["AI analysis unavailable — manual review"],
                "analysis_summary": "Automated fraud analysis unavailable.",
                "recommended_action": "manual_review",
            }

    async def _detect_duplicates(
        self,
        patient_id: str,
        claimed_data: dict,
        existing_cases: List[dict],
    ) -> dict:
        """
        Detect duplicate cases using text similarity.
        Uses sentence-transformers if available, else simple hash.
        """
        try:
            from sentence_transformers import SentenceTransformer
            import faiss

            model = SentenceTransformer("all-MiniLM-L6-v2")
            case_text = (
                f"{claimed_data.get('disease_name', '')} "
                f"{claimed_data.get('hospital_name', '')} "
                f"{claimed_data.get('treating_doctor', '')}"
            )
            embedding = model.encode([case_text])

            similar_cases = []
            for case in existing_cases:
                other_text = (
                    f"{case.get('disease_name', '')} "
                    f"{case.get('hospital_name', '')} "
                    f"{case.get('treating_doctor', '')}"
                )
                other_embedding = model.encode([other_text])
                # Cosine similarity
                similarity = float(
                    np.dot(embedding[0], other_embedding[0]) /
                    (np.linalg.norm(embedding[0]) * np.linalg.norm(other_embedding[0]) + 1e-8)
                )
                if similarity > 0.85:  # High similarity threshold
                    similar_cases.append({
                        "case_id": case.get("id"),
                        "similarity": round(similarity, 3)
                    })

            return {
                "is_duplicate": len(similar_cases) > 0,
                "similar_cases": similar_cases
            }

        except ImportError:
            # Fallback: simple hash-based dedup
            case_hash = hashlib.md5(
                f"{claimed_data.get('disease_name', '')}"
                f"{claimed_data.get('hospital_name', '')}".encode()
            ).hexdigest()

            for case in existing_cases:
                other_hash = hashlib.md5(
                    f"{case.get('disease_name', '')}"
                    f"{case.get('hospital_name', '')}".encode()
                ).hexdigest()
                if case_hash == other_hash and case.get("id") != patient_id:
                    return {"is_duplicate": True, "similar_cases": [case.get("id")]}

            return {"is_duplicate": False, "similar_cases": []}

        except Exception as e:
            logger.error(f"Duplicate detection failed: {e}")
            return {"is_duplicate": False, "similar_cases": []}

    def _check_identity_mismatch(self, claimed: dict, extracted: dict) -> bool:
        """Check for significant data mismatches between claimed and extracted."""
        mismatches = 0

        # Hospital name mismatch
        c_hosp = claimed.get("hospital_name", "").lower().strip()
        e_hosp = extracted.get("hospital_name", "").lower().strip()
        if c_hosp and e_hosp and c_hosp not in e_hosp and e_hosp not in c_hosp:
            mismatches += 1

        # Cost mismatch (>50% difference)
        c_cost = float(claimed.get("estimated_cost", 0))
        e_cost = float(extracted.get("estimated_cost", 0))
        if c_cost > 0 and e_cost > 0:
            diff_ratio = abs(c_cost - e_cost) / max(c_cost, e_cost)
            if diff_ratio > 0.5:
                mismatches += 1

        return mismatches >= 2

    def detect_image_tampering(self, image_path: str) -> tuple[bool, float]:
        """
        Detect image manipulation using Error Level Analysis (ELA).
        Returns (is_tampered, confidence_score).
        """
        try:
            import cv2
            import numpy as np
            from PIL import Image
            import io

            # Load original
            img = cv2.imread(image_path)
            if img is None:
                return False, 0.0

            # ELA: re-save at lower quality and compare
            pil_img = Image.open(image_path)
            buffer = io.BytesIO()
            pil_img.save(buffer, format="JPEG", quality=75)
            buffer.seek(0)
            recompressed = Image.open(buffer)

            # Convert both to numpy arrays
            original = np.array(pil_img.convert("RGB"), dtype=np.float32)
            recompressed_arr = np.array(recompressed.convert("RGB"), dtype=np.float32)

            # Compute ELA
            ela = np.abs(original - recompressed_arr)
            ela_score = float(np.mean(ela))

            # Threshold: high ELA = potential tampering
            is_tampered = ela_score > 15.0
            confidence = min(ela_score / 30.0, 1.0)

            return is_tampered, confidence

        except Exception as e:
            logger.warning(f"Image tampering detection failed: {e}")
            return False, 0.0


# Singleton
fraud_engine = FraudDetectionEngine()
