import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def new_id() -> str:
    return str(uuid.uuid4())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Profile(Base, TimestampMixin):
    __tablename__ = "profiles"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String)
    role: Mapped[str] = mapped_column(String)
    department_id: Mapped[str | None] = mapped_column(String, ForeignKey("departments.id"), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    department = relationship("Department")


class Department(Base, TimestampMixin):
    __tablename__ = "departments"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    code: Mapped[str] = mapped_column(String, unique=True)
    name: Mapped[str] = mapped_column(String)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Vendor(Base, TimestampMixin):
    __tablename__ = "vendors"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String)
    registration_number: Mapped[str] = mapped_column(String)
    tax_identifier_masked: Mapped[str] = mapped_column(String)
    contact_name: Mapped[str] = mapped_column(String)
    contact_email: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="ACTIVE")
    insurance_expiry: Mapped[str | None] = mapped_column(Date, nullable=True)
    debarment_status: Mapped[str] = mapped_column(String, default="CLEAR")
    risk_rating: Mapped[str] = mapped_column(String, default="LOW")


class ProcurementCase(Base, TimestampMixin):
    __tablename__ = "procurement_cases"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_number: Mapped[str | None] = mapped_column(String, unique=True, nullable=True)
    requestor_id: Mapped[str] = mapped_column(String, ForeignKey("profiles.id"))
    department_id: Mapped[str] = mapped_column(String, ForeignKey("departments.id"))
    vendor_id: Mapped[str | None] = mapped_column(String, ForeignKey("vendors.id"), nullable=True)
    title: Mapped[str] = mapped_column(String)
    business_need: Mapped[str] = mapped_column(Text, default="")
    description: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String, default="GOODS_SERVICES")
    urgency: Mapped[str] = mapped_column(String, default="NORMAL")
    estimated_amount: Mapped[float] = mapped_column(Float, default=0)
    currency: Mapped[str] = mapped_column(String, default="USD")
    funding_source: Mapped[str] = mapped_column(String, default="")
    budget_code: Mapped[str] = mapped_column(String, default="")
    budget_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    contract_term: Mapped[str] = mapped_column(String, default="")
    recurring_cost: Mapped[bool] = mapped_column(Boolean, default=False)
    procurement_method: Mapped[str] = mapped_column(String, default="COMPETITIVE_BID")
    sole_source_justification: Mapped[str | None] = mapped_column(Text, nullable=True)
    emergency_justification: Mapped[str | None] = mapped_column(Text, nullable=True)
    existing_contract_reference: Mapped[str | None] = mapped_column(String, nullable=True)
    quotation_count: Mapped[int] = mapped_column(Integer, default=0)
    conflict_of_interest_disclosed: Mapped[bool] = mapped_column(Boolean, default=False)
    conflict_declaration_accepted: Mapped[bool] = mapped_column(Boolean, default=False)
    procurement_policy_acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    requestor_certified: Mapped[bool] = mapped_column(Boolean, default=False)
    personal_data_involved: Mapped[bool] = mapped_column(Boolean, default=False)
    security_impact: Mapped[bool] = mapped_column(Boolean, default=False)
    accessibility_impact: Mapped[bool] = mapped_column(Boolean, default=False)
    requested_delivery_date: Mapped[str | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String, default="DRAFT")
    risk_level: Mapped[str] = mapped_column(String, default="LOW")
    ai_status: Mapped[str] = mapped_column(String, default="AI_PENDING")
    assigned_reviewer_id: Mapped[str | None] = mapped_column(String, ForeignKey("profiles.id"), nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finalized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    requestor = relationship("Profile", foreign_keys=[requestor_id])
    department = relationship("Department")
    vendor = relationship("Vendor")
    assigned_reviewer = relationship("Profile", foreign_keys=[assigned_reviewer_id])


class CaseDocument(Base):
    __tablename__ = "case_documents"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("procurement_cases.id"))
    document_type: Mapped[str] = mapped_column(String)
    original_filename: Mapped[str] = mapped_column(String)
    storage_path: Mapped[str] = mapped_column(String)
    mime_type: Mapped[str] = mapped_column(String)
    size_bytes: Mapped[int] = mapped_column(Integer)
    sha256_checksum: Mapped[str] = mapped_column(String)
    uploaded_by: Mapped[str] = mapped_column(String, ForeignKey("profiles.id"))
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class ComplianceRule(Base, TimestampMixin):
    __tablename__ = "compliance_rules"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    rule_code: Mapped[str] = mapped_column(String, unique=True)
    title: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    versions = relationship("RuleVersion", back_populates="rule")


class RuleVersion(Base):
    __tablename__ = "rule_versions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    rule_id: Mapped[str] = mapped_column(String, ForeignKey("compliance_rules.id"))
    version: Mapped[str] = mapped_column(String, default="1.0")
    rule_type: Mapped[str] = mapped_column(String)
    configuration: Mapped[dict] = mapped_column(JSON)
    severity: Mapped[str] = mapped_column(String)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by: Mapped[str | None] = mapped_column(String, nullable=True)
    rule = relationship("ComplianceRule", back_populates="versions")


