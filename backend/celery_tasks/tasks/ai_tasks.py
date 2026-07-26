"""
LifeLink India — AI Background Tasks
======================================
Celery tasks for async AI processing:
  - Document OCR and analysis
  - Fraud detection
  - Priority scoring
  - Campaign expiry
"""

import uuid
from celery_tasks.worker import celery_app
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)


@celery_app.task(
    name="celery_tasks.tasks.ai_tasks.process_patient_documents",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
)
def process_patient_documents(self, patient_id: str):
    """
    Full AI processing pipeline for a new patient case.
    Steps:
      1. OCR all uploaded documents
      2. LLM medical data extraction
      3. Fraud detection
      4. Priority scoring
      5. Generate AI summary
      6. Update patient status
    """
    import asyncio
    logger.info(f"🤖 Starting AI processing for patient {patient_id}")

    try:
        asyncio.run(_async_process_patient(patient_id))
        logger.info(f"✅ AI processing complete for patient {patient_id}")
    except Exception as exc:
        logger.error(f"❌ AI processing failed for patient {patient_id}: {exc}")
        raise self.retry(exc=exc)


async def _async_process_patient(patient_id: str):
    """Async implementation of the patient AI pipeline."""
    from app.core.database import AsyncSessionLocal
    from app.models.models import Patient, MedicalReport, AIReport, FraudReport
    from sqlalchemy import select

    async with AsyncSessionLocal() as db:
        # Get patient
        result = await db.execute(
            select(Patient).where(Patient.id == uuid.UUID(patient_id))
        )
        patient = result.scalar_one_or_none()
        if not patient:
            logger.error(f"Patient {patient_id} not found")
            return

        # Update status to processing
        patient.status = "under_ai_review"
        await db.flush()

        # Get reports
        reports_result = await db.execute(
            select(MedicalReport).where(MedicalReport.patient_id == patient.id)
        )
        reports = reports_result.scalars().all()

        # Step 1: OCR extraction
        from ai_services.llm.medical_analyzer import ocr_pipeline, image_preprocessor
        combined_text = ""
        for report in reports:
            processed_path = image_preprocessor.preprocess(report.file_path)
            ocr_text = ocr_pipeline.extract_text(processed_path)
            report.ocr_text = ocr_text
            combined_text += f"\n\n{ocr_text}"

        # Step 2: LLM Medical Analysis
        from ai_services.llm.medical_analyzer import medical_analyzer
        extraction = await medical_analyzer.analyze(
            ocr_text=combined_text,
            claimed_disease=patient.disease_name,
            claimed_hospital=patient.hospital_name or "",
            claimed_cost=float(patient.estimated_cost),
            patient_age=patient.age,
        )

        # Step 3: Priority Scoring
        from ai_services.llm.medical_analyzer import priority_engine
        priority = await priority_engine.score(
            age=patient.age,
            disease=patient.disease_name,
            treatment=patient.treatment_required,
            cost=float(patient.estimated_cost),
            deadline=str(patient.treatment_deadline) if patient.treatment_deadline else None,
            income=float(patient.family_income_annual) if patient.family_income_annual else None,
            diagnosis=extraction.get("diagnosis_summary", ""),
        )

        # Step 4: Fraud Detection
        from ai_services.fraud.fraud_detector import fraud_engine
        fraud_result = await fraud_engine.analyze(
            patient_id=patient_id,
            claimed_data={
                "disease_name": patient.disease_name,
                "hospital_name": patient.hospital_name,
                "treating_doctor": patient.treating_doctor,
                "estimated_cost": float(patient.estimated_cost),
                "state": patient.state,
            },
            extracted_data=extraction,
        )

        # Step 5: Save AI Report
        ai_report = AIReport(
            id=uuid.uuid4(),
            patient_id=patient.id,
            extracted_disease=extraction.get("disease_name"),
            extracted_hospital=extraction.get("hospital_name"),
            extracted_doctor=extraction.get("doctor_name"),
            extracted_treatment=extraction.get("treatment_plan"),
            extracted_cost=extraction.get("estimated_cost"),
            extracted_diagnosis=extraction.get("diagnosis_summary"),
            extracted_medicines=extraction.get("medicines", []),
            ai_summary=extraction.get("ai_patient_summary"),
            confidence_score=extraction.get("confidence_score"),
            suspicious_flags=extraction.get("suspicious_flags", []),
            priority_score=priority.get("priority_score"),
            priority_level=priority.get("priority_level"),
            priority_reasoning=priority.get("priority_reasoning"),
            survival_estimate=priority.get("survival_estimate"),
            treatment_urgency_days=priority.get("treatment_urgency_days"),
            recommended_hospitals=priority.get("recommended_hospitals", []),
            processing_time_ms=extraction.get("processing_time_ms"),
            status="completed",
        )
        db.add(ai_report)

        # Step 6: Save Fraud Report
        fraud_report = FraudReport(
            id=uuid.uuid4(),
            patient_id=patient.id,
            fraud_score=fraud_result.get("fraud_score", 0),
            risk_level=fraud_result.get("risk_level", "low_risk"),
            duplicate_report_detected=fraud_result.get("duplicate_report_detected", False),
            image_tampering_detected=fraud_result.get("image_tampering_detected", False),
            identity_mismatch=fraud_result.get("identity_mismatch", False),
            similar_cases=fraud_result.get("similar_cases", []),
            fraud_indicators=fraud_result.get("fraud_indicators", []),
        )
        db.add(fraud_report)

        # Step 7: Update patient priority and status
        patient.priority_level = priority.get("priority_level", "medium")
        patient.is_emergency = priority.get("is_emergency", False)
        patient.status = "hospital_review"

        await db.commit()
        logger.info(f"✅ AI pipeline complete — Patient {patient_id} moved to hospital_review")


@celery_app.task(name="celery_tasks.tasks.ai_tasks.expire_campaigns")
def expire_campaigns():
    """Mark expired campaigns and notify donors."""
    import asyncio
    asyncio.run(_expire_campaigns_async())


async def _expire_campaigns_async():
    from app.core.database import AsyncSessionLocal
    from app.models.models import Campaign
    from sqlalchemy import select, update
    from datetime import datetime, timezone

    async with AsyncSessionLocal() as db:
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(Campaign).where(
                Campaign.status == "active",
                Campaign.deadline < now,
            )
        )
        expired = result.scalars().all()
        for campaign in expired:
            campaign.status = "expired"

        await db.commit()
        logger.info(f"⏰ Expired {len(expired)} campaigns")
