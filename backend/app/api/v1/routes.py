import hashlib
import re
import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.db.session import get_db
from app.models import (
    AIReview,
    Approval,
    AuditEvent,
    CaseDocument,
    Department,
    EvaluationRun,
    Finding,
    InformationRequest,
    ProcurementCase,
    Profile,
    RuleEvaluation,
    Vendor,
    Waiver,
    utcnow,
)
from app.schemas import (
    AIReviewOut,
    ApprovalOut,
    AuditEventOut,
    CaseCreate,
    CaseOut,
    CaseUpdate,
    DepartmentOut,
    DocumentOut,
    FindingAction,
    FindingCreate,
    FindingOut,
    InformationRequestCreate,
    InformationRequestOut,
    InformationResponse,
    LoginRequest,
    ManagementDecisionRequest,
    ProfileOut,
    RecommendationRequest,
    RuleEvaluationOut,
    TokenResponse,
    VendorCreate,
    VendorOut,
    WaiverCreate,
    WaiverDecision,
    WaiverOut,
)
from app.services.ai import generate_advisory_review
from app.services.evidence import generate_evidence_package
from app.services.rules import run_evaluation
from app.services.workflow import audit, ensure_case_access, require_role, transition_case


router = APIRouter()
SAFE_FILENAME = re.compile(r"[^A-Za-z0-9._-]+")


def current_user(
    authorization: Annotated[str | None, Header()] = None,
    db: Session = Depends(get_db),
) -> Profile:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail={"code": "UNAUTHENTICATED", "message": "Bearer token required."})
    token = authorization.split(" ", 1)[1].strip()
    user = db.scalar(select(Profile).where(Profile.email == token, Profile.active.is_(True)))
    if not user:
        raise HTTPException(status_code=401, detail={"code": "UNAUTHENTICATED", "message": "Invalid demo token."})
    return user


def get_case_or_404(db: Session, case_id: str, user: Profile) -> ProcurementCase:
    case = db.scalar(
        select(ProcurementCase)
        .options(
            joinedload(ProcurementCase.requestor),
            joinedload(ProcurementCase.department),
            joinedload(ProcurementCase.vendor),
        )
        .where(ProcurementCase.id == case_id)
    )
    if not case:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Case not found."})
    ensure_case_access(user, case)
    return case


def next_case_number(db: Session) -> str:
    year = utcnow().year
    count = db.scalar(select(func.count()).select_from(ProcurementCase).where(ProcurementCase.case_number.like(f"PR-{year}-%"))) or 0
    return f"PR-{year}-{count + 1:04d}"


def serialize_evaluation(evaluation: RuleEvaluation) -> RuleEvaluationOut:
    return RuleEvaluationOut(
        id=evaluation.id,
        evaluation_run_id=evaluation.evaluation_run_id,
        case_id=evaluation.case_id,
        rule_id=evaluation.rule_id,
        rule_version_id=evaluation.rule_version_id,
        result=evaluation.result,
        severity=evaluation.severity,
        reason=evaluation.reason,
        evidence_reference=evaluation.evidence_reference,
        evaluated_at=evaluation.evaluated_at,
        rule_code=evaluation.rule.rule_code if evaluation.rule else None,
        rule_title=evaluation.rule.title if evaluation.rule else None,
        rule_version=evaluation.rule_version.version if evaluation.rule_version else None,
    )


@router.post("/auth/demo-login", response_model=TokenResponse)
def demo_login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(Profile).where(Profile.email == payload.email, Profile.active.is_(True)))
    if not user or payload.password != "demo":
        raise HTTPException(status_code=401, detail={"code": "INVALID_CREDENTIALS", "message": "Use a seeded demo account and password 'demo'."})
    return TokenResponse(access_token=user.email)


@router.get("/me", response_model=ProfileOut)
def me(user: Profile = Depends(current_user)) -> Profile:
    return user


@router.get("/departments", response_model=list[DepartmentOut])
def departments(db: Session = Depends(get_db)) -> list[Department]:
    return db.scalars(select(Department).where(Department.active.is_(True)).order_by(Department.name)).all()


