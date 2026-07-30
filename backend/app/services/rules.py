from dataclasses import dataclass
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    CaseDocument,
    ComplianceRule,
    EvaluationRun,
    Finding,
    ProcurementCase,
    RuleEvaluation,
    RuleVersion,
    utcnow,
)


SEVERITY_POINTS = {"INFO": 0, "LOW": 1, "MEDIUM": 3, "HIGH": 7, "CRITICAL": 15}


@dataclass
class RuleOutcome:
    result: str
    severity: str
    reason: str
    evidence_reference: str = ""


SEED_RULES = [
    ("PROC-001", "Competitive quotation requirement", "If amount is at least $25,000, require at least three quotations.", "PROCUREMENT", "COUNT", "HIGH"),
    ("PROC-002", "Management approval threshold", "If amount is at least $75,000, route for management review.", "APPROVAL", "MANUAL", "HIGH"),
    ("SOLE-001", "Sole-source justification", "If method is sole source, require written justification.", "PROCUREMENT", "CONDITIONAL_REQUIRED", "HIGH"),
    ("SOLE-002", "Sole-source evidence document", "If method is sole source, require a justification document.", "DOCUMENT", "REQUIRED_DOCUMENT", "HIGH"),
    ("ETH-001", "Conflict-of-interest declaration", "Require conflict declaration acceptance and disclosure state.", "ETHICS", "REQUIRED", "CRITICAL"),
    ("BUD-001", "Budget confirmation", "Require budget confirmation and funding source.", "BUDGET", "REQUIRED", "HIGH"),
    ("VEND-001", "Vendor registration", "Require active vendor registration.", "VENDOR", "ENUM_CHECK", "MEDIUM"),
    ("VEND-002", "Insurance validity", "Flag expired insurance.", "VENDOR", "THRESHOLD", "HIGH"),
    ("VEND-003", "Debarment check", "Vendor debarment status must be clear.", "VENDOR", "ENUM_CHECK", "CRITICAL"),
    ("SEC-001", "Security assessment", "If security impact is true, require security/privacy assessment.", "SECURITY", "REQUIRED_DOCUMENT", "HIGH"),
    ("PRIV-001", "Personal data review", "If personal data is involved, require manual privacy review.", "PRIVACY", "MANUAL", "HIGH"),
    ("ACC-001", "Accessibility review", "If accessibility impact is true, require manual accessibility review.", "ACCESSIBILITY", "MANUAL", "MEDIUM"),
]


def seed_rules(db: Session) -> None:
    for code, title, description, category, rule_type, severity in SEED_RULES:
        rule = db.scalar(select(ComplianceRule).where(ComplianceRule.rule_code == code))
        if not rule:
            rule = ComplianceRule(rule_code=code, title=title, description=description, category=category)
            db.add(rule)
            db.flush()
        version = db.scalar(select(RuleVersion).where(RuleVersion.rule_id == rule.id, RuleVersion.active.is_(True)))
        if not version:
            db.add(
                RuleVersion(
                    rule_id=rule.id,
                    version="1.0",
                    rule_type=rule_type,
                    configuration={"seeded": True, "code": code},
                    severity=severity,
                    active=True,
                )
            )


def _has_document(db: Session, case_id: str, document_type: str) -> bool:
    return bool(
        db.scalar(
            select(CaseDocument.id).where(
                CaseDocument.case_id == case_id,
                CaseDocument.document_type == document_type,
                CaseDocument.active.is_(True),
            )
        )
    )


