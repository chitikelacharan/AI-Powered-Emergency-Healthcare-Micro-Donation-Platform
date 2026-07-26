"""
LifeLink India — AI Medical Report Verification Service
========================================================
Uses EasyOCR + OpenCV for document processing and
Google Gemini for intelligent medical data extraction.

Architecture:
  1. OCR Pipeline: EasyOCR extracts raw text from uploaded docs
  2. Pre-processing: OpenCV enhances image quality
  3. LLM Extraction: Gemini extracts structured medical data
  4. Confidence Scoring: Multi-factor verification score
  5. Summary Generation: Patient story for donors
"""

import time
import json
import base64
from pathlib import Path
from typing import Optional

import google.generativeai as genai
from loguru import logger

from app.core.config import settings


# ─── Configure Gemini ─────────────────────────────────────
genai.configure(api_key=settings.GOOGLE_API_KEY)


# ─── OCR Pipeline ─────────────────────────────────────────
class OCRPipeline:
    """Extracts text from medical documents using EasyOCR."""

    def __init__(self):
        self._reader = None

    @property
    def reader(self):
        """Lazy-load EasyOCR reader (heavy init)."""
        if self._reader is None:
            try:
                import easyocr
                self._reader = easyocr.Reader(["en", "hi"], gpu=False)
                logger.info("✅ EasyOCR initialized (en + hi)")
            except Exception as e:
                logger.warning(f"⚠️ EasyOCR unavailable: {e}. Using demo mode.")
                self._reader = None
        return self._reader

    def extract_text(self, image_path: str) -> str:
        """Extract text from an image or PDF page."""
        try:
            if self.reader:
                results = self.reader.readtext(image_path)
                text = "\n".join([result[1] for result in results])
                return text
            else:
                # Demo mode — return simulated OCR text
                return self._demo_ocr_text()
        except Exception as e:
            logger.error(f"OCR failed for {image_path}: {e}")
            return self._demo_ocr_text()

    def _demo_ocr_text(self) -> str:
        """Simulated OCR output for demo/testing."""
        return """
        AIIMS — All India Institute of Medical Sciences
        Patient Name: Demo Patient
        Date: 25/07/2026
        Diagnosis: Acute Lymphoblastic Leukemia (ALL)
        Treating Physician: Dr. Rajesh Kumar, MD (Oncology)
        Recommended Treatment: Chemotherapy + Bone Marrow Transplant
        Estimated Cost: ₹35,00,000
        Treatment Duration: 12-18 months
        Hospital Registration: AIIMS/2026/ONC/4521
        """


# ─── Image Pre-processor ──────────────────────────────────
class ImagePreprocessor:
    """Enhances document images for better OCR accuracy."""

    def preprocess(self, image_path: str) -> str:
        """Apply OpenCV enhancements and return processed image path."""
        try:
            import cv2
            import numpy as np

            img = cv2.imread(image_path)
            if img is None:
                return image_path

            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Denoise
            denoised = cv2.fastNlMeansDenoising(gray, h=10)

            # Adaptive thresholding for better text extraction
            thresh = cv2.adaptiveThreshold(
                denoised, 255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )

            # Deskew
            coords = np.column_stack(np.where(thresh > 0))
            if len(coords) > 0:
                angle = cv2.minAreaRect(coords)[-1]
                if angle < -45:
                    angle = 90 + angle
                (h, w) = thresh.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, angle, 1.0)
                thresh = cv2.warpAffine(thresh, M, (w, h))

            # Save processed image
            processed_path = image_path.replace(".", "_processed.")
            cv2.imwrite(processed_path, thresh)
            return processed_path

        except Exception as e:
            logger.warning(f"Image preprocessing failed: {e}")
            return image_path


