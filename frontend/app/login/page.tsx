"use client";

/**
 * LifeLink India — Login Page
 * ============================
 * Premium multi-role login with animated UI
 */

import { useState } from "react";
import { motion } from "framer-motion";
import Link from "next/link";
import { Heart, Eye, EyeOff, Loader2, Shield, Mail, Lock } from "lucide-react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import toast from "react-hot-toast";

const loginSchema = z.object({
  email: z.string().email("Invalid email address"),
  password: z.string().min(1, "Password is required"),
});

type LoginForm = z.infer<typeof loginSchema>;

const DEMO_ACCOUNTS = [
  { role: "Citizen", email: "citizen@demo.com", password: "Demo@123", icon: "👤", color: "from-blue-500 to-cyan-500" },
  { role: "Patient", email: "patient@demo.com", password: "Demo@123", icon: "🏥", color: "from-green-500 to-teal-500" },
  { role: "Hospital", email: "hospital@demo.com", password: "Demo@123", icon: "🏨", color: "from-purple-500 to-pink-500" },
  { role: "Government", email: "govt@demo.com", password: "Demo@123", icon: "🏛️", color: "from-amber-500 to-orange-500" },
  { role: "Admin", email: "admin@demo.com", password: "Demo@123", icon: "⚙️", color: "from-red-500 to-rose-500" },
];

