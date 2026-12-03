from typing import Literal

from pydantic import BaseModel, Field

TestType = Literal[
    "Positive Testing",
    "Negative Testing",
    "Boundary Value Analysis",
    "Equivalence Partitioning",
    "Edge Case Testing",
    "Validation Testing",
]


class GenerateRequest(BaseModel):
    requirement_text: str = Field(min_length=1, max_length=15000)
    module_name: str | None = Field(default=None, max_length=120)
    application_type: Literal["Web Application", "Mobile Application", "REST API"] = "Web Application"
    coverage: Literal["Standard", "Comprehensive"] = "Standard"
    test_types: list[TestType] = Field(min_length=1, max_length=6)


class TestCase(BaseModel):
    test_case_id: str
    requirement_traceability_ref: str
    test_scenario: str
    test_case_description: str
    preconditions: str
    test_steps: str
    test_data: str
    expected_results: str
    priority: Literal["Critical", "High", "Medium", "Low"]
    priority_explanation: str
    test_type: TestType
    educational_why_note: str


class GeneratedTestCases(BaseModel):
    test_cases: list[TestCase] = Field(min_length=1)


class GenerateResponse(BaseModel):
    mode: Literal["gemini"]
    notice: str
    model: str
    test_cases: list[TestCase]
