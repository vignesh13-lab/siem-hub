import { useEffect, useRef, useState } from "react";

export default function FilterBar({ groups, filters, onChange }) {
  return (
    <div className="filterbar">
      {groups.map((g) => (
        <MultiSelect
          key={g.key}
          label={g.label}
          options={g.options}
          selected={filters[g.key] || []}
          onChange={(values) => onChange(g.key, values)}
        />
      ))}
    </div>
  );
}

function MultiSelect({ label, options, selected, onChange }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    if (!open) return;
    const close = (e) => {
      if (e.type === "keydown" ? e.key === "Escape" : !ref.current?.contains(e.target)) setOpen(false);
    };
    document.addEventListener("mousedown", close);
    document.addEventListener("keydown", close);
    return () => {
      document.removeEventListener("mousedown", close);
      document.removeEventListener("keydown", close);
    };
  }, [open]);

  const toggle = (value) =>
    onChange(selected.includes(value) ? selected.filter((v) => v !== value) : [...selected, value]);

  return (
    <div className="multiselect" ref={ref}>
      <button
        className={`filterbtn ${selected.length ? "on" : ""}`}
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        {label}
        {selected.length > 0 && <span className="badge">{selected.length}</span>}
        <span className="caret">▾</span>
      </button>
      {open && (
        <div className="menu" role="listbox" aria-label={label}>
          {options.length === 0 && <div className="empty">No values</div>}
          {options.map((o) => (
            <label key={o.value} className={o.count === 0 ? "dim" : ""}>
              <input
                type="checkbox"
                checked={selected.includes(o.value)}
                onChange={() => toggle(o.value)}
              />
              <span className="optlabel">{o.label}</span>
              <span className="count">{o.count}</span>
            </label>
          ))}
        </div>
      )}
    </div>
  );
}
