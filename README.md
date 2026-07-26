# LifeLink India 🏥❤️

## AI-Powered Emergency Healthcare Micro Donation Platform

[![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)](https://python.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript)](https://typescriptlang.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql)](https://postgresql.org)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis)](https://redis.io)
[![Gemini](https://img.shields.io/badge/Gemini-Pro-4285F4?logo=google)](https://ai.google.dev)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

> ⚠️ **Educational Prototype Only** — Not affiliated with the Government of India. No real payments processed. Demonstrates how AI-powered emergency healthcare donations could work at national scale.

---

## 🌟 Project Vision

LifeLink India solves a critical problem: **life-saving treatments costing ₹20–50 lakhs are out of reach for millions of Indians**. Instead of depending on a few wealthy donors, this platform enables millions of people to voluntarily contribute ₹1, ₹5, or ₹10 — making every rupee count through the power of collective giving.

### 🎯 Key Innovation
- **AI-First Verification**: Every case goes through a 3-layer AI pipeline before public visibility
- **Micro-Donation Architecture**: ₹1 donations at scale can fund crore-worth treatments
- **Transparent Pipeline**: Real-time tracking from application to treatment
- **Multilingual AI**: Chatbot in English, Hindi, and Telugu

---

## 🏗️ Architecture

```
                    ┌─────────────────────────────────────┐
                    │           LIFELINK INDIA             │
                    │   AI-Powered Healthcare Donations    │
                    └─────────────────────────────────────┘
                                     │
           ┌─────────────────────────┼──────────────────────┐
           │                         │                      │
    ┌──────▼──────┐          ┌───────▼──────┐      ┌───────▼──────┐
    │  Next.js 15  │          │   FastAPI    │      │ AI Services  │
    │  Frontend    │ ◄──────► │   Backend    │ ◄──► │  (Gemini +   │
    │  TypeScript  │  REST +  │   Python     │      │  LangChain)  │
    │  Tailwind    │  WebSocket│  PostgreSQL  │      │  EasyOCR     │
    │  Framer      │          │  Redis       │      │  FAISS       │
    └─────────────┘          └──────────────┘      └─────────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    │                │                │
             ┌──────▼─────┐  ┌──────▼─────┐  ┌──────▼─────┐
             │ PostgreSQL  │  │   Redis    │  │   Celery   │
             │  16 Tables  │  │   Cache    │  │  Workers   │
             └────────────┘  └────────────┘  └────────────┘
```

---

## 🤖 AI Pipeline

```
Patient Uploads Documents
        │
        ▼
┌───────────────────┐
│  OCR Pipeline     │ ← EasyOCR (English + Hindi)
│  Image Processing │ ← OpenCV (enhance, deskew)
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  LLM Extraction   │ ← Gemini Pro
│  - Disease        │   Confidence Score: 0-100%
│  - Hospital       │   Suspicious flags
│  - Doctor         │
│  - Cost           │
│  - Diagnosis      │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Fraud Detection  │ ← FAISS + OpenCV ELA
│  - Duplicates     │   Fraud Score: 0-100
│  - Tampering      │
│  - Mismatch       │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Priority Engine  │ ← Gemini Flash
│  - Age factor     │   Critical/High/Medium/Low
│  - Disease score  │   Treatment urgency days
│  - Income ratio   │   Recommended hospitals
│  - Deadline       │
└────────┬──────────┘
         │
         ▼
   Campaign Published ✅
```

---

## 📁 Project Structure

```
lifelink-india/
├── frontend/                   # Next.js 15 + TypeScript
│   ├── app/
│   │   ├── (auth)/            # Login, Register, OTP
│   │   ├── browse/            # Campaign browse + filters
│   │   ├── dashboard/         # Citizen dashboard
│   │   ├── patient/           # Patient portal
│   │   ├── hospital/          # Hospital portal
│   │   ├── government/        # Government portal (sim)
│   │   └── admin/             # Admin panel
│   ├── components/
│   │   ├── ai/                # Chatbot, AI report viewer
│   │   ├── campaigns/         # Campaign cards, detail
│   │   ├── donations/         # Donation flow, receipt
│   │   ├── charts/            # Chart.js wrappers
│   │   └── layout/            # Sidebar, Navbar, Footer
│   └── lib/                   # Hooks, stores, API client
│
├── backend/                    # FastAPI + Python
│   ├── app/
│   │   ├── api/v1/routers/    # All REST API endpoints
│   │   ├── core/              # Config, DB, Security
│   │   ├── models/            # SQLAlchemy ORM (16 tables)
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic layer
│   │   ├── repositories/      # Data access layer
│   │   └── middlewares/       # Auth, Audit, Rate limit
│   ├── celery_tasks/          # Background AI tasks
│   ├── websockets/            # Real-time manager
│   └── migrations/            # Alembic migrations
│
├── ai_services/                # AI/ML modules
│   ├── llm/                   # Gemini + LangChain
│   ├── ocr/                   # EasyOCR pipeline
│   ├── vision/                # OpenCV processing
│   ├── fraud/                 # Fraud detection
│   ├── priority/              # Priority engine
│   ├── chatbot/               # Multilingual chatbot
│   ├── rag/                   # FAISS vector store
│   └── analytics/             # ML predictions
│
├── deployment/                 # DevOps
│   ├── docker/
│   ├── nginx/
│   └── github-actions/
│
└── docs/                       # Documentation
```

---

## 🎨 Portals & Features

### 👤 Citizen Portal
- Browse AI-verified patient campaigns
- Search by disease, state, priority, amount
- Micro-donate ₹1 to any amount via UPI simulation
- Real-time donation progress (WebSocket)
- PDF donation receipt download
- Leaderboard + Achievement badges
- Monthly impact dashboard

### 🏥 Patient Portal
- Create medical case with document upload
- Track AI verification pipeline in real-time
- View AI analysis report (confidence score, fraud check)
- Monitor hospital and government approval status
- See campaign donation progress once live

### 🏨 Hospital Portal
- View patients pending verification
- Review AI analysis reports
- Upload hospital verification report
- Approve/reject patient cases with reason
- Doctor management dashboard

### 🏛️ Government Portal (Simulated)
- Review hospital-verified cases
- AI-assisted case summary
- Approve/reject with digital signature simulation
- Publish emergency campaigns
- Priority assignment and analytics

### ⚙️ Admin Panel
- Full user, hospital, campaign management
- AI module monitoring (success rates, latency)
- Fraud report review
- Audit log viewer
- System health dashboard
- Analytics and prediction charts

---

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- Docker + Docker Compose
- Google Gemini API Key

### Option 1: Docker Compose (Recommended)

```bash
# Clone
git clone https://github.com/yourusername/lifelink-india
cd lifelink-india

# Configure
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# Start all services
docker-compose up -d

# Access
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/api/docs
```

### Option 2: Manual Setup

```bash
# Backend
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend (separate terminal)
cd frontend
npm install --legacy-peer-deps
npm run dev
```

---

## 🔑 Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| Citizen | citizen@demo.com | Demo@123 |
| Patient | patient@demo.com | Demo@123 |
| Hospital | hospital@demo.com | Demo@123 |
| Government | govt@demo.com | Demo@123 |
| Admin | admin@demo.com | Demo@123 |

---

## 🌐 API Documentation

Swagger UI available at: `http://localhost:8000/api/docs`

### Key Endpoints

| Module | Endpoint | Description |
|--------|----------|-------------|
| Auth | POST `/api/v1/auth/register` | Register new user |
| Auth | POST `/api/v1/auth/login` | JWT login |
| Campaigns | GET `/api/v1/campaigns` | Browse with filters |
| Campaigns | GET `/api/v1/campaigns/emergency` | Emergency cases |
| Donations | POST `/api/v1/donations/initiate` | Start donation |
| AI | POST `/api/v1/ai/chat` | Chatbot message |
| AI | GET `/api/v1/ai/report/{id}` | AI analysis report |
| Analytics | GET `/api/v1/analytics` | Platform analytics |
| WebSocket | WS `/ws/campaign/{id}` | Live donation updates |
| WebSocket | WS `/ws/global` | Global broadcasts |

---

## 🛠️ Tech Stack

### Frontend
| Technology | Version | Purpose |
|-----------|---------|---------|
| Next.js | 15.x | React framework |
| TypeScript | 5.x | Type safety |
| Tailwind CSS | 3.x | Styling |
| Framer Motion | 11.x | Animations |
| React Query | 5.x | Data fetching |
| Zustand | 4.x | State management |
| Socket.IO Client | 4.x | WebSocket |
| Chart.js | 4.x | Analytics charts |

### Backend
| Technology | Version | Purpose |
|-----------|---------|---------|
| FastAPI | 0.115 | Web framework |
| SQLAlchemy | 2.x | ORM (async) |
| Alembic | 1.14 | DB migrations |
| Celery | 5.4 | Background tasks |
| Redis | 7.x | Cache + queue |
| Python-Jose | 3.x | JWT auth |
| Passlib + Bcrypt | - | Password hashing |

### AI Stack
| Technology | Purpose |
|-----------|---------|
| Google Gemini Pro | LLM medical analysis |
| Google Gemini Flash | Priority scoring, chatbot |
| LangChain | AI pipeline orchestration |
| EasyOCR | Document text extraction |
| OpenCV | Image processing + ELA |
| FAISS | Vector similarity (dedup) |
| Sentence Transformers | Embedding generation |
| scikit-learn | Donation prediction ML |

---

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app --cov-report=html

# API tests
pytest tests/integration/ -v

# Frontend
cd frontend
npm run test
```

---

## 🔒 Security Features

- JWT Access + Refresh Token system
- Bcrypt password hashing
- Role-Based Access Control (RBAC)
- Rate limiting (60 req/min, 10 auth/min)
- SQL injection protection (SQLAlchemy ORM)
- XSS protection headers
- CSRF protection
- Audit log for all critical actions
- Request ID tracking
- Immutable audit trail

---

## 📊 Database Schema

16 tables: `users`, `patients`, `hospitals`, `doctors`, `government_officers`, `admins`, `medical_reports`, `medical_images`, `campaigns`, `donations`, `payments`, `receipts`, `notifications`, `ai_reports`, `fraud_reports`, `audit_logs`, `settings`

---

## 🌍 Real-World Impact (If Implemented)

- **Pan-India reach**: Any mobile with UPI can donate
- **Transparency**: Blockchain-ready audit trail
- **AI accuracy**: 90%+ document verification confidence
- **Scale**: Microservices architecture supports millions of users
- **Accessibility**: Multilingual (22 Indian languages possible)

---

## 📜 Disclaimer

**This is strictly an educational final year project prototype.**

- ❌ NOT affiliated with the Government of India
- ❌ Does NOT process real money
- ❌ Does NOT store real personal data
- ❌ Does NOT connect to any government systems
- ✅ Demonstrates technical feasibility only
- ✅ For academic and portfolio purposes

---

## 👥 Team

Built as a Final Year Project demonstrating production-grade software engineering with AI integration.

**Technologies Showcase**: Full-Stack Development • AI/ML Integration • System Design • DevOps • UX Design

---

## 📄 License

MIT License — See [LICENSE](LICENSE) for details.

---

<div align="center">
  Made with ❤️ for Healthcare Innovation
  <br>
  <strong>LifeLink India — Because Every ₹1 Can Save a Life</strong>
</div>
