# Upload standard

Every new or changed file must meet this standard. The pull request check enforces it. Older files that don't meet it yet show a "not standard" label in the explorer, with a list of what's missing.

The rules live in `schema/vocabulary.yml` under `standard`. The templates in `templates/` already follow them.

## Every content type

| Requirement | Detail |
|---|---|
| Fields | `summary`, `owner`, `status`, `last_reviewed` |
| Title | A `# Title` heading in sentence case, or `title:` in the sidecar |
| File name | The title. Letters, digits, spaces and `- _ . ( )` only. |
| Placeholders | No `TODO` left from the template |

## Per type

| Type | Template | Extra fields | Sections (`##`) | Query |
|---|---|---|---|---|
| Detection | `detection.md` | `severity`, `fmo`, `source_type`, `tactics`, `techniques` | Description, Tuning, Response | Yes |
| Hunting query | `hunting.md` | `source_type`, `tactics` | Description, Investigation | Yes |
| Dashboard | file + `sidecar.meta.yml` | `source_type` | | |
| Parser | file + `sidecar.meta.yml` | `source_type` | | |
| Lookup | file + `sidecar.meta.yml` | | | |
| Enabler | `enabler.md` | `platforms`, `source_type` | Overview, Steps, Validation | |
| Query reference | `reference.md` | | Syntax, Example | |
| SOP | `sop.md` | | Purpose, Steps, Escalation | |
| POC | `poc.md` | `platforms` | Objective, Steps, Expected result | |
| Accelerator | `accelerator.md` | `platforms`, `related` | Overview, Deployment | |
| Doc | `doc.md` | | | |

A section heading may be longer than its name, for example `## Tuning and false positives` counts as Tuning.

## Field values

| Field | Values |
|---|---|
| `severity` | `low`, `medium`, `high`, `critical` |
| `status` | `draft`, `testing`, `production`, `deprecated` |
| `last_reviewed` | Date, `2026-11-01`. Older than six months shows "review due". |
| `fmo` | Sectors: `all`, `banking`, `healthcare`, `insurance`. `all` matches every sector filter. |
| `category` | `it`, `ot`, `ai`, `cloud`. Some folders add one automatically. |
| `source_type` | `windows`, `linux`, `macos`, `edr`, `identity`, `firewall`, `proxy`, `dns`, `email`, `cloud`, `ot`, `application` |
| `tactics` | MITRE tactic names, e.g. `credential-access` |
| `techniques` | MITRE IDs, e.g. `T1110` or `T1110.003` |
| `platforms` | `splunk`, `sentinel`, `defender`, `crowdstrike` |
| `related` | Other files by repo path |

Any other value is rejected, so `Banking` and `banking` can't split a filter. To add a value, ask a maintainer to update `schema/vocabulary.yml`.

## Queries

Put the query in a code block marked with its language: `spl`, `kql` or `cql`. It shows as a tab with a Copy button. To give the same detection for another SIEM, add a file in that SIEM's folder and link the two with `related`.
