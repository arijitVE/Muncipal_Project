# Municipal Procurement Compliance Portal

## Full-Stack Demonstration Application — Product and Technical Specification

**Document purpose:** Implementation specification for a coding agent  
**Version:** 1.0  
**Date:** 30 July 2026  
**Application type:** Functional demonstration / prototype  
**Target production platform:** Microsoft 365 GCC Moderate, Power Platform Government, and approved Azure Government services  
**Prototype stack:** React, FastAPI, PostgreSQL/Supabase, Supabase Storage, OpenAI API, and charting/PDF libraries

---

## 1. Instructions to the Coding Agent

Build a polished, end-to-end demonstration of an AI-assisted municipal procurement compliance workflow.

The demonstration must show:

1. A municipal employee creating and submitting a procurement request.
2. A deterministic, versioned compliance rule engine evaluating the request.
3. An AI assistant summarizing the request and identifying possible risks, missing information, and reviewer questions.
4. A compliance reviewer examining the original submission, uploaded evidence, rule results, and AI analysis.
5. A reviewer requesting information, recommending approval, recommending rejection, or routing the case for a waiver.
6. A management user making the final approval or rejection decision.
7. A complete audit timeline that records all material actions.
8. Operational and management dashboards.
9. Generation of a downloadable case evidence package.

The application is a technology-independent prototype of a solution intended for Microsoft 365 GCC Moderate and Azure Government. It must use only fictional demonstration data.

The prototype must never claim that it is:

- GCC Moderate compliant.
- FedRAMP authorized.
- An authority-to-operate package.
- Connected to a real government tenant.
- Suitable for real municipal or regulated data.
- Making legal or procurement decisions autonomously.

All AI output is advisory. Only authorized human users can approve, reject, waive, or award a procurement request.

---

## 2. Product Summary

### 2.1 Product name

**Municipal Procurement Compliance Portal**

### 2.2 Problem statement

Municipal procurement teams often manage requests, vendor records, supporting documents, policy checks, findings, approvals, and audit evidence across disconnected email messages, spreadsheets, shared drives, and manual checklists.

This creates several problems:

- Procurement requests may be incomplete.
- Policy checks may be applied inconsistently.
- Reviewers may interpret the same policy differently.
- Vendor and evidence information may be difficult to locate.
- Approval history may not be fully traceable.
- Management may lack reliable operational reporting.
- Manual first-pass review can delay the procurement cycle.

### 2.3 Proposed demonstration

The prototype centralizes procurement intake, vendor information, evidence, automated rules, AI-assisted review, human decisions, and reporting.

The prototype must demonstrate the intended business behavior of the proposed GCC solution while clearly separating:

- **Deterministic rules:** repeatable policy checks.
- **AI assistance:** summaries, categorization, risk indicators, and questions.
- **Human authority:** approval, rejection, waiver, and final disposition.

---

## 3. Goals and Non-Goals

### 3.1 Goals

- Demonstrate one complete procurement case from submission to final decision.
- Provide separate user experiences for requestors, compliance reviewers, and management.
- Make every rule result traceable to a rule ID and rule version.
- Require supporting evidence for relevant findings.
- Present AI results as advisory content.
- Continue the workflow if AI is unavailable.
- Maintain an attributable, timestamped audit trail.
- Generate useful dashboards from prototype data.
- Produce a downloadable evidence package for a completed case.
- Use a Microsoft-style interface that helps the client imagine the production Power Platform solution.

### 3.2 Non-goals

Do not implement the following in the first version:

- Real Microsoft 365 GCC authentication.
- Real Azure Government services.
- Real municipal data.
- Real ERP or financial system integration.
- Real vendor self-service portal.
- Real contract award or purchase order generation.
- Autonomous procurement decisions.
- Full policy-document RAG.
- Production security certification.
- Real Purview, DLP, Sentinel, Defender, or Key Vault integration.
- Complex multi-tenant support.
- Real electronic signatures.
- Real email delivery unless it is trivial and optional.
- Celery, Redis, Kafka, or a separate event bus unless a clear technical need appears.

---

## 4. User Roles and Permissions

### 4.1 Requestor

A municipal employee or department representative who creates procurement requests.

Capabilities:

- Sign in.
- View their own dashboard.
- Create, save, edit, and submit draft procurement requests.
- Add vendor information.
- Upload supporting documents.
- View automated analysis after submission.
- View case status.
- Respond to requests for additional information.
- Resubmit a returned case.
- View the final decision and comments.
- Download the final evidence package when permitted.

Restrictions:

- Cannot view other departments' cases unless explicitly authorized.
- Cannot edit a case while it is under active review.
- Cannot alter rule results, AI results, audit events, or decisions.

### 4.2 Compliance Reviewer

A procurement or compliance specialist who performs detailed review.

Capabilities:

- View the compliance work queue.
- Filter cases by status, department, amount, risk, and age.
- Open cases assigned to them or available to their review group.
- Review request data, vendor data, uploaded documents, rule results, AI analysis, and case history.
- Create findings.
- Request additional information.
- Resolve or dismiss findings with an explanation.
- Recommend approval.
- Recommend rejection.
- Route a case to waiver review.
- Add reviewer comments.

Restrictions:

- Cannot issue the final management decision unless the user also has management authority.
- Cannot edit the original requestor-provided values without an attributable correction workflow.
- Cannot delete audit events.

### 4.3 Management Approver

A procurement manager or authorized municipal approver.

Capabilities:

- View cases recommended for management decision.
- Review the complete case record.
- Review rule failures, findings, exceptions, reviewer recommendation, and AI analysis.
- Approve the procurement request.
- Reject the procurement request.
- Return it to compliance review.
- Approve or reject a waiver.
- Enter required decision comments.
- View management dashboards.
- Download the evidence package.

Restrictions:

- Cannot silently modify historical rule results or reviewer decisions.
- Cannot finalize a decision without a mandatory comment.

### 4.4 System Administrator

For the prototype, the management user may also act as administrator.

Capabilities:

- Manage demo users and roles.
- View and manage departments.
- View and manage versioned compliance rules.
- Activate a new rule version.
- View all cases and audit events.
- Seed or reset demonstration data.

### 4.5 Role matrix

| Capability | Requestor | Reviewer | Management | Administrator |
|---|---:|---:|---:|---:|
| Create case | Yes | No | No | Yes |
| Edit own draft | Yes | No | No | Yes |
| Submit case | Yes | No | No | Yes |
| View own cases | Yes | Yes | Yes | Yes |
| View review queue | No | Yes | Yes | Yes |
| Create finding | No | Yes | Yes | Yes |
| Request information | No | Yes | Yes | Yes |
| Recommend decision | No | Yes | Yes | Yes |
| Final approval/rejection | No | No | Yes | Yes |
| Manage rules | No | No | No | Yes |
| View all audit events | No | Limited | Yes | Yes |
| View management dashboards | No | Limited | Yes | Yes |

---

## 5. Five-Layer Architecture

