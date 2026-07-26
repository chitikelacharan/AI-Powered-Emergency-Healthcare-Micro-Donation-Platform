"use client";

/**
 * LifeLink India — Homepage
 * ========================
 * Premium landing page with:
 *  - Animated hero with live stats counter
 *  - Emergency campaign banner
 *  - Featured campaigns grid
 *  - How it works section
 *  - AI features showcase
 *  - Donation flow preview
 */

import { useState, useEffect, useRef } from "react";
import { motion, useInView, useAnimation, AnimatePresence } from "framer-motion";
import Link from "next/link";
import {
  Heart, Shield, Zap, Users, TrendingUp, AlertTriangle,
  ChevronRight, Star, CheckCircle, Globe, Sparkles,
  ArrowRight, Play, BarChart3, Lock
} from "lucide-react";

// ─── Animation Variants ──────────────────────────────────
const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.6, ease: [0.4, 0, 0.2, 1] } },
};

const fadeIn = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { duration: 0.5 } },
};

const stagger = {
  visible: { transition: { staggerChildren: 0.12 } },
};

// ─── Animated Counter ─────────────────────────────────────
function AnimatedCounter({ end, prefix = "", suffix = "", duration = 2 }: {
  end: number; prefix?: string; suffix?: string; duration?: number;
}) {
  const [count, setCount] = useState(0);
  const ref = useRef(null);
  const inView = useInView(ref, { once: true });

  useEffect(() => {
    if (!inView) return;
    let start = 0;
    const step = end / (duration * 60);
    const timer = setInterval(() => {
      start += step;
      if (start >= end) { setCount(end); clearInterval(timer); }
      else setCount(Math.floor(start));
    }, 1000 / 60);
    return () => clearInterval(timer);
  }, [inView, end, duration]);

  return (
    <span ref={ref} className="stat-number">
      {prefix}{count.toLocaleString("en-IN")}{suffix}
    </span>
  );
}

// ─── Emergency Banner ─────────────────────────────────────
function EmergencyBanner() {
  const [dismissed, setDismissed] = useState(false);

  if (dismissed) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ height: 0, opacity: 0 }}
        animate={{ height: "auto", opacity: 1 }}
        exit={{ height: 0, opacity: 0 }}
        className="emergency-banner mx-4 mt-4 lg:mx-8"
      >
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4 relative z-10">
          <div className="flex items-start gap-3">
            <div className="animate-emergency-pulse">
              <AlertTriangle className="w-6 h-6 text-red-400 mt-0.5 flex-shrink-0" />
            </div>
            <div>
              <div className="flex items-center gap-2 mb-1">
                <span className="text-red-400 font-bold text-sm uppercase tracking-widest">
                  🚨 Emergency Case
                </span>
                <span className="bg-red-500/20 text-red-400 text-xs px-2 py-0.5 rounded-full border border-red-500/30 animate-pulse">
                  CRITICAL
                </span>
              </div>
              <p className="text-white font-semibold text-lg">
                Arjun, 8 years — Acute Leukemia needs ₹42L for Bone Marrow Transplant
              </p>
              <div className="flex items-center gap-4 mt-2">
                <div className="progress-bar flex-1 max-w-xs">
                  <div className="progress-fill emergency" style={{ width: "62%" }} />
                </div>
                <span className="text-red-300 text-sm font-medium">₹26L raised / ₹42L</span>
              </div>
            </div>
          </div>
          <div className="flex items-center gap-3 flex-shrink-0">
            {[1, 5, 10].map((amt) => (
              <Link key={amt} href={`/donate?campaign=demo&amount=${amt}`}>
                <motion.button
                  whileHover={{ scale: 1.08 }}
                  whileTap={{ scale: 0.95 }}
                  className="bg-red-500/20 hover:bg-red-500/40 border border-red-500/40 text-white px-4 py-2 rounded-full text-sm font-bold transition-all"
                >
                  ₹{amt}
                </motion.button>
              </Link>
            ))}
            <Link href="/donate?campaign=demo">
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="btn-emergency text-sm py-2 px-6"
              >
                Donate Now
              </motion.button>
            </Link>
            <button
              onClick={() => setDismissed(true)}
              className="text-gray-400 hover:text-white ml-2 transition-colors"
            >
              ✕
            </button>
          </div>
        </div>
      </motion.div>
    </AnimatePresence>
  );
}