# ─── Medical Report Analyzer ──────────────────────────────
class MedicalReportAnalyzer:
    """
    Core AI service for medical report analysis.
    Uses Gemini Pro to extract structured data from OCR text.
    """

    EXTRACTION_PROMPT = """
You are a senior medical AI analyst for LifeLink India, an emergency healthcare donation platform.

Analyze the following medical document text and extract structured information.

DOCUMENT TEXT:
{ocr_text}

PATIENT CLAIMED INFORMATION:
- Claimed Disease: {claimed_disease}
- Claimed Hospital: {claimed_hospital}
- Claimed Cost: ₹{claimed_cost}

TASK: Extract and analyze the following from the document text:

1. MEDICAL EXTRACTION:
   - disease_name: Primary disease/condition found
   - hospital_name: Hospital name from document
   - doctor_name: Treating doctor's name and qualification
   - treatment_plan: Specific treatments mentioned
   - estimated_cost: Cost mentioned in document (in INR)
   - diagnosis_summary: Key diagnosis details
   - medicines: List of medicines/drugs mentioned
   - test_results: Key test/lab results

2. VERIFICATION:
   - confidence_score: 0.0-1.0 (how authentic the document appears)
   - suspicious_flags: List any concerning factors:
     * Mismatch between claimed and document data
     * Missing hospital letterhead indicators
     * Unusual cost estimates
     * Inconsistent dates
     * Generic or template-looking content
   - verification_summary: Brief assessment

3. AI PATIENT SUMMARY (for donor-facing display):
   Write a compassionate 2-3 sentence summary suitable for showing to donors.
   Focus on: who the patient is, what they need, why it's urgent.
   Do NOT include personal identifiers.

Return ONLY valid JSON in this exact format:
{{
  "disease_name": "",
  "hospital_name": "",
  "doctor_name": "",
  "treatment_plan": "",
  "estimated_cost": 0,
  "diagnosis_summary": "",
  "medicines": [],
  "test_results": "",
  "confidence_score": 0.0,
  "suspicious_flags": [],
  "verification_summary": "",
  "ai_patient_summary": ""
}}
"""

    async def analyze(
        self,
        ocr_text: str,
        claimed_disease: str,
        claimed_hospital: str,
        claimed_cost: float,
        patient_age: int,
    ) -> dict:
        """Analyze OCR text and extract structured medical data."""
        start_time = time.time()

        try:
            model = genai.GenerativeModel(settings.GEMINI_MODEL)
            prompt = self.EXTRACTION_PROMPT.format(
                ocr_text=ocr_text[:3000],  # Limit context
                claimed_disease=claimed_disease,
                claimed_hospital=claimed_hospital,
                claimed_cost=claimed_cost,
            )

            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,  # Low temperature for factual extraction
                    max_output_tokens=2048,
                )
            )

            # Parse JSON response
            text = response.text.strip()
            # Remove markdown code blocks if present
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            text = text.strip()

            result = json.loads(text)
            result["processing_time_ms"] = int((time.time() - start_time) * 1000)
            return result

        except json.JSONDecodeError as e:
            logger.error(f"Gemini returned invalid JSON: {e}")
            return self._fallback_response(claimed_disease, claimed_hospital, claimed_cost)
        except Exception as e:
            logger.error(f"Medical analysis failed: {e}")
            return self._fallback_response(claimed_disease, claimed_hospital, claimed_cost)

    def _fallback_response(self, disease: str, hospital: str, cost: float) -> dict:
        """Return a safe fallback response when AI is unavailable."""
        return {
            "disease_name": disease,
            "hospital_name": hospital,
            "doctor_name": "Unable to extract",
            "treatment_plan": "Manual review required",
            "estimated_cost": cost,
            "diagnosis_summary": "AI analysis unavailable — manual review required",
            "medicines": [],
            "test_results": "",
            "confidence_score": 0.5,
            "suspicious_flags": ["AI analysis unavailable — manual verification needed"],
            "verification_summary": "Document requires manual review",
            "ai_patient_summary": f"Patient requires treatment for {disease} at an estimated cost of ₹{cost:,.0f}.",
            "processing_time_ms": 0,
        }