The prototype must visibly map to the client's proposed five-layer production architecture.

### Layer 1 — Experience

**Prototype implementation:**

- React web application.
- Requestor portal.
- Reviewer work queue.
- Case workspace.
- Management dashboard.
- Rule administration.
- Responsive desktop-first design.

**Production mapping:**

- Power Apps Canvas App.
- Dataverse model-driven application.
- Microsoft Teams Government.
- SharePoint Government.

### Layer 2 — Compliance and Process

**Prototype implementation:**

- FastAPI workflow service.
- Server-side state machine.
- Versioned deterministic rule engine.
- Findings and exception workflow.
- Human review and approval controls.

**Production mapping:**

- Power Automate Government.
- Dataverse business logic.
- Power Platform Approvals.
- Versioned compliance rules.
- Managed exceptions and escalations.

### Layer 3 — Data and Evidence

**Prototype implementation:**

- PostgreSQL database.
- Supabase Auth.
- Supabase Storage.
- Case records.
- Vendor records.
- Document manifest.
- Findings.
- Rule evaluation records.
- Immutable-style audit events.

**Production mapping:**

- Microsoft Dataverse Government.
- Approved SharePoint Government document storage.
- Retention and record controls.
- Municipal system of record.

### Layer 4 — Intelligence and Reporting

**Prototype implementation:**

- Commercial OpenAI API with fictional data only.
- Structured AI analysis.
- React dashboard charts.
- Evidence-grounded case summaries.

**Production mapping:**

- Client-approved Azure Government AI or document services.
- Power BI for US Government.
- Approved semantic models.
- Government-cloud-only endpoints.

### Layer 5 — Security and Operations

**Prototype implementation:**

- Supabase authentication.
- Role-based access control.
- Backend authorization checks.
- Environment-based secrets.
- Audit events.
- Structured logs.
- Health endpoint.
- Database migrations.

**Production mapping:**

- Microsoft Entra ID.
- Conditional Access and MFA.
- Microsoft Purview.
- Data Loss Prevention policies.
- Azure Key Vault.
- Microsoft Defender.
- Microsoft Sentinel.
- Azure Monitor.
- Power Platform managed solutions and ALM.

---

## 6. Recommended Technology Stack

### 6.1 Frontend

- React 18+.
- Vite.
- TypeScript preferred. JavaScript is acceptable only if development speed requires it.
- React Router.
- TanStack Query for server state.
- React Hook Form with Zod validation.
- Microsoft Fluent UI React components or a close Microsoft-style component library.
- Recharts for dashboards.
- Axios or a typed fetch wrapper.
- Day.js or date-fns for dates.

### 6.2 Backend

- Python 3.12+.
- FastAPI.
- Pydantic v2.
- SQLAlchemy 2.x.
- Alembic.
- PostgreSQL driver: asyncpg.
- Supabase JWT validation.
- OpenAI official Python SDK.
- ReportLab for PDF generation.
- python-multipart for uploads.
- Structured JSON logging.

### 6.3 Data and storage

- Supabase PostgreSQL.
- Supabase Auth.
- Supabase Storage private bucket named `procurement-evidence`.
- Backend-only use of the Supabase service role key.

### 6.4 Deployment

- Frontend: Vercel.
- Backend: Render.
- Database and storage: Supabase.

### 6.5 Prototype boundary warning

Vercel, Render, Supabase, and the commercial OpenAI API are prototype services. They must not receive real municipal data. The UI must show a visible "Demonstration Environment — Fictional Data Only" banner.

---

## 7. Suggested Repository Structure

```text
municipal-procurement-compliance/
├── README.md
├── .env.example
├── docker-compose.yml
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── src/
│   │   ├── api/
│   │   ├── auth/
│   │   ├── components/
│   │   │   ├── common/
│   │   │   ├── cases/
│   │   │   ├── compliance/
│   │   │   ├── dashboards/
│   │   │   └── layout/
│   │   ├── features/
│   │   │   ├── applications/
│   │   │   ├── approvals/
│   │   │   ├── audit/
│   │   │   ├── documents/
│   │   │   ├── findings/
│   │   │   ├── rules/
│   │   │   └── vendors/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── styles/
│   │   └── utils/
│   └── tests/
└── backend/
    ├── alembic/
    ├── app/
    │   ├── api/
    │   │   └── v1/
    │   ├── core/
    │   ├── db/
    │   ├── models/
    │   ├── repositories/
    │   ├── schemas/
    │   ├── services/
    │   │   ├── ai/
    │   │   ├── audit/
    │   │   ├── documents/
    │   │   ├── evidence/
    │   │   ├── rules/
    │   │   └── workflow/
    │   └── main.py
    ├── scripts/
    ├── tests/
    ├── pyproject.toml
    └── requirements.txt
```

Use feature-based frontend organization and service/repository separation in the backend. Avoid putting all business logic in route handlers.

---

## 8. Functional Requirements

### 8.1 Authentication

- Users sign in with email and password through Supabase Auth.
- Provide three seeded demonstration users:
  - `requestor@demo.gov`
  - `reviewer@demo.gov`
  - `manager@demo.gov`
- Passwords must be documented only in a local/demo seed note, never committed as production credentials.
- After authentication, the frontend calls `GET /api/v1/me`.
- The backend returns the user's profile, role, department, and permissions.
- All backend endpoints must verify the bearer token.
- Role enforcement must occur in the backend, not only in the UI.

### 8.2 Requestor dashboard

Display:

- Total requests.
- Draft requests.
- Requests under review.
- Requests needing information.
- Approved requests.
- Rejected requests.
- Recent cases table.
- "Create Procurement Request" primary action.

Recent cases columns:

- Case number.
- Title.
- Department.
- Estimated value.
- Current status.
- Risk level.
- Last updated.
- Action.

### 8.3 Procurement intake wizard

Implement a multi-step form.

### Step 1 — Request details

- Procurement title.
- Department.
- Requestor.
- Business need.
- Description of goods or services.
- Requested delivery date.
- Procurement category.
- Urgency.

### Step 2 — Financial details

- Estimated amount.
- Currency.
- Funding source.
- Budget code.
- Budget confirmed.
- Contract term.
- Recurring cost indicator.

### Step 3 — Procurement method

- Competitive bid.
- Request for proposal.
- Cooperative purchasing.
- Emergency procurement.
- Sole-source procurement.
- Existing contract.
- Other.

Conditional fields:

- Sole-source justification.
- Emergency justification.
- Existing contract reference.
- Number of quotations obtained.

### Step 4 — Vendor information

- Vendor name.
- Vendor registration number.
- Tax identifier suffix or fictional demo identifier.
- Contact name.
- Contact email.
- Vendor status.
- Insurance expiry date.
- Debarment check status.
- Conflict-of-interest disclosed.

### Step 5 — Compliance declarations

- Conflict-of-interest declaration accepted.
- Funding confirmed.
- Procurement policy acknowledged.
- Data or security impact.
- Accessibility impact.
- Personal data involved.
- Requestor certification checkbox.

