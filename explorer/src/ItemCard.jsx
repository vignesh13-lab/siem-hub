import { isStale, itemHash, typeLabel } from "./lib.js";

export function Badges({ item, vocab }) {
  return (
    <div className="badges">
      <span className={`tag type-${item.type}`}>{typeLabel(vocab, item.type)}</span>
      {item.severity && <span className={`tag sev-${item.severity}`}>{item.severity}</span>}
      {item.status && <span className={`tag status-${item.status}`}>{item.status}</span>}
      {item.needs_metadata && (
        <span className="tag nometa" title="Add front matter so this shows up in more filters">
          needs metadata
        </span>
      )}
      {isStale(item) && (
        <span className="tag stale" title="Not reviewed in the last six months">
          review due
        </span>
      )}
    </div>
  );
}

export default function ItemCard({ item, vocab }) {
  return (
    <a className="card" href={itemHash(item.id)}>
      <Badges item={item} vocab={vocab} />
      <h3>{item.title}</h3>
      {item.summary ? <p>{item.summary}</p> : <p className="path">{item.path}</p>}
      <div className="meta">
        {item.platforms.map((p) => (
          <span key={p} className="pill platform">
            {vocab.platforms[p]?.label || p}
          </span>
        ))}
        {item.category.map((c) => (
          <span key={c} className="pill category">{vocab.categories[c] || c}</span>
        ))}
        {item.techniques.map((t) => (
          <span key={t} className="pill mitre">{t}</span>
        ))}
        {item.fmo
          .filter((f) => f !== "all")
          .map((f) => (
            <span key={f} className="pill fmo">{vocab.fmo[f] || f}</span>
          ))}
      </div>
    </a>
  );
}
