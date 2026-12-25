from datetime import datetime
from functools import lru_cache
import re
from app.models import ExtractedSkill

# Canonical skill -> list of aliases (matched case-insensitively with safe boundaries unless noted)
SKILL_TAXONOMY: dict[str, list[str]] = {
    "Python": ["python", "python3", "py"],
    "TypeScript": ["typescript", "ts"],
    "JavaScript": ["javascript", "js", "ecmascript"],
    "React": ["react", "reactjs", "react.js"],
    "Next.js": ["next.js", "nextjs", "next js"],
    "FastAPI": ["fastapi", "fast api"],
    "PostgreSQL": ["postgresql", "postgres", "pgvector", "psql"],
    "SQL": ["sql", "sqlite", "mysql", "oracle db"],
    "Docker": ["docker", "docker compose", "dockerfile", "dockerized"],
    "Kubernetes": ["kubernetes", "k8s", "eks", "gke"],
    "AWS": ["aws", "amazon web services", "ecs", "s3", "rds", "lambda"],
    "Redis": ["redis"],
    "CI/CD": ["ci/cd", "github actions", "jenkins", "gitlab ci"],
    "NLP": ["nlp", "llm", "rag", "retrieval-augmented generation", "natural language processing"],
    "Testing": ["pytest", "jest", "vitest", "playwright", "automated testing", "unit and integration tests"],
    "Django": ["django", "django rest framework"],
    "Flask": ["flask"],
    "Node.js": ["node.js", "nodejs", "nestjs", "express"],
    "Java": ["java", "spring boot"],
    "Go": ["golang", "Go"],
    "C++": ["c++", "cpp"],
    "C#": ["c#", "csharp"],
    "PyTorch": ["pytorch"],
    "Terraform": ["terraform"],
    "React Native": ["react native"],
    "SQLAlchemy": ["sqlalchemy"],
    "Airflow": ["airflow", "dbt"],
    "Tableau": ["tableau", "looker"],
}

# Short/ambiguous aliases that require case-sensitive matching or dot-boundary protection
CASE_SENSITIVE_ALIASES = {"go", "c", "r"}
NO_LEADING_DOT_ALIASES = {"py", "ts", "js"}

# Build reverse lookup for canonicalizing JD skill names
ALIAS_TO_CANONICAL: dict[str, str] = {}
for canonical, aliases in SKILL_TAXONOMY.items():
    ALIAS_TO_CANONICAL[canonical.lower()] = canonical
    for alias in aliases:
        ALIAS_TO_CANONICAL[alias.lower()] = canonical


def canonicalize_skill(skill_name: str) -> str:
    return ALIAS_TO_CANONICAL.get(skill_name.strip().lower(), skill_name.strip())


@lru_cache(maxsize=256)
def _compile_alias_pattern(alias: str, force_case_sensitive: bool = False) -> re.Pattern[str]:
    escaped = re.escape(alias)
    left_boundary = r"(?<![A-Za-z0-9_.])" if alias.lower() in NO_LEADING_DOT_ALIASES else r"(?<![A-Za-z0-9_])"
    is_case_sensitive = force_case_sensitive or alias.lower() in CASE_SENSITIVE_ALIASES
    flags = 0 if is_case_sensitive else re.IGNORECASE
    # Use non-alphanumeric boundaries so C++/CI/CD/Next.js/TS/py match cleanly without false positives
    return re.compile(rf"{left_boundary}{escaped}(?![A-Za-z0-9_])", flags)


COMPILED_TAXONOMY_PATTERNS: dict[str, list[tuple[str, re.Pattern[str]]]] = {
    canonical: [(alias, _compile_alias_pattern(alias)) for alias in aliases]
    for canonical, aliases in SKILL_TAXONOMY.items()
}


def extract_skills(text: str, extra_skills: list[str] | None = None) -> list[ExtractedSkill]:
    custom_patterns: dict[str, list[tuple[str, re.Pattern[str]]]] = {}
    if extra_skills:
        for s in extra_skills:
            cleaned = s.strip()
            if not cleaned:
                continue
            canon = canonicalize_skill(cleaned)
            if canon not in COMPILED_TAXONOMY_PATTERNS and canon not in custom_patterns:
                is_short_alpha = len(cleaned) <= 2 and cleaned.isalpha()
                alias = cleaned if is_short_alpha else cleaned.lower()
                custom_patterns[canon] = [
                    (alias, _compile_alias_pattern(alias, force_case_sensitive=is_short_alpha))
                ]

    lines = text.splitlines()
    results: list[ExtractedSkill] = []

    all_patterns = list(COMPILED_TAXONOMY_PATTERNS.items()) + list(custom_patterns.items())
    for canonical, patterns in all_patterns:
        matched_aliases: list[str] = []
        evidence_snippets: list[str] = []
        line_numbers: list[int] = []

        for line_idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            line_matched = False
            for alias, pat in patterns:
                if pat.search(stripped):
                    if alias not in matched_aliases:
                        matched_aliases.append(alias)
                    line_matched = True
            if line_matched:
                line_numbers.append(line_idx)
                if len(evidence_snippets) < 3:
                    evidence_snippets.append(stripped)

        if matched_aliases:
            results.append(
                ExtractedSkill(
                    canonical_name=canonical,
                    matched_aliases=matched_aliases,
                    evidence_snippets=evidence_snippets,
                    line_numbers=line_numbers,
                )
            )

    return results


