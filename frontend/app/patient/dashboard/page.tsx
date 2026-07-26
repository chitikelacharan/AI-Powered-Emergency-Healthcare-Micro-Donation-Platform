"use client";

/**
 * LifeLink India — Patient Dashboard
 * =====================================
 * Case tracking, AI report viewer, document upload,
 * and approval pipeline progress tracker.
 */

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Link from "next/link";
import {
  FileText, Upload, CheckCircle, Clock, AlertTriangle,
  Home, Settings, Bell, LogOut, ChevronRight, Zap,
  Shield, Heart, TrendingUp, X, Menu
} from "lucide-react";

// ─── Pipeline Steps ───────────────────────────────────────
const PIPELINE_STEPS = [
  { id: 1, label: "Documents Uploaded", icon: "📄", desc: "Medical reports, hospital estimate, income certificate" },
  { id: 2, label: "AI Verification", icon: "🤖", desc: "OCR extraction, fraud check, confidence scoring" },
  { id: 3, label: "Hospital Review", icon: "🏥", desc: "Treating hospital authenticates your documents" },
  { id: 4, label: "Government Approval", icon: "🏛️", desc: "Authorized officer reviews and approves" },
  { id: 5, label: "Campaign Live", icon: "🎯", desc: "Public can donate to your campaign" },
];

