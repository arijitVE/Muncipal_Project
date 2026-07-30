from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import AIReview, ProcurementCase, RuleEvaluation, utcnow


def generate_advisory_review(
    db: Session,
    case: ProcurementCase,
    evaluation_run_id: str,
    evaluations: list[RuleEvaluation],
) -> AIReview:
    settings = get_settings()
    failing = [e for e in evaluations if e.result in {"FAIL", "MANUAL_REVIEW", "WARNING"}]
    missing_items = [
        {"item": e.evidence_reference or "case information", "reason": e.reason, "source_reference": e.evidence_reference}
        for e in failing
        if e.result == "FAIL"
    ]
    questions = [
        "Can the requestor provide additional quotation evidence or explain why fewer quotes are available?"
        if any("quotation" in e.reason.lower() for e in failing)
        else "Does the submitted evidence fully support the requested procurement method?",
        "Are any security, privacy, accessibility, or vendor-risk reviews required before management decision?",
    ]
    summary = (
        f"{case.title} is a {case.procurement_method.replace('_', ' ').lower()} request "
        f"for {case.department.name if case.department else 'the department'} with an estimated value of "
        f"{case.currency} {case.estimated_amount:,.2f}. Deterministic review found {len(failing)} item(s) "
        "requiring reviewer attention."
    )
    review = AIReview(
        case_id=case.id,
        evaluation_run_id=evaluation_run_id,
        status="AI_COMPLETED",
        summary=summary,
        category=case.category,
        completeness_score=max(20, 100 - len(missing_items) * 15),
        risk_level=case.risk_level,
        missing_items=missing_items,
        risk_flags=[
            {
                "title": "Reviewer attention required",
                "severity": e.severity,
                "explanation": e.reason,
                "source_reference": e.evidence_reference,
                "related_rule_id": e.rule_id,
            }
            for e in failing
        ],
        reviewer_questions=questions,
        recommended_action="Complete human compliance review before any approval, rejection, or waiver decision.",
        model_identifier=settings.openai_model,
        prompt_version=settings.openai_prompt_version,
        raw_response={"mode": "local_deterministic_advisory"},
        generated_at=utcnow(),
    )
    case.ai_status = "AI_COMPLETED"
    db.add(review)
    return review
