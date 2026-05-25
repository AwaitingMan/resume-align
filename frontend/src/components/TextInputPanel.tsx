interface TextInputPanelProps {
  title: string;
  value: string;
  placeholder: string;
  sampleLabel: string;
  onChange: (value: string) => void;
  onUseSample: () => void;
}

export function TextInputPanel({
  title,
  value,
  placeholder,
  sampleLabel,
  onChange,
  onUseSample
}: TextInputPanelProps) {
  return (
    <section className="panel input-panel">
      <div className="panel-heading">
        <h2>{title}</h2>
        <button className="secondary-button" type="button" onClick={onUseSample}>
          {sampleLabel}
        </button>
      </div>
      <textarea
        value={value}
        placeholder={placeholder}
        onChange={(event) => onChange(event.target.value)}
      />
    </section>
  );
}

