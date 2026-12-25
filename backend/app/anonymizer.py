import re
from app.models import RedactionReport

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(
    r"(?:\+\d{1,3}(?:[-.\s]?\d{2,5}){2,4}\b)"
    r"|(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})\b"
)
URL_RE = re.compile(
    r"https?://\S+|(?:www\.|linkedin\.com/in/|github\.com/|gitlab\.com/|bitbucket\.org/|x\.com/)\S+",
    re.IGNORECASE,
)
PRONOUN_RE = re.compile(
    r"\b(?:pronouns\s*:\s*)?(?:she/her(?:/hers)?|she/they|he/him(?:/his)?|he/they|they/them(?:/theirs)?|ze/zir|xe/xem)\b",
    re.IGNORECASE,
)
US_CA_CODES = (
    "AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|"
    "MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|"
    "DC|ON|QC|BC|AB|MB|SK|NS|NB"
)
COUNTRIES = (
    "UK|United Kingdom|India|Germany|France|Canada|Australia|Singapore|Ireland|"
    "Japan|Sweden|Netherlands|Spain|Brazil"
)
CITY_STATE_RE = re.compile(
    rf"\b[A-ZÀ-ÖØ-Þ][a-zA-ZÀ-ÖØ-öø-ÿ]+(?:\s+[A-ZÀ-ÖØ-Þ][a-zA-ZÀ-ÖØ-öø-ÿ]+)?,\s*(?:{US_CA_CODES}|{COUNTRIES})\b"
)
SECTION_HEADERS = {
    "summary",
    "profile",
    "experience",
    "work history",
    "education",
    "skills",
    "projects",
    "certifications",
    "resume",
    "curriculum vitae",
    "cv",
}
NON_NAME_WORDS = {
    "engineer",
    "developer",
    "scientist",
    "analyst",
    "architect",
    "manager",
    "intern",
    "director",
    "consultant",
    "administrator",
    "specialist",
    "lead",
    "senior",
    "junior",
    "staff",
    "principal",
    "software",
    "full-stack",
    "backend",
    "frontend",
    "python",
    "typescript",
    "react",
    "fastapi",
    "postgresql",
    "docker",
    "skills",
    "experience",
    "education",
    "summary",
    "profile",
    "resume",
    "curriculum",
    "vitae",
}
NAME_TOKEN = r"[A-ZÀ-ÖØ-Þ][a-zA-ZÀ-ÖØ-öø-ÿ'-]+"
NAME_TITLE_PREFIX = r"(?:(?:Dr|Mr|Ms|Mrs|Mx|Prof)\.?\s+)?"
NAME_MIDDLE_TOKEN = r"(?:[A-ZÀ-ÖØ-Þ]\.?\s+)?"
NAME_CREDENTIAL_SUFFIX = r"(?:,\s*(?:Ph\.?D\.?|M\.?S\.?|M\.?A\.?|B\.?S\.?|MBA))?"
NAME_LINE_RE = re.compile(
    rf"^{NAME_TITLE_PREFIX}{NAME_TOKEN}(?:\s+{NAME_MIDDLE_TOKEN}{NAME_TOKEN}){{1,2}}{NAME_CREDENTIAL_SUFFIX}$"
)
NAME_LABEL_RE = re.compile(r"^(?:name|candidate)\s*:\s*(.+)$", re.IGNORECASE)

DEGREE_INSTITUTION_AFTER_RE = re.compile(
    r"\b(B\.S\.|B\.A\.|B\.F\.A\.|B\.Comm\.|M\.S\.|M\.A\.|Ph\.D\.|A\.S\.|Certificate)\b([^,\n]*),\s*([^\n(]+)",
    re.IGNORECASE,
)
DEGREE_FROM_INSTITUTION_RE = re.compile(
    r"\b(B\.S\.|B\.A\.|B\.F\.A\.|B\.Comm\.|M\.S\.|M\.A\.|Ph\.D\.|A\.S\.|BS|BA|MS|MA|PhD|Certificate)\b([^\n]*?\b(?:from|at)\s+)([^\n(,]+)",
    re.IGNORECASE,
)
INSTITUTION_BEFORE_DEGREE_RE = re.compile(
    r"^([^\n\-–—|]+?)\s*[-–—|]\s*((?:B\.S\.|B\.A\.|B\.F\.A\.|B\.Comm\.|M\.S\.|M\.A\.|Ph\.D\.|A\.S\.|BS|BA|MS|MA|PhD|Certificate)\b[^\n]*)$",
    re.IGNORECASE | re.MULTILINE,
)
GENERIC_INSTITUTION_RE = re.compile(
    r"\b(?:University\s+of\s+[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+){0,2}|[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+){0,2}\s+(?:University|Institute\s+of\s+Technology|Community\s+College|Polytechnic|Bootcamp))\b"
)


