"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { AgentCouncil, AgentProfile, ODIN_AGENTS } from "@/components/AgentCouncil";
import { AuthGate } from "@/components/AuthGate";
import { ContractDetailView } from "@/components/ContractDetailView";
import { PixelValknutIcon } from "@/components/PixelIcons";
import { RiskBadge } from "@/components/RiskBadge";
import { AuthSession, Contract, odinApi } from "@/lib/api";

const SESSION_KEY = "odin_session_v1";

export default function DashboardPage() {
  const [session, setSession] = useState<AuthSession | null>(null);
  const [contracts, setContracts] = useState<Contract[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [selectedAgent, setSelectedAgent] = useState<AgentProfile>(ODIN_AGENTS[2]);
  const [title, setTitle] = useState("");
  const [contractType, setContractType] = useState("nda");
  const [counterparty, setCounterparty] = useState("");
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem(SESSION_KEY);
    if (saved) {
      try {
        setSession(JSON.parse(saved) as AuthSession);
      } catch {
        localStorage.removeItem(SESSION_KEY);
      }
    }
  }, []);

  const refreshContracts = useCallback(async (tok: string) => {
    const list = await odinApi.listContracts(tok);
    setContracts(list);
    setSelectedId((prev) => prev ?? (list[0]?.id ?? null));
  }, []);

  useEffect(() => {
    if (session) {
      refreshContracts(session.access_token).catch(() => {
        localStorage.removeItem(SESSION_KEY);
        setSession(null);
      });
    }
  }, [session, refreshContracts]);

  function handleAuthenticated(newSession: AuthSession) {
    localStorage.setItem(SESSION_KEY, JSON.stringify(newSession));
    setSession(newSession);
  }

  function handleLogout() {
    localStorage.removeItem(SESSION_KEY);
    setSession(null);
    setContracts([]);
    setSelectedId(null);
  }

  async function handleCreateContract(e: FormEvent) {
    e.preventDefault();
    if (!session || !title.trim()) return;
    setCreating(true);
    try {
      const created = await odinApi.createContract(session.access_token, {
        title: title.trim(),
        contract_type: contractType,
        counterparty_name: counterparty.trim() || undefined,
      });
      setTitle("");
      setCounterparty("");
      await refreshContracts(session.access_token);
      setSelectedId(created.id);
    } finally {
      setCreating(false);
    }
  }

  if (!session) {
    return <AuthGate onAuthenticated={handleAuthenticated} />;
  }

  return (
    <div className="min-h-screen bg-[#060919] text-slate-100">
      <header className="border-b-2 border-[#232f5a] bg-[#070b1d]/95 px-6 py-3.5">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center border-2 border-[#f3c969] bg-[#101733]">
              <PixelValknutIcon className="h-5 w-5" />
            </div>
            <div>
              <span className="font-pixel text-base font-bold tracking-wider text-slate-100">
                ODIN <span className="text-[#f3c969]">AI</span>
              </span>
              <span className="ml-3 hidden text-xs text-slate-400 sm:inline">
                Multi-Agent Contract Intelligence &amp; Risk Foresight
              </span>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="pixel-btn-dark font-pixel px-3 py-1.5 text-xs font-bold"
          >
            Sign Out
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-6 px-6 py-6">
        {/* Live Pixel 6-Agent Council Strip */}
        <section className="pixel-panel p-4">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <span className="font-silk text-[11px] font-bold uppercase tracking-wider text-[#f3c969]">
              THE SIX-AGENT COUNCIL
            </span>
            <span className="text-xs text-slate-300">
              <strong className="font-pixel text-[#f3c969]">{selectedAgent.name}:</strong>{" "}
              {selectedAgent.description}
            </span>
          </div>
          <AgentCouncil
            variant="compact"
            activeAgentId={selectedAgent.id}
            onSelectAgent={setSelectedAgent}
          />
        </section>

        <div className="grid gap-6 lg:grid-cols-12">
          {/* Sidebar: Contracts + New Contract */}
          <aside className="space-y-4 lg:col-span-4">
            <form
              onSubmit={handleCreateContract}
              className="pixel-panel-gold space-y-3 p-4"
            >
              <h2 className="font-silk text-[11px] font-bold uppercase tracking-wider text-[#f3c969]">
                NEW CONTRACT
              </h2>
              <input
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Contract title"
                className="pixel-input w-full px-3 py-2 text-xs"
              />
              <div className="grid grid-cols-2 gap-2">
                <select
                  value={contractType}
                  onChange={(e) => setContractType(e.target.value)}
                  className="pixel-input px-2 py-2 text-xs"
                >
                  <option value="nda">NDA</option>
                  <option value="vendor">Vendor</option>
                  <option value="employment">Employment</option>
                  <option value="partnership">Partnership</option>
                  <option value="general">General</option>
                </select>
                <input
                  value={counterparty}
                  onChange={(e) => setCounterparty(e.target.value)}
                  placeholder="Counterparty"
                  className="pixel-input px-3 py-2 text-xs"
                />
              </div>
              <button
                type="submit"
                disabled={creating}
                className="pixel-btn-gold font-pixel w-full py-2 text-xs font-bold disabled:opacity-50"
              >
                {creating ? "CREATING..." : "+ CREATE CONTRACT"}
              </button>
            </form>

            <div className="pixel-panel space-y-2 p-4">
              <h2 className="font-silk text-[11px] font-bold uppercase tracking-wider text-slate-300">
                ORGANIZATION CONTRACTS ({contracts.length})
              </h2>
              {contracts.length === 0 ? (
                <p className="text-xs text-slate-400">No contracts yet. Create one above.</p>
              ) : (
                contracts.map((c) => (
                  <button
                    key={c.id}
                    onClick={() => setSelectedId(c.id)}
                    className={`w-full border-2 p-3 text-left transition ${
                      selectedId === c.id
                        ? "border-[#f3c969] bg-[#141d3d]"
                        : "border-[#25315c] bg-[#070b1a] hover:border-[#4b5e9c]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-pixel truncate text-sm font-bold text-slate-100">
                        {c.title}
                      </span>
                      <RiskBadge level={c.overall_risk_level} />
                    </div>
                    <p className="font-silk mt-1 text-[10px] text-slate-400">
                      {c.contract_type.toUpperCase()} &bull; {c.status.toUpperCase()}
                    </p>
                  </button>
                ))
              )}
            </div>
          </aside>

          {/* Main Detail Workspace */}
          <section className="lg:col-span-8">
            {selectedId ? (
              <ContractDetailView
                token={session.access_token}
                contractId={selectedId}
                onUpdated={() => refreshContracts(session.access_token)}
              />
            ) : (
              <div className="pixel-panel p-12 text-center text-sm text-slate-400">
                Create or select a contract to upload documents, summon the 6-agent council, and ask cited questions.
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}
