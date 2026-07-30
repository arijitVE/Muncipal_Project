import { FormEvent, useEffect, useMemo, useState } from "react";
import {
  AIReview,
  AuditEvent,
  Department,
  Finding,
  getToken,
  ProcurementCase,
  Profile,
  RuleEvaluation,
  Vendor,
  api,
  setToken
} from "./api/client";

const demoUsers = [
  { email: "requestor@demo.gov", label: "Jordan Lee", role: "Requestor" },
  { email: "reviewer@demo.gov", label: "Morgan Reed", role: "Compliance Reviewer" },
  { email: "manager@demo.gov", label: "Taylor Brooks", role: "Management Approver" },
  { email: "admin@demo.gov", label: "Casey Admin", role: "Administrator" }
];

const currency = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });

function badgeClass(value: string): string {
  const lower = value.toLowerCase();
  if (["approved", "pass", "low", "ai_completed", "remediated"].includes(lower)) return "badge good";
  if (["information_required", "manual_review", "medium", "warning", "waiver_review"].includes(lower)) return "badge warn";
  if (["rejected", "fail", "high", "critical", "ai_failed", "open"].includes(lower)) return "badge danger";
  return "badge neutral";
}

function formatValue(value: unknown): string {
  if (typeof value === "number") return value.toLocaleString();
  if (typeof value === "object" && value !== null) return JSON.stringify(value);
  return String(value ?? "");
}

