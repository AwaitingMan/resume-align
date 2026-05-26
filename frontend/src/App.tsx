import { useState } from "react";
import { analyzeResume, exportMarkdown } from "./api/client";
import { EvidenceMappingTable } from "./components/EvidenceMappingTable";
import { JDAnalysisPanel } from "./components/JDAnalysisPanel";
import { MarkdownExportPanel } from "./components/MarkdownExportPanel";
import { MatchScoreCard } from "./components/MatchScoreCard";
import { MissingRequirementsPanel } from "./components/MissingRequirementsPanel";
import { RawJsonDebug } from "./components/RawJsonDebug";
import { ResumeChunksPanel } from "./components/ResumeChunksPanel";
import { RewriteSuggestionsPanel } from "./components/RewriteSuggestionsPanel";
import { suggestionKey } from "./components/RewriteSuggestionsPanel";
import { TextInputPanel } from "./components/TextInputPanel";
import type { AnalysisReport, SuggestionStatus } from "./types/analysis";

const SAMPLE_RESUME = `Alex Chen
Software Engineer

Summary
Backend-focused software engineer with experience building internal tools, Python APIs, and data workflows.

Skills
Python, FastAPI, SQL, PostgreSQL, Docker, React

Experience
Software Engineer, ExampleCo
- Built Python and FastAPI services for internal workflow automation.
- Designed SQL data models and optimized reporting queries.
- Collaborated with frontend engineers to connect React interfaces to backend APIs.

Projects
- Created a resume analysis prototype that parsed text input and generated structured summaries.
- Containerized local development services with Docker for repeatable team setup.`;

const SAMPLE_JOB_DESCRIPTION = `We are hiring a software engineer to build and maintain internal web applications.

Required:
- Experience with Python and FastAPI.
- Ability to design APIs and work with SQL databases.
- Collaborate with frontend engineers.
- Experience with AWS cloud services.

Preferred:
- React experience.
- PostgreSQL or Docker experience.
- Clear communication of technical tradeoffs.`;