// ─── Navigation ───────────────────────────────────────────
function Navbar() {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handler = () => setScrolled(window.scrollY > 20);
    window.addEventListener("scroll", handler);
    return () => window.removeEventListener("scroll", handler);
  }, []);

  return (
    <motion.nav
      initial={{ y: -80, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.6 }}
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled
          ? "bg-white/10 dark:bg-black/30 backdrop-blur-xl border-b border-white/10"
          : "bg-transparent"
      }`}
    >
      <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-2">
          <motion.div
            className="w-8 h-8 rounded-xl flex items-center justify-center"
            style={{ background: "linear-gradient(135deg, #667eea, #f43f5e)" }}
            whileHover={{ rotate: 10, scale: 1.1 }}
          >
            <Heart className="w-4 h-4 text-white fill-white animate-heartbeat" />
          </motion.div>
          <span className="font-bold text-xl text-white">
            LifeLink <span className="gradient-text-emergency">India</span>
          </span>
        </Link>

        {/* Navigation Links */}
        <div className="hidden md:flex items-center gap-6">
          {[
            { href: "/browse", label: "Campaigns" },
            { href: "/how-it-works", label: "How It Works" },
            { href: "/about", label: "About" },
          ].map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="text-white/80 hover:text-white transition-colors text-sm font-medium"
            >
              {link.label}
            </Link>
          ))}
        </div>

        {/* Auth Buttons */}
        <div className="flex items-center gap-3">
          <Link href="/login">
            <button className="btn-glass text-white text-sm py-2 px-4">Login</button>
          </Link>
          <Link href="/register">
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.98 }}
              className="btn-primary text-sm py-2 px-5"
            >
              Get Started
            </motion.button>
          </Link>
        </div>
      </div>
    </motion.nav>
  );
}

// ─── Hero Section ─────────────────────────────────────────
function HeroSection() {
  return (
    <section className="hero-bg min-h-screen flex items-center pt-20 pb-16 px-6">
      <div className="max-w-7xl mx-auto w-full">
        <div className="grid lg:grid-cols-2 gap-16 items-center">
          {/* Left Content */}
          <motion.div
            variants={stagger}
            initial="hidden"
            animate="visible"
            className="space-y-8"
          >
            {/* Badge */}
            <motion.div variants={fadeUp}>
              <span className="inline-flex items-center gap-2 bg-white/10 backdrop-blur border border-white/20 text-white text-sm px-4 py-2 rounded-full">
                <Sparkles className="w-4 h-4 text-yellow-400" />
                AI-Powered Healthcare Platform
                <span className="bg-green-500/20 text-green-400 text-xs px-2 py-0.5 rounded-full border border-green-500/30">
                  Educational Prototype
                </span>
              </span>
            </motion.div>

            {/* Headline */}
            <motion.div variants={fadeUp}>
              <h1 className="text-5xl lg:text-7xl font-bold text-white leading-tight"
                  style={{ fontFamily: "var(--font-jakarta)" }}>
                Every ₹1
                <br />
                <span className="gradient-text-emergency">Can Save</span>
                <br />
                A Life
              </h1>
            </motion.div>

            {/* Subtext */}
            <motion.p variants={fadeUp} className="text-white/70 text-xl leading-relaxed max-w-lg">
              AI-verified patients. Transparent donations. Real-time tracking.
              Help critically ill patients access life-saving treatment through
              <strong className="text-white"> micro-donations</strong>.
            </motion.p>

            {/* CTA Buttons */}
            <motion.div variants={fadeUp} className="flex flex-wrap gap-4">
              <Link href="/browse">
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.97 }}
                  className="btn-emergency text-base py-4 px-8"
                >
                  <Heart className="w-5 h-5 fill-white" />
                  Donate Now
                  <ChevronRight className="w-5 h-5" />
                </motion.button>
              </Link>
              <Link href="/register?role=patient">
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.97 }}
                  className="btn-glass text-white text-base py-4 px-8"
                >
                  Apply for Help
                </motion.button>
              </Link>
            </motion.div>

            {/* Trust indicators */}
            <motion.div
              variants={fadeUp}
              className="flex items-center gap-6 flex-wrap"
            >
              {[
                { icon: Shield, text: "AI Verified Cases" },
                { icon: Lock, text: "Secure Payments" },
                { icon: CheckCircle, text: "Transparent Tracking" },
              ].map(({ icon: Icon, text }) => (
                <div key={text} className="flex items-center gap-2 text-white/60 text-sm">
                  <Icon className="w-4 h-4 text-green-400" />
                  {text}
                </div>
              ))}
            </motion.div>
          </motion.div>

          {/* Right — Stats Card */}
          <motion.div
            initial={{ opacity: 0, x: 60 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8, delay: 0.3 }}
            className="hidden lg:block"
          >
            <div className="glass-card p-8 space-y-6">
              <div className="flex items-center justify-between">
                <h3 className="text-white font-semibold text-lg">Live Platform Stats</h3>
                <span className="flex items-center gap-1.5 text-green-400 text-sm">
                  <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
                  Live
                </span>
              </div>

              <div className="grid grid-cols-2 gap-4">
                {[
                  { label: "Lives Impacted", value: 2847, suffix: "" },
                  { label: "Total Raised", value: 4, prefix: "₹", suffix: "Cr+" },
                  { label: "Active Campaigns", value: 143, suffix: "" },
                  { label: "Avg Donation", value: 47, prefix: "₹", suffix: "" },
                ].map(({ label, value, prefix, suffix }) => (
                  <div key={label} className="bg-white/5 rounded-xl p-4">
                    <AnimatedCounter end={value} prefix={prefix || ""} suffix={suffix || ""} />
                    <p className="text-white/50 text-sm mt-1">{label}</p>
                  </div>
                ))}
              </div>

              {/* Mini donation flow preview */}
              <div className="border-t border-white/10 pt-4">
                <p className="text-white/60 text-sm mb-3">Quick Donate</p>
                <div className="flex gap-2 flex-wrap">
                  {[1, 5, 10, 50, 100].map((amt) => (
                    <Link key={amt} href={`/browse`}>
                      <motion.button
                        whileHover={{ scale: 1.1 }}
                        whileTap={{ scale: 0.95 }}
                        className="donation-pill text-sm py-2 px-4 border-white/20 text-white bg-white/10 hover:bg-white/20"
                      >
                        ₹{amt}
                      </motion.button>
                    </Link>
                  ))}
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}

// ─── How It Works ─────────────────────────────────────────
function HowItWorks() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-100px" });

  const steps = [
    {
      step: "01",
      icon: "🏥",
      title: "Patient Applies",
      description: "Patients with life-threatening conditions submit their case with medical documents, reports, and hospital estimates.",
      color: "from-blue-500 to-violet-500",
    },
    {
      step: "02",
      icon: "🤖",
      title: "AI Verifies",
      description: "Our AI (powered by Gemini) reads OCR-extracted documents, checks for fraud, calculates an urgency score, and generates a confidence rating.",
      color: "from-violet-500 to-pink-500",
    },
    {
      step: "03",
      icon: "🏨",
      title: "Hospital Reviews",
      description: "The treating hospital verifies patient details and authenticates the medical documents through our hospital portal.",
      color: "from-pink-500 to-red-500",
    },
    {
      step: "04",
      icon: "🏛️",
      title: "Government Approves",
      description: "A simulated government officer reviews the AI + hospital-verified case and publishes it as an active campaign.",
      color: "from-red-500 to-orange-500",
    },
    {
      step: "05",
      icon: "💸",
      title: "Public Donates",
      description: "Citizens donate ₹1, ₹5, ₹10, or any amount via UPI simulation. Every rupee is tracked in real-time.",
      color: "from-orange-500 to-yellow-500",
    },
    {
      step: "06",
      icon: "❤️",
      title: "Life Saved",
      description: "Once the goal is reached, funds are transferred to the hospital. Patient receives treatment. Donor gets receipt.",
      color: "from-yellow-500 to-green-500",
    },
  ];

  return (
    <section ref={ref} className="py-24 px-6 bg-[var(--color-bg-secondary)]">
      <div className="max-w-7xl mx-auto">
        <motion.div
          initial="hidden"
          animate={inView ? "visible" : "hidden"}
          variants={stagger}
          className="text-center mb-16"
        >
          <motion.span variants={fadeUp} className="text-sm font-semibold text-indigo-400 uppercase tracking-widest">
            The Process
          </motion.span>
          <motion.h2 variants={fadeUp} className="text-4xl lg:text-5xl font-bold mt-3"
            style={{ fontFamily: "var(--font-jakarta)" }}>
            How <span className="gradient-text-brand">LifeLink Works</span>
          </motion.h2>
          <motion.p variants={fadeUp} className="text-[var(--color-text-secondary)] text-xl mt-4 max-w-2xl mx-auto">
            A transparent, AI-powered pipeline from patient application to life saved.
          </motion.p>
        </motion.div>

        <motion.div
          initial="hidden"
          animate={inView ? "visible" : "hidden"}
          variants={stagger}
          className="grid md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          {steps.map((step) => (
            <motion.div
              key={step.step}
              variants={fadeUp}
              whileHover={{ y: -8, transition: { duration: 0.25 } }}
              className="relative bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-2xl p-6 group cursor-default"
            >
              <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${step.color} flex items-center justify-center text-2xl mb-4 group-hover:scale-110 transition-transform`}>
                {step.icon}
              </div>
              <span className={`text-5xl font-black bg-gradient-to-br ${step.color} bg-clip-text text-transparent opacity-20 absolute top-4 right-6`}>
                {step.step}
              </span>
              <h3 className="text-lg font-bold mb-2">{step.title}</h3>
              <p className="text-[var(--color-text-secondary)] text-sm leading-relaxed">{step.description}</p>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}

