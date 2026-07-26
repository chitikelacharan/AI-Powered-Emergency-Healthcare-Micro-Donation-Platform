"""
LifeLink India — Database Models (All 16 Tables)
=================================================
SQLAlchemy ORM models following Clean Architecture.
Each model has created_at, updated_at, and soft delete support.
"""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Boolean, Column, DateTime, Enum, ForeignKey,
    Integer, Numeric, String, Text, JSON, Float, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


# ─── Base Mixin ───────────────────────────────────────────
class TimestampMixin:
    """Adds created_at and updated_at to every model."""
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class SoftDeleteMixin:
    """Adds soft delete capability."""
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)


# ─── 1. Users Table ───────────────────────────────────────
class User(Base, TimestampMixin, SoftDeleteMixin):
    """Platform users — all roles share this table (discriminated by role)."""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=True, index=True)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(
        Enum("citizen", "patient", "hospital", "government", "admin", name="user_roles"),
        nullable=False,
        index=True,
    )
    is_active = Column(Boolean, default=True, nullable=False)
    is_email_verified = Column(Boolean, default=False, nullable=False)
    is_phone_verified = Column(Boolean, default=False, nullable=False)
    profile_image = Column(String(500), nullable=True)
    state = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    google_id = Column(String(255), nullable=True, unique=True)
    otp_secret = Column(String(10), nullable=True)
    otp_expires_at = Column(DateTime(timezone=True), nullable=True)
    password_reset_token = Column(String(255), nullable=True)
    password_reset_expires = Column(DateTime(timezone=True), nullable=True)
    last_login = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    patient_profile = relationship("Patient", back_populates="user", uselist=False)
    hospital_profile = relationship("Hospital", back_populates="admin_user", uselist=False)
    donations = relationship("Donation", back_populates="donor")
    notifications = relationship("Notification", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")


# ─── 2. Patients Table ────────────────────────────────────
class Patient(Base, TimestampMixin):
    """Patient profiles with medical case information."""
    __tablename__ = "patients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(Enum("male", "female", "other", name="gender_enum"), nullable=False)
    blood_group = Column(String(5), nullable=True)
    address = Column(Text, nullable=False)
    state = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    pincode = Column(String(10), nullable=False)

    # Medical Information
    disease_name = Column(String(500), nullable=False)
    diagnosis_details = Column(Text, nullable=True)
    treatment_required = Column(Text, nullable=False)
    hospital_name = Column(String(500), nullable=True)
    treating_doctor = Column(String(255), nullable=True)
    treatment_deadline = Column(DateTime(timezone=True), nullable=True)

    # Financial Information
    estimated_cost = Column(Numeric(12, 2), nullable=False)
    family_income_annual = Column(Numeric(12, 2), nullable=True)
    income_category = Column(
        Enum("below_poverty", "low", "middle", "high", name="income_category_enum"),
        nullable=True,
    )

    # Status & Verification
    status = Column(
        Enum(
            "pending_upload", "under_ai_review", "hospital_review",
            "government_review", "approved", "rejected", "completed",
            name="patient_status_enum"
        ),
        default="pending_upload",
        nullable=False,
        index=True,
    )
    rejection_reason = Column(Text, nullable=True)
    is_emergency = Column(Boolean, default=False, nullable=False)
    priority_level = Column(
        Enum("critical", "high", "medium", "low", name="priority_enum"),
        nullable=True,
    )

    # Relationships
    user = relationship("User", back_populates="patient_profile")
    medical_reports = relationship("MedicalReport", back_populates="patient")
    medical_images = relationship("MedicalImage", back_populates="patient")
    campaign = relationship("Campaign", back_populates="patient", uselist=False)
    ai_report = relationship("AIReport", back_populates="patient", uselist=False)
    fraud_report = relationship("FraudReport", back_populates="patient", uselist=False)


# ─── 3. Hospitals Table ───────────────────────────────────
class Hospital(Base, TimestampMixin):
    """Verified hospital entities."""
    __tablename__ = "hospitals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    admin_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name = Column(String(500), nullable=False)
    registration_number = Column(String(100), unique=True, nullable=False)
    type = Column(
        Enum("government", "private", "trust", "ngo", name="hospital_type_enum"),
        nullable=False,
    )
    state = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    address = Column(Text, nullable=False)
    pincode = Column(String(10), nullable=False)
    phone = Column(String(20), nullable=False)
    email = Column(String(255), nullable=False)
    website = Column(String(500), nullable=True)
    accreditation = Column(String(100), nullable=True)  # NABH, NABL, etc.
    specializations = Column(JSON, nullable=True)  # ["Cardiology", "Oncology", ...]
    bed_count = Column(Integer, nullable=True)
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_date = Column(DateTime(timezone=True), nullable=True)
    logo_url = Column(String(500), nullable=True)

    # Relationships
    admin_user = relationship("User", back_populates="hospital_profile")
    doctors = relationship("Doctor", back_populates="hospital")


# ─── 4. Doctors Table ─────────────────────────────────────
class Doctor(Base, TimestampMixin):
    """Doctor profiles linked to hospitals."""
    __tablename__ = "doctors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id"), nullable=False)
    full_name = Column(String(255), nullable=False)
    registration_number = Column(String(100), nullable=False)
    specialization = Column(String(255), nullable=False)
    qualification = Column(String(500), nullable=True)
    experience_years = Column(Integer, nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    hospital = relationship("Hospital", back_populates="doctors")


# ─── 5. Government Officers Table ─────────────────────────
class GovernmentOfficer(Base, TimestampMixin):
    """Government officer profiles (simulated)."""
    __tablename__ = "government_officers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    officer_id = Column(String(100), unique=True, nullable=False)
    department = Column(String(255), nullable=False)
    designation = Column(String(255), nullable=False)
    state = Column(String(100), nullable=False)
    district = Column(String(100), nullable=True)
    digital_signature = Column(String(500), nullable=True)  # Simulated
    is_active = Column(Boolean, default=True, nullable=False)


# ─── 6. Medical Reports Table ─────────────────────────────
class MedicalReport(Base, TimestampMixin):
    """Uploaded medical documents (PDFs, prescriptions, etc.)."""
    __tablename__ = "medical_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)
    report_type = Column(
        Enum(
            "diagnosis", "lab_report", "prescription", "discharge_summary",
            "hospital_estimate", "income_certificate", "id_proof", "other",
            name="report_type_enum"
        ),
        nullable=False,
    )
    file_name = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_size = Column(Integer, nullable=True)
    mime_type = Column(String(100), nullable=True)
    ocr_text = Column(Text, nullable=True)          # Extracted text via EasyOCR
    is_ai_verified = Column(Boolean, default=False)
    ai_confidence = Column(Float, nullable=True)    # 0.0 - 1.0
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Relationships
    patient = relationship("Patient", back_populates="medical_reports")


# ─── 7. Medical Images Table ──────────────────────────────
class MedicalImage(Base, TimestampMixin):
    """Medical scans, X-rays, photos for AI vision analysis."""
    __tablename__ = "medical_images"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)
    image_type = Column(
        Enum("xray", "mri", "ct_scan", "ultrasound", "photo", "other", name="image_type_enum"),
        nullable=False,
    )
    file_name = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_size = Column(Integer, nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    is_tampered = Column(Boolean, default=False, nullable=False)
    tamper_confidence = Column(Float, nullable=True)
    ai_analysis = Column(JSON, nullable=True)       # Vision AI output
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Relationships
    patient = relationship("Patient", back_populates="medical_images")


# ─── 8. Campaigns Table ───────────────────────────────────
class Campaign(Base, TimestampMixin):
    """Public donation campaigns for approved patients."""
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, unique=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    ai_summary = Column(Text, nullable=True)        # AI-generated patient story
    goal_amount = Column(Numeric(12, 2), nullable=False)
    raised_amount = Column(Numeric(12, 2), default=0, nullable=False)
    donor_count = Column(Integer, default=0, nullable=False)
    status = Column(
        Enum("draft", "active", "paused", "completed", "expired", name="campaign_status_enum"),
        default="draft",
        nullable=False,
        index=True,
    )
    priority = Column(
        Enum("critical", "high", "medium", "low", name="campaign_priority_enum"),
        default="medium",
        nullable=False,
    )
    deadline = Column(DateTime(timezone=True), nullable=True)
    cover_image = Column(String(500), nullable=True)
    is_featured = Column(Boolean, default=False, nullable=False)
    is_emergency = Column(Boolean, default=False, nullable=False)
    government_approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    government_approved_at = Column(DateTime(timezone=True), nullable=True)
    tags = Column(JSON, nullable=True)              # ["cancer", "child", "surgery"]
    state = Column(String(100), nullable=True)
    disease_category = Column(String(255), nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="campaign")
    donations = relationship("Donation", back_populates="campaign")


# ─── 9. Donations Table ───────────────────────────────────
class Donation(Base, TimestampMixin):
    """Individual donation transactions."""
    __tablename__ = "donations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False, index=True)
    donor_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)  # Nullable for anonymous
    amount = Column(Numeric(10, 2), nullable=False)
    is_anonymous = Column(Boolean, default=False, nullable=False)
    message = Column(Text, nullable=True)
    status = Column(
        Enum("pending", "success", "failed", "refunded", name="donation_status_enum"),
        default="pending",
        nullable=False,
    )
    payment_id = Column(UUID(as_uuid=True), ForeignKey("payments.id"), nullable=True)

    # Relationships
    campaign = relationship("Campaign", back_populates="donations")
    donor = relationship("User", back_populates="donations")
    payment = relationship("Payment", back_populates="donation")
    receipt = relationship("Receipt", back_populates="donation", uselist=False)


