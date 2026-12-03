from fastapi.testclient import TestClient

from backend.main import app
from backend.app import routes
from backend.app.schemas import GeneratedTestCases, TestCase

client = TestClient(app)


def valid_payload():
    return {
        "requirement_text": "The user must be able to sign in with a registered email and valid password.",
        "module_name": "Authentication",
        "application_type": "Web Application",
        "coverage": "Standard",
        "test_types": ["Positive Testing", "Negative Testing"],
    }


def sample_case():
    return TestCase(
        test_case_id="TEMP",
        requirement_traceability_ref="N/A - AI Suggested (no explicit requirement ID)",
        test_scenario="Verify successful sign-in with valid credentials",
        test_case_description="A registered user submits valid credentials.",
        preconditions="A registered active user exists.",
        test_steps="1. Open sign-in page.\n2. Enter valid credentials.\n3. Submit.",
        test_data="Registered test account credentials",
        expected_results="The user is authenticated and redirected to the expected landing page.",
        priority="High",
        priority_explanation="Authentication is a critical access path.",
        test_type="Positive Testing",
        educational_why_note="Positive testing verifies the expected successful flow.",
    )


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_generate_requires_minimum_requirement_length():
    payload = valid_payload()
    payload["requirement_text"] = "Too short"
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 422


def test_generate_returns_503_without_api_key(monkeypatch):
    monkeypatch.setattr(routes, "generate_test_cases", lambda payload: (_ for _ in ()).throw(routes.GeminiNotConfiguredError()))
    response = client.post("/api/generate", json=valid_payload())
    assert response.status_code == 503


def test_generate_returns_twelve_field_cases(monkeypatch):
    monkeypatch.setattr(
        routes,
        "generate_test_cases",
        lambda payload: (GeneratedTestCases(test_cases=[sample_case()]), "test-model"),
    )
    response = client.post("/api/generate", json=valid_payload())
    assert response.status_code == 200
    data = response.json()
    assert data["mode"] == "gemini"
    assert data["model"] == "test-model"
    assert len(data["test_cases"][0]) == 12
    assert data["test_cases"][0]["test_case_id"] == "TC-001"
