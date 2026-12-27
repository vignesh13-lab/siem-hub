import { useEffect, useState } from "react";

// ---------- routing: #/?type=detection&q=brute  or  #/item/detections/brute-force-login

function parseHash() {
  const hash = window.location.hash.replace(/^#/, "") || "/";
  if (hash.startsWith("/item/")) {
    return { page: "item", id: decodeURIComponent(hash.slice(6)) };
  }
  const params = new URLSearchParams(hash.split("?")[1] || "");
  const filters = {};
  for (const group of FILTER_GROUPS) {
    const v = params.get(group.key);
    if (v) filters[group.key] = v.split(",").filter(Boolean);
  }
  return {
    page: "list",
    q: params.get("q") || "",
    sort: params.get("sort") || "title",
    filters,
  };
}

export function useRoute() {
  const [route, setRoute] = useState(parseHash);
  useEffect(() => {
    const onChange = () => setRoute(parseHash());
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);
  return route;
}

export function listHash({ q, sort, filters }) {
  const params = new URLSearchParams();
  if (q) params.set("q", q);
  if (sort && sort !== "title") params.set("sort", sort);
  for (const [key, values] of Object.entries(filters)) {
    if (values.length) params.set(key, values.join(","));
  }
  const s = params.toString().replace(/%2C/g, ",");
  return s ? `#/?${s}` : "#/";
}

export const itemHash = (id) => `#/item/${encodeURIComponent(id)}`;

// The list URL the user last saw, so "Back to results" keeps their filters.
let lastList = "#/";
export const rememberListHash = (h) => (lastList = h);
export const lastListHash = () => lastList;

// ---------- filters

const typeLabel = (vocab, id) => vocab.types[id] || id;

export const FILTER_GROUPS = [
  {
    key: "type",
    label: "Type",
    values: (item) => [item.type],
    options: (v) => Object.keys(v.types),
    optionLabel: typeLabel,
  },
  {
    key: "platform",
    label: "Platform",
    values: (item) => item.platforms,
    options: (v) => Object.keys(v.platforms),
    optionLabel: (v, k) => v.platforms[k]?.label || k,
  },
  {
    key: "category",
    label: "Category",
    values: (item) => item.category,
    options: (v) => Object.keys(v.categories),
    optionLabel: (v, k) => v.categories[k] || k,
  },
  {
    key: "tactic",
    label: "MITRE tactic",
    values: (item) => item.tactics,
    options: (v) => Object.keys(v.tactics),
    optionLabel: (v, k) => v.tactics[k]?.label || k,
  },
  {
    key: "technique",
    label: "MITRE technique",
    values: (item) => item.techniques,
    // Options come from the data; a parent technique also matches its sub-techniques.
    options: null,
    optionLabel: (v, k) => (v.technique_names?.[k] ? `${k} ${v.technique_names[k]}` : k),
    match: (itemValues, selected) =>
      selected.some((s) => itemValues.some((t) => t === s || t.startsWith(`${s}.`))),
  },
  {
    key: "fmo",
    label: "Sector (FMO)",
    values: (item) => item.fmo,
    options: (v) => Object.keys(v.fmo).filter((k) => k !== "all"),
    optionLabel: (v, k) => v.fmo[k] || k,
    // Items for "all" sectors match any sector filter.
    match: (itemValues, selected) =>
      itemValues.includes("all") || selected.some((s) => itemValues.includes(s)),
  },
  {
    key: "source_type",
    label: "Source type",
    values: (item) => item.source_type,
    options: (v) => Object.keys(v.source_types),
    optionLabel: (v, k) => v.source_types[k] || k,
  },
  {
    key: "severity",
    label: "Severity",
    values: (item) => (item.severity ? [item.severity] : []),
    options: (v) => v.severity,
    optionLabel: (v, k) => cap(k),
  },
  {
    key: "status",
    label: "Status",
    values: (item) => (item.status ? [item.status] : []),
    options: (v) => v.status,
    optionLabel: (v, k) => cap(k),
  },
  {
    key: "metadata",
    label: "Standard",
    values: (item) => [item.needs_metadata ? "missing" : "complete"],
    options: () => ["complete", "missing"],
    optionLabel: (v, k) => (k === "missing" ? "Not at standard" : "Meets standard"),
  },
];

const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

const defaultMatch = (itemValues, selected) => selected.some((s) => itemValues.includes(s));

// OR within a group, AND across groups.
export function matchesFilters(item, filters, skipKey) {
  return FILTER_GROUPS.every((g) => {
    const selected = filters[g.key];
    if (g.key === skipKey || !selected?.length) return true;
    return (g.match || defaultMatch)(g.values(item), selected);
  });
}

export function matchesSearch(item, q, vocab) {
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) return true;
  const hay = [
    item.title,
    item.summary,
    item.id,
    item.owner,
    item.path,
    item.body,
    ...item.techniques,
    ...item.techniques.map((t) => vocab.technique_names?.[t] || ""),
    ...item.tactics.map((t) => vocab.tactics[t]?.label || t),
    ...Object.values(item.queries).map((x) => x.text),
  ]
    .join(" ")
    .toLowerCase();
  return words.every((w) => hay.includes(w));
}

// Options for each group, with counts that respect the other active filters.
export function buildOptions(items, vocab, filters, q) {
  const searched = items.filter((i) => matchesSearch(i, q, vocab));
  return FILTER_GROUPS.map((g) => {
    const pool = searched.filter((i) => matchesFilters(i, filters, g.key));
    const keys = g.options
      ? g.options(vocab)
      : [...new Set(items.flatMap(g.values))].sort();
    const options = keys
      .map((k) => ({
        value: k,
        label: g.optionLabel(vocab, k),
        count: pool.filter((i) => (g.match || defaultMatch)(g.values(i), [k])).length,
      }))
      // Hide values nothing uses, unless selected.
      .filter((o) => o.count > 0 || filters[g.key]?.includes(o.value));
    return { ...g, options };
  });
}

const SEVERITY_RANK = { critical: 0, high: 1, medium: 2, low: 3 };

export const SORTS = {
  title: { label: "Name", fn: (a, b) => a.title.localeCompare(b.title) },
  severity: {
    label: "Severity",
    fn: (a, b) =>
      (SEVERITY_RANK[a.severity] ?? 9) - (SEVERITY_RANK[b.severity] ?? 9) ||
      a.title.localeCompare(b.title),
  },
  reviewed: {
    label: "Recently reviewed",
    fn: (a, b) => (b.last_reviewed || "").localeCompare(a.last_reviewed || ""),
  },
};

// Flag content not reviewed in six months.
export function isStale(item) {
  if (!item.last_reviewed) return false;
  const reviewed = new Date(item.last_reviewed);
  const limit = new Date();
  limit.setMonth(limit.getMonth() - 6);
  return reviewed < limit;
}

export { typeLabel };
