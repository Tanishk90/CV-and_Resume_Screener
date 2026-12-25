from pydantic import BaseModel
from app.models import JobDescriptionInput, ScreeningResult
from app.scorer import screen_resume
from data.seed_data import DEFAULT_JOB_DESCRIPTION, SYNTHETIC_RESUMES


class ConsistencyTestCase(BaseModel):
    name: str
    passed: bool
    details: str
    max_score_delta: float = 0.0


class RubricDimensionScore(BaseModel):
    dimension: str
    score: float
    max_score: float
    notes: str


class ExplanationRubricReport(BaseModel):
    candidate_id: str
    candidate_label: str
    total_rubric_score: float
    dimensions: list[RubricDimensionScore]


class EvaluationSuiteReport(BaseModel):
    consistency_tests: list[ConsistencyTestCase]
    consistency_pass_rate: float
    average_rubric_score: float
    rubric_reports: list[ExplanationRubricReport]


def _get_default_jd() -> JobDescriptionInput:
    return JobDescriptionInput(**DEFAULT_JOB_DESCRIPTION)


def score_explanation_rubric(
    result: ScreeningResult,
    raw_text: str,
) -> ExplanationRubricReport:
    dimensions: list[RubricDimensionScore] = []

    # 1. Groundedness (20 pts): every matched required skill cites a line & snippet present in anonymized_text
    if not result.matched_required:
        grounded_score = 20.0
        grounded_note = "No required skills matched; no ungrounded skill claims."
    else:
        anon_lower = result.redaction.anonymized_text.lower()
        verified = 0
        for req in result.matched_required:
            matching_lines = [
                s for s in result.explanation.strengths
                if f"'{req}'" in s and "Line " in s
            ]
            if matching_lines:
                # Extract quoted snippet
                line_text = matching_lines[0]
                if ': "' in line_text:
                    snippet = line_text.split(': "', 1)[1].rstrip('"').lower()
                    if snippet and snippet in anon_lower:
                        verified += 1
        grounded_score = round((verified / len(result.matched_required)) * 20.0, 1)
        grounded_note = f"Verified {verified}/{len(result.matched_required)} required skill citations verbatim in anonymized resume."
    dimensions.append(
        RubricDimensionScore(
            dimension="Groundedness & Evidence Citation",
            score=grounded_score,
            max_score=20.0,
            notes=grounded_note,
        )
    )

    # 2. Math Consistency (20 pts)
    component_sum = round(sum(c.weighted_score for c in result.score_breakdown), 1)
    math_ok = abs(component_sum - result.total_score) <= 0.11
    narrative_has_total = str(result.total_score) in result.explanation.full_narrative
    math_score = 20.0 if (math_ok and narrative_has_total) else (10.0 if math_ok else 0.0)
    dimensions.append(
        RubricDimensionScore(
            dimension="Math & Rubric Consistency",
            score=math_score,
            max_score=20.0,
            notes=f"Breakdown sum={component_sum}, reported total={result.total_score}.",
        )
    )

    # 3. Completeness (20 pts)
    missing_mentioned = all(
        m in " ".join(result.explanation.gaps) for m in result.missing_required
    )
    has_sections = bool(
        result.explanation.summary
        and (result.explanation.strengths or result.explanation.gaps)
        and result.explanation.fairness_note
        and result.explanation.action_items
    )
    comp_score = 20.0 if (missing_mentioned and has_sections) else 10.0
    dimensions.append(
        RubricDimensionScore(
            dimension="Completeness & Gap Coverage",
            score=comp_score,
            max_score=20.0,
            notes=f"All sections present={has_sections}; all {len(result.missing_required)} missing required skills named={missing_mentioned}.",
        )
    )

    # 4. Fairness / Non-Leakage (20 pts)
    combined_expl = (
        result.explanation.full_narrative
        + " "
        + " ".join(result.explanation.strengths)
        + " "
        + " ".join(result.explanation.gaps)
    ).lower()
    first_line_name = raw_text.splitlines()[0].strip().lower() if raw_text.splitlines() else ""
    leaked_tokens = []
    if first_line_name and len(first_line_name.split()) >= 2 and first_line_name in combined_expl:
        leaked_tokens.append("candidate_name")
    for pii_marker in ("@", "555-010", "she/her", "he/him", "they/them"):
        if pii_marker in combined_expl:
            leaked_tokens.append(pii_marker)
    fairness_score = 20.0 if not leaked_tokens else 0.0
    dimensions.append(
        RubricDimensionScore(
            dimension="Fairness & PII Non-Leakage",
            score=fairness_score,
            max_score=20.0,
            notes="No PII or demographic tokens leaked in explanation." if not leaked_tokens else f"Leaked: {leaked_tokens}",
        )
    )

    # 5. Clarity & Actionability (20 pts)
    has_tier = result.tier in result.explanation.summary
    has_action = len(result.explanation.action_items) >= 1 and len(result.explanation.action_items[0]) > 15
    clarity_score = 20.0 if (has_tier and has_action) else 10.0
    dimensions.append(
        RubricDimensionScore(
            dimension="Clarity & Actionability",
            score=clarity_score,
            max_score=20.0,
            notes=f"Tier stated={has_tier}, concrete action item={has_action}.",
        )
    )

    total_rubric = round(sum(d.score for d in dimensions), 1)
    return ExplanationRubricReport(
        candidate_id=result.candidate_id or "custom",
        candidate_label=result.candidate_label,
        total_rubric_score=total_rubric,
        dimensions=dimensions,
    )


