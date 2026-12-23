from pydantic import BaseModel, ConfigDict
from typing import List, Literal, Optional


class Asset(BaseModel):
    # Groq's strict JSON mode requires additionalProperties to be false.
    model_config = ConfigDict(extra="forbid")

    title: str
    description: str
    claims: List[str]
    target_audience: Optional[str]


class Review(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["Approved", "Changes Required"]
    required_changes: List[str]
    recommendations: List[str]


class FinalSummary(BaseModel):
    overall_decision: str
    marketing: Review
    brand: Review
    compliance: Review