### Step 6 — Supporting documents

Allow uploads for:

- Vendor quotation.
- Additional quotations.
- Scope of work.
- Sole-source justification.
- Budget confirmation.
- Insurance certificate.
- Security or privacy assessment.
- Other supporting evidence.

Accepted prototype types:

- PDF.
- DOCX.
- PNG.
- JPG/JPEG.

Maximum file size: 10 MB per file.

### Step 7 — Review and submit

- Display a complete read-only summary.
- Display missing required fields.
- Require final certification.
- Allow saving as draft.
- On submission, generate a case number and start automated evaluation.

Case number format:

```text
PR-YYYY-NNNN
```

Example:

```text
PR-2026-0001
```

### 8.4 Automated evaluation

Submission triggers:

1. Validation of required fields.
2. Creation of a document manifest.
3. Deterministic rule evaluation.
4. AI analysis.
5. Risk-level calculation.
6. Audit-event creation.
7. Transition to `COMPLIANCE_REVIEW`.

The API may process rules synchronously. The AI call should run asynchronously within a lightweight FastAPI background task or through a safely retried service call. Do not introduce a full queue system for the first demo.

The UI must handle:

- `AI_PENDING`.
- `AI_COMPLETED`.
- `AI_FAILED`.

The case must remain reviewable when AI fails.

### 8.5 Compliance reviewer queue

Provide filters:

- Status.
- Department.
- Procurement category.
- Minimum and maximum amount.
- Risk level.
- Assigned reviewer.
- Submission date range.
- Case age.
- Rule failures.

Provide sorting:

- Newest.
- Oldest.
- Highest value.
- Highest risk.
- Longest waiting.

Queue columns:

- Case number.
- Title.
- Department.
- Requestor.
- Amount.
- Category.
- Risk.
- Failed rules.
- Submitted date.
- Assigned reviewer.
- Status.

### 8.6 Case workspace

Use a header with:

- Case number.
- Case title.
- Department.
- Amount.
- Status badge.
- Risk badge.
- Requestor.
- Assigned reviewer.
- Last updated.

Use the following tabs:

### Overview

- Business need.
- Procurement description.
- Financial information.
- Procurement method.
- Vendor summary.
- Important dates.

### Documents

- Document name.
- Document type.
- Upload timestamp.
- Uploaded by.
- File size.
- Integrity checksum.
- Preview/download action.

### Rule results

- Rule ID.
- Rule title.
- Rule version.
- Result.
- Severity.
- Reason.
- Evidence reference.
- Evaluation timestamp.

### AI analysis

- AI status.
- Concise summary.
- Category.
- Completeness score.
- Risk level.
- Missing items.
- Risk flags.
- Suggested reviewer questions.
- Recommended next action.
- Model identifier.
- Generated timestamp.
- Advisory disclaimer.

### Findings

- Finding title.
- Severity.
- Related rule.
- Description.
- Evidence.
- Owner.
- Status.
- Resolution.

### Approvals

- Review stage.
- Decision.
- Decision maker.
- Role.
- Comment.
- Timestamp.

### Audit timeline

- Timestamp.
- Actor.
- Actor role.
- Event.
- Previous status.
- New status.
- Description.

### 8.7 Findings

Finding severities:

- INFO.
- LOW.
- MEDIUM.
- HIGH.
- CRITICAL.

Finding statuses:

- OPEN.
- INFORMATION_REQUESTED.
- REMEDIATED.
- ACCEPTED_RISK.
- DISMISSED.
- CLOSED.

A finding must include:

- Title.
- Description.
- Severity.
- Source.
- Related rule ID when applicable.
- Evidence reference.
- Owner.

Resolving or dismissing a finding requires a comment.

### 8.8 Request additional information

A reviewer can return the case to the requestor.

Requirements:

- Reviewer enters a message.
- Reviewer selects one or more open findings or missing items.
- Status changes to `INFORMATION_REQUIRED`.
- Requestor can edit only the fields permitted by the correction request.
- Requestor uploads additional evidence or enters a response.
- Resubmission reruns applicable rules.
- The previous evaluation remains historically available.
- New evaluation records reference a new evaluation run.

### 8.9 Reviewer recommendation

Reviewer options:

- Recommend approval.
- Recommend rejection.
- Request additional information.
- Route to waiver review.

Every recommendation requires a comment.

Rules:

- Critical unresolved findings block a recommendation for approval.
- High findings may require a waiver or management acknowledgement.
- The reviewer cannot issue the final decision.
- Recommendation creates an audit event.

### 8.10 Waiver workflow

The prototype needs a lightweight waiver capability.

Waiver fields:

- Related case.
- Related rule/finding.
- Justification.
- Requested by.
- Compensating controls.
- Expiration date if applicable.
- Decision.
- Decision maker.
- Decision comment.

Waiver statuses:

- DRAFT.
- SUBMITTED.
- APPROVED.
- REJECTED.
- EXPIRED.

An approved waiver does not delete a failed rule. The rule remains failed, and the waiver is shown beside it.

### 8.11 Management decision

Management options:

- Approve.
- Reject.
- Return to compliance review.
- Approve waiver.
- Reject waiver.

Requirements:

- Decision comment is mandatory.
- Management sees all open findings and waivers.
- Approval is blocked if a critical finding is unresolved.
- A final decision records the actor, role, timestamp, comment, and current evidence state.
- AI output can never populate the final decision field.

### 8.12 Dashboards

### Operational dashboard

- Total active cases.
- New submissions.
- Information requested.
- Cases in compliance review.
- Cases awaiting management.
- Average review age.
- High-risk cases.
- Open findings.

### Management dashboard

- Procurement value by department.
- Requests by status.
- Requests by category.
- Risk distribution.
- Approval and rejection rate.
- Average cycle time.
- Most frequently failed rules.
- Vendor concentration.
- Waiver volume.
- Cases exceeding an age threshold.

Filters:

- Date range.
- Department.
- Category.
- Status.
- Risk level.

### Requestor dashboard

- My draft requests.
- My active requests.
- Information requests needing action.
- My approved/rejected requests.

### 8.13 Evidence package

Generate a PDF for a case.

Contents:

1. Cover page.
2. Case details.
3. Requestor and department.
4. Procurement and financial details.
5. Vendor details.
6. Document manifest.
7. Rule evaluation results and rule versions.
8. AI analysis with advisory disclaimer.
9. Findings and resolutions.
10. Waivers.
11. Reviewer recommendation.
12. Final management decision.
13. Complete audit-event list.
14. Package-generation timestamp.

The PDF must state:

```text
Demonstration Evidence Package — Fictional Data Only
```

---

## 9. Workflow State Machine

### 9.1 Case statuses

```text
DRAFT
SUBMITTED
AUTOMATED_REVIEW
COMPLIANCE_REVIEW
INFORMATION_REQUIRED
WAIVER_REVIEW
MANAGEMENT_REVIEW
APPROVED
REJECTED
CLOSED
```

