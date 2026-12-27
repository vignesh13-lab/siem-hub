"""Build the explorer's data from content/.

Writes explorer/public/data/items.json and copies each item's files to
explorer/public/content/ so the explorer can offer downloads.
Run: python scripts/build_data.py
"""
import datetime
import json
import shutil
import sys

from siemhub import CONTENT, ROOT, load_items, load_vocab

PUBLIC = ROOT / "explorer" / "public"


def main():
    vocab = load_vocab()
    items = []
    for item, errors in load_items(vocab):
        if errors:
            sys.exit("Fix content errors first: python scripts/check_frontmatter.py")
        items.append(item)

    data_dir = PUBLIC / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "vocabulary": vocab,
        "items": items,
    }
    (data_dir / "items.json").write_text(json.dumps(payload, indent=1, default=str), encoding="utf-8")

    out = PUBLIC / "content"
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(CONTENT, out)
    print(f"Wrote {len(items)} items to {data_dir / 'items.json'}")


if __name__ == "__main__":
    main()
