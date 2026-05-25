import type { AnalysisReport, AnalyzeRequest, RewriteSuggestion } from "../types/analysis";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export async function analyzeResume(request: AnalyzeRequest): Promise<AnalysisReport> {
  const response = await fetch(`${API_BASE_URL}/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(request)
  });

  if (!response.ok) {
    const message = await readErrorMessage(response);
    throw new Error(message);
  }

  return response.json() as Promise<AnalysisReport>;
}

export async function exportMarkdown(request: {
  rewrite_suggestions: RewriteSuggestion[];
  include_all?: boolean;
}): Promise<string> {
  const response = await fetch(`${API_BASE_URL}/export/markdown`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(request)
  });

  if (!response.ok) {
    const message = await readErrorMessage(response);
    throw new Error(message);
  }

  const payload = (await response.json()) as { markdown: string };
  return payload.markdown;
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const payload = await response.json();
    return payload?.error?.message ?? `Request failed with ${response.status}`;
  } catch {
    return `Request failed with ${response.status}`;
  }
}