### 9.2 Valid transitions

| From | To | Actor/System |
|---|---|---|
| DRAFT | SUBMITTED | Requestor |
| SUBMITTED | AUTOMATED_REVIEW | System |
| AUTOMATED_REVIEW | COMPLIANCE_REVIEW | System |
| COMPLIANCE_REVIEW | INFORMATION_REQUIRED | Reviewer |
| INFORMATION_REQUIRED | AUTOMATED_REVIEW | Requestor/System |
| COMPLIANCE_REVIEW | WAIVER_REVIEW | Reviewer |
| WAIVER_REVIEW | COMPLIANCE_REVIEW | Management |
| COMPLIANCE_REVIEW | MANAGEMENT_REVIEW | Reviewer |
| MANAGEMENT_REVIEW | APPROVED | Management |
| MANAGEMENT_REVIEW | REJECTED | Management |
| MANAGEMENT_REVIEW | COMPLIANCE_REVIEW | Management |
| APPROVED | CLOSED | Management/Admin |
| REJECTED | CLOSED | Management/Admin |

Enforce transitions in a dedicated workflow service. Do not allow routes to set arbitrary statuses.

### 9.3 State diagram

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> SUBMITTED
    SUBMITTED --> AUTOMATED_REVIEW
    AUTOMATED_REVIEW --> COMPLIANCE_REVIEW
    COMPLIANCE_REVIEW --> INFORMATION_REQUIRED
    INFORMATION_REQUIRED --> AUTOMATED_REVIEW
    COMPLIANCE_REVIEW --> WAIVER_REVIEW
    WAIVER_REVIEW --> COMPLIANCE_REVIEW
    COMPLIANCE_REVIEW --> MANAGEMENT_REVIEW
    MANAGEMENT_REVIEW --> COMPLIANCE_REVIEW
    MANAGEMENT_REVIEW --> APPROVED
    MANAGEMENT_REVIEW --> REJECTED
    APPROVED --> CLOSED
    REJECTED --> CLOSED
