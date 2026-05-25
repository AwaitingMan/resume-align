import type { ComponentScores } from "../types/analysis";

interface MatchScoreCardProps {
  overallScore: number;
  componentScores: ComponentScores;
  analysisId: string;
}

export function MatchScoreCard({ overallScore, componentScores, analysisId }: MatchScoreCardProps) {
  return (
    <section className="score-band">
      <div className="score-main">
        <span className="score-label">Overall</span>
        <strong>{overallScore}</strong>
        <span className="analysis-id">{analysisId}</span>
      </div>
      <div className="score-grid">
        <ScoreItem label="Required" value={componentScores.required_skill_coverage} />
        <ScoreItem label="Preferred" value={componentScores.preferred_skill_coverage} />
        <ScoreItem label="Responsibilities" value={componentScores.responsibility_coverage} />
        <ScoreItem label="Evidence" value={componentScores.evidence_strength} />
      </div>
    </section>
  );
}

function ScoreItem({ label, value }: { label: string; value: number }) {
  return (
    <div className="score-item">
      <span>{label}</span>
      <strong>{Math.round(value * 100)}%</strong>
    </div>
  );
}