function Login({ onLogin }: { onLogin: (profile: Profile) => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function login(email: string) {
    setBusy(true);
    setError("");
    try {
      const token = await api.login(email);
      setToken(token.access_token);
      onLogin(await api.me());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to sign in.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="login-screen">
      <section className="login-panel" aria-labelledby="login-title">
        <p className="environment">Demonstration Environment - Fictional Data Only - Not GCC Authorized</p>
        <h1 id="login-title">Municipal Procurement Compliance Portal</h1>
        <p className="muted">
          Sign in with a seeded fictional account. Passwords are local demo-only and are not production credentials.
        </p>
        <div className="login-grid">
          {demoUsers.map((user) => (
            <button className="login-card" key={user.email} onClick={() => login(user.email)} disabled={busy}>
              <strong>{user.label}</strong>
              <span>{user.role}</span>
              <small>{user.email}</small>
            </button>
          ))}
        </div>
        {error && <p className="error">{error}</p>}
      </section>
    </main>
  );
}

function Metric({ label, value }: { label: string; value: unknown }) {
  return (
    <div className="metric">
      <span>{label}</span>
      <strong>{formatValue(value)}</strong>
    </div>
  );
}

function CaseListPanel({
  title,
  description,
  items,
  actionLabel,
  onOpen
}: {
  title: string;
  description: string;
  items: ProcurementCase[];
  actionLabel: string;
  onOpen: (id: string) => void;
}) {
  return (
    <section className="flow-panel">
      <div>
        <h3>{title}</h3>
        <p className="muted">{description}</p>
      </div>
      <div className="mini-case-list">
        {items.slice(0, 4).map((item) => (
          <button key={item.id} className="mini-case" onClick={() => onOpen(item.id)}>
            <span>
              <strong>{item.case_number ?? "Draft"}</strong>
              <small>{item.title}</small>
            </span>
            <span className={badgeClass(item.status)}>{item.status.replaceAll("_", " ")}</span>
          </button>
        ))}
        {!items.length && <div className="empty-state compact">Nothing in this lane.</div>}
      </div>
      <button onClick={() => items[0] && onOpen(items[0].id)} disabled={!items.length}>{actionLabel}</button>
    </section>
  );
}

function WorkflowGuide({ role }: { role: Profile["role"] }) {
  const stepsByRole = {
    REQUESTOR: [
      ["1", "Create draft", "Enter procurement, vendor, budget, declaration, and evidence details."],
      ["2", "Submit for review", "Deterministic rules run and advisory AI creates reviewer questions."],
      ["3", "Respond if returned", "Add missing evidence and resubmit without losing history."]
    ],
    REVIEWER: [
      ["1", "Open queue", "Inspect high-risk or aging cases assigned to compliance review."],
      ["2", "Review evidence", "Check rule failures, AI advisory flags, findings, documents, and timeline."],
      ["3", "Recommend", "Request information, route waiver, recommend approval, or recommend rejection."]
    ],
    MANAGER: [
      ["1", "Review recommendation", "Focus on cases in management review and unresolved risk."],
      ["2", "Decide", "Approve, reject, or return to compliance with required comments."],
      ["3", "Package evidence", "Use the audit trail and evidence package for the demo record."]
    ],
    ADMIN: [
      ["1", "Monitor all work", "See requestor, reviewer, and manager queues together."],
      ["2", "Validate controls", "Check rules, audit events, authorization behavior, and seeded data."],
      ["3", "Run the demo", "Walk the case from intake through final decision."]
    ]
  } as const;
  const steps = stepsByRole[role];
  return (
    <section className="journey">
      {steps.map(([number, title, text]) => (
        <div className="journey-step" key={number}>
          <span>{number}</span>
          <div>
            <strong>{title}</strong>
            <p>{text}</p>
          </div>
        </div>
      ))}
    </section>
  );
}

function nextActionFor(caseItem: ProcurementCase, role: Profile["role"]): { title: string; text: string } {
  if (caseItem.status === "DRAFT") {
    return {
      title: role === "REQUESTOR" ? "Finish intake and submit" : "Draft is still with the requestor",
      text: "Submission starts deterministic rules, advisory AI analysis, and the compliance review timeline."
    };
  }
  if (caseItem.status === "INFORMATION_REQUIRED") {
    return {
      title: role === "REQUESTOR" ? "Respond to compliance" : "Waiting for requestor response",
      text: "The requestor should add missing information or evidence, then resubmit so rules run again."
    };
  }
  if (caseItem.status === "COMPLIANCE_REVIEW") {
    return {
      title: role === "REVIEWER" ? "Complete compliance review" : "Compliance reviewer is assessing the case",
      text: "Review rules, evidence, AI advisory notes, and findings before requesting information, waiver, approval, or rejection."
    };
  }
  if (caseItem.status === "WAIVER_REVIEW") {
    return {
      title: role === "MANAGER" ? "Decide waiver request" : "Waiver is with management",
      text: "A waiver can be approved or rejected, but failed rule history remains visible."
    };
  }
  if (caseItem.status === "MANAGEMENT_REVIEW") {
    return {
      title: role === "MANAGER" ? "Make final decision" : "Awaiting management decision",
      text: "Management must enter a comment before approving, rejecting, or returning the case."
    };
  }
  if (caseItem.status === "APPROVED") {
    return { title: "Approved", text: "The completed case can be shown with audit history and evidence package output." };
  }
  if (caseItem.status === "REJECTED") {
    return { title: "Rejected", text: "The final decision and comments remain visible in the audit record." };
  }
  return { title: "Workflow status", text: "Use the tabs below to inspect case data, rule results, AI advisory output, findings, and audit history." };
}

function DashboardView({
  user,
  cases,
  onOpenCase,
  onCreate
}: {
  user: Profile;
  cases: ProcurementCase[];
  onOpenCase: (id: string) => void;
  onCreate: () => void;
}) {
  const drafts = cases.filter((item) => item.status === "DRAFT");
  const informationRequired = cases.filter((item) => item.status === "INFORMATION_REQUIRED");
  const complianceReview = cases.filter((item) => item.status === "COMPLIANCE_REVIEW");
  const managementReview = cases.filter((item) => item.status === "MANAGEMENT_REVIEW");
  const waiverReview = cases.filter((item) => item.status === "WAIVER_REVIEW");
  const highRisk = cases.filter((item) => ["HIGH", "CRITICAL"].includes(item.risk_level));
  const decided = cases.filter((item) => ["APPROVED", "REJECTED"].includes(item.status));
  const totalValue = cases.reduce((sum, item) => sum + item.estimated_amount, 0);

  const roleTitle = {
    REQUESTOR: "Requestor Workbench",
    REVIEWER: "Compliance Review Workbench",
    MANAGER: "Management Decision Workbench",
    ADMIN: "Administrator Demo Console"
  }[user.role];

  const roleSubtitle = {
    REQUESTOR: "Create requests, track status, and respond when compliance asks for more information.",
    REVIEWER: "Work the compliance queue, inspect rule failures, and prepare recommendations for management.",
    MANAGER: "Focus on recommended cases, final decisions, waivers, and evidence package readiness.",
    ADMIN: "See the whole fictional workflow across roles for setup, validation, and demo rehearsal."
  }[user.role];

  return (
    <section className="dashboard-page">
      <div className="workbench-hero">
        <div>
          <p className="eyebrow">{user.role.replaceAll("_", " ")}</p>
          <h1>{roleTitle}</h1>
          <p>{roleSubtitle}</p>
        </div>
        <div className="hero-actions">
          {(user.role === "REQUESTOR" || user.role === "ADMIN") && <button className="primary" onClick={onCreate}>Create request</button>}
          <button onClick={() => cases[0] && onOpenCase(cases[0].id)} disabled={!cases.length}>Open case workspace</button>
        </div>
      </div>

      <WorkflowGuide role={user.role} />

      {user.role === "REQUESTOR" && (
        <>
          <div className="metric-grid role-metrics">
            <Metric label="Draft requests" value={drafts.length} />
            <Metric label="Need my response" value={informationRequired.length} />
            <Metric label="Under review" value={complianceReview.length + managementReview.length + waiverReview.length} />
            <Metric label="Final decisions" value={decided.length} />
          </div>
          <div className="role-lanes">
            <CaseListPanel title="Continue Drafts" description="Finish intake and submit when declarations are complete." items={drafts} actionLabel="Open first draft" onOpen={onOpenCase} />
            <CaseListPanel title="Needs My Response" description="Compliance has requested missing information or evidence." items={informationRequired} actionLabel="Respond to first request" onOpen={onOpenCase} />
            <CaseListPanel title="Track Submitted Requests" description="Watch automated review, compliance review, and management decision status." items={cases.filter((item) => item.status !== "DRAFT")} actionLabel="Open latest submitted" onOpen={onOpenCase} />
          </div>
        </>
      )}

      {user.role === "REVIEWER" && (
        <>
          <div className="metric-grid role-metrics">
            <Metric label="Ready for compliance" value={complianceReview.length} />
            <Metric label="High or critical risk" value={highRisk.length} />
            <Metric label="Information returned" value={informationRequired.length} />
            <Metric label="Waiver review" value={waiverReview.length} />
          </div>
          <div className="role-lanes">
            <CaseListPanel title="Review Queue" description="Open submissions, inspect rule results, and create reviewer findings." items={complianceReview} actionLabel="Start review" onOpen={onOpenCase} />
            <CaseListPanel title="Risk Hotlist" description="Prioritize high-value cases with failed rules or manual-review results." items={highRisk} actionLabel="Open highest risk" onOpen={onOpenCase} />
            <CaseListPanel title="Waiting on Requestor" description="Returned cases stay visible while the requestor gathers evidence." items={informationRequired} actionLabel="Check returned case" onOpen={onOpenCase} />
          </div>
        </>
      )}

      {user.role === "MANAGER" && (
        <>
          <div className="metric-grid role-metrics">
            <Metric label="Awaiting decision" value={managementReview.length} />
            <Metric label="Waivers pending" value={waiverReview.length} />
            <Metric label="High-risk exposure" value={currency.format(highRisk.reduce((sum, item) => sum + item.estimated_amount, 0))} />
            <Metric label="Total demo value" value={currency.format(totalValue)} />
          </div>
          <div className="role-lanes">
            <CaseListPanel title="Management Decisions" description="Review recommendation, findings, rule history, and AI advisory context." items={managementReview} actionLabel="Open decision case" onOpen={onOpenCase} />
            <CaseListPanel title="Waiver Attention" description="Approve or reject waiver requests, then route back to compliance review." items={waiverReview} actionLabel="Open waiver case" onOpen={onOpenCase} />
            <CaseListPanel title="Completed Decisions" description="Show final disposition and evidence package readiness." items={decided} actionLabel="Open completed case" onOpen={onOpenCase} />
          </div>
        </>
      )}

      {user.role === "ADMIN" && (
        <>
          <div className="metric-grid role-metrics">
            <Metric label="All cases" value={cases.length} />
            <Metric label="Active workflow" value={cases.filter((item) => !["APPROVED", "REJECTED", "CLOSED"].includes(item.status)).length} />
            <Metric label="Risk cases" value={highRisk.length} />
            <Metric label="Demo value" value={currency.format(totalValue)} />
          </div>
          <div className="role-lanes">
            <CaseListPanel title="Requestor View" description="Drafts and returned items." items={[...drafts, ...informationRequired]} actionLabel="Open requestor lane" onOpen={onOpenCase} />
            <CaseListPanel title="Reviewer View" description="Compliance queue and risk hotlist." items={[...complianceReview, ...highRisk]} actionLabel="Open reviewer lane" onOpen={onOpenCase} />
            <CaseListPanel title="Manager View" description="Final decisions and waivers." items={[...managementReview, ...waiverReview]} actionLabel="Open manager lane" onOpen={onOpenCase} />
          </div>
        </>
      )}
    </section>
  );
}

function CaseTable({
  cases,
  selectedId,
  onSelect
}: {
  cases: ProcurementCase[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Case</th>
            <th>Department</th>
            <th>Amount</th>
            <th>Status</th>
            <th>Risk</th>
            <th>Updated</th>
          </tr>
        </thead>
        <tbody>
          {cases.map((item) => (
            <tr key={item.id} className={selectedId === item.id ? "selected-row" : ""} onClick={() => onSelect(item.id)}>
              <td>
                <button className="link-button" onClick={() => onSelect(item.id)}>
                  {item.case_number ?? "Draft"}
                </button>
                <div className="subtle">{item.title}</div>
              </td>
              <td>{item.department?.name ?? item.department_id}</td>
              <td>{currency.format(item.estimated_amount)}</td>
              <td><span className={badgeClass(item.status)}>{item.status.replaceAll("_", " ")}</span></td>
              <td><span className={badgeClass(item.risk_level)}>{item.risk_level}</span></td>
              <td>{new Date(item.updated_at).toLocaleDateString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {!cases.length && <div className="empty-state">No cases match this view.</div>}
    </div>
  );
}

function IntakeForm({
  departments,
  vendors,
  onCreated
}: {
  departments: Department[];
  vendors: Vendor[];
  onCreated: (item: ProcurementCase) => void;
}) {
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const parks = departments.find((dept) => dept.code === "PARKS") ?? departments[0];
  const civicSoft = vendors.find((vendor) => vendor.name.includes("CivicSoft")) ?? vendors[0];

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setError("");
    const form = new FormData(event.currentTarget);
    try {
      const created = await api.createCase({
        title: String(form.get("title")),
        department_id: String(form.get("department_id")),
        vendor_id: String(form.get("vendor_id")),
        business_need: String(form.get("business_need")),
        description: String(form.get("description")),
        category: String(form.get("category")),
        estimated_amount: Number(form.get("estimated_amount")),
        funding_source: String(form.get("funding_source")),
        budget_code: String(form.get("budget_code")),
        budget_confirmed: form.get("budget_confirmed") === "on",
        procurement_method: String(form.get("procurement_method")),
        quotation_count: Number(form.get("quotation_count")),
        conflict_declaration_accepted: form.get("conflict_declaration_accepted") === "on",
        procurement_policy_acknowledged: form.get("procurement_policy_acknowledged") === "on",
        requestor_certified: form.get("requestor_certified") === "on",
        security_impact: form.get("security_impact") === "on",
        personal_data_involved: form.get("personal_data_involved") === "on",
        accessibility_impact: form.get("accessibility_impact") === "on"
      });
      onCreated(created);
      event.currentTarget.reset();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to save case.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className="panel">
      <div className="section-heading">
        <h2>Create Procurement Request</h2>
        <span className="badge neutral">Draft intake</span>
      </div>
      <form className="intake-grid" onSubmit={submit}>
        <label>
          Procurement title
          <input name="title" defaultValue="Parks Asset Management Software Subscription" required />
        </label>
        <label>
          Department
          <select name="department_id" defaultValue={parks?.id} required>
            {departments.map((dept) => <option key={dept.id} value={dept.id}>{dept.name}</option>)}
          </select>
        </label>
        <label>
          Vendor
          <select name="vendor_id" defaultValue={civicSoft?.id}>
            {vendors.map((vendor) => <option key={vendor.id} value={vendor.id}>{vendor.name}</option>)}
          </select>
        </label>
        <label>
          Category
          <select name="category" defaultValue="SOFTWARE">
            <option value="SOFTWARE">Software</option>
            <option value="GOODS_SERVICES">Goods and services</option>
            <option value="PROFESSIONAL_SERVICES">Professional services</option>
            <option value="PUBLIC_WORKS">Public works</option>
          </select>
        </label>
        <label>
          Estimated amount
          <input name="estimated_amount" type="number" min="0" defaultValue="85000" required />
        </label>
        <label>
          Procurement method
          <select name="procurement_method" defaultValue="COMPETITIVE_BID">
            <option value="COMPETITIVE_BID">Competitive bid</option>
            <option value="REQUEST_FOR_PROPOSAL">Request for proposal</option>
            <option value="COOPERATIVE_PURCHASING">Cooperative purchasing</option>
            <option value="EMERGENCY">Emergency procurement</option>
            <option value="SOLE_SOURCE">Sole source</option>
            <option value="EXISTING_CONTRACT">Existing contract</option>
          </select>
        </label>
        <label>
          Quotations obtained
          <input name="quotation_count" type="number" min="0" defaultValue="1" />
        </label>
        <label>
          Funding source
          <input name="funding_source" defaultValue="Capital Improvement Fund" />
        </label>
        <label>
          Budget code
          <input name="budget_code" defaultValue="PARKS-CIP-2026" />
        </label>
        <label className="wide">
          Business need
          <textarea name="business_need" defaultValue="Replace disconnected spreadsheets used to track parks assets and maintenance." />
        </label>
        <label className="wide">
          Description
          <textarea name="description" defaultValue="Cloud-hosted asset management software subscription for parks equipment and facilities." />
        </label>
        <div className="check-row wide">
          <label><input type="checkbox" name="budget_confirmed" defaultChecked /> Budget confirmed</label>
          <label><input type="checkbox" name="conflict_declaration_accepted" defaultChecked /> Conflict declaration accepted</label>
          <label><input type="checkbox" name="procurement_policy_acknowledged" defaultChecked /> Policy acknowledged</label>
          <label><input type="checkbox" name="requestor_certified" defaultChecked /> Requestor certified</label>
          <label><input type="checkbox" name="security_impact" defaultChecked /> Security impact</label>
          <label><input type="checkbox" name="personal_data_involved" /> Personal data</label>
          <label><input type="checkbox" name="accessibility_impact" /> Accessibility impact</label>
        </div>
        {error && <p className="error wide">{error}</p>}
        <div className="command-row wide">
          <button className="primary" disabled={saving}>{saving ? "Saving..." : "Save Draft"}</button>
        </div>
      </form>
    </section>
  );
}

function CaseWorkspace({
  selected,
  user,
  onChanged
}: {
  selected: ProcurementCase | null;
  user: Profile;
  onChanged: () => void;
}) {
  const [tab, setTab] = useState("overview");
  const [evaluations, setEvaluations] = useState<RuleEvaluation[]>([]);
  const [aiReview, setAiReview] = useState<AIReview | null>(null);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [timeline, setTimeline] = useState<AuditEvent[]>([]);
  const [error, setError] = useState("");
  const [busyAction, setBusyAction] = useState("");

  useEffect(() => {
    if (!selected) return;
    setError("");
    Promise.all([
      api.evaluations(selected.id).then(setEvaluations),
      api.aiReview(selected.id).then(setAiReview),
      api.findings(selected.id).then(setFindings),
      api.timeline(selected.id).then(setTimeline)
    ]).catch((err) => setError(err.message));
  }, [selected?.id]);

  async function runAction(label: string, action: () => Promise<unknown>) {
    setBusyAction(label);
    setError("");
    try {
      await action();
      await onChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Action failed.");
    } finally {
      setBusyAction("");
    }
  }

  if (!selected) {
    return <aside className="workspace empty-state">Select a case to open the compliance workspace.</aside>;
  }

  const canReview = user.role === "REVIEWER" || user.role === "ADMIN";
  const canManage = user.role === "MANAGER" || user.role === "ADMIN";
  const canSubmitDraft = user.role === "REQUESTOR" && selected.status === "DRAFT";
  const nextAction = nextActionFor(selected, user.role);

  return (
    <aside className="workspace">
      <div className="case-header">
        <div>
          <div className="case-number">{selected.case_number ?? "Draft case"}</div>
          <h2>{selected.title}</h2>
          <p>{selected.department?.name} - {currency.format(selected.estimated_amount)}</p>
        </div>
        <div className="status-stack">
          <span className={badgeClass(selected.status)}>{selected.status.replaceAll("_", " ")}</span>
          <span className={badgeClass(selected.risk_level)}>{selected.risk_level} risk</span>
        </div>
      </div>

      <div className="stage-banner">
        <span className={badgeClass(selected.status)}>{selected.status.replaceAll("_", " ")}</span>
        <div>
          <strong>{nextAction.title}</strong>
          <p>{nextAction.text}</p>
        </div>
      </div>

      <div className="command-row">
        {canSubmitDraft && <button className="primary" onClick={() => runAction("submit", () => api.submitCase(selected.id))}>Submit</button>}
        {canReview && selected.status === "COMPLIANCE_REVIEW" && (
          <>
            <button onClick={() => runAction("info", () => api.requestInfo(selected.id, "Please provide additional quotation evidence and any security assessment."))}>Request info</button>
            <button onClick={() => runAction("recommend", () => api.recommend(selected.id, "RECOMMEND_APPROVAL", "Recommend approval after human review of open findings."))}>Recommend approval</button>
            <button onClick={() => runAction("reject", () => api.recommend(selected.id, "RECOMMEND_REJECTION", "Recommend rejection based on unresolved procurement risks."))}>Recommend rejection</button>
          </>
        )}
        {canManage && selected.status === "MANAGEMENT_REVIEW" && (
          <>
            <button className="primary" onClick={() => runAction("approve", () => api.managementDecision(selected.id, "APPROVE", "Approved for demonstration after management review."))}>Approve</button>
            <button onClick={() => runAction("return", () => api.managementDecision(selected.id, "RETURN", "Returned to compliance for additional review."))}>Return</button>
            <button className="danger-button" onClick={() => runAction("reject", () => api.managementDecision(selected.id, "REJECT", "Rejected for demonstration based on unresolved risk."))}>Reject</button>
          </>
        )}
        {busyAction && <span className="subtle">Working on {busyAction}...</span>}
      </div>

      {error && <div className="notice error">{error}</div>}

      <div className="tabs" role="tablist" aria-label="Case workspace tabs">
        {["overview", "rules", "ai", "findings", "timeline"].map((item) => (
          <button key={item} className={tab === item ? "active" : ""} onClick={() => setTab(item)}>{item}</button>
        ))}
      </div>

      {tab === "overview" && (
        <div className="detail-grid">
          <Metric label="Requestor" value={selected.requestor?.full_name ?? selected.requestor_id} />
          <Metric label="Vendor" value={selected.vendor?.name ?? "No vendor"} />
          <Metric label="Method" value={selected.procurement_method.replaceAll("_", " ")} />
          <Metric label="Quotations" value={selected.quotation_count} />
          <Metric label="Budget confirmed" value={selected.budget_confirmed ? "Yes" : "No"} />
          <Metric label="Security impact" value={selected.security_impact ? "Yes" : "No"} />
          <div className="wide-text">
            <h3>Business Need</h3>
            <p>{selected.business_need}</p>
            <h3>Description</h3>
            <p>{selected.description}</p>
          </div>
        </div>
      )}

      {tab === "rules" && (
        <div className="stack">
          {evaluations.map((item) => (
            <div className="rule-row" key={item.id}>
              <span className={badgeClass(item.result)}>{item.result.replaceAll("_", " ")}</span>
              <div>
                <strong>{item.rule_code} v{item.rule_version} - {item.rule_title}</strong>
                <p>{item.reason}</p>
                <small>Severity: {item.severity} | Evidence: {item.evidence_reference || "Not applicable"}</small>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === "ai" && (
        <div className="stack">
          {aiReview ? (
            <>
              <div className="notice">AI output is advisory. Only authorized human users can approve, reject, waive, or award.</div>
              <p>{aiReview.summary}</p>
              <div className="detail-grid">
                <Metric label="AI status" value={aiReview.status} />
                <Metric label="Completeness" value={`${aiReview.completeness_score}%`} />
                <Metric label="AI-indicated risk" value={aiReview.risk_level} />
                <Metric label="Model" value={aiReview.model_identifier} />
              </div>
              <h3>Missing Items</h3>
              {aiReview.missing_items.map((item, index) => <p key={index}>- {item.item}: {item.reason}</p>)}
              <h3>Suggested Reviewer Questions</h3>
              {aiReview.reviewer_questions.map((question, index) => <p key={index}>- {question}</p>)}
            </>
          ) : (
            <div className="empty-state">AI analysis is unavailable. Complete manual review using rule results.</div>
          )}
        </div>
      )}

      {tab === "findings" && (
        <div className="stack">
          {findings.map((item) => (
            <div className="finding-row" key={item.id}>
              <span className={badgeClass(item.severity)}>{item.severity}</span>
              <div>
                <strong>{item.title}</strong>
                <p>{item.description}</p>
                <small>{item.source} | {item.status}</small>
              </div>
            </div>
          ))}
          {!findings.length && <div className="empty-state">No findings recorded.</div>}
        </div>
      )}

      {tab === "timeline" && (
        <div className="timeline">
          {timeline.map((event) => (
            <div className="timeline-item" key={event.id}>
              <strong>{event.event_type.replaceAll("_", " ")}</strong>
              <p>{event.description}</p>
              <small>{event.actor_name_snapshot} ({event.actor_role_snapshot}) - {new Date(event.occurred_at).toLocaleString()}</small>
            </div>
          ))}
        </div>
      )}
    </aside>
  );
}

export default function App() {
  const [user, setUser] = useState<Profile | null>(null);
  const [view, setView] = useState("dashboard");
  const [cases, setCases] = useState<ProcurementCase[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [refreshKey, setRefreshKey] = useState(0);
  const [error, setError] = useState("");

  const casesLabel = {
    REQUESTOR: "My Requests",
    REVIEWER: "Review Queue",
    MANAGER: "Decision Cases",
    ADMIN: "All Cases"
  }[user?.role ?? "REQUESTOR"];

  async function load() {
    if (!user) return;
    const [caseRows, deptRows, vendorRows] = await Promise.all([api.cases(), api.departments(), api.vendors()]);
    setCases(caseRows);
    setDepartments(deptRows);
    setVendors(vendorRows);
    if (!selectedId && caseRows[0]) setSelectedId(caseRows[0].id);
    setRefreshKey((value) => value + 1);
  }

  useEffect(() => {
    if (!getToken()) return;
    api.me().then(setUser).catch(() => setToken(null));
  }, []);

  useEffect(() => {
    if (!user) return;
    load().catch((err) => setError(err.message));
  }, [user?.id]);

  const selected = useMemo(() => cases.find((item) => item.id === selectedId) ?? null, [cases, selectedId]);

  function openCase(id: string) {
    setSelectedId(id);
    setView("cases");
  }

  if (!user) return <Login onLogin={setUser} />;

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <strong>Municipal Procurement Compliance Portal</strong>
          <span>Demonstration Environment - Fictional Data Only - Not GCC Authorized</span>
        </div>
        <div className="user-chip">
          <span>{user.full_name}</span>
          <strong>{user.role}</strong>
          <button onClick={() => { setToken(null); setUser(null); }}>Sign out</button>
        </div>
      </header>
      <div className="main-layout">
        <nav className="sidebar" aria-label="Main navigation">
          <button className={view === "dashboard" ? "active" : ""} onClick={() => setView("dashboard")}>
            {user.role === "REQUESTOR" ? "Requestor Home" : user.role === "REVIEWER" ? "Reviewer Home" : user.role === "MANAGER" ? "Manager Home" : "Admin Home"}
          </button>
          <button className={view === "cases" ? "active" : ""} onClick={() => setView("cases")}>{casesLabel}</button>
          {(user.role === "REQUESTOR" || user.role === "ADMIN") && (
            <button className={view === "create" ? "active" : ""} onClick={() => setView("create")}>New Request</button>
          )}
        </nav>
        <main className="content">
          {error && <div className="notice error">{error}</div>}
          {view === "dashboard" && (
            <DashboardView
              user={user}
              cases={cases}
              onOpenCase={openCase}
              onCreate={() => setView("create")}
            />
          )}
          {view === "create" && (
            <IntakeForm
              departments={departments}
              vendors={vendors}
              onCreated={(item) => {
                setCases((existing) => [item, ...existing]);
                setSelectedId(item.id);
                setView("cases");
              }}
            />
          )}
          {view === "cases" && (
            <section className="split-view">
              <div>
                <div className="section-heading">
                  <h2>{casesLabel}</h2>
                  <button onClick={() => load()}>Refresh</button>
                </div>
                <CaseTable cases={cases} selectedId={selectedId} onSelect={setSelectedId} />
              </div>
              <CaseWorkspace selected={selected} user={user} onChanged={load} />
            </section>
          )}
        </main>
      </div>
    </div>
  );
}