```

---

## 10. Database Model

Use UUID primary keys unless otherwise stated. Include `created_at` and `updated_at` timestamps on mutable tables.

### 10.1 `profiles`

| Column | Type | Notes |
|---|---|---|
| id | UUID | Matches Supabase Auth user ID |
| email | VARCHAR | Unique |
| full_name | VARCHAR | Required |
| role | ENUM | REQUESTOR, REVIEWER, MANAGER, ADMIN |
| department_id | UUID | Nullable for cross-department users |
| active | BOOLEAN | Default true |

### 10.2 `departments`

| Column | Type |
|---|---|
| id | UUID |
| code | VARCHAR, unique |
| name | VARCHAR |
| active | BOOLEAN |

### 10.3 `vendors`

| Column | Type | Notes |
|---|---|---|
| id | UUID | |
| name | VARCHAR | Required |
| registration_number | VARCHAR | Fictional demo value |
| tax_identifier_masked | VARCHAR | Do not store real tax IDs |
| contact_name | VARCHAR | |
| contact_email | VARCHAR | |
| status | ENUM | ACTIVE, PENDING, SUSPENDED, INACTIVE |
| insurance_expiry | DATE | Nullable |
| debarment_status | ENUM | CLEAR, REVIEW_REQUIRED, UNKNOWN |
| risk_rating | ENUM | LOW, MEDIUM, HIGH |

### 10.4 `procurement_cases`

| Column | Type | Notes |
|---|---|---|
| id | UUID | |
| case_number | VARCHAR | Unique, PR-YYYY-NNNN |
| requestor_id | UUID | FK profiles |
| department_id | UUID | FK departments |
| vendor_id | UUID | Nullable |
| title | VARCHAR | |
| business_need | TEXT | |
| description | TEXT | |
| category | VARCHAR | |
| urgency | ENUM | NORMAL, HIGH, EMERGENCY |
| estimated_amount | NUMERIC(14,2) | |
| currency | VARCHAR(3) | Default USD |
| funding_source | VARCHAR | |
| budget_code | VARCHAR | |
| budget_confirmed | BOOLEAN | |
| procurement_method | ENUM | |
| sole_source_justification | TEXT | Nullable |
| emergency_justification | TEXT | Nullable |
| existing_contract_reference | VARCHAR | Nullable |
| quotation_count | INTEGER | Default 0 |
| conflict_disclosed | BOOLEAN | |
| personal_data_involved | BOOLEAN | |
| security_impact | BOOLEAN | |
| accessibility_impact | BOOLEAN | |
| requested_delivery_date | DATE | |
| status | ENUM | Workflow status |
| risk_level | ENUM | LOW, MEDIUM, HIGH, CRITICAL |
| assigned_reviewer_id | UUID | Nullable |
| submitted_at | TIMESTAMP | Nullable |
| finalized_at | TIMESTAMP | Nullable |

### 10.5 `case_documents`

| Column | Type |
|---|---|
| id | UUID |
| case_id | UUID |
| document_type | ENUM |
| original_filename | VARCHAR |
| storage_path | VARCHAR |
| mime_type | VARCHAR |
| size_bytes | BIGINT |
| sha256_checksum | VARCHAR |
| uploaded_by | UUID |
| uploaded_at | TIMESTAMP |
| active | BOOLEAN |

### 10.6 `compliance_rules`

| Column | Type |
|---|---|
| id | UUID |
| rule_code | VARCHAR, unique |
| title | VARCHAR |
| description | TEXT |
| category | VARCHAR |
| active | BOOLEAN |

### 10.7 `rule_versions`

| Column | Type | Notes |
|---|---|---|
| id | UUID | |
| rule_id | UUID | FK compliance_rules |
| version | VARCHAR | Example 1.0 |
| rule_type | ENUM | REQUIRED, THRESHOLD, CONDITIONAL_REQUIRED, COUNT, ENUM_CHECK, MANUAL |
| configuration | JSONB | Safe rule configuration |
| severity | ENUM | |
| effective_from | DATE | |
| effective_to | DATE | Nullable |
| active | BOOLEAN | |
| created_by | UUID | |

Do not store executable Python code in the database. Never use `eval`.

### 10.8 `evaluation_runs`

| Column | Type |
|---|---|
| id | UUID |
| case_id | UUID |
| run_number | INTEGER |
| trigger | ENUM |
| started_at | TIMESTAMP |
| completed_at | TIMESTAMP |
| status | ENUM |

### 10.9 `rule_evaluations`

| Column | Type |
|---|---|
| id | UUID |
| evaluation_run_id | UUID |
| case_id | UUID |
| rule_id | UUID |
| rule_version_id | UUID |
| result | ENUM |
| severity | ENUM |
| reason | TEXT |
| evidence_reference | TEXT |
| evaluated_at | TIMESTAMP |

Rule results:

- PASS.
- FAIL.
- WARNING.
- NOT_APPLICABLE.
- MANUAL_REVIEW.

### 10.10 `ai_reviews`

| Column | Type |
|---|---|
| id | UUID |
| case_id | UUID |
| evaluation_run_id | UUID |
| status | ENUM |
| summary | TEXT |
| category | VARCHAR |
| completeness_score | INTEGER |
| risk_level | ENUM |
| missing_items | JSONB |
| risk_flags | JSONB |
| reviewer_questions | JSONB |
| recommended_action | TEXT |
| model_identifier | VARCHAR |
| prompt_version | VARCHAR |
| raw_response | JSONB |
| error_message | TEXT |
| generated_at | TIMESTAMP |

### 10.11 `findings`

| Column | Type |
|---|---|
| id | UUID |
| case_id | UUID |
| rule_evaluation_id | UUID, nullable |
| source | ENUM |
| title | VARCHAR |
| description | TEXT |
| severity | ENUM |
| status | ENUM |
| owner_id | UUID, nullable |
| evidence_reference | TEXT |
| resolution_comment | TEXT |
| resolved_by | UUID, nullable |
| resolved_at | TIMESTAMP, nullable |

Finding sources:

- RULE_ENGINE.
- AI_ASSISTANT.
- REVIEWER.
- MANAGEMENT.

### 10.12 `information_requests`

| Column | Type |
|---|---|
| id | UUID |
| case_id | UUID |
| requested_by | UUID |
| message | TEXT |
| requested_fields | JSONB |
| related_finding_ids | JSONB |
| response | TEXT |
| responded_by | UUID, nullable |
| responded_at | TIMESTAMP, nullable |
| status | ENUM |

### 10.13 `waivers`

| Column | Type |
|---|---|
| id | UUID |
| case_id | UUID |
| rule_evaluation_id | UUID, nullable |
| finding_id | UUID, nullable |
| justification | TEXT |
| compensating_controls | TEXT |
| requested_by | UUID |
| status | ENUM |
| decision_by | UUID, nullable |
| decision_comment | TEXT |
| decided_at | TIMESTAMP, nullable |
| expires_at | TIMESTAMP, nullable |

### 10.14 `approvals`

| Column | Type |
|---|---|
| id | UUID |
| case_id | UUID |
| stage | ENUM |
| decision | ENUM |
| decision_by | UUID |
| decision_comment | TEXT |
| decided_at | TIMESTAMP |

Stages:

- COMPLIANCE_RECOMMENDATION.
- WAIVER_DECISION.
- MANAGEMENT_DECISION.

Decisions:

- RECOMMEND_APPROVAL.
- RECOMMEND_REJECTION.
- APPROVE.
- REJECT.
- RETURN.

### 10.15 `audit_events`

| Column | Type | Notes |
|---|---|---|
| id | UUID | |
| case_id | UUID | Nullable for admin events |
| actor_id | UUID | Nullable for system events |
| actor_name_snapshot | VARCHAR | Preserve attribution |
| actor_role_snapshot | VARCHAR | Preserve attribution |
| event_type | VARCHAR | |
| previous_status | VARCHAR | Nullable |
| new_status | VARCHAR | Nullable |
| description | TEXT | |
| metadata | JSONB | No secrets |
| created_at | TIMESTAMP | Insert only |

The application must not expose update or delete operations for audit events.

---

## 11. Deterministic Rule Engine

### 11.1 Design principles

- Rules are deterministic and repeatable.
- Rules are versioned.
- Every evaluation references the exact rule version.
- Historical results are never overwritten.
- AI is not used to determine rule pass/fail.
- Rules operate on structured case data and document metadata.
- No arbitrary code execution.
- Failed rules can be waived, but the failure remains visible.

### 11.2 Supported rule types

### Required field

```json
{
  "field": "funding_source"
}
```

### Numeric threshold

```json
{
  "field": "estimated_amount",
  "operator": ">=",
  "value": 75000
}
```

### Conditional required field

```json
{
  "when": {
    "field": "procurement_method",
    "operator": "==",
    "value": "SOLE_SOURCE"
  },
  "required_field": "sole_source_justification"
}
```

### Minimum count

```json
{
  "when": {
    "field": "estimated_amount",
    "operator": ">=",
    "value": 25000
  },
  "count_field": "quotation_count",
  "minimum": 3
}
```

### Required document

```json
{
  "when": {
    "field": "procurement_method",
    "operator": "==",
    "value": "SOLE_SOURCE"
  },
  "document_type": "SOLE_SOURCE_JUSTIFICATION"
}
```

### 11.3 Seed rules

### PROC-001 — Competitive quotation requirement

- If estimated amount is at least $25,000, require at least three quotations.
- Severity: HIGH.

### PROC-002 — Management approval threshold

- If estimated amount is at least $75,000, management approval is required.
- Severity: HIGH.

### SOLE-001 — Sole-source justification

- If procurement method is sole source, require a written justification.
- Severity: HIGH.

### SOLE-002 — Sole-source evidence document

- If procurement method is sole source, require a sole-source justification document.
- Severity: HIGH.

### ETH-001 — Conflict-of-interest declaration

- Require conflict-of-interest disclosure.
- Severity: CRITICAL.

### BUD-001 — Budget confirmation

- Require budget confirmation and funding source.
- Severity: HIGH.

### VEND-001 — Vendor registration

- Require vendor registration number and an active vendor status.
- Severity: MEDIUM.

### VEND-002 — Insurance validity

- Flag an expired insurance date.
- Severity: HIGH.

### VEND-003 — Debarment check

- Vendor debarment status must be `CLEAR`.
- Severity: CRITICAL.

### SEC-001 — Security assessment

- If `security_impact` is true, require a security assessment document.
- Severity: HIGH.

### PRIV-001 — Personal data review

- If personal data is involved, require manual privacy review.
- Result: MANUAL_REVIEW.
- Severity: HIGH.

### ACC-001 — Accessibility review

- If accessibility impact is true, require an accessibility review.
- Result: MANUAL_REVIEW.
- Severity: MEDIUM.

### 11.4 Risk calculation

Use a transparent weighted score:

- INFO: 0.
- LOW: 1.
- MEDIUM: 3.
- HIGH: 7.
- CRITICAL: 15.

Only `FAIL`, `WARNING`, and `MANUAL_REVIEW` contribute.

Suggested mapping:

- 0–3: LOW.
- 4–10: MEDIUM.
- 11–20: HIGH.
- 21+: CRITICAL.

The risk calculation must be deterministic and explainable. AI risk level may be displayed separately as "AI-indicated risk" but must not replace the rule-derived risk.

---

## 12. AI Assistant Specification

### 12.1 AI use cases

Use AI for:

- Procurement summary.
- Category suggestion.
- Completeness assessment.
- Identification of missing or unclear information.
- Identification of possible risk indicators.
- Suggested reviewer questions.
- Suggested next action.
- Plain-language explanation of rule results.

Do not use AI for:

- Final approval.
- Final rejection.
- Award decision.
- Waiver approval.
- Legal conclusion.
- Changing deterministic rule results.
- Creating unsupported policy citations.

### 12.2 Input minimization

Send only fictional, relevant case data.

Do not send:

- Authentication tokens.
- API keys.
- Internal database identifiers unless necessary.
- Real tax identifiers.
- Real personal data.
- Raw files in the first version.

For the first demo, analyze structured form data and document metadata, not full document contents.

### 12.3 Structured output

Require JSON matching:

```json
{
  "summary": "string",
  "suggested_category": "string",
  "completeness_score": 0,
  "risk_level": "LOW",
  "missing_items": [
    {
      "item": "string",
      "reason": "string",
      "source_reference": "string"
    }
  ],
  "risk_flags": [
    {
      "title": "string",
      "severity": "MEDIUM",
      "explanation": "string",
      "source_reference": "string",
      "related_rule_id": "string or null"
    }
  ],
  "reviewer_questions": [
    "string"
  ],
  "recommended_action": "string"
}
```

Validate output with Pydantic. Reject and retry malformed output once. If the second attempt fails, mark the AI review as `FAILED`.

### 12.4 System prompt

```text
You are an advisory municipal procurement compliance assistant operating
inside a demonstration application.

