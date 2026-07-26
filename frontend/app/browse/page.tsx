"use client";

/**
 * LifeLink India — Campaign Browse Page
 * ======================================
 * Search and filter all verified campaigns.
 * Real-time donation updates via WebSocket.
 */

import { useState, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Link from "next/link";
import {
  Search, Filter, Heart, Clock, MapPin, AlertTriangle,
  Users, TrendingUp, X, ChevronDown, Zap, Shield
} from "lucide-react";

// ─── Types ────────────────────────────────────────────────
interface Campaign {
  id: string;
  title: string;
  ai_summary: string;
  goal_amount: number;
  raised_amount: number;
  donor_count: number;
  status: string;
  priority: "critical" | "high" | "medium" | "low";
  is_emergency: boolean;
  cover_image?: string;
  disease_category: string;
  state: string;
  deadline?: string;
  created_at: string;
}

// ─── Mock Data (API would replace this) ───────────────────
const MOCK_CAMPAIGNS: Campaign[] = [
  {
    id: "1",
    title: "Arjun needs Bone Marrow Transplant — 8 years old",
    ai_summary: "An 8-year-old child with Acute Lymphoblastic Leukemia requires an urgent bone marrow transplant. The AI analysis confirms diagnosis with 94% confidence. Without treatment in the next 45 days, survival probability drops significantly.",
    goal_amount: 4200000,
    raised_amount: 2600000,
    donor_count: 1847,
    status: "active",
    priority: "critical",
    is_emergency: true,
    disease_category: "Blood Cancer",
    state: "Maharashtra",
    deadline: "2026-09-10",
    created_at: "2026-07-01",
  },
  {
    id: "2",
    title: "Priya's Heart Valve Replacement Surgery",
    ai_summary: "A 34-year-old teacher with critical rheumatic heart disease requires valve replacement surgery at a top cardiac center. Documents verified with 91% confidence. Condition deteriorating without intervention.",
    goal_amount: 1800000,
    raised_amount: 1200000,
    donor_count: 3241,
    status: "active",
    priority: "high",
    is_emergency: false,
    disease_category: "Cardiac",
    state: "Tamil Nadu",
    deadline: "2026-08-30",
    created_at: "2026-07-05",
  },
  {
    id: "3",
    title: "Ramesh's Kidney Transplant — Farmer from Bihar",
    ai_summary: "A 52-year-old farmer with end-stage kidney disease requires immediate transplant. Annual family income below ₹1.5L. AI fraud score: 8/100 (very low risk). Critical case — dialysis costs consuming all savings.",
    goal_amount: 900000,
    raised_amount: 320000,
    donor_count: 892,
    status: "active",
    priority: "critical",
    is_emergency: true,
    disease_category: "Kidney Disease",
    state: "Bihar",
    deadline: "2026-08-15",
    created_at: "2026-07-10",
  },
  {
    id: "4",
    title: "Kavya's Rare Neurological Disorder Treatment",
    ai_summary: "A 6-year-old girl with Batten disease requires specialized treatment available only in Chennai. Progressive neurological degeneration. AI priority score: 88/100. Treatment must begin within 60 days.",
    goal_amount: 3500000,
    raised_amount: 800000,
    donor_count: 2104,
    status: "active",
    priority: "high",
    is_emergency: false,
    disease_category: "Neurological",
    state: "Andhra Pradesh",
    created_at: "2026-07-12",
  },
  {
    id: "5",
    title: "Suresh's Liver Transplant — 3 children depend on him",
    ai_summary: "A 41-year-old with liver cirrhosis who supports 3 children. Hospital estimate verified at ₹22L. Confidence score 89%. Urgency: 30-day window before critical failure.",
    goal_amount: 2200000,
    raised_amount: 950000,
    donor_count: 1523,
    status: "active",
    priority: "high",
    is_emergency: true,
    disease_category: "Liver Disease",
    state: "Karnataka",
    deadline: "2026-08-25",
    created_at: "2026-07-08",
  },
  {
    id: "6",
    title: "Lalitha's Breast Cancer Treatment",
    ai_summary: "A 45-year-old homemaker with Stage III breast cancer requires chemotherapy and surgery at AIIMS. AI-verified documents show 92% confidence. Treatment must begin soon for best outcomes.",
    goal_amount: 1200000,
    raised_amount: 670000,
    donor_count: 4102,
    status: "active",
    priority: "medium",
    is_emergency: false,
    disease_category: "Cancer",
    state: "Uttar Pradesh",
    created_at: "2026-07-15",
  },
];

// ─── Campaign Card ─────────────────────────────────────────
function CampaignCard({ campaign, index }: { campaign: Campaign; index: number }) {
  const progress = Math.min((campaign.raised_amount / campaign.goal_amount) * 100, 100);
  const daysLeft = campaign.deadline
    ? Math.max(0, Math.ceil((new Date(campaign.deadline).getTime() - Date.now()) / 86400000))
    : null;

  const priorityColors = {
    critical: "text-red-400 bg-red-500/10 border-red-500/30",
    high: "text-amber-400 bg-amber-500/10 border-amber-500/30",
    medium: "text-indigo-400 bg-indigo-500/10 border-indigo-500/30",
    low: "text-green-400 bg-green-500/10 border-green-500/30",
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: index * 0.08 }}
    >
      <Link href={`/browse/${campaign.id}`}>
        <div className={`campaign-card h-full ${campaign.is_emergency ? "emergency" : ""}`}>
          {/* Cover image area */}
          <div
            className="h-48 relative overflow-hidden"
            style={{
              background: `linear-gradient(135deg, 
                ${campaign.priority === "critical" ? "#1a0515, #3b0a2a" :
                  campaign.priority === "high" ? "#0a1a2e, #1e3a0a" :
                  "#0f172a, #1e1b4b"})`,
            }}
          >
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="text-6xl opacity-30">
                {campaign.disease_category === "Blood Cancer" ? "🩸" :
                 campaign.disease_category === "Cardiac" ? "🫀" :
                 campaign.disease_category === "Kidney Disease" ? "🫘" :
                 campaign.disease_category === "Neurological" ? "🧠" :
                 campaign.disease_category === "Liver Disease" ? "🟤" : "🏥"}
              </div>
            </div>

            {/* Badges */}
            <div className="absolute top-3 left-3 flex gap-2">
              <span className={`priority-badge ${campaign.priority}`}>
                {campaign.priority === "critical" ? "🚨" : campaign.priority === "high" ? "⚠️" : "📌"} {campaign.priority}
              </span>
              {campaign.is_emergency && (
                <span className="priority-badge critical animate-pulse">Emergency</span>
              )}
            </div>

            {/* AI verified badge */}
            <div className="absolute bottom-3 right-3">
              <span className="flex items-center gap-1 bg-black/40 text-green-400 text-xs px-2 py-1 rounded-full border border-green-500/30">
                <Shield className="w-3 h-3" /> AI Verified
              </span>
            </div>
          </div>

          {/* Content */}
          <div className="p-5">
            <h3 className="font-bold text-base leading-snug mb-2 line-clamp-2">
              {campaign.title}
            </h3>
            <p className="text-[var(--color-text-secondary)] text-sm leading-relaxed line-clamp-3 mb-4">
              {campaign.ai_summary}
            </p>

            {/* Meta */}
            <div className="flex items-center gap-3 text-xs text-[var(--color-text-muted)] mb-4">
              <span className="flex items-center gap-1">
                <MapPin className="w-3 h-3" /> {campaign.state}
              </span>
              <span className="flex items-center gap-1">
                <Zap className="w-3 h-3" /> {campaign.disease_category}
              </span>
              {daysLeft !== null && (
                <span className={`flex items-center gap-1 ${daysLeft < 10 ? "text-red-400" : ""}`}>
                  <Clock className="w-3 h-3" /> {daysLeft}d left
                </span>
              )}
            </div>

            {/* Progress */}
            <div className="mb-4">
              <div className="flex justify-between text-sm mb-1.5">
                <span className="font-bold text-green-400">
                  ₹{(campaign.raised_amount / 100000).toFixed(1)}L raised
                </span>
                <span className="text-[var(--color-text-muted)]">
                  of ₹{(campaign.goal_amount / 100000).toFixed(1)}L
                </span>
              </div>
              <div className="progress-bar">
                <motion.div
                  className={`progress-fill ${campaign.is_emergency ? "emergency" : ""}`}
                  initial={{ width: 0 }}
                  animate={{ width: `${progress}%` }}
                  transition={{ duration: 1, delay: index * 0.1 }}
                />
              </div>
              <div className="flex items-center justify-between mt-1.5">
                <span className="text-xs text-[var(--color-text-muted)] flex items-center gap-1">
                  <Users className="w-3 h-3" /> {campaign.donor_count.toLocaleString("en-IN")} donors
                </span>
                <span className="text-xs font-bold text-[var(--color-text-secondary)]">
                  {progress.toFixed(0)}%
                </span>
              </div>
            </div>

            {/* Donate button */}
            <motion.button
              whileHover={{ scale: 1.03 }}
              whileTap={{ scale: 0.98 }}
              className={campaign.is_emergency ? "btn-emergency w-full py-3 text-sm" : "btn-primary w-full py-3 text-sm"}
            >
              <Heart className="w-4 h-4 fill-white" />
              {campaign.is_emergency ? "Donate Urgently" : "Donate Now"}
            </motion.button>
          </div>
        </div>
      </Link>
    </motion.div>
  );
}

