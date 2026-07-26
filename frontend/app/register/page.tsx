"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import toast from "react-hot-toast";
import { Heart, Eye, EyeOff, Loader2, User, Mail, Phone, Lock, MapPin } from "lucide-react";

const schema = z.object({
  full_name: z.string().min(2, "Name must be at least 2 characters"),
  email: z.string().email("Invalid email"),
  phone: z.string().regex(/^[6-9]\d{9}$/, "Invalid Indian phone number").optional().or(z.literal("")),
  password: z.string()
    .min(8, "Minimum 8 characters")
    .regex(/[A-Z]/, "Must contain uppercase")
    .regex(/[0-9]/, "Must contain a number"),
  confirm_password: z.string(),
  role: z.enum(["citizen", "patient", "hospital", "government"]),
  state: z.string().optional(),
}).refine((d) => d.password === d.confirm_password, {
  message: "Passwords don't match",
  path: ["confirm_password"],
});

type RegisterForm = z.infer<typeof schema>;

const ROLES = [
  { value: "citizen", label: "Citizen Donor", icon: "👤", desc: "Donate to help patients" },
  { value: "patient", label: "Patient", icon: "🏥", desc: "Apply for medical assistance" },
  { value: "hospital", label: "Hospital", icon: "🏨", desc: "Verify patient cases" },
  { value: "government", label: "Government Officer", icon: "🏛️", desc: "Approve campaigns (simulated)" },
];

const INDIAN_STATES = ["Andhra Pradesh", "Bihar", "Delhi", "Gujarat", "Karnataka", "Kerala", "Maharashtra", "Rajasthan", "Tamil Nadu", "Telangana", "Uttar Pradesh", "West Bengal"];

