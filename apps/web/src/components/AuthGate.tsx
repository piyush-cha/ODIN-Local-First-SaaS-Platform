"use client";

import { FormEvent, useState } from "react";
import { AuthSession, odinApi } from "@/lib/api";
import { AgentCouncil, AgentProfile, ODIN_AGENTS } from "@/components/AgentCouncil";
import {
  PixelAlertIcon,
  PixelCalendarIcon,
  PixelQuillIcon,
  PixelScrollIcon,
  PixelUploadIcon,
  PixelValknutIcon,
} from "@/components/PixelIcons";

const FEATURES = [
  {
    title: "Understand Contracts",
    desc: "Extract key clauses, terms, and obligations instantly.",
    Icon: PixelScrollIcon,
  },
  {
    title: "Track Obligations",
    desc: "Get timelines, renewals, payments, and deadlines.",
    Icon: PixelCalendarIcon,
  },
  {
    title: "Detect Risks",
    desc: "Find hidden liabilities, ambiguities, and conflicts.",
    Icon: PixelAlertIcon,
  },
  {
    title: "Take Action",
    desc: "Get evidence-backed recommendations and drafts.",
    Icon: PixelQuillIcon,
  },
];

export function AuthGate({
  onAuthenticated,
}: {
  onAuthenticated: (session: AuthSession) => void;
}) {
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [mode, setMode] = useState<"login" | "register">("register");
  const [selectedAgent, setSelectedAgent] = useState<AgentProfile>(ODIN_AGENTS[2]);
  const [commandInput, setCommandInput] = useState("");

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [orgName, setOrgName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  function openAuth(targetMode: "login" | "register") {
    setMode(targetMode);
    setError(null);
    setAuthModalOpen(true);
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const session =
        mode === "register"
          ? await odinApi.register({
              email,
              password,
              full_name: fullName,
              organization_name: orgName,
            })
          : await odinApi.login({ email, password });
      onAuthenticated(session);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="relative min-h-screen overflow-x-hidden bg-[#060919] text-slate-100">
      {/* Clean text-free Asgard + Aurora + Yggdrasil atmospheric backdrop */}
      <div
        className="pointer-events-none absolute inset-x-0 top-0 h-[560px] bg-cover bg-top opacity-75"
        style={{ backgroundImage: "url('/images/hero-backdrop.jpg')" }}
      />
      <div className="pointer-events-none absolute inset-x-0 top-0 h-[580px] bg-gradient-to-b from-[#060919]/40 via-[#09112b]/45 to-[#060919]" />

      {/* Top Navigation */}
      <header className="relative z-10 border-b-2 border-[#232f5a] bg-[#070b1d]/90">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-3.5">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center border-2 border-[#f3c969] bg-[#101733]">
              <PixelValknutIcon className="h-6 w-6" />
            </div>
            <div>
              <div className="font-pixel text-lg font-bold tracking-wider text-slate-100">
                ODIN <span className="text-[#f3c969]">AI</span>
              </div>
              <div className="text-[10px] tracking-wide text-slate-400">
                Contract Intelligence
              </div>
            </div>
          </div>

          <nav className="hidden items-center gap-7 text-xs font-medium text-slate-300 md:flex">
            <a href="#features" className="hover:text-[#f3c969] transition">
              Features
            </a>
            <a href="#agents" className="hover:text-[#f3c969] transition">
              Agents
            </a>
            <a href="#how-it-works" className="hover:text-[#f3c969] transition">
              How it Works
            </a>
            <a
              href="http://127.0.0.1:8000/docs"
              target="_blank"
              rel="noreferrer"
              className="hover:text-[#f3c969] transition"
            >
              Docs
            </a>
          </nav>

          <div className="flex items-center gap-3">
            <button
              onClick={() => openAuth("login")}
              className="pixel-btn-dark font-pixel px-4 py-1.5 text-xs font-bold"
            >
              Sign In
            </button>
            <button
              onClick={() => openAuth("register")}
              className="pixel-btn-gold font-pixel px-4 py-1.5 text-xs font-bold"
            >
              Get Started &rarr;
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="relative z-10 mx-auto max-w-7xl px-6 pb-20 pt-10">
        <div className="mx-auto max-w-3xl text-center">
          <div className="mb-2 flex justify-center">
            <PixelValknutIcon className="h-7 w-7" />
          </div>
          <h1 className="font-pixel bg-gradient-to-b from-white via-slate-100 to-[#f3c969] bg-clip-text text-5xl font-bold tracking-wider text-transparent sm:text-6xl">
            ODIN AI
          </h1>
          <p className="mt-2 text-base font-semibold text-slate-100 sm:text-lg">
            A Multi-Agent Contract Intelligence System for Risk Foresight
          </p>
          <p className="mt-1.5 text-xs text-slate-300 sm:text-sm">
            Turn your contracts into actionable intelligence with Odin and his AI agents.
          </p>
        </div>

        {/* Seamless Panoramic 6-Agent Council */}
        <section id="agents" className="mt-8 space-y-3">
          <AgentCouncil
            variant="hero"
            activeAgentId={selectedAgent.id}
            onSelectAgent={setSelectedAgent}
          />
          <div className="pixel-panel mx-auto max-w-2xl px-4 py-2.5 text-center text-xs text-slate-300">
            <span className="font-pixel font-bold text-[#f3c969]">
              {selectedAgent.name}:
            </span>{" "}
            {selectedAgent.description}
          </div>
        </section>

        {/* Glowing Gold Pixel Command Bar */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            openAuth("register");
          }}
          className="pixel-panel-gold mx-auto mt-7 flex max-w-3xl items-center gap-3 p-2"
        >
          <button
            type="button"
            onClick={() => openAuth("register")}
            className="pixel-btn-dark flex h-10 w-10 shrink-0 items-center justify-center"
            title="Upload a contract"
          >
            <PixelUploadIcon className="h-5 w-5" />
          </button>
          <input
            value={commandInput}
            onChange={(e) => setCommandInput(e.target.value)}
            placeholder="Upload a contract or ask anything..."
            className="flex-1 bg-transparent px-2 text-sm text-slate-100 placeholder:text-slate-400 focus:outline-none"
          />
          <button
            type="submit"
            className="pixel-btn-gold font-pixel flex h-10 w-11 shrink-0 items-center justify-center text-base font-bold"
          >
            &rarr;
          </button>
        </form>

        {/* 4 Pixel Feature Cards */}
        <section id="features" className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map(({ title, desc, Icon }) => (
            <div
              key={title}
              className="pixel-panel flex flex-col justify-between p-6 text-center transition hover:border-[#f3c969]"
            >
              <div>
                <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center border-2 border-[#334173] bg-[#070b1a]">
                  <Icon className="h-8 w-8" />
                </div>
                <h3 className="font-pixel text-base font-bold text-slate-100">{title}</h3>
                <p className="mt-2 text-xs leading-relaxed text-slate-300">{desc}</p>
              </div>
              <button
                type="button"
                onClick={() => openAuth("register")}
                className="font-pixel mt-5 text-xs font-bold text-[#f3c969] hover:underline"
              >
                Learn more &rarr;
              </button>
            </div>
          ))}
        </section>

        {/* How It Works Strip */}
        <section
          id="how-it-works"
          className="pixel-panel mt-10 p-5 text-center text-xs text-slate-300"
        >
          <span className="font-pixel font-bold text-[#f3c969]">LANGGRAPH PIPELINE:</span>{" "}
          Upload PDF/DOCX/TXT &rarr; Hybrid Vector + Full-Text Indexing &rarr; Odin Plans &rarr;
          Thor Extracts &rarr; Norns Computes Deadlines &rarr; Loki Challenges Risks &rarr; Tyr
          Arbitrates &amp; Requests Human Approval.
        </section>
      </main>

      {/* Sign In / Register Modal */}
      {authModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 px-4">
          <div className="pixel-panel-gold relative w-full max-w-md p-7">
            <button
              type="button"
              onClick={() => setAuthModalOpen(false)}
              className="font-pixel absolute right-4 top-4 text-sm text-slate-400 hover:text-[#f3c969]"
            >
              [X]
            </button>
            <p className="font-silk text-[10px] uppercase tracking-widest text-[#f3c969]">
              ODIN AI WORKSPACE
            </p>
            <h2 className="font-pixel mt-1 text-2xl font-bold text-slate-100">
              {mode === "register" ? "Create Organization" : "Sign In"}
            </h2>

            <div className="my-4 flex border-2 border-[#334173] bg-[#070b1a] p-1 text-xs">
              <button
                type="button"
                onClick={() => setMode("register")}
                className={`font-pixel flex-1 py-1.5 font-bold transition ${
                  mode === "register" ? "bg-[#f3c969] text-slate-950" : "text-slate-300"
                }`}
              >
                Register
              </button>
              <button
                type="button"
                onClick={() => setMode("login")}
                className={`font-pixel flex-1 py-1.5 font-bold transition ${
                  mode === "login" ? "bg-[#f3c969] text-slate-950" : "text-slate-300"
                }`}
              >
                Sign In
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-3.5">
              {mode === "register" && (
                <>
                  <div>
                    <label className="font-silk block text-[10px] text-slate-300">FULL NAME</label>
                    <input
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="Alex Mercer"
                      className="pixel-input mt-1 w-full px-3 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="font-silk block text-[10px] text-slate-300">ORGANIZATION</label>
                    <input
                      required
                      value={orgName}
                      onChange={(e) => setOrgName(e.target.value)}
                      placeholder="Valhalla Legal Ops"
                      className="pixel-input mt-1 w-full px-3 py-2 text-sm"
                    />
                  </div>
                </>
              )}
              <div>
                <label className="font-silk block text-[10px] text-slate-300">EMAIL</label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="alex@valhalla.io"
                  className="pixel-input mt-1 w-full px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="font-silk block text-[10px] text-slate-300">PASSWORD</label>
                <input
                  type="password"
                  required
                  minLength={8}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Minimum 8 characters"
                  className="pixel-input mt-1 w-full px-3 py-2 text-sm"
                />
              </div>

              {error && (
                <div className="border-2 border-red-500 bg-red-950/70 px-3 py-2 text-xs text-red-300">
                  {error}
                </div>
              )}

              <button
                type="submit"
                disabled={loading}
                className="pixel-btn-gold font-pixel w-full py-2.5 text-sm font-bold disabled:opacity-50"
              >
                {loading
                  ? "AUTHENTICATING..."
                  : mode === "register"
                  ? "ENTER ODIN WORKSPACE ->"
                  : "SIGN IN ->"}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