// ─── Search & Filter Bar ──────────────────────────────────
function SearchFilterBar({
  search, setSearch, filters, setFilters
}: {
  search: string;
  setSearch: (s: string) => void;
  filters: Record<string, string>;
  setFilters: (f: Record<string, string>) => void;
}) {
  return (
    <div className="flex flex-col lg:flex-row gap-4">
      {/* Search */}
      <div className="relative flex-1">
        <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-[var(--color-text-muted)]" />
        <input
          type="text"
          placeholder="Search by disease, name, state..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="input-premium pl-12 text-base"
        />
        {search && (
          <button
            onClick={() => setSearch("")}
            className="absolute right-4 top-1/2 -translate-y-1/2 text-[var(--color-text-muted)] hover:text-[var(--color-text-primary)]"
          >
            <X className="w-4 h-4" />
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="flex gap-3 flex-wrap">
        {[
          { key: "priority", label: "Priority", options: ["critical", "high", "medium", "low"] },
          { key: "state", label: "State", options: ["Maharashtra", "Tamil Nadu", "Bihar", "Karnataka", "Andhra Pradesh", "Uttar Pradesh"] },
          { key: "disease", label: "Disease", options: ["Cancer", "Cardiac", "Kidney Disease", "Neurological", "Liver Disease", "Blood Cancer"] },
        ].map(({ key, label, options }) => (
          <select
            key={key}
            value={filters[key] || ""}
            onChange={(e) => setFilters({ ...filters, [key]: e.target.value })}
            className="input-premium py-2 px-4 text-sm cursor-pointer"
            style={{ width: "auto" }}
          >
            <option value="">{label}</option>
            {options.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        ))}

        <label className="flex items-center gap-2 px-4 py-2 rounded-full border border-red-500/30 bg-red-500/10 cursor-pointer">
          <input
            type="checkbox"
            checked={!!filters.emergency}
            onChange={(e) => setFilters({ ...filters, emergency: e.target.checked ? "true" : "" })}
            className="accent-red-500"
          />
          <span className="text-red-400 text-sm font-semibold">🚨 Emergency Only</span>
        </label>
      </div>
    </div>
  );
}

// ─── Main Browse Page ────────────────────────────────────
export default function BrowsePage() {
  const [search, setSearch] = useState("");
  const [filters, setFilters] = useState<Record<string, string>>({});
  const [sortBy, setSortBy] = useState("created_at");

  const filtered = MOCK_CAMPAIGNS.filter((c) => {
    if (search && !c.title.toLowerCase().includes(search.toLowerCase()) &&
        !c.disease_category.toLowerCase().includes(search.toLowerCase()) &&
        !c.state.toLowerCase().includes(search.toLowerCase())) return false;
    if (filters.priority && c.priority !== filters.priority) return false;
    if (filters.state && c.state !== filters.state) return false;
    if (filters.disease && c.disease_category !== filters.disease) return false;
    if (filters.emergency && !c.is_emergency) return false;
    return true;
  });

  const sorted = [...filtered].sort((a, b) => {
    if (sortBy === "raised_amount") return b.raised_amount - a.raised_amount;
    if (sortBy === "priority") {
      const order = { critical: 0, high: 1, medium: 2, low: 3 };
      return order[a.priority] - order[b.priority];
    }
    return new Date(b.created_at).getTime() - new Date(a.created_at).getTime();
  });

  return (
    <div className="min-h-screen bg-[var(--color-bg-primary)]">
      {/* Header */}
      <div className="border-b border-[var(--color-border)] sticky top-0 bg-[var(--color-bg-primary)]/90 backdrop-blur-xl z-40 px-6 py-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between gap-4">
          <Link href="/" className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl flex items-center justify-center" style={{ background: "linear-gradient(135deg, #667eea, #f43f5e)" }}>
              <Heart className="w-4 h-4 text-white fill-white" />
            </div>
            <span className="font-bold text-lg">LifeLink India</span>
          </Link>
          <div className="flex gap-3">
            <Link href="/login">
              <button className="btn-glass text-sm py-2 px-4">Login</button>
            </Link>
            <Link href="/register">
              <button className="btn-primary text-sm py-2 px-4">Donate</button>
            </Link>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-10">
        {/* Page Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2" style={{ fontFamily: "var(--font-jakarta)" }}>
            Verified Campaigns
          </h1>
          <p className="text-[var(--color-text-secondary)]">
            Every campaign is AI-verified, hospital-approved, and government-authorized.
          </p>
        </div>

        {/* Stats Row */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {[
            { label: "Active Campaigns", value: MOCK_CAMPAIGNS.length, icon: "📋" },
            { label: "Emergency Cases", value: MOCK_CAMPAIGNS.filter(c => c.is_emergency).length, icon: "🚨" },
            { label: "Total Donors", value: MOCK_CAMPAIGNS.reduce((s, c) => s + c.donor_count, 0).toLocaleString("en-IN"), icon: "👥" },
            { label: "Total Raised", value: "₹" + (MOCK_CAMPAIGNS.reduce((s, c) => s + c.raised_amount, 0) / 10000000).toFixed(1) + "Cr", icon: "💚" },
          ].map(({ label, value, icon }) => (
            <div key={label} className="stat-card">
              <div className="text-2xl mb-1">{icon}</div>
              <div className="text-2xl font-bold">{value}</div>
              <div className="text-[var(--color-text-muted)] text-sm">{label}</div>
            </div>
          ))}
        </div>

        {/* Search & Filters */}
        <div className="mb-8">
          <SearchFilterBar search={search} setSearch={setSearch} filters={filters} setFilters={setFilters} />
        </div>

        {/* Sort + Count */}
        <div className="flex items-center justify-between mb-6">
          <p className="text-[var(--color-text-secondary)] text-sm">
            Showing <strong>{sorted.length}</strong> campaigns
          </p>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="input-premium py-2 px-4 text-sm"
            style={{ width: "auto" }}
          >
            <option value="created_at">Latest</option>
            <option value="priority">Priority</option>
            <option value="raised_amount">Most Funded</option>
          </select>
        </div>

        {/* Campaign Grid */}
        <AnimatePresence>
          {sorted.length > 0 ? (
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {sorted.map((campaign, i) => (
                <CampaignCard key={campaign.id} campaign={campaign} index={i} />
              ))}
            </div>
          ) : (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="text-center py-20"
            >
              <div className="text-5xl mb-4">🔍</div>
              <h3 className="text-xl font-bold mb-2">No campaigns found</h3>
              <p className="text-[var(--color-text-muted)]">Try adjusting your search or filters</p>
              <button onClick={() => { setSearch(""); setFilters({}); }} className="btn-primary mt-4 py-2 px-6 text-sm">
                Clear Filters
              </button>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
