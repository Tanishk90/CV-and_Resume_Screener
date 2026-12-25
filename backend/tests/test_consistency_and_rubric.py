import io
from docx import Document
from fastapi.testclient import TestClient
from app.evaluator import run_full_evaluation
from app.main import app

client = TestClient(app)


def test_consistency_and_explanation_rubric():
    report = run_full_evaluation()
    assert report.consistency_pass_rate == 100.0, (
        f"Failed consistency tests: {[t for t in report.consistency_tests if not t.passed]}"
    )
    assert report.average_rubric_score >= 95.0, (
        f"Explanation rubric average too low: {report.average_rubric_score}"
    )
    assert len(report.rubric_reports) == 20


def test_api_demo_data_and_batch_ranking():
    resp = client.get("/api/demo-data")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["resumes"]) == 20

    batch_resp = client.post("/api/screen/batch", json={"anonymize": True})
    assert batch_resp.status_code == 200
    ranked = batch_resp.json()
    assert len(ranked) == 20
    scores = [r["total_score"] for r in ranked]
    assert scores == sorted(scores, reverse=True)
    assert ranked[0]["total_score"] >= 85.0
    assert ranked[-1]["total_score"] <= 35.0


def test_api_upload_txt_and_docx():
    txt_content = (
        b"Samira Khan\n"
        b"samira@example.com | 555-019-2834\n"
        b"Senior Engineer with 5 years of production experience in Python, FastAPI, React, TypeScript, PostgreSQL, and Docker.\n"
        b"- Reduced p95 API latency by 45% across core microservices.\n"
        b"- Maintained 99.95% uptime for customer-facing web applications.\n"
        b"- Standardized automated testing with pytest, reaching 90% code coverage."
    )
    resp = client.post(
        "/api/screen/upload",
        files={"file": ("samira_resume.txt", txt_content, "text/plain")},
        data={"anonymize": "true"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_score"] >= 75.0
    assert "[EMAIL REDACTED]" in body["redaction"]["anonymized_text"]
    assert "[CANDIDATE NAME REDACTED]" in body["redaction"]["anonymized_text"]
    assert set(body["matched_required"]) == {
        "Python",
        "TypeScript",
        "React",
        "FastAPI",
        "PostgreSQL",
        "Docker",
    }

    # Test .docx upload
    doc = Document()
    doc.add_paragraph("Alex Morgan")
    doc.add_paragraph("6 years of software engineering experience.")
    doc.add_paragraph("Skills: Python, FastAPI, React, TypeScript, Postgres, Docker, k8s.")
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    docx_resp = client.post(
        "/api/screen/upload",
        files={
            "file": (
                "alex.docx",
                buf.read(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"anonymize": "true"},
    )
    assert docx_resp.status_code == 200
    docx_body = docx_resp.json()
    assert "Kubernetes" in docx_body["matched_preferred"]
    assert "PostgreSQL" in docx_body["matched_required"]


def test_api_evaluate_endpoint():
    resp = client.post("/api/evaluate")
    assert resp.status_code == 200
    report = resp.json()
    assert report["consistency_pass_rate"] == 100.0
    assert report["average_rubric_score"] == 100.0
    assert len(report["rubric_reports"]) == 20


def test_phase1_upload_and_api_security():
    # Reject unsupported file extension
    bad_ext = client.post(
        "/api/screen/upload",
        files={"file": ("malware.exe", b"Python FastAPI React TypeScript PostgreSQL Docker", "application/octet-stream")},
    )
    assert bad_ext.status_code == 400

    # Reject corrupt PDF and corrupt DOCX cleanly (400 instead of 500)
    bad_pdf = client.post(
        "/api/screen/upload",
        files={"file": ("corrupt.pdf", b"not a valid pdf stream", "application/pdf")},
    )
    assert bad_pdf.status_code == 400

    bad_docx = client.post(
        "/api/screen/upload",
        files={
            "file": (
                "corrupt.docx",
                b"not a valid zip archive",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert bad_docx.status_code == 400

    # Reject malformed job_description_json cleanly (400 instead of 500)
    bad_jd = client.post(
        "/api/screen/upload",
        files={"file": ("ok.txt", b"5 years of experience in Python and FastAPI.", "text/plain")},
        data={"job_description_json": "{malformed json"},
    )
    assert bad_jd.status_code == 400

    # Reject oversized file upload (> 5 MB) with 413
    oversized = client.post(
        "/api/screen/upload",
        files={"file": ("huge.txt", b"a" * (5 * 1024 * 1024 + 10), "text/plain")},
    )
    assert oversized.status_code == 413

    # Reject whitespace-only resume text and oversized resume text on /api/screen
    ws_resp = client.post("/api/screen", json={"resume_text": "          "})
    assert ws_resp.status_code == 422

    huge_text_resp = client.post("/api/screen", json={"resume_text": "a" * 100_001})
    assert huge_text_resp.status_code == 422

    # Allow valid .md upload and verify CORS headers are restricted to allowed origin
    md_resp = client.post(
        "/api/screen/upload",
        files={
            "file": (
                "dev.md",
                b"# Resume\n5 years of experience in Python, FastAPI, React, TypeScript, PostgreSQL, Docker.",
                "text/markdown",
            )
        },
        headers={"Origin": "http://localhost:3000"},
    )
    assert md_resp.status_code == 200
    assert md_resp.headers.get("access-control-allow-origin") == "http://localhost:3000"
    assert md_resp.headers.get("access-control-allow-credentials") is None

    evil_cors = client.get("/api/health", headers={"Origin": "https://evil.example"})
    assert evil_cors.status_code == 200
    assert evil_cors.headers.get("access-control-allow-origin") is None


def test_phase2_privacy_and_docx_tables():
    # 1. Filename PII must not leak into candidate_label when anonymize=True
    upload_resp = client.post(
        "/api/screen/upload",
        files={
            "file": (
                "Jordan_Taylor_Confidential_CV.txt",
                b"Jordan Taylor\njordan@example.com\n5 years of experience in Python, FastAPI, React, TypeScript, PostgreSQL, Docker.",
                "text/plain",
            )
        },
        data={"anonymize": "true"},
    )
    assert upload_resp.status_code == 200
    upload_body = upload_resp.json()
    assert "Jordan" not in upload_body["candidate_label"]
    assert "Taylor" not in upload_body["candidate_label"]

    # When anonymize=False, preserve original filename for debugging/non-blind mode
    non_blind_resp = client.post(
        "/api/screen/upload",
        files={
            "file": (
                "Jordan_Taylor_CV.txt",
                b"Jordan Taylor\n5 years of experience in Python, FastAPI, React, TypeScript, PostgreSQL, Docker.",
                "text/plain",
            )
        },
        data={"anonymize": "false"},
    )
    assert non_blind_resp.status_code == 200
    assert non_blind_resp.json()["candidate_label"] == "Jordan_Taylor_CV.txt"

    # 2. DOCX tables and headers must be extracted and anonymized
    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "Dr. José A. García | Arlington, VA | +44 20 7946 0958"
    tbl = doc.add_table(rows=2, cols=2)
    tbl.cell(0, 0).text = "Experience"
    tbl.cell(0, 1).text = "5 years of experience in Python, FastAPI, React, TypeScript, PostgreSQL, Docker."
    tbl.cell(1, 0).text = "Education"
    tbl.cell(1, 1).text = "Stanford University - B.S. in Computer Science (2020)"
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)

    docx_resp = client.post(
        "/api/screen/upload",
        files={
            "file": (
                "José_García_Resume.docx",
                buf.read(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"anonymize": "true"},
    )
    assert docx_resp.status_code == 200
    docx_body = docx_resp.json()
    anon = docx_body["redaction"]["anonymized_text"]
    assert set(docx_body["matched_required"]) == {
        "Python",
        "TypeScript",
        "React",
        "FastAPI",
        "PostgreSQL",
        "Docker",
    }
    assert "José" not in anon and "García" not in anon
    assert "Arlington, VA" not in anon
    assert "+44 20 7946 0958" not in anon
    assert "Stanford University" not in anon
    assert "[CANDIDATE NAME REDACTED]" in anon
    assert "[LOCATION REDACTED]" in anon
    assert "[PHONE REDACTED]" in anon
    assert "[INSTITUTION REDACTED]" in anon

    # 3. Line-2 name after CV banner, international location, she/they pronouns, and "from <University>"
    screen_resp = client.post(
        "/api/screen",
        json={
            "resume_text": (
                "CURRICULUM VITAE\n"
                "Dr. Emily R. Chen\n"
                "London, UK | she/they | gitlab.com/emilychen\n"
                "5 years of experience in Python, FastAPI, React, TypeScript, PostgreSQL, Docker.\n"
                "M.S. in Computer Science from Massachusetts Institute of Technology (2021)"
            ),
            "anonymize": True,
        },
    )
    assert screen_resp.status_code == 200
    anon_text = screen_resp.json()["redaction"]["anonymized_text"]
    for leaked in ("Emily", "Chen", "London, UK", "she/they", "gitlab.com", "Massachusetts Institute of Technology"):
        assert leaked not in anon_text
    # Ensure technical skills and experience evidence remain intact
    for kept in ("Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "Docker", "5 years of experience"):
        assert kept in anon_text


def test_phase3_experience_and_skill_extraction():
    from app.extractor import extract_experience, extract_skills

    # 1. Explicit years variants ("yrs", "years building", "Experience: X years")
    yrs_a, _ = extract_experience("5 yrs of experience in backend systems.")
    assert yrs_a == 5.0

    yrs_b, _ = extract_experience("Senior Engineer with 4.5+ years building distributed APIs.")
    assert yrs_b == 4.5

    yrs_c, _ = extract_experience("Experience: 6 years")
    assert yrs_c == 6.0

    # 2. Month-year ranges, overlapping intervals, and education exclusion
    work_resume = (
        "EXPERIENCE\n"
        "Senior Engineer, Alpha Corp (Jan 2020 - Mar 2024)\n"
        "Consultant, Beta LLC (2021 - 2023)\n"
        "EDUCATION\n"
        "B.S. in Computer Science (2016 - 2020)"
    )
    merged_yrs, ev = extract_experience(work_resume)
    # Jan 2020 -> Mar 2024 is 50 months (~4.2 yrs); overlapping 2021-2023 and education 2016-2020 must not inflate
    assert 4.0 <= merged_yrs <= 4.3
    assert all("2016 - 2020" not in item for item in ev)

    # 3. Dynamic "Present" date handling
    present_yrs, _ = extract_experience("EXPERIENCE\nEngineer, CloudCo (Jan 2023 - Present)")
    assert present_yrs >= 2.0

    # 4. Short/ambiguous skill matching: "go" in prose must NOT match Go; explicit "Go" or "Golang" MUST match
    prose_only = "I like to go to the store and inspect app.py or Next.js."
    matched_prose = {
        s.canonical_name for s in extract_skills(prose_only, extra_skills=["Go", "C++"])
    }
    assert "Go" not in matched_prose
    assert "Python" not in matched_prose  # app.py must not falsely trigger Python via .py
    assert "JavaScript" not in matched_prose  # Next.js must not falsely trigger JavaScript via .js
    assert "Next.js" in matched_prose

    explicit_go = "Built high-throughput microservices in Go and C++ with Python."
    matched_explicit = {
        s.canonical_name for s in extract_skills(explicit_go, extra_skills=["Go", "C++"])
    }
    assert {"Go", "C++", "Python"}.issubset(matched_explicit)


def test_phase5_performance_and_ranking():
    import time
    from app.extractor import COMPILED_TAXONOMY_PATTERNS, SKILL_TAXONOMY

    # 1. Precompiled regex patterns cover the full built-in taxonomy
    assert set(COMPILED_TAXONOMY_PATTERNS.keys()) == set(SKILL_TAXONOMY.keys())

    # 2. Batch ranking applies deterministic secondary tie-breakers and meets latency target
    t0 = time.perf_counter()
    batch_resp = client.post("/api/screen/batch", json={"anonymize": True})
    elapsed_ms = (time.perf_counter() - t0) * 1000
    assert batch_resp.status_code == 200
    assert elapsed_ms < 1000.0
    ranked = batch_resp.json()
    assert len(ranked) == 20

    # RES-004 (7.0 yrs) and RES-002 (5.5 yrs) both score 94.2; RES-004 must rank higher deterministically
    by_id = {r["candidate_id"]: idx for idx, r in enumerate(ranked)}
    assert ranked[by_id["RES-004"]]["total_score"] == ranked[by_id["RES-002"]]["total_score"]
    assert by_id["RES-004"] < by_id["RES-002"]

    # RES-019 (5.0 yrs) and RES-020 (4.0 yrs) both score 22.5; RES-019 must rank higher deterministically
    assert ranked[by_id["RES-019"]]["total_score"] == ranked[by_id["RES-020"]]["total_score"]
    assert by_id["RES-019"] < by_id["RES-020"]
