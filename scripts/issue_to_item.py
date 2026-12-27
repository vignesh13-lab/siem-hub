"""Turn an upload-form issue into a content file. Run by .github/workflows/content-from-issue.yml.

Reads the issue from the GitHub event file (never from the command line or the
shell), writes the file in the standard format, checks it, and writes:
  $OUT_DIR/comment.md   comment for the issue (success or what to fix)
  $OUT_DIR/pr_title.txt, $OUT_DIR/pr_body.md   for the pull request
and the step outputs ok, path, branch.

Local test: python scripts/issue_to_item.py --event event.json --out /tmp/out
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import yaml

from build_issue_forms import FORMS, FORM_TYPES, LABEL_PREFIX
from check_frontmatter import check_item
from itemwriter import LIST_KEYS, find_folder, render_markdown, safe_filename
from siemhub import ROOT, load_items, load_schema

NO_RESPONSE = {"", "_No response_", "None"}
TECHNIQUE = re.compile(r"^T\d{4}(\.\d{3})?$")


def parse_body(body, form):
    """Map an issue-form body ("### Label\\n\\nvalue") back to field ids."""
    by_label = {}
    for el in form["body"]:
        if el.get("id"):
            by_label[el["attributes"]["label"]] = el
    values, current, buf = {}, None, []

    def flush():
        if current is not None:
            values[current["id"]] = clean("\n".join(buf), current)

    for line in (body or "").replace("\r\n", "\n").split("\n"):
        m = re.match(r"^### (.+?)\s*$", line)
        if m and m.group(1) in by_label:
            flush()
            current, buf = by_label[m.group(1)], []
        elif current is not None:
            buf.append(line)
    flush()
    return values


def clean(text, el):
    text = text.strip()
    fence = re.match(r"^```[\w-]*\n(.*)\n```$", text, re.S)  # textareas with render: text
    if fence:
        text = fence.group(1)
    if text in NO_RESPONSE:
        return [] if el["attributes"].get("multiple") else ""
    if el["type"] == "dropdown" and el["attributes"].get("multiple"):
        return [v.strip() for v in text.split(",") if v.strip() and v.strip() not in NO_RESPONSE]
    return text


def build(issue, vocab, sources):
    """Return (relative path or None, list of problems, pr title, summary dict)."""
    labels = [l["name"] if isinstance(l, dict) else l for l in issue.get("labels", [])]
    types = [l[len(LABEL_PREFIX):] for l in labels if l.startswith(LABEL_PREFIX)]
    type_ = next((t for t in types if t in FORM_TYPES), None)
    if not type_:
        return None, ["This issue has no `content:<type>` label, so I can't tell which form was used."], None
    form = yaml.safe_load((FORMS / f"new-{type_}.yml").read_text(encoding="utf-8"))
    v = parse_body(issue.get("body"), form)
    problems = []

    title = (v.get("title") or "").strip()
    if not title:
        problems.append("**Title** is empty.")
    platform = v.get("folder_platform") or None

    meta = {}
    for key in ("summary", "severity", "status", "owner", "last_reviewed", "fmo", "category",
                "source_type", "tactics", "platforms", "related"):
        if key not in v:
            continue
        val = v[key]
        if key == "related":
            val = [line.strip() for line in val.split("\n") if line.strip()] if val else []
        meta[key] = val if val not in ("", []) else ([] if key in LIST_KEYS else None)
    if "techniques" in v:
        tokens = [t.strip().upper() for t in re.split(r"[,\s]+", v["techniques"] or "") if t.strip()]
        bad = [t for t in tokens if not TECHNIQUE.match(t)]
        if bad:
            problems.append(f"**MITRE techniques**: {', '.join(bad)} should look like T1110 or T1110.003.")
        meta["techniques"] = [t for t in tokens if TECHNIQUE.match(t)]

    sections = {}
    for el in form["body"]:
        if el.get("id", "").startswith("section_"):
            sections[el["attributes"]["label"]] = v.get(el["id"], "")
    query = v.get("query") or None
    for name, text in sections.items():
        if not (text or "").strip():
            problems.append(f"**{name}** is empty.")
    if any(el.get("id") == "query" for el in form["body"]) and not query:
        problems.append("**Query** is empty.")

    categories = meta.get("category") or []
    folder = None
    for cat in categories or [None]:  # a category with its own folder (e.g. OT) wins
        folder = find_folder(sources, type_, platform, cat)
        if folder and cat:
            break
    if folder is None:
        problems.append(f"No folder is set up for a {type_} on {platform or 'no platform'}; ask a maintainer.")
    if problems:
        return None, problems, None

    name = safe_filename(title, vocab)
    dest = folder / f"{name}.md"
    rel = dest.relative_to(ROOT).as_posix()
    if dest.exists():
        return None, [f"`{rel}` already exists. Use a different title, or edit that file in a pull request."], None

    lang = vocab["platforms"][platform]["langs"][0] if platform else None
    text = render_markdown(title, type_, meta, vocab, query, lang, sections)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8", newline="\n")

    # Check the new file exactly as the pull request check will.
    items, load_errors, _ = load_items(vocab, sources)
    item = next((i for i in items if i["id"] == rel), None)
    errs = [e for e in load_errors if e.startswith(rel)]
    if item is None:
        errs.append(f"`{rel}` is not picked up by any folder rule.")
    else:
        errs += check_item(item, vocab, {i["id"] for i in items})
        errs += [f"{rel}: missing {m}" for m in item["missing"]]
    if errs:
        dest.unlink()
        return None, [e.replace(f"{rel}: ", "") for e in errs], None
    return rel, [], f"Add {vocab['types'][type_].lower()}: {title}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", default=os.environ.get("GITHUB_EVENT_PATH"))
    parser.add_argument("--out", default=os.environ.get("OUT_DIR", "."))
    args = parser.parse_args()
    if not args.event:
        sys.exit("No event file: set GITHUB_EVENT_PATH or pass --event")
    issue = json.loads(Path(args.event).read_text(encoding="utf-8"))["issue"]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    vocab, sources = load_schema()

    rel, problems, pr_title = build(issue, vocab, sources)
    number = int(issue["number"])
    branch = f"content/issue-{number}"

    if problems:
        lines = ["**I couldn't create the pull request yet.** Please edit this issue to fix:", ""]
        lines += [f"- {p}" for p in problems]
        lines += ["", "Editing the issue runs this again. The standard is in `docs/standards.md`."]
        (out / "comment.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    else:
        (out / "pr_title.txt").write_text(pr_title, encoding="utf-8")
        (out / "pr_body.md").write_text(
            f"Created from the upload form in #{number}.\n\n"
            f"- File: `{rel}`\n"
            "- Generated in the standard format and checked against it.\n\n"
            "Reviewer: check the query and wording, then approve and merge.\n"
            f"If CI checks didn't start, close and reopen this pull request.\n\nCloses #{number}\n",
            encoding="utf-8")
        (out / "comment.md").write_text(
            f"Created `{rel}`. The pull request is linked below; a code owner will review it.\n"
            "To change anything, edit this issue and the pull request updates.\n", encoding="utf-8")

    outputs = {"ok": "false" if problems else "true", "path": rel or "", "branch": branch}
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            for k, val in outputs.items():
                f.write(f"{k}={val}\n")
    print(json.dumps(outputs))
    print((out / "comment.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
