export interface JobDescriptionInput {
  id: string;
  title: string;
  department?: string;
  min_years_experience: number;
  required_skills: string[];
  preferred_skills: string[];
  raw_text: string;
}

export interface SyntheticResume {
  id: string;
  label: string;
  category: string;
  raw_text: string;
}

export interface ExtractedSkill {
  canonical_name: string;
  matched_aliases: string[];
  evidence_snippets: string[];
  line_numbers: number[];
}

export interface RedactionReport {
  anonymized_applied: boolean;
  redacted_fields: string[];
  pii_count: number;
  anonymized_text: string;
}

export interface ScoreComponent {
  name: string;
  weight: number;
  raw_score: number;
  weighted_score: number;
  max_weighted_score: number;
  formula: string;
  details: string;
}

export interface ScreeningExplanation {
  summary: string;
  strengths: string[];
  gaps: string[];
  fairness_note: string;
  action_items: string[];
  full_narrative: string;
}

export interface ScreeningResult {
  candidate_id: string | null;
  candidate_label: string;
  total_score: number;
  tier: string;
  experience_years: number;
  experience_evidence: string[];
  matched_required: string[];
  missing_required: string[];
  matched_preferred: string[];
  missing_preferred: string[];
  extracted_skills: ExtractedSkill[];
  impact_signals: string[];
  score_breakdown: ScoreComponent[];
  explanation: ScreeningExplanation;
  redaction: RedactionReport;
}

export interface ConsistencyTestCase {
  name: string;
  passed: boolean;
  details: string;
  max_score_delta: number;
}

export interface RubricDimensionScore {
  dimension: string;
  score: number;
  max_score: number;
  notes: string;
}

export interface ExplanationRubricReport {
  candidate_id: string;
  candidate_label: string;
  total_rubric_score: number;
  dimensions: RubricDimensionScore[];
}

export interface EvaluationSuiteReport {
  consistency_tests: ConsistencyTestCase[];
  consistency_pass_rate: number;
  average_rubric_score: number;
  rubric_reports: ExplanationRubricReport[];
}
