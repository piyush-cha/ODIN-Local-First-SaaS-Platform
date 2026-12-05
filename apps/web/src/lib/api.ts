const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000/api/v1";

export interface AuthSession {
  access_token: string;
  user_id: string;
  organization_id: string;
  role: string;
}

export interface Contract {
  id: string;
  organization_id: string;
  title: string;
  contract_type: string;
  status: string;
  counterparty_name: string | null;
  effective_date: string | null;
  expiration_date: string | null;
  overall_risk_level: string | null;
  created_at: string;
}

export interface DocumentItem {
  id: string;
  contract_id: string;
  filename: string;
  file_size_bytes: number;
  page_count: number | null;
  ingestion_status: string;
  created_at: string;
}

export interface ContractDetail extends Contract {
  documents: DocumentItem[];
}

export interface Citation {
  chunk_id: string;
  document_id: string;
  page_number: number | null;
  clause_reference: string | null;
  section_title: string | null;
  quote: string;
}

export interface QuestionResponse {
  answer: string;
  grounded: boolean;
  citations: Citation[];
  disclaimer: string;
}

export interface ContractAnalysis {
  contract_id: string;
  overall_risk_level: string | null;
  status: string;
  clauses: Array<{
    id: string;
    clause_reference: string | null;
    category: string;
    title: string;
    summary: string;
    page_number: number | null;
    confidence: number;
  }>;
  obligations: Array<{
    id: string;
    obligated_party: string;
    description: string;
    recurrence: string | null;
    penalty_summary: string | null;
    status: string;
    confidence: number;
  }>;
  timeline_items: Array<{
    id: string;
    item_type: string;
    title: string;
    event_date: string;
    notice_deadline: string | null;
    worst_case_impact: string | null;
    calculation_basis: string;
  }>;
  risk_findings: Array<{
    id: string;
    severity: string;
    score: number;
    category: string;
    title: string;
    description: string;
    recommendation: string | null;
    confidence: number;
  }>;
  approvals: Array<{
    id: string;
    title: string;
    rationale: string;
    status: string;
    decision_note: string | null;
  }>;
  agent_messages: Array<{
    id: string;
    agent_name: string;
    stage: string;
    status: string;
    summary: string;
    confidence: number | null;
    tool_calls_summary: string[];
    error_detail: string | null;
  }>;
}

async function request<T>(path: string, init: RequestInit = {}, token?: string): Promise<T> {
  const headers = new Headers(init.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (!(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const odinApi = {
  register: (payload: {
    email: string;
    password: string;
    full_name: string;
    organization_name: string;
  }) => request<AuthSession>("/auth/register", { method: "POST", body: JSON.stringify(payload) }),

  login: (payload: { email: string; password: string }) =>
    request<AuthSession>("/auth/login", { method: "POST", body: JSON.stringify(payload) }),

  listContracts: (token: string) => request<Contract[]>("/contracts", {}, token),

  createContract: (
    token: string,
    payload: { title: string; contract_type: string; counterparty_name?: string }
  ) =>
    request<Contract>("/contracts", { method: "POST", body: JSON.stringify(payload) }, token),

  getContract: (token: string, contractId: string) =>
    request<ContractDetail>(`/contracts/${contractId}`, {}, token),

  uploadDocument: (token: string, contractId: string, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<DocumentItem>(
      `/contracts/${contractId}/documents`,
      { method: "POST", body: form },
      token
    );
  },

  analyzeContract: (token: string, contractId: string) =>
    request<{ id: string; status: string }>(
      `/contracts/${contractId}/analyze`,
      { method: "POST" },
      token
    ),

  getAnalysis: (token: string, contractId: string) =>
    request<ContractAnalysis>(`/contracts/${contractId}/analysis`, {}, token),

  askQuestion: (token: string, contractId: string, question: string) =>
    request<QuestionResponse>(
      `/contracts/${contractId}/ask`,
      { method: "POST", body: JSON.stringify({ question, top_k: 5 }) },
      token
    ),

  evaluateEvent: (
    token: string,
    contractId: string,
    payload: { event_type: string; title: string; description: string }
  ) =>
    request<{ event_id: string; alert: { severity: string; impact_summary: string; recommended_action: string } }>(
      `/contracts/${contractId}/events`,
      { method: "POST", body: JSON.stringify(payload) },
      token
    ),

  decideApproval: (token: string, approvalId: string, decision: "approved" | "rejected", note: string) =>
    request(
      `/approvals/${approvalId}/decide`,
      { method: "POST", body: JSON.stringify({ decision, note }) },
      token
    ),

  getReport: (token: string, contractId: string) =>
    request<{ title: string; markdown: string }>(`/contracts/${contractId}/report`, {}, token),
};
