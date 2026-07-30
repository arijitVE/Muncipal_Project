from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


ROLE_VALUES = {"REQUESTOR", "REVIEWER", "MANAGER", "ADMIN"}
CASE_STATUSES = {
    "DRAFT",
    "SUBMITTED",
    "AUTOMATED_REVIEW",
    "COMPLIANCE_REVIEW",
    "INFORMATION_REQUIRED",
    "WAIVER_REVIEW",
    "MANAGEMENT_REVIEW",
    "APPROVED",
    "REJECTED",
    "CLOSED",
}
AI_STATUSES = {"AI_PENDING", "AI_COMPLETED", "AI_FAILED"}
DOCUMENT_TYPES = {
    "VENDOR_QUOTATION",
    "ADDITIONAL_QUOTATION",
    "SCOPE_OF_WORK",
    "SOLE_SOURCE_JUSTIFICATION",
    "BUDGET_CONFIRMATION",
    "INSURANCE_CERTIFICATE",
    "SECURITY_PRIVACY_ASSESSMENT",
    "ACCESSIBILITY_ASSESSMENT",
    "OTHER_SUPPORTING_EVIDENCE",
}
RULE_RESULTS = {"PASS", "FAIL", "WARNING", "NOT_APPLICABLE", "MANUAL_REVIEW"}
SEVERITIES = {"INFO", "LOW", "MEDIUM", "HIGH", "CRITICAL"}


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: str
    password: str = "demo"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DepartmentOut(ORMModel):
    id: str
    code: str
    name: str
    active: bool


class ProfileOut(ORMModel):
    id: str
    email: str
    full_name: str
    role: str
    department_id: str | None = None
    active: bool
    department: DepartmentOut | None = None


class VendorCreate(BaseModel):
    name: str
    registration_number: str = "DEMO-REG"
    tax_identifier_masked: str = "DEMO-XX99"
    contact_name: str = ""
    contact_email: str = ""
    status: str = "ACTIVE"
    insurance_expiry: date | None = None
    debarment_status: str = "CLEAR"
    risk_rating: str = "LOW"


class VendorOut(VendorCreate, ORMModel):
    id: str


class CaseCreate(BaseModel):
    title: str
    department_id: str
    vendor_id: str | None = None
    business_need: str = ""
    description: str = ""
    category: str = "GOODS_SERVICES"
    urgency: str = "NORMAL"
    estimated_amount: float = Field(default=0, ge=0)
    currency: str = "USD"
    funding_source: str = ""
    budget_code: str = ""
    budget_confirmed: bool = False
    contract_term: str = ""
    recurring_cost: bool = False
    procurement_method: str = "COMPETITIVE_BID"
    sole_source_justification: str | None = None
    emergency_justification: str | None = None
    existing_contract_reference: str | None = None
    quotation_count: int = Field(default=0, ge=0)
    conflict_of_interest_disclosed: bool = False
    conflict_declaration_accepted: bool = False
    procurement_policy_acknowledged: bool = False
    requestor_certified: bool = False
    personal_data_involved: bool = False
    security_impact: bool = False
    accessibility_impact: bool = False
    requested_delivery_date: date | None = None


class CaseUpdate(BaseModel):
    title: str | None = None
    vendor_id: str | None = None
    business_need: str | None = None
    description: str | None = None
    category: str | None = None
    urgency: str | None = None
    estimated_amount: float | None = Field(default=None, ge=0)
    funding_source: str | None = None
    budget_code: str | None = None
    budget_confirmed: bool | None = None
    contract_term: str | None = None
    recurring_cost: bool | None = None
    procurement_method: str | None = None
    sole_source_justification: str | None = None
    emergency_justification: str | None = None
    existing_contract_reference: str | None = None
    quotation_count: int | None = Field(default=None, ge=0)
    conflict_of_interest_disclosed: bool | None = None
    conflict_declaration_accepted: bool | None = None
    procurement_policy_acknowledged: bool | None = None
    requestor_certified: bool | None = None
    personal_data_involved: bool | None = None
    security_impact: bool | None = None
    accessibility_impact: bool | None = None
    requested_delivery_date: date | None = None


