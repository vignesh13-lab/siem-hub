"""Add the standard's missing fields and sections to existing content, as blanks to fill in.

Dry run by default: shows what would change. Nothing is written without --write.

  python scripts/migrate_legacy.py                       # preview every file
  python scripts/migrate_legacy.py --path Splunk/        # preview one folder
  python scripts/migrate_legacy.py --path Splunk/ --write

What it does, per file that misses the standard:
- Markdown: adds missing front matter keys (keeping existing ones as they are),
  adds a "# Title" from the file name if there is none, puts "## Description"
  above an unlabelled first paragraph, and appends other missing sections.
- Other files: creates or extends the <name>.meta.yml sidecar.

Missing fields are left empty, with a comment listing allowed values, so the
repo still passes the check and each file shows as "not standard" until
someone fills it in. MITRE IDs found in the text are suggested in the comment.
"""
import argparse
import re
import sys

from siemhub import FRONT_MATTER, H1, H2, ROOT, SIDECAR, load_items, load_schema

LIST_KEYS = {"fmo", "source_type", "tactics", "techniques", "platforms", "related", "category"}
TECHNIQUE_IN_TEXT = re.compile(r"\bT\d{4}(?:\.\d{3})?\b")


def hints(vocab):
    return {
        "summary": "one line on what this is",
        "owner": "team or person",
        "status": " | ".join(vocab["status"]),
        "last_reviewed": "date, e.g. 2026-12-01",
        "severity": " | ".join(vocab["severity"]),
        "fmo": " | ".join(vocab["fmo"]),
        "source_type": " | ".join(vocab["source_types"]),
        "tactics": "MITRE tactic names, e.g. credential-access (see schema/vocabulary.yml)",
        "techniques": "MITRE IDs, e.g. T1110",
        "platforms": " | ".join(vocab["platforms"]),
        "related": "other files by path",
    }


def required_fields(item, vocab):
    std = vocab["standard"]
    spec = std["types"].get(item["type"], {}) or {}
    return std["all"] + spec.get("fields", [])


def field_lines(keys, item, vocab, text):
    h = hints(vocab)
    lines = []
    for key in keys:
        hint = h.get(key, "")
        if key == "techniques":
            found = sorted(set(TECHNIQUE_IN_TEXT.findall(text)))
            if found:
                hint += f"; found in text: {', '.join(found)}"
        value = " []" if key in LIST_KEYS else ""
        lines.append(f"{key}:{value}  # TODO {hint}".rstrip())
    return lines


def missing_keys(item, vocab, meta_keys):
    """Required keys that are absent from the file. Present-but-empty keys are left alone."""
    return [k for k in required_fields(item, vocab) if k not in meta_keys]


def migrate_markdown(item, vocab, text):
    nl = "\r\n" if "\r\n" in text else "\n"
    text = text.replace("\r\n", "\n")
    match = FRONT_MATTER.match(text)
    fm_text, body = (match.group(1), match.group(2)) if match else ("", text)
    meta_keys = set(re.findall(r"^([A-Za-z_]+):", fm_text, re.M))
    changes = []

    keys = missing_keys(item, vocab, meta_keys)
    if keys:
        new_lines = field_lines(keys, item, vocab, text)
        fm_text = (fm_text + "\n" if fm_text else "") + "\n".join(new_lines)
        changes.append(f"front matter: add {', '.join(keys)}")

    if not H1.search(body):
        body = f"# {item['title']}\n\n" + body.lstrip("\n")
        changes.append("add title heading")

    spec = vocab["standard"]["types"].get(item["type"], {}) or {}
    present = [h.lower() for h in H2.findall(body)]
    needed = [s for s in spec.get("sections", []) if not any(h.startswith(s.lower()) for h in present)]

    if needed and needed[0] == "Description":
        # Label an unlabelled first paragraph after the title as the description.
        lines = body.split("\n")
        h1_idx = next(i for i, l in enumerate(lines) if H1.match(l))
        in_fence = False
        for i in range(h1_idx + 1, len(lines)):
            line = lines[i]
            if line.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or not line.strip():
                continue
            if line.startswith("#"):
                break
            lines.insert(i, "## Description\n")
            body = "\n".join(lines)
            needed = needed[1:]
            changes.append("label first paragraph as ## Description")
            break

    if needed:
        body = body.rstrip("\n") + "\n" + "".join(f"\n## {s}\n\nTODO\n" for s in needed)
        changes.append(f"add sections: {', '.join(needed)}")

    if not changes:
        return None, []
    out = f"---\n{fm_text}\n---\n\n{body.lstrip(chr(10))}"
    if not out.endswith("\n"):
        out += "\n"
    return out.replace("\n", nl), changes


def migrate_sidecar(item, vocab):
    path = ROOT / item["path"]
    car = path.with_name(path.stem + SIDECAR)
    existing = car.read_text(encoding="utf-8") if car.exists() else ""
    meta_keys = set(re.findall(r"^([A-Za-z_]+):", existing, re.M))
    keys = missing_keys(item, vocab, meta_keys)
    if not keys:
        return car, None, []
    head = "" if existing else f"# Metadata for {path.name}\ntitle: {item['title']}\n"
    lines = field_lines(keys, item, vocab, item.get("preview") or "")
    out = (existing.rstrip("\n") + "\n" if existing else head) + "\n".join(lines) + "\n"
    verb = "extend" if existing else "create"
    return car, out, [f"{verb} {car.name}: add {', '.join(keys)}"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--path", default="", help="only files under this path prefix")
    parser.add_argument("--write", action="store_true", help="apply the changes")
    args = parser.parse_args()

    vocab, sources = load_schema()
    items, errors, _ = load_items(vocab, sources)
    if errors:
        sys.exit("Fix content errors first: python scripts/check_frontmatter.py")

    changed = 0
    for item in items:
        if not item["needs_metadata"] or not item["path"].startswith(args.path):
            continue
        path = ROOT / item["path"]
        if item["format"] == "md":
            try:
                text = path.read_bytes().decode("utf-8-sig")  # keep CRLF line endings as they are
            except UnicodeDecodeError:
                print(f"skip (not UTF-8): {item['path']}")
                continue
            target, (out, changes) = path, migrate_markdown(item, vocab, text)
        else:
            target, out, changes = migrate_sidecar(item, vocab)
        if not changes:
            continue
        changed += 1
        print(item["path"])
        for c in changes:
            print(f"    {c}")
        if args.write:
            target.write_text(out, encoding="utf-8", newline="")

    mode = "Updated" if args.write else "Would update"
    print(f"\n{mode} {changed} file(s).", "" if args.write else "Run again with --write to apply.")


if __name__ == "__main__":
    main()
