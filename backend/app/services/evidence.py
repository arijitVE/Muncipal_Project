from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import AIReview, Approval, AuditEvent, CaseDocument, Finding, ProcurementCase, RuleEvaluation, Waiver


def _escape_pdf_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _write_simple_pdf(path: Path, lines: list[str]) -> None:
    content_lines = ["BT", "/F1 10 Tf", "48 744 Td"]
    for index, line in enumerate(lines):
        if index:
            content_lines.append("0 -14 Td")
        content_lines.append(f"({_escape_pdf_text(line[:115])}) Tj")
    content_lines.append("ET")
    stream = "\n".join(content_lines).encode("latin-1", errors="replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode())
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode())
    path.write_bytes(pdf)


def generate_evidence_package(db: Session, case: ProcurementCase) -> Path:
    settings = get_settings()
    package_dir = settings.storage_dir / "packages"
    package_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{case.case_number or case.id}-evidence-package.pdf"
    path = package_dir / filename

    documents = db.scalars(select(CaseDocument).where(CaseDocument.case_id == case.id)).all()
    evaluations = db.scalars(select(RuleEvaluation).where(RuleEvaluation.case_id == case.id)).all()
    ai_reviews = db.scalars(select(AIReview).where(AIReview.case_id == case.id)).all()
    findings = db.scalars(select(Finding).where(Finding.case_id == case.id)).all()
    waivers = db.scalars(select(Waiver).where(Waiver.case_id == case.id)).all()
    approvals = db.scalars(select(Approval).where(Approval.case_id == case.id)).all()
    audit_events = db.scalars(select(AuditEvent).where(AuditEvent.case_id == case.id).order_by(AuditEvent.occurred_at)).all()

    lines = [
        "Demonstration Evidence Package - Fictional Data Only",
        f"Case: {case.case_number} - {case.title}",
        f"Status: {case.status} | Risk: {case.risk_level} | Amount: {case.currency} {case.estimated_amount:,.2f}",
        f"Department: {case.department.name if case.department else case.department_id}",
        "",
        "Documents",
    ]
    for doc in documents:
        lines.append(f"- {doc.document_type}: {doc.original_filename} ({doc.sha256_checksum[:12]})")
    lines.extend(["", "Rule Evaluations"])
    for ev in evaluations:
        lines.append(f"- {ev.result} {ev.severity}: {ev.reason}")
    lines.extend(["", "AI Advisory Analysis"])
    for review in ai_reviews[-1:]:
        lines.append(f"- {review.status}: {review.summary}")
    lines.extend(["", "Findings and Waivers"])
    for finding in findings:
        lines.append(f"- {finding.status} {finding.severity}: {finding.title}")
    for waiver in waivers:
        lines.append(f"- Waiver {waiver.status}: {waiver.justification}")
    lines.extend(["", "Approvals"])
    for approval in approvals:
        lines.append(f"- {approval.stage}: {approval.decision} - {approval.decision_comment}")
    lines.extend(["", "Audit Timeline"])
    for event in audit_events:
        lines.append(f"- {event.occurred_at.isoformat()} {event.actor_name_snapshot}: {event.event_type}")

    _write_simple_pdf(path, lines[:48])
    return path
