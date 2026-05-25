import type { AnalysisReport } from "../types/analysis";

interface RawJsonDebugProps {
  report: AnalysisReport;
}

export function RawJsonDebug({ report }: RawJsonDebugProps) {
  return (
    <details className="panel raw-json">
      <summary>Raw JSON</summary>
      <pre>{JSON.stringify(report, null, 2)}</pre>
    </details>
  );
}

