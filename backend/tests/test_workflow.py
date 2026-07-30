from fastapi.testclient import TestClient

from app.db.session import Base, SessionLocal, engine
from app.main import app
from app.seed import seed_demo_data


def reset_database() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_demo_data(db)


def auth(client: TestClient, email: str) -> dict[str, str]:
    response = client.post("/api/v1/auth/demo-login", json={"email": email, "password": "demo"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def primary_case(client: TestClient, headers: dict[str, str]) -> dict:
    cases = client.get("/api/v1/cases", headers=headers)
    assert cases.status_code == 200
    return next(item for item in cases.json() if item["case_number"] == "PR-2026-0001")


def test_seeded_primary_case_has_rules_and_ai() -> None:
    reset_database()
    with TestClient(app) as client:
        headers = auth(client, "reviewer@demo.gov")
        case = primary_case(client, headers)

        evaluations = client.get(f"/api/v1/cases/{case['id']}/evaluations", headers=headers)
        assert evaluations.status_code == 200
        assert len(evaluations.json()) >= 8
        proc_002 = next(item for item in evaluations.json() if item["rule_code"] == "PROC-002")
        assert proc_002["result"] == "PASS"
        assert "management review is required" in proc_002["reason"]

        ai = client.get(f"/api/v1/cases/{case['id']}/ai-review", headers=headers)
        assert ai.status_code == 200
        assert ai.json()["status"] == "AI_COMPLETED"


def test_reviewer_to_manager_happy_path_generates_evidence_package() -> None:
    reset_database()
    with TestClient(app) as client:
        reviewer_headers = auth(client, "reviewer@demo.gov")
        case = primary_case(client, reviewer_headers)

        recommendation = client.post(
            f"/api/v1/cases/{case['id']}/recommendation",
            headers=reviewer_headers,
            json={"decision": "RECOMMEND_APPROVAL", "comment": "Reviewed for test."},
        )
        assert recommendation.status_code == 200

        manager_headers = auth(client, "manager@demo.gov")
        decision = client.post(
            f"/api/v1/cases/{case['id']}/management-decision",
            headers=manager_headers,
            json={"decision": "APPROVE", "comment": "Approved for test."},
        )
        assert decision.status_code == 200

        package = client.post(f"/api/v1/cases/{case['id']}/evidence-package", headers=manager_headers)
        assert package.status_code == 200
        assert package.json()["filename"].endswith(".pdf")


def test_requestor_cannot_view_manager_queue() -> None:
    reset_database()
    with TestClient(app) as client:
        headers = auth(client, "requestor@demo.gov")
        response = client.get("/api/v1/dashboards/management", headers=headers)
        assert response.status_code == 403
