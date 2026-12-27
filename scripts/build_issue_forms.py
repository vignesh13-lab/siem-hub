"""Generate the GitHub issue forms (the upload form) from schema/vocabulary.yml.

One form per Markdown content type in .github/ISSUE_TEMPLATE/. Dropdowns list
exactly the allowed values, and required fields and sections follow the
upload standard. Submitting a form opens an issue; the content-from-issue
workflow turns it into a pull request.

  python scripts/build_issue_forms.py          # regenerate
  python scripts/build_issue_forms.py --check  # fail if the forms are out of date (CI)
"""
import argparse
import sys

import yaml

from itemwriter import required_fields
from siemhub import ROOT, load_schema

FORMS = ROOT / ".github" / "ISSUE_TEMPLATE"
# Types with a form. Dashboards, parsers and lookups need a file, so they use the CLI or web upload.
FORM_TYPES = ["detection", "hunting", "sop", "poc", "accelerator", "enabler", "reference", "doc"]
OPTIONAL = ["fmo", "category", "source_type", "tactics", "techniques", "platforms", "related"]
LABEL_PREFIX = "content:"

FIELD_TEXT = {
    "summary": ("Summary", "One line on what this is. Shown on the explorer card."),
    "owner": ("Owner", "Team or person responsible."),
    "last_reviewed": ("Last reviewed", "Date you last checked it, as YYYY-MM-DD."),
    "techniques": ("MITRE techniques", "Comma-separated IDs, e.g. T1110, T1110.003"),
    "related": ("Related items", "Other files by repo path, one per line, e.g. SOPs/Account compromise response.md"),
}
DROPDOWNS = {
    "severity": ("Severity", lambda v: v["severity"], False),
    "status": ("Status", lambda v: v["status"], False),
    "fmo": ("Sector (FMO)", lambda v: list(v["fmo"]), True),
    "category": ("Category", lambda v: list(v["categories"]), True),
    "source_type": ("Source types", lambda v: list(v["source_types"]), True),
    "tactics": ("MITRE tactics", lambda v: list(v["tactics"]), True),
    "platforms": ("Platforms", lambda v: list(v["platforms"]), True),
}


def folder_platforms(sources, type_):
    """Platforms that have a plain folder rule for this type ([] if the type has a shared folder)."""
    plain = [r for r in sources["rules"] if r["type"] == type_ and not r.get("category")
             and r["path"].endswith("/**") and "*" not in r["path"][:-3]]
    if any(not r.get("platform") for r in plain):
        return []
    return sorted({r["platform"] for r in plain})


def build_form(type_, vocab, sources):
    label = vocab["types"][type_]
    std = vocab["standard"]["types"].get(type_, {}) or {}
    required = required_fields(type_, vocab)
    platforms = folder_platforms(sources, type_)

    body = [{
        "type": "markdown",
        "attributes": {"value": (
            f"Fill in this form to add a **{label.lower()}**. When you submit it, a pull request "
            "with the file in the standard format is created automatically and linked here. "
            "If something is missing, a comment explains what to fix; edit the issue to retry.\n\n"
            "**Sample or sanitised data only: no real hostnames, IPs, customer names or credentials.**"
        )},
    }, {
        "type": "input", "id": "title",
        "attributes": {"label": "Title", "description": "Sentence case. Becomes the file name."},
        "validations": {"required": True},
    }]
    if platforms:
        body.append({
            "type": "dropdown", "id": "folder_platform",
            "attributes": {"label": "SIEM", "description": "Which SIEM this is for. Decides the folder.",
                           "options": platforms},
            "validations": {"required": True},
        })

    keys = [k for k in required]
    keys += [k for k in OPTIONAL if k not in keys and not (k == "platforms" and platforms)
             and not (k == "category" and type_ not in ("detection", "hunting"))]
    for key in keys:
        req = key in required
        if key in DROPDOWNS:
            text, options, multiple = DROPDOWNS[key]
            body.append({
                "type": "dropdown", "id": key,
                "attributes": {"label": text, "multiple": multiple, "options": options(vocab)},
                "validations": {"required": req},
            })
        else:
            text, desc = FIELD_TEXT.get(key, (key.replace("_", " ").capitalize(), ""))
            kind = "textarea" if key == "related" else "input"
            body.append({
                "type": kind, "id": key,
                "attributes": {"label": text, "description": desc},
                "validations": {"required": req},
            })

    if std.get("query"):
        body.append({
            "type": "textarea", "id": "query",
            "attributes": {"label": "Query", "description": "Paste the full query.", "render": "text"},
            "validations": {"required": True},
        })
    for section in std.get("sections", []) or ["Content"]:
        body.append({
            "type": "textarea", "id": f"section_{section.lower().replace(' ', '_')}",
            "attributes": {"label": section, "description": "Markdown is fine."},
            "validations": {"required": True},
        })

    return {
        "name": f"New {label.lower()}",
        "description": f"Submit a {label.lower()}; a pull request is created for you.",
        "title": f"[{label}] ",
        "labels": ["new-content", f"{LABEL_PREFIX}{type_}"],
        "body": body,
    }


HEADER = "# Generated by scripts/build_issue_forms.py from schema/vocabulary.yml. Do not edit by hand.\n"


def render(form):
    return HEADER + yaml.safe_dump(form, sort_keys=False, allow_unicode=True, width=1000)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the forms are out of date")
    parser.add_argument("--labels", action="store_true", help="print the labels the forms use, one per line")
    args = parser.parse_args()
    vocab, sources = load_schema()
    if args.labels:
        print("new-content")
        for t in FORM_TYPES:
            print(f"{LABEL_PREFIX}{t}")
        return

    wanted = {FORMS / f"new-{t}.yml": render(build_form(t, vocab, sources)) for t in FORM_TYPES}
    wanted[FORMS / "config.yml"] = HEADER + "blank_issues_enabled: true\n"

    stale = [p for p, text in wanted.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if args.check:
        if stale:
            print("Issue forms are out of date. Run: python scripts/build_issue_forms.py")
            for p in stale:
                print(" -", p.relative_to(ROOT).as_posix())
            sys.exit(1)
        print("Issue forms are up to date")
        return
    FORMS.mkdir(parents=True, exist_ok=True)
    for p, text in wanted.items():
        p.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {len(wanted)} files to {FORMS.relative_to(ROOT).as_posix()} ({len(stale)} changed)")


if __name__ == "__main__":
    main()
