import type { JobRequirement } from "../types/analysis";

interface JDAnalysisPanelProps {
  requirements: JobRequirement[];
  keywords: string[];
  senioritySignals: string[];
}

export function JDAnalysisPanel({ requirements, keywords, senioritySignals }: JDAnalysisPanelProps) {
  return (
    <section className="panel">
      <h2>JD Analysis</h2>
      <div className="inline-list">
        <strong>Keywords</strong>
        <span>{keywords.length ? keywords.join(", ") : "None"}</span>
      </div>
      <div className="inline-list">
        <strong>Seniority</strong>
        <span>{senioritySignals.length ? senioritySignals.join(", ") : "None"}</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Category</th>
              <th>Requirement</th>
              <th>Keywords</th>
              <th>Importance</th>
            </tr>
          </thead>
          <tbody>
            {requirements.map((requirement) => (
              <tr key={requirement.id}>
                <td>
                  <span className="tag">{requirement.category}</span>
                </td>
                <td>{requirement.text}</td>
                <td>{requirement.keywords.join(", ") || "-"}</td>
                <td>{requirement.importance}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

