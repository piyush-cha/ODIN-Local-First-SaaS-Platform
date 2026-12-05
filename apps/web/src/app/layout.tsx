import type { Metadata } from "next";
import { Geist, Geist_Mono, Pixelify_Sans, Silkscreen } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

const pixelify = Pixelify_Sans({
  variable: "--font-pixel",
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
});

const silkscreen = Silkscreen({
  variable: "--font-silk",
  subsets: ["latin"],
  weight: ["400", "700"],
});

export const metadata: Metadata = {
  title: "ODIN AI — Multi-Agent Contract Intelligence",
  description: "Local-first multi-agent contract intelligence & risk foresight platform.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} ${pixelify.variable} ${silkscreen.variable} h-full antialiased`}
    >
      <body className="min-h-full bg-[#060919] text-slate-100">{children}</body>
    </html>
  );
}
