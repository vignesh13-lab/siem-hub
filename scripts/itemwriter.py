"""Write content files in the standard format. Used by the importers and the upload form.

Values are written as JSON, which is valid YAML, so titles and summaries with
colons, quotes or "#" can't break the front matter. Required fields with no
value are left empty with a "# TODO" comment listing the allowed values.
"""
import json
import re

from siemhub import ROOT

LIST_KEYS = {"fmo", "source_type", "tactics", "techniques", "platforms", "related", "category"}
FIELD_ORDER = ["summary", "severity", "status", "owner", "last_reviewed", "fmo", "category",
               "source_type", "tactics", "techniques", "platforms", "related"]


def hints(vocab):
    return {
        "summary": "one line on what this is",
        "owner": "team or person",
        "status": " | ".join(vocab["status"]),
        "last_reviewed": "date, e.g. 2026-12-01",
        "severity": " | ".join(vocab["severity"]),
        "fmo": " | ".join(vocab["fmo"]),
        "category": " | ".join(vocab["categories"]),
        "source_type": " | ".join(vocab["source_types"]),
        "tactics": "MITRE tactic names, e.g. credential-access (see schema/vocabulary.yml)",
        "techniques": "MITRE IDs, e.g. T1110",
        "platforms": " | ".join(vocab["platforms"]),
        "related": "other files by path",
    }


def required_fields(type_, vocab):
    std = vocab["standard"]
    spec = std["types"].get(type_, {}) or {}
    return std["all"] + spec.get("fields", [])


def safe_filename(title, vocab, max_len=120):
    """Turn any title into a file name the standard accepts."""
    name = re.sub(r"[^A-Za-z0-9 ._()-]+", " ", title)
    name = re.sub(r"\s+", " ", name).strip(" .-_")[:max_len].strip()
    if not name or not re.match(vocab["standard"]["filename"], name):
        name = "Untitled"
    return name


def unique_path(folder, name, ext):
    path = folder / f"{name}{ext}"
    n = 2
    while path.exists():
        path = folder / f"{name} ({n}){ext}"
        n += 1
    return path


def find_folder(sources, type_, platform, category=None):
    """Folder for a type/platform/category from schema/sources.yml, or None."""
    wanted = {category} if category else set()
    for r in sources["rules"]:
        if (r["type"] == type_ and r.get("platform") == platform
                and set(r.get("category") or []) == wanted
                and r["path"].endswith("/**") and "*" not in r["path"][:-3]):
            return ROOT / r["path"][:-3]
    if category:  # fall back to the plain folder; category goes in front matter
        return find_folder(sources, type_, platform, None)
    return None


def front_matter(meta, type_, vocab):
    """Front matter lines: given values first, then required-but-missing as TODO blanks."""
    h = hints(vocab)
    required = required_fields(type_, vocab)
    keys = [k for k in FIELD_ORDER if k in meta or k in required]
    keys += [k for k in meta if k not in keys]
    lines = []
    for key in keys:
        value = meta.get(key)
        empty = value in (None, "", [])
        if empty and key not in required:
            continue
        if empty:
            blank = " []" if key in LIST_KEYS else ""
            lines.append(f"{key}:{blank}  # TODO {h.get(key, '')}".rstrip())
        else:
            lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    return lines


def render_markdown(title, type_, meta, vocab, query=None, query_lang=None, sections=None):
    """Build a full standard Markdown file.

    sections: {"Description": "text", ...}. Required sections with no text get "TODO".
    """
    spec = vocab["standard"]["types"].get(type_, {}) or {}
    sections = dict(sections or {})
    order = list(spec.get("sections", [])) + [s for s in sections if s not in spec.get("sections", [])]
    out = ["---", *front_matter(meta, type_, vocab), "---", "", f"# {title.strip()}", ""]
    if query is not None:
        fence = "````" if "```" in query else "```"
        out += ["## Query", "", f"{fence}{query_lang or ''}", query.strip("\n"), fence, ""]
    for name in order:
        text = (sections.get(name) or "").strip() or "TODO"
        out += [f"## {name}", "", text, ""]
    return "\n".join(out).rstrip("\n") + "\n"
