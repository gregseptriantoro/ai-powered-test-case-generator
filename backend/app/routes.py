from fastapi import APIRouter, HTTPException

try:
    from backend.app.gemini_service import (
        GeminiGenerationError,
        GeminiNotConfiguredError,
        generate_test_cases,
    )
    from backend.app.schemas import GenerateRequest, GenerateResponse
except ModuleNotFoundError:
    from app.gemini_service import (
        GeminiGenerationError,
        GeminiNotConfiguredError,
        generate_test_cases,
    )
    from app.schemas import GenerateRequest, GenerateResponse

router = APIRouter()
MIN_CHARS, MAX_CHARS = 30, 15000


@router.get("/health")
def health():
    return {"status": "ok", "service": "test-case-generator-api", "version": "0.2.0"}


@router.post("/validate")
def validate(payload: GenerateRequest):
    text = payload.requirement_text.strip()
    errors = []
    if len(text) < MIN_CHARS:
        errors.append(f"Minimum {MIN_CHARS} characters required.")
    if len(text) > MAX_CHARS:
        errors.append(f"Maximum {MAX_CHARS} characters allowed.")
    return {"valid": not errors, "errors": errors, "character_count": len(text)}


@router.post("/risks")
def risks(payload: GenerateRequest):
    text = payload.requirement_text.lower()
    vague = [term for term in ["fast", "quick", "user-friendly", "etc."] if term in text]
    results = []
    if vague:
        results.append({"category": "Ambiguous requirement", "description": "Potentially subjective wording: " + ", ".join(vague), "suggestion": "Replace vague wording with measurable acceptance criteria."})
    if not any(word in text for word in ["must", "shall", "when", "then"]):
        results.append({"category": "Acceptance criteria", "description": "No explicit acceptance-condition wording detected by this simple heuristic.", "suggestion": "Describe conditions and expected system behavior."})
    return {"risks": results}


@router.post("/generate", response_model=GenerateResponse)
def generate(payload: GenerateRequest):
    text = payload.requirement_text.strip()
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        raise HTTPException(status_code=422, detail=f"Requirement must be {MIN_CHARS}-{MAX_CHARS} characters.")
    try:
        generated, model = generate_test_cases(payload)
    except GeminiNotConfiguredError:
        raise HTTPException(status_code=503, detail="Gemini is not configured. Add GEMINI_API_KEY to the backend environment.")
    except GeminiGenerationError:
        raise HTTPException(status_code=502, detail="AI generation failed. Check backend configuration and Gemini model availability, then try again.")

    selected_types = set(payload.test_types)
    unexpected_types = sorted({case.test_type for case in generated.test_cases if case.test_type not in selected_types})
    if unexpected_types:
        raise HTTPException(
            status_code=502,
            detail="Gemini returned test cases outside the selected test types. Please try generating again.",
        )

    for index, case in enumerate(generated.test_cases, start=1):
        case.test_case_id = f"TC-{index:03d}"

    return GenerateResponse(
        mode="gemini",
        notice="AI-generated draft. Review traceability, assumptions, priorities, and expected results before approval.",
        model=model,
        test_cases=generated.test_cases,
    )
