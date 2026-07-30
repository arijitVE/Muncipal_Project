# Municipal Procurement Compliance Portal

Functional demo for an AI-assisted municipal procurement compliance workflow. The app uses fictional data only and does not claim GCC Moderate, FedRAMP, ATO, or production readiness.

## What Is Implemented

- React/Vite frontend with demo login, role-aware navigation, dashboards, case queue, intake form, case workspace, rule results, advisory AI panel, findings, and audit timeline.
- FastAPI backend with local demo authentication, authorization checks, SQLite persistence, seeded data, deterministic versioned rules, workflow transitions, findings, information requests, waivers, approvals, dashboards, audit events, and PDF evidence-package generation.
- Spec gaps filled:
  - Explicit `AI_PENDING`, `AI_COMPLETED`, and `AI_FAILED` statuses.
  - Explicit document type values.
  - Stored requestor declaration fields for policy acknowledgement and certification.
  - `PROC-002` modeled as a passing management-review routing requirement, not a failed rule.
  - Waiver decisions route the case back to compliance review while preserving failed rule history.

## Demo Accounts

All seeded users use password `demo`.

| Role | Email |
|---|---|
| Requestor | `requestor@demo.gov` |
| Compliance Reviewer | `reviewer@demo.gov` |
| Management Approver | `manager@demo.gov` |
| Administrator | `admin@demo.gov` |

## Run Locally

Backend:

```powershell
cd backend
python -m pip install -r requirements.txt
$env:PYTHONPATH='.'
python -m uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Verify

Backend smoke tests:

```powershell
$env:PYTHONPATH='backend'
pytest backend/tests
```

Frontend build:

```powershell
cd frontend
npm run build
```

## Prototype Boundary

The local build uses SQLite and demo bearer tokens so the workflow can be exercised without Supabase or a government tenant. The production mapping remains Microsoft 365 GCC/Government-oriented, but those integrations must be validated in discovery before real deployment.
