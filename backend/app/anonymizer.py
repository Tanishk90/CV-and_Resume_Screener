import re
from app.models import RedactionReport

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})\b")
URL_RE = re.compile(r"https?://\S+|(?:www\.|linkedin\.com/in/|github\.com/)\S+", re.IGNORECASE)
PRONOUN_RE = re.compile(
    r"\b(?:pronouns\s*:\s*)?(?:she/her|he/him|they/them|ze/zir|xe/xem)\b",
    re.IGNORECASE,
)
CITY_STATE_RE = re.compile(
    r"\b[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?,\s*(?:CA|TX|NY|WA|IL|CO|MA|GA|ON|OR|FL|MN|OH|NC|AZ|QC)\b"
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
}
NAME_LINE_RE = re.compile(r"^[A-Z][a-zA-Z'-]+(?:\s+[A-Z][a-zA-Z'-]+){1,3}$")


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

    # Check if the first non-empty line is a candidate name
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if (
            stripped.lower() not in SECTION_HEADERS
            and NAME_LINE_RE.match(stripped)
            and "@" not in stripped
        ):
            lines[idx] = "[CANDIDATE NAME REDACTED]"
            redacted_fields.append("Candidate Name")
            pii_count += 1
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

    # Redact institution names on lines containing degree keywords to prevent pedigree bias
    degree_re = re.compile(
        r"\b(B\.S\.|B\.A\.|B\.F\.A\.|B\.Comm\.|M\.S\.|M\.A\.|Ph\.D\.|A\.S\.|Certificate)\b([^,\n]*),\s*([^\n(]+)",
        re.IGNORECASE,
    )
    if degree_re.search(text):
        matches = degree_re.findall(text)
        pii_count += len(matches)
        if "Educational Institution" not in redacted_fields:
            redacted_fields.append("Educational Institution")
        text = degree_re.sub(r"\1\2, [INSTITUTION REDACTED] ", text)

    return RedactionReport(
        anonymized_applied=True,
        redacted_fields=redacted_fields,
        pii_count=pii_count,
        anonymized_text=text,
    )
