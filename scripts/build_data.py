"""Build the explorer's data from the indexed content.

Writes explorer/public/data/items.json and copies each indexed file to
explorer/public/files/ so the explorer can offer downloads.
Run: python scripts/build_data.py
"""
import datetime
import json
import shutil
import sys

from siemhub import ROOT, load_items, load_schema

PUBLIC = ROOT / "explorer" / "public"


def main():
    vocab, sources = load_schema()
    items, errors, _ = load_items(vocab, sources)
    if errors:
        sys.exit("Fix content errors first: python scripts/check_frontmatter.py")

    data_dir = PUBLIC / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "vocabulary": vocab,
        "items": items,
    }
    (data_dir / "items.json").write_text(json.dumps(payload, indent=1, default=str), encoding="utf-8")

    files = PUBLIC / "files"
    shutil.rmtree(files, ignore_errors=True)
    for item in items:
        dest = files / item["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / item["path"], dest)
    print(f"Wrote {len(items)} items to {data_dir / 'items.json'}")


if __name__ == "__main__":
    main()
