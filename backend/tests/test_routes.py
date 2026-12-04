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


def test_validate_accepts_requirement_at_minimum_length():
    payload = valid_payload()
    payload["requirement_text"] = "x" * 30
    response = client.post("/api/validate", json=payload)
    assert response.status_code == 200
    assert response.json() == {
        "valid": True,
        "errors": [],
        "character_count": 30,
    }


def test_validate_rejects_requirement_shorter_than_minimum():
    payload = valid_payload()
    payload["requirement_text"] = "x" * 29
    response = client.post("/api/validate", json=payload)
    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert "Minimum 30 characters required." in response.json()["errors"]


def test_validate_rejects_whitespace_only_requirement():
    payload = valid_payload()
    payload["requirement_text"] = " " * 40
    response = client.post("/api/validate", json=payload)
    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert response.json()["character_count"] == 0


def test_generate_requires_minimum_requirement_length():
    payload = valid_payload()
    payload["requirement_text"] = "Too short"
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 422


def test_generate_rejects_requirement_over_maximum_length():
    payload = valid_payload()
    payload["requirement_text"] = "x" * 15001
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 422


def test_generate_rejects_empty_test_type_selection():
    payload = valid_payload()
    payload["test_types"] = []
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 422


def test_generate_rejects_unsupported_application_type():
    payload = valid_payload()
    payload["application_type"] = "Desktop Application"
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 422


def test_generate_returns_503_without_api_key(monkeypatch):
    monkeypatch.setattr(
        routes,
        "generate_test_cases",
        lambda payload: (_ for _ in ()).throw(routes.GeminiNotConfiguredError()),
    )
    response = client.post("/api/generate", json=valid_payload())
    assert response.status_code == 503
    assert "GEMINI_API_KEY" in response.json()["detail"]


def test_generate_returns_sanitized_502_on_provider_failure(monkeypatch):
    monkeypatch.setattr(
        routes,
        "generate_test_cases",
        lambda payload: (_ for _ in ()).throw(routes.GeminiGenerationError("private provider detail")),
    )
    response = client.post("/api/generate", json=valid_payload())
    assert response.status_code == 502
    assert response.json()["detail"] == (
        "AI generation failed. Check backend configuration and Gemini model availability, then try again."
    )
    assert "private provider detail" not in response.text


def test_generate_returns_twelve_field_cases_and_sequential_ids(monkeypatch):
    second_case = sample_case()
    second_case.test_case_id = "TEMP-2"
    monkeypatch.setattr(
        routes,
        "generate_test_cases",
        lambda payload: (GeneratedTestCases(test_cases=[sample_case(), second_case]), "gemini-3.5-flash"),
    )
    response = client.post("/api/generate", json=valid_payload())
    assert response.status_code == 200
    data = response.json()
    assert data["mode"] == "gemini"
    assert data["model"] == "gemini-3.5-flash"
    assert len(data["test_cases"]) == 2
    assert len(data["test_cases"][0]) == 12
    assert data["test_cases"][0]["test_case_id"] == "TC-001"
    assert data["test_cases"][1]["test_case_id"] == "TC-002"
    assert "human" in data["notice"].lower()


def test_generate_rejects_unselected_test_types(monkeypatch):
    unexpected_case_data = sample_case().model_dump()
    unexpected_case_data["test_type"] = "Edge Case Testing"
    unexpected_case = TestCase(**unexpected_case_data)
    monkeypatch.setattr(
        routes,
        "generate_test_cases",
        lambda payload: (GeneratedTestCases(test_cases=[unexpected_case]), "gemini-3.5-flash"),
    )
    response = client.post("/api/generate", json=valid_payload())
    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Gemini returned test cases outside the selected test types. Please try generating again."
    )


def test_risks_detects_vague_wording():
    payload = valid_payload()
    payload["requirement_text"] = (
        "The user must sign in quickly and the page should be user-friendly."
    )
    response = client.post("/api/risks", json=payload)
    assert response.status_code == 200
    risks = response.json()["risks"]
    assert any(item["category"] == "Ambiguous requirement" for item in risks)


def test_risks_reports_missing_acceptance_condition_wording():
    payload = valid_payload()
    payload["requirement_text"] = "A sign-in page is available for registered users."
    response = client.post("/api/risks", json=payload)
    assert response.status_code == 200
    assert any(item["category"] == "Acceptance criteria" for item in response.json()["risks"])