function ProgressPipeline({ currentStep }: { currentStep: number }) {
  return (
    <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-2xl p-6">
      <h2 className="font-bold text-lg mb-6">Verification Pipeline</h2>
      <div className="space-y-0">
        {PIPELINE_STEPS.map((step, i) => {
          const isDone = currentStep > step.id;
          const isCurrent = currentStep === step.id;
          const isPending = currentStep < step.id;

          return (
            <div key={step.id} className="flex gap-4">
              {/* Step indicator */}
              <div className="flex flex-col items-center">
                <motion.div
                  animate={isCurrent ? { scale: [1, 1.15, 1] } : {}}
                  transition={{ duration: 1.5, repeat: Infinity }}
                  className={`w-10 h-10 rounded-full flex items-center justify-center text-lg border-2 ${
                    isDone
                      ? "bg-green-500/20 border-green-500 text-green-400"
                      : isCurrent
                      ? "bg-indigo-500/20 border-indigo-500 text-indigo-400"
                      : "bg-[var(--color-bg-secondary)] border-[var(--color-border)] text-[var(--color-text-muted)]"
                  }`}
                >
                  {isDone ? <CheckCircle className="w-5 h-5 text-green-400" /> : step.icon}
                </motion.div>
                {i < PIPELINE_STEPS.length - 1 && (
                  <div className={`w-0.5 h-8 mt-1 rounded-full ${isDone ? "bg-green-500/40" : "bg-[var(--color-border)]"}`} />
                )}
              </div>

              {/* Step content */}
              <div className="pb-6 flex-1">
                <div className={`font-semibold text-sm ${isDone ? "text-green-400" : isCurrent ? "text-indigo-400" : "text-[var(--color-text-muted)]"}`}>
                  {step.label}
                  {isCurrent && (
                    <span className="ml-2 inline-flex items-center gap-1 text-xs bg-indigo-500/10 border border-indigo-500/20 px-2 py-0.5 rounded-full">
                      <span className="w-1.5 h-1.5 bg-indigo-400 rounded-full animate-pulse" />
                      In Progress
                    </span>
                  )}
                  {isDone && <span className="ml-2 text-xs text-green-500">✓ Complete</span>}
                </div>
                <div className="text-xs text-[var(--color-text-muted)] mt-0.5">{step.desc}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function AIReportCard() {
  return (
    <div className="bg-[var(--color-bg-card)] border border-indigo-500/20 rounded-2xl p-6">
      <div className="flex items-center justify-between mb-5">
        <h2 className="font-bold text-lg flex items-center gap-2">
          <Zap className="w-5 h-5 text-indigo-400" />
          AI Analysis Report
        </h2>
        <span className="text-xs bg-green-500/10 text-green-400 border border-green-500/20 px-2 py-1 rounded-full font-semibold flex items-center gap-1">
          <CheckCircle className="w-3 h-3" /> 94% Confidence
        </span>
      </div>

      <div className="space-y-3">
        {[
          { label: "Disease Detected", value: "Acute Lymphoblastic Leukemia", icon: "🩺" },
          { label: "Hospital Verified", value: "Tata Memorial Centre, Mumbai", icon: "🏥" },
          { label: "Doctor Found", value: "Dr. Suresh Advani, MD (Oncology)", icon: "👨‍⚕️" },
          { label: "Cost Verified", value: "₹42,00,000 (matches estimate)", icon: "💰" },
          { label: "Priority Score", value: "88/100 — CRITICAL", icon: "⚡" },
          { label: "Survival Estimate", value: "6-12 months without treatment", icon: "⏰" },
        ].map(({ label, value, icon }) => (
          <div key={label} className="flex items-start gap-3 p-3 rounded-xl bg-[var(--color-bg-secondary)]">
            <span className="text-xl flex-shrink-0">{icon}</span>
            <div>
              <div className="text-xs text-[var(--color-text-muted)] mb-0.5">{label}</div>
              <div className="text-sm font-medium">{value}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Fraud Check */}
      <div className="mt-4 p-4 rounded-xl bg-green-500/5 border border-green-500/20">
        <div className="flex items-center gap-2 mb-1">
          <Shield className="w-4 h-4 text-green-400" />
          <span className="text-sm font-semibold text-green-400">Fraud Check Passed</span>
        </div>
        <div className="text-xs text-[var(--color-text-muted)]">
          Fraud Score: 8/100 (Very Low Risk) • No duplicate cases detected • Images authentic
        </div>
      </div>
    </div>
  );
}

function UploadSection() {
  const docs = [
    { name: "Diagnosis Report", status: "uploaded", required: true },
    { name: "Hospital Estimate", status: "uploaded", required: true },
    { name: "Doctor's Prescription", status: "uploaded", required: true },
    { name: "Income Certificate", status: "uploaded", required: true },
    { name: "ID Proof (Aadhaar)", status: "uploaded", required: true },
    { name: "Lab Reports", status: "pending", required: false },
  ];

  return (
    <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-2xl p-6">
      <h2 className="font-bold text-lg mb-5 flex items-center gap-2">
        <FileText className="w-5 h-5 text-blue-400" />
        Uploaded Documents
      </h2>
      <div className="space-y-2">
        {docs.map((doc) => (
          <div key={doc.name} className="flex items-center justify-between p-3 rounded-xl bg-[var(--color-bg-secondary)]">
            <div className="flex items-center gap-3">
              <span className={`w-2 h-2 rounded-full ${doc.status === "uploaded" ? "bg-green-400" : "bg-amber-400"}`} />
              <span className="text-sm font-medium">{doc.name}</span>
              {doc.required && <span className="text-[10px] text-red-400 font-semibold">REQUIRED</span>}
            </div>
            {doc.status === "uploaded" ? (
              <span className="text-green-400 text-xs flex items-center gap-1">
                <CheckCircle className="w-3 h-3" /> Uploaded
              </span>
            ) : (
              <button className="text-blue-400 text-xs flex items-center gap-1 hover:text-blue-300">
                <Upload className="w-3 h-3" /> Upload
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default function PatientDashboard() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const currentStep = 3; // Hospital review stage

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className={`sidebar z-50 ${sidebarOpen ? "open" : ""} flex flex-col`}>
        <div className="p-6 border-b border-[var(--color-border)] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl flex items-center justify-center"
              style={{ background: "linear-gradient(135deg, #667eea, #f43f5e)" }}>
              <Heart className="w-4 h-4 text-white fill-white" />
            </div>
            <div>
              <span className="font-bold text-sm block">LifeLink India</span>
              <span className="text-[10px] text-green-400 font-semibold uppercase tracking-wider">Patient Portal</span>
            </div>
          </div>
          <button onClick={() => setSidebarOpen(false)} className="lg:hidden">
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 p-2 mt-2">
          {[
            { icon: Home, label: "My Dashboard", href: "/patient/dashboard", active: true },
            { icon: FileText, label: "My Case", href: "/patient/case" },
            { icon: Upload, label: "Upload Documents", href: "/patient/upload" },
            { icon: TrendingUp, label: "Donation Progress", href: "/patient/progress" },
            { icon: Bell, label: "Notifications", href: "/patient/notifications" },
            { icon: Settings, label: "Profile", href: "/patient/profile" },
          ].map(({ icon: Icon, label, href, active }) => (
            <Link key={href} href={href}>
              <div className={`sidebar-item ${active ? "active" : ""}`}>
                <Icon className="w-4 h-4 flex-shrink-0" />
                <span className="text-sm">{label}</span>
              </div>
            </Link>
          ))}
        </nav>

        <div className="p-4 border-t border-[var(--color-border)]">
          <Link href="/">
            <div className="sidebar-item text-red-400 hover:bg-red-500/10">
              <LogOut className="w-4 h-4" />
              <span className="text-sm">Sign Out</span>
            </div>
          </Link>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 lg:ml-[260px] overflow-auto">
        <div className="sticky top-0 bg-[var(--color-bg-primary)]/90 backdrop-blur border-b border-[var(--color-border)] px-6 py-4 flex items-center gap-3 z-30">
          <button onClick={() => setSidebarOpen(true)} className="lg:hidden">
            <Menu className="w-5 h-5" />
          </button>
          <div>
            <h1 className="font-bold text-xl">My Medical Case</h1>
            <p className="text-[var(--color-text-muted)] text-xs">Case ID: LI-2026-04521</p>
          </div>
          <div className="ml-auto">
            <span className="priority-badge high">
              🏥 Hospital Review
            </span>
          </div>
        </div>

        <div className="p-6 max-w-5xl mx-auto">
          {/* Alert banner */}
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-6 p-4 rounded-xl bg-blue-500/10 border border-blue-500/20 flex items-start gap-3"
          >
            <Clock className="w-5 h-5 text-blue-400 flex-shrink-0 mt-0.5" />
            <div>
              <div className="font-semibold text-sm text-blue-400">Hospital Review In Progress</div>
              <div className="text-xs text-[var(--color-text-secondary)] mt-0.5">
                Tata Memorial Centre is verifying your documents. Expected: 24-48 hours.
                You'll receive an SMS/email notification once complete.
              </div>
            </div>
          </motion.div>

          <div className="grid lg:grid-cols-2 gap-6">
            <ProgressPipeline currentStep={currentStep} />
            <div className="space-y-6">
              <AIReportCard />
              <UploadSection />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
