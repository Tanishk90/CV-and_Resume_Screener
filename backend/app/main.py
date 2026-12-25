import json
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.evaluator import EvaluationSuiteReport, run_full_evaluation
from app.file_parser import extract_text_from_upload
from app.models import (
    BatchScreenRequest,
    JobDescriptionInput,
    ScreenTextRequest,
    ScreeningResult,
)
from app.scorer import screen_resume
from data.seed_data import DEFAULT_JOB_DESCRIPTION, SYNTHETIC_RESUMES

app = FastAPI(
    title="Fair & Transparent CV/Resume Screener API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    text = extract_text_from_upload(file.filename or "resume.txt", content)
    if len(text) < 10:
        raise HTTPException(
            status_code=400,
            detail="Could not extract sufficient readable text from the uploaded file.",
        )

    if job_description_json.strip():
        jd = JobDescriptionInput(**json.loads(job_description_json))
    else:
        jd = JobDescriptionInput(**DEFAULT_JOB_DESCRIPTION)

    return screen_resume(
        raw_text=text,
        job_description=jd,
        candidate_label=file.filename or "Uploaded Resume",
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
    results.sort(key=lambda x: x.total_score, reverse=True)
    return results


@app.post("/api/evaluate", response_model=EvaluationSuiteReport)
def evaluate_suite(jd: JobDescriptionInput | None = None) -> EvaluationSuiteReport:
    return run_full_evaluation(jd)
