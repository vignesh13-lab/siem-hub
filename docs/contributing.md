# Contributing

Only designated contributors can add content. Every change goes through a pull request and needs code-owner approval.

## Add an item

1. Create a branch.
2. Copy a template folder into `content/<type>/<your-item-name>/`:
    - detections: `templates/detection/`
    - everything else: `templates/other/`
3. Fill in the front matter in `README.md` and write the description below it.
4. Add one query file per SIEM, named after the platform: `splunk.spl`, `sentinel.kql`, `crowdstrike.cql`. Delete the ones you don't need.
5. Put attachments (dashboards, lookups, scripts) in the same folder.
6. Run the checks, then push and open a pull request:

```bash
python scripts/check_frontmatter.py
python scripts/build_data.py
mkdocs build --strict
```

## Folders

| Folder | Type |
|---|---|
| `content/detections/` | Detection |
| `content/sops/` | SOP |
| `content/pocs/` | POC |
| `content/assets/` | Asset |
| `content/accelerators/` | Accelerator |
| `content/enablers/` | Enabler |
| `content/guides/` | Doc |

## Add a new label value

Allowed values live in `schema/vocabulary.yml`. Adding a platform, sector or source type there is a maintainer change, so ask in your pull request.

## Sample data only

The demo repo is public. Use placeholder index names like `demo_auth` and documentation IP ranges (192.0.2.0/24, 198.51.100.0/24). No real hostnames, IPs or credentials.
