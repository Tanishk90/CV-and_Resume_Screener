"use client";

import React, { useEffect, useState } from "react";
import {
  AlertCircle,
  BarChart3,
  CheckCircle2,
  Eye,
  EyeOff,
  FileText,
  FlaskConical,
  Loader2,
  Scale,
  ShieldCheck,
  Sparkles,
  Upload,
  Users,
  XCircle,
} from "lucide-react";
import {
  fetchDemoData,
  runEvaluation,
  screenBatch,
  screenText,
  screenUpload,
} from "@/lib/api";
import {
  EvaluationSuiteReport,
  JobDescriptionInput,
  ScreeningResult,
  SyntheticResume,
} from "@/lib/types";

type TabId = "single" | "cohort" | "eval";

function tierBadgeStyle(tier: string) {
  if (tier.includes("Strong"))
    return "bg-emerald-50 text-emerald-700 border-emerald-200";
  if (tier.includes("Good"))
    return "bg-sky-50 text-sky-700 border-sky-200";
  if (tier.includes("Partial"))
    return "bg-amber-50 text-amber-700 border-amber-200";
  return "bg-rose-50 text-rose-700 border-rose-200";
}

function scoreColor(score: number) {
  if (score >= 80) return "text-emerald-600";
  if (score >= 60) return "text-sky-600";
  if (score >= 40) return "text-amber-600";
  return "text-rose-600";
}

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<TabId>("single");
  const [jd, setJd] = useState<JobDescriptionInput | null>(null);
  const [resumes, setResumes] = useState<SyntheticResume[]>([]);
  const [selectedResumeId, setSelectedResumeId] = useState<string>("RES-001");
  const [resumeText, setResumeText] = useState<string>("");
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [candidateLabel, setCandidateLabel] = useState<string>(
    "Strong Match — Full-Stack + AI Platform (6 yrs)"
  );
  const [anonymize, setAnonymize] = useState<boolean>(true);
  const [showJdEditor, setShowJdEditor] = useState<boolean>(false);
  const [showAnonymizedText, setShowAnonymizedText] = useState<boolean>(false);

  const [result, setResult] = useState<ScreeningResult | null>(null);
  const [cohortResults, setCohortResults] = useState<ScreeningResult[]>([]);
  const [uploadedCohort, setUploadedCohort] = useState<ScreeningResult[]>([]);
  const [cohortMode, setCohortMode] = useState<"synthetic" | "uploaded">(
    "synthetic"
  );
  const [cohortConfigKey, setCohortConfigKey] = useState<string>("");
  const [evalReport, setEvalReport] = useState<EvaluationSuiteReport | null>(
    null
  );
  const [evalConfigKey, setEvalConfigKey] = useState<string>("");

  const [loading, setLoading] = useState<boolean>(false);
  const [initialLoading, setInitialLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const data = await fetchDemoData();
        setJd(data.job_description);
        setResumes(data.resumes);
        if (data.resumes.length > 0) {
          const first = data.resumes[0];
          setSelectedResumeId(first.id);
          setResumeText(first.raw_text);
          setCandidateLabel(first.label);
          const initialResult = await screenText({
            resume_text: first.raw_text,
            candidate_label: first.label,
            job_description: data.job_description,
            anonymize: true,
          });
          setResult(initialResult);
        }
      } catch (e: unknown) {
        setError(
          e instanceof Error
            ? e.message
            : "Could not connect to FastAPI backend on port 8000."
        );
      } finally {
        setInitialLoading(false);
      }
    })();
  }, []);

  async function handleSelectSynthetic(id: string) {
    setSelectedResumeId(id);
    setUploadedFile(null);
    const found = resumes.find((r) => r.id === id);
    if (!found || !jd) return;
    setResumeText(found.raw_text);
    setCandidateLabel(found.label);
    setError(null);
    setLoading(true);
    try {
      const res = await screenText({
        resume_text: found.raw_text,
        candidate_label: found.label,
        job_description: jd,
        anonymize,
      });
      setResult(res);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Screening failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleToggleAnonymize(nextAnonymize: boolean) {
    setAnonymize(nextAnonymize);
    if (!jd) return;
    if (uploadedFile) {
      setError(null);
      setLoading(true);
      try {
        const res = await screenUpload({
          file: uploadedFile,
          job_description: jd,
          anonymize: nextAnonymize,
        });
        setResult(res);
      } catch (err: unknown) {
        setError(
          err instanceof Error ? err.message : "Upload screening failed"
        );
      } finally {
        setLoading(false);
      }
    } else if (resumeText.trim().length >= 10) {
      setError(null);
      setLoading(true);
      try {
        const res = await screenText({
          resume_text: resumeText,
          candidate_label: candidateLabel || "Custom Resume",
          job_description: jd,
          anonymize: nextAnonymize,
        });
        setResult(res);
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : "Screening failed");
      } finally {
        setLoading(false);
      }
    }
  }

  async function handleScreenText() {
    if (!jd) return;
    if (uploadedFile && resumeText.trim().length === 0) {
      setError(null);
      setLoading(true);
      try {
        const res = await screenUpload({
          file: uploadedFile,
          job_description: jd,
          anonymize,
        });
        setResult(res);
      } catch (err: unknown) {
        setError(
          err instanceof Error ? err.message : "Upload screening failed"
        );
      } finally {
        setLoading(false);
      }
      return;
    }
    if (resumeText.trim().length < 10) {
      setError("Please provide at least 10 characters of resume text.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const res = await screenText({
        resume_text: resumeText,
        candidate_label: candidateLabel || "Custom Resume",
        job_description: jd,
        anonymize,
      });
      setResult(res);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Screening failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file || !jd) return;
    setError(null);
    setLoading(true);
    setUploadedFile(file);
    setCandidateLabel(anonymize ? "Uploaded Candidate" : file.name);
    setSelectedResumeId("custom-upload");
    try {
      const res = await screenUpload({ file, job_description: jd, anonymize });
      setResult(res);
      const lowerName = file.name.toLowerCase();
      if (lowerName.endsWith(".txt") || lowerName.endsWith(".md")) {
        // Keep original plain-text/markdown content separate from anonymized_text
        setResumeText(await file.text());
      } else {
        setResumeText("");
      }
    } catch (err: unknown) {
      setUploadedFile(null);
      setError(err instanceof Error ? err.message : "Upload screening failed");
    } finally {
      setLoading(false);
      e.target.value = "";
    }
  }

  async function handleCohortUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const files = Array.from(e.target.files || []);
    if (files.length === 0 || !jd) return;
    setError(null);
    setLoading(true);
    try {
      const results = await Promise.all(
        files.map(async (file, idx) => {
          const res = await screenUpload({
            file,
            job_description: jd,
            anonymize,
          });
          return {
            ...res,
            candidate_id: `UPL-${String(idx + 1).padStart(3, "0")}`,
          };
        })
      );
      results.sort((a, b) => {
        if (b.total_score !== a.total_score)
          return b.total_score - a.total_score;
        if (b.matched_required.length !== a.matched_required.length)
          return b.matched_required.length - a.matched_required.length;
        if (b.experience_years !== a.experience_years)
          return b.experience_years - a.experience_years;
        return b.matched_preferred.length - a.matched_preferred.length;
      });
      setUploadedCohort(results);
      setCohortMode("uploaded");
    } catch (err: unknown) {
      setError(
        err instanceof Error ? err.message : "Cohort upload screening failed"
      );
    } finally {
      setLoading(false);
      e.target.value = "";
    }
  }

  async function handleRunBatch() {
    if (!jd) return;
    setError(null);
    setLoading(true);
    try {
      const list = await screenBatch({ job_description: jd, anonymize });
      setCohortResults(list);
      setCohortConfigKey(JSON.stringify({ jd, anonymize }));
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Batch screening failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleRunEval() {
    if (!jd) return;
    setError(null);
    setLoading(true);
    try {
      const rep = await runEvaluation(jd);
      setEvalReport(rep);
      setEvalConfigKey(JSON.stringify(jd));
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Evaluation failed");
    } finally {
      setLoading(false);
    }
  }

  const displayedCohort =
    cohortMode === "uploaded" ? uploadedCohort : cohortResults;

  return (
    <div className="min-h-screen flex flex-col">
      {/* Top Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 min-h-16 py-2.5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-lg bg-indigo-600 text-white flex items-center justify-center shadow-sm">
              <Scale className="h-5 w-5" aria-hidden="true" />
            </div>
            <div>
              <h1 className="text-base font-semibold text-slate-900 leading-tight">
                FairScreen
              </h1>
              <p className="text-xs text-slate-500">
                Fair & Transparent CV/Resume Screener
              </p>
            </div>
          </div>

          <nav
            role="tablist"
            aria-label="Workspace sections"
            className="flex flex-wrap items-center gap-1 bg-slate-100 p-1 rounded-lg"
          >
            <button
              id="tab-single"
              role="tab"
              aria-selected={activeTab === "single"}
              aria-controls="panel-single"
              onClick={() => setActiveTab("single")}
              className={`px-3 py-1.5 rounded-md text-xs font-medium flex items-center gap-1.5 transition ${
                activeTab === "single"
                  ? "bg-white text-indigo-700 shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <FileText className="h-3.5 w-3.5" aria-hidden="true" />
              Screen Resume
            </button>
            <button
              id="tab-cohort"
              role="tab"
              aria-selected={activeTab === "cohort"}
              aria-controls="panel-cohort"
              onClick={() => {
                setActiveTab("cohort");
                const currentKey = JSON.stringify({ jd, anonymize });
                if (
                  cohortMode === "synthetic" &&
                  (cohortResults.length === 0 || cohortConfigKey !== currentKey)
                ) {
                  handleRunBatch();
                }
              }}
              className={`px-3 py-1.5 rounded-md text-xs font-medium flex items-center gap-1.5 transition ${
                activeTab === "cohort"
                  ? "bg-white text-indigo-700 shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <Users className="h-3.5 w-3.5" aria-hidden="true" />
              20-Resume Cohort
            </button>
            <button
              id="tab-eval"
              role="tab"
              aria-selected={activeTab === "eval"}
              aria-controls="panel-eval"
              onClick={() => {
                setActiveTab("eval");
                const currentKey = JSON.stringify(jd);
                if (!evalReport || evalConfigKey !== currentKey) {
                  handleRunEval();
                }
              }}
              className={`px-3 py-1.5 rounded-md text-xs font-medium flex items-center gap-1.5 transition ${
                activeTab === "eval"
                  ? "bg-white text-indigo-700 shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <FlaskConical className="h-3.5 w-3.5" aria-hidden="true" />
              Consistency & Rubric Eval
            </button>
          </nav>
        </div>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {error && (
          <div
            role="alert"
            className="mb-5 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 flex items-center gap-2"
          >
            <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
            <span>{error}</span>
          </div>
        )}

        {/* TAB 1: SINGLE RESUME SCREENER */}
        {activeTab === "single" && (
          <div
            id="panel-single"
            role="tabpanel"
            aria-labelledby="tab-single"
            className="grid grid-cols-1 lg:grid-cols-12 gap-6"
          >
            {/* Left Column: Input & Controls */}
            <div className="lg:col-span-5 space-y-5">
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <h2 className="text-sm font-semibold text-slate-900">
                    1. Resume Input
                  </h2>
                  <label
                    htmlFor="blind-screening-toggle"
                    className="inline-flex items-center gap-2 cursor-pointer text-xs font-medium text-slate-700"
                  >
                    <input
                      id="blind-screening-toggle"
                      type="checkbox"
                      checked={anonymize}
                      onChange={(e) => handleToggleAnonymize(e.target.checked)}
                      className="rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                    />
                    <ShieldCheck
                      className="h-4 w-4 text-emerald-600"
                      aria-hidden="true"
                    />
                    Blind Screening (Redact PII)
                  </label>
                </div>

                {/* Upload Dropzone */}
                <label
                  htmlFor="resume-file-input"
                  className="flex flex-col items-center justify-center border-2 border-dashed border-slate-300 rounded-lg p-4 hover:border-indigo-400 hover:bg-indigo-50/40 transition cursor-pointer"
                >
                  <Upload
                    className="h-5 w-5 text-indigo-600 mb-1"
                    aria-hidden="true"
                  />
                  <span className="text-xs font-medium text-slate-700">
                    Upload resume (.pdf, .docx, .txt, .md)
                  </span>
                  <span className="text-[11px] text-slate-400 mt-0.5 text-center">
                    Parsed locally by FastAPI — PII redacted before scoring
                  </span>
                  <input
                    id="resume-file-input"
                    type="file"
                    accept=".pdf,.docx,.txt,.md"
                    onChange={handleFileUpload}
                    className="hidden"
                  />
                </label>

                {uploadedFile && (
                  <div className="rounded-lg bg-indigo-50 border border-indigo-200 px-3 py-2 flex items-center justify-between gap-2 text-xs text-indigo-900">
                    <span className="truncate">
                      Uploaded file active:{" "}
                      <strong>
                        {anonymize
                          ? `Candidate file (${uploadedFile.name.split(".").pop()})`
                          : uploadedFile.name}
                      </strong>
                    </span>
                    <button
                      type="button"
                      onClick={() => setUploadedFile(null)}
                      className="text-indigo-700 hover:text-indigo-900 font-medium shrink-0"
                    >
                      Clear
                    </button>
                  </div>
                )}

                {/* Synthetic Dataset Selector */}
                <div>
                  <label
                    htmlFor="synthetic-resume-select"
                    className="block text-xs font-medium text-slate-600 mb-1"
                  >
                    Or choose from 20 Synthetic / Anonymized Resumes:
                  </label>
                  <select
                    id="synthetic-resume-select"
                    value={selectedResumeId}
                    disabled={loading}
                    onChange={(e) => handleSelectSynthetic(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:opacity-60"
                  >
                    {resumes.map((r) => (
                      <option key={r.id} value={r.id}>
                        {r.id} — {r.label}
                      </option>
                    ))}
                    {selectedResumeId === "custom-upload" && (
                      <option value="custom-upload">
                        Uploaded: {candidateLabel}
                      </option>
                    )}
                  </select>
                </div>

                {/* Resume Textarea */}
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <label
                      htmlFor="resume-text-input"
                      className="text-xs font-medium text-slate-600"
                    >
                      Resume Text (Original Input)
                    </label>
                    <span className="text-[11px] text-slate-400">
                      {resumeText ? resumeText.split("\n").length : 0} lines
                    </span>
                  </div>
                  <textarea
                    id="resume-text-input"
                    rows={10}
                    value={resumeText}
                    onChange={(e) => {
                      setResumeText(e.target.value);
                      if (uploadedFile) setUploadedFile(null);
                    }}
                    placeholder={
                      uploadedFile
                        ? "Binary file (.pdf/.docx) is active above. Inspect redacted text on the right, or paste text here to override."
                        : "Paste resume text here..."
                    }
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs font-mono text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>

                <button
                  onClick={handleScreenText}
                  disabled={loading}
                  className="w-full py-2.5 px-4 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-medium flex items-center justify-center gap-2 shadow-sm transition"
                >
                  {loading ? (
                    <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                  ) : (
                    <Sparkles className="h-4 w-4" aria-hidden="true" />
                  )}
                  {loading ? "Screening..." : "Screen Resume"}
                </button>
              </div>

              {/* Job Description Panel */}
              {jd && (
                <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
                  <div className="flex items-center justify-between">
                    <div>
                      <h2 className="text-sm font-semibold text-slate-900">
                        2. Target Role Requirements
                      </h2>
                      <p className="text-xs text-slate-500">{jd.title}</p>
                    </div>
                    <button
                      onClick={() => setShowJdEditor(!showJdEditor)}
                      className="text-xs font-medium text-indigo-600 hover:text-indigo-700"
                    >
                      {showJdEditor ? "Done" : "Edit Rules"}
                    </button>
                  </div>

                  {!showJdEditor ? (
                    <div className="space-y-2 text-xs">
                      <div>
                        <span className="font-medium text-slate-600">
                          Min Experience:{" "}
                        </span>
                        <span className="text-slate-800">
                          {jd.min_years_experience} years (20 pts)
                        </span>
                      </div>
                      <div>
                        <span className="font-medium text-slate-600">
                          Required (50 pts):{" "}
                        </span>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {jd.required_skills.map((s) => (
                            <span
                              key={s}
                              className="px-2 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200"
                            >
                              {s}
                            </span>
                          ))}
                        </div>
                      </div>
                      <div>
                        <span className="font-medium text-slate-600">
                          Preferred (20 pts):{" "}
                        </span>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {jd.preferred_skills.map((s) => (
                            <span
                              key={s}
                              className="px-2 py-0.5 rounded bg-slate-50 text-slate-600 border border-slate-200"
                            >
                              {s}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="space-y-3 text-xs">
                      <div>
                        <label
                          htmlFor="jd-title-input"
                          className="block font-medium text-slate-600 mb-1"
                        >
                          Role Title
                        </label>
                        <input
                          id="jd-title-input"
                          type="text"
                          value={jd.title}
                          onChange={(e) =>
                            setJd({ ...jd, title: e.target.value })
                          }
                          className="w-full rounded border border-slate-300 px-2.5 py-1.5"
                        />
                      </div>
                      <div>
                        <label
                          htmlFor="jd-min-exp-input"
                          className="block font-medium text-slate-600 mb-1"
                        >
                          Min Years Experience
                        </label>
                        <input
                          id="jd-min-exp-input"
                          type="number"
                          step="0.5"
                          min="0"
                          value={jd.min_years_experience}
                          onChange={(e) =>
                            setJd({
                              ...jd,
                              min_years_experience: Number(e.target.value),
                            })
                          }
                          className="w-full rounded border border-slate-300 px-2.5 py-1.5"
                        />
                      </div>
                      <div>
                        <label
                          htmlFor="jd-req-skills-input"
                          className="block font-medium text-slate-600 mb-1"
                        >
                          Required Skills (comma-separated)
                        </label>
                        <input
                          id="jd-req-skills-input"
                          type="text"
                          value={jd.required_skills.join(", ")}
                          onChange={(e) =>
                            setJd({
                              ...jd,
                              required_skills: e.target.value
                                .split(",")
                                .map((s) => s.trim())
                                .filter(Boolean),
                            })
                          }
                          className="w-full rounded border border-slate-300 px-2.5 py-1.5"
                        />
                      </div>
                      <div>
                        <label
                          htmlFor="jd-pref-skills-input"
                          className="block font-medium text-slate-600 mb-1"
                        >
                          Preferred Skills (comma-separated)
                        </label>
                        <input
                          id="jd-pref-skills-input"
                          type="text"
                          value={jd.preferred_skills.join(", ")}
                          onChange={(e) =>
                            setJd({
                              ...jd,
                              preferred_skills: e.target.value
                                .split(",")
                                .map((s) => s.trim())
                                .filter(Boolean),
                            })
                          }
                          className="w-full rounded border border-slate-300 px-2.5 py-1.5"
                        />
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Right Column: Transparent Match Results */}
            <div className="lg:col-span-7 space-y-5">
              {result ? (
                <>
                  {/* Score & Fairness Banner */}
                  <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                    <div className="flex flex-wrap items-start justify-between gap-4">
                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span
                            className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${tierBadgeStyle(
                              result.tier
                            )}`}
                          >
                            {result.tier}
                          </span>
                          {result.redaction.anonymized_applied && (
                            <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                              <ShieldCheck className="h-3.5 w-3.5" />
                              {result.redaction.pii_count} PII/Pedigree Redacted
                            </span>
                          )}
                        </div>
                        <h3 className="text-lg font-semibold text-slate-900">
                          {result.candidate_label}
                        </h3>
                        <p className="text-xs text-slate-500">
                          {result.explanation.summary}
                        </p>
                      </div>

                      <div className="text-right">
                        <div
                          className={`text-4xl font-bold tracking-tight ${scoreColor(
                            result.total_score
                          )}`}
                        >
                          {result.total_score}
                          <span className="text-base font-normal text-slate-400">
                            /100
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-500">
                          {result.experience_years} yrs exp detected
                        </p>
                      </div>
                    </div>

                    {/* Score Breakdown */}
                    <div className="mt-6 pt-5 border-t border-slate-100 space-y-3">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                          <BarChart3 className="h-3.5 w-3.5" />
                          Transparent Scoring Formula Breakdown
                        </h4>
                        <span className="text-[11px] text-slate-400">
                          Deterministic sum = {result.total_score}
                        </span>
                      </div>

                      <div className="space-y-3">
                        {result.score_breakdown.map((comp) => {
                          const pct =
                            comp.max_weighted_score > 0
                              ? (comp.weighted_score /
                                  comp.max_weighted_score) *
                                100
                              : 0;
                          return (
                            <div key={comp.name} className="space-y-1">
                              <div className="flex items-center justify-between text-xs">
                                <span className="font-medium text-slate-800">
                                  {comp.name}
                                </span>
                                <span className="font-mono text-slate-600">
                                  {comp.formula} ={" "}
                                  <strong className="text-slate-900">
                                    {comp.weighted_score}
                                  </strong>{" "}
                                  / {comp.max_weighted_score}
                                </span>
                              </div>
                              <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                                <div
                                  className="h-full rounded-full bg-indigo-600 transition-all duration-300"
                                  style={{ width: `${pct}%` }}
                                />
                              </div>
                              <p className="text-[11px] text-slate-500">
                                {comp.details}
                              </p>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  </div>

                  {/* Skills Match Matrix */}
                  <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                      Skills Extraction & Role Match
                    </h4>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <p className="text-xs font-medium text-slate-700 mb-2">
                          Required Skills ({result.matched_required.length}/
                          {result.matched_required.length +
                            result.missing_required.length}
                          )
                        </p>
                        <div className="flex flex-wrap gap-1.5">
                          {result.matched_required.map((s) => (
                            <span
                              key={s}
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200"
                            >
                              <CheckCircle2 className="h-3.5 w-3.5" />
                              {s}
                            </span>
                          ))}
                          {result.missing_required.map((s) => (
                            <span
                              key={s}
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium bg-rose-50 text-rose-700 border border-rose-200"
                            >
                              <XCircle className="h-3.5 w-3.5" />
                              {s}
                            </span>
                          ))}
                        </div>
                      </div>

                      <div>
                        <p className="text-xs font-medium text-slate-700 mb-2">
                          Preferred Skills ({result.matched_preferred.length}/
                          {result.matched_preferred.length +
                            result.missing_preferred.length}
                          )
                        </p>
                        <div className="flex flex-wrap gap-1.5">
                          {result.matched_preferred.map((s) => (
                            <span
                              key={s}
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium bg-sky-50 text-sky-700 border border-sky-200"
                            >
                              <CheckCircle2 className="h-3.5 w-3.5" />
                              {s}
                            </span>
                          ))}
                          {result.missing_preferred.map((s) => (
                            <span
                              key={s}
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium bg-slate-100 text-slate-500 border border-slate-200"
                            >
                              {s}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Auditable Explanation & Evidence */}
                  <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
                    <div className="flex items-center justify-between">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                        Auditable Match Explanation & Citations
                      </h4>
                      <button
                        onClick={() =>
                          setShowAnonymizedText(!showAnonymizedText)
                        }
                        className="text-xs font-medium text-indigo-600 hover:text-indigo-700 flex items-center gap-1"
                      >
                        {showAnonymizedText ? (
                          <>
                            <EyeOff className="h-3.5 w-3.5" /> Hide Redacted Text
                          </>
                        ) : (
                          <>
                            <Eye className="h-3.5 w-3.5" /> Inspect Redacted Text
                          </>
                        )}
                      </button>
                    </div>

                    {showAnonymizedText && (
                      <div className="rounded-lg bg-slate-900 text-slate-100 p-4 text-xs font-mono whitespace-pre-wrap max-h-64 overflow-y-auto">
                        {result.redaction.anonymized_text}
                      </div>
                    )}

                    <div className="space-y-3 text-xs">
                      {result.explanation.strengths.length > 0 && (
                        <div>
                          <p className="font-semibold text-emerald-800 mb-1.5">
                            Verified Strengths & Evidence Snippets
                          </p>
                          <ul className="space-y-1.5">
                            {result.explanation.strengths.map((s, idx) => (
                              <li
                                key={idx}
                                className="rounded-lg bg-emerald-50/60 border border-emerald-100 px-3 py-2 text-slate-700"
                              >
                                {s}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {result.explanation.gaps.length > 0 && (
                        <div>
                          <p className="font-semibold text-rose-800 mb-1.5">
                            Identified Gaps
                          </p>
                          <ul className="space-y-1.5">
                            {result.explanation.gaps.map((g, idx) => (
                              <li
                                key={idx}
                                className="rounded-lg bg-rose-50/60 border border-rose-100 px-3 py-2 text-slate-700"
                              >
                                {g}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}

                      <div className="rounded-lg bg-indigo-50/70 border border-indigo-100 px-3 py-2.5">
                        <p className="font-semibold text-indigo-900 mb-1">
                          Recommended Next Steps
                        </p>
                        <ul className="list-disc list-inside text-indigo-800 space-y-0.5">
                          {result.explanation.action_items.map((a, idx) => (
                            <li key={idx}>{a}</li>
                          ))}
                        </ul>
                      </div>

                      <div className="rounded-lg bg-slate-50 border border-slate-200 px-3 py-2 text-slate-600 flex items-start gap-2">
                        <ShieldCheck className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                        <span>{result.explanation.fairness_note}</span>
                      </div>
                    </div>
                  </div>
                </>
              ) : (
                <div
                  aria-live="polite"
                  className="bg-white rounded-xl border border-slate-200 p-12 text-center text-sm text-slate-500 flex items-center justify-center gap-2"
                >
                  {initialLoading && (
                    <Loader2 className="h-4 w-4 animate-spin text-indigo-600" aria-hidden="true" />
                  )}
                  <span>
                    {initialLoading
                      ? "Loading screening results..."
                      : "Select or upload a resume to inspect results."}
                  </span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* TAB 2: 20-RESUME COHORT */}
        {activeTab === "cohort" && (
          <div
            id="panel-cohort"
            role="tabpanel"
            aria-labelledby="tab-cohort"
            className="space-y-5"
          >
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
              <div>
                <h2 className="text-base font-semibold text-slate-900">
                  {cohortMode === "uploaded"
                    ? "Custom Uploaded Cohort Screening"
                    : "20-Resume Synthetic Cohort Screening"}
                </h2>
                <p className="text-xs text-slate-500">
                  {cohortMode === "uploaded"
                    ? `${uploadedCohort.length} uploaded resumes scored deterministically`
                    : "All 20 anonymized resumes scored deterministically"}{" "}
                  against <strong>{jd?.title}</strong> (Blind Screening:{" "}
                  {anonymize ? "ON" : "OFF"}).
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <div className="flex items-center bg-slate-100 p-0.5 rounded-lg text-xs">
                  <button
                    type="button"
                    onClick={() => {
                      setCohortMode("synthetic");
                      if (cohortResults.length === 0) handleRunBatch();
                    }}
                    className={`px-2.5 py-1 rounded-md font-medium transition ${
                      cohortMode === "synthetic"
                        ? "bg-white text-indigo-700 shadow-sm"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    20 Synthetic
                  </button>
                  <button
                    type="button"
                    onClick={() => setCohortMode("uploaded")}
                    className={`px-2.5 py-1 rounded-md font-medium transition ${
                      cohortMode === "uploaded"
                        ? "bg-white text-indigo-700 shadow-sm"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    Uploaded ({uploadedCohort.length})
                  </button>
                </div>

                <label
                  htmlFor="cohort-upload-input"
                  className="px-3 py-2 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 text-xs font-medium shadow-sm cursor-pointer inline-flex items-center gap-1.5"
                >
                  <Upload className="h-3.5 w-3.5 text-indigo-600" aria-hidden="true" />
                  Upload Cohort Files
                  <input
                    id="cohort-upload-input"
                    type="file"
                    multiple
                    accept=".pdf,.docx,.txt,.md"
                    onChange={handleCohortUpload}
                    className="hidden"
                  />
                </label>

                {cohortMode === "synthetic" && (
                  <button
                    onClick={handleRunBatch}
                    disabled={loading}
                    className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-medium shadow-sm inline-flex items-center gap-1.5"
                  >
                    {loading && (
                      <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
                    )}
                    {loading ? "Screening..." : "Re-run All 20"}
                  </button>
                )}
              </div>
            </div>

            {displayedCohort.length === 0 ? (
              <div className="bg-white rounded-xl border border-slate-200 p-10 text-center text-xs text-slate-500">
                {cohortMode === "uploaded"
                  ? "No uploaded cohort yet. Use 'Upload Cohort Files' above to rank multiple .pdf, .docx, .txt, or .md resumes."
                  : "Loading cohort results..."}
              </div>
            ) : (
              <>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                    <p className="text-xs text-slate-500">Total Screened</p>
                    <p className="text-2xl font-bold text-slate-900 mt-1">
                      {displayedCohort.length}
                    </p>
                  </div>
                  <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                    <p className="text-xs text-slate-500">Strong Matches (80+)</p>
                    <p className="text-2xl font-bold text-emerald-600 mt-1">
                      {displayedCohort.filter((r) => r.total_score >= 80).length}
                    </p>
                  </div>
                  <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                    <p className="text-xs text-slate-500">Cohort Mean Score</p>
                    <p className="text-2xl font-bold text-indigo-600 mt-1">
                      {(
                        displayedCohort.reduce((a, b) => a + b.total_score, 0) /
                        displayedCohort.length
                      ).toFixed(1)}
                    </p>
                  </div>
                  <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                    <p className="text-xs text-slate-500">PII Items Redacted</p>
                    <p className="text-2xl font-bold text-slate-900 mt-1">
                      {displayedCohort.reduce(
                        (a, b) => a + b.redaction.pii_count,
                        0
                      )}
                    </p>
                  </div>
                </div>

                <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                        <tr>
                          <th className="px-4 py-3 font-semibold">Rank</th>
                          <th className="px-4 py-3 font-semibold">Candidate</th>
                          <th className="px-4 py-3 font-semibold">Score</th>
                          <th className="px-4 py-3 font-semibold">Tier</th>
                          <th className="px-4 py-3 font-semibold">Req Skills</th>
                          <th className="px-4 py-3 font-semibold">Exp</th>
                          <th className="px-4 py-3 font-semibold">PII Redacted</th>
                          <th className="px-4 py-3 font-semibold text-right">
                            Inspect
                          </th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {displayedCohort.map((item, idx) => {
                          const firstRank =
                            displayedCohort.findIndex(
                              (c) => c.total_score === item.total_score
                            ) + 1;
                          const isTied =
                            (idx > 0 &&
                              displayedCohort[idx - 1].total_score ===
                                item.total_score) ||
                            (idx < displayedCohort.length - 1 &&
                              displayedCohort[idx + 1].total_score ===
                                item.total_score);
                          const rankLabel = isTied
                            ? `T-#${firstRank}`
                            : `#${idx + 1}`;
                          return (
                            <tr
                              key={item.candidate_id || idx}
                              className="hover:bg-slate-50/70"
                            >
                              <td className="px-4 py-3 font-mono text-slate-500">
                                {rankLabel}
                              </td>
                            <td className="px-4 py-3">
                              <div className="font-medium text-slate-900">
                                {item.candidate_id}
                              </div>
                              <div className="text-[11px] text-slate-500">
                                {item.candidate_label}
                              </div>
                            </td>
                            <td
                              className={`px-4 py-3 font-bold text-sm ${scoreColor(
                                item.total_score
                              )}`}
                            >
                              {item.total_score}
                            </td>
                            <td className="px-4 py-3">
                              <span
                                className={`px-2 py-0.5 rounded-full text-[11px] font-medium border ${tierBadgeStyle(
                                  item.tier
                                )}`}
                              >
                                {item.tier}
                              </span>
                            </td>
                            <td className="px-4 py-3 font-mono">
                              {item.matched_required.length}/
                              {item.matched_required.length +
                                item.missing_required.length}
                            </td>
                            <td className="px-4 py-3">
                              {item.experience_years} yrs
                            </td>
                            <td className="px-4 py-3 text-slate-500">
                              {item.redaction.pii_count} items
                            </td>
                            <td className="px-4 py-3 text-right">
                              <button
                                onClick={() => {
                                  if (
                                    cohortMode === "synthetic" &&
                                    item.candidate_id
                                  ) {
                                    handleSelectSynthetic(item.candidate_id);
                                  } else {
                                    setResult(item);
                                    setSelectedResumeId("custom-upload");
                                    setCandidateLabel(item.candidate_label);
                                  }
                                  setActiveTab("single");
                                }}
                                className="text-indigo-600 hover:text-indigo-800 font-medium"
                              >
                                View Explanation →
                              </button>
                            </td>
                          </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                </div>
              </>
            )}
          </div>
        )}

        {/* TAB 3: CONSISTENCY & RUBRIC EVAL LAB */}
        {activeTab === "eval" && (
          <div
            id="panel-eval"
            role="tabpanel"
            aria-labelledby="tab-eval"
            className="space-y-5"
          >
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
              <div>
                <h2 className="text-base font-semibold text-slate-900">
                  Consistency Tests & Explanation Quality Rubric
                </h2>
                <p className="text-xs text-slate-500">
                  Automated verification of determinism, PII/pedigree invariance,
                  synonym invariance, monotonicity, and 5-dimension explanation
                  quality across all 20 resumes.
                </p>
              </div>
              <button
                onClick={handleRunEval}
                disabled={loading}
                className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-medium shadow-sm"
              >
                {loading ? "Running..." : "Re-run Evaluation Suite"}
              </button>
            </div>

            {evalReport && (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                    <p className="text-xs text-slate-500">
                      Consistency Test Pass Rate
                    </p>
                    <p className="text-3xl font-bold text-emerald-600 mt-1">
                      {evalReport.consistency_pass_rate}%
                    </p>
                    <p className="text-xs text-slate-500 mt-1">
                      {
                        evalReport.consistency_tests.filter((t) => t.passed)
                          .length
                      }{" "}
                      of {evalReport.consistency_tests.length} invariant checks
                      passed
                    </p>
                  </div>
                  <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                    <p className="text-xs text-slate-500">
                      Mean Explanation Quality Rubric Score
                    </p>
                    <p className="text-3xl font-bold text-indigo-600 mt-1">
                      {evalReport.average_rubric_score}
                      <span className="text-base font-normal text-slate-400">
                        /100
                      </span>
                    </p>
                    <p className="text-xs text-slate-500 mt-1">
                      Evaluated across {evalReport.rubric_reports.length}{" "}
                      synthetic resumes (5 dimensions × 20 pts)
                    </p>
                  </div>
                </div>

                {/* Consistency Tests */}
                <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
                  <h3 className="text-sm font-semibold text-slate-900">
                    Consistency & Fairness Invariance Tests
                  </h3>
                  <div className="space-y-2.5">
                    {evalReport.consistency_tests.map((test) => (
                      <div
                        key={test.name}
                        className="rounded-lg border border-slate-200 p-3.5 flex items-start justify-between gap-4"
                      >
                        <div className="space-y-0.5">
                          <div className="flex items-center gap-2">
                            {test.passed ? (
                              <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                            ) : (
                              <XCircle className="h-4 w-4 text-rose-600" />
                            )}
                            <span className="text-xs font-semibold text-slate-900">
                              {test.name}
                            </span>
                          </div>
                          <p className="text-xs text-slate-600 pl-6">
                            {test.details}
                          </p>
                        </div>
                        <span
                          className={`px-2 py-0.5 rounded text-[11px] font-mono shrink-0 ${
                            test.passed
                              ? "bg-emerald-50 text-emerald-700"
                              : "bg-rose-50 text-rose-700"
                          }`}
                        >
                          Δ = {test.max_score_delta}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Rubric Breakdown Table */}
                <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
                  <div className="px-5 py-4 border-b border-slate-200">
                    <h3 className="text-sm font-semibold text-slate-900">
                      Explanation Quality Rubric (Per-Resume Audit)
                    </h3>
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                        <tr>
                          <th className="px-4 py-3 font-semibold">Candidate</th>
                          <th className="px-4 py-3 font-semibold">
                            Groundedness
                          </th>
                          <th className="px-4 py-3 font-semibold">Math</th>
                          <th className="px-4 py-3 font-semibold">
                            Completeness
                          </th>
                          <th className="px-4 py-3 font-semibold">Fairness</th>
                          <th className="px-4 py-3 font-semibold">Clarity</th>
                          <th className="px-4 py-3 font-semibold text-right">
                            Total
                          </th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {evalReport.rubric_reports.map((rep) => (
                          <tr key={rep.candidate_id}>
                            <td className="px-4 py-2.5">
                              <span className="font-medium text-slate-900">
                                {rep.candidate_id}
                              </span>{" "}
                              <span className="text-slate-500">
                                — {rep.candidate_label}
                              </span>
                            </td>
                            {rep.dimensions.map((d) => (
                              <td
                                key={d.dimension}
                                title={d.notes}
                                className="px-4 py-2.5 font-mono text-slate-700"
                              >
                                {d.score}/{d.max_score}
                              </td>
                            ))}
                            <td className="px-4 py-2.5 text-right font-bold text-emerald-600 font-mono">
                              {rep.total_rubric_score}/100
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
