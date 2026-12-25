import re
from app.models import ExtractedSkill

# Canonical skill -> list of aliases (matched case-insensitively with safe boundaries)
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
    "PyTorch": ["pytorch"],
    "Terraform": ["terraform"],
    "React Native": ["react native"],
    "SQLAlchemy": ["sqlalchemy"],
    "Airflow": ["airflow", "dbt"],
    "Tableau": ["tableau", "looker"],
}

# Build reverse lookup for canonicalizing JD skill names
ALIAS_TO_CANONICAL: dict[str, str] = {}
for canonical, aliases in SKILL_TAXONOMY.items():
    ALIAS_TO_CANONICAL[canonical.lower()] = canonical
    for alias in aliases:
        ALIAS_TO_CANONICAL[alias.lower()] = canonical


def canonicalize_skill(skill_name: str) -> str:
    return ALIAS_TO_CANONICAL.get(skill_name.strip().lower(), skill_name.strip())


def _compile_alias_pattern(alias: str) -> re.Pattern[str]:
    escaped = re.escape(alias)
    # Use non-alphanumeric boundaries so C++/CI/CD/Next.js/TS/py match cleanly without false positives
    return re.compile(rf"(?<![A-Za-z0-9_]){escaped}(?![A-Za-z0-9_])", re.IGNORECASE)


def extract_skills(text: str, extra_skills: list[str] | None = None) -> list[ExtractedSkill]:
    taxonomy = dict(SKILL_TAXONOMY)
    if extra_skills:
        for s in extra_skills:
            canon = canonicalize_skill(s)
            if canon not in taxonomy:
                taxonomy[canon] = [s.lower()]

    lines = text.splitlines()
    results: list[ExtractedSkill] = []

    for canonical, aliases in taxonomy.items():
        matched_aliases: list[str] = []
        evidence_snippets: list[str] = []
        line_numbers: list[int] = []

        patterns = [(alias, _compile_alias_pattern(alias)) for alias in aliases]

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
    r"(\d+(?:\.\d+)?)\+?\s+years?\s+(?:of\s+)?(?:production\s+|industry\s+|software\s+|full-stack\s+|backend\s+|frontend\s+|engineering\s+|experience)",
    re.IGNORECASE,
)
DATE_RANGE_RE = re.compile(r"\b(20\d{2}|19\d{2})\s*[-–—]\s*(20\d{2}|19\d{2}|present|current)\b", re.IGNORECASE)


def extract_experience(text: str) -> tuple[float, list[str]]:
    evidence: list[str] = []
    explicit_values: list[float] = []

    for line_idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        for match in EXPLICIT_YEARS_RE.finditer(stripped):
            val = float(match.group(1))
            explicit_values.append(val)
            evidence.append(f"Line {line_idx}: \"{stripped}\"")

    if explicit_values:
        return max(explicit_values), evidence[:3]

    # Fallback: sum non-overlapping or distinct role date ranges
    total_years = 0.0
    for line_idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        for match in DATE_RANGE_RE.finditer(stripped):
            start_yr = int(match.group(1))
            end_raw = match.group(2).lower()
            end_yr = 2026 if end_raw in {"present", "current"} else int(end_raw)
            if end_yr >= start_yr:
                total_years += max(0.5, float(end_yr - start_yr))
                evidence.append(f"Line {line_idx}: \"{stripped}\"")

    return round(min(total_years, 30.0), 1), evidence[:3]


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
