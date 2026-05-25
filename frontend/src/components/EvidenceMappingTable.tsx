import type { EvidenceMatch } from "../types/analysis";

interface EvidenceMappingTableProps {
  matches: EvidenceMatch[];
}

export function EvidenceMappingTable({ matches }: EvidenceMappingTableProps) {
  return (
    <section className="panel">
      <h2>Evidence Mapping</h2>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Requirement</th>
              <th>Chunk</th>
              <th>Similarity</th>
              <th>Support</th>
              <th>Reason</th>
            </tr>
          </thead>
          <tbody>
            {matches.map((match, index) => (
              <tr key={`${match.requirement_id}-${match.chunk_id}-${index}`}>
                <td>{match.requirement_id}</td>
                <td>{match.chunk_id || "-"}</td>
                <td>{match.similarity_score.toFixed(4)}</td>
                <td>
                  <span className={`support-tag support-${match.support_level}`}>{match.support_level}</span>
                </td>
                <td>{match.reason}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

