export type Role = "REQUESTOR" | "REVIEWER" | "MANAGER" | "ADMIN";

export type Profile = {
  id: string;
  email: string;
  full_name: string;
  role: Role;
  department_id: string | null;
};

export type Department = {
  id: string;
  code: string;
  name: string;
  active: boolean;
};

export type Vendor = {
  id: string;
  name: string;
  registration_number: string;
  status: string;
  debarment_status: string;
  risk_rating: string;
};

export type ProcurementCase = {
  id: string;
  case_number: string | null;
  requestor_id: string;
  title: string;
  department_id: string;
  vendor_id: string | null;
  business_need: string;
  description: string;
  category: string;
  urgency: string;
  estimated_amount: number;
  currency: string;
  funding_source: string;
  budget_code: string;
  budget_confirmed: boolean;
  contract_term: string;
  recurring_cost: boolean;
  procurement_method: string;
  quotation_count: number;
  conflict_of_interest_disclosed: boolean;
  conflict_declaration_accepted: boolean;
  procurement_policy_acknowledged: boolean;
  requestor_certified: boolean;
  personal_data_involved: boolean;
  security_impact: boolean;
  accessibility_impact: boolean;
  requested_delivery_date: string | null;
  status: string;
  risk_level: string;
  ai_status: string;
  submitted_at: string | null;
  updated_at: string;
  requestor?: Profile;
  department?: Department;
  vendor?: Vendor;
};

export type RuleEvaluation = {
  id: string;
  rule_code: string | null;
  rule_title: string | null;
  rule_version: string | null;
  result: string;
  severity: string;
  reason: string;
  evidence_reference: string;
  evaluated_at: string;
};

export type AIReview = {
  status: string;
  summary: string;
  category: string;
  completeness_score: number;
  risk_level: string;
  missing_items: Array<{ item: string; reason: string; source_reference: string }>;
  risk_flags: Array<{ title: string; severity: string; explanation: string; source_reference: string }>;
  reviewer_questions: string[];
  recommended_action: string;
  model_identifier: string;
  prompt_version: string;
  generated_at: string | null;
};

export type Finding = {
  id: string;
  title: string;
  description: string;
  severity: string;
  status: string;
  source: string;
  evidence_reference: string;
  resolution_comment: string;
  created_at: string;
};

export type AuditEvent = {
  id: string;
  actor_name_snapshot: string;
  actor_role_snapshot: string;
  event_type: string;
  previous_status: string | null;
  new_status: string | null;
  description: string;
  occurred_at: string;
};

export type Dashboard = Record<string, unknown>;

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

export function getToken(): string | null {
  return localStorage.getItem("demo_token");
}

export function setToken(token: string | null): void {
  if (token) localStorage.setItem("demo_token", token);
  else localStorage.removeItem("demo_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (!response.ok) {
    let message = response.statusText;
    try {
      const body = await response.json();
      message = body.detail?.message ?? body.detail?.code ?? body.error?.message ?? message;
    } catch {
      // Keep status text when the server returns a non-JSON error.
    }
    throw new Error(message);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const api = {
  login: (email: string) => request<{ access_token: string }>("/auth/demo-login", { method: "POST", body: JSON.stringify({ email, password: "demo" }) }),
  me: () => request<Profile>("/me"),
  departments: () => request<Department[]>("/departments"),
  vendors: () => request<Vendor[]>("/vendors"),
  cases: () => request<ProcurementCase[]>("/cases"),
  caseDetail: (id: string) => request<ProcurementCase>(`/cases/${id}`),
  createCase: (body: Partial<ProcurementCase>) => request<ProcurementCase>("/cases", { method: "POST", body: JSON.stringify(body) }),
  updateCase: (id: string, body: Partial<ProcurementCase>) => request<ProcurementCase>(`/cases/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  submitCase: (id: string) => request<ProcurementCase>(`/cases/${id}/submit`, { method: "POST" }),
  evaluations: (id: string) => request<RuleEvaluation[]>(`/cases/${id}/evaluations`),
  aiReview: (id: string) => request<AIReview | null>(`/cases/${id}/ai-review`),
  findings: (id: string) => request<Finding[]>(`/cases/${id}/findings`),
  timeline: (id: string) => request<AuditEvent[]>(`/cases/${id}/timeline`),
  requestInfo: (id: string, message: string) => request(`/cases/${id}/information-requests`, { method: "POST", body: JSON.stringify({ message, requested_fields: ["quotation_count", "documents"], related_finding_ids: [] }) }),
  recommend: (id: string, decision: string, comment: string) => request(`/cases/${id}/recommendation`, { method: "POST", body: JSON.stringify({ decision, comment }) }),
  managementDecision: (id: string, decision: string, comment: string) => request(`/cases/${id}/management-decision`, { method: "POST", body: JSON.stringify({ decision, comment }) }),
  dashboard: (role: Role) => request<Dashboard>(role === "REQUESTOR" ? "/dashboards/requestor" : "/dashboards/management")
};
