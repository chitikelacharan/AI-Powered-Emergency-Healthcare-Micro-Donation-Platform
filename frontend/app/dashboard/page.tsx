"use client";

/**
 * LifeLink India — Citizen Dashboard
 * =====================================
 * Premium dashboard with: live stats, donation history,
 * active campaigns, achievements, leaderboard preview
 */

import { useState } from "react";
import { motion } from "framer-motion";
import Link from "next/link";
import {
  Heart, TrendingUp, Award, Users, Bell, Settings,
  Home, Search, BarChart3, LogOut, ChevronRight,
  Zap, Star, Trophy, Gift, Menu, X
} from "lucide-react";

// ─── Sidebar ──────────────────────────────────────────────
function Sidebar({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  const navItems = [
    { icon: Home, label: "Dashboard", href: "/dashboard", active: true },
    { icon: Search, label: "Browse Campaigns", href: "/browse" },
    { icon: Heart, label: "My Donations", href: "/dashboard/donations" },
    { icon: Award, label: "Achievements", href: "/dashboard/achievements" },
    { icon: Trophy, label: "Leaderboard", href: "/dashboard/leaderboard" },
    { icon: BarChart3, label: "Impact Report", href: "/dashboard/impact" },
    { icon: Bell, label: "Notifications", href: "/dashboard/notifications" },
    { icon: Settings, label: "Settings", href: "/dashboard/settings" },
  ];

  return (
    <>
      {/* Mobile Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={onClose}
        />
      )}

      <aside className={`sidebar z-50 ${isOpen ? "open" : ""} flex flex-col`}>
        {/* Logo */}
        <div className="p-6 border-b border-[var(--color-border)] flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl flex items-center justify-center"
              style={{ background: "linear-gradient(135deg, #667eea, #f43f5e)" }}>
              <Heart className="w-4 h-4 text-white fill-white" />
            </div>
            <span className="font-bold text-base">LifeLink India</span>
          </Link>
          <button onClick={onClose} className="lg:hidden text-[var(--color-text-muted)]">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* User info */}
        <div className="p-4 mx-2 mt-2 rounded-xl bg-gradient-to-r from-indigo-500/10 to-purple-500/10 border border-indigo-500/20">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-bold text-sm">
              RK
            </div>
            <div>
              <div className="font-semibold text-sm">Rahul Kumar</div>
              <div className="text-[var(--color-text-muted)] text-xs flex items-center gap-1">
                <Star className="w-3 h-3 text-yellow-400 fill-yellow-400" />
                Community Champion
              </div>
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-2 mt-2">
          {navItems.map(({ icon: Icon, label, href, active }) => (
            <Link key={href} href={href}>
              <div className={`sidebar-item ${active ? "active" : ""}`}>
                <Icon className="w-4 h-4 flex-shrink-0" />
                <span className="text-sm">{label}</span>
                {label === "Notifications" && (
                  <span className="ml-auto bg-red-500 text-white text-xs w-5 h-5 rounded-full flex items-center justify-center">
                    3
                  </span>
                )}
              </div>
            </Link>
          ))}
        </nav>

        {/* Logout */}
        <div className="p-4 border-t border-[var(--color-border)]">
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

// ─── Dashboard Content ────────────────────────────────────
function DashboardContent() {
  const stats = [
    { label: "Total Donated", value: "₹2,450", icon: Heart, color: "from-red-500 to-pink-500", trend: "+₹200 this month" },
    { label: "Campaigns Supported", value: "17", icon: Users, color: "from-blue-500 to-cyan-500", trend: "+3 this week" },
    { label: "Lives Impacted", value: "8", icon: Zap, color: "from-green-500 to-emerald-500", trend: "+2 this month" },
    { label: "Donor Rank", value: "#342", icon: Trophy, color: "from-amber-500 to-orange-500", trend: "Up 58 places" },
  ];

  const recentDonations = [
    { campaign: "Arjun's Bone Marrow Transplant", amount: 100, date: "25 Jul 2026", status: "success", icon: "🩸" },
    { campaign: "Priya's Heart Surgery", amount: 50, date: "22 Jul 2026", status: "success", icon: "🫀" },
    { campaign: "Ramesh's Kidney Transplant", amount: 200, date: "18 Jul 2026", status: "success", icon: "🫘" },
    { campaign: "Kavya's Neurological Treatment", amount: 25, date: "15 Jul 2026", status: "success", icon: "🧠" },
  ];

  const achievements = [
    { name: "First Donor", icon: "🌟", earned: true, desc: "Made your first donation" },
    { name: "10 Campaigns", icon: "🏅", earned: true, desc: "Supported 10 campaigns" },
    { name: "Life Saver", icon: "❤️", earned: true, desc: "Donated ₹1000+" },
    { name: "Community Hero", icon: "🦸", earned: false, desc: "Refer 5 friends" },
    { name: "Streak Master", icon: "🔥", earned: false, desc: "Donate 30 days in a row" },
    { name: "Legend", icon: "👑", earned: false, desc: "Donate ₹10,000+" },
  ];

  return (
    <div className="flex-1 overflow-auto">
      {/* Top bar */}
      <div className="sticky top-0 bg-[var(--color-bg-primary)]/90 backdrop-blur border-b border-[var(--color-border)] px-6 py-4 flex items-center justify-between z-30">
        <h1 className="text-xl font-bold">Good Evening, Rahul 👋</h1>
        <div className="flex items-center gap-3">
          <Link href="/browse">
            <motion.button
              whileHover={{ scale: 1.05 }}
              className="btn-primary py-2 px-5 text-sm"
            >
              <Heart className="w-4 h-4 fill-white" /> Donate Now
            </motion.button>
          </Link>
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-bold text-sm cursor-pointer">
            RK
          </div>
        </div>
      </div>

      <div className="p-6 max-w-6xl mx-auto space-y-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {stats.map(({ label, value, icon: Icon, color, trend }) => (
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
              <div className="text-green-400 text-xs">{trend}</div>
            </motion.div>
          ))}
        </div>

        {/* Main Grid */}
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Recent Donations */}
          <div className="lg:col-span-2 bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-2xl p-6">
            <div className="flex items-center justify-between mb-5">
              <h2 className="font-bold text-lg">Recent Donations</h2>
              <Link href="/dashboard/donations" className="text-indigo-400 text-sm flex items-center gap-1 hover:text-indigo-300">
                View All <ChevronRight className="w-4 h-4" />
              </Link>
            </div>
            <div className="space-y-3">
              {recentDonations.map((don, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.1 }}
                  className="flex items-center gap-4 p-3 rounded-xl bg-[var(--color-bg-secondary)] hover:bg-[var(--color-bg-tertiary)] transition-colors"
                >
                  <div className="text-2xl">{don.icon}</div>
                  <div className="flex-1 min-w-0">
                    <div className="font-medium text-sm truncate">{don.campaign}</div>
                    <div className="text-[var(--color-text-muted)] text-xs">{don.date}</div>
                  </div>
                  <div className="text-right flex-shrink-0">
                    <div className="font-bold text-green-400">₹{don.amount}</div>
                    <div className="text-xs text-green-500">✓ Success</div>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>

          {/* Achievements */}
          <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-2xl p-6">
            <div className="flex items-center justify-between mb-5">
              <h2 className="font-bold text-lg">Achievements</h2>
              <span className="text-xs text-[var(--color-text-muted)]">3/6 earned</span>
            </div>
            <div className="grid grid-cols-3 gap-3">
              {achievements.map((a) => (
                <motion.div
                  key={a.name}
                  whileHover={{ scale: 1.08 }}
                  title={`${a.name}: ${a.desc}`}
                  className={`flex flex-col items-center gap-1 p-3 rounded-xl cursor-pointer ${
                    a.earned
                      ? "bg-gradient-to-br from-yellow-500/10 to-orange-500/10 border border-yellow-500/20"
                      : "bg-[var(--color-bg-secondary)] opacity-40"
                  }`}
                >
                  <span className="text-2xl">{a.icon}</span>
                  <span className="text-[10px] text-center font-medium leading-tight">{a.name}</span>
                </motion.div>
              ))}
            </div>

            {/* Donor badge */}
            <div className="mt-5 p-4 rounded-xl bg-gradient-to-r from-indigo-500/10 to-purple-500/10 border border-indigo-500/20">
              <div className="flex items-center gap-2 mb-1">
                <Star className="w-4 h-4 text-yellow-400 fill-yellow-400" />
                <span className="font-bold text-sm">Community Champion</span>
              </div>
              <div className="text-[var(--color-text-muted)] text-xs">
                You're in the top 10% of donors this month!
              </div>
              <div className="mt-2 progress-bar">
                <div className="progress-fill" style={{ width: "68%" }} />
              </div>
              <div className="text-xs text-[var(--color-text-muted)] mt-1">₹550 more to reach Hero Donor</div>
            </div>
          </div>
        </div>

        {/* Emergency Banner */}
        <motion.div
          className="emergency-banner"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="relative z-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 mb-2">
                <span className="text-red-400 font-bold text-sm uppercase tracking-widest animate-pulse">
                  🚨 Emergency Right Now
                </span>
              </div>
              <h3 className="text-white font-bold text-xl mb-1">
                Arjun needs ₹16L more for Bone Marrow Transplant
              </h3>
              <p className="text-white/60 text-sm">Only 46 days remaining • 1,847 donors • 62% funded</p>
              <div className="mt-3 progress-bar max-w-sm">
                <div className="progress-fill emergency" style={{ width: "62%" }} />
              </div>
            </div>
            <div className="flex gap-2 flex-shrink-0">
              {[1, 5, 10, 50].map((amt) => (
                <Link key={amt} href={`/browse/1?amount=${amt}`}>
                  <motion.button
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                    className="bg-red-500/20 hover:bg-red-500/40 border border-red-500/40 text-white w-12 h-12 rounded-full text-sm font-bold flex items-center justify-center transition-all"
                  >
                    ₹{amt}
                  </motion.button>
                </Link>
              ))}
              <Link href="/browse/1">
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  className="btn-emergency py-3 px-6 text-sm"
                >
                  Donate Now
                </motion.button>
              </Link>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}

// ─── Dashboard Layout ─────────────────────────────────────
export default function DashboardPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex-1 lg:ml-[260px] flex flex-col min-h-screen">
        {/* Mobile header */}
        <div className="lg:hidden flex items-center px-4 py-3 border-b border-[var(--color-border)]">
          <button onClick={() => setSidebarOpen(true)} className="mr-3">
            <Menu className="w-6 h-6" />
          </button>
          <span className="font-bold">Dashboard</span>
        </div>

        <DashboardContent />
      </div>
    </div>
  );
}
