# FairScreen — Fair & Transparent CV/Resume Screener

A transparent, deterministic CV/Resume Screener built with **Next.js** and **FastAPI** featuring blind PII/pedigree redaction, rule-based skill extraction with synonym canonicalization, auditable scoring math, 20 anonymized synthetic resumes + 1 job description, and an automated consistency & explanation-quality evaluation suite.

## Architecture

- **`backend/`** (FastAPI + `uv`)
  - `data/seed_data.py`: 1 Job Description (`Senior Full-Stack Engineer (AI Platform)`) + 20 diverse anonymized/synthetic resumes (`RES-001` through `RES-020`).
  - `app/anonymizer.py`: Blind screening PII & educational institution redactor.
  - `app/extractor.py`: Canonical skill taxonomy + alias matching (`k8s` → `Kubernetes`, `Postgres` → `PostgreSQL`, `TS` → `TypeScript`), experience years extraction, and quantified impact/testing signal detection.
  - `app/scorer.py`: Deterministic weighted rubric (Required Skills 50%, Experience Fit 20%, Preferred Skills 20%, Impact & Rigor 10%) + grounded line-cited explanation generator.
  - `app/evaluator.py`: Consistency tests (Determinism, Fairness/PII Invariance, Synonym Invariance, Formatting Invariance, Monotonicity) and 5-dimension Explanation Quality Rubric (100 pts).
  - `tests/test_consistency_and_rubric.py`: `pytest` verification suite.
- **`frontend/`** (Next.js App Router + TypeScript + Tailwind CSS)
  - **Screen Resume**: Upload `.pdf`/`.docx`/`.txt`/`.md`, pick any of the 20 synthetic resumes, edit role rules, and inspect score math, matched/missing skills, line-cited explanations, and redacted text.
  - **20-Resume Cohort**: Batch screen and rank all 20 synthetic resumes.
  - **Consistency & Rubric Eval**: Run and inspect the consistency tests and per-resume explanation quality rubric live.

## Running Locally

### 1. Backend (FastAPI)
```bash
cd backend
uv sync
uv run pytest -v
uv run uvicorn app.main:app --reload --port 8000
```

### 2. Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000`.