// ─── AI Features ──────────────────────────────────────────
function AIFeatures() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-100px" });

  const features = [
    {
      icon: <BarChart3 className="w-6 h-6" />,
      title: "Medical Report Analysis",
      desc: "EasyOCR + Gemini extracts disease, hospital, doctor, treatment cost from uploaded documents with confidence scoring.",
      badge: "Gemini Pro",
    },
    {
      icon: <Shield className="w-6 h-6" />,
      title: "AI Fraud Detection",
      desc: "FAISS vector similarity for duplicate detection. OpenCV ELA for image tampering. Multi-factor fraud score 0–100.",
      badge: "FAISS + OpenCV",
    },
    {
      icon: <Zap className="w-6 h-6" />,
      title: "Emergency Priority Engine",
      desc: "Scores cases on age, disease severity, treatment deadline, income ratio, and survival probability. Assigns Critical/High/Medium/Low.",
      badge: "Gemini Flash",
    },
    {
      icon: <Globe className="w-6 h-6" />,
      title: "Multilingual Chatbot",
      desc: "Conversational AI in English, Hindi, and Telugu. RAG-powered with platform knowledge base. Explains diseases, guides donors.",
      badge: "LangChain + RAG",
    },
    {
      icon: <TrendingUp className="w-6 h-6" />,
      title: "Donation Analytics",
      desc: "ML-powered donation trend prediction. Campaign success probability. State-wise heatmaps. Daily/monthly forecasting.",
      badge: "scikit-learn",
    },
    {
      icon: <Users className="w-6 h-6" />,
      title: "Smart Recommendations",
      desc: "AI recommends the best-fit hospitals based on patient's disease, location, and urgency. Matching algorithm powered by Gemini.",
      badge: "Embeddings",
    },
  ];

  return (
    <section ref={ref} className="py-24 px-6">
      <div className="max-w-7xl mx-auto">
        <motion.div
          initial="hidden"
          animate={inView ? "visible" : "hidden"}
          variants={stagger}
          className="text-center mb-16"
        >
          <motion.span variants={fadeUp} className="text-sm font-semibold text-pink-400 uppercase tracking-widest">
            Powered by AI
          </motion.span>
          <motion.h2 variants={fadeUp} className="text-4xl lg:text-5xl font-bold mt-3"
            style={{ fontFamily: "var(--font-jakarta)" }}>
            AI at Every
            <span className="gradient-text-emergency"> Step</span>
          </motion.h2>
          <motion.p variants={fadeUp} className="text-[var(--color-text-secondary)] text-xl mt-4 max-w-2xl mx-auto">
            Not just a donation form. An intelligent system that verifies, prioritizes,
            and maximizes impact.
          </motion.p>
        </motion.div>

        <motion.div
          initial="hidden"
          animate={inView ? "visible" : "hidden"}
          variants={stagger}
          className="grid md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          {features.map((feat) => (
            <motion.div
              key={feat.title}
              variants={fadeUp}
              whileHover={{ y: -6, transition: { duration: 0.2 } }}
              className="p-6 rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg-card)] group"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-indigo-500/20 to-purple-500/20 border border-indigo-500/20 flex items-center justify-center text-indigo-400 group-hover:from-indigo-500/30 transition-all">
                  {feat.icon}
                </div>
                <span className="text-xs px-2 py-1 rounded-full bg-purple-500/10 text-purple-400 border border-purple-500/20 font-medium">
                  {feat.badge}
                </span>
              </div>
              <h3 className="font-bold text-lg mb-2">{feat.title}</h3>
              <p className="text-[var(--color-text-secondary)] text-sm leading-relaxed">{feat.desc}</p>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}

