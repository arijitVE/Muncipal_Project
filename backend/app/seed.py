from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Department, EvaluationRun, ProcurementCase, Profile, RuleEvaluation, Vendor, utcnow
from app.services.ai import generate_advisory_review
from app.services.rules import run_evaluation, seed_rules
from app.services.workflow import audit


def seed_demo_data(db: Session) -> None:
    departments = [
        ("PARKS", "Parks and Recreation"),
        ("PUBLIC_WORKS", "Public Works"),
        ("IT", "Information Technology"),
        ("FINANCE", "Finance"),
        ("EMERGENCY", "Emergency Services"),
        ("PROCUREMENT", "Procurement"),
    ]
    by_code: dict[str, Department] = {}
    for code, name in departments:
        dept = db.scalar(select(Department).where(Department.code == code))
        if not dept:
            dept = Department(code=code, name=name)
            db.add(dept)
            db.flush()
        by_code[code] = dept

    users = [
        ("requestor@demo.gov", "Jordan Lee", "REQUESTOR", "PARKS"),
        ("reviewer@demo.gov", "Morgan Reed", "REVIEWER", "PROCUREMENT"),
        ("manager@demo.gov", "Taylor Brooks", "MANAGER", "FINANCE"),
        ("admin@demo.gov", "Casey Admin", "ADMIN", None),
    ]
    by_email: dict[str, Profile] = {}
    for email, name, role, dept_code in users:
        user = db.scalar(select(Profile).where(Profile.email == email))
        if not user:
            user = Profile(
                email=email,
                full_name=name,
                role=role,
                department_id=by_code[dept_code].id if dept_code else None,
            )
            db.add(user)
            db.flush()
        by_email[email] = user

    vendors = [
        ("CivicSoft Solutions", "CIVIC-2026-100", "DEMO-44", "Avery Patel", "avery@civicsoft.demo", "ACTIVE", "CLEAR", "MEDIUM", 180),
        ("GreenField Equipment", "GREEN-2026-200", "DEMO-22", "Sam Ortiz", "sam@greenfield.demo", "ACTIVE", "CLEAR", "LOW", 365),
        ("MetroData Services", "METRO-2026-300", "DEMO-88", "Riley Chen", "riley@metrodata.demo", "PENDING", "REVIEW_REQUIRED", "HIGH", -20),
    ]
    by_name: dict[str, Vendor] = {}
    for name, reg, tax, contact, email, status, debarment, risk, insurance_offset in vendors:
        vendor = db.scalar(select(Vendor).where(Vendor.name == name))
        if not vendor:
            vendor = Vendor(
                name=name,
                registration_number=reg,
                tax_identifier_masked=tax,
                contact_name=contact,
                contact_email=email,
                status=status,
                debarment_status=debarment,
                risk_rating=risk,
                insurance_expiry=date.today() + timedelta(days=insurance_offset),
            )
            db.add(vendor)
            db.flush()
        by_name[name] = vendor

    seed_rules(db)

    primary_case = db.scalar(select(ProcurementCase).where(ProcurementCase.title == "Parks Asset Management Software Subscription"))
    if not primary_case:
        primary_case = ProcurementCase(
            case_number="PR-2026-0001",
            requestor_id=by_email["requestor@demo.gov"].id,
            department_id=by_code["PARKS"].id,
            vendor_id=by_name["CivicSoft Solutions"].id,
            title="Parks Asset Management Software Subscription",
            business_need="Replace disconnected spreadsheets used to track parks assets and maintenance.",
            description="Cloud-hosted asset management software subscription for parks equipment and facilities.",
            category="SOFTWARE",
            urgency="NORMAL",
            estimated_amount=85000,
            funding_source="Capital Improvement Fund",
            budget_code="PARKS-CIP-2026",
            budget_confirmed=True,
            contract_term="12 months",
            recurring_cost=True,
            procurement_method="COMPETITIVE_BID",
            quotation_count=1,
            conflict_of_interest_disclosed=False,
            conflict_declaration_accepted=True,
            procurement_policy_acknowledged=True,
            requestor_certified=True,
            personal_data_involved=False,
            security_impact=True,
            accessibility_impact=False,
            requested_delivery_date=date.today() + timedelta(days=60),
            status="COMPLIANCE_REVIEW",
            risk_level="HIGH",
            ai_status="AI_PENDING",
            submitted_at=utcnow(),
            assigned_reviewer_id=by_email["reviewer@demo.gov"].id,
        )
        db.add(primary_case)
        db.flush()
        audit(db, case=primary_case, actor=None, event_type="CASE_SEEDED", description="Primary demonstration case seeded.")

    if not db.scalar(select(EvaluationRun.id).where(EvaluationRun.case_id == primary_case.id)):
        run = run_evaluation(db, primary_case, "SEED")
        evaluations = db.scalars(select(RuleEvaluation).where(RuleEvaluation.evaluation_run_id == run.id)).all()
        generate_advisory_review(db, primary_case, run.id, evaluations)

    secondary_cases = [
        ("Approved uniforms purchase", "Public Works uniforms and safety gear.", 7400, "APPROVED", "LOW", by_name["GreenField Equipment"].id, "PUBLIC_WORKS"),
        ("Emergency generator repair", "Urgent repair for backup generator.", 32000, "INFORMATION_REQUIRED", "MEDIUM", by_name["GreenField Equipment"].id, "EMERGENCY"),
        ("Sole-source database migration", "Specialized migration support for legacy database.", 42000, "WAIVER_REVIEW", "HIGH", by_name["CivicSoft Solutions"].id, "IT"),
        ("High-risk analytics pilot", "Analytics pilot with vendor under review.", 96000, "REJECTED", "CRITICAL", by_name["MetroData Services"].id, "FINANCE"),
    ]
    for title, description, amount, status, risk, vendor_id, dept_code in secondary_cases:
        if db.scalar(select(ProcurementCase).where(ProcurementCase.title == title)):
            continue
        case = ProcurementCase(
            case_number=None,
            requestor_id=by_email["requestor@demo.gov"].id,
            department_id=by_code[dept_code].id,
            vendor_id=vendor_id,
            title=title,
            business_need=description,
            description=description,
            category="GOODS_SERVICES",
            estimated_amount=amount,
            funding_source="Demo Fund",
            budget_code=f"{dept_code}-2026",
            budget_confirmed=True,
            procurement_method="COMPETITIVE_BID",
            quotation_count=3,
            conflict_declaration_accepted=True,
            procurement_policy_acknowledged=True,
            requestor_certified=True,
            status=status,
            risk_level=risk,
            ai_status="AI_COMPLETED",
            submitted_at=utcnow(),
        )
        db.add(case)
        db.flush()
        case.case_number = f"PR-2026-{int(case.id.replace('-', '')[:4], 16) % 9000 + 1000}"

    db.commit()