Your role is to summarize structured procurement requests, identify missing
or unclear information, highlight possible compliance risks, and propose
questions for an authorized human reviewer.

You must not approve, reject, waive, award, or make a legal determination.
You must not change deterministic rule results.

Ground every missing item and risk flag in a supplied application field,
document name, or rule result. If evidence is insufficient, say that it is
insufficient. Do not invent policy citations, documents, vendors, facts, or
evidence.

Return only the required JSON object.
```

### 12.5 Prompt versioning

- Store a prompt version such as `procurement-review-v1`.
- Store the model identifier.
- Store generation timestamp.
- Store validated structured output.
- Do not log the OpenAI API key.
- Do not expose raw chain-of-thought or hidden reasoning.

### 12.6 Failure behavior

If AI is unavailable:

- Mark AI status as `FAILED`.
- Store a user-safe error message.
- Log the technical error without secrets.
- Continue to compliance review.
- Display: "AI analysis is unavailable. Complete manual review using the rule results and submitted evidence."

---

## 13. API Specification

Base path:

```text
/api/v1
```

### 13.1 Authentication and profile

```text
GET    /me
```

### 13.2 Departments

```text
GET    /departments
POST   /departments                 ADMIN
PATCH  /departments/{department_id} ADMIN
```

### 13.3 Vendors

```text
GET    /vendors
GET    /vendors/{vendor_id}
POST   /vendors
PATCH  /vendors/{vendor_id}
```

### 13.4 Procurement cases

```text
GET    /cases
POST   /cases
GET    /cases/{case_id}
PATCH  /cases/{case_id}
POST   /cases/{case_id}/submit
POST   /cases/{case_id}/assign
GET    /cases/{case_id}/timeline
```

List endpoint filters:

```text
status
department_id
category
risk_level
requestor_id
reviewer_id
min_amount
max_amount
submitted_from
submitted_to
search
page
page_size
sort
```

### 13.5 Documents

```text
GET    /cases/{case_id}/documents
POST   /cases/{case_id}/documents
GET    /cases/{case_id}/documents/{document_id}/download
DELETE /cases/{case_id}/documents/{document_id}
```

Deletion is allowed only for active drafts or permitted information-response states. Prefer soft deactivation after submission.

### 13.6 Evaluations

```text
GET    /cases/{case_id}/evaluations
POST   /cases/{case_id}/evaluations/run
GET    /cases/{case_id}/rules
GET    /cases/{case_id}/ai-review
POST   /cases/{case_id}/ai-review/retry
```

Retry is restricted to reviewer, manager, and admin roles.

### 13.7 Findings

```text
GET    /cases/{case_id}/findings
POST   /cases/{case_id}/findings
PATCH  /cases/{case_id}/findings/{finding_id}
POST   /cases/{case_id}/findings/{finding_id}/resolve
POST   /cases/{case_id}/findings/{finding_id}/dismiss
```

### 13.8 Information requests

```text
POST   /cases/{case_id}/information-requests
GET    /cases/{case_id}/information-requests
POST   /cases/{case_id}/information-requests/{request_id}/respond
POST   /cases/{case_id}/information-requests/{request_id}/resubmit
```

### 13.9 Waivers

```text
GET    /cases/{case_id}/waivers
POST   /cases/{case_id}/waivers
POST   /cases/{case_id}/waivers/{waiver_id}/submit
POST   /cases/{case_id}/waivers/{waiver_id}/decide
```

### 13.10 Approvals and decisions

```text
POST   /cases/{case_id}/recommendation
POST   /cases/{case_id}/management-decision
GET    /cases/{case_id}/approvals
```

### 13.11 Rules administration

```text
GET    /rules
POST   /rules
GET    /rules/{rule_id}
POST   /rules/{rule_id}/versions
POST   /rules/{rule_id}/versions/{version_id}/activate
PATCH  /rules/{rule_id}
```

### 13.12 Dashboards

```text
GET    /dashboards/requestor
GET    /dashboards/operations
GET    /dashboards/management
```

### 13.13 Evidence package

```text
POST   /cases/{case_id}/evidence-package
GET    /cases/{case_id}/evidence-package/download
```

### 13.14 System

```text
GET    /health
GET    /ready
```

---

## 14. Frontend UX Requirements

### 14.1 Design language

- Use Microsoft Fluent-inspired typography, controls, spacing, cards, tabs, command bars, tables, and status badges.
- Primary colors: deep navy and Microsoft-style blue.
- Use restrained red, amber, green, and neutral status colors.
- Maintain strong contrast and keyboard accessibility.
- Desktop-first, responsive down to tablet width.

### 14.2 Global layout

- Top header with product name, environment badge, notifications placeholder, and current user.
- Left navigation based on role.
- Breadcrumbs.
- Page title and contextual actions.
- Global banner:

```text
Demonstration Environment — Fictional Data Only — Not GCC Authorized
```

### 14.3 Status presentation

Use both text and color. Never communicate status by color alone.

Examples:

- Draft: neutral grey.
- Automated review: blue.
- Information required: amber.
- High risk: red.
- Approved: green.
- Rejected: dark red.

### 14.4 Loading and error states

Every data-driven page must include:

- Loading skeleton.
- Empty state.
- Retryable error state.
- Permission-denied state.

### 14.5 Accessibility

- Semantic headings.
- Keyboard-operable controls.
- Visible focus indicators.
- Labels for all inputs.
- Accessible table headers.
- Alt text for meaningful icons/images.
- Sufficient color contrast.
- Error summaries for form validation.

---

## 15. Backend Architecture Requirements

### 15.1 Layering

Use:

- API/router layer.
- Pydantic schema layer.
- Service layer.
- Repository/data-access layer.
- SQLAlchemy model layer.

Route handlers must remain thin.

### 15.2 Services

Implement services for:

- Authentication/authorization.
- Case workflow.
- Rule evaluation.
- AI review.
- Findings.
- Approvals.
- Documents.
- Audit events.
- Evidence package generation.
- Dashboard aggregation.

### 15.3 Transactions

Use database transactions for:

- Submission and initial audit event.
- Status transition and audit event.
- Recommendation and audit event.
- Final decision and audit event.
- Waiver decision and audit event.

### 15.4 Idempotency

- Prevent duplicate submission.
- Prevent duplicate final decisions.
- Prevent duplicate evaluation runs for the same transition.
- Permit safe AI retry without duplicating findings.
- Stripe/payment logic is not part of this corrected scope.

### 15.5 Error format

Return consistent errors:

```json
{
  "error": {
    "code": "INVALID_STATE_TRANSITION",
    "message": "The case cannot move from APPROVED to COMPLIANCE_REVIEW.",
    "details": {}
  }
}
```

---

## 16. Authorization Rules

- Requestors can access only their cases.
- Reviewers can access cases in their assigned department or review queue.
- Managers can access all cases included in their approval scope.
- Administrators can access all prototype records.
- Document access follows case access.
- Only administrators can manage rules.
- Only reviewers/managers/admins can create findings.
- Only management/admin can issue final decisions.
- Backend authorization is mandatory for every protected operation.
- The frontend may hide unauthorized actions, but backend enforcement is authoritative.

For Supabase:

- Use Supabase Auth for identity.
- Store application roles in `profiles`.
- Validate JWTs on the backend.
- Keep `SUPABASE_SERVICE_ROLE_KEY` on the backend only.
- Never include the service role key in frontend environment variables.

---

## 17. Audit Requirements

Create audit events for:

- Case created.
- Draft updated.
- Document uploaded/deactivated.
- Case submitted.
- Automated evaluation started/completed/failed.
- AI review started/completed/failed/retried.
- Reviewer assigned.
- Finding created/updated/resolved/dismissed.
- Information requested.
- Requestor response submitted.
- Case resubmitted.
- Reviewer recommendation.
- Waiver requested/approved/rejected.
- Management approval/rejection/return.
- Evidence package generated.
- Rule created/versioned/activated/deactivated.

Audit events must:

- Be timestamped in UTC.
- Preserve actor name and role snapshots.
- Be insert-only through the application.
- Avoid secrets and sensitive raw payloads.
- Be ordered consistently.

---

## 18. Security and Privacy Requirements for the Prototype

- Use fictional data only.
- Show an environment disclaimer.
- Store secrets only in environment variables.
- Never log API keys, access tokens, authorization headers, or service role keys.
- Validate uploaded file type, extension, and size.
- Generate random storage paths.
- Use private storage and signed download URLs.
- Calculate SHA-256 checksums.
- Sanitize filenames.
- Validate all input through Pydantic/Zod.
- Use parameterized SQL through SQLAlchemy.
- Configure strict CORS for known frontend origins.
- Rate-limit authentication-sensitive and AI retry endpoints when practical.
- Verify authorization for every case/document access.
- Avoid sending unnecessary fields to OpenAI.
- Do not claim the prototype meets the production government boundary.

---

## 19. Environment Variables

Create `.env.example` without values:

```env
# Application
APP_ENV=development
APP_NAME=Municipal Procurement Compliance Portal
API_V1_PREFIX=/api/v1
FRONTEND_URL=http://localhost:5173
BACKEND_URL=http://localhost:8000

