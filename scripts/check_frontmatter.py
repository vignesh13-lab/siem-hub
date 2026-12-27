"""Validate every item under content/ against schema/vocabulary.yml.

Run: python scripts/check_frontmatter.py
"""
import datetime
import re
import sys

from siemhub import load_items, load_vocab

TECHNIQUE = re.compile(r"^T\d{4}(\.\d{3})?$")


def check(item, vocab, all_ids):
    where = f"{item['path']}/README.md"
    errors = []
    required = vocab["required"]["all"] + vocab["required"].get(item["type"], [])
    for key in required:
        if not item.get(key):
            errors.append(f"{where}: missing '{key}'")

    def allowed(field, values, choices):
        for v in values:
            if v not in choices:
                errors.append(f"{where}: {field} '{v}' is not allowed; use one of {sorted(choices)}")

    allowed("fmo", item["fmo"], vocab["fmo"])
    allowed("source_type", item["source_type"], vocab["source_types"])
    allowed("tactics", item["tactics"], vocab["tactics"])
    allowed("platforms", item["platforms"], vocab["platforms"])
    if item.get("severity") is not None:
        allowed("severity", [str(item["severity"])], vocab["severity"])
    if item.get("status") is not None:
        allowed("status", [str(item["status"])], vocab["status"])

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

    for platform, q in item["queries"].items():
        ext = vocab["platforms"][platform]["ext"]
        if not q["file"].endswith(f".{ext}"):
            errors.append(f"{item['path']}/{q['file']}: {platform} queries use .{ext}")
        if not q["text"]:
            errors.append(f"{item['path']}/{q['file']}: query file is empty")
    if item["type"] == "detection" and not item["queries"]:
        errors.append(f"{item['path']}: a detection needs at least one query file, e.g. splunk.spl")
    return errors


def main():
    vocab = load_vocab()
    loaded = list(load_items(vocab))
    all_ids = {item["id"] for item, _ in loaded}
    errors = []
    for item, load_errors in loaded:
        errors += load_errors or check(item, vocab, all_ids)

    if errors:
        print("Content check failed:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print(f"Content check passed ({len(loaded)} items)")


if __name__ == "__main__":
    main()
