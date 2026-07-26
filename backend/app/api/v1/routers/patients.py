"""
LifeLink India — Patients API Router
=======================================
Patient case management: create, upload documents,
track AI processing, hospital review, and approval.
"""

import uuid
from typing import List
from pathlib import Path
import aiofiles

from fastapi import (
    APIRouter, Depends, HTTPException, UploadFile,
    File, Form, BackgroundTasks
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import get_current_user_payload, require_roles, UserRole
from app.core.config import settings
from app.models.models import Patient, MedicalReport, MedicalImage
from app.schemas.schemas import PatientCreateRequest, PatientResponse, PatientDetailResponse

router = APIRouter()

ALLOWED_REPORT_TYPES = {"application/pdf", "image/jpeg", "image/png", "image/webp"}


@router.post("", status_code=201, summary="Create new patient case")
async def create_patient_case(
    age: int = Form(...),
    gender: str = Form(...),
    address: str = Form(...),
    state: str = Form(...),
    district: str = Form(...),
    pincode: str = Form(...),
    disease_name: str = Form(...),
    treatment_required: str = Form(...),
    estimated_cost: float = Form(...),
    hospital_name: str = Form(None),
    treating_doctor: str = Form(None),
    family_income_annual: float = Form(None),
    blood_group: str = Form(None),
    payload: dict = Depends(require_roles(UserRole.PATIENT, UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new patient medical case.
    This is step 1 of the verification pipeline.
    After creation, patient must upload documents.
    """
    from decimal import Decimal

    # Check if patient already has a pending case
    existing = await db.execute(
        select(Patient).where(
            Patient.user_id == uuid.UUID(payload["sub"]),
            Patient.status.notin_(["rejected", "completed"]),
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=409,
            detail="You already have an active case. Wait for it to complete or be rejected."
        )

    patient = Patient(
        id=uuid.uuid4(),
        user_id=uuid.UUID(payload["sub"]),
        age=age,
        gender=gender,
        blood_group=blood_group,
        address=address,
        state=state,
        district=district,
        pincode=pincode,
        disease_name=disease_name,
        treatment_required=treatment_required,
        hospital_name=hospital_name,
        treating_doctor=treating_doctor,
        estimated_cost=Decimal(str(estimated_cost)),
        family_income_annual=Decimal(str(family_income_annual)) if family_income_annual else None,
        status="pending_upload",
    )
    db.add(patient)
    await db.flush()

    return {
        "patient_id": str(patient.id),
        "status": "pending_upload",
        "message": "Case created. Please upload your medical documents to proceed.",
        "next_step": "Upload medical reports, hospital documents, and income certificate.",
    }


@router.post("/{patient_id}/upload-report", summary="Upload medical document")
async def upload_medical_report(
    patient_id: uuid.UUID,
    report_type: str = Form(...),
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    payload: dict = Depends(require_roles(UserRole.PATIENT, UserRole.HOSPITAL, UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload a medical document (PDF, image).

    Report types:
    - diagnosis, lab_report, prescription, discharge_summary,
      hospital_estimate, income_certificate, id_proof, other
    """
    # Validate patient
    result = await db.execute(
        select(Patient).where(Patient.id == patient_id)
    )
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient case not found")

    # Validate file type
    if file.content_type not in ALLOWED_REPORT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: PDF, JPEG, PNG, WebP"
        )

    # Validate file size
    content = await file.read()
    if len(content) > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum: {settings.MAX_FILE_SIZE_MB}MB"
        )

    # Save file
    upload_dir = Path(settings.UPLOAD_DIR) / "reports" / str(patient_id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"{report_type}_{uuid.uuid4().hex[:8]}{Path(file.filename).suffix}"

    async with aiofiles.open(str(file_path), "wb") as f:
        await f.write(content)

    # Save report record
    report = MedicalReport(
        id=uuid.uuid4(),
        patient_id=patient_id,
        report_type=report_type,
        file_name=file.filename,
        file_path=str(file_path),
        file_size=len(content),
        mime_type=file.content_type,
        uploaded_by=uuid.UUID(payload["sub"]),
    )
    db.add(report)
    await db.flush()

    return {
        "report_id": str(report.id),
        "message": f"Document uploaded successfully: {file.filename}",
        "file_size": f"{len(content) / 1024:.1f} KB",
    }


@router.post("/{patient_id}/submit-for-review", summary="Submit case for AI review")
async def submit_for_review(
    patient_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    payload: dict = Depends(require_roles(UserRole.PATIENT, UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """
    Submit uploaded documents for AI verification pipeline.
    Triggers background AI processing (OCR + Gemini + Fraud Detection).
    """
    result = await db.execute(
        select(Patient).where(
            Patient.id == patient_id,
            Patient.user_id == uuid.UUID(payload["sub"]),
        )
    )
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient case not found")

    # Check minimum documents
    reports_result = await db.execute(
        select(MedicalReport).where(MedicalReport.patient_id == patient_id)
    )
    reports = reports_result.scalars().all()
    if len(reports) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least 2 documents before submitting (e.g., diagnosis + hospital estimate)"
        )

    patient.status = "under_ai_review"

    # Queue AI processing background task
    from celery_tasks.tasks.ai_tasks import process_patient_documents
    background_tasks.add_task(
        lambda: process_patient_documents.delay(str(patient_id))
    )

    return {
        "message": "Case submitted for AI verification. You will be notified once complete.",
        "status": "under_ai_review",
        "estimated_time": "5-15 minutes",
    }


@router.get("/my-case", summary="Get my patient case")
async def get_my_case(
    payload: dict = Depends(require_roles(UserRole.PATIENT, UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """Get the authenticated patient's case details with AI report."""
    from sqlalchemy.orm import selectinload

    result = await db.execute(
        select(Patient)
        .options(selectinload(Patient.ai_report), selectinload(Patient.medical_reports))
        .where(Patient.user_id == uuid.UUID(payload["sub"]))
        .order_by(Patient.created_at.desc())
        .limit(1)
    )
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="No case found. Please create one.")

    return PatientDetailResponse.model_validate(patient)


@router.get("/{patient_id}", summary="Get patient by ID (hospital/govt/admin only)")
async def get_patient_detail(
    patient_id: uuid.UUID,
    payload: dict = Depends(
        require_roles(UserRole.HOSPITAL, UserRole.GOVERNMENT, UserRole.ADMIN)
    ),
    db: AsyncSession = Depends(get_db),
):
    """Get full patient details for review (hospital, government, admin access)."""
    from sqlalchemy.orm import selectinload

    result = await db.execute(
        select(Patient)
        .options(
            selectinload(Patient.ai_report),
            selectinload(Patient.fraud_report),
            selectinload(Patient.medical_reports),
            selectinload(Patient.medical_images),
        )
        .where(Patient.id == patient_id)
    )
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    return PatientDetailResponse.model_validate(patient)


@router.get("", summary="List patients (hospital/govt/admin)")
async def list_patients(
    status: str = None,
    state: str = None,
    priority: str = None,
    page: int = 1,
    page_size: int = 20,
    payload: dict = Depends(
        require_roles(UserRole.HOSPITAL, UserRole.GOVERNMENT, UserRole.ADMIN)
    ),
    db: AsyncSession = Depends(get_db),
):
    """List all patients filtered by status, state, and priority."""
    from sqlalchemy import func

    query = select(Patient)
    if status:
        query = query.where(Patient.status == status)
    if state:
        query = query.where(Patient.state == state)
    if priority:
        query = query.where(Patient.priority_level == priority)

    total = await db.scalar(select(func.count()).select_from(query.subquery()))
    query = query.order_by(Patient.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    patients = result.scalars().all()

    return {
        "total": total,
        "page": page,
        "data": [PatientResponse.model_validate(p) for p in patients],
    }
