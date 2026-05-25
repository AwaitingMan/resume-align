interface MarkdownExportPanelProps {
  markdown: string;
  errorMessage: string | null;
  onExportAccepted: () => void;
  onExportAll: () => void;
  onCopy: () => void;
  onDownload: () => void;
  isExporting: boolean;
}

export function MarkdownExportPanel({
  markdown,
  errorMessage,
  onExportAccepted,
  onExportAll,
  onCopy,
  onDownload,
  isExporting
}: MarkdownExportPanelProps) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <h2>Markdown Export</h2>
        <div className="button-row">
          <button type="button" onClick={onExportAccepted} disabled={isExporting}>
            {isExporting ? "Exporting..." : "Export Accepted"}
          </button>
          <button className="secondary-button" type="button" onClick={onExportAll} disabled={isExporting}>
            Export All
          </button>
        </div>
      </div>
      {errorMessage && <div className="error-banner compact">{errorMessage}</div>}
      {markdown ? (
        <>
          <div className="button-row export-actions">
            <button className="secondary-button" type="button" onClick={onCopy}>
              Copy to Clipboard
            </button>
            <button className="secondary-button" type="button" onClick={onDownload}>
              Download .md
            </button>
          </div>
          <pre className="markdown-preview">{markdown}</pre>
        </>
      ) : (
        <p className="empty-state">Accept rewrite suggestions, then export Markdown.</p>
      )}
    </section>
  );
}

