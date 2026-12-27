"""Check indexed content and the path rules against schema/vocabulary.yml.

Every value given must be allowed. Files named for strict checking must also
meet the upload standard (required fields and sections per type).

  python scripts/check_frontmatter.py                     # all files, lenient
  python scripts/check_frontmatter.py --changed origin/main   # strict for files changed since main
  python scripts/check_frontmatter.py --strict-all        # strict for every file
  python scripts/check_frontmatter.py --report            # list files that miss the standard
"""
import argparse
import datetime
import re
import subprocess
import sys

from siemhub import ROOT, SIDECAR, load_items, load_schema

TECHNIQUE = re.compile(r"^T\d{4}(\.\d{3})?$")


def check_rules(sources, vocab):
    errors = []
    for r in sources["rules"]:
        where = f"schema/sources.yml rule '{r['path']}'"
        if r["path"].split("/")[0] in ("*", "**") or "*" in r["path"].split("/")[0]:
            errors.append(f"{where}: must start with a folder name")
        if r.get("type") not in vocab["types"]:
            errors.append(f"{where}: unknown type '{r.get('type')}'")
        if r.get("platform") and r["platform"] not in vocab["platforms"]:
            errors.append(f"{where}: unknown platform '{r['platform']}'")
        for c in r.get("category") or []:
            if c not in vocab["categories"]:
                errors.append(f"{where}: unknown category '{c}'")
    return errors


def check_item(item, vocab, all_ids):
    where = item["path"]
    errors = []

    def allowed(field, values, choices):
        for v in values:
            if v not in choices:
                errors.append(f"{where}: {field} '{v}' is not allowed; use one of {sorted(choices)}")

    allowed("type", [item["type"]], vocab["types"])
    allowed("platforms", item["platforms"], vocab["platforms"])
    allowed("category", item["category"], vocab["categories"])
    allowed("fmo", item["fmo"], vocab["fmo"])
    allowed("source_type", item["source_type"], vocab["source_types"])
    allowed("tactics", item["tactics"], vocab["tactics"])
    for field in ("severity", "status"):
        if item.get(field) is not None:
            allowed(field, [str(item[field])], vocab[field])
    for t in item["techniques"]:
        if not TECHNIQUE.match(t):
            errors.append(f"{where}: technique '{t}' should look like T1110 or T1110.001")
    for r in item["related"]:
        if r not in all_ids:
            errors.append(f"{where}: related item '{r}' does not exist")
    if item.get("last_reviewed"):
        try:
            datetime.date.fromisoformat(item["last_reviewed"])
        except ValueError:
            errors.append(f"{where}: last_reviewed must be a date like 2026-11-01")
    return errors


def changed_files(base):
    """Files added, modified or renamed since the merge base with `base`."""
    out = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=AMR", f"{base}...HEAD"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    paths = set()
    for line in out.splitlines():
        if line.endswith(SIDECAR):
            # A changed sidecar counts as a change to the file it describes.
            car = ROOT / line
            stem = car.name[: -len(SIDECAR)]
            paths.update(
                p.relative_to(ROOT).as_posix()
                for p in car.parent.glob(f"{stem}.*")
                if not p.name.endswith(SIDECAR)
            )
        else:
            paths.add(line)
    return paths


def orphan_sidecars(sources):
    roots = sorted({r["path"].split("/")[0] for r in sources["rules"]})
    errors = []
    for root in roots:
        for car in (ROOT / root).rglob(f"*{SIDECAR}") if (ROOT / root).is_dir() else []:
            stem = car.name[: -len(SIDECAR)]
            if not [p for p in car.parent.glob(f"{stem}.*") if not p.name.endswith(SIDECAR)]:
                errors.append(f"{car.relative_to(ROOT).as_posix()}: no file named '{stem}.<ext>' next to it")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--changed", metavar="BASE", help="strict check for files changed since BASE")
    parser.add_argument("--strict-all", action="store_true", help="strict check for every file")
    parser.add_argument("--report", action="store_true", help="list files that miss the standard")
    args = parser.parse_args()

    vocab, sources = load_schema()
    errors = check_rules(sources, vocab) + orphan_sidecars(sources)
    items, load_errors, unindexed = load_items(vocab, sources)
    errors += load_errors
    all_ids = {i["id"] for i in items}
    for item in items:
        errors += check_item(item, vocab, all_ids)

    strict = set()
    if args.strict_all:
        strict = all_ids
    elif args.changed:
        strict = changed_files(args.changed) & all_ids
        print(f"Strict check for {len(strict)} changed file(s)")
    for item in items:
        if item["id"] in strict:
            errors += [f"{item['path']}: missing {m} (see templates/)" for m in item["missing"]]

    if args.report:
        for item in items:
            if item["missing"]:
                print(f"{item['path']}\n    missing: {', '.join(item['missing'])}")

    for path in unindexed:
        print(f"warning: {path} matches no rule in schema/sources.yml and is not indexed")
    if errors:
        print("Content check failed:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    missing = sum(i["needs_metadata"] for i in items)
    print(f"Content check passed: {len(items)} items, {missing} not yet at the standard")


if __name__ == "__main__":
    main()
