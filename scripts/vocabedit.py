"""Add values to schema/vocabulary.yml and folder rules to schema/sources.yml.

Edits the text in place so comments and layout are kept. Used by the upload
form when someone picks "Other" and types a new sector, source type, SIEM, etc.
"""
import json
import re

import yaml

from siemhub import SCHEMA

VOCAB_FILE = SCHEMA / "vocabulary.yml"
SOURCES_FILE = SCHEMA / "sources.yml"
LABEL_OK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 &()./+-]{0,39}$")
TYPE_FOLDERS = {"detection": "Detections", "hunting": "Hunting", "dashboard": "Dashboards",
                "parser": "Parsers", "reference": "Query-Reference"}


def to_key(label):
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def check_label(label):
    """Return an error message, or None if the label is usable."""
    if not LABEL_OK.match(label or ""):
        return (f"'{label}' can't be used: start with a letter or digit, max 40 characters, "
                "and use only letters, digits, spaces and & ( ) . / + -")
    if not to_key(label):
        return f"'{label}' has no letters or digits."
    return None


def find_existing(section_values, label):
    """Match a typed label to an existing key, by key or by label, ignoring case."""
    key = to_key(label)
    for k, v in section_values.items():
        shown = v.get("label") if isinstance(v, dict) else v
        if k == key or str(shown).lower() == label.lower():
            return k
    return None


def _insert_into_section(text, section, line):
    lines = text.split("\n")
    try:
        start = lines.index(f"{section}:")
    except ValueError:
        raise ValueError(f"section '{section}:' not found in vocabulary.yml")
    end = start + 1
    while end < len(lines) and (lines[end].startswith("  ") or not lines[end].strip()):
        end += 1
    while lines[end - 1].strip() == "":
        end -= 1
    lines.insert(end, line)
    return "\n".join(lines)


def add_value(section, label):
    """Add a simple key: Label value (fmo, categories, source_types). Returns the key."""
    vocab = yaml.safe_load(VOCAB_FILE.read_text(encoding="utf-8"))
    existing = find_existing(vocab[section], label)
    if existing:
        return existing, False
    key = to_key(label)
    text = _insert_into_section(VOCAB_FILE.read_text(encoding="utf-8"), section,
                                f"  {key}: {json.dumps(label)}")
    _save_checked(VOCAB_FILE, text, lambda d: key in d[section])
    return key, True


def add_platform(label, language):
    """Add a SIEM to platforms. Returns (key, added)."""
    vocab = yaml.safe_load(VOCAB_FILE.read_text(encoding="utf-8"))
    existing = find_existing(vocab["platforms"], label)
    if existing:
        return existing, False
    key = to_key(label)
    lang = re.sub(r"[^A-Za-z0-9+-]", "", language or "") or key
    entry = {"label": label, "language": lang.upper(), "langs": [lang.lower()]}
    line = f"  {key}: {{ label: {json.dumps(entry['label'])}, language: {json.dumps(entry['language'])}, langs: {json.dumps(entry['langs'])} }}"
    text = _insert_into_section(VOCAB_FILE.read_text(encoding="utf-8"), "platforms", line)
    _save_checked(VOCAB_FILE, text, lambda d: key in d["platforms"])
    return key, True


def add_folder_rule(platform_key, platform_label, type_):
    """Add "<SIEM>/<TypeFolder>/**" for a new SIEM. Returns the folder path."""
    folder = f"{re.sub(r'[^A-Za-z0-9 ._()-]+', '-', platform_label).strip()}/{TYPE_FOLDERS.get(type_, type_.capitalize())}"
    rule = f'  - {{ path: {json.dumps(folder + "/**")}, platform: {platform_key}, type: {type_} }}'
    text = SOURCES_FILE.read_text(encoding="utf-8")
    lines = text.split("\n")
    last = max(i for i, l in enumerate(lines) if re.match(r"^\s*- \{\s*path:", l))
    lines[last + 1:last + 1] = ["", f"  # {platform_label} (added from the upload form)", rule]
    _save_checked(SOURCES_FILE, "\n".join(lines),
                  lambda d: any(r["path"] == folder + "/**" for r in d["rules"]))
    return folder


def _save_checked(path, text, ok):
    data = yaml.safe_load(text)
    if not ok(data):
        raise ValueError(f"could not update {path.name}")
    path.write_text(text, encoding="utf-8", newline="\n")
