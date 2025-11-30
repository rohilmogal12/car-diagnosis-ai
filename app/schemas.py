from pydantic import BaseModel
from typing import List, Optional

class DiagnosisRequest(BaseModel):
    text: str
    car_make: Optional[str] = None
    car_model: Optional[str] = None
    year: Optional[int] = None
    prefer_metric: Optional[bool] = True

class Issue(BaseModel):
    id: str
    title: str
    confidence: float
    severity: str
    safe_to_drive: str
    recommended_actions: List[str]
    estimated_repair_eur: str
    notes: str

class DiagnosisResponse(BaseModel):
    input_text: str
    extracted_symptoms: List[str]
    matched_issues: List[Issue]
    overall_severity: str
    overall_safety: str
    llm_explanation: str