# Database
DATABASE_URL=

# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
SUPABASE_JWT_SECRET=
SUPABASE_STORAGE_BUCKET=procurement-evidence

# OpenAI
OPENAI_API_KEY=
OPENAI_MODEL=
OPENAI_PROMPT_VERSION=procurement-review-v1

# Security
ALLOWED_ORIGINS=http://localhost:5173

# Logging
LOG_LEVEL=INFO
```

Frontend environment:

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_SUPABASE_URL=
VITE_SUPABASE_ANON_KEY=
VITE_APP_ENV=development
```

Do not expose backend secrets through `VITE_` variables.

---

## 20. Seed Data

### 20.1 Departments

- Parks and Recreation.
- Public Works.
- Information Technology.
- Finance.
- Emergency Services.

### 20.2 Demo users

- Jordan Lee — Requestor — Parks and Recreation.
- Morgan Reed — Compliance Reviewer — Procurement.
- Taylor Brooks — Management Approver — Finance/Procurement.

### 20.3 Vendors

- CivicSoft Solutions — Active — Medium risk.
- GreenField Equipment — Active — Low risk.
- MetroData Services — Review required — High risk.

### 20.4 Primary demonstration case

**Title:** Parks Asset Management Software Subscription  
**Department:** Parks and Recreation  
**Estimated amount:** $85,000  
**Method:** Competitive bid  
**Vendor:** CivicSoft Solutions  
**Initial quotation count:** 1  
**Security impact:** Yes  
**Personal data involved:** No  
**Expected rule results:**

- PROC-001: FAIL — fewer than three quotations.
- PROC-002: PASS/REQUIRED — management approval required.
- ETH-001: PASS.
- BUD-001: WARNING or PASS depending on seeded data.
- VEND-001: PASS.
- SEC-001: FAIL — security assessment missing.

Expected AI result:

- Summary of the software procurement.
- Medium or high AI-indicated risk.
- Missing quotations.
- Missing security assessment.
- Suggested questions about competitive sourcing and security review.

### 20.5 Secondary cases

Seed:

- One low-value approved case.
- One information-required case.
- One sole-source case with a pending waiver.
- One rejected high-risk vendor case.

This produces meaningful dashboard data.

---

## 21. Testing Requirements

### 21.1 Backend unit tests

Test:

- Every workflow transition.
- Invalid transitions.
- Role permission checks.
- Every rule type.
- Seed rule outcomes.
- Risk score calculation.
- AI response validation.
- AI failure fallback.
- Final-decision blocking rules.
- Audit-event creation.
- Evidence-package content assembly.

### 21.2 API integration tests

Test:

- Requestor creates and submits a case.
- Unauthorized users cannot access another user's case.
- Reviewer requests information.
- Requestor responds and resubmits.
- Reviewer recommends approval.
- Manager issues final approval.
- Critical open finding blocks approval.
- Document upload/download authorization.
- Rule-version history is preserved.

### 21.3 Frontend tests

At minimum:

- Login routing.
- Role-specific navigation.
- Intake form validation.
- Dashboard rendering.
- Reviewer queue filtering.
- Case workspace tabs.
- Decision confirmation dialog.
- Permission-denied UI.

### 21.4 End-to-end happy path

1. Requestor logs in.
2. Requestor creates a case.
3. Requestor uploads evidence.
4. Requestor submits.
5. Rules and AI run.
6. Reviewer opens the case.
7. Reviewer reviews findings.
8. Reviewer requests one missing item.
9. Requestor responds.
10. Rules rerun.
11. Reviewer recommends approval.
12. Manager approves.
13. Dashboard updates.
14. Evidence package downloads.

### 21.5 Negative-path tests

