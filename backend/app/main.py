import json
import os
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from app.evaluator import EvaluationSuiteReport, run_full_evaluation
from app.file_parser import extract_text_from_upload, validate_upload_extension
from app.models import (
    BatchScreenRequest,
    JobDescriptionInput,
    ScreenTextRequest,
    ScreeningResult,
)
from app.scorer import screen_resume
from data.seed_data import DEFAULT_JOB_DESCRIPTION, SYNTHETIC_RESUMES

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
DEFAULT_ALLOWED_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS).split(",")
    if origin.strip()
]

app = FastAPI(
    title="Fair & Transparent CV/Resume Screener API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/demo-data")
def get_demo_data() -> dict:
    return {
        "job_description": DEFAULT_JOB_DESCRIPTION,
        "resumes": SYNTHETIC_RESUMES,
    }


@app.post("/api/screen", response_model=ScreeningResult)
def screen_text(req: ScreenTextRequest) -> ScreeningResult:
    jd = req.job_description or JobDescriptionInput(**DEFAULT_JOB_DESCRIPTION)
    return screen_resume(
        raw_text=req.resume_text,
        job_description=jd,
        candidate_label=req.candidate_label,
        anonymize=req.anonymize,
    )


@app.post("/api/screen/upload", response_model=ScreeningResult)
async def screen_upload(
    file: UploadFile = File(...),
    job_description_json: str = Form(default=""),
    anonymize: bool = Form(default=True),
) -> ScreeningResult:
    filename = file.filename or "resume.txt"
    try:
        validate_upload_extension(filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Uploaded file exceeds maximum allowed size of {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
        )

    try:
        text = await run_in_threadpool(extract_text_from_upload, filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if len(text) < 10:
        raise HTTPException(
            status_code=400,
            detail="Could not extract sufficient readable text from the uploaded file.",
        )

    if job_description_json.strip():
        try:
            jd_payload = json.loads(job_description_json)
            if not isinstance(jd_payload, dict):
                raise ValueError("Job description payload must be a JSON object.")
            jd = JobDescriptionInput(**jd_payload)
        except (json.JSONDecodeError, ValidationError, TypeError, ValueError) as exc:
            raise HTTPException(
                status_code=400,
                detail="Invalid job_description_json payload.",
            ) from exc
    else:
        jd = JobDescriptionInput(**DEFAULT_JOB_DESCRIPTION)

    safe_label = (
        f"Uploaded Candidate ({Path(filename).suffix.lower()})"
        if anonymize
        else filename
    )
    return screen_resume(
        raw_text=text,
        job_description=jd,
        candidate_label=safe_label,
        anonymize=anonymize,
    )


@app.post("/api/screen/batch", response_model=list[ScreeningResult])
def screen_batch(req: BatchScreenRequest | None = None) -> list[ScreeningResult]:
    jd = (req.job_description if req and req.job_description else None) or JobDescriptionInput(
        **DEFAULT_JOB_DESCRIPTION
    )
    anonymize = req.anonymize if req else True
    results = [
        screen_resume(
            raw_text=r["raw_text"],
            job_description=jd,
            candidate_label=r["label"],
            candidate_id=r["id"],
            anonymize=anonymize,
        )
        for r in SYNTHETIC_RESUMES
    ]
    results.sort(
        key=lambda x: (
            x.total_score,
            len(x.matched_required),
            x.experience_years,
            len(x.matched_preferred),
        ),
        reverse=True,
    )
    return results


@app.post("/api/evaluate", response_model=EvaluationSuiteReport)
def evaluate_suite(jd: JobDescriptionInput | None = None) -> EvaluationSuiteReport:
    return run_full_evaluation(jd)