export default function LoginPage() {
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const { register, handleSubmit, setValue, formState: { errors } } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (data: LoginForm) => {
    setIsLoading(true);
    try {
      await new Promise((r) => setTimeout(r, 1500)); // Simulate API call

      // In production: call /api/v1/auth/login
      const demoAccount = DEMO_ACCOUNTS.find(a => a.email === data.email);
      if (demoAccount) {
        toast.success(`Welcome back! Logged in as ${demoAccount.role}`);
        // Redirect based on role
        const roleRoutes: Record<string, string> = {
          Citizen: "/dashboard",
          Patient: "/patient/dashboard",
          Hospital: "/hospital/dashboard",
          Government: "/government/dashboard",
          Admin: "/admin/dashboard",
        };
        window.location.href = roleRoutes[demoAccount.role] || "/dashboard";
      } else {
        toast.error("Invalid credentials. Try a demo account!");
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleDemoLogin = (account: typeof DEMO_ACCOUNTS[0]) => {
    setValue("email", account.email);
    setValue("password", account.password);
    toast(`✨ Demo credentials filled for ${account.role}`, { icon: "🔑" });
  };

  return (
    <div className="min-h-screen flex">
      {/* Left Panel */}
      <div
        className="hidden lg:flex lg:w-1/2 relative flex-col justify-center items-center p-12"
        style={{ background: "var(--gradient-hero)" }}
      >
        {/* Glow effects */}
        <div className="absolute top-1/4 left-1/4 w-72 h-72 rounded-full opacity-20 blur-3xl"
          style={{ background: "radial-gradient(circle, #667eea, transparent)" }} />
        <div className="absolute bottom-1/4 right-1/4 w-72 h-72 rounded-full opacity-20 blur-3xl"
          style={{ background: "radial-gradient(circle, #f43f5e, transparent)" }} />

        <div className="relative z-10 text-center">
          <motion.div
            animate={{ scale: [1, 1.1, 1] }}
            transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
            className="text-8xl mb-8"
          >
            ❤️
          </motion.div>
          <h1 className="text-4xl font-bold text-white mb-4" style={{ fontFamily: "var(--font-jakarta)" }}>
            Welcome to<br />LifeLink India
          </h1>
          <p className="text-white/60 text-lg max-w-sm mx-auto leading-relaxed">
            AI-powered emergency healthcare donations.
            Every rupee creates hope.
          </p>

          <div className="mt-10 space-y-3 text-left max-w-xs mx-auto">
            {[
              { icon: <Shield className="w-4 h-4" />, text: "AI-verified patient cases" },
              { icon: <Lock className="w-4 h-4" />, text: "Secure JWT authentication" },
              { icon: <Heart className="w-4 h-4" />, text: "Transparent donation tracking" },
            ].map(({ icon, text }) => (
              <div key={text} className="flex items-center gap-3 text-white/70">
                <div className="text-green-400">{icon}</div>
                <span className="text-sm">{text}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right Panel — Login Form */}
      <div className="flex-1 flex items-center justify-center p-8 bg-[var(--color-bg-primary)]">
        <motion.div
          initial={{ opacity: 0, x: 30 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6 }}
          className="w-full max-w-md"
        >
          {/* Mobile Logo */}
          <div className="flex items-center gap-2 mb-8 lg:hidden">
            <div className="w-8 h-8 rounded-xl flex items-center justify-center"
              style={{ background: "linear-gradient(135deg, #667eea, #f43f5e)" }}>
              <Heart className="w-4 h-4 text-white fill-white" />
            </div>
            <span className="font-bold text-xl">LifeLink India</span>
          </div>

          <h2 className="text-3xl font-bold mb-2" style={{ fontFamily: "var(--font-jakarta)" }}>
            Sign In
          </h2>
          <p className="text-[var(--color-text-secondary)] mb-8">
            Don't have an account?{" "}
            <Link href="/register" className="text-indigo-400 hover:text-indigo-300 font-medium">
              Create one →
            </Link>
          </p>

          {/* Demo Accounts */}
          <div className="mb-6">
            <p className="text-xs text-[var(--color-text-muted)] uppercase tracking-widest mb-3 font-semibold">
              Quick Demo Login
            </p>
            <div className="grid grid-cols-5 gap-2">
              {DEMO_ACCOUNTS.map((acc) => (
                <motion.button
                  key={acc.role}
                  onClick={() => handleDemoLogin(acc)}
                  whileHover={{ scale: 1.08, y: -2 }}
                  whileTap={{ scale: 0.96 }}
                  className={`flex flex-col items-center gap-1 p-2 rounded-xl bg-gradient-to-br ${acc.color} bg-opacity-10 border border-white/10 text-white text-xs font-medium`}
                  title={`Demo: ${acc.role}`}
                >
                  <span className="text-xl">{acc.icon}</span>
                  <span className="text-[10px] opacity-80">{acc.role}</span>
                </motion.button>
              ))}
            </div>
          </div>

          <div className="relative mb-6">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-[var(--color-border)]" />
            </div>
            <div className="relative flex justify-center">
              <span className="px-3 bg-[var(--color-bg-primary)] text-[var(--color-text-muted)] text-sm">
                or enter credentials
              </span>
            </div>
          </div>

          {/* Login Form */}
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
            {/* Email */}
            <div>
              <label className="block text-sm font-medium mb-2">Email Address</label>
              <div className="relative">
                <Mail className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--color-text-muted)]" />
                <input
                  {...register("email")}
                  type="email"
                  placeholder="you@example.com"
                  className="input-premium pl-11"
                />
              </div>
              {errors.email && (
                <p className="text-red-400 text-xs mt-1">{errors.email.message}</p>
              )}
            </div>

            {/* Password */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="text-sm font-medium">Password</label>
                <Link href="/forgot-password" className="text-indigo-400 text-xs hover:text-indigo-300">
                  Forgot password?
                </Link>
              </div>
              <div className="relative">
                <Lock className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--color-text-muted)]" />
                <input
                  {...register("password")}
                  type={showPassword ? "text" : "password"}
                  placeholder="••••••••"
                  className="input-premium pl-11 pr-12"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-[var(--color-text-muted)] hover:text-[var(--color-text-primary)]"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              {errors.password && (
                <p className="text-red-400 text-xs mt-1">{errors.password.message}</p>
              )}
            </div>

            {/* Submit */}
            <motion.button
              type="submit"
              disabled={isLoading}
              whileHover={{ scale: isLoading ? 1 : 1.02 }}
              whileTap={{ scale: isLoading ? 1 : 0.98 }}
              className="btn-primary w-full py-3.5 text-base"
            >
              {isLoading ? (
                <><Loader2 className="w-5 h-5 animate-spin" /> Signing In...</>
              ) : (
                "Sign In"
              )}
            </motion.button>
          </form>

          <p className="text-center text-[var(--color-text-muted)] text-xs mt-6">
            ⚠️ Educational prototype — No real authentication
          </p>
        </motion.div>
      </div>
    </div>
  );
}
