import type { Metadata, Viewport } from "next";
import { Inter, Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";
import { Providers } from "@/components/providers/Providers";
import { Toaster } from "react-hot-toast";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const jakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  variable: "--font-jakarta",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "LifeLink India — AI-Powered Emergency Healthcare Donation Platform",
    template: "%s | LifeLink India",
  },
  description:
    "Help save lives through micro-donations. LifeLink India connects verified patients needing life-saving treatments with millions of compassionate donors. Donate ₹1 to make a difference.",
  keywords: [
    "healthcare donation",
    "emergency medical fund",
    "AI verification",
    "UPI donation",
    "save lives",
    "medical crowdfunding",
    "India healthcare",
  ],
  authors: [{ name: "LifeLink India Team" }],
  creator: "LifeLink India",
  robots: "index, follow",
  metadataBase: new URL("https://lifelinkindia.demo"),
  openGraph: {
    type: "website",
    locale: "en_IN",
    url: "https://lifelinkindia.demo",
    siteName: "LifeLink India",
    title: "LifeLink India — AI Emergency Healthcare Donations",
    description:
      "Every ₹1 counts. AI-verified patients, transparent donations, real impact.",
    images: [{ url: "/og-image.png", width: 1200, height: 630 }],
  },
  twitter: {
    card: "summary_large_image",
    title: "LifeLink India",
    description: "AI-Powered Emergency Healthcare Micro Donation Platform",
  },
  manifest: "/manifest.json",
  icons: {
    icon: "/favicon.ico",
    apple: "/apple-touch-icon.png",
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#050508" },
  ],
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} ${jakarta.variable} antialiased`}>
        <Providers>
          {children}
          <Toaster
            position="top-right"
            toastOptions={{
              style: {
                background: "var(--color-bg-secondary)",
                color: "var(--color-text-primary)",
                border: "1px solid var(--color-border-strong)",
                borderRadius: "12px",
                fontSize: "14px",
                fontFamily: "var(--font-sans)",
              },
              success: {
                iconTheme: { primary: "#22c55e", secondary: "white" },
              },
              error: {
                iconTheme: { primary: "#f43f5e", secondary: "white" },
              },
            }}
          />
        </Providers>
      </body>
    </html>
  );
}
