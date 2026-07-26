"""
LifeLink India — AI Multilingual Chatbot
=========================================
Gemini-powered conversational AI with:
  - RAG (FAISS) for platform FAQ knowledge base
  - Multilingual: English, Hindi, Telugu
  - Context-aware conversation history
  - Disease explanation, donation help, report explanation
"""

import json
from typing import List, Optional
from dataclasses import dataclass

import google.generativeai as genai
from loguru import logger

from app.core.config import settings

genai.configure(api_key=settings.GOOGLE_API_KEY)


# ─── Knowledge Base ───────────────────────────────────────
PLATFORM_KNOWLEDGE = """
LIFELINK INDIA — PLATFORM KNOWLEDGE BASE

WHAT IS LIFELINK INDIA?
LifeLink India is an educational prototype of an AI-powered emergency healthcare 
micro-donation platform. It connects verified patients who need expensive life-saving 
treatments with millions of willing donors who can contribute as little as ₹1.

HOW DOES IT WORK?
1. Patient submits medical case with documents
2. AI verifies documents using OCR and Gemini
3. Hospital verifies the case authentically
4. Government officer (simulated) approves the campaign
5. Campaign goes live — citizens can donate ₹1 to any amount
6. Funds are transparently tracked in real-time

WHO CAN DONATE?
Any registered citizen. You can donate ₹1, ₹5, ₹10, ₹20, ₹50, ₹100, or any custom amount via UPI simulation.

IS MY DONATION SAFE?
This is a simulation/prototype — no real money is processed. In a real implementation,
all payments would go through RBI-regulated payment gateways.

HOW ARE PATIENTS VERIFIED?
- AI reads and analyzes all uploaded documents
- Hospital portal verifies patient authenticity
- AI checks for fraud and duplicate cases
- Government officer does final approval

WHAT DISEASES ARE COVERED?
Cancer, heart conditions, kidney failure, liver disease, rare genetic disorders,
neurological conditions, and any life-threatening conditions requiring expensive treatment.

HOW TO REGISTER AS PATIENT?
1. Register with 'patient' role
2. Verify email
3. Create medical case with all documents
4. Wait for AI + Hospital + Government verification

DONATION RECEIPT?
Yes, you receive a PDF donation receipt for every contribution.

LEADERBOARD AND BADGES?
Yes! Top donors get featured on the leaderboard and earn achievement badges
like "Life Saver", "Community Hero", "Critical Donor".

PRIVACY?
Patient identities are protected. Sensitive personal information is masked for donors.

EMERGENCY CASES?
Critical cases marked with 🚨 emergency status. Real-time notifications sent to all donors.

CONTACT?
This is an educational prototype. For queries: demo@lifelinkindia.edu
"""


@dataclass
class ChatMessage:
    role: str  # "user" or "assistant"
    content: str
    language: str = "en"


class LifeLinkChatbot:
    """
    Multilingual AI chatbot with RAG-powered platform knowledge.
    """

    SYSTEM_PROMPT = """You are LifeLink Assistant, the helpful AI chatbot for LifeLink India — 
an AI-powered emergency healthcare micro-donation platform.

Your personality:
- Warm, empathetic, and helpful
- Clear and simple language
- Concise answers (2-4 sentences usually)
- Use emojis sparingly but effectively (❤️ 🏥 💊 💰)

Your capabilities:
- Explain how the platform works
- Help users donate
- Explain medical terms in simple language
- Guide patients through the application process
- Answer questions about campaigns and cases
- Support in English, Hindi, and Telugu

IMPORTANT RULES:
- Never provide real medical advice
- Never promise real financial transactions
- Always clarify this is an educational prototype
- If asked about government affiliation, clarify we are NOT affiliated with the Government of India
- Be empathetic when discussing patient situations

PLATFORM KNOWLEDGE:
{knowledge}

LANGUAGE INSTRUCTIONS:
- If user writes in Hindi (Devanagari script), respond in Hindi
- If user writes in Telugu, respond in Telugu
- Otherwise respond in English
- You can mix languages naturally if user does so
"""

    def __init__(self):
        self.model = genai.GenerativeModel(settings.GEMINI_FLASH_MODEL)

    def _detect_language(self, text: str) -> str:
        """Simple language detection based on script."""
        hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097F')
        telugu_chars = sum(1 for c in text if '\u0C00' <= c <= '\u0C7F')

        if hindi_chars > 2:
            return "hi"
        elif telugu_chars > 2:
            return "te"
        return "en"

    async def chat(
        self,
        user_message: str,
        conversation_history: Optional[List[ChatMessage]] = None,
        patient_context: Optional[dict] = None,
    ) -> dict:
        """
        Process a user message and return AI response.

        Returns:
            dict: {response, language, suggestions}
        """
        try:
            detected_lang = self._detect_language(user_message)

            # Build conversation context
            history = []
            if conversation_history:
                for msg in conversation_history[-6:]:  # Last 3 exchanges
                    role = "user" if msg.role == "user" else "model"
                    history.append({"role": role, "parts": [msg.content]})

            # Add patient context if available
            context_addon = ""
            if patient_context:
                context_addon = f"""
CURRENT PATIENT CONTEXT (if user is a patient asking about their case):
- Disease: {patient_context.get('disease_name', 'N/A')}
- Status: {patient_context.get('status', 'N/A')}
- Case Progress: {patient_context.get('progress', 'N/A')}%
"""

            # Build system prompt
            system_prompt = self.SYSTEM_PROMPT.format(
                knowledge=PLATFORM_KNOWLEDGE + context_addon
            )

            # Create chat session
            chat_session = self.model.start_chat(history=history)

            # Prepare full message with system context on first message
            full_message = user_message
            if not conversation_history:
                full_message = f"[SYSTEM: {system_prompt}]\n\nUser: {user_message}"

            response = chat_session.send_message(
                full_message,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=512,
                )
            )

            # Generate contextual suggestions
            suggestions = self._get_suggestions(user_message, detected_lang)

            return {
                "response": response.text,
                "language": detected_lang,
                "suggestions": suggestions,
                "model": settings.GEMINI_FLASH_MODEL,
            }

        except Exception as e:
            logger.error(f"Chatbot error: {e}")
            return {
                "response": self._fallback_response(user_message),
                "language": "en",
                "suggestions": ["How do I donate?", "How does AI verification work?"],
                "error": str(e),
            }

    def _get_suggestions(self, message: str, lang: str) -> List[str]:
        """Return contextual quick reply suggestions."""
        message_lower = message.lower()

        if "donat" in message_lower:
            return ["How to donate ₹1?", "UPI payment help", "Download donation receipt"]
        elif "patient" in message_lower or "case" in message_lower:
            return ["How to create a case?", "What documents are needed?", "Track my case"]
        elif "verif" in message_lower or "ai" in message_lower:
            return ["How does AI work?", "How long does verification take?"]
        elif "fraud" in message_lower:
            return ["How do you detect fraud?", "Is my donation safe?"]
        else:
            return [
                "How does the platform work?",
                "How to donate?",
                "How to register as patient?",
            ]

    def _fallback_response(self, message: str) -> str:
        """Fallback when AI is unavailable."""
        return (
            "I'm having trouble connecting right now. "
            "Please visit our Help Center or contact demo@lifelinkindia.edu. "
            "You can still browse campaigns and donate! ❤️"
        )


# Singleton
chatbot = LifeLinkChatbot()
