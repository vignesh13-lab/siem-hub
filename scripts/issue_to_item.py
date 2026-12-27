"""Turn an upload-form issue into a content file. Run by .github/workflows/content-from-issue.yml.

Reads the issue from the GitHub event file (never from the command line or the
shell), writes the file in the standard format, checks it, and writes:
  $OUT_DIR/comment.md   comment for the issue (success or what to fix)
  $OUT_DIR/pr_title.txt, $OUT_DIR/pr_body.md   for the pull request
  $OUT_DIR/paths.txt    every file to commit
and the step outputs ok, path, branch.

If the submitter picked "other" and typed a new sector, source type, category
or SIEM, the value is added to schema/vocabulary.yml (and a folder rule to
schema/sources.yml for a new SIEM), and the forms are regenerated, all in the
same pull request. schema/ is maintainers-only, so a maintainer approves it.

Local test: python scripts/issue_to_item.py --event event.json --out /tmp/out
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import yaml

import vocabedit
from build_issue_forms import (EXTENDABLE, FORM_TYPES, FORMS, LABEL_PREFIX, OTHER, VOCAB_SECTION,
                               write_forms)
from check_frontmatter import check_item
from itemwriter import LIST_KEYS, find_folder, render_markdown, safe_filename
from siemhub import ROOT, load_items, load_schema

NO_RESPONSE = {"", "_No response_", "None"}
TECHNIQUE = re.compile(r"^T\d{4}(\.\d{3})?$")


def parse_body(body, form):
    """Map an issue-form body ("### Label\\n\\nvalue") back to field ids."""
    by_label = {el["attributes"]["label"]: el for el in form["body"] if el.get("id")}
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


def split_labels(text):
    return [t.strip() for t in (text or "").split(",") if t.strip()]


def plan_new_values(v, problems):
    """Work out what "other" entries add, checking them all before anything is edited.

    Returns a list of (field, label, language) to add.
    """
    plan = []
    if v.get("folder_platform") == OTHER:
        name = (v.get("folder_platform_other") or "").strip()
        if not name:
            problems.append("You picked **other** for SIEM: type its name in **New SIEM name**.")
        elif err := vocabedit.check_label(name):
            problems.append(f"**New SIEM name**: {err}")
        else:
            plan.append(("folder_platform", name, v.get("folder_platform_language") or ""))
    for key, shown in EXTENDABLE.items():
        if key not in v:
            continue
        picked = OTHER in (v.get(key) or [])
        typed = split_labels(v.get(f"{key}_other"))
        if picked and not typed:
            problems.append(f"You picked **other** for {shown}: type it in **New {shown} (if you picked other)**.")
        for label in typed:
            if err := vocabedit.check_label(label):
                problems.append(f"**New {shown}**: {err}")
            else:
                plan.append((key, label, ""))
    return plan


def apply_new_values(plan, v, type_):
    """Edit the vocabulary and sources. Returns notes like "sector: Retail (retail)"."""
    notes = []
    for field, label, language in plan:
        if field == "folder_platform":
            key, added = vocabedit.add_platform(label, language)
            v["folder_platform"] = key
            if added:
                folder = vocabedit.add_folder_rule(key, label, type_)
                notes.append(f"SIEM **{label}** (`{key}`), with folder `{folder}/`")
        elif field == "platforms":
            key, added = vocabedit.add_platform(label, language)
            v[field] = [x for x in v.get(field, []) if x != OTHER] + [key]
            if added:
                notes.append(f"platform **{label}** (`{key}`)")
        else:
            key, added = vocabedit.add_value(VOCAB_SECTION[field], label)
            v[field] = [x for x in v.get(field, []) if x != OTHER] + [key]
            if added:
                notes.append(f"{EXTENDABLE[field]} **{label}** (`{key}`)")
    for key in EXTENDABLE:  # drop a bare "other" if nothing was typed for it
        if isinstance(v.get(key), list):
            v[key] = list(dict.fromkeys(x for x in v[key] if x != OTHER))
    return notes


def snapshot():
    files = [vocabedit.VOCAB_FILE, vocabedit.SOURCES_FILE, *FORMS.glob("*.yml")]
    return {p: p.read_text(encoding="utf-8") for p in files}


def restore(saved):
    for p, text in saved.items():
        p.write_text(text, encoding="utf-8", newline="\n")


def build(issue, vocab, sources):
    """Return (relative path or None, problems, pr title, extra) where extra has paths and notes."""
    labels = [l["name"] if isinstance(l, dict) else l for l in issue.get("labels", [])]
    types = [l[len(LABEL_PREFIX):] for l in labels if l.startswith(LABEL_PREFIX)]
    type_ = next((t for t in types if t in FORM_TYPES), None)
    if not type_:
        return None, ["This issue has no `content:<type>` label, so I can't tell which form was used."], None, {}
    form = yaml.safe_load((FORMS / f"new-{type_}.yml").read_text(encoding="utf-8"))
    v = parse_body(issue.get("body"), form)
    problems = []

    title = (v.get("title") or "").strip()
    if not title:
        problems.append("**Title** is empty.")
    techniques = []
    if "techniques" in v:
        tokens = [t.strip().upper() for t in re.split(r"[,\s]+", v["techniques"] or "") if t.strip()]
        bad = [t for t in tokens if not TECHNIQUE.match(t)]
        if bad:
            problems.append(f"**MITRE techniques**: {', '.join(bad)} should look like T1110 or T1110.003.")
        techniques = [t for t in tokens if TECHNIQUE.match(t)]
    sections = {el["attributes"]["label"]: v.get(el["id"], "")
                for el in form["body"] if el.get("id", "").startswith("section_")}
    for name, text in sections.items():
        if not (text or "").strip():
            problems.append(f"**{name}** is empty.")
    query = v.get("query") or None
    if any(el.get("id") == "query" for el in form["body"]) and not query:
        problems.append("**Query** is empty.")
    plan = plan_new_values(v, problems)
    if problems:
        return None, problems, None, {}

    saved = snapshot()
    notes = []
    if plan:
        notes = apply_new_values(plan, v, type_)
        vocab, sources = load_schema()
        write_forms(vocab, sources)

    def fail(msgs):
        restore(saved)
        return None, msgs, None, {}

    platform = v.get("folder_platform") or None
    meta = {"techniques": techniques} if "techniques" in v else {}
    for key in ("summary", "severity", "status", "owner", "last_reviewed", "fmo", "category",
                "source_type", "tactics", "platforms", "related"):
        if key not in v:
            continue
        val = v[key]
        if key == "related":
            val = [line.strip() for line in val.split("\n") if line.strip()] if val else []
        meta[key] = val if val not in ("", []) else ([] if key in LIST_KEYS else None)

    folder = None
    for cat in meta.get("category") or [None]:  # a category with its own folder (e.g. OT) wins
        folder = find_folder(sources, type_, platform, cat)
        if folder and cat:
            break
    if folder is None:
        return fail([f"No folder is set up for a {type_} on {platform or 'no platform'}; ask a maintainer."])

    name = safe_filename(title, vocab)
    dest = folder / f"{name}.md"
    rel = dest.relative_to(ROOT).as_posix()
    if dest.exists():
        return fail([f"`{rel}` already exists. Use a different title, or edit that file in a pull request."])

    lang = vocab["platforms"][platform]["langs"][0] if platform else None
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(render_markdown(title, type_, meta, vocab, query, lang, sections),
                    encoding="utf-8", newline="\n")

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
        return fail([e.replace(f"{rel}: ", "") for e in errs])

    changed = [p for p, text in saved.items() if p.read_text(encoding="utf-8") != text]
    changed += [p for p in FORMS.glob("*.yml") if p not in saved]
    paths = [rel] + [p.relative_to(ROOT).as_posix() for p in changed]
    return rel, [], f"Add {vocab['types'][type_].lower()}: {title}", {"paths": paths, "notes": notes}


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

    rel, problems, pr_title, extra = build(issue, vocab, sources)
    number = int(issue["number"])
    branch = f"content/issue-{number}"

    if problems:
        lines = ["**I couldn't create the pull request yet.** Please edit this issue to fix:", ""]
        lines += [f"- {p}" for p in problems]
        lines += ["", "Editing the issue runs this again. The standard is in `docs/standards.md`."]
        (out / "comment.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    else:
        notes = extra.get("notes") or []
        new_values = ""
        if notes:
            new_values = ("\n**New allowed values** (need maintainer approval, since `schema/` is maintainers-only):\n"
                          + "".join(f"- {n}\n" for n in notes)
                          + "\nThe upload forms were regenerated to include them.\n")
        (out / "paths.txt").write_text("\n".join(extra["paths"]) + "\n", encoding="utf-8")
        (out / "pr_title.txt").write_text(pr_title, encoding="utf-8")
        (out / "pr_body.md").write_text(
            f"Created from the upload form in #{number}.\n\n"
            f"- File: `{rel}`\n"
            "- Generated in the standard format and checked against it.\n"
            f"{new_values}\n"
            "Reviewer: check the query and wording, then approve and merge.\n"
            "If CI checks didn't start, close and reopen this pull request.\n\n"
            f"Closes #{number}\n", encoding="utf-8")
        (out / "comment.md").write_text(
            f"Created `{rel}`. The pull request is linked below; a code owner will review it.\n"
            + (f"It also adds new allowed values: {'; '.join(notes)}.\n" if notes else "")
            + "To change anything, edit this issue and the pull request updates.\n", encoding="utf-8")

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
