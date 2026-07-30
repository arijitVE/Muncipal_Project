from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import AuditEvent, ProcurementCase, Profile


VALID_TRANSITIONS = {
    ("DRAFT", "SUBMITTED"),
    ("SUBMITTED", "AUTOMATED_REVIEW"),
    ("AUTOMATED_REVIEW", "COMPLIANCE_REVIEW"),
    ("COMPLIANCE_REVIEW", "INFORMATION_REQUIRED"),
    ("INFORMATION_REQUIRED", "AUTOMATED_REVIEW"),
    ("COMPLIANCE_REVIEW", "WAIVER_REVIEW"),
    ("WAIVER_REVIEW", "COMPLIANCE_REVIEW"),
    ("COMPLIANCE_REVIEW", "MANAGEMENT_REVIEW"),
    ("MANAGEMENT_REVIEW", "APPROVED"),
    ("MANAGEMENT_REVIEW", "REJECTED"),
    ("MANAGEMENT_REVIEW", "COMPLIANCE_REVIEW"),
    ("APPROVED", "CLOSED"),
    ("REJECTED", "CLOSED"),
}


def audit(
    db: Session,
    *,
    case: ProcurementCase | None,
    actor: Profile | None,
    event_type: str,
    description: str = "",
    previous_status: str | None = None,
    new_status: str | None = None,
    metadata: dict | None = None,
) -> AuditEvent:
    event = AuditEvent(
        case_id=case.id if case else None,
        actor_id=actor.id if actor else None,
        actor_name_snapshot=actor.full_name if actor else "System",
        actor_role_snapshot=actor.role if actor else "SYSTEM",
        event_type=event_type,
        previous_status=previous_status,
        new_status=new_status,
        description=description,
        metadata_json=metadata or {},
    )
    db.add(event)
    return event


def transition_case(
    db: Session,
    case: ProcurementCase,
    new_status: str,
    actor: Profile | None,
    event_type: str,
    description: str = "",
) -> None:
    previous = case.status
    if previous != new_status and (previous, new_status) not in VALID_TRANSITIONS:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "INVALID_STATE_TRANSITION",
                "message": f"The case cannot move from {previous} to {new_status}.",
                "details": {},
            },
        )
    case.status = new_status
    audit(
        db,
        case=case,
        actor=actor,
        event_type=event_type,
        description=description,
        previous_status=previous,
        new_status=new_status,
    )


def require_role(user: Profile, *roles: str) -> None:
    if user.role not in roles:
        raise HTTPException(status_code=403, detail={"code": "FORBIDDEN", "message": "Insufficient role."})


def can_view_case(user: Profile, case: ProcurementCase) -> bool:
    if user.role == "ADMIN":
        return True
    if user.role == "REQUESTOR":
        return case.requestor_id == user.id
    if user.role == "REVIEWER":
        return case.department_id == user.department_id or case.assigned_reviewer_id in (None, user.id)
    if user.role == "MANAGER":
        return True
    return False


def ensure_case_access(user: Profile, case: ProcurementCase) -> None:
    if not can_view_case(user, case):
        raise HTTPException(status_code=403, detail={"code": "FORBIDDEN", "message": "Case access denied."})