class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("procurement_cases.id"))
    run_number: Mapped[int] = mapped_column(Integer)
    trigger: Mapped[str] = mapped_column(String)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String, default="STARTED")


class RuleEvaluation(Base):
    __tablename__ = "rule_evaluations"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    evaluation_run_id: Mapped[str] = mapped_column(String, ForeignKey("evaluation_runs.id"))
    case_id: Mapped[str] = mapped_column(String, ForeignKey("procurement_cases.id"))
    rule_id: Mapped[str] = mapped_column(String, ForeignKey("compliance_rules.id"))
    rule_version_id: Mapped[str] = mapped_column(String, ForeignKey("rule_versions.id"))
    result: Mapped[str] = mapped_column(String)
    severity: Mapped[str] = mapped_column(String)
    reason: Mapped[str] = mapped_column(Text)
    evidence_reference: Mapped[str] = mapped_column(Text, default="")
    evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    rule = relationship("ComplianceRule")
    rule_version = relationship("RuleVersion")


class AIReview(Base):
    __tablename__ = "ai_reviews"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("procurement_cases.id"))
    evaluation_run_id: Mapped[str] = mapped_column(String, ForeignKey("evaluation_runs.id"))
    status: Mapped[str] = mapped_column(String, default="AI_PENDING")
    summary: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String, default="")
    completeness_score: Mapped[int] = mapped_column(Integer, default=0)
    risk_level: Mapped[str] = mapped_column(String, default="LOW")
    missing_items: Mapped[list] = mapped_column(JSON, default=list)
    risk_flags: Mapped[list] = mapped_column(JSON, default=list)
    reviewer_questions: Mapped[list] = mapped_column(JSON, default=list)
    recommended_action: Mapped[str] = mapped_column(Text, default="")
    model_identifier: Mapped[str] = mapped_column(String, default="")
    prompt_version: Mapped[str] = mapped_column(String, default="")
    raw_response: Mapped[dict] = mapped_column(JSON, default=dict)
    error_message: Mapped[str] = mapped_column(Text, default="")
    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Finding(Base, TimestampMixin):
    __tablename__ = "findings"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("procurement_cases.id"))
    rule_evaluation_id: Mapped[str | None] = mapped_column(String, ForeignKey("rule_evaluations.id"), nullable=True)
    source: Mapped[str] = mapped_column(String)
    title: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="OPEN")
    owner_id: Mapped[str | None] = mapped_column(String, ForeignKey("profiles.id"), nullable=True)
    evidence_reference: Mapped[str] = mapped_column(Text, default="")
    resolution_comment: Mapped[str] = mapped_column(Text, default="")
    resolved_by: Mapped[str | None] = mapped_column(String, ForeignKey("profiles.id"), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class InformationRequest(Base, TimestampMixin):
    __tablename__ = "information_requests"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("procurement_cases.id"))
    requested_by: Mapped[str] = mapped_column(String, ForeignKey("profiles.id"))
    message: Mapped[str] = mapped_column(Text)
    requested_fields: Mapped[list] = mapped_column(JSON, default=list)
    related_finding_ids: Mapped[list] = mapped_column(JSON, default=list)
    response: Mapped[str] = mapped_column(Text, default="")
    responded_by: Mapped[str | None] = mapped_column(String, ForeignKey("profiles.id"), nullable=True)
    responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String, default="OPEN")


class Waiver(Base, TimestampMixin):
    __tablename__ = "waivers"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("procurement_cases.id"))
    rule_evaluation_id: Mapped[str | None] = mapped_column(String, ForeignKey("rule_evaluations.id"), nullable=True)
    finding_id: Mapped[str | None] = mapped_column(String, ForeignKey("findings.id"), nullable=True)
    justification: Mapped[str] = mapped_column(Text)
    compensating_controls: Mapped[str] = mapped_column(Text, default="")
    requested_by: Mapped[str] = mapped_column(String, ForeignKey("profiles.id"))
    status: Mapped[str] = mapped_column(String, default="DRAFT")
    decision_by: Mapped[str | None] = mapped_column(String, ForeignKey("profiles.id"), nullable=True)
    decision_comment: Mapped[str] = mapped_column(Text, default="")
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Approval(Base):
    __tablename__ = "approvals"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("procurement_cases.id"))
    stage: Mapped[str] = mapped_column(String)
    decision: Mapped[str] = mapped_column(String)
    decision_by: Mapped[str] = mapped_column(String, ForeignKey("profiles.id"))
    decision_comment: Mapped[str] = mapped_column(Text)
    decided_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    case_id: Mapped[str | None] = mapped_column(String, ForeignKey("procurement_cases.id"), nullable=True)
    actor_id: Mapped[str | None] = mapped_column(String, nullable=True)
    actor_name_snapshot: Mapped[str] = mapped_column(String, default="System")
    actor_role_snapshot: Mapped[str] = mapped_column(String, default="SYSTEM")
    event_type: Mapped[str] = mapped_column(String)
    previous_status: Mapped[str | None] = mapped_column(String, nullable=True)
    new_status: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str] = mapped_column(Text, default="")
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
