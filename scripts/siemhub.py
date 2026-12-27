"""Shared indexing code for the validator and the data builder.

Content stays where contributors put it. schema/sources.yml maps folder paths
to a platform and type; optional front matter in Markdown files adds the rest.
Each indexed file is one item.
"""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema"

FRONT_MATTER = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", re.S)
FENCE = re.compile(r"^(`{3,})[ \t]*([\w+-]*)[^\n]*\n(.*?)^\1[ \t]*$", re.S | re.M)
H1 = re.compile(r"^#[ \t]+(.+?)[ \t#]*$", re.M)
LIST_FIELDS = ["fmo", "source_type", "tactics", "techniques", "platforms", "related", "category"]
TEXT_EXT = {".md", ".yaml", ".yml", ".json", ".xml", ".csv", ".txt", ".conf", ".spl", ".kql",
            ".cql", ".py", ".ps1", ".sh", ".toml", ".ini", ".html"}
# Whole-file queries: these extensions under a detection or hunting rule.
QUERY_EXT = {".spl", ".kql", ".cql", ".txt"}
QUERY_TYPES = {"detection", "hunting"}
PREVIEW_LIMIT = 200_000


def glob_to_regex(pattern):
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z")


def load_schema():
    vocab = yaml.safe_load((SCHEMA / "vocabulary.yml").read_text(encoding="utf-8"))
    sources = yaml.safe_load((SCHEMA / "sources.yml").read_text(encoding="utf-8"))
    for rule in sources["rules"]:
        rule["_re"] = glob_to_regex(rule["path"])
    sources["_ignore"] = [glob_to_regex(p) for p in sources.get("ignore") or []]
    return vocab, sources


def walk(sources):
    """Yield (relative path, matching rule or None) for every file under the rule folders."""
    roots = sorted({r["path"].split("/")[0] for r in sources["rules"]})
    for root in roots:
        base = ROOT / root
        if not base.is_dir():
            continue
        for f in sorted(base.rglob("*")):
            if not f.is_file():
                continue
            rel = f.relative_to(ROOT).as_posix()
            if any(rx.match(rel) for rx in sources["_ignore"]):
                continue
            yield rel, next((r for r in sources["rules"] if r["_re"].match(rel)), None)


def as_list(value):
    if value is None:
        return []
    return [str(v) for v in (value if isinstance(value, list) else [value])]


def extract_queries(body, rule_platform, vocab):
    """Pull query code blocks out of Markdown. Returns (body without them, queries)."""
    platforms = vocab["platforms"]
    queries = {}

    def platform_for(lang):
        lang = lang.lower()
        if rule_platform and lang in platforms[rule_platform]["langs"]:
            return rule_platform
        if lang:
            return next((p for p, info in platforms.items() if lang in info["langs"]), None)
        # An unlabelled block counts as the folder's platform.
        return rule_platform

    def take(match):
        platform = platform_for(match.group(2))
        if platform and platform not in queries:
            queries[platform] = match.group(3).strip()
            return ""
        return match.group(0)

    return FENCE.sub(take, body), queries


def read_item(rel, rule, vocab):
    path = ROOT / rel
    ext = path.suffix.lower()
    rule_platform = rule.get("platform")
    errors, meta, body, queries, preview = [], {}, "", {}, None

    text = None
    if ext in TEXT_EXT:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = None

    title = None
    if ext == ".md" and text is not None:
        body = text
        match = FRONT_MATTER.match(text)
        if match:
            body = match.group(2)
            try:
                meta = yaml.safe_load(match.group(1)) or {}
            except (yaml.YAMLError, ValueError) as exc:  # ValueError: impossible dates
                errors.append(f"{rel}: invalid front matter ({exc})")
                meta = {}
            if not isinstance(meta, dict):
                errors.append(f"{rel}: front matter must be a mapping")
                meta = {}
        body, queries = extract_queries(body, rule_platform, vocab)
        h1 = H1.search(body)
        if h1:
            title = h1.group(1)
            body = body[: h1.start()] + body[h1.end():]
    elif text is not None and ext in QUERY_EXT and rule_platform and rule["type"] in QUERY_TYPES:
        queries[rule_platform] = text.strip()
    elif text is not None and len(text) <= PREVIEW_LIMIT:
        preview = text

    for key in LIST_FIELDS:
        meta[key] = as_list(meta.get(key))
    if "last_reviewed" in meta:
        meta["last_reviewed"] = str(meta["last_reviewed"])

    order = list(vocab["platforms"])
    found = set(queries) | set(meta["platforms"]) | ({rule_platform} if rule_platform else set())
    item = {
        **meta,
        "id": rel,
        "path": rel,
        "title": str(meta.get("title") or title or path.stem),
        "type": str(meta.get("type") or rule["type"]),
        "category": sorted(set(meta["category"]) | set(rule.get("category") or [])),
        "platforms": sorted(found, key=lambda p: (order.index(p) if p in order else len(order), p)),
        "queries": {p: queries[p] for p in sorted(queries, key=lambda p: (order.index(p) if p in order else len(order)))},
        "body": body.strip(),
        "preview": preview,
        "format": ext.lstrip("."),
        "size": path.stat().st_size,
    }
    expected = vocab.get("expected", {}).get(item["type"], [])
    item["needs_metadata"] = any(not item.get(f) for f in expected)
    return item, errors


def load_items(vocab, sources):
    """Return (items, errors, unindexed paths)."""
    items, errors, unindexed = [], [], []
    for rel, rule in walk(sources):
        if rule is None:
            unindexed.append(rel)
            continue
        item, item_errors = read_item(rel, rule, vocab)
        items.append(item)
        errors += item_errors
    return items, errors, unindexed
