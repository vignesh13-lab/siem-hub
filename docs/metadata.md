# Metadata reference

Each item is a folder with a `README.md`. Its front matter drives the explorer filters.

| Field | Required | Values |
|---|---|---|
| `title` | all | Sentence case. |
| `summary` | all | One line. |
| `owner` | all | Team or person. |
| `status` | all | `draft`, `testing`, `production`, `deprecated` |
| `last_reviewed` | all | Date, `2026-11-01`. Older than six months shows "review due". |
| `severity` | detections | `low`, `medium`, `high`, `critical` |
| `source_type` | detections | List, see `source_types` in the vocabulary. |
| `tactics` | detections | List of MITRE tactic names, e.g. `credential-access`. |
| `techniques` | detections | List of IDs, e.g. `T1110` or `T1110.003`. |
| `fmo` | optional | List of sectors. `all` matches every sector filter. |
| `platforms` | optional | For items without query files, e.g. an SOP for Splunk. |
| `related` | optional | Other items as `<folder>/<name>`, e.g. `sops/account-compromise`. Links show on both items. |

## Derived fields

- **Type** comes from the folder: `content/detections/` means detection.
- **Platforms** come from query file names: `splunk.spl` adds Splunk.

## Allowed values

The full lists are in `schema/vocabulary.yml`. The check script rejects anything else, so `Banking` and `banking` can't split a filter.
