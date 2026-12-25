import {
  EvaluationSuiteReport,
  JobDescriptionInput,
  ScreeningResult,
  SyntheticResume,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchDemoData(): Promise<{
  job_description: JobDescriptionInput;
  resumes: SyntheticResume[];
}> {
  const res = await fetch(`${API_BASE}/api/demo-data`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load demo data from backend API");
  return res.json();
}

export async function screenText(params: {
  resume_text: string;
  candidate_label: string;
  job_description: JobDescriptionInput;
  anonymize: boolean;
}): Promise<ScreeningResult> {
  const res = await fetch(`${API_BASE}/api/screen`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Screening failed");
  }
  return res.json();
}

export async function screenUpload(params: {
  file: File;
  job_description: JobDescriptionInput;
  anonymize: boolean;
}): Promise<ScreeningResult> {
  const formData = new FormData();
  formData.append("file", params.file);
  formData.append("job_description_json", JSON.stringify(params.job_description));
  formData.append("anonymize", String(params.anonymize));

  const res = await fetch(`${API_BASE}/api/screen/upload`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "File upload screening failed");
  }
  return res.json();
}

export async function screenBatch(params: {
  job_description: JobDescriptionInput;
  anonymize: boolean;
}): Promise<ScreeningResult[]> {
  const res = await fetch(`${API_BASE}/api/screen/batch`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!res.ok) throw new Error("Batch screening failed");
  return res.json();
}

export async function runEvaluation(
  job_description: JobDescriptionInput
): Promise<EvaluationSuiteReport> {
  const res = await fetch(`${API_BASE}/api/evaluate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(job_description),
  });
  if (!res.ok) throw new Error("Evaluation suite failed");
  return res.json();
}