def _looks_like_name(candidate: str) -> bool:
    stripped = candidate.strip()
    if not stripped or "@" in stripped or any(ch.isdigit() for ch in stripped):
        return False
    if stripped.lower() in SECTION_HEADERS:
        return False
    if not NAME_LINE_RE.match(stripped):
        return False
    tokens = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ'-]+", stripped.lower())
    return not any(tok in NON_NAME_WORDS for tok in tokens)


def anonymize_resume(raw_text: str, enabled: bool = True) -> RedactionReport:
    if not enabled:
        return RedactionReport(
            anonymized_applied=False,
            redacted_fields=[],
            pii_count=0,
            anonymized_text=raw_text,
        )

    lines = raw_text.splitlines()
    redacted_fields: list[str] = []
    pii_count = 0

    # Inspect the header block (up to first 3 non-empty lines) before body sections
    non_empty_seen = 0
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        non_empty_seen += 1
        lowered = stripped.lower()

        if lowered in {"resume", "curriculum vitae", "cv"}:
            if non_empty_seen <= 3:
                continue
            break
        if lowered in SECTION_HEADERS or stripped.startswith(("-", "*", "•")):
            break

        label_match = NAME_LABEL_RE.match(stripped)
        if label_match and _looks_like_name(label_match.group(1)):
            lines[idx] = "Name: [CANDIDATE NAME REDACTED]"
            if "Candidate Name" not in redacted_fields:
                redacted_fields.append("Candidate Name")
            pii_count += 1
            break

        if "|" in stripped:
            parts = [part.strip() for part in stripped.split("|")]
            if parts and _looks_like_name(parts[0]):
                parts[0] = "[CANDIDATE NAME REDACTED]"
                lines[idx] = " | ".join(parts)
                if "Candidate Name" not in redacted_fields:
                    redacted_fields.append("Candidate Name")
                pii_count += 1
                break

        if _looks_like_name(stripped):
            lines[idx] = "[CANDIDATE NAME REDACTED]"
            if "Candidate Name" not in redacted_fields:
                redacted_fields.append("Candidate Name")
            pii_count += 1
            break

        if non_empty_seen >= 3:
            break

    text = "\n".join(lines)

    def _sub(pattern: re.Pattern[str], replacement: str, label: str, current: str) -> str:
        nonlocal pii_count
        matches = pattern.findall(current)
        if matches:
            pii_count += len(matches)
            if label not in redacted_fields:
                redacted_fields.append(label)
            return pattern.sub(replacement, current)
        return current

    text = _sub(EMAIL_RE, "[EMAIL REDACTED]", "Email Address", text)
    text = _sub(PHONE_RE, "[PHONE REDACTED]", "Phone Number", text)
    text = _sub(URL_RE, "[URL REDACTED]", "Profile URL", text)
    text = _sub(PRONOUN_RE, "[PRONOUNS REDACTED]", "Pronouns", text)
    text = _sub(CITY_STATE_RE, "[LOCATION REDACTED]", "Location", text)

    # Redact institution names across comma, "from/at", prefix-separator, and generic university patterns
    inst_redacted = False

    if DEGREE_INSTITUTION_AFTER_RE.search(text):
        matches = DEGREE_INSTITUTION_AFTER_RE.findall(text)
        pii_count += len(matches)
        inst_redacted = True
        text = DEGREE_INSTITUTION_AFTER_RE.sub(r"\1\2, [INSTITUTION REDACTED] ", text)

    if DEGREE_FROM_INSTITUTION_RE.search(text):
        matches = DEGREE_FROM_INSTITUTION_RE.findall(text)
        pii_count += len(matches)
        inst_redacted = True
        text = DEGREE_FROM_INSTITUTION_RE.sub(r"\1\2[INSTITUTION REDACTED]", text)

    if INSTITUTION_BEFORE_DEGREE_RE.search(text):
        matches = INSTITUTION_BEFORE_DEGREE_RE.findall(text)
        pii_count += len(matches)
        inst_redacted = True
        text = INSTITUTION_BEFORE_DEGREE_RE.sub(r"[INSTITUTION REDACTED] - \2", text)

    if GENERIC_INSTITUTION_RE.search(text):
        matches = GENERIC_INSTITUTION_RE.findall(text)
        pii_count += len(matches)
        inst_redacted = True
        text = GENERIC_INSTITUTION_RE.sub("[INSTITUTION REDACTED]", text)

    if inst_redacted and "Educational Institution" not in redacted_fields:
        redacted_fields.append("Educational Institution")

    return RedactionReport(
        anonymized_applied=True,
        redacted_fields=redacted_fields,
        pii_count=pii_count,
        anonymized_text=text,
    )