# ─── 10. Payments Table ───────────────────────────────────
class Payment(Base, TimestampMixin):
    """Payment simulation records."""
    __tablename__ = "payments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    razorpay_order_id = Column(String(255), nullable=True)
    razorpay_payment_id = Column(String(255), nullable=True)
    razorpay_signature = Column(String(500), nullable=True)
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="INR", nullable=False)
    method = Column(
        Enum("upi", "card", "netbanking", "wallet", "simulation", name="payment_method_enum"),
        nullable=False,
    )
    upi_id = Column(String(255), nullable=True)
    status = Column(
        Enum("created", "success", "failed", "refunded", name="payment_status_enum"),
        default="created",
    )
    gateway_response = Column(JSON, nullable=True)

    # Relationships
    donation = relationship("Donation", back_populates="payment")


# ─── 11. Receipts Table ───────────────────────────────────
class Receipt(Base, TimestampMixin):
    """Donation receipt records with PDF path."""
    __tablename__ = "receipts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    donation_id = Column(UUID(as_uuid=True), ForeignKey("donations.id"), nullable=False, unique=True)
    receipt_number = Column(String(50), unique=True, nullable=False)
    pdf_path = Column(String(1000), nullable=True)
    issued_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    donation = relationship("Donation", back_populates="receipt")


