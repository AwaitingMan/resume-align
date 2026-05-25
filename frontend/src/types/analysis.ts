export type RequirementCategory =
  | "required_skill"
  | "preferred_skill"
  | "responsibility"
  | "keyword";

export type Importance = "high" | "medium" | "low";
export type ChunkType = "bullet" | "paragraph" | "skill_list" | "heading";
export type SupportLevel = "strong" | "partial" | "weak" | "missing";
export type RiskLevel = "low" | "medium" | "high";
export type SuggestionStatus = "pending" | "accepted" | "rejected";

export interface ComponentScores {
  required_skill_coverage: number;
  responsibility_coverage: number;
  evidence_strength: number;
  preferred_skill_coverage: number;
}

export interface JobRequirement {
  id: string;
  category: RequirementCategory;
  text: string;
  keywords: string[];
  importance: Importance;
}

export interface ResumeChunk {
  id: string;
  order_index: number;
  section: string;
  source_title: string;
  chunk_type: ChunkType;
  text: string;
  skills: string[];
  metadata: Record<string, unknown>;
}

export interface EvidenceMatch {
  requirement_id: string;
  chunk_id: string;
  similarity_score: number;
  support_level: SupportLevel;
  reason: string;
}

export interface RewriteSuggestion {
  original_chunk_id: string;
  matched_requirement_ids: string[];
  original_text: string;
  rewritten_text: string;
  supporting_evidence_ids: string[];
  unsupported_claims: string[];
  risk_level: RiskLevel;
  status: SuggestionStatus;
}

export interface AnalysisReport {
  analysis_id: string;
  overall_score: number;
  component_scores: ComponentScores;
  required_skill_coverage: number;
  preferred_skill_coverage: number;
  evidence_strength: number;
  responsibility_coverage: number;
  missing_requirements: string[];
  seniority_signals: string[];
  job_keywords: string[];
  job_requirements: JobRequirement[];
  resume_chunks: ResumeChunk[];
  matches: EvidenceMatch[];
  rewrite_suggestions: RewriteSuggestion[];
}

export interface AnalyzeRequest {
  resume_text: string;
  job_description: string;
}