// ─── CTA Section ──────────────────────────────────────────
function CTASection() {
  return (
    <section className="py-24 px-6">
      <div className="max-w-4xl mx-auto text-center">
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="relative overflow-hidden rounded-3xl p-16"
          style={{ background: "var(--gradient-hero)" }}
        >
          {/* Background glow */}
          <div className="absolute inset-0 opacity-30" style={{
            background: "radial-gradient(ellipse at 50% 50%, rgba(99, 102, 241, 0.5) 0%, transparent 70%)"
          }} />
          <div className="relative z-10">
            <div className="text-5xl mb-6 animate-heartbeat">❤️</div>
            <h2 className="text-4xl lg:text-5xl font-bold text-white mb-6"
              style={{ fontFamily: "var(--font-jakarta)" }}>
              Your ₹1 Can Be
              <br />
              <span className="gradient-text-emergency">Someone's Everything</span>
            </h2>
            <p className="text-white/70 text-lg mb-10 max-w-2xl mx-auto">
              Join lakhs of Indians who believe that healthcare shouldn't be a luxury.
              Together, we can make life-saving treatment accessible to all.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/browse">
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.97 }}
                  className="btn-emergency text-lg py-4 px-10"
                >
                  <Heart className="w-5 h-5 fill-white" />
                  Browse Campaigns
                  <ArrowRight className="w-5 h-5" />
                </motion.button>
              </Link>
              <Link href="/register?role=patient">
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  className="btn-glass text-white text-lg py-4 px-10"
                >
                  Need Medical Help?
                </motion.button>
              </Link>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}

