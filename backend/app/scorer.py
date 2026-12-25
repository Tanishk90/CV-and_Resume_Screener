from app.anonymizer import anonymize_resume
from app.extractor import (
    canonicalize_skill,
    extract_experience,
    extract_impact_signals,
    extract_skills,
)
from app.models import (
    JobDescriptionInput,
    ScoreComponent,
    ScreeningExplanation,
    ScreeningResult,
)

WEIGHTS = {
    "required_skills": 50.0,
    "experience": 20.0,
    "preferred_skills": 20.0,
    "impact_rigor": 10.0,
}


def _assign_tier(score: float) -> str:
    if score >= 80.0:
        return "Strong Match"
    if score >= 60.0:
        return "Good Match"
    if score >= 40.0:
        return "Partial / Adjacent Match"
    return "Weak Match"


def screen_resume(
    raw_text: str,
    job_description: JobDescriptionInput,
    candidate_label: str = "Uploaded Candidate",
    candidate_id: str | None = None,
    anonymize: bool = True,
) -> ScreeningResult:
    # 1. Fair Blind Screening: redact PII & educational pedigree before extraction/scoring
    redaction = anonymize_resume(raw_text, enabled=anonymize)
    scoring_text = redaction.anonymized_text

    # 2. Canonicalize JD requirements
    req_skills = list(dict.fromkeys(canonicalize_skill(s) for s in job_description.required_skills))
    pref_skills = list(dict.fromkeys(canonicalize_skill(s) for s in job_description.preferred_skills))
    all_jd_skills = req_skills + pref_skills

    # 3. Extract skills, experience, and impact signals from anonymized text
    extracted = extract_skills(scoring_text, extra_skills=all_jd_skills)
    extracted_map = {s.canonical_name: s for s in extracted}

    matched_required = [s for s in req_skills if s in extracted_map]
    missing_required = [s for s in req_skills if s not in extracted_map]
    matched_preferred = [s for s in pref_skills if s in extracted_map]
    missing_preferred = [s for s in pref_skills if s not in extracted_map]

    exp_years, exp_evidence = extract_experience(scoring_text)
    impact_signals = extract_impact_signals(scoring_text)

    # 4. Transparent Rubric Scoring
    req_ratio = (len(matched_required) / len(req_skills)) if req_skills else 1.0
    req_weighted = round(req_ratio * WEIGHTS["required_skills"], 1)

    if job_description.min_years_experience > 0:
        exp_ratio = min(exp_years / job_description.min_years_experience, 1.0)
    else:
        exp_ratio = 1.0
    exp_weighted = round(exp_ratio * WEIGHTS["experience"], 1)

    pref_ratio = (len(matched_preferred) / len(pref_skills)) if pref_skills else 1.0
    pref_weighted = round(pref_ratio * WEIGHTS["preferred_skills"], 1)

    impact_ratio = min(len(impact_signals) / 4.0, 1.0)
    impact_weighted = round(impact_ratio * WEIGHTS["impact_rigor"], 1)

    total_score = round(req_weighted + exp_weighted + pref_weighted + impact_weighted, 1)
    tier = _assign_tier(total_score)

    score_breakdown = [
        ScoreComponent(
            name="Required Skills",
            weight=WEIGHTS["required_skills"],
            raw_score=round(req_ratio * 100, 1),
            weighted_score=req_weighted,
            max_weighted_score=WEIGHTS["required_skills"],
            formula=f"({len(matched_required)} / {len(req_skills) or 1}) * {WEIGHTS['required_skills']:.0f}",
            details=f"Matched {len(matched_required)} of {len(req_skills)} required skills: {', '.join(matched_required) or 'None'}.",
        ),
        ScoreComponent(
            name="Experience Fit",
            weight=WEIGHTS["experience"],
            raw_score=round(exp_ratio * 100, 1),
            weighted_score=exp_weighted,
            max_weighted_score=WEIGHTS["experience"],
            formula=f"min({exp_years:.1f} / {job_description.min_years_experience:.1f}, 1.0) * {WEIGHTS['experience']:.0f}",
            details=f"Extracted {exp_years:.1f} years vs {job_description.min_years_experience:.1f} years minimum.",
        ),
        ScoreComponent(
            name="Preferred Skills",
            weight=WEIGHTS["preferred_skills"],
            raw_score=round(pref_ratio * 100, 1),
            weighted_score=pref_weighted,
            max_weighted_score=WEIGHTS["preferred_skills"],
            formula=f"({len(matched_preferred)} / {len(pref_skills) or 1}) * {WEIGHTS['preferred_skills']:.0f}",
            details=f"Matched {len(matched_preferred)} of {len(pref_skills)} preferred skills: {', '.join(matched_preferred) or 'None'}.",
        ),
        ScoreComponent(
            name="Impact & Engineering Rigor",
            weight=WEIGHTS["impact_rigor"],
            raw_score=round(impact_ratio * 100, 1),
            weighted_score=impact_weighted,
            max_weighted_score=WEIGHTS["impact_rigor"],
            formula=f"min({len(impact_signals)} / 4, 1.0) * {WEIGHTS['impact_rigor']:.0f}",
            details=f"Found {len(impact_signals)} quantified impact or testing rigor signals.",
        ),
    ]

    # 5. Grounded, Auditable Explanation
    strengths: list[str] = []
    for skill in matched_required:
        sk = extracted_map[skill]
        snippet = sk.evidence_snippets[0] if sk.evidence_snippets else ""
        line_ref = f"Line {sk.line_numbers[0]}" if sk.line_numbers else "Resume"
        strengths.append(
            f"Required skill '{skill}' verified via [{', '.join(sk.matched_aliases)}] at {line_ref}: \"{snippet}\""
        )
    if matched_preferred:
        pref_refs = []
        for skill in matched_preferred:
            sk = extracted_map[skill]
            line_ref = f"Line {sk.line_numbers[0]}" if sk.line_numbers else "Resume"
            pref_refs.append(f"{skill} ({line_ref})")
        strengths.append(f"Preferred skills matched: {', '.join(pref_refs)}.")
    if exp_years >= job_description.min_years_experience:
        ev = exp_evidence[0] if exp_evidence else f"{exp_years:.1f} years"
        strengths.append(f"Meets experience threshold ({exp_years:.1f} yrs >= {job_description.min_years_experience:.1f} yrs): {ev}")
    if impact_signals:
        strengths.append(f"Demonstrates engineering impact/rigor ({len(impact_signals)} signals), e.g. {impact_signals[0]}")

    gaps: list[str] = []
    if missing_required:
        gaps.append(f"Missing required skills: {', '.join(missing_required)}.")
    if missing_preferred:
        gaps.append(f"Missing preferred skills: {', '.join(missing_preferred)}.")
    if exp_years < job_description.min_years_experience:
        gaps.append(
            f"Experience ({exp_years:.1f} yrs) is below the {job_description.min_years_experience:.1f}-year target."
        )
    if not impact_signals:
        gaps.append("No quantified impact metrics (e.g., latency, uptime, %) or automated testing signals detected.")

    action_items: list[str] = []
    if missing_required:
        action_items.append(
            f"Probe depth in {', '.join(missing_required)} or assess transferability from adjacent stack."
        )
    elif tier == "Strong Match":
        action_items.append("Advance to technical architecture & system design interview.")
    if exp_years < job_description.min_years_experience and not missing_required:
        action_items.append("Evaluate scope/ownership depth to see if strong skills offset slightly lower tenure.")
    if not action_items:
        action_items.append("Review transferable experience against role priorities before advancing.")

    fairness_note = (
        f"Blind screening active: redacted {redaction.pii_count} PII/pedigree item(s) "
        f"({', '.join(redaction.redacted_fields) or 'none present'}). "
        "Scoring is 100% deterministic based solely on extracted skills, experience, and impact evidence."
        if anonymize
        else "Blind screening disabled for this run; scoring still uses only extracted skills, experience, and impact."
    )

    summary = (
        f"{tier} ({total_score}/100) for {job_description.title}: "
        f"{len(matched_required)}/{len(req_skills)} required skills, "
        f"{len(matched_preferred)}/{len(pref_skills)} preferred skills, "
        f"{exp_years:.1f} yrs experience."
    )

    full_narrative = (
        f"{summary}\n\n"
        f"Score Math: Required Skills ({req_weighted}/{WEIGHTS['required_skills']:.0f}) + "
        f"Experience ({exp_weighted}/{WEIGHTS['experience']:.0f}) + "
        f"Preferred Skills ({pref_weighted}/{WEIGHTS['preferred_skills']:.0f}) + "
        f"Impact & Rigor ({impact_weighted}/{WEIGHTS['impact_rigor']:.0f}) = {total_score}/100.\n\n"
        f"Fairness: {fairness_note}"
    )

    explanation = ScreeningExplanation(
        summary=summary,
        strengths=strengths,
        gaps=gaps,
        fairness_note=fairness_note,
        action_items=action_items,
        full_narrative=full_narrative,
    )

    return ScreeningResult(
        candidate_id=candidate_id,
        candidate_label=candidate_label,
        total_score=total_score,
        tier=tier,
        experience_years=exp_years,
        experience_evidence=exp_evidence,
        matched_required=matched_required,
        missing_required=missing_required,
        matched_preferred=matched_preferred,
        missing_preferred=missing_preferred,
        extracted_skills=extracted,
        impact_signals=impact_signals,
        score_breakdown=score_breakdown,
        explanation=explanation,
        redaction=redaction,
    )
