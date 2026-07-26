"""
LifeLink India — Pydantic Schemas
==================================
Request/Response schemas with full validation.
All schemas follow OpenAPI spec for auto-documentation.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Any
from uuid import UUID

from pydantic import BaseModel, EmailStr, field_validator, model_validator, Field


# ─── Base Schemas ─────────────────────────────────────────
class BaseResponse(BaseModel):
    """Standard API response envelope."""
    success: bool = True
    message: str = "OK"


class PaginatedResponse(BaseModel):
    """Paginated list response."""
    total: int
    page: int
    page_size: int
    total_pages: int
    data: List[Any]


# ─── Auth Schemas ─────────────────────────────────────────
class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    phone: Optional[str] = Field(None, pattern=r"^[6-9]\d{9}$")
    password: str = Field(..., min_length=8)
    role: str = Field(..., pattern="^(citizen|patient|hospital|government|admin)$")
    state: Optional[str] = None

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds
    user: "UserPublic"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8)


# ─── User Schemas ─────────────────────────────────────────
class UserPublic(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: str
    is_active: bool
    is_email_verified: bool
    profile_image: Optional[str]
    state: Optional[str]
    city: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None


# ─── Patient Schemas ──────────────────────────────────────
class PatientCreateRequest(BaseModel):
    age: int = Field(..., ge=0, le=120)
    gender: str = Field(..., pattern="^(male|female|other)$")
    blood_group: Optional[str] = None
    address: str
    state: str
    district: str
    pincode: str = Field(..., pattern=r"^\d{6}$")
    disease_name: str
    diagnosis_details: Optional[str] = None
    treatment_required: str
    hospital_name: Optional[str] = None
    treating_doctor: Optional[str] = None
    estimated_cost: Decimal = Field(..., ge=1000)
    family_income_annual: Optional[Decimal] = None


class PatientResponse(BaseModel):
    id: UUID
    user_id: UUID
    age: int
    gender: str
    disease_name: str
    treatment_required: str
    estimated_cost: Decimal
    status: str
    priority_level: Optional[str]
    is_emergency: bool
    state: str
    district: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PatientDetailResponse(PatientResponse):
    diagnosis_details: Optional[str]
    hospital_name: Optional[str]
    treating_doctor: Optional[str]
    family_income_annual: Optional[Decimal]
    rejection_reason: Optional[str]
    ai_report: Optional["AIReportResponse"]
    campaign: Optional["CampaignResponse"]


# ─── Campaign Schemas ─────────────────────────────────────
class CampaignResponse(BaseModel):
    id: UUID
    patient_id: UUID
    title: str
    description: str
    ai_summary: Optional[str]
    goal_amount: Decimal
    raised_amount: Decimal
    donor_count: int
    status: str
    priority: str
    deadline: Optional[datetime]
    cover_image: Optional[str]
    is_featured: bool
    is_emergency: bool
    disease_category: Optional[str]
    state: Optional[str]
    tags: Optional[List[str]]
    created_at: datetime

    model_config = {"from_attributes": True}

    @property
    def progress_percentage(self) -> float:
        if self.goal_amount == 0:
            return 0.0
        return min(float(self.raised_amount / self.goal_amount * 100), 100.0)


class CampaignListResponse(BaseModel):
    id: UUID
    title: str
    ai_summary: Optional[str]
    goal_amount: Decimal
    raised_amount: Decimal
    donor_count: int
    status: str
    priority: str
    is_emergency: bool
    cover_image: Optional[str]
    disease_category: Optional[str]
    state: Optional[str]
    deadline: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class CampaignFilterParams(BaseModel):
    state: Optional[str] = None
    disease: Optional[str] = None
    priority: Optional[str] = None
    min_amount: Optional[Decimal] = None
    max_amount: Optional[Decimal] = None
    is_emergency: Optional[bool] = None
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)
    search: Optional[str] = None


# ─── Donation Schemas ─────────────────────────────────────
class DonationCreateRequest(BaseModel):
    campaign_id: UUID
    amount: Decimal = Field(..., ge=1, le=100000)
    is_anonymous: bool = False
    message: Optional[str] = Field(None, max_length=500)
    payment_method: str = Field(..., pattern="^(upi|card|netbanking|wallet|simulation)$")
    upi_id: Optional[str] = None


class DonationResponse(BaseModel):
    id: UUID
    campaign_id: UUID
    amount: Decimal
    is_anonymous: bool
    message: Optional[str]
    status: str
    created_at: datetime
    campaign_title: Optional[str] = None

    model_config = {"from_attributes": True}


class PaymentInitResponse(BaseModel):
    order_id: str
    amount: Decimal
    currency: str
    razorpay_key: str
    campaign_title: str
    upi_qr_data: Optional[str]  # QR code data for UPI


class DonationReceiptResponse(BaseModel):
    receipt_number: str
    donor_name: str
    amount: Decimal
    campaign_title: str
    patient_name: str
    transaction_date: datetime
    pdf_url: Optional[str]


# ─── AI Report Schemas ────────────────────────────────────
class AIReportResponse(BaseModel):
    id: UUID
    patient_id: UUID
    extracted_disease: Optional[str]
    extracted_hospital: Optional[str]
    extracted_doctor: Optional[str]
    extracted_treatment: Optional[str]
    extracted_cost: Optional[Decimal]
    ai_summary: Optional[str]
    confidence_score: Optional[float]
    suspicious_flags: Optional[List[str]]
    priority_score: Optional[float]
    priority_level: Optional[str]
    priority_reasoning: Optional[str]
    survival_estimate: Optional[str]
    treatment_urgency_days: Optional[int]
    recommended_hospitals: Optional[List[dict]]
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Fraud Report Schemas ─────────────────────────────────
class FraudReportResponse(BaseModel):
    patient_id: UUID
    fraud_score: float
    risk_level: str
    duplicate_report_detected: bool
    image_tampering_detected: bool
    identity_mismatch: bool
    fraud_indicators: Optional[List[str]]

    model_config = {"from_attributes": True}


# ─── Notification Schemas ─────────────────────────────────
class NotificationResponse(BaseModel):
    id: UUID
    title: str
    body: str
    type: str
    data: Optional[dict]
    is_read: bool
    read_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Analytics Schemas ────────────────────────────────────
class DonationAnalyticsResponse(BaseModel):
    total_raised: Decimal
    total_donors: int
    total_campaigns: int
    active_campaigns: int
    avg_donation: Decimal
    daily_trend: List[dict]
    state_distribution: List[dict]
    disease_distribution: List[dict]
    top_donors: List[dict]
    top_campaigns: List[dict]


class EmergencyBannerData(BaseModel):
    campaign_id: UUID
    patient_name: str
    disease: str
    goal_amount: Decimal
    raised_amount: Decimal
    remaining_amount: Decimal
    donor_count: int
    urgency_message: str
    deadline_hours: Optional[int]