EXPLICIT_YEARS_RE = re.compile(
    r"(?:"
    r"\b(\d+(?:\.\d+)?)\+?\s+(?:years?|yrs?)(?:'|\s+of)?\s+"
    r"(?:production|industry|software|full-stack|backend|frontend|engineering|relevant|hands-on|professional|experience|building|developing|designing|leading|architecting|managing|working|in\b)"
    r"|"
    r"\bexperience\s*:\s*(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\b"
    r")",
    re.IGNORECASE,
)

MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}
MONTH_NAMES = "|".join(MONTH_MAP.keys())
MONTH_DATE_RANGE_RE = re.compile(
    rf"\b(?:({MONTH_NAMES})\s+)?(20\d{{2}}|19\d{{2}})\s*[-–—]\s*(?:(?:({MONTH_NAMES})\s+)?(20\d{{2}}|19\d{{2}})|(present|current))\b",
    re.IGNORECASE,
)
EDUCATION_SECTION_HEADERS = {"education", "academic background", "academics", "certifications"}
WORK_SECTION_HEADERS = {"experience", "work history", "work experience", "employment", "summary", "profile"}
DEGREE_LINE_RE = re.compile(
    r"\b(?:B\.S\.|B\.A\.|B\.F\.A\.|B\.Comm\.|M\.S\.|M\.A\.|Ph\.D\.|A\.S\.|BS|BA|MS|MA|PhD|Certificate)\b|\[INSTITUTION REDACTED\]",
    re.IGNORECASE,
)


def extract_experience(text: str) -> tuple[float, list[str]]:
    evidence: list[str] = []
    explicit_values: list[float] = []

    for line_idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        for match in EXPLICIT_YEARS_RE.finditer(stripped):
            raw_val = match.group(1) or match.group(2)
            if raw_val:
                explicit_values.append(float(raw_val))
                evidence.append(f"Line {line_idx}: \"{stripped}\"")

    if explicit_values:
        return round(min(max(explicit_values), 30.0), 1), evidence[:3]

    # Fallback: parse work date ranges (ignoring education sections/degrees) and merge overlaps
    now = datetime.now()
    current_month_idx = now.year * 12 + (now.month - 1)
    intervals: list[tuple[int, int]] = []
    in_education_section = False

    for line_idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        lowered = stripped.lower().rstrip(":")
        if lowered in EDUCATION_SECTION_HEADERS:
            in_education_section = True
            continue
        if lowered in WORK_SECTION_HEADERS:
            in_education_section = False
            continue
        if in_education_section or DEGREE_LINE_RE.search(stripped):
            continue

        for match in MONTH_DATE_RANGE_RE.finditer(stripped):
            start_mon_str, start_yr_str, end_mon_str, end_yr_str, present_str = match.groups()
            start_yr = int(start_yr_str)
            start_mon = MONTH_MAP[start_mon_str.lower()] if start_mon_str else 1
            start_idx = start_yr * 12 + (start_mon - 1)

            if present_str:
                end_idx = current_month_idx
            else:
                end_yr = int(end_yr_str)
                end_mon = MONTH_MAP[end_mon_str.lower()] if end_mon_str else 1
                end_idx = end_yr * 12 + (end_mon - 1)

            if end_idx >= start_idx:
                # Same-year/month listing counts as at least 6 months (0.5 yrs)
                if end_idx == start_idx:
                    end_idx = start_idx + 6
                intervals.append((start_idx, end_idx))
                evidence.append(f"Line {line_idx}: \"{stripped}\"")

    if not intervals:
        return 0.0, []

    intervals.sort()
    merged: list[tuple[int, int]] = [intervals[0]]
    for start_idx, end_idx in intervals[1:]:
        prev_start, prev_end = merged[-1]
        if start_idx <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end_idx))
        else:
            merged.append((start_idx, end_idx))

    total_months = sum(end_idx - start_idx for start_idx, end_idx in merged)
    total_years = round(min(total_months / 12.0, 30.0), 1)
    return total_years, evidence[:3]


IMPACT_METRIC_RE = re.compile(
    r"(?:\b\d+(?:\.\d+)?%|\b\d+x\b|\b\d+ms\b|\b\d+[MK]\b|\b99\.\d+%|\bSLA\b|\buptime\b|\bavailability\b|\bp9[59]\b)",
    re.IGNORECASE,
)
RIGOR_RE = re.compile(
    r"\b(?:architected|led migration|mentored|pytest|playwright|vitest|jest|coverage|standardized|automated testing)\b",
    re.IGNORECASE,
)


def extract_impact_signals(text: str) -> list[str]:
    signals: list[str] = []
    for line_idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        if IMPACT_METRIC_RE.search(stripped) or RIGOR_RE.search(stripped):
            signals.append(f"Line {line_idx}: \"{stripped}\"")
    return signals
