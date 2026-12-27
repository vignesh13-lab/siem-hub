import { useEffect, useMemo, useState } from "react";
import {
  buildOptions,
  listHash,
  matchesFilters,
  matchesSearch,
  rememberListHash,
  SORTS,
  useRoute,
} from "./lib.js";
import FilterBar from "./FilterBar.jsx";
import ItemCard from "./ItemCard.jsx";
import ItemPage from "./ItemPage.jsx";

export default function App() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const route = useRoute();

  useEffect(() => {
    fetch("./data/items.json")
      .then((r) => {
        if (!r.ok) throw new Error(`items.json: HTTP ${r.status}`);
        return r.json();
      })
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);

  return (
    <>
      <header className="topbar">
        <a href="#/" className="brand">SIEM Hub</a>
        <nav>
          <a href="#/">Explorer</a>
          <a href="./docs/">Docs</a>
          {data && (
            <a href={data.vocabulary.repo_url} target="_blank" rel="noreferrer">GitHub</a>
          )}
        </nav>
      </header>
      <main>
        {error && <p className="notice">Could not load content: {error}</p>}
        {!data && !error && <p className="notice">Loading…</p>}
        {data && route.page === "item" && <ItemPage data={data} id={route.id} />}
        {data && route.page === "list" && <ListPage data={data} route={route} />}
      </main>
    </>
  );
}

function ListPage({ data, route }) {
  const { items, vocabulary: vocab } = data;
  const { q, sort, filters } = route;
  rememberListHash(listHash({ q, sort, filters }));
  // Keep typing smooth: the search box has local state, the URL follows it.
  const [query, setQuery] = useState(q);
  useEffect(() => setQuery(q), [q]);

  const go = (next) => {
    window.location.replace(listHash({ q: query, sort, filters, ...next }));
  };

  const groups = useMemo(() => buildOptions(items, vocab, filters, q), [items, vocab, filters, q]);
  const results = useMemo(
    () =>
      items
        .filter((i) => matchesSearch(i, q, vocab) && matchesFilters(i, filters))
        .sort((SORTS[sort] || SORTS.title).fn),
    [items, vocab, filters, q, sort]
  );

  const active = Object.entries(filters).flatMap(([key, values]) => {
    const g = groups.find((x) => x.key === key);
    return values.map((v) => ({ key, value: v, label: g?.optionLabel(vocab, v) || v, group: g?.label }));
  });

  return (
    <>
      <section className="hero">
        <h1>Content explorer</h1>
        <p>Detections, hunting queries, dashboards, parsers, SOPs and more, across every SIEM.</p>
        <input
          className="search"
          type="search"
          placeholder="Search names, MITRE IDs, query text…"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            window.location.replace(listHash({ q: e.target.value, sort, filters }));
          }}
          aria-label="Search content"
        />
      </section>

      <FilterBar
        groups={groups}
        filters={filters}
        onChange={(key, values) => go({ filters: { ...filters, [key]: values } })}
      />

      <div className="resultbar">
        <span>
          {results.length} of {items.length} items
        </span>
        <div className="chips">
          {active.map((a) => (
            <button
              key={`${a.key}:${a.value}`}
              className="chip"
              title={`Remove ${a.group}: ${a.label}`}
              onClick={() =>
                go({ filters: { ...filters, [a.key]: filters[a.key].filter((x) => x !== a.value) } })
              }
            >
              {a.label} ×
            </button>
          ))}
          {(active.length > 0 || q) && (
            <button className="link" onClick={() => window.location.replace("#/")}>
              Clear all
            </button>
          )}
        </div>
        <label className="sort">
          Sort
          <select value={sort} onChange={(e) => go({ sort: e.target.value })}>
            {Object.entries(SORTS).map(([k, s]) => (
              <option key={k} value={k}>{s.label}</option>
            ))}
          </select>
        </label>
      </div>

      {results.length === 0 ? (
        <p className="notice">No content matches. Try removing a filter.</p>
      ) : (
        <div className="grid">
          {results.map((item) => (
            <ItemCard key={item.id} item={item} vocab={vocab} />
          ))}
        </div>
      )}
    </>
  );
}
