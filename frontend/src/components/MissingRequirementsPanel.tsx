interface MissingRequirementsPanelProps {
  missingRequirements: string[];
}

export function MissingRequirementsPanel({ missingRequirements }: MissingRequirementsPanelProps) {
  return (
    <section className="panel">
      <h2>Missing Requirements</h2>
      {missingRequirements.length === 0 ? (
        <p className="empty-state">No missing requirements detected.</p>
      ) : (
        <ul className="stack-list">
          {missingRequirements.map((requirement) => (
            <li key={requirement}>{requirement}</li>
          ))}
        </ul>
      )}
    </section>
  );
}