// ─── Footer ───────────────────────────────────────────────
function Footer() {
  return (
    <footer className="border-t border-[var(--color-border)] py-12 px-6">
      <div className="max-w-7xl mx-auto">
        <div className="flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-lg flex items-center justify-center"
              style={{ background: "linear-gradient(135deg, #667eea, #f43f5e)" }}>
              <Heart className="w-3 h-3 text-white fill-white" />
            </div>
            <span className="font-bold text-lg">LifeLink India</span>
          </div>
          <p className="text-[var(--color-text-muted)] text-sm text-center">
            ⚠️ <strong>Educational Prototype Only.</strong> Not affiliated with Government of India.
            No real payments. No real government data.
          </p>
          <div className="flex gap-4 text-sm text-[var(--color-text-muted)]">
            <Link href="/privacy" className="hover:text-[var(--color-text-primary)] transition-colors">Privacy</Link>
            <Link href="/terms" className="hover:text-[var(--color-text-primary)] transition-colors">Terms</Link>
            <Link href="/about" className="hover:text-[var(--color-text-primary)] transition-colors">About</Link>
          </div>
        </div>
      </div>
    </footer>
  );
}

// ─── Main Page ────────────────────────────────────────────
export default function HomePage() {
  return (
    <div className="min-h-screen">
      <Navbar />
      <EmergencyBanner />
      <HeroSection />
      <HowItWorks />
      <AIFeatures />
      <CTASection />
      <Footer />
    </div>
  );
}
