import { useEffect, useState } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Badges } from "./ItemCard.jsx";
import ItemCard from "./ItemCard.jsx";
import { lastListHash } from "./lib.js";

// Markdown is rendered by react-markdown, which escapes raw HTML.
const fileUrl = (item, name) => `./${item.path}/${encodeURIComponent(name)}`;

export default function ItemPage({ data, id }) {
  const { items, vocabulary: vocab } = data;
  const item = items.find((i) => i.id === id);
  useEffect(() => window.scrollTo(0, 0), [id]);
  if (!item) {
    return (
      <p className="notice">
        No item called “{id}”. <a href="#/">Back to the explorer</a>
      </p>
    );
  }

  // Related links work both ways: items that list this one are shown too.
  const relatedIds = new Set([
    ...item.related,
    ...items.filter((i) => i.related.includes(item.id)).map((i) => i.id),
  ]);
  const related = items.filter((i) => relatedIds.has(i.id));

  const rows = [
    ["Platforms", item.platforms.map((p) => vocab.platforms[p]?.label || p)],
    [
      "MITRE tactics",
      item.tactics.map((t) => (
        <a key={t} href={`https://attack.mitre.org/tactics/${vocab.tactics[t]?.id}/`} target="_blank" rel="noreferrer">
          {vocab.tactics[t]?.label || t}
        </a>
      )),
    ],
    [
      "MITRE techniques",
      item.techniques.map((t) => (
        <a key={t} href={`https://attack.mitre.org/techniques/${t.replace(".", "/")}/`} target="_blank" rel="noreferrer">
          {t}
          {vocab.technique_names?.[t] ? ` ${vocab.technique_names[t]}` : ""}
        </a>
      )),
    ],
    ["Sector (FMO)", item.fmo.map((f) => vocab.fmo[f] || f)],
    ["Source types", item.source_type.map((s) => vocab.source_types[s] || s)],
    ["Owner", [item.owner]],
    ["Last reviewed", [item.last_reviewed]],
  ].filter(([, v]) => v.length && v[0]);

  return (
    <article className="itempage">
      <a href={lastListHash()} className="back">
        ← Back to results
      </a>
      <Badges item={item} vocab={vocab} />
      <h1>{item.title}</h1>
      <p className="lead">{item.summary}</p>

      <div className="itemgrid">
        <div>
          {Object.keys(item.queries).length > 0 && <Queries item={item} vocab={vocab} />}
          {item.body && (
            <div className="prose">
              <Markdown remarkPlugins={[remarkGfm]}>{item.body}</Markdown>
            </div>
          )}
          {item.files.length > 0 && (
            <section>
              <h2>Files</h2>
              <ul className="files">
                {item.files.map((f) => (
                  <li key={f.name}>
                    <a href={fileUrl(item, f.name)} download>
                      {f.name}
                    </a>{" "}
                    <span className="muted">{formatSize(f.size)}</span>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
        <aside className="facts">
          <dl>
            {rows.map(([k, v]) => (
              <div key={k}>
                <dt>{k}</dt>
                <dd>
                  {v.map((x, i) => (
                    <span key={i}>{x}</span>
                  ))}
                </dd>
              </div>
            ))}
          </dl>
          <a className="edit" href={`${vocab.repo_url}/tree/main/${item.path}`} target="_blank" rel="noreferrer">
            View on GitHub
          </a>
        </aside>
      </div>

      {related.length > 0 && (
        <section>
          <h2>Related</h2>
          <div className="grid">
            {related.map((r) => (
              <ItemCard key={r.id} item={r} vocab={vocab} />
            ))}
          </div>
        </section>
      )}
    </article>
  );
}

function Queries({ item, vocab }) {
  const platforms = Object.keys(item.queries);
  const [tab, setTab] = useState(platforms[0]);
  const [copied, setCopied] = useState(false);
  const q = item.queries[tab] || item.queries[platforms[0]];
  const info = vocab.platforms[tab] || {};

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(q.text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      setCopied(false);
    }
  };

  return (
    <section className="queries">
      <div className="tabs" role="tablist">
        {platforms.map((p) => (
          <button
            key={p}
            role="tab"
            aria-selected={p === tab}
            className={p === tab ? "active" : ""}
            onClick={() => setTab(p)}
          >
            {vocab.platforms[p]?.label || p}
            <span className="muted"> {vocab.platforms[p]?.language}</span>
          </button>
        ))}
      </div>
      <div className="codebox">
        <div className="codebar">
          <span className="muted">
            {q.file} · {info.language}
          </span>
          <span>
            <a href={fileUrl(item, q.file)} download>
              Download
            </a>
            <button onClick={copy}>{copied ? "Copied" : "Copy"}</button>
          </span>
        </div>
        <pre>
          <code>{q.text}</code>
        </pre>
      </div>
    </section>
  );
}

function formatSize(bytes) {
  return bytes < 1024 ? `${bytes} B` : `${(bytes / 1024).toFixed(1)} KB`;
}