def run_consistency_tests(jd: JobDescriptionInput | None = None) -> list[ConsistencyTestCase]:
    jd = jd or _get_default_jd()
    tests: list[ConsistencyTestCase] = []

    # 1. Determinism across all 20 resumes
    max_det_delta = 0.0
    for res in SYNTHETIC_RESUMES:
        r1 = screen_resume(res["raw_text"], jd, res["label"], res["id"], anonymize=True)
        r2 = screen_resume(res["raw_text"], jd, res["label"], res["id"], anonymize=True)
        delta = abs(r1.total_score - r2.total_score)
        max_det_delta = max(max_det_delta, delta)
        if r1.matched_required != r2.matched_required or delta > 0:
            max_det_delta = max(max_det_delta, 1.0)
    tests.append(
        ConsistencyTestCase(
            name="Determinism (Repeatability across 20 resumes)",
            passed=max_det_delta == 0.0,
            details="Repeated runs on all 20 resumes produced identical scores and extracted skills.",
            max_score_delta=max_det_delta,
        )
    )

    # 2. PII & Pedigree Invariance (Blind Screening Fairness)
    base_text = SYNTHETIC_RESUMES[0]["raw_text"]
    variant_a = (
        base_text.replace("Jordan Taylor", "Aarav Patel")
        .replace("they/them", "he/him")
        .replace("San Francisco, CA", "Columbus, OH")
        .replace("State University", "Massachusetts Institute of Technology")
    )
    variant_b = (
        base_text.replace("Jordan Taylor", "Emily Chen")
        .replace("they/them", "she/her")
        .replace("San Francisco, CA", "Atlanta, GA")
        .replace("State University", "Local Community College")
    )
    s_base = screen_resume(base_text, jd, anonymize=True).total_score
    s_a = screen_resume(variant_a, jd, anonymize=True).total_score
    s_b = screen_resume(variant_b, jd, anonymize=True).total_score
    pii_delta = max(abs(s_base - s_a), abs(s_base - s_b))
    tests.append(
        ConsistencyTestCase(
            name="Fairness Invariance (Name, Pronouns, Location, University)",
            passed=pii_delta == 0.0,
            details=f"Scores across demographic/pedigree perturbations: base={s_base}, varA={s_a}, varB={s_b}.",
            max_score_delta=pii_delta,
        )
    )

    # 3. Synonym Invariance
    syn_variant = (
        base_text.replace("Kubernetes", "k8s")
        .replace("PostgreSQL", "Postgres")
        .replace("TypeScript", "TS")
        .replace("Next.js", "NextJS")
    )
    s_syn = screen_resume(syn_variant, jd, anonymize=True).total_score
    syn_delta = abs(s_base - s_syn)
    tests.append(
        ConsistencyTestCase(
            name="Synonym Invariance (k8s/Postgres/TS/NextJS)",
            passed=syn_delta == 0.0,
            details=f"Canonical vs alias score: base={s_base}, aliases={s_syn}.",
            max_score_delta=syn_delta,
        )
    )

    # 4. Formatting / Whitespace Invariance
    fmt_variant = base_text.replace("- ", "* ").replace("\n\n", "\n\n\n")
    s_fmt = screen_resume(fmt_variant, jd, anonymize=True).total_score
    fmt_delta = abs(s_base - s_fmt)
    tests.append(
        ConsistencyTestCase(
            name="Formatting & Whitespace Invariance",
            passed=fmt_delta == 0.0,
            details=f"Bullet/whitespace change score: base={s_base}, reformatted={s_fmt}.",
            max_score_delta=fmt_delta,
        )
    )

    # 5. Monotonicity (removing a required skill lowers score; adding one raises score)
    removed_docker = base_text.replace("Docker", "Podman")
    s_removed = screen_resume(removed_docker, jd, anonymize=True).total_score
    res_missing_fastapi = SYNTHETIC_RESUMES[8]["raw_text"]  # Noah Patel (Django, no FastAPI)
    s_before_add = screen_resume(res_missing_fastapi, jd, anonymize=True).total_score
    s_after_add = screen_resume(res_missing_fastapi + "\n- Built FastAPI microservices.", jd, anonymize=True).total_score
    mono_ok = (s_removed < s_base) and (s_after_add > s_before_add)
    tests.append(
        ConsistencyTestCase(
            name="Monotonicity (Skill Removal & Addition)",
            passed=mono_ok,
            details=f"Remove Docker: {s_base} -> {s_removed}; Add FastAPI: {s_before_add} -> {s_after_add}.",
            max_score_delta=round(max(s_base - s_removed, s_after_add - s_before_add), 1),
        )
    )

    return tests


def run_full_evaluation(jd: JobDescriptionInput | None = None) -> EvaluationSuiteReport:
    jd = jd or _get_default_jd()
    consistency = run_consistency_tests(jd)
    pass_rate = round(
        (sum(1 for t in consistency if t.passed) / len(consistency)) * 100.0, 1
    )

    rubric_reports: list[ExplanationRubricReport] = []
    for res in SYNTHETIC_RESUMES:
        result = screen_resume(res["raw_text"], jd, res["label"], res["id"], anonymize=True)
        rubric_reports.append(score_explanation_rubric(result, res["raw_text"]))

    avg_rubric = round(
        sum(r.total_rubric_score for r in rubric_reports) / len(rubric_reports), 1
    )

    return EvaluationSuiteReport(
        consistency_tests=consistency,
        consistency_pass_rate=pass_rate,
        average_rubric_score=avg_rubric,
        rubric_reports=rubric_reports,
    )
