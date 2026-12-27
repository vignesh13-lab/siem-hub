# Metadata reference

Front matter goes at the top of a Markdown file. Every field is optional. Any value given must be in `schema/vocabulary.yml`, so `Banking` and `banking` can't split a filter.

| Field | Values |
|---|---|
| `title` | Overrides the `#` heading. |
| `summary` | One line, shown on the card. |
| `type` | Overrides the type from the folder rule. |
| `severity` | `low`, `medium`, `high`, `critical` |
| `status` | `draft`, `testing`, `production`, `deprecated` |
| `owner` | Team or person. |
| `last_reviewed` | Date, `2026-11-01`. Older than six months shows "review due". |
| `category` | `it`, `ot`, `ai`, `cloud`. Added to the folder rule's category. |
| `fmo` | Sectors. `all` matches every sector filter. |
| `source_type` | See `source_types` in the vocabulary. |
| `tactics` | MITRE tactic names, e.g. `credential-access`. |
| `techniques` | MITRE IDs, e.g. `T1110` or `T1110.003`. |
| `platforms` | Extra platforms, for SOPs and other items with no queries. |
| `related` | Other files by repo path. |

## Needs metadata

Detections without `summary`, `severity`, `tactics` and `techniques`, and hunting queries without `summary` and `tactics`, get a "needs metadata" label. Use the **Metadata** filter in the explorer to find them.

## Derived fields

- **Type, platform and category** come from the folder rule in `schema/sources.yml`.
- **Platforms** also come from the code block languages in the file.