class CaseOut(ORMModel):
    id: str
    case_number: str | None
    requestor_id: str
    department_id: str
    vendor_id: str | None
    title: str
    business_need: str
    description: str
    category: str
    urgency: str
    estimated_amount: float
    currency: str
    funding_source: str
    budget_code: str
    budget_confirmed: bool
    contract_term: str
    recurring_cost: bool
    procurement_method: str
    sole_source_justification: str | None
    emergency_justification: str | None
    existing_contract_reference: str | None
    quotation_count: int
    conflict_of_interest_disclosed: bool
    conflict_declaration_accepted: bool
    procurement_policy_acknowledged: bool
    requestor_certified: bool
    personal_data_involved: bool
    security_impact: bool
    accessibility_impact: bool
    requested_delivery_date: date | None
    status: str
    risk_level: str
    ai_status: str
    assigned_reviewer_id: str | None
    submitted_at: datetime | None
    finalized_at: datetime | None
    created_at: datetime
    updated_at: datetime
    requestor: ProfileOut | None = None
    department: DepartmentOut | None = None
    vendor: VendorOut | None = None


class DocumentOut(ORMModel):
    id: str
    case_id: str
    document_type: str
    original_filename: str
    mime_type: str
    size_bytes: int
    sha256_checksum: str
    uploaded_by: str
    uploaded_at: datetime
    active: bool


class RuleEvaluationOut(ORMModel):
    id: str
    evaluation_run_id: str
    case_id: str
    rule_id: str
    rule_version_id: str
    result: str
    severity: str
    reason: str
    evidence_reference: str
    evaluated_at: datetime
    rule_code: str | None = None
    rule_title: str | None = None
    rule_version: str | None = None


class AIReviewOut(ORMModel):
    id: str
    case_id: str
    evaluation_run_id: str
    status: str
    summary: str
    category: str
    completeness_score: int
    risk_level: str
    missing_items: list[Any]
    risk_flags: list[Any]
    reviewer_questions: list[str]
    recommended_action: str
    model_identifier: str
    prompt_version: str
    error_message: str
    generated_at: datetime | None


class FindingCreate(BaseModel):
    title: str
    description: str
    severity: str = "MEDIUM"
    source: str = "REVIEWER"
    rule_evaluation_id: str | None = None
    evidence_reference: str = ""


class FindingAction(BaseModel):
    comment: str


class FindingOut(ORMModel):
    id: str
    case_id: str
    rule_evaluation_id: str | None
    source: str
    title: str
    description: str
    severity: str
    status: str
    evidence_reference: str
    resolution_comment: str
    resolved_by: str | None
    resolved_at: datetime | None
    created_at: datetime


class InformationRequestCreate(BaseModel):
    message: str
    requested_fields: list[str] = []
    related_finding_ids: list[str] = []


class InformationResponse(BaseModel):
    response: str
    case_updates: CaseUpdate | None = None


class InformationRequestOut(ORMModel):
    id: str
    case_id: str
    requested_by: str
    message: str
    requested_fields: list[str]
    related_finding_ids: list[str]
    response: str
    responded_by: str | None
    responded_at: datetime | None
    status: str


class RecommendationRequest(BaseModel):
    decision: str
    comment: str


class ManagementDecisionRequest(BaseModel):
    decision: str
    comment: str


class WaiverCreate(BaseModel):
    rule_evaluation_id: str | None = None
    finding_id: str | None = None
    justification: str
    compensating_controls: str = ""
    expires_at: datetime | None = None


class WaiverDecision(BaseModel):
    decision: str
    comment: str


class WaiverOut(ORMModel):
    id: str
    case_id: str
    rule_evaluation_id: str | None
    finding_id: str | None
    justification: str
    compensating_controls: str
    requested_by: str
    status: str
    decision_by: str | None
    decision_comment: str
    decided_at: datetime | None
    expires_at: datetime | None


class ApprovalOut(ORMModel):
    id: str
    case_id: str
    stage: str
    decision: str
    decision_by: str
    decision_comment: str
    decided_at: datetime


class AuditEventOut(ORMModel):
    id: str
    case_id: str | None
    actor_name_snapshot: str
    actor_role_snapshot: str
    event_type: str
    previous_status: str | None
    new_status: str | None
    description: str
    occurred_at: datetime
