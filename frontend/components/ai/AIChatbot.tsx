"use client";

/**
 * LifeLink India — AI Floating Chatbot Widget
 * ==============================================
 * Gemini-powered multilingual chatbot with
 * conversation history and smart suggestions.
 */

import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { MessageCircle, X, Send, Loader2, Globe } from "lucide-react";

interface Message {
  role: "user" | "assistant";
  content: string;
  language?: string;
  suggestions?: string[];
}

const QUICK_STARTERS = [
  "How does LifeLink work?",
  "How do I donate?",
  "How are patients verified?",
  "मुझे दान कैसे करना है?", // Hindi
];

export function AIChatbot() {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: "Namaste! 🙏 I'm LifeLink Assistant. I can help you understand the platform, explain medical terms, or guide you through donating. How can I help you today?\n\nमैं हिंदी, English, और Telugu में बात कर सकता हूँ!",
      suggestions: QUICK_STARTERS,
    },
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (isOpen) {
      setUnreadCount(0);
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, isOpen]);

  const sendMessage = async (text: string) => {
    if (!text.trim() || isLoading) return;

    const userMessage: Message = { role: "user", content: text };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      // Call the AI chatbot API
      const res = await fetch("/api/v1/ai/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text,
          conversation_history: messages.slice(-6).map((m) => ({
            role: m.role,
            content: m.content,
          })),
        }),
      }).catch(() => null);

      let responseText = "";
      let suggestions: string[] = [];

      if (res?.ok) {
        const data = await res.json();
        responseText = data.response;
        suggestions = data.suggestions || [];
      } else {
        // Fallback demo responses
        responseText = getDemoResponse(text);
        suggestions = ["How do I donate?", "How does AI verification work?", "Track my case"];
      }

      const aiMessage: Message = {
        role: "assistant",
        content: responseText,
        suggestions,
      };
      setMessages((prev) => [...prev, aiMessage]);

      if (!isOpen) setUnreadCount((c) => c + 1);
    } finally {
      setIsLoading(false);
    }
  };

  const getDemoResponse = (text: string): string => {
    const lower = text.toLowerCase();
    if (lower.includes("donat")) return "You can donate ₹1, ₹5, ₹10, or any amount via UPI simulation! 💸\n\nSteps:\n1. Browse verified campaigns\n2. Click 'Donate Now'\n3. Select amount\n4. Pay via UPI QR or card simulation\n5. Get instant PDF receipt ✅\n\nYour donation is completely transparent and tracked in real-time!";
    if (lower.includes("how") && lower.includes("work")) return "LifeLink India works in 6 steps:\n1. 📄 Patient uploads medical documents\n2. 🤖 AI verifies using Gemini + OCR\n3. 🏥 Hospital authenticates the case\n4. 🏛️ Government officer approves (simulated)\n5. 💸 Public donates micro-amounts\n6. ❤️ Life is saved!\n\nEvery step is transparent and AI-monitored.";
    if (lower.includes("verif")) return "Our AI verification pipeline has 3 layers:\n\n🤖 **AI Analysis**: EasyOCR extracts text → Gemini analyzes → Confidence score generated\n🔍 **Fraud Detection**: FAISS finds duplicates → OpenCV checks image tampering → Fraud score 0-100\n⚡ **Priority Scoring**: Age, disease, deadline, income → Critical/High/Medium/Low priority";
    if (lower.includes("दान") || lower.includes("कैसे")) return "आप ₹1 से लेकर किसी भी राशि का दान कर सकते हैं! 💸\n\nकदम:\n1. अभियान देखें\n2. 'दान करें' पर क्लिक करें\n3. राशि चुनें\n4. UPI से भुगतान करें\n5. रसीद डाउनलोड करें ✅";
    return "Thank you for your question! LifeLink India is an educational prototype demonstrating AI-powered healthcare donation. Every rupee makes a difference! ❤️\n\nPlease visit our Help Center for detailed information, or try asking me about specific features!";
  };

  return (
    <>
      {/* Floating Button */}
      <motion.button
        onClick={() => setIsOpen(true)}
        className={`fixed bottom-6 right-6 z-50 w-14 h-14 rounded-full flex items-center justify-center shadow-lg ${isOpen ? "hidden" : ""}`}
        style={{ background: "linear-gradient(135deg, #667eea, #764ba2)" }}
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
        animate={{ boxShadow: ["0 0 0 0 rgba(99, 102, 241, 0.5)", "0 0 0 12px rgba(99, 102, 241, 0)", "0 0 0 0 rgba(99, 102, 241, 0)"] }}
        transition={{ duration: 2, repeat: Infinity }}
      >
        <MessageCircle className="w-6 h-6 text-white" />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 w-5 h-5 bg-red-500 text-white text-xs rounded-full flex items-center justify-center font-bold">
            {unreadCount}
          </span>
        )}
      </motion.button>

      {/* Chat Window */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, scale: 0.8, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.8, y: 20 }}
            transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
            className="fixed bottom-6 right-6 z-50 w-96 h-[600px] flex flex-col rounded-2xl overflow-hidden shadow-2xl border border-[var(--color-border)]"
            style={{ background: "var(--color-bg-secondary)" }}
          >
            {/* Header */}
            <div className="flex items-center justify-between p-4 border-b border-[var(--color-border)]"
              style={{ background: "linear-gradient(135deg, #1a1a3e, #2d1b69)" }}>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl flex items-center justify-center"
                  style={{ background: "linear-gradient(135deg, #667eea, #764ba2)" }}>
                  <span className="text-xl">🤖</span>
                </div>
                <div>
                  <div className="text-white font-bold text-sm">LifeLink Assistant</div>
                  <div className="flex items-center gap-1.5 text-xs text-white/50">
                    <Globe className="w-3 h-3" /> EN · HI · TE
                    <span className="flex items-center gap-1 ml-2">
                      <span className="w-1.5 h-1.5 bg-green-400 rounded-full animate-pulse" />
                      <span className="text-green-400">Online</span>
                    </span>
                  </div>
                </div>
              </div>
              <button onClick={() => setIsOpen(false)} className="text-white/50 hover:text-white transition-colors">
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {messages.map((msg, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.05 }}
                >
                  {msg.role === "assistant" ? (
                    <div className="space-y-3">
                      <div className="flex items-start gap-2">
                        <div className="w-7 h-7 rounded-lg flex items-center justify-center text-sm flex-shrink-0"
                          style={{ background: "linear-gradient(135deg, #667eea, #764ba2)" }}>🤖</div>
                        <div className="chat-bubble-ai">
                          <p className="text-sm leading-relaxed whitespace-pre-line">{msg.content}</p>
                        </div>
                      </div>
                      {msg.suggestions && msg.suggestions.length > 0 && (
                        <div className="pl-9 flex flex-wrap gap-2">
                          {msg.suggestions.map((s) => (
                            <button
                              key={s}
                              onClick={() => sendMessage(s)}
                              className="text-xs px-3 py-1.5 rounded-full border border-[var(--color-border-strong)] bg-[var(--color-bg-tertiary)] hover:border-indigo-500/50 hover:text-indigo-400 transition-all"
                            >
                              {s}
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="flex justify-end">
                      <div className="chat-bubble-user">
                        <p className="text-sm leading-relaxed">{msg.content}</p>
                      </div>
                    </div>
                  )}
                </motion.div>
              ))}

              {isLoading && (
                <div className="flex items-center gap-2 pl-9">
                  <div className="chat-bubble-ai flex items-center gap-2 py-3">
                    <Loader2 className="w-4 h-4 animate-spin text-indigo-400" />
                    <span className="text-sm text-[var(--color-text-muted)]">Thinking...</span>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <div className="p-4 border-t border-[var(--color-border)]">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage(input)}
                  placeholder="Ask in English, हिंदी, or Telugu..."
                  className="input-premium py-3 text-sm flex-1"
                />
                <motion.button
                  onClick={() => sendMessage(input)}
                  disabled={!input.trim() || isLoading}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  className="btn-primary py-3 px-4 disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  <Send className="w-4 h-4" />
                </motion.button>
              </div>
              <p className="text-center text-[10px] text-[var(--color-text-muted)] mt-2">
                Powered by Google Gemini · Educational prototype
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