# ─── 12. Notifications Table ──────────────────────────────
class Notification(Base, TimestampMixin):
    """User notification records."""
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    type = Column(
        Enum(
            "donation_received", "case_approved", "case_rejected", "emergency",
            "campaign_update", "achievement", "system", name="notification_type_enum"
        ),
        nullable=False,
    )
    data = Column(JSON, nullable=True)              # Extra context data
    is_read = Column(Boolean, default=False, nullable=False)
    read_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", back_populates="notifications")


# ─── 13. AI Reports Table ─────────────────────────────────
class AIReport(Base, TimestampMixin):
    """AI analysis results for patient cases."""
    __tablename__ = "ai_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, unique=True)

    # Medical Extraction
    extracted_disease = Column(String(500), nullable=True)
    extracted_hospital = Column(String(500), nullable=True)
    extracted_doctor = Column(String(255), nullable=True)
    extracted_treatment = Column(Text, nullable=True)
    extracted_cost = Column(Numeric(12, 2), nullable=True)
    extracted_diagnosis = Column(Text, nullable=True)
    extracted_medicines = Column(JSON, nullable=True)

    # AI Summary & Confidence
    ai_summary = Column(Text, nullable=True)
    confidence_score = Column(Float, nullable=True)  # 0.0 - 1.0
    suspicious_flags = Column(JSON, nullable=True)   # List of issues found

    # Priority Analysis
    priority_score = Column(Float, nullable=True)
    priority_level = Column(String(20), nullable=True)
    priority_reasoning = Column(Text, nullable=True)
    survival_estimate = Column(String(100), nullable=True)
    treatment_urgency_days = Column(Integer, nullable=True)

    # Recommended Hospitals
    recommended_hospitals = Column(JSON, nullable=True)

    # Model metadata
    model_version = Column(String(50), default="gemini-1.5-pro", nullable=False)
    processing_time_ms = Column(Integer, nullable=True)
    status = Column(
        Enum("pending", "processing", "completed", "failed", name="ai_status_enum"),
        default="pending",
    )

    # Relationships
    patient = relationship("Patient", back_populates="ai_report")


# ─── 14. Fraud Reports Table ──────────────────────────────
class FraudReport(Base, TimestampMixin):
    """AI fraud detection results per patient case."""
    __tablename__ = "fraud_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, unique=True)
    fraud_score = Column(Float, nullable=False)     # 0.0 (clean) to 100.0 (likely fraud)
    risk_level = Column(
        Enum("clean", "low_risk", "medium_risk", "high_risk", "fraud", name="fraud_risk_enum"),
        nullable=False,
    )
    duplicate_report_detected = Column(Boolean, default=False)
    image_tampering_detected = Column(Boolean, default=False)
    identity_mismatch = Column(Boolean, default=False)
    repeated_request = Column(Boolean, default=False)
    similar_cases = Column(JSON, nullable=True)     # List of similar patient IDs
    fraud_indicators = Column(JSON, nullable=True)  # Detailed flags
    reviewed_by_admin = Column(Boolean, default=False)
    admin_verdict = Column(String(50), nullable=True)  # "genuine" or "fraud"

    # Relationships
    patient = relationship("Patient", back_populates="fraud_report")


# ─── 15. Audit Logs Table ─────────────────────────────────
class AuditLog(Base):
    """Immutable audit trail for all critical actions."""
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action = Column(String(255), nullable=False)    # e.g., "user.login", "campaign.approve"
    resource_type = Column(String(100), nullable=True)
    resource_id = Column(String(255), nullable=True)
    old_value = Column(JSON, nullable=True)
    new_value = Column(JSON, nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(Text, nullable=True)
    success = Column(Boolean, default=True, nullable=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="audit_logs")


# ─── 16. Settings Table ───────────────────────────────────
class Setting(Base, TimestampMixin):
    """Dynamic platform configuration key-value store."""
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(255), unique=True, nullable=False, index=True)
    value = Column(Text, nullable=True)
    value_type = Column(
        Enum("string", "integer", "float", "boolean", "json", name="setting_type_enum"),
        default="string",
    )
    description = Column(Text, nullable=True)
    is_public = Column(Boolean, default=False)      # Can frontend read this?
    updated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
