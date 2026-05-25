import { useState } from "react";
import { analyzeResume } from "./api/client";
import { EvidenceMappingTable } from "./components/EvidenceMappingTable";
import { JDAnalysisPanel } from "./components/JDAnalysisPanel";
import { MatchScoreCard } from "./components/MatchScoreCard";
import { MissingRequirementsPanel } from "./components/MissingRequirementsPanel";
import { RawJsonDebug } from "./components/RawJsonDebug";
import { ResumeChunksPanel } from "./components/ResumeChunksPanel";
import { RewriteSuggestionsPanel } from "./components/RewriteSuggestionsPanel";
import { TextInputPanel } from "./components/TextInputPanel";
import type { AnalysisReport, SuggestionStatus } from "./types/analysis";

const SAMPLE_RESUME = `Alex Chen
Software Engineer

Summary
Backend-focused software engineer with experience building Python APIs and data workflows.

Skills
Python, FastAPI, SQL, PostgreSQL, Docker, React

Experience
Software Engineer, ExampleCo
- Built FastAPI services for internal workflow automation.
- Designed SQL data models and optimized reporting queries.
- Collaborated with frontend engineers to connect React interfaces to backend APIs.

Projects
- Created a resume analysis prototype that parsed text input and generated structured summaries.`;

const SAMPLE_JOB_DESCRIPTION = `We are hiring a software engineer to build and maintain internal web applications.

Required:
- Experience with Python and FastAPI.
- Ability to design APIs and work with SQL databases.
- Collaborate with frontend engineers.

Preferred:
- React experience.
- PostgreSQL or Docker experience.`;

export default function App() {
  const [resumeText, setResumeText] = useState(SAMPLE_RESUME);
  const [jobDescription, setJobDescription] = useState(SAMPLE_JOB_DESCRIPTION);
  const [report, setReport] = useState<AnalysisReport | null>(null);
  const [localStatuses, setLocalStatuses] = useState<Record<string, SuggestionStatus>>({});
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  async function handleAnalyze() {
    setIsLoading(true);
    setErrorMessage(null);
    setLocalStatuses({});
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