# ─── Priority Engine ──────────────────────────────────────
class EmergencyPriorityEngine:
    """
    Scores and categorizes medical urgency using multi-factor analysis.
    Considers: age, disease severity, treatment deadline, income, survival.
    """

    PRIORITY_PROMPT = """
You are an emergency medical triage AI for LifeLink India.

Analyze this patient case and determine emergency priority:

PATIENT DATA:
- Age: {age} years
- Disease: {disease}
- Treatment Required: {treatment}
- Estimated Cost: ₹{cost}
- Treatment Deadline: {deadline}
- Annual Family Income: ₹{income}
- AI Diagnosis: {diagnosis}

SCORING FACTORS:
1. Medical urgency (life-threatening? time-sensitive?)
2. Age vulnerability (children <12, elderly >65 get higher priority)
3. Treatment deadline (how many days?)
4. Financial burden (cost vs income ratio)
5. Disease severity (cancer, heart failure = higher; elective = lower)
6. Treatment availability (rare treatment = higher priority)

Return ONLY valid JSON:
{{
  "priority_score": 0.0-100.0,
  "priority_level": "critical|high|medium|low",
  "priority_reasoning": "2-3 sentence explanation",
  "survival_estimate": "e.g., 6 months without treatment",
  "treatment_urgency_days": 30,
  "recommended_hospitals": [
    {{"name": "AIIMS Delhi", "city": "Delhi", "specialization": "Oncology", "reason": "..."}}
  ],
  "is_emergency": true
}}
"""

    async def score(
        self,
        age: int,
        disease: str,
        treatment: str,
        cost: float,
        deadline: Optional[str],
        income: Optional[float],
        diagnosis: str,
    ) -> dict:
        """Score emergency priority for a patient case."""
        try:
            model = genai.GenerativeModel(settings.GEMINI_FLASH_MODEL)
            prompt = self.PRIORITY_PROMPT.format(
                age=age,
                disease=disease,
                treatment=treatment,
                cost=cost,
                deadline=deadline or "Not specified",
                income=f"{income:,.0f}" if income else "Below poverty line",
                diagnosis=diagnosis[:500] if diagnosis else "Not available",
            )

            response = model.generate_content(prompt)
            text = response.text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text.strip())

        except Exception as e:
            logger.error(f"Priority scoring failed: {e}")
            return self._fallback_priority(age, disease, cost)

    def _fallback_priority(self, age: int, disease: str, cost: float) -> dict:
        """Rule-based fallback priority scoring."""
        score = 50.0

        # Age factor
        if age < 5 or age > 70:
            score += 20
        elif age < 12 or age > 60:
            score += 10

        # Cost factor (higher cost = more critical usually)
        if cost > 2000000:
            score += 15
        elif cost > 500000:
            score += 8

        # Disease keywords
        critical_keywords = ["cancer", "leukemia", "heart failure", "transplant", "coma"]
        if any(k in disease.lower() for k in critical_keywords):
            score += 20

        score = min(score, 100.0)

        if score >= 80:
            level = "critical"
        elif score >= 60:
            level = "high"
        elif score >= 40:
            level = "medium"
        else:
            level = "low"

        return {
            "priority_score": score,
            "priority_level": level,
            "priority_reasoning": f"Priority assessed based on age ({age}), disease ({disease}), and cost (₹{cost:,.0f}).",
            "survival_estimate": "Unknown — requires medical assessment",
            "treatment_urgency_days": 30,
            "recommended_hospitals": [],
            "is_emergency": score >= 80,
        }


# ─── Module-level instances (singletons) ──────────────────
ocr_pipeline = OCRPipeline()
image_preprocessor = ImagePreprocessor()
medical_analyzer = MedicalReportAnalyzer()
priority_engine = EmergencyPriorityEngine()