- OpenAI timeout.
- Malformed AI response.
- Missing file.
- Unauthorized document download.
- Duplicate submission.
- Duplicate management decision.
- Invalid status transition.
- Expired signed URL.
- Critical finding remains open.

---

## 22. Non-Functional Requirements

### Performance

- Standard API requests should generally respond within 1 second excluding external AI and file operations.
- Dashboard queries should generally respond within 2 seconds on seeded demo data.
- AI processing should display progress and avoid blocking the entire page.

### Reliability

- AI failure must not block human review.
- Rule evaluation must be deterministic.
- Status transitions must be transactional.
- Duplicate actions must be prevented.

### Maintainability

- Typed schemas.
- Database migrations.
- Modular services.
- No business logic duplicated between frontend and backend.
- Centralized status/role constants.
- Clear README setup instructions.

### Observability

- Structured logs.
- Request correlation ID.
- Health and readiness endpoints.
- Error logging without secrets.

---

## 23. Development Phases

### Phase 1 — Foundation

- Create repository structure.
- Configure React and FastAPI.
- Configure Supabase Auth and PostgreSQL.
- Add Alembic.
- Create common layouts.
- Implement role-based routing.
- Seed demo users and departments.

### Phase 2 — Procurement intake

- Implement cases, vendors, and documents.
- Build the multi-step intake wizard.
- Implement drafts and submission.
- Add case numbering.
- Add requestor dashboard.

### Phase 3 — Rules and automated review

- Implement rules and versions.
- Seed deterministic rules.
- Implement evaluation runs.
- Implement risk score.
- Add rule results UI.

### Phase 4 — AI assistance

- Implement OpenAI service.
- Add Pydantic structured output.
- Add prompt versioning.
- Add retry/fallback.
- Build AI analysis panel.

### Phase 5 — Human workflow

- Implement reviewer queue.
- Add findings.
- Add information requests.
- Add resubmission.
- Add reviewer recommendations.
- Add waiver workflow.
- Add management decisions.

### Phase 6 — Reporting and evidence

- Build operational and management dashboards.
- Add audit timeline.
- Generate evidence-package PDF.

### Phase 7 — Hardening and deployment

- Add authorization tests.
- Add end-to-end tests.
- Improve loading/error/empty states.
- Verify responsive UI.
- Deploy frontend/backend.
- Configure production demo environment variables.
- Load seed data.
- Rehearse demo.

---

## 24. MVP Acceptance Criteria

The MVP is complete when:

- Three demo roles can sign in.
- A requestor can create, save, edit, and submit a procurement case.
- Documents can be uploaded and securely downloaded.
- Submission runs at least eight deterministic, versioned rules.
- Every rule result shows rule ID, version, outcome, reason, and evidence.
- AI produces a validated structured summary using fictional case data.
- The application remains usable if AI fails.
- A reviewer can create findings and request more information.
- A requestor can respond and resubmit.
- A reviewer can recommend approval, rejection, or waiver.
- A manager can make a final decision.
- Invalid status transitions are rejected by the backend.
- Critical unresolved findings block approval.
- All material actions produce audit events.
- Dashboards reflect seeded and newly created data.
- A completed case can generate a downloadable evidence package.
- The demo disclaimer appears visibly.
- The application does not claim GCC authorization or production readiness.

---

## 25. Suggested Client Demo Script

### Scene 1 — Requestor intake

Sign in as the Parks Department requestor.

Create the $85,000 asset-management software case and upload one quotation.

Explain:

> The requestor uses a guided intake experience to provide procurement, financial, vendor, declaration, and evidence information.

### Scene 2 — Automated review

Submit the case.

Show:

- Case number.
- Deterministic rules.
- Missing quotation finding.
- Missing security assessment.
- AI-generated summary and reviewer questions.

Explain:

> Deterministic rules create repeatable policy checks. AI assists with summarization and risk identification but does not approve or reject the request.

### Scene 3 — Compliance review

Sign in as the compliance reviewer.

Open the high-risk case, review documents, rule failures, and AI analysis.

Request missing information.

### Scene 4 — Requestor response

Return as the requestor.

Upload additional quotation evidence and a security assessment.

Resubmit the case.

Show that a new evaluation run is created without deleting the historical result.

### Scene 5 — Recommendation and decision

Return as the reviewer and recommend approval.

Sign in as management and issue final approval with a comment.

### Scene 6 — Reporting and audit

Show:

- Updated dashboard.
- Approval timeline.
- Rule-version history.
- Audit events.
- Downloadable evidence package.

Explain:

> The production GCC implementation would use approved Microsoft 365 Government and Azure Government services, with tenant-specific boundary and connector validation.

---

## 26. Production Mapping and Handover Notes

The prototype proves business workflow, UI concepts, data relationships, rule behavior, AI response structure, audit requirements, and reporting needs.

It does not prove the final deployment boundary.

Production discovery must validate:

- GCC versus GCC High requirements.
- Municipal tenant topology.
- Power Platform Government environment strategy.
- Dataverse capacity and licensing.
- Connector availability.
- Azure Government region and model availability.
- Identity and Conditional Access.
- DLP connector classification.
- Purview feature availability.
- Power BI Government licensing and endpoints.
- Logging and telemetry destinations.
- Document storage and retention.
- External integration egress.
- ALM, rollback, backup, and disaster recovery.

Prototype-to-production mapping:

| Prototype | Production target |
|---|---|
| React requestor portal | Canvas App |
| React reviewer/admin portal | Model-driven app |
| FastAPI workflow | Power Automate + Dataverse logic |
| PostgreSQL | Dataverse |
| Supabase Storage | Approved SharePoint/Dataverse document storage |
| Commercial OpenAI API | Approved Azure Government AI service |
| Recharts | Power BI Government |
| Supabase Auth | Microsoft Entra ID |
| Application RBAC | Dataverse security roles and teams |
| Prototype audit table | Dataverse auditing + approved monitoring |
| Environment variables | Key Vault and managed configuration |

---

## 27. Definition of Done

Before declaring the project complete:

- Run backend unit and integration tests.
- Run frontend tests.
- Verify all role restrictions manually.
- Verify all state transitions.
- Verify AI failure fallback.
- Verify no secret appears in frontend bundles or logs.
- Verify uploaded documents are private.
- Verify evidence-package generation.
- Verify dashboard figures against database records.
- Verify audit events for the complete demo flow.
- Verify the demo disclaimer on login and main layout.
- Verify deployment URLs and environment configuration.
- Add a README with local setup, migrations, seed commands, tests, and deployment instructions.
- Add `.env.example`.
- Provide demo account details separately from source code.
- Rehearse the complete demonstration using fictional data.

---

## 28. Final Coding Directive

Prioritize a reliable, coherent end-to-end flow over excessive features.

Build the rule engine and human decision workflow as first-class capabilities. AI must enhance the review experience without becoming a dependency or decision authority.

Do not add unrelated booking, assessment, payment, course, permit, or training functionality. Those belonged to an incorrect earlier requirement and are not part of this project.

