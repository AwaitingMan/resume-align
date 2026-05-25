import type { RewriteSuggestion, SuggestionStatus } from "../types/analysis";

interface RewriteSuggestionsPanelProps {
  suggestions: RewriteSuggestion[];
  localStatuses: Record<string, SuggestionStatus>;
  onStatusChange: (key: string, status: SuggestionStatus) => void;
  onAfterStatusChange?: () => void;
}

export function RewriteSuggestionsPanel({
  suggestions,
  localStatuses,
  onStatusChange,
  onAfterStatusChange
}: RewriteSuggestionsPanelProps) {
  return (
    <section className="panel">
      <h2>Rewrite Suggestions</h2>
      {suggestions.length === 0 ? (
        <p className="empty-state">
          No rewrite suggestions generated. This usually means no strong or partial evidence matches were found.
        </p>
      ) : (
        <div className="suggestion-list">
          {suggestions.map((suggestion, index) => {
            const key = suggestionKey(suggestion, index);
            const status = localStatuses[key] ?? suggestion.status;
            return (
              <article className={`suggestion-item risk-${suggestion.risk_level}`} key={key}>
                <div className="suggestion-topline">
                  <span className={`risk-tag risk-${suggestion.risk_level}`}>risk: {suggestion.risk_level}</span>
                  <span className="tag">status: {status}</span>
                </div>
                <div className="compare-grid">
                  <div>
                    <h3>Original</h3>
                    <p>{suggestion.original_text}</p>
                  </div>
                  <div>
                    <h3>Suggested</h3>
                    <p>{suggestion.rewritten_text}</p>
                  </div>
                </div>
                <div className="suggestion-meta">
                  <span>Requirements: {suggestion.matched_requirement_ids.join(", ") || "-"}</span>
                  <span>Evidence: {suggestion.supporting_evidence_ids.join(", ") || "-"}</span>
                </div>
                {suggestion.unsupported_claims.length > 0 && (
                  <div className="warning-block">
                    <strong>Unsupported Claims</strong>
                    <ul>
                      {suggestion.unsupported_claims.map((claim) => (
                        <li key={claim}>{claim}</li>
                      ))}
                    </ul>
                  </div>
                )}
                <div className="button-row">
                  <button
                    type="button"
                    onClick={() => {
                      onStatusChange(key, "accepted");
                      onAfterStatusChange?.();
                    }}
                  >
                    Accept
                  </button>
                  <button
                    className="secondary-button"
                    type="button"
                    onClick={() => {
                      onStatusChange(key, "rejected");
                      onAfterStatusChange?.();
                    }}
                  >
                    Reject
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}

export function suggestionKey(suggestion: RewriteSuggestion, index: number) {
  return `${suggestion.original_chunk_id}-${index}`;
}
