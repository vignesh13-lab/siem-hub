import { useEffect, useState } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import ItemCard, { Badges } from "./ItemCard.jsx";
import { lastListHash } from "./lib.js";

// Markdown is rendered by react-markdown, which escapes raw HTML.
const encodePath = (path) => path.split("/").map(encodeURIComponent).join("/");
const fileUrl = (item) => `./files/${encodePath(item.path)}`;
const fileName = (item) => item.path.split("/").pop();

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
    ["Category", item.category.map((c) => vocab.categories[c] || c)],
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
    ["File", [<code key="p">{item.path}</code>]],
  ].filter(([, v]) => v.length && v[0]);

  return (
    <article className="itempage">
      <a href={lastListHash()} className="back">
        ← Back to results
      </a>
      <Badges item={item} vocab={vocab} />
      <h1>{item.title}</h1>
      {item.summary && <p className="lead">{item.summary}</p>}

      <div className="itemgrid">
        <div>
          {Object.keys(item.queries).length > 0 && <Queries item={item} vocab={vocab} />}
          {item.preview != null && (
            <CodeBox label={`${fileName(item)} · ${item.format.toUpperCase()}`} text={item.preview}>
              <a href={fileUrl(item)} download={fileName(item)}>Download</a>
            </CodeBox>
          )}
          {item.preview == null && Object.keys(item.queries).length === 0 && !item.body && (
            <p className="notice">
              No preview for this file type. <a href={fileUrl(item)} download={fileName(item)}>Download {fileName(item)}</a>
            </p>
          )}
          {item.body && (
            <div className="prose">
              <Markdown remarkPlugins={[remarkGfm]}>{item.body}</Markdown>
            </div>
          )}
        </div>
        <aside className="facts">
          {item.missing.length > 0 && (
            <div className="hint">
              <strong>Not yet at the upload standard.</strong> Missing:
              <ul>
                {item.missing.map((m) => (
                  <li key={m}>{m}</li>
                ))}
              </ul>
            </div>
          )}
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
          <div className="actions">
            <a href={fileUrl(item)} download={fileName(item)}>Download file</a>
            <a
              href={`${vocab.repo_url}/blob/${vocab.default_branch || "main"}/${encodePath(item.path)}`}
              target="_blank"
              rel="noreferrer"
            >
              View on GitHub
            </a>
          </div>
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

function CodeBox({ label, text, children }) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      setCopied(false);
    }
  };
  return (
    <div className="codebox">
      <div className="codebar">
        <span className="muted">{label}</span>
        <span>
          {children}
          <button onClick={copy}>{copied ? "Copied" : "Copy"}</button>
        </span>
      </div>
      <pre>
        <code>{text}</code>
      </pre>
    </div>
  );
}

function Queries({ item, vocab }) {
  const platforms = Object.keys(item.queries);
  const [tab, setTab] = useState(platforms[0]);
  const current = item.queries[tab] != null ? tab : platforms[0];
  const info = vocab.platforms[current] || {};

  return (
    <section className="queries">
      <div className="tabs" role="tablist">
        {platforms.map((p) => (
          <button
            key={p}
            role="tab"
            aria-selected={p === current}
            className={p === current ? "active" : ""}
            onClick={() => setTab(p)}
          >
            {vocab.platforms[p]?.label || p}
            <span className="muted"> {vocab.platforms[p]?.language}</span>
          </button>
        ))}
      </div>
      <CodeBox label={`${info.label || current} · ${info.language || ""}`} text={item.queries[current]} />
    </section>
  );
}
