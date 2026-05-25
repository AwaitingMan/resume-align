import type { ResumeChunk } from "../types/analysis";

interface ResumeChunksPanelProps {
  chunks: ResumeChunk[];
}

export function ResumeChunksPanel({ chunks }: ResumeChunksPanelProps) {
  return (
    <section className="panel">
      <h2>Resume Chunks</h2>
      <div className="chunk-list">
        {chunks.map((chunk) => (
          <article className="chunk-item" key={chunk.id}>
            <div className="chunk-meta">
              <span>{chunk.section}</span>
              <span>{chunk.source_title}</span>
              <span>{chunk.chunk_type}</span>
            </div>
            <p>{chunk.text}</p>
            <div className="skill-row">
              {chunk.skills.length ? chunk.skills.map((skill) => <span key={skill}>{skill}</span>) : <span>None</span>}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

