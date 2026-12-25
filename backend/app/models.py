from pydantic import BaseModel, Field, field_validator


class JobDescriptionInput(BaseModel):
    id: str = Field(default="custom-jd", max_length=100)
    title: str = Field(default="Senior Full-Stack Engineer (AI Platform)", max_length=200)
    min_years_experience: float = Field(default=4.0, ge=0.0, le=30.0)
    required_skills: list[str] = Field(max_length=50)
    preferred_skills: list[str] = Field(default_factory=list, max_length=50)
    raw_text: str = Field(default="", max_length=50_000)


class ScreenTextRequest(BaseModel):
    resume_text: str = Field(min_length=10, max_length=100_000)
    candidate_label: str = Field(default="Uploaded Candidate", max_length=200)
    job_description: JobDescriptionInput | None = None
    anonymize: bool = True

    @field_validator("resume_text")
    @classmethod
    def validate_non_whitespace_resume(cls, value: str) -> str:
        if len(value.strip()) < 10:
            raise ValueError("Resume text must contain at least 10 non-whitespace characters.")
        return value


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
