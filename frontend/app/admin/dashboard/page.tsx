"use client";

/**
 * LifeLink India — Admin Dashboard
 * ==================================
 * Full management panel with analytics, system monitoring,
 * user management, and AI module status.
 */

import { useState } from "react";
import { motion } from "framer-motion";
import Link from "next/link";
import {
  Users, Heart, BarChart3, Shield, Settings, Bell,
  Activity, TrendingUp, AlertTriangle, CheckCircle,
  Database, Cpu, Globe, Home, LogOut, Menu, X,
  FileText, Hospital, Award
} from "lucide-react";

function AdminSidebar({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  const sections = [
    {
      title: "Overview",
      items: [
        { icon: Home, label: "Dashboard", href: "/admin/dashboard", active: true },
        { icon: BarChart3, label: "Analytics", href: "/admin/analytics" },
        { icon: Activity, label: "System Health", href: "/admin/health" },
      ],
    },
    {
      title: "Management",
      items: [
        { icon: Users, label: "Users", href: "/admin/users" },
        { icon: Hospital, label: "Hospitals", href: "/admin/hospitals" },
        { icon: Heart, label: "Campaigns", href: "/admin/campaigns" },
        { icon: FileText, label: "Donations", href: "/admin/donations" },
      ],
    },
    {
      title: "AI & Security",
      items: [
        { icon: Cpu, label: "AI Monitor", href: "/admin/ai" },
        { icon: Shield, label: "Fraud Reports", href: "/admin/fraud" },
        { icon: FileText, label: "Audit Logs", href: "/admin/audit" },
        { icon: Settings, label: "Settings", href: "/admin/settings" },
      ],
    },
  ];

  return (
    <>
      {isOpen && (
        <div className="fixed inset-0 bg-black/50 z-40 lg:hidden" onClick={onClose} />
      )}
      <aside className={`sidebar z-50 ${isOpen ? "open" : ""} flex flex-col`}
        style={{ background: "var(--color-bg-secondary)" }}>
        <div className="p-6 border-b border-[var(--color-border)] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl flex items-center justify-center"
              style={{ background: "linear-gradient(135deg, #667eea, #f43f5e)" }}>
              <Heart className="w-4 h-4 text-white fill-white" />
            </div>
            <div>
              <span className="font-bold text-sm block">LifeLink India</span>
              <span className="text-[10px] text-red-400 font-semibold uppercase tracking-wider">Admin Panel</span>
            </div>
          </div>
          <button onClick={onClose} className="lg:hidden">
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 p-2 overflow-y-auto">
          {sections.map(({ title, items }) => (
            <div key={title} className="mt-4 mb-2">
              <div className="px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-[var(--color-text-muted)]">
                {title}
              </div>
              {items.map(({ icon: Icon, label, href, active }) => (
                <Link key={href} href={href}>
                  <div className={`sidebar-item ${active ? "active" : ""}`}>
                    <Icon className="w-4 h-4 flex-shrink-0" />
                    <span className="text-sm">{label}</span>
                  </div>
                </Link>
              ))}
            </div>
          ))}
        </nav>

        <div className="p-4 border-t border-[var(--color-border)]">
          <div className="p-3 rounded-xl bg-gradient-to-r from-red-500/10 to-orange-500/10 border border-red-500/20 mb-3">
            <div className="text-sm font-semibold">Admin User</div>
            <div className="text-xs text-[var(--color-text-muted)]">admin@lifelinkindia.demo</div>
          </div>
          <Link href="/">
            <div className="sidebar-item text-red-400 hover:text-red-300 hover:bg-red-500/10">
              <LogOut className="w-4 h-4" />
              <span className="text-sm">Sign Out</span>
            </div>
          </Link>
        </div>
      </aside>
    </>
  );
}

function SystemHealthWidget() {
  const services = [
    { name: "FastAPI Backend", status: "online", latency: "12ms", uptime: "99.9%" },
    { name: "PostgreSQL DB", status: "online", latency: "3ms", uptime: "100%" },
    { name: "Redis Cache", status: "online", latency: "1ms", uptime: "100%" },
    { name: "Celery Worker", status: "online", latency: "-", uptime: "99.7%" },
    { name: "AI (Gemini)", status: "online", latency: "850ms", uptime: "99.5%" },
    { name: "WebSocket", status: "online", latency: "5ms", uptime: "99.9%" },
  ];

  return (
    <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-2xl p-6">
      <div className="flex items-center justify-between mb-5">
        <h2 className="font-bold text-lg flex items-center gap-2">
          <Activity className="w-5 h-5 text-green-400" />
          System Health
        </h2>
        <span className="text-xs text-green-400 flex items-center gap-1.5 bg-green-500/10 px-2 py-1 rounded-full border border-green-500/20">
          <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse" />
          All Systems Operational
        </span>
      </div>
      <div className="space-y-2.5">
        {services.map((svc) => (
          <div key={svc.name} className="flex items-center justify-between p-3 rounded-xl bg-[var(--color-bg-secondary)]">
            <div className="flex items-center gap-3">
              <div className={`w-2 h-2 rounded-full ${svc.status === "online" ? "bg-green-400 animate-pulse" : "bg-red-400"}`} />
              <span className="text-sm font-medium">{svc.name}</span>
            </div>
            <div className="flex items-center gap-4 text-xs text-[var(--color-text-muted)]">
              <span>{svc.latency}</span>
              <span className="text-green-400">{svc.uptime}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function AIMonitorWidget() {
  const aiModules = [
    { name: "OCR Pipeline", processed: 1247, success: 1198, failRate: "3.9%", model: "EasyOCR", status: "active" },
    { name: "Medical Analyzer", processed: 892, success: 876, failRate: "1.8%", model: "Gemini Pro", status: "active" },
    { name: "Fraud Detector", processed: 892, success: 880, failRate: "1.3%", model: "FAISS + Gemini", status: "active" },
    { name: "Priority Engine", processed: 892, success: 891, failRate: "0.1%", model: "Gemini Flash", status: "active" },
    { name: "Chatbot", processed: 5632, success: 5590, failRate: "0.7%", model: "Gemini Flash + RAG", status: "active" },
  ];

  return (
    <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-2xl p-6">
      <div className="flex items-center justify-between mb-5">
        <h2 className="font-bold text-lg flex items-center gap-2">
          <Cpu className="w-5 h-5 text-indigo-400" />
          AI Module Monitor
        </h2>
      </div>
      <div className="space-y-3">
        {aiModules.map((mod) => (
          <div key={mod.name} className="p-3 rounded-xl bg-[var(--color-bg-secondary)]">
            <div className="flex items-center justify-between mb-2">
              <div>
                <div className="text-sm font-medium">{mod.name}</div>
                <div className="text-xs text-indigo-400">{mod.model}</div>
              </div>
              <div className="text-right">
                <div className="text-sm font-bold text-green-400">{mod.processed.toLocaleString()} calls</div>
                <div className="text-xs text-red-400">{mod.failRate} fail rate</div>
              </div>
            </div>
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${(mod.success / mod.processed) * 100}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default function AdminDashboard() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const stats = [
    { label: "Total Users", value: "12,847", icon: Users, color: "from-blue-500 to-cyan-500", delta: "+124 today" },
    { label: "Active Campaigns", value: "143", icon: Heart, color: "from-red-500 to-pink-500", delta: "+8 this week" },
    { label: "Total Donated", value: "₹4.2Cr", icon: TrendingUp, color: "from-green-500 to-emerald-500", delta: "+₹45L today" },
    { label: "Fraud Caught", value: "24", icon: Shield, color: "from-amber-500 to-orange-500", delta: "92% accuracy" },
  ];

  const recentActions = [
    { action: "Campaign Approved", user: "Govt Officer Sharma", time: "2 min ago", type: "success" },
    { action: "AI Flagged Fraud", user: "System → Patient #4521", time: "8 min ago", type: "warning" },
    { action: "New Patient Case", user: "Meera Krishnan", time: "15 min ago", type: "info" },
    { action: "Hospital Verified", user: "Apollo Chennai", time: "1 hr ago", type: "success" },
    { action: "Emergency Published", user: "Admin → Arjun's Case", time: "3 hr ago", type: "emergency" },
  ];

  return (
    <div className="flex h-screen overflow-hidden">
      <AdminSidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex-1 lg:ml-[260px] overflow-auto">
        {/* Top Bar */}
        <div className="sticky top-0 bg-[var(--color-bg-primary)]/90 backdrop-blur border-b border-[var(--color-border)] px-6 py-4 flex items-center justify-between z-30">
          <div className="flex items-center gap-3">
            <button onClick={() => setSidebarOpen(true)} className="lg:hidden">
              <Menu className="w-5 h-5" />
            </button>
            <h1 className="text-xl font-bold">Admin Dashboard</h1>
            <span className="text-xs bg-red-500/10 text-red-400 border border-red-500/20 px-2 py-0.5 rounded-full font-semibold">
              RESTRICTED
            </span>
          </div>
          <div className="flex items-center gap-3">
            <button className="relative">
              <Bell className="w-5 h-5 text-[var(--color-text-secondary)]" />
              <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white text-[10px] rounded-full flex items-center justify-center">5</span>
            </button>
          </div>
        </div>

        <div className="p-6 max-w-7xl mx-auto space-y-8">
          {/* Stats */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {stats.map(({ label, value, icon: Icon, color, delta }) => (
              <motion.div
                key={label}
                whileHover={{ y: -4 }}
                className="stat-card"
              >
                <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${color} flex items-center justify-center mb-3`}>
                  <Icon className="w-5 h-5 text-white" />
                </div>
                <div className="text-2xl font-bold mb-0.5">{value}</div>
                <div className="text-[var(--color-text-muted)] text-xs mb-1">{label}</div>
                <div className="text-green-400 text-xs">{delta}</div>
              </motion.div>
            ))}
          </div>

          {/* Main Grid */}
          <div className="grid lg:grid-cols-3 gap-6">
            {/* Recent Activity */}
            <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-2xl p-6">
              <h2 className="font-bold text-lg mb-5">Recent Activity</h2>
              <div className="space-y-3">
                {recentActions.map((act, i) => (
                  <div key={i} className="flex items-start gap-3 p-3 rounded-xl bg-[var(--color-bg-secondary)]">
                    <div className={`w-2 h-2 rounded-full mt-1.5 flex-shrink-0 ${
                      act.type === "success" ? "bg-green-400" :
                      act.type === "warning" ? "bg-amber-400" :
                      act.type === "emergency" ? "bg-red-400 animate-pulse" :
                      "bg-blue-400"
                    }`} />
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-medium">{act.action}</div>
                      <div className="text-xs text-[var(--color-text-muted)]">{act.user}</div>
                      <div className="text-xs text-[var(--color-text-muted)] mt-0.5">{act.time}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* System Health */}
            <SystemHealthWidget />

            {/* AI Monitor */}
            <AIMonitorWidget />
          </div>

          {/* Pending Reviews */}
          <div className="bg-[var(--color-bg-card)] border border-amber-500/20 rounded-2xl p-6">
            <div className="flex items-center justify-between mb-5">
              <h2 className="font-bold text-lg flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-amber-400" />
                Pending Admin Review
              </h2>
              <span className="text-xs bg-amber-500/10 text-amber-400 border border-amber-500/20 px-2 py-1 rounded-full font-semibold">
                7 items
              </span>
            </div>
            <div className="grid md:grid-cols-3 gap-4">
              {[
                { type: "High Fraud Score", count: 2, icon: "🚨", color: "border-red-500/20 bg-red-500/5", action: "Review" },
                { type: "Hospital Pending", count: 3, icon: "🏨", color: "border-amber-500/20 bg-amber-500/5", action: "Verify" },
                { type: "Gov. Approval", count: 2, icon: "🏛️", color: "border-blue-500/20 bg-blue-500/5", action: "Approve" },
              ].map(({ type, count, icon, color, action }) => (
                <div key={type} className={`p-4 rounded-xl border ${color} flex items-center justify-between`}>
                  <div className="flex items-center gap-3">
                    <span className="text-2xl">{icon}</span>
                    <div>
                      <div className="font-semibold text-sm">{type}</div>
                      <div className="text-[var(--color-text-muted)] text-xs">{count} pending</div>
                    </div>
                  </div>
                  <button className="btn-primary py-1.5 px-4 text-xs">{action}</button>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