export default function RegisterPage() {
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [step, setStep] = useState<"register" | "otp">("register");
  const [otp, setOtp] = useState("");
  const [registeredEmail, setRegisteredEmail] = useState("");

  const { register, handleSubmit, watch, setValue, formState: { errors } } = useForm<RegisterForm>({
    resolver: zodResolver(schema),
    defaultValues: { role: "citizen" },
  });

  const selectedRole = watch("role");

  const onSubmit = async (data: RegisterForm) => {
    setIsLoading(true);
    try {
      await new Promise((r) => setTimeout(r, 1500));
      setRegisteredEmail(data.email);
      setStep("otp");
      toast.success(`OTP sent to ${data.email}! (Demo OTP: 123456)`);
    } finally {
      setIsLoading(false);
    }
  };

  const verifyOTP = async () => {
    if (otp.length !== 6) { toast.error("Enter 6-digit OTP"); return; }
    setIsLoading(true);
    await new Promise((r) => setTimeout(r, 1000));
    toast.success("✅ Email verified! Redirecting...");
    setTimeout(() => { window.location.href = "/login"; }, 1500);
    setIsLoading(false);
  };

  if (step === "otp") {
    return (
      <div className="min-h-screen flex items-center justify-center p-6" style={{ background: "var(--gradient-hero)" }}>
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="glass-card p-10 max-w-md w-full text-center"
        >
          <div className="text-6xl mb-4">📧</div>
          <h2 className="text-2xl font-bold text-white mb-2">Check Your Email</h2>
          <p className="text-white/60 text-sm mb-8">
            We sent a 6-digit OTP to <strong className="text-white">{registeredEmail}</strong>
          </p>
          <p className="text-amber-400 text-sm mb-6 bg-amber-500/10 border border-amber-500/20 rounded-xl p-3">
            🔑 Demo OTP: <strong>123456</strong>
          </p>
          <div className="flex gap-3 justify-center mb-6">
            {Array.from({ length: 6 }).map((_, i) => (
              <input
                key={i}
                type="text"
                maxLength={1}
                className="w-12 h-12 text-center text-xl font-bold rounded-xl border-2 border-white/20 bg-white/10 text-white focus:border-indigo-400 focus:outline-none"
                value={otp[i] || ""}
                onChange={(e) => {
                  const val = otp.split("");
                  val[i] = e.target.value.slice(-1);
                  setOtp(val.join(""));
                  if (e.target.value && i < 5) {
                    (document.querySelectorAll('input[type="text"]')[i + 1] as HTMLInputElement)?.focus();
                  }
                }}
              />
            ))}
          </div>
          <motion.button
            onClick={verifyOTP}
            disabled={isLoading}
            whileHover={{ scale: 1.02 }}
            className="btn-primary w-full py-3.5"
          >
            {isLoading ? <><Loader2 className="w-5 h-5 animate-spin" /> Verifying...</> : "Verify OTP"}
          </motion.button>
          <button onClick={() => setStep("register")} className="text-white/40 text-sm mt-4 hover:text-white/70 transition-colors">
            ← Back to Register
          </button>
        </motion.div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-6" style={{ background: "var(--gradient-hero)" }}>
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-card p-8 max-w-xl w-full"
      >
        {/* Header */}
        <div className="text-center mb-8">
          <Link href="/" className="inline-flex items-center gap-2 mb-4">
            <div className="w-9 h-9 rounded-xl flex items-center justify-center"
              style={{ background: "linear-gradient(135deg, #667eea, #f43f5e)" }}>
              <Heart className="w-5 h-5 text-white fill-white" />
            </div>
            <span className="text-white font-bold text-xl">LifeLink India</span>
          </Link>
          <h1 className="text-3xl font-bold text-white" style={{ fontFamily: "var(--font-jakarta)" }}>Create Account</h1>
          <p className="text-white/60 text-sm mt-1">
            Already have an account?{" "}
            <Link href="/login" className="text-indigo-300 hover:text-indigo-200 font-medium">Sign in →</Link>
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
          {/* Role Selection */}
          <div>
            <label className="block text-sm font-medium text-white/80 mb-2">I am a...</label>
            <div className="grid grid-cols-2 gap-2">
              {ROLES.map(({ value, label, icon, desc }) => (
                <motion.button
                  key={value}
                  type="button"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => setValue("role", value as any)}
                  className={`p-3 rounded-xl border text-left transition-all ${
                    selectedRole === value
                      ? "border-indigo-500 bg-indigo-500/20 text-white"
                      : "border-white/10 bg-white/5 text-white/70 hover:border-white/20"
                  }`}
                >
                  <div className="text-xl mb-1">{icon}</div>
                  <div className="text-sm font-semibold">{label}</div>
                  <div className="text-xs opacity-60">{desc}</div>
                </motion.button>
              ))}
            </div>
          </div>

          {/* Name & Email */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-white/70 mb-1.5">Full Name</label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
                <input {...register("full_name")} placeholder="Your name" className="input-premium pl-10 bg-white/10 border-white/20 text-white placeholder:text-white/30" />
              </div>
              {errors.full_name && <p className="text-red-400 text-xs mt-1">{errors.full_name.message}</p>}
            </div>
            <div>
              <label className="block text-xs font-medium text-white/70 mb-1.5">Phone (optional)</label>
              <div className="relative">
                <Phone className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
                <input {...register("phone")} placeholder="9876543210" className="input-premium pl-10 bg-white/10 border-white/20 text-white placeholder:text-white/30" />
              </div>
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-white/70 mb-1.5">Email Address</label>
            <div className="relative">
              <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
              <input {...register("email")} type="email" placeholder="you@example.com" className="input-premium pl-10 bg-white/10 border-white/20 text-white placeholder:text-white/30" />
            </div>
            {errors.email && <p className="text-red-400 text-xs mt-1">{errors.email.message}</p>}
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-white/70 mb-1.5">Password</label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
                <input {...register("password")} type={showPassword ? "text" : "password"} placeholder="••••••••" className="input-premium pl-10 pr-10 bg-white/10 border-white/20 text-white placeholder:text-white/30" />
                <button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60">
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              {errors.password && <p className="text-red-400 text-xs mt-1">{errors.password.message}</p>}
            </div>
            <div>
              <label className="block text-xs font-medium text-white/70 mb-1.5">Confirm Password</label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
                <input {...register("confirm_password")} type="password" placeholder="••••••••" className="input-premium pl-10 bg-white/10 border-white/20 text-white placeholder:text-white/30" />
              </div>
              {errors.confirm_password && <p className="text-red-400 text-xs mt-1">{errors.confirm_password.message}</p>}
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-white/70 mb-1.5">State</label>
            <div className="relative">
              <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
              <select {...register("state")} className="input-premium pl-10 bg-white/10 border-white/20 text-white">
                <option value="">Select your state</option>
                {INDIAN_STATES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
          </div>

          <motion.button
            type="submit"
            disabled={isLoading}
            whileHover={{ scale: isLoading ? 1 : 1.02 }}
            whileTap={{ scale: isLoading ? 1 : 0.98 }}
            className="btn-primary w-full py-3.5 text-base"
          >
            {isLoading ? <><Loader2 className="w-5 h-5 animate-spin" /> Creating Account...</> : "Create Account & Verify Email →"}
          </motion.button>
        </form>

        <p className="text-center text-white/30 text-xs mt-6">
          ⚠️ Educational prototype — No real data stored
        </p>
      </motion.div>
    </div>
  );
}