export default function App() {
  const [resumeText, setResumeText] = useState(SAMPLE_RESUME);
  const [jobDescription, setJobDescription] = useState(SAMPLE_JOB_DESCRIPTION);
  const [report, setReport] = useState<AnalysisReport | null>(null);
  const [localStatuses, setLocalStatuses] = useState<Record<string, SuggestionStatus>>({});
  const [isLoading, setIsLoading] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [exportErrorMessage, setExportErrorMessage] = useState<string | null>(null);
  const [exportNotice, setExportNotice] = useState<string | null>(null);
  const [markdownPreview, setMarkdownPreview] = useState("");

  async function handleAnalyze() {
    if (!resumeText.trim() || !jobDescription.trim()) {
      setErrorMessage("Resume and job description are both required.");
      return;
    }
    setIsLoading(true);
    setErrorMessage(null);
    setExportErrorMessage(null);
    setExportNotice(null);
    setLocalStatuses({});
    setMarkdownPreview("");
    try {
      const analysis = await analyzeResume({
        resume_text: resumeText,
        job_description: jobDescription
      });
      setReport(analysis);
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Analyze request failed.");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleExportMarkdown(includeAll: boolean) {
    if (!report) {
      return;
    }
    const suggestions = suggestionsWithLocalStatuses();
    const acceptedSuggestions = suggestions.filter((suggestion) => suggestion.status === "accepted");
    if (!includeAll && acceptedSuggestions.length === 0) {
      setExportErrorMessage("No accepted suggestions to export.");
      setMarkdownPreview("");
      setExportNotice(null);
      return;
    }

    setIsExporting(true);
    setExportErrorMessage(null);
    setExportNotice(null);
    try {
      const markdown = await exportMarkdown({
        rewrite_suggestions: includeAll ? suggestions : acceptedSuggestions,
        job_requirements: report.job_requirements,
        resume_chunks: report.resume_chunks,
        include_all: includeAll
      });
      setMarkdownPreview(markdown);
      setExportNotice(includeAll ? "Exported all suggestions." : "Exported accepted suggestions.");
    } catch (error) {
      setExportErrorMessage(error instanceof Error ? error.message : "Markdown export failed.");
    } finally {
      setIsExporting(false);
    }
  }

  function suggestionsWithLocalStatuses() {
    if (!report) {
      return [];
    }
    return report.rewrite_suggestions.map((suggestion, index) => {
      const key = suggestionKey(suggestion, index);
      return {
        ...suggestion,
        status: localStatuses[key] ?? suggestion.status
      };
    });
  }

  async function handleCopyMarkdown() {
    if (!markdownPreview) {
      return;
    }
    setExportErrorMessage(null);
    setExportNotice(null);
    try {
      await navigator.clipboard.writeText(markdownPreview);
      setExportNotice("Markdown copied to clipboard.");
    } catch {
      setExportErrorMessage("Copy failed. Select the preview text and copy it manually.");
    }
  }

  function handleDownloadMarkdown() {
    if (!markdownPreview) {
      return;
    }
    const blob = new Blob([markdownPreview], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "resumealign_export.md";
    link.click();
    URL.revokeObjectURL(url);
    setExportNotice("Downloaded resumealign_export.md.");
  }

  const suggestionsForExport = suggestionsWithLocalStatuses();
  const acceptedSuggestionCount = suggestionsForExport.filter((suggestion) => suggestion.status === "accepted").length;

  return (
    <main className="app-shell">
      <header className="app-header">
        <div>
          <h1>ResumeAlign</h1>
          <p>Evidence-based resume and job description matching</p>
        </div>
        <button className="primary-button" type="button" onClick={handleAnalyze} disabled={isLoading}>
          {isLoading ? "Analyzing..." : "Analyze"}
        </button>
      </header>

      <section className="demo-note">
        <strong>Demo flow</strong>
        <span>Paste or use samples, analyze evidence coverage, accept supported rewrites, then export Markdown.</span>
      </section>

      <section className="input-grid">
        <TextInputPanel
          title="Resume Input"
          value={resumeText}
          placeholder="Paste resume text"
          sampleLabel="Sample"
          onChange={setResumeText}
          onUseSample={() => setResumeText(SAMPLE_RESUME)}
        />
        <TextInputPanel
          title="Job Description Input"
          value={jobDescription}
          placeholder="Paste job description"
          sampleLabel="Sample"
          onChange={setJobDescription}
          onUseSample={() => setJobDescription(SAMPLE_JOB_DESCRIPTION)}
        />
      </section>

      {errorMessage && <div className="error-banner">{errorMessage}</div>}

      {report ? (
        <div className="results-flow">
          <MatchScoreCard
            overallScore={report.overall_score}
            componentScores={report.component_scores}
            analysisId={report.analysis_id}
          />
          <JDAnalysisPanel
            requirements={report.job_requirements}
            keywords={report.job_keywords}
            senioritySignals={report.seniority_signals}
          />
          <MissingRequirementsPanel missingRequirements={report.missing_requirements} />
          <EvidenceMappingTable matches={report.matches} />
          <ResumeChunksPanel chunks={report.resume_chunks} />
          <RewriteSuggestionsPanel
            suggestions={report.rewrite_suggestions}
            localStatuses={localStatuses}
            onStatusChange={(key, status) =>
              setLocalStatuses((current) => ({
                ...current,
                [key]: status
              }))
            }
            onAfterStatusChange={() => {
              setMarkdownPreview("");
              setExportErrorMessage(null);
              setExportNotice(null);
            }}
          />
          <MarkdownExportPanel
            markdown={markdownPreview}
            errorMessage={exportErrorMessage}
            noticeMessage={exportNotice}
            isExporting={isExporting}
            acceptedCount={acceptedSuggestionCount}
            totalCount={suggestionsForExport.length}
            onExportAccepted={() => handleExportMarkdown(false)}
            onExportAll={() => handleExportMarkdown(true)}
            onCopy={handleCopyMarkdown}
            onDownload={handleDownloadMarkdown}
          />
          <RawJsonDebug report={report} />
        </div>
      ) : (
        <section className="empty-results">
          <h2>Analysis Results</h2>
          <p>Run an analysis to view score, evidence mappings, rewrite suggestions, and warnings.</p>
        </section>
      )}
    </main>
  );
}
