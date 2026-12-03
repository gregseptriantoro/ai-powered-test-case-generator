from fastapi import APIRouter, HTTPException
from backend.app.schemas import GenerateRequest, GenerateResponse, TestCase

router = APIRouter()
MIN_CHARS, MAX_CHARS = 30, 15000

@router.get('/health')
def health():
    return {'status': 'ok', 'service': 'test-case-generator-api', 'version': '0.1.0'}

@router.post('/validate')
def validate(payload: GenerateRequest):
    text = payload.requirement_text.strip()
    errors = []
    if len(text) < MIN_CHARS: errors.append(f'Minimum {MIN_CHARS} characters required.')
    if len(text) > MAX_CHARS: errors.append(f'Maximum {MAX_CHARS} characters allowed.')
    return {'valid': not errors, 'errors': errors, 'character_count': len(text)}

@router.post('/risks')
def risks(payload: GenerateRequest):
    text = payload.requirement_text.lower()
    vague = [term for term in ['fast', 'quick', 'user-friendly', 'etc.'] if term in text]
    results = []
    if vague: results.append({'category':'Ambiguous requirement','description':'Potentially subjective wording: '+', '.join(vague),'suggestion':'Replace vague wording with measurable acceptance criteria.'})
    if not any(word in text for word in ['must','shall','when','then']): results.append({'category':'Acceptance criteria','description':'No explicit acceptance-condition wording detected by this simple heuristic.','suggestion':'Describe conditions and expected system behavior.'})
    return {'risks': results}

@router.post('/generate', response_model=GenerateResponse)
def generate(payload: GenerateRequest):
    text = payload.requirement_text.strip()
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS: raise HTTPException(422, detail=f'Requirement must be {MIN_CHARS}-{MAX_CHARS} characters.')
    cases=[]
    for i, kind in enumerate(payload.test_types[:3],1):
        cases.append(TestCase(test_case_id=f'TC-DEMO-{i:03d}', requirement_traceability_ref='N/A - AI Suggested (demo placeholder)', test_scenario=f'Verify {payload.module_name or "General"} using {kind.lower()}', test_case_description='Demonstration placeholder. Replace with requirement-derived content after Gemini integration.', preconditions='Application is available and tester has required access.', test_steps='1. Open the feature.\\n2. Perform the relevant action.\\n3. Observe the response.', test_data='Use approved non-production test data.', expected_results='The application follows the explicit acceptance criteria.', priority='Medium', priority_explanation='Demo default only; real priority requires impact, likelihood, and business-risk assessment.', test_type=kind, educational_why_note='Placeholder for UI/API testing only; not an approved test case.'))
    return GenerateResponse(mode='demo', notice='Demo output only. Gemini is not connected; review and replace these placeholders.', test_cases=cases)
