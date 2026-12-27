"""Convert SIEM rule exports into standard content files.

Dry run by default: lists the files it would create. Nothing is written without --write.

  python scripts/import_export.py splunk savedsearches.conf
  python scripts/import_export.py sentinel exports/            # .yaml/.yml/.json files or folders
  python scripts/import_export.py crowdstrike rules/ --owner "SOC Detection Team" --write

Supported formats:
  splunk       savedsearches.conf (plain or Enterprise Security correlation searches)
  sentinel     analytics rule YAML (Azure-Sentinel repo format) or ARM template JSON
  crowdstrike  LogScale / Next-Gen SIEM rule YAML or JSON with name and a query field

Whatever the export doesn't carry (source type, sector, tuning notes...) is left
as a TODO blank, so imported files show as "not standard" until completed.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

from itemwriter import find_folder, render_markdown, safe_filename
from siemhub import ROOT, load_schema

TECHNIQUE = re.compile(r"\bT\d{4}(?:\.\d{3})?\b")


# ---------- normalising values to the vocabulary

def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def tactic_map(vocab):
    m = {}
    for key, info in vocab["tactics"].items():
        for alias in (key, info["label"], info["id"]):
            m[norm(alias)] = key
    return m


def to_tactics(values, vocab, warnings, where):
    m, out = tactic_map(vocab), []
    for v in values or []:
        key = m.get(norm(v))
        if key:
            out.append(key)
        else:
            warnings.append(f"{where}: unknown tactic '{v}' dropped")
    return sorted(set(out), key=out.index)


def to_techniques(values):
    found = TECHNIQUE.findall(" ".join(str(v) for v in values or []))
    return sorted(set(found))


SEVERITY_WORDS = {"informational": "low", "info": "low", "low": "low", "medium": "medium",
                  "high": "high", "critical": "critical", "severe": "critical"}


def to_severity(value):
    if value is None or value == "":
        return None
    s = str(value).strip().lower()
    if s in SEVERITY_WORDS:
        return SEVERITY_WORDS[s]
    if s.isdigit():
        n = int(s)
        if n <= 6:  # Splunk alert.severity 1-6
            return {1: "low", 2: "low", 3: "medium", 4: "high", 5: "critical", 6: "critical"}.get(n)
        # CrowdStrike 0-100 scale
        return "low" if n < 40 else "medium" if n < 60 else "high" if n < 80 else "critical"
    return None


# ---------- readers: each yields dicts with title, summary, query, severity, tactics, techniques, enabled

def read_splunk(path, vocab, warnings):
    stanzas, name, key, buf = {}, None, None, None
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        if buf is not None:  # continuation of a value ending in "\"
            cont = raw.endswith("\\")
            buf.append(raw[:-1] if cont else raw)
            if not cont:
                stanzas[name][key] = "\n".join(l.rstrip() for l in buf)
                buf = None
            continue
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^\[(.+)\]$", line)
        if m:
            name = m.group(1)
            stanzas[name] = {}
            continue
        if name is None or "=" not in raw:
            continue
        k, v = (x.strip() for x in raw.split("=", 1))
        if v.endswith("\\"):
            key, buf = k, [v[:-1]]
        else:
            stanzas[name][k] = v

    for name, s in stanzas.items():
        if name == "default" or not s.get("search"):
            continue
        annotations = {}
        if s.get("action.correlationsearch.annotations"):
            try:
                annotations = json.loads(s["action.correlationsearch.annotations"])
            except json.JSONDecodeError:
                warnings.append(f"{path.name} [{name}]: annotations are not valid JSON, skipped")
        title = s.get("action.correlationsearch.label") or name
        yield {
            "title": re.sub(r"^.*? - (.+?) - Rule$", r"\1", title),  # ES names: "Domain - Name - Rule"
            "summary": first_line(s.get("description")),
            "description": s.get("description"),
            "query": s["search"],
            "severity": to_severity(s.get("action.notable.param.severity") or s.get("alert.severity")),
            "tactics": to_tactics(annotations.get("mitre_attack_tactics") or [], vocab, warnings, name),
            "techniques": to_techniques(annotations.get("mitre_attack")),
            "enabled": s.get("disabled", "0") not in ("1", "true") and s.get("is_scheduled", "0") in ("1", "true"),
            "source": f"{path.name} [{name}]",
        }


def load_structured(path):
    text = path.read_text(encoding="utf-8-sig")
    return json.loads(text) if path.suffix.lower() == ".json" else yaml.safe_load(text)


def read_sentinel(path, vocab, warnings):
    data = load_structured(path)
    if isinstance(data, dict) and "resources" in data:  # ARM template
        rules = [r.get("properties", {}) for r in data["resources"] if isinstance(r, dict)]
    else:
        rules = data if isinstance(data, list) else [data]
    for i, r in enumerate(rules):
        if not isinstance(r, dict) or not r.get("query"):
            continue
        where = f"{path.name}#{i + 1}"
        yield {
            "title": r.get("displayName") or r.get("name") or path.stem,
            "summary": first_line(r.get("description")),
            "description": r.get("description"),
            "query": r["query"],
            "severity": to_severity(r.get("severity")),
            "tactics": to_tactics(r.get("tactics"), vocab, warnings, where),
            "techniques": to_techniques((r.get("relevantTechniques") or []) + (r.get("techniques") or [])
                                        + (r.get("subTechniques") or [])),
            "enabled": bool(r.get("enabled", r.get("status", "") == "Available")),
            "source": where,
        }


def read_crowdstrike(path, vocab, warnings):
    data = load_structured(path)
    rules = data if isinstance(data, list) else data.get("resources", [data]) if isinstance(data, dict) else []
    for i, r in enumerate(rules):
        if not isinstance(r, dict):
            continue
        search = r.get("search") if isinstance(r.get("search"), dict) else {}
        query = r.get("queryString") or r.get("query") or search.get("filter") or search.get("queryString")
        if not query:
            continue
        where = f"{path.name}#{i + 1}"
        mitre = r.get("mitre_attack") or []
        tactics = r.get("tactics") or [m.get("tactic_id") or m.get("tactic") for m in mitre if isinstance(m, dict)]
        techniques = r.get("techniques") or [m.get("technique_id") or m.get("technique") for m in mitre if isinstance(m, dict)]
        yield {
            "title": r.get("name") or path.stem,
            "summary": first_line(r.get("description")),
            "description": r.get("description"),
            "query": query,
            "severity": to_severity(r.get("severity")),
            "tactics": to_tactics([t for t in tactics if t], vocab, warnings, where),
            "techniques": to_techniques(techniques),
            "enabled": r.get("status", "active") in ("active", "enabled", True) or r.get("enabled") is True,
            "source": where,
        }


READERS = {
    "splunk": (read_splunk, {".conf"}),
    "sentinel": (read_sentinel, {".yaml", ".yml", ".json"}),
    "crowdstrike": (read_crowdstrike, {".yaml", ".yml", ".json"}),
}


def first_line(text):
    if not text:
        return None
    line = str(text).strip().split("\n")[0].strip()
    return line[:200] or None


def input_files(paths, exts):
    for p in paths:
        p = Path(p)
        if p.is_dir():
            yield from sorted(f for f in p.rglob("*") if f.suffix.lower() in exts)
        elif p.is_file():
            yield p
        else:
            sys.exit(f"Not found: {p}")


def main():
    vocab, sources = load_schema()
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("platform", choices=sorted(READERS))
    parser.add_argument("paths", nargs="+", help="export files or folders")
    parser.add_argument("--type", default="detection", choices=["detection", "hunting"])
    parser.add_argument("--category", choices=sorted(vocab["categories"]))
    parser.add_argument("--owner", help="owner to set on every imported item")
    parser.add_argument("--fmo", help="comma-separated sectors to set on every item, e.g. all")
    parser.add_argument("--write", action="store_true", help="create the files")
    args = parser.parse_args()

    if args.fmo:
        bad = [f for f in args.fmo.split(",") if f not in vocab["fmo"]]
        if bad:
            sys.exit(f"Unknown sector(s): {', '.join(bad)}. Allowed: {', '.join(vocab['fmo'])}")
    platform = {"splunk": "splunk", "sentinel": "sentinel", "crowdstrike": "crowdstrike"}[args.platform]
    folder = find_folder(sources, args.type, platform, args.category)
    if folder is None:
        sys.exit(f"No folder rule for {args.type} on {platform} in schema/sources.yml")

    reader, exts = READERS[args.platform]
    lang = vocab["platforms"][platform]["langs"][0]
    warnings, planned, skipped = [], [], []
    names_used = set()
    for f in input_files(args.paths, exts):
        try:
            rules = list(reader(f, vocab, warnings))
        except (yaml.YAMLError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            warnings.append(f"{f}: could not read ({exc})")
            continue
        for r in rules:
            name = safe_filename(r["title"], vocab)
            base, n = name, 2
            while name.lower() in names_used:  # two rules with the same title in this import
                name, n = f"{base} ({n})", n + 1
            names_used.add(name.lower())
            dest = folder / f"{name}.md"
            if dest.exists():
                skipped.append(dest)
                continue
            meta = {
                "summary": r["summary"],
                "severity": r["severity"] if args.type == "detection" else None,
                "status": "production" if r["enabled"] else "draft",
                "owner": args.owner,
                "last_reviewed": None,  # an import is not a review
                "fmo": args.fmo.split(",") if args.fmo else [],
                "category": [args.category] if args.category else [],
                "source_type": [],
                "tactics": r["tactics"],
                "techniques": r["techniques"],
            }
            sections = {"Description": r["description"], "Imported from": f"`{r['source']}`"}
            text = render_markdown(r["title"], args.type, meta, vocab, r["query"], lang, sections)
            planned.append((dest, text, r))

    for dest, text, r in planned:
        rel = dest.relative_to(ROOT).as_posix()
        known = [k for k in ("severity", "tactics", "techniques") if r.get(k)]
        print(f"{rel}\n    from {r['source']}; found: {', '.join(known) or 'query only'}")
        if args.write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8", newline="\n")
    for dest in skipped:
        print(f"skip (already exists): {dest.relative_to(ROOT).as_posix()}")
    for w in warnings:
        print(f"warning: {w}")
    verb = "Created" if args.write else "Would create"
    print(f"\n{verb} {len(planned)} file(s), skipped {len(skipped)}.",
          "" if args.write else "Run again with --write to create them.")
    if args.write and planned:
        print("Next: fill in the TODOs (python scripts/check_frontmatter.py --report), then open a pull request.")


if __name__ == "__main__":
    main()
