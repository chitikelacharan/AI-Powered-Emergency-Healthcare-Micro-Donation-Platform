"""
LifeLink India — AI Services API Router
=========================================
AI endpoint for chatbot, report analysis, fraud detection,
and priority scoring.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user_payload, require_roles, UserRole

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    language: Optional[str] = "en"
    conversation_history: Optional[List[dict]] = []
    patient_context: Optional[dict] = None


class ChatResponse(BaseModel):
    response: str
    language: str
    suggestions: List[str]
    model: Optional[str] = None


@router.post("/chat", response_model=ChatResponse, summary="AI Chatbot")
async def ai_chat(
    data: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    LifeLink AI Chatbot — Multilingual support (English/Hindi/Telugu).
    Uses Gemini with RAG-powered platform knowledge base.

    No authentication required for basic chat.
    """
    from ai_services.chatbot.chatbot import chatbot
    from ai_services.chatbot.chatbot import ChatMessage

    history = [
        ChatMessage(role=msg["role"], content=msg["content"])
        for msg in data.conversation_history
    ]

    result = await chatbot.chat(
        user_message=data.message,
        conversation_history=history if history else None,
        patient_context=data.patient_context,
    )

    return ChatResponse(**result)


@router.post("/analyze-report/{patient_id}", summary="Trigger AI report analysis")
async def analyze_report(
    patient_id: str,
    payload: dict = Depends(require_roles(UserRole.ADMIN, UserRole.HOSPITAL)),
    db: AsyncSession = Depends(get_db),
):
    """
    Manually trigger AI analysis for a patient case.
    Used by admins or hospitals to re-analyze documents.
    """
    from celery_tasks.tasks.ai_tasks import process_patient_documents
    process_patient_documents.delay(patient_id)

    return {
        "message": "AI analysis queued",
        "patient_id": patient_id,
        "estimated_time": "5-15 minutes",
    }


@router.get("/report/{patient_id}", summary="Get AI analysis report")
async def get_ai_report(
    patient_id: str,
    payload: dict = Depends(get_current_user_payload),
    db: AsyncSession = Depends(get_db),
):
    """Get the AI analysis report for a patient case."""
    from sqlalchemy import select
    from app.models.models import AIReport
    import uuid

    result = await db.execute(
        select(AIReport).where(AIReport.patient_id == uuid.UUID(patient_id))
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="AI report not found or still processing")

    from app.schemas.schemas import AIReportResponse
    return AIReportResponse.model_validate(report)


@router.get("/fraud/{patient_id}", summary="Get fraud detection report")
async def get_fraud_report(
    patient_id: str,
    payload: dict = Depends(
        require_roles(UserRole.ADMIN, UserRole.HOSPITAL, UserRole.GOVERNMENT)
    ),
    db: AsyncSession = Depends(get_db),
):
    """Get the fraud detection report for a patient case."""
    from sqlalchemy import select
    from app.models.models import FraudReport
    import uuid

    result = await db.execute(
        select(FraudReport).where(FraudReport.patient_id == uuid.UUID(patient_id))
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Fraud report not found")

    from app.schemas.schemas import FraudReportResponse
    return FraudReportResponse.model_validate(report)


@router.get("/analytics/predict", summary="AI donation prediction")
async def predict_analytics(
    campaign_id: Optional[str] = None,
    payload: dict = Depends(require_roles(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """
    AI-powered donation trend prediction using scikit-learn.
    Returns: predicted daily donations, campaign success probability.
    """
    try:
        import numpy as np
        from sklearn.linear_model import LinearRegression
        from datetime import datetime, timedelta

        # Simulated historical donation data (in production: query from DB)
        days = np.arange(30).reshape(-1, 1)
        donations = np.random.normal(50000, 10000, 30)  # Simulated
        donations = np.abs(donations)

        # Trend model
        model = LinearRegression()
        model.fit(days, donations)

        # Predict next 7 days
        future_days = np.arange(30, 37).reshape(-1, 1)
        predictions = model.predict(future_days)

        # Generate forecast dates
        base_date = datetime.now()
        forecast = [
            {
                "date": (base_date + timedelta(days=i)).strftime("%Y-%m-%d"),
                "predicted_amount": round(float(pred), 2),
            }
            for i, pred in enumerate(predictions)
        ]

        return {
            "forecast_days": 7,
            "predictions": forecast,
            "trend": "increasing" if model.coef_[0] > 0 else "decreasing",
            "confidence": 0.75,
            "model": "LinearRegression (demo)",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