def _evaluate_rule(db: Session, case: ProcurementCase, code: str) -> RuleOutcome:
    vendor = case.vendor
    if code == "PROC-001":
        if case.estimated_amount >= 25000 and case.quotation_count < 3:
            return RuleOutcome("FAIL", "HIGH", "Amount is at least $25,000 and fewer than three quotations were provided.", "quotation_count")
        return RuleOutcome("PASS", "HIGH", "Quotation count requirement satisfied or not applicable.", "quotation_count")
    if code == "PROC-002":
        if case.estimated_amount >= 75000:
            return RuleOutcome("PASS", "HIGH", "Amount is at least $75,000; management review is required before final decision.", "estimated_amount")
        return RuleOutcome("PASS", "HIGH", "Management threshold was not reached.", "estimated_amount")
    if code == "SOLE-001":
        if case.procurement_method == "SOLE_SOURCE" and not case.sole_source_justification:
            return RuleOutcome("FAIL", "HIGH", "Sole-source procurements require a written justification.", "sole_source_justification")
        return RuleOutcome("PASS", "HIGH", "Sole-source justification requirement satisfied or not applicable.")
    if code == "SOLE-002":
        if case.procurement_method == "SOLE_SOURCE" and not _has_document(db, case.id, "SOLE_SOURCE_JUSTIFICATION"):
            return RuleOutcome("FAIL", "HIGH", "Sole-source procurements require a justification document.", "SOLE_SOURCE_JUSTIFICATION")
        return RuleOutcome("PASS", "HIGH", "Sole-source document requirement satisfied or not applicable.")
    if code == "ETH-001":
        if not case.conflict_declaration_accepted:
            return RuleOutcome("FAIL", "CRITICAL", "Conflict-of-interest declaration was not accepted.", "conflict_declaration_accepted")
        if case.conflict_of_interest_disclosed:
            return RuleOutcome("MANUAL_REVIEW", "CRITICAL", "A conflict of interest was disclosed and requires human review.", "conflict_of_interest_disclosed")
        return RuleOutcome("PASS", "CRITICAL", "Conflict-of-interest declaration is complete.")
    if code == "BUD-001":
        if not case.budget_confirmed or not case.funding_source:
            return RuleOutcome("FAIL", "HIGH", "Budget confirmation and funding source are required.", "budget_confirmed,funding_source")
        return RuleOutcome("PASS", "HIGH", "Budget confirmation and funding source are present.")
    if code == "VEND-001":
        if not vendor or not vendor.registration_number or vendor.status != "ACTIVE":
            return RuleOutcome("FAIL", "MEDIUM", "Vendor must be active and have a registration number.", "vendor")
        return RuleOutcome("PASS", "MEDIUM", "Vendor registration is active.")
    if code == "VEND-002":
        if vendor and vendor.insurance_expiry and vendor.insurance_expiry < date.today():
            return RuleOutcome("FAIL", "HIGH", "Vendor insurance expiry date is in the past.", "insurance_expiry")
        return RuleOutcome("PASS", "HIGH", "Vendor insurance is current or not required for this demo case.")
    if code == "VEND-003":
        if not vendor or vendor.debarment_status != "CLEAR":
            return RuleOutcome("FAIL", "CRITICAL", "Vendor debarment status is not clear.", "debarment_status")
        return RuleOutcome("PASS", "CRITICAL", "Vendor debarment status is clear.")
    if code == "SEC-001":
        if case.security_impact and not _has_document(db, case.id, "SECURITY_PRIVACY_ASSESSMENT"):
            return RuleOutcome("FAIL", "HIGH", "Security impact is marked yes but no security/privacy assessment is attached.", "SECURITY_PRIVACY_ASSESSMENT")
        return RuleOutcome("PASS", "HIGH", "Security assessment requirement satisfied or not applicable.")
    if code == "PRIV-001":
        if case.personal_data_involved:
            return RuleOutcome("MANUAL_REVIEW", "HIGH", "Personal data is involved and requires privacy review.", "personal_data_involved")
        return RuleOutcome("NOT_APPLICABLE", "HIGH", "No personal data involvement was declared.")
    if code == "ACC-001":
        if case.accessibility_impact:
            return RuleOutcome("MANUAL_REVIEW", "MEDIUM", "Accessibility impact is declared and requires manual review.", "accessibility_impact")
        return RuleOutcome("NOT_APPLICABLE", "MEDIUM", "No accessibility impact was declared.")
    return RuleOutcome("NOT_APPLICABLE", "INFO", "Rule has no evaluator.")


def risk_from_evaluations(evaluations: list[RuleEvaluation]) -> str:
    score = sum(
        SEVERITY_POINTS.get(e.severity, 0)
        for e in evaluations
        if e.result in {"FAIL", "WARNING", "MANUAL_REVIEW"}
    )
    if score <= 3:
        return "LOW"
    if score <= 10:
        return "MEDIUM"
    if score <= 20:
        return "HIGH"
    return "CRITICAL"


def run_evaluation(db: Session, case: ProcurementCase, trigger: str) -> EvaluationRun:
    next_run = (db.scalar(select(func.max(EvaluationRun.run_number)).where(EvaluationRun.case_id == case.id)) or 0) + 1
    run = EvaluationRun(case_id=case.id, run_number=next_run, trigger=trigger, status="STARTED")
    db.add(run)
    db.flush()

    created: list[RuleEvaluation] = []
    for rule in db.scalars(select(ComplianceRule).where(ComplianceRule.active.is_(True)).order_by(ComplianceRule.rule_code)).all():
        version = db.scalar(select(RuleVersion).where(RuleVersion.rule_id == rule.id, RuleVersion.active.is_(True)))
        if not version:
            continue
        outcome = _evaluate_rule(db, case, rule.rule_code)
        evaluation = RuleEvaluation(
            evaluation_run_id=run.id,
            case_id=case.id,
            rule_id=rule.id,
            rule_version_id=version.id,
            result=outcome.result,
            severity=outcome.severity,
            reason=outcome.reason,
            evidence_reference=outcome.evidence_reference,
        )
        db.add(evaluation)
        db.flush()
        created.append(evaluation)
        if outcome.result in {"FAIL", "MANUAL_REVIEW"}:
            existing = db.scalar(
                select(Finding).where(
                    Finding.case_id == case.id,
                    Finding.rule_evaluation_id == evaluation.id,
                )
            )
            if not existing:
                db.add(
                    Finding(
                        case_id=case.id,
                        rule_evaluation_id=evaluation.id,
                        source="RULE_ENGINE",
                        title=f"{rule.rule_code}: {rule.title}",
                        description=outcome.reason,
                        severity=outcome.severity,
                        evidence_reference=outcome.evidence_reference,
                    )
                )

    run.status = "COMPLETED"
    run.completed_at = utcnow()
    case.risk_level = risk_from_evaluations(created)
    return run