@router.get("/vendors", response_model=list[VendorOut])
def vendors(db: Session = Depends(get_db)) -> list[Vendor]:
    return db.scalars(select(Vendor).order_by(Vendor.name)).all()


@router.post("/vendors", response_model=VendorOut)
def create_vendor(payload: VendorCreate, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Vendor:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    vendor = Vendor(**payload.model_dump())
    db.add(vendor)
    audit(db, case=None, actor=user, event_type="VENDOR_CREATED", description=f"Vendor {vendor.name} created.")
    db.commit()
    db.refresh(vendor)
    return vendor


@router.get("/cases", response_model=list[CaseOut])
def list_cases(
    status: str | None = None,
    risk_level: str | None = None,
    search: str | None = None,
    user: Profile = Depends(current_user),
    db: Session = Depends(get_db),
) -> list[ProcurementCase]:
    stmt = select(ProcurementCase).options(
        joinedload(ProcurementCase.requestor),
        joinedload(ProcurementCase.department),
        joinedload(ProcurementCase.vendor),
    )
    if user.role == "REQUESTOR":
        stmt = stmt.where(ProcurementCase.requestor_id == user.id)
    elif user.role == "REVIEWER":
        stmt = stmt.where((ProcurementCase.assigned_reviewer_id == user.id) | (ProcurementCase.status.in_(["COMPLIANCE_REVIEW", "INFORMATION_REQUIRED", "WAIVER_REVIEW"])))
    if status:
        stmt = stmt.where(ProcurementCase.status == status)
    if risk_level:
        stmt = stmt.where(ProcurementCase.risk_level == risk_level)
    if search:
        stmt = stmt.where(ProcurementCase.title.ilike(f"%{search}%"))
    return db.scalars(stmt.order_by(ProcurementCase.updated_at.desc())).all()


@router.post("/cases", response_model=CaseOut)
def create_case(payload: CaseCreate, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> ProcurementCase:
    if user.role not in {"REQUESTOR", "ADMIN"}:
        raise HTTPException(status_code=403, detail={"code": "FORBIDDEN", "message": "Only requestors or admins can create cases."})
    case = ProcurementCase(**payload.model_dump(), requestor_id=user.id)
    db.add(case)
    db.flush()
    audit(db, case=case, actor=user, event_type="CASE_CREATED", description="Draft case created.", new_status=case.status)
    db.commit()
    db.refresh(case)
    return get_case_or_404(db, case.id, user)


@router.get("/cases/{case_id}", response_model=CaseOut)
def get_case(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> ProcurementCase:
    return get_case_or_404(db, case_id, user)


@router.patch("/cases/{case_id}", response_model=CaseOut)
def update_case(case_id: str, payload: CaseUpdate, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> ProcurementCase:
    case = get_case_or_404(db, case_id, user)
    if case.status not in {"DRAFT", "INFORMATION_REQUIRED"}:
        raise HTTPException(status_code=409, detail={"code": "CASE_LOCKED", "message": "Only draft or information-required cases can be edited."})
    if user.role == "REQUESTOR" and case.requestor_id != user.id:
        raise HTTPException(status_code=403, detail={"code": "FORBIDDEN", "message": "Requestors may update only their own cases."})
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(case, key, value)
    audit(db, case=case, actor=user, event_type="DRAFT_UPDATED", description="Case fields updated.")
    db.commit()
    return get_case_or_404(db, case_id, user)


@router.post("/cases/{case_id}/submit", response_model=CaseOut)
def submit_case(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> ProcurementCase:
    case = get_case_or_404(db, case_id, user)
    if case.status != "DRAFT":
        raise HTTPException(status_code=409, detail={"code": "DUPLICATE_SUBMISSION", "message": "Only draft cases can be submitted."})
    if not case.requestor_certified or not case.procurement_policy_acknowledged:
        raise HTTPException(status_code=422, detail={"code": "CERTIFICATION_REQUIRED", "message": "Policy acknowledgement and final certification are required."})
    case.case_number = case.case_number or next_case_number(db)
    case.submitted_at = utcnow()
    transition_case(db, case, "SUBMITTED", user, "CASE_SUBMITTED", "Case submitted by requestor.")
    transition_case(db, case, "AUTOMATED_REVIEW", None, "AUTOMATED_EVALUATION_STARTED", "Automated evaluation started.")
    run = run_evaluation(db, case, "SUBMISSION")
    evaluations = db.scalars(select(RuleEvaluation).where(RuleEvaluation.evaluation_run_id == run.id)).all()
    generate_advisory_review(db, case, run.id, evaluations)
    transition_case(db, case, "COMPLIANCE_REVIEW", None, "AUTOMATED_EVALUATION_COMPLETED", "Rules and advisory AI analysis completed.")
    db.commit()
    return get_case_or_404(db, case_id, user)


@router.post("/cases/{case_id}/assign", response_model=CaseOut)
def assign_case(case_id: str, reviewer_id: str = Query(...), user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> ProcurementCase:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    reviewer = db.get(Profile, reviewer_id)
    if not reviewer or reviewer.role not in {"REVIEWER", "MANAGER", "ADMIN"}:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Reviewer not found."})
    case.assigned_reviewer_id = reviewer.id
    audit(db, case=case, actor=user, event_type="REVIEWER_ASSIGNED", description=f"Assigned to {reviewer.full_name}.")
    db.commit()
    return get_case_or_404(db, case_id, user)


@router.get("/cases/{case_id}/timeline", response_model=list[AuditEventOut])
def timeline(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> list[AuditEvent]:
    get_case_or_404(db, case_id, user)
    return db.scalars(select(AuditEvent).where(AuditEvent.case_id == case_id).order_by(AuditEvent.occurred_at)).all()


@router.post("/cases/{case_id}/documents", response_model=DocumentOut)
async def upload_document(
    case_id: str,
    document_type: Annotated[str, Form()],
    file: Annotated[UploadFile, File()],
    user: Profile = Depends(current_user),
    db: Session = Depends(get_db),
) -> CaseDocument:
    case = get_case_or_404(db, case_id, user)
    if case.status not in {"DRAFT", "INFORMATION_REQUIRED", "COMPLIANCE_REVIEW"}:
        raise HTTPException(status_code=409, detail={"code": "DOCUMENT_UPLOAD_LOCKED", "message": "Documents cannot be uploaded in this status."})
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail={"code": "FILE_TOO_LARGE", "message": "Maximum file size is 10 MB."})
    suffix = Path(file.filename or "document").suffix.lower()
    if suffix not in {".pdf", ".docx", ".png", ".jpg", ".jpeg"}:
        raise HTTPException(status_code=422, detail={"code": "INVALID_FILE_TYPE", "message": "Allowed types: PDF, DOCX, PNG, JPG/JPEG."})
    safe_name = SAFE_FILENAME.sub("_", file.filename or "document")
    checksum = hashlib.sha256(content).hexdigest()
    settings = get_settings()
    storage_root = settings.storage_dir / "documents" / case.id
    storage_root.mkdir(parents=True, exist_ok=True)
    storage_path = storage_root / f"{uuid.uuid4()}-{safe_name}"
    storage_path.write_bytes(content)
    doc = CaseDocument(
        case_id=case.id,
        document_type=document_type,
        original_filename=safe_name,
        storage_path=str(storage_path),
        mime_type=file.content_type or "application/octet-stream",
        size_bytes=len(content),
        sha256_checksum=checksum,
        uploaded_by=user.id,
    )
    db.add(doc)
    audit(db, case=case, actor=user, event_type="DOCUMENT_UPLOADED", description=f"Uploaded {safe_name}.")
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/cases/{case_id}/documents", response_model=list[DocumentOut])
def documents(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> list[CaseDocument]:
    get_case_or_404(db, case_id, user)
    return db.scalars(select(CaseDocument).where(CaseDocument.case_id == case_id, CaseDocument.active.is_(True))).all()


@router.get("/cases/{case_id}/documents/{document_id}/download")
def download_document(case_id: str, document_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> FileResponse:
    get_case_or_404(db, case_id, user)
    doc = db.get(CaseDocument, document_id)
    if not doc or doc.case_id != case_id or not doc.active:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Document not found."})
    return FileResponse(doc.storage_path, filename=doc.original_filename, media_type=doc.mime_type)


@router.get("/cases/{case_id}/evaluations", response_model=list[RuleEvaluationOut])
def evaluations(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> list[RuleEvaluationOut]:
    get_case_or_404(db, case_id, user)
    rows = db.scalars(
        select(RuleEvaluation)
        .options(joinedload(RuleEvaluation.rule), joinedload(RuleEvaluation.rule_version))
        .where(RuleEvaluation.case_id == case_id)
        .order_by(RuleEvaluation.evaluated_at.desc())
    ).all()
    return [serialize_evaluation(row) for row in rows]


@router.post("/cases/{case_id}/evaluations/run", response_model=list[RuleEvaluationOut])
def rerun_evaluations(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> list[RuleEvaluationOut]:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    run = run_evaluation(db, case, "MANUAL_RERUN")
    created_evaluations = db.scalars(select(RuleEvaluation).where(RuleEvaluation.evaluation_run_id == run.id)).all()
    generate_advisory_review(db, case, run.id, created_evaluations)
    audit(db, case=case, actor=user, event_type="AUTOMATED_EVALUATION_COMPLETED", description="Manual evaluation rerun completed.")
    db.commit()
    rows = db.scalars(
        select(RuleEvaluation)
        .options(joinedload(RuleEvaluation.rule), joinedload(RuleEvaluation.rule_version))
        .where(RuleEvaluation.evaluation_run_id == run.id)
    ).all()
    return [serialize_evaluation(row) for row in rows]


@router.get("/cases/{case_id}/ai-review", response_model=AIReviewOut | None)
def ai_review(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> AIReview | None:
    get_case_or_404(db, case_id, user)
    return db.scalar(select(AIReview).where(AIReview.case_id == case_id).order_by(AIReview.generated_at.desc()))


@router.post("/cases/{case_id}/ai-review/retry", response_model=AIReviewOut)
def retry_ai(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> AIReview:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    run = db.scalar(select(EvaluationRun).where(EvaluationRun.case_id == case_id).order_by(EvaluationRun.run_number.desc()))
    if not run:
        run = run_evaluation(db, case, "AI_RETRY_WITH_RULES")
    evaluations = db.scalars(select(RuleEvaluation).where(RuleEvaluation.evaluation_run_id == run.id)).all()
    review = generate_advisory_review(db, case, run.id, evaluations)
    audit(db, case=case, actor=user, event_type="AI_REVIEW_RETRIED", description="Advisory AI review retried.")
    db.commit()
    db.refresh(review)
    return review


@router.get("/cases/{case_id}/findings", response_model=list[FindingOut])
def findings(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> list[Finding]:
    get_case_or_404(db, case_id, user)
    return db.scalars(select(Finding).where(Finding.case_id == case_id).order_by(Finding.created_at.desc())).all()


@router.post("/cases/{case_id}/findings", response_model=FindingOut)
def create_finding(case_id: str, payload: FindingCreate, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Finding:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    finding = Finding(case_id=case.id, **payload.model_dump())
    db.add(finding)
    audit(db, case=case, actor=user, event_type="FINDING_CREATED", description=payload.title)
    db.commit()
    db.refresh(finding)
    return finding


@router.post("/cases/{case_id}/findings/{finding_id}/resolve", response_model=FindingOut)
def resolve_finding(case_id: str, finding_id: str, payload: FindingAction, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Finding:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    finding = db.get(Finding, finding_id)
    if not finding or finding.case_id != case.id:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Finding not found."})
    finding.status = "REMEDIATED"
    finding.resolution_comment = payload.comment
    finding.resolved_by = user.id
    finding.resolved_at = utcnow()
    audit(db, case=case, actor=user, event_type="FINDING_RESOLVED", description=payload.comment)
    db.commit()
    db.refresh(finding)
    return finding


@router.post("/cases/{case_id}/findings/{finding_id}/dismiss", response_model=FindingOut)
def dismiss_finding(case_id: str, finding_id: str, payload: FindingAction, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Finding:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    finding = db.get(Finding, finding_id)
    if not finding or finding.case_id != case.id:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Finding not found."})
    finding.status = "DISMISSED"
    finding.resolution_comment = payload.comment
    finding.resolved_by = user.id
    finding.resolved_at = utcnow()
    audit(db, case=case, actor=user, event_type="FINDING_DISMISSED", description=payload.comment)
    db.commit()
    db.refresh(finding)
    return finding


@router.post("/cases/{case_id}/information-requests", response_model=InformationRequestOut)
def request_information(case_id: str, payload: InformationRequestCreate, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> InformationRequest:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    if case.status != "COMPLIANCE_REVIEW":
        raise HTTPException(status_code=409, detail={"code": "INVALID_STATE", "message": "Information can be requested only during compliance review."})
    info = InformationRequest(case_id=case.id, requested_by=user.id, **payload.model_dump())
    db.add(info)
    transition_case(db, case, "INFORMATION_REQUIRED", user, "INFORMATION_REQUESTED", payload.message)
    db.commit()
    db.refresh(info)
    return info


@router.get("/cases/{case_id}/information-requests", response_model=list[InformationRequestOut])
def information_requests(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> list[InformationRequest]:
    get_case_or_404(db, case_id, user)
    return db.scalars(select(InformationRequest).where(InformationRequest.case_id == case_id).order_by(InformationRequest.created_at.desc())).all()


@router.post("/cases/{case_id}/information-requests/{request_id}/respond", response_model=InformationRequestOut)
def respond_information(case_id: str, request_id: str, payload: InformationResponse, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> InformationRequest:
    case = get_case_or_404(db, case_id, user)
    if user.role == "REQUESTOR" and case.requestor_id != user.id:
        raise HTTPException(status_code=403, detail={"code": "FORBIDDEN", "message": "Requestors may respond only to their own cases."})
    info = db.get(InformationRequest, request_id)
    if not info or info.case_id != case.id:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Information request not found."})
    if payload.case_updates:
        for key, value in payload.case_updates.model_dump(exclude_unset=True).items():
            setattr(case, key, value)
    info.response = payload.response
    info.responded_by = user.id
    info.responded_at = utcnow()
    info.status = "RESPONDED"
    audit(db, case=case, actor=user, event_type="REQUESTOR_RESPONSE_SUBMITTED", description=payload.response)
    db.commit()
    db.refresh(info)
    return info


@router.post("/cases/{case_id}/information-requests/{request_id}/resubmit", response_model=CaseOut)
def resubmit_information(case_id: str, request_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> ProcurementCase:
    case = get_case_or_404(db, case_id, user)
    if case.status != "INFORMATION_REQUIRED":
        raise HTTPException(status_code=409, detail={"code": "INVALID_STATE", "message": "Case is not awaiting information."})
    info = db.get(InformationRequest, request_id)
    if not info or info.case_id != case.id or info.status != "RESPONDED":
        raise HTTPException(status_code=409, detail={"code": "RESPONSE_REQUIRED", "message": "A response is required before resubmission."})
    transition_case(db, case, "AUTOMATED_REVIEW", user, "CASE_RESUBMITTED", "Requestor resubmitted additional information.")
    run = run_evaluation(db, case, "RESUBMISSION")
    evaluations = db.scalars(select(RuleEvaluation).where(RuleEvaluation.evaluation_run_id == run.id)).all()
    generate_advisory_review(db, case, run.id, evaluations)
    transition_case(db, case, "COMPLIANCE_REVIEW", None, "AUTOMATED_EVALUATION_COMPLETED", "Rules rerun after resubmission.")
    db.commit()
    return get_case_or_404(db, case_id, user)


def has_open_critical_findings(db: Session, case_id: str) -> bool:
    return bool(
        db.scalar(
            select(Finding.id).where(
                Finding.case_id == case_id,
                Finding.severity == "CRITICAL",
                Finding.status.in_(["OPEN", "INFORMATION_REQUESTED"]),
            )
        )
    )


@router.post("/cases/{case_id}/recommendation", response_model=ApprovalOut)
def recommendation(case_id: str, payload: RecommendationRequest, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Approval:
    require_role(user, "REVIEWER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    if payload.decision == "RECOMMEND_APPROVAL" and has_open_critical_findings(db, case.id):
        raise HTTPException(status_code=409, detail={"code": "CRITICAL_FINDING_OPEN", "message": "Critical unresolved findings block approval recommendation."})
    if payload.decision == "ROUTE_WAIVER":
        transition_case(db, case, "WAIVER_REVIEW", user, "WAIVER_REQUESTED", payload.comment)
        decision = "ROUTE_WAIVER"
    else:
        transition_case(db, case, "MANAGEMENT_REVIEW", user, "REVIEWER_RECOMMENDATION", payload.comment)
        decision = payload.decision
    approval = Approval(case_id=case.id, stage="COMPLIANCE_RECOMMENDATION", decision=decision, decision_by=user.id, decision_comment=payload.comment)
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


@router.post("/cases/{case_id}/management-decision", response_model=ApprovalOut)
def management_decision(case_id: str, payload: ManagementDecisionRequest, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Approval:
    require_role(user, "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    if case.status != "MANAGEMENT_REVIEW":
        raise HTTPException(status_code=409, detail={"code": "INVALID_STATE", "message": "Case must be in management review."})
    if not payload.comment.strip():
        raise HTTPException(status_code=422, detail={"code": "COMMENT_REQUIRED", "message": "Management decision comment is required."})
    if payload.decision == "APPROVE" and has_open_critical_findings(db, case.id):
        raise HTTPException(status_code=409, detail={"code": "CRITICAL_FINDING_OPEN", "message": "Critical unresolved findings block approval."})
    target = {"APPROVE": "APPROVED", "REJECT": "REJECTED", "RETURN": "COMPLIANCE_REVIEW"}.get(payload.decision)
    if not target:
        raise HTTPException(status_code=422, detail={"code": "INVALID_DECISION", "message": "Decision must be APPROVE, REJECT, or RETURN."})
    transition_case(db, case, target, user, "MANAGEMENT_DECISION", payload.comment)
    if target in {"APPROVED", "REJECTED"}:
        case.finalized_at = utcnow()
    approval = Approval(case_id=case.id, stage="MANAGEMENT_DECISION", decision=payload.decision, decision_by=user.id, decision_comment=payload.comment)
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


@router.get("/cases/{case_id}/waivers", response_model=list[WaiverOut])
def waivers(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> list[Waiver]:
    get_case_or_404(db, case_id, user)
    return db.scalars(select(Waiver).where(Waiver.case_id == case_id).order_by(Waiver.created_at.desc())).all()


@router.post("/cases/{case_id}/waivers", response_model=WaiverOut)
def create_waiver(case_id: str, payload: WaiverCreate, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Waiver:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    waiver = Waiver(case_id=case.id, requested_by=user.id, **payload.model_dump())
    db.add(waiver)
    audit(db, case=case, actor=user, event_type="WAIVER_CREATED", description=payload.justification)
    db.commit()
    db.refresh(waiver)
    return waiver


@router.post("/cases/{case_id}/waivers/{waiver_id}/submit", response_model=WaiverOut)
def submit_waiver(case_id: str, waiver_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Waiver:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    waiver = db.get(Waiver, waiver_id)
    if not waiver or waiver.case_id != case.id:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Waiver not found."})
    waiver.status = "SUBMITTED"
    if case.status == "COMPLIANCE_REVIEW":
        transition_case(db, case, "WAIVER_REVIEW", user, "WAIVER_REQUESTED", waiver.justification)
    else:
        audit(db, case=case, actor=user, event_type="WAIVER_SUBMITTED", description=waiver.justification)
    db.commit()
    db.refresh(waiver)
    return waiver


@router.post("/cases/{case_id}/waivers/{waiver_id}/decide", response_model=WaiverOut)
def decide_waiver(case_id: str, waiver_id: str, payload: WaiverDecision, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> Waiver:
    require_role(user, "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    waiver = db.get(Waiver, waiver_id)
    if not waiver or waiver.case_id != case.id:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Waiver not found."})
    if payload.decision not in {"APPROVE", "REJECT"}:
        raise HTTPException(status_code=422, detail={"code": "INVALID_DECISION", "message": "Waiver decision must be APPROVE or REJECT."})
    waiver.status = "APPROVED" if payload.decision == "APPROVE" else "REJECTED"
    waiver.decision_by = user.id
    waiver.decision_comment = payload.comment
    waiver.decided_at = utcnow()
    transition_case(db, case, "COMPLIANCE_REVIEW", user, f"WAIVER_{waiver.status}", payload.comment)
    db.add(Approval(case_id=case.id, stage="WAIVER_DECISION", decision=payload.decision, decision_by=user.id, decision_comment=payload.comment))
    db.commit()
    db.refresh(waiver)
    return waiver


@router.get("/cases/{case_id}/approvals", response_model=list[ApprovalOut])
def approvals(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> list[Approval]:
    get_case_or_404(db, case_id, user)
    return db.scalars(select(Approval).where(Approval.case_id == case_id).order_by(Approval.decided_at.desc())).all()


@router.get("/dashboards/requestor")
def requestor_dashboard(user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    stmt = select(ProcurementCase).where(ProcurementCase.requestor_id == user.id)
    cases = db.scalars(stmt).all()
    return {
        "total": len(cases),
        "drafts": sum(c.status == "DRAFT" for c in cases),
        "under_review": sum(c.status in {"COMPLIANCE_REVIEW", "MANAGEMENT_REVIEW", "WAIVER_REVIEW"} for c in cases),
        "information_required": sum(c.status == "INFORMATION_REQUIRED" for c in cases),
        "approved": sum(c.status == "APPROVED" for c in cases),
        "rejected": sum(c.status == "REJECTED" for c in cases),
    }


@router.get("/dashboards/operations")
@router.get("/dashboards/management")
def management_dashboard(user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    require_role(user, "REVIEWER", "MANAGER", "ADMIN")
    cases = db.scalars(select(ProcurementCase)).all()
    return {
        "total_active_cases": sum(c.status not in {"CLOSED"} for c in cases),
        "new_submissions": sum(c.status == "COMPLIANCE_REVIEW" for c in cases),
        "information_requested": sum(c.status == "INFORMATION_REQUIRED" for c in cases),
        "awaiting_management": sum(c.status == "MANAGEMENT_REVIEW" for c in cases),
        "high_risk_cases": sum(c.risk_level in {"HIGH", "CRITICAL"} for c in cases),
        "status_counts": {status: sum(c.status == status for c in cases) for status in sorted({c.status for c in cases})},
        "risk_counts": {risk: sum(c.risk_level == risk for c in cases) for risk in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
        "total_value": sum(c.estimated_amount for c in cases),
    }


@router.post("/cases/{case_id}/evidence-package")
def create_evidence_package(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    require_role(user, "MANAGER", "ADMIN")
    case = get_case_or_404(db, case_id, user)
    path = generate_evidence_package(db, case)
    audit(db, case=case, actor=user, event_type="EVIDENCE_PACKAGE_GENERATED", description=path.name)
    db.commit()
    return {"filename": path.name, "download_url": f"/api/v1/cases/{case_id}/evidence-package/download"}


@router.get("/cases/{case_id}/evidence-package/download")
def download_evidence_package(case_id: str, user: Profile = Depends(current_user), db: Session = Depends(get_db)) -> FileResponse:
    case = get_case_or_404(db, case_id, user)
    path = get_settings().storage_dir / "packages" / f"{case.case_number or case.id}-evidence-package.pdf"
    if not path.exists():
        path = generate_evidence_package(db, case)
    return FileResponse(path, filename=path.name, media_type="application/pdf")
