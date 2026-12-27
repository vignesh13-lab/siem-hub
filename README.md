# SIEM Hub

One place for SIEM content: detections for Splunk, Sentinel and CrowdStrike, SOPs, POCs, assets, accelerators, enablers and docs. The site has a filterable explorer and contributor docs.

Demo repo: sample data only.

## Layout

```
content/<type>/<item>/README.md   metadata (front matter) and write-up
content/<type>/<item>/splunk.spl  one query file per SIEM
schema/vocabulary.yml             allowed label values
scripts/                          validator and data builder
explorer/                         Vite + React explorer (site root)
docs/                             MkDocs guides (site /docs/)
templates/                        starting points for new items
```

## Run locally

```bash
pip install -r requirements.txt
python scripts/check_frontmatter.py
python scripts/build_data.py
cd explorer && npm install && npm run dev
```

See [docs/contributing.md](docs/contributing.md) to add content.
