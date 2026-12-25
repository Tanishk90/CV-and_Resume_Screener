from pydantic import BaseModel, Field


class JobDescriptionInput(BaseModel):
    id: str = "custom-jd"
    title: str = "Senior Full-Stack Engineer (AI Platform)"
    min_years_experience: float = Field(default=4.0, ge=0.0, le=30.0)
    required_skills: list[str]
    preferred_skills: list[str] = Field(default_factory=list)
    raw_text: str = ""


class ScreenTextRequest(BaseModel):
    resume_text: str = Field(min_length=10)
    candidate_label: str = "Uploaded Candidate"
    job_description: JobDescriptionInput | None = None
    anonymize: bool = True


class BatchScreenRequest(BaseModel):
    job_description: JobDescriptionInput | None = None
    anonymize: bool = True


class ExtractedSkill(BaseModel):
    canonical_name: str
    matched_aliases: list[str]
    evidence_snippets: list[str]
    line_numbers: list[int]


class RedactionReport(BaseModel):
    anonymized_applied: bool
    redacted_fields: list[str]
    pii_count: int
    anonymized_text: str


class ScoreComponent(BaseModel):
    name: str
    weight: float
    raw_score: float
    weighted_score: float
    max_weighted_score: float
    formula: str
    details: str


class ScreeningExplanation(BaseModel):
    summary: str
    strengths: list[str]
    gaps: list[str]
    fairness_note: str
    action_items: list[str]
    full_narrative: str


class ScreeningResult(BaseModel):
    candidate_id: str | None = None
    candidate_label: str
    total_score: float
    tier: str
    experience_years: float
    experience_evidence: list[str]
    matched_required: list[str]
    missing_required: list[str]
    matched_preferred: list[str]
    missing_preferred: list[str]
    extracted_skills: list[ExtractedSkill]
    impact_signals: list[str]
    score_breakdown: list[ScoreComponent]
    explanation: ScreeningExplanation
    redaction: RedactionReport
