"""Create a new content file from the standard template, in the right folder.

  python scripts/new_item.py detection "Brute force login attempts" --platform splunk
  python scripts/new_item.py detection "Modbus write from unapproved host" --platform splunk --category ot
  python scripts/new_item.py sop "Account compromise response"
  python scripts/new_item.py dashboard "Failed logins overview" --platform crowdstrike --file export.yaml

The folder comes from schema/sources.yml; the file name is the title.
"""
import argparse
import datetime
import re
import shutil
import sys
from pathlib import Path

from siemhub import ROOT, SIDECAR, load_schema

TEMPLATES = ROOT / "templates"
FILE_TYPES = {"dashboard", "parser", "lookup"}  # non-Markdown: file + sidecar


def find_folder(sources, type_, platform, category):
    wanted_cat = {category} if category else set()
    matches = [
        r for r in sources["rules"]
        if r["type"] == type_
        and r.get("platform") == platform
        and set(r.get("category") or []) == wanted_cat
        and r["path"].endswith("/**")
        and "*" not in r["path"][:-3]
    ]
    if not matches:
        options = [
            f"--platform {r.get('platform') or '(none)'}" + (f" --category {','.join(r['category'])}" if r.get("category") else "")
            for r in sources["rules"] if r["type"] == type_
        ]
        hint = "\n  ".join(options) if options else "(no folder rule for this type yet: ask a maintainer)"
        sys.exit(f"No folder for type '{type_}' with those options. Try:\n  {hint}")
    return matches[0]["path"][:-3]


def main():
    vocab, sources = load_schema()
    parser = argparse.ArgumentParser(description="Create a content file from the standard template.")
    parser.add_argument("type", choices=sorted(vocab["types"]))
    parser.add_argument("title", help="sentence case, becomes the file name")
    parser.add_argument("--platform", choices=sorted(vocab["platforms"]))
    parser.add_argument("--category", choices=sorted(vocab["categories"]))
    parser.add_argument("--file", type=Path, help="the dashboard, parser or lookup file to add")
    args = parser.parse_args()

    if not re.match(vocab["standard"]["filename"], args.title):
        sys.exit("Use only letters, digits, spaces and - _ . ( ) in the title.")
    folder = ROOT / find_folder(sources, args.type, args.platform, args.category)
    today = datetime.date.today().isoformat()

    if args.type in FILE_TYPES:
        if not args.file or not args.file.is_file():
            sys.exit(f"A {args.type} needs --file pointing at the file to add.")
        dest = folder / f"{args.title}{args.file.suffix.lower()}"
        sidecar = folder / f"{args.title}{SIDECAR}"
        for p in (dest, sidecar):
            if p.exists():
                sys.exit(f"{p.relative_to(ROOT)} already exists.")
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.file, dest)
        text = (TEMPLATES / "sidecar.meta.yml").read_text(encoding="utf-8")
        text = text.replace("title: Title in sentence case", f"title: {args.title}")
        sidecar.write_text(text.replace("YYYY-MM-DD", today), encoding="utf-8", newline="\n")
        created = [dest, sidecar]
    else:
        template = TEMPLATES / f"{args.type}.md"
        if not template.exists():
            sys.exit(f"No template for '{args.type}' in templates/.")
        dest = folder / f"{args.title}.md"
        if dest.exists():
            sys.exit(f"{dest.relative_to(ROOT)} already exists.")
        text = template.read_text(encoding="utf-8").replace("YYYY-MM-DD", today)
        text = re.sub(r"^# .+$", f"# {args.title}", text, count=1, flags=re.M)
        if args.platform:
            lang = vocab["platforms"][args.platform]["langs"][0]
            text = re.sub(r"^```(spl|kql|cql)$", f"```{lang}", text, flags=re.M)
            text = re.sub(r"^platforms: \[[^\]]*\]", f"platforms: [{args.platform}]", text, flags=re.M)
        if args.category:
            text = re.sub(r"^category: \[[^\]]*\]", f"category: [{args.category}]", text, flags=re.M)
        folder.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8", newline="\n")
        created = [dest]

    for p in created:
        print(f"Created {p.relative_to(ROOT).as_posix()}")
    print("Fill in every field and section, then run: python scripts/check_frontmatter.py --changed origin/main")


if __name__ == "__main__":
    main()
