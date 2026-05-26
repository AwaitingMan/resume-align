import type {
  AnalysisReport,
  AnalyzeRequest,
  JobRequirement,
  ResumeChunk,
  RewriteSuggestion
} from "../types/analysis";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export async function analyzeResume(request: AnalyzeRequest): Promise<AnalysisReport> {
  const response = await postJson("/analyze", request);

  if (!response.ok) {
    const message = await readErrorMessage(response);
    throw new Error(message);
  }

  return response.json() as Promise<AnalysisReport>;
}

export async function exportMarkdown(request: {
  rewrite_suggestions: RewriteSuggestion[];
  job_requirements?: JobRequirement[];
  resume_chunks?: ResumeChunk[];
  include_all?: boolean;
}): Promise<string> {
  const response = await postJson("/export/markdown", request);

  if (!response.ok) {
    const message = await readErrorMessage(response);
    throw new Error(message);
  }

  const payload = (await response.json()) as { markdown: string };
  return payload.markdown;
}

async function postJson(path: string, payload: unknown): Promise<Response> {
  try {
    return await fetch(`${API_BASE_URL}${path}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(payload)
    });
  } catch {
    throw new Error(
      `Could not reach the backend at ${API_BASE_URL}. Start FastAPI and check VITE_API_BASE_URL.`
    );
  }
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const payload = await response.json();
    return payload?.error?.message ?? `Request failed with ${response.status}`;
  } catch {
    return `Request failed with ${response.status}`;
  }
}
