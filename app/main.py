from fastapi import FastAPI, HTTPException
from pydantic import ValidationError
from .schemas import DiagnosisRequest, DiagnosisResponse, Issue
from .parser import extract_keywords
from .rules import match_faults, aggregate_severity, aggregate_safety
from .llm_engine import call_llm
from dotenv import load_dotenv
import asyncio
from concurrent.futures import ThreadPoolExecutor
load_dotenv()


app = FastAPI(title="Vehicle Diagnosis using local LLM")

# Thread pool for running synchronous LLM calls
executor = ThreadPoolExecutor(max_workers=2)

@app.post("/diagnose", response_model=DiagnosisResponse)
async def diagnose(req: DiagnosisRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Please provide symptom description text.")
    # 1. Extract symptoms
    keywords = extract_keywords(text)
    # 2. Match faults
    matches = match_faults(keywords)
    # 3. Aggregate severity & safety
    overall_severity = aggregate_severity(matches)
    overall_safety = aggregate_safety(matches)
    # 4. Call LLM to produce explanation + steps (run in thread pool to avoid blocking)
    loop = asyncio.get_event_loop()
    llm_out = await loop.run_in_executor(executor, call_llm, text, matches)
    # 5. Build matched_issues list
    matched_issues = []
    for m in matches:
        issue = Issue(
            id=m.get("id"),
            title=m.get("title"),
            confidence=m.get("match_score", 0.0),
            severity=m.get("severity", "Unknown"),
            safe_to_drive=m.get("safe_to_drive","Unknown"),
            recommended_actions=[a.strip() for a in (m.get("notes") or "").split(".") if a.strip()],
            estimated_repair_eur=m.get("repair_estimate_eur","Unknown"),
            notes=m.get("notes","")
        )
        matched_issues.append(issue)
    # 6. Construct response
    resp = DiagnosisResponse(
        input_text=text,
        extracted_symptoms=keywords,
        matched_issues=matched_issues,
        overall_severity=overall_severity,
        overall_safety=overall_safety,
        llm_explanation=llm_out.get("llm_explanation","")
    )
    return resp

@app.get("/")
def root():
    return {"status":"ok","message":"Vehicle Diagnosis using local LLM"}

@app.get("/health")
async def health():
    """Health check endpoint that verifies Ollama connectivity."""
    from .llm_engine import check_ollama_connection, OLLAMA_MODEL
    ollama_ready = check_ollama_connection(force_check=True)
    return {
        "status": "ok" if ollama_ready else "degraded",
        "ollama_ready": ollama_ready,
        "ollama_model": OLLAMA_MODEL,
        "message": "Ollama is ready" if ollama_ready else "Ollama is not available - LLM features will be limited"
    }
