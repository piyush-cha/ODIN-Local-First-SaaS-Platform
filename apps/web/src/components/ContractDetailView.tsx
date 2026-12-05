"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import {
  ContractAnalysis,
  ContractDetail,
  odinApi,
  QuestionResponse,
} from "@/lib/api";
import {
  PixelAlertIcon,
  PixelCalendarIcon,
  PixelQuillIcon,
  PixelScrollIcon,
  PixelUploadIcon,
} from "@/components/PixelIcons";
import { RiskBadge } from "@/components/RiskBadge";

type Tab = "overview" | "timeline" | "qa" | "agents";

export function ContractDetailView({
  token,
  contractId,
  onUpdated,
}: {
  token: string;
  contractId: string;
  onUpdated: () => void;
}) {
  const [detail, setDetail] = useState<ContractDetail | null>(null);
  const [analysis, setAnalysis] = useState<ContractAnalysis | null>(null);
  const [tab, setTab] = useState<Tab>("overview");
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [question, setQuestion] = useState("");
  const [qaResult, setQaResult] = useState<QuestionResponse | null>(null);

  const [eventTitle, setEventTitle] = useState("");
  const [eventDesc, setEventDesc] = useState("");
  const [eventAlert, setEventAlert] = useState<{
    severity: string;
    impact_summary: string;
    recommended_action: string;
  } | null>(null);

  const [reportMd, setReportMd] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    try {
      const [c, a] = await Promise.all([
        odinApi.getContract(token, contractId),
        odinApi.getAnalysis(token, contractId),
      ]);
      setDetail(c);
      setAnalysis(a);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load contract");
    }
  }, [token, contractId]);

  useEffect(() => {
    setQaResult(null);
    setEventAlert(null);
    setReportMd(null);
    loadData();
  }, [loadData]);

  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);
    setBusy("Uploading, parsing & embedding document...");
    try {
      await odinApi.uploadDocument(token, contractId, file);
      await loadData();
      onUpdated();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setBusy(null);
      e.target.value = "";
    }
  }

  async function handleRunAnalysis() {
    setError(null);
    setBusy("Summoning Odin -> Thor -> Norns -> Loki -> Tyr...");
    try {
      await odinApi.analyzeContract(token, contractId);
      await loadData();
      onUpdated();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setBusy(null);
    }
  }

  async function handleAsk(e: FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    setError(null);
    setBusy("Retrieving passages & generating cited answer...");
    try {
      const res = await odinApi.askQuestion(token, contractId, question);
      setQaResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Q&A failed");
    } finally {
      setBusy(null);
    }
  }

  async function handleApproval(approvalId: string, decision: "approved" | "rejected") {
    setError(null);
    setBusy(`Recording ${decision} decision...`);
    try {
      await odinApi.decideApproval(token, approvalId, decision, `Decided via ODIN UI (${decision})`);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Approval decision failed");
    } finally {
      setBusy(null);
    }
  }

  async function handleHeimdallEvent(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy("Heimdall evaluating event impact...");
    try {
      const res = await odinApi.evaluateEvent(token, contractId, {
        event_type: "operational",
        title: eventTitle,
        description: eventDesc,
      });
      setEventAlert(res.alert);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Event evaluation failed");
    } finally {
      setBusy(null);
    }
  }

  async function handleExportReport() {
    setError(null);
    try {
      const rep = await odinApi.getReport(token, contractId);
      setReportMd(rep.markdown);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Report generation failed");
    }
  }

  if (!detail || !analysis) {
    return <div className="pixel-panel p-8 text-xs text-slate-400">Loading contract intelligence...</div>;
  }

  const riskCounts = ["Critical", "High", "Medium", "Low"].map((sev) => ({
    sev,
    count: analysis.risk_findings.filter((r) => r.severity === sev).length,
  }));

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="pixel-panel flex flex-wrap items-start justify-between gap-4 p-5">
        <div>
          <div className="flex items-center gap-3">
            <h2 className="font-pixel text-2xl font-bold text-slate-100">{detail.title}</h2>
            <RiskBadge level={analysis.overall_risk_level} />
          </div>
          <p className="mt-1 text-xs text-slate-400">
            Type: <span className="text-slate-200">{detail.contract_type}</span> &bull; Counterparty:{" "}
            <span className="text-slate-200">{detail.counterparty_name || "Unspecified"}</span> &bull; Status:{" "}
            <span className="text-slate-200">{detail.status}</span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <label className="pixel-btn-dark font-pixel flex cursor-pointer items-center gap-2 px-3 py-2 text-xs font-bold">
            <PixelUploadIcon className="h-4 w-4" />
            <span>Upload PDF / DOCX / TXT</span>
            <input type="file" accept=".pdf,.docx,.txt" onChange={handleFileUpload} className="hidden" />
          </label>
          <button
            onClick={handleRunAnalysis}
            disabled={!!busy || detail.documents.length === 0}
            className="pixel-btn-gold font-pixel px-4 py-2 text-xs font-bold disabled:opacity-40"
          >
            Run 6-Agent Analysis
          </button>
          <button
            onClick={handleExportReport}
            className="pixel-btn-dark font-pixel px-3 py-2 text-xs font-bold"
          >
            Export Report
          </button>
        </div>
      </div>

      {busy && (
        <div className="pixel-panel-gold px-4 py-2.5 text-xs text-[#f3c969]">
          {busy}
        </div>
      )}
      {error && (
        <div className="border-2 border-red-500 bg-red-950/70 px-4 py-2.5 text-xs text-red-300">
          {error}
        </div>
      )}

      {/* Pixel Navigation Tabs */}
      <div className="flex flex-wrap gap-2 border-b-2 border-[#232f5a] pb-2 text-xs font-bold">
        {(
          [
            ["overview", "Risks, Clauses & Obligations"],
            ["timeline", `Timeline (${analysis.timeline_items.length})`],
            ["qa", "Cited Q&A"],
            ["agents", `Agents & Approvals (${analysis.agent_messages.length})`],
          ] as Array<[Tab, string]>
        ).map(([id, label]) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={`font-pixel px-3 py-1.5 transition ${
              tab === id
                ? "border-2 border-[#f3c969] bg-[#141d3d] text-[#f3c969]"
                : "border-2 border-transparent text-slate-400 hover:text-slate-100"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === "overview" && (
        <div className="space-y-5">
          {/* Risk Heatmap Counters */}
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {riskCounts.map((item) => (
              <div key={item.sev} className="pixel-panel p-4">
                <div className="flex items-center justify-between">
                  <RiskBadge level={item.sev} />
                  <span className="font-pixel text-2xl font-bold text-slate-100">{item.count}</span>
                </div>
              </div>
            ))}
          </div>

          {/* Documents */}
          <div className="pixel-panel p-5">
            <div className="flex items-center gap-2">
              <PixelScrollIcon className="h-5 w-5" />
              <h3 className="font-pixel text-sm font-bold text-[#f3c969]">Uploaded Documents</h3>
            </div>
            {detail.documents.length === 0 ? (
              <p className="mt-2 text-xs text-slate-400">Upload a contract file above to begin ingestion.</p>
            ) : (
              <ul className="mt-3 space-y-2 text-xs">
                {detail.documents.map((doc) => (
                  <li
                    key={doc.id}
                    className="flex items-center justify-between border-2 border-[#25315c] bg-[#070b1a] px-3 py-2"
                  >
                    <span className="font-medium text-slate-200">{doc.filename}</span>
                    <span className="font-silk text-[10px] text-slate-400">
                      {doc.page_count ?? 1} PAGE(S) &bull; {doc.ingestion_status.toUpperCase()}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Risk Findings */}
          <div className="pixel-panel p-5">
            <div className="flex items-center gap-2">
              <PixelAlertIcon className="h-5 w-5" />
              <h3 className="font-pixel text-sm font-bold text-[#f3c969]">
                Arbitrated Risk Findings (Loki &amp; Tyr)
              </h3>
            </div>
            <div className="mt-3 space-y-3">
              {analysis.risk_findings.length === 0 && (
                <p className="text-xs text-slate-400">No risk findings yet. Run 6-Agent Analysis above.</p>
              )}
              {analysis.risk_findings.map((rf) => (
                <div key={rf.id} className="border-2 border-[#25315c] bg-[#070b1a] p-4">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-pixel text-sm font-bold text-slate-100">{rf.title}</span>
                    <div className="flex items-center gap-2">
                      <span className="font-silk text-[10px] text-slate-400">SCORE {rf.score}/100</span>
                      <RiskBadge level={rf.severity} />
                    </div>
                  </div>
                  <p className="mt-2 text-xs text-slate-300">{rf.description}</p>
                  {rf.recommendation && (
                    <p className="mt-2 text-xs text-emerald-300">
                      <strong>Recommendation:</strong> {rf.recommendation}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Clauses & Obligations */}
          <div className="grid gap-4 md:grid-cols-2">
            <div className="pixel-panel p-5">
              <h3 className="font-pixel text-sm font-bold text-[#f3c969]">Extracted Clauses (Thor)</h3>
              <div className="mt-3 space-y-2.5">
                {analysis.clauses.map((cl) => (
                  <div key={cl.id} className="border-2 border-[#25315c] bg-[#070b1a] p-3 text-xs">
                    <div className="font-bold text-slate-100">
                      {cl.clause_reference ? `[${cl.clause_reference}] ` : ""}
                      {cl.title}
                    </div>
                    <p className="mt-1 text-slate-300">{cl.summary}</p>
                    <p className="font-silk mt-1 text-[10px] text-slate-500">
                      PAGE {cl.page_number ?? "?"} &bull; CONF {Math.round(cl.confidence * 100)}%
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="pixel-panel p-5">
              <h3 className="font-pixel text-sm font-bold text-[#f3c969]">Obligations</h3>
              <div className="mt-3 space-y-2.5">
                {analysis.obligations.map((ob) => (
                  <div key={ob.id} className="border-2 border-[#25315c] bg-[#070b1a] p-3 text-xs">
                    <div className="font-bold text-emerald-300">{ob.obligated_party}</div>
                    <p className="mt-1 text-slate-200">{ob.description}</p>
                    {ob.penalty_summary && (
                      <p className="mt-1 text-[11px] text-amber-300">Penalty: {ob.penalty_summary}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {tab === "timeline" && (
        <div className="pixel-panel space-y-3 p-5">
          <div className="flex items-center gap-2">
            <PixelCalendarIcon className="h-5 w-5" />
            <h3 className="font-pixel text-sm font-bold text-[#f3c969]">
              Deterministic Timeline (Norns)
            </h3>
          </div>
          {analysis.timeline_items.length === 0 ? (
            <p className="text-xs text-slate-400">No timeline items computed yet.</p>
          ) : (
            analysis.timeline_items.map((item) => (
              <div key={item.id} className="border-2 border-[#25315c] bg-[#070b1a] p-4 text-xs">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-pixel font-bold text-slate-100">{item.title}</span>
                  <span className="font-silk border border-[#f3c969]/60 bg-[#141d3d] px-2 py-0.5 text-[10px] text-[#f3c969]">
                    {item.event_date}
                  </span>
                </div>
                {item.notice_deadline && (
                  <p className="mt-1 text-amber-300">Notice Cutoff: {item.notice_deadline}</p>
                )}
                {item.worst_case_impact && (
                  <p className="mt-1 text-slate-300">Worst Case: {item.worst_case_impact}</p>
                )}
                <p className="mt-1 text-[11px] text-slate-500">Basis: {item.calculation_basis}</p>
              </div>
            ))
          )}
        </div>
      )}

      {tab === "qa" && (
        <div className="pixel-panel space-y-4 p-5">
          <div className="flex items-center gap-2">
            <PixelQuillIcon className="h-5 w-5" />
            <h3 className="font-pixel text-sm font-bold text-[#f3c969]">
              Evidence-Backed Contract Q&amp;A
            </h3>
          </div>
          <form onSubmit={handleAsk} className="flex gap-2">
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask about renewal windows, liability caps, or obligations..."
              className="pixel-input flex-1 px-3 py-2 text-xs"
            />
            <button
              type="submit"
              disabled={!!busy}
              className="pixel-btn-gold font-pixel px-4 py-2 text-xs font-bold disabled:opacity-40"
            >
              ASK ODIN &rarr;
            </button>
          </form>

          {qaResult && (
            <div className="space-y-3 border-2 border-[#334173] bg-[#070b1a] p-4 text-xs">
              <span
                className={`font-silk text-[10px] font-bold ${
                  qaResult.grounded ? "text-emerald-400" : "text-amber-400"
                }`}
              >
                {qaResult.grounded ? "GROUNDED IN CONTRACT EVIDENCE" : "INSUFFICIENT EVIDENCE"}
              </span>
              <p className="text-sm leading-relaxed text-slate-100">{qaResult.answer}</p>
              {qaResult.citations.length > 0 && (
                <div className="space-y-2 border-t-2 border-[#232f5a] pt-3">
                  <p className="font-pixel font-bold text-[#f3c969]">Source Citations:</p>
                  {qaResult.citations.map((cit) => (
                    <div key={cit.chunk_id} className="border border-[#25315c] bg-[#0b1126] p-2.5">
                      <p className="font-silk text-[10px] text-[#f3c969]">
                        PAGE {cit.page_number ?? "?"} &bull; CLAUSE {cit.clause_reference || "N/A"}
                      </p>
                      <p className="mt-1 italic text-slate-300">&ldquo;{cit.quote}&rdquo;</p>
                    </div>
                  ))}
                </div>
              )}
              <p className="text-[11px] text-slate-500">{qaResult.disclaimer}</p>
            </div>
          )}
        </div>
      )}

      {tab === "agents" && (
        <div className="space-y-5">
          {/* Human Approvals */}
          <div className="pixel-panel space-y-3 p-5">
            <h3 className="font-pixel text-sm font-bold text-[#f3c969]">Human Approval Gates (Tyr)</h3>
            {analysis.approvals.length === 0 ? (
              <p className="text-xs text-slate-400">No approval gates triggered.</p>
            ) : (
              analysis.approvals.map((ap) => (
                <div key={ap.id} className="border-2 border-[#25315c] bg-[#070b1a] p-4 text-xs">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-pixel font-bold text-slate-100">{ap.title}</span>
                    <span className="font-silk border border-[#334173] bg-[#101733] px-2 py-0.5 text-[10px] uppercase text-slate-300">
                      {ap.status}
                    </span>
                  </div>
                  <p className="mt-1 text-slate-300">{ap.rationale}</p>
                  {ap.status === "pending" && (
                    <div className="mt-3 flex gap-2">
                      <button
                        onClick={() => handleApproval(ap.id, "approved")}
                        className="pixel-btn-gold font-pixel px-3 py-1 text-xs font-bold"
                      >
                        Approve
                      </button>
                      <button
                        onClick={() => handleApproval(ap.id, "rejected")}
                        className="border-2 border-red-500 bg-red-950/60 px-3 py-1 font-pixel text-xs font-bold text-red-300 hover:bg-red-900/60"
                      >
                        Reject
                      </button>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>

          {/* Heimdall Event Monitor */}
          <div className="pixel-panel space-y-3 p-5">
            <h3 className="font-pixel text-sm font-bold text-[#f3c969]">Heimdall Event Impact Monitor</h3>
            <form onSubmit={handleHeimdallEvent} className="grid gap-2 sm:grid-cols-3">
              <input
                required
                value={eventTitle}
                onChange={(e) => setEventTitle(e.target.value)}
                placeholder="Event title (e.g., Invoice delayed)"
                className="pixel-input px-3 py-2 text-xs"
              />
              <input
                required
                value={eventDesc}
                onChange={(e) => setEventDesc(e.target.value)}
                placeholder="Describe event update..."
                className="pixel-input px-3 py-2 text-xs"
              />
              <button
                type="submit"
                disabled={!!busy}
                className="pixel-btn-dark font-pixel px-3 py-2 text-xs font-bold"
              >
                Evaluate Event
              </button>
            </form>
            {eventAlert && (
              <div className="space-y-1 border-2 border-[#334173] bg-[#070b1a] p-3 text-xs">
                <RiskBadge level={eventAlert.severity} />
                <p className="mt-1 text-slate-200">{eventAlert.impact_summary}</p>
                <p className="text-emerald-300">Action: {eventAlert.recommended_action}</p>
              </div>
            )}
          </div>

          {/* Auditable Agent Messages */}
          <div className="pixel-panel space-y-2.5 p-5">
            <h3 className="font-pixel text-sm font-bold text-[#f3c969]">Auditable Agent Execution Log</h3>
            {analysis.agent_messages.map((msg) => (
              <div
                key={msg.id}
                className="flex items-start gap-3 border-2 border-[#25315c] bg-[#070b1a] p-3 text-xs"
              >
                <div className="mt-0.5 h-10 w-10 shrink-0 overflow-hidden">
                  <img
                    src={`/images/agents/${msg.agent_name.toLowerCase()}.png`}
                    alt={msg.agent_name}
                    className="h-full w-full object-contain"
                  />
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <span className="font-pixel font-bold text-[#f3c969]">
                      {msg.agent_name} &bull; {msg.stage}
                    </span>
                    <span className="font-silk text-[10px] text-slate-400">
                      {msg.status.toUpperCase()}
                    </span>
                  </div>
                  <p className="mt-1 text-slate-200">{msg.summary}</p>
                  {msg.tool_calls_summary.length > 0 && (
                    <p className="mt-1 text-[11px] text-slate-500">
                      Tools: {msg.tool_calls_summary.join(", ")}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {reportMd && (
        <div className="pixel-panel-gold space-y-2 p-5">
          <div className="flex items-center justify-between">
            <h3 className="font-pixel text-sm font-bold text-[#f3c969]">
              Executive Report (Markdown)
            </h3>
            <button
              onClick={() => setReportMd(null)}
              className="font-pixel text-xs text-slate-400 hover:text-[#f3c969]"
            >
              [CLOSE]
            </button>
          </div>
          <pre className="max-h-72 overflow-auto whitespace-pre-wrap border-2 border-[#25315c] bg-[#070b1a] p-3 text-xs text-slate-200">
            {reportMd}
          </pre>
        </div>
      )}
    </div>
  );
}
