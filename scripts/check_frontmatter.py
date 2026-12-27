"""Check indexed content and the path rules against schema/vocabulary.yml.

Front matter is optional, but any value given must be allowed.
Run: python scripts/check_frontmatter.py
"""
import datetime
import re
import sys

from siemhub import load_items, load_schema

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


def main():
    vocab, sources = load_schema()
    errors = check_rules(sources, vocab)
    items, load_errors, unindexed = load_items(vocab, sources)
    errors += load_errors
    all_ids = {i["id"] for i in items}
    for item in items:
        errors += check_item(item, vocab, all_ids)

    for path in unindexed:
        print(f"warning: {path} matches no rule in schema/sources.yml and is not indexed")
    if errors:
        print("Content check failed:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    missing = sum(i["needs_metadata"] for i in items)
    print(f"Content check passed: {len(items)} items, {missing} need metadata")


if __name__ == "__main__":
    main()
