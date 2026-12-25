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
