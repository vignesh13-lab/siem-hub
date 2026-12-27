"""Shared loading code for the content validator and the data builder."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
VOCAB_FILE = ROOT / "schema" / "vocabulary.yml"

FRONT_MATTER = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", re.S)
LIST_FIELDS = ["fmo", "source_type", "tactics", "techniques", "platforms", "related"]


def load_vocab():
    return yaml.safe_load(VOCAB_FILE.read_text(encoding="utf-8"))


def as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def load_items(vocab):
    """Yield (item, errors) for every content/<type>/<slug>/ folder."""
    for type_dir in sorted(p for p in CONTENT.iterdir() if p.is_dir()):
        type_info = vocab["types"].get(type_dir.name)
        for item_dir in sorted(p for p in type_dir.iterdir() if p.is_dir()):
            yield read_item(item_dir, type_dir.name, type_info, vocab)


def read_item(item_dir, folder, type_info, vocab):
    rel = item_dir.relative_to(ROOT).as_posix()
    item = {"id": f"{folder}/{item_dir.name}", "path": rel}
    errors = []
    if type_info is None:
        return item, [f"{rel}: unknown type folder '{folder}' (see schema/vocabulary.yml)"]
    item["type"] = type_info["id"]

    readme = item_dir / "README.md"
    if not readme.exists():
        return item, [f"{rel}: missing README.md"]
    match = FRONT_MATTER.match(readme.read_text(encoding="utf-8"))
    if not match:
        return item, [f"{rel}/README.md: missing front matter block"]
    try:
        meta = yaml.safe_load(match.group(1)) or {}
    except (yaml.YAMLError, ValueError) as exc:  # ValueError: impossible dates like 2026-13-01
        return item, [f"{rel}/README.md: invalid YAML ({exc})"]
    if not isinstance(meta, dict):
        return item, [f"{rel}/README.md: front matter must be a mapping"]

    for key in LIST_FIELDS:
        meta[key] = [str(v) for v in as_list(meta.get(key))]
    if "last_reviewed" in meta:
        meta["last_reviewed"] = str(meta["last_reviewed"])
    item.update(meta)
    item["body"] = match.group(2).strip()

    queries, files = {}, []
    for f in sorted(item_dir.iterdir()):
        if not f.is_file() or f.name == "README.md":
            continue
        if f.stem in vocab["platforms"]:
            queries[f.stem] = {"file": f.name, "text": f.read_text(encoding="utf-8").strip()}
        else:
            files.append({"name": f.name, "size": f.stat().st_size})
    order = list(vocab["platforms"])
    item["queries"] = {k: queries[k] for k in order if k in queries}
    item["files"] = files
    # Platforms come from query files, plus any listed for items without queries.
    # Unknown platforms sort last so the validator can report them.
    found = set(queries) | set(meta["platforms"])
    item["platforms"] = sorted(found, key=lambda p: (order.index(p) if p in order else len(order), p))
    return item, errors
