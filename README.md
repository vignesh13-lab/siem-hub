# SIEM Hub

One place for SIEM content: Splunk, Sentinel, Defender XDR and CrowdStrike detections, hunting queries, dashboards, parsers, lookups, SOPs, POCs, accelerators and docs. The site has a filterable explorer and contributor docs.

Demo repo: sample data only.

## Layout

Content stays in platform folders, the way the team already works:

```
Splunk/  Sentinel/  Microsoft XDR/  CrowdstrikeNGSIEM/  OT-Splunk-Detections/
SOPs/  POCs/  Accelerators/  Enablers/  Guides/
schema/sources.yml      folder -> platform and type rules
schema/vocabulary.yml   allowed label values
scripts/                indexer, validator, data builder
explorer/               Vite + React explorer (site root)
docs/                   MkDocs guides (site /docs/)
templates/              one template per content type
scripts/new_item.py     create a new file in the right place
```

## Run locally

```bash
pip install -r requirements.txt
python scripts/check_frontmatter.py
python scripts/build_data.py
cd explorer && npm install && npm run dev
```

See [docs/contributing.md](docs/contributing.md) to add content.
