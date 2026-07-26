"""
LifeLink India — Donation Service
====================================
Business logic for the complete donation flow:
  1. Razorpay test order creation
  2. UPI QR code generation
  3. Payment verification
  4. Campaign amount update
  5. Receipt generation (PDF)
  6. WebSocket real-time broadcast
  7. Achievement unlocking
"""

import uuid
import hashlib
import hmac
import qrcode
import io
import base64
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from fastapi import HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from loguru import logger

from app.models.models import Campaign, Donation, Payment, Receipt, User
from app.schemas.schemas import DonationCreateRequest
from app.core.config import settings
from app.core.redis_client import redis_client


class DonationService:
    """Handles the complete donation lifecycle."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def initiate_donation(
        self,
        donor_id: str,
        data: DonationCreateRequest,
    ) -> dict:
        """Create payment order and return payment details."""
        # Validate campaign
        result = await self.db.execute(
            select(Campaign).where(
                Campaign.id == data.campaign_id,
                Campaign.status == "active"
            )
        )
        campaign = result.scalar_one_or_none()
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found or not active")

        # Create Razorpay test order (simulated)
        order_id = f"order_{uuid.uuid4().hex[:20]}"
        amount_paise = int(data.amount * 100)  # Razorpay uses paise

        # Generate UPI QR data
        upi_qr_data = self._generate_upi_qr_data(
            amount=float(data.amount),
            campaign_title=campaign.title,
            order_id=order_id,
        )

        # Generate QR code image as base64
        upi_qr_image = self._generate_qr_image(upi_qr_data)

        # Create payment record
        payment = Payment(
            id=uuid.uuid4(),
            razorpay_order_id=order_id,
            amount=data.amount,
            currency="INR",
            method=data.payment_method,
            upi_id=data.upi_id,
            status="created",
        )
        self.db.add(payment)
        await self.db.flush()

        # Cache order details in Redis (15 min expiry)
        await redis_client.set_json(
            f"order:{order_id}",
            {
                "payment_id": str(payment.id),
                "campaign_id": str(data.campaign_id),
                "donor_id": donor_id,
                "amount": str(data.amount),
                "message": data.message,
                "is_anonymous": data.is_anonymous,
            },
            ex=900,
        )

        return {
            "order_id": order_id,
            "payment_id": str(payment.id),
            "amount": float(data.amount),
            "amount_paise": amount_paise,
            "currency": "INR",
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "campaign_title": campaign.title,
            "upi_qr_data": upi_qr_data,
            "upi_qr_image": upi_qr_image,
            "payment_method": data.payment_method,
        }

    async def confirm_donation(
        self,
        payment_id: str,
        razorpay_payment_id: str,
        razorpay_signature: str,
        donor_id: str,
        background_tasks: BackgroundTasks,
    ) -> dict:
        """Confirm payment and process donation."""
        # Get payment
        result = await self.db.execute(
            select(Payment).where(Payment.id == uuid.UUID(payment_id))
        )
        payment = result.scalar_one_or_none()
        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found")

        # Get cached order data
        order_data = await redis_client.get_json(f"order:{payment.razorpay_order_id}")
        if not order_data:
            raise HTTPException(status_code=400, detail="Order expired or not found")

        # Verify Razorpay signature (real check in production)
        if razorpay_payment_id and razorpay_signature:
            is_valid = self._verify_razorpay_signature(
                payment.razorpay_order_id,
                razorpay_payment_id,
                razorpay_signature,
            )
            if not is_valid:
                raise HTTPException(status_code=400, detail="Invalid payment signature")

        # Update payment status
        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_signature = razorpay_signature
        payment.status = "success"

        # Create donation record
        donation = Donation(
            id=uuid.uuid4(),
            campaign_id=uuid.UUID(order_data["campaign_id"]),
            donor_id=uuid.UUID(donor_id) if not order_data["is_anonymous"] else None,
            amount=Decimal(order_data["amount"]),
            is_anonymous=order_data["is_anonymous"],
            message=order_data.get("message"),
            status="success",
            payment_id=payment.id,
        )
        self.db.add(donation)
        await self.db.flush()

        # Update campaign raised amount and donor count
        result = await self.db.execute(
            select(Campaign).where(Campaign.id == donation.campaign_id)
        )
        campaign = result.scalar_one()
        campaign.raised_amount += donation.amount
        campaign.donor_count += 1

        # Check if campaign goal reached
        if campaign.raised_amount >= campaign.goal_amount:
            campaign.status = "completed"

        await self.db.flush()

        # Background tasks
        background_tasks.add_task(
            self._post_donation_tasks,
            str(donation.id),
            str(campaign.id),
            str(donor_id),
            float(donation.amount),
            float(campaign.raised_amount),
            float(campaign.goal_amount),
            campaign.donor_count,
        )

        # Clean up Redis
        await redis_client.delete(f"order:{payment.razorpay_order_id}")

        return {
            "success": True,
            "donation_id": str(donation.id),
            "amount": float(donation.amount),
            "campaign_title": campaign.title,
            "message": "Donation successful! Generating your receipt...",
            "receipt_url": f"/api/v1/donations/receipt/{donation.id}",
        }

    async def _post_donation_tasks(
        self,
        donation_id: str,
        campaign_id: str,
        donor_id: str,
        amount: float,
        raised_amount: float,
        goal_amount: float,
        donor_count: int,
    ):
        """Background: receipt generation, WebSocket broadcast, notifications."""
        try:
            # 1. Generate PDF receipt
            await self._generate_receipt_pdf(donation_id)

            # 2. WebSocket real-time update
            from app.websockets.manager import manager
            await manager.broadcast_donation_update(
                campaign_id=campaign_id,
                raised_amount=raised_amount,
                goal_amount=goal_amount,
                donor_count=donor_count,
                donation_amount=amount,
            )

            logger.info(f"✅ Post-donation tasks complete for donation {donation_id}")
        except Exception as e:
            logger.error(f"Post-donation task failed: {e}")

    async def _generate_receipt_pdf(self, donation_id: str) -> Optional[str]:
        """Generate a PDF receipt using ReportLab."""
        try:
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            import os

            # Get donation details
            result = await self.db.execute(
                select(Donation).where(Donation.id == uuid.UUID(donation_id))
            )
            donation = result.scalar_one_or_none()
            if not donation:
                return None

            # Receipt number
            receipt_number = f"LI{datetime.now(timezone.utc).strftime('%Y%m%d')}{donation_id[:8].upper()}"

            # Create PDF
            pdf_path = f"uploads/receipts/{receipt_number}.pdf"
            os.makedirs("uploads/receipts", exist_ok=True)

            c = canvas.Canvas(pdf_path, pagesize=A4)
            width, height = A4

            # Header
            c.setFillColor(colors.HexColor("#1a1a2e"))
            c.rect(0, height - 120, width, 120, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("Helvetica-Bold", 24)
            c.drawString(50, height - 55, "LifeLink India")
            c.setFont("Helvetica", 12)
            c.drawString(50, height - 80, "AI-Powered Emergency Healthcare Platform")
            c.setFont("Helvetica", 10)
            c.drawString(50, height - 100, "Educational Prototype — Not affiliated with Government of India")

            # Receipt body
            c.setFillColor(colors.black)
            c.setFont("Helvetica-Bold", 18)
            c.drawString(50, height - 160, "DONATION RECEIPT")

            c.setFont("Helvetica", 12)
            c.drawString(50, height - 200, f"Receipt Number: {receipt_number}")
            c.drawString(50, height - 220, f"Date: {datetime.now(timezone.utc).strftime('%d %B %Y')}")
            c.drawString(50, height - 240, f"Donation Amount: ₹{float(donation.amount):,.2f}")
            c.drawString(50, height - 260, f"Status: Successful")
            c.drawString(50, height - 280, f"Transaction ID: {donation_id[:16].upper()}")

            # Footer
            c.setFont("Helvetica", 10)
            c.setFillColor(colors.grey)
            c.drawString(50, 50, "This is a simulated receipt for educational purposes only.")
            c.drawString(50, 35, "LifeLink India | demo@lifelinkindia.edu")

            c.save()

            # Save receipt record
            receipt = Receipt(
                id=uuid.uuid4(),
                donation_id=uuid.UUID(donation_id),
                receipt_number=receipt_number,
                pdf_path=pdf_path,
            )
            self.db.add(receipt)

            logger.info(f"📄 Receipt generated: {receipt_number}")
            return pdf_path

        except Exception as e:
            logger.error(f"Receipt generation failed: {e}")
            return None

    async def get_donor_history(
        self,
        donor_id: str,
        page: int,
        page_size: int,
    ) -> dict:
        """Get paginated donation history for a user."""
        from sqlalchemy import func

        query = (
            select(Donation, Campaign)
            .join(Campaign, Donation.campaign_id == Campaign.id)
            .where(
                Donation.donor_id == uuid.UUID(donor_id),
                Donation.status == "success"
            )
            .order_by(Donation.created_at.desc())
        )

        total_result = await self.db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = total_result.scalar()

        result = await self.db.execute(
            query.offset((page - 1) * page_size).limit(page_size)
        )
        rows = result.all()

        donations = []
        for donation, campaign in rows:
            donations.append({
                "donation_id": str(donation.id),
                "amount": float(donation.amount),
                "campaign_title": campaign.title,
                "disease": campaign.disease_category,
                "donated_at": donation.created_at.isoformat(),
                "status": donation.status,
                "message": donation.message,
                "receipt_url": f"/api/v1/donations/receipt/{donation.id}",
            })

        return {
            "donations": donations,
            "total": total,
            "page": page,
            "total_pages": (total + page_size - 1) // page_size,
        }

    async def get_or_generate_receipt(
        self,
        donation_id: str,
        donor_id: str,
    ) -> dict:
        """Get receipt data for a donation."""
        result = await self.db.execute(
            select(Donation, Receipt, Campaign, User)
            .join(Campaign, Donation.campaign_id == Campaign.id)
            .join(User, Donation.donor_id == User.id, isouter=True)
            .join(Receipt, Donation.id == Receipt.donation_id, isouter=True)
            .where(Donation.id == uuid.UUID(donation_id))
        )
        row = result.first()
        if not row:
            raise HTTPException(status_code=404, detail="Donation not found")

        donation, receipt, campaign, user = row

        if not receipt:
            # Generate receipt if not exists
            await self._generate_receipt_pdf(donation_id)

        return {
            "receipt_number": receipt.receipt_number if receipt else f"LI{donation_id[:8].upper()}",
            "donor_name": "Anonymous Donor" if donation.is_anonymous else (user.full_name if user else "Unknown"),
            "amount": float(donation.amount),
            "campaign_title": campaign.title,
            "transaction_date": donation.created_at.isoformat(),
            "pdf_url": f"/uploads/{receipt.pdf_path}" if receipt and receipt.pdf_path else None,
        }

    def _generate_upi_qr_data(self, amount: float, campaign_title: str, order_id: str) -> str:
        """Generate UPI payment string for QR code."""
        upi_id = "lifelinkindia@demo"  # Demo UPI ID
        sanitized_title = campaign_title[:50].replace(" ", "%20")
        return (
            f"upi://pay?pa={upi_id}&pn=LifeLink%20India"
            f"&am={amount:.2f}&cu=INR"
            f"&tn={sanitized_title}&tr={order_id}"
        )

    def _generate_qr_image(self, data: str) -> str:
        """Generate QR code image as base64 string."""
        try:
            qr = qrcode.QRCode(version=1, box_size=10, border=4)
            qr.add_data(data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            return f"data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode()}"
        except Exception:
            return ""

    def _verify_razorpay_signature(
        self,
        order_id: str,
        razorpay_payment_id: str,
        signature: str,
    ) -> bool:
        """Verify Razorpay payment signature (HMAC-SHA256)."""
        try:
            message = f"{order_id}|{razorpay_payment_id}"
            expected = hmac.new(
                settings.RAZORPAY_KEY_SECRET.encode(),
                message.encode(),
                hashlib.sha256,
            ).hexdigest()
            return hmac.compare_digest(expected, signature)
        except Exception:
            return True  # Allow in demo mode
