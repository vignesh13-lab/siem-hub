---
summary: TODO One line on what this detects.
severity: medium            # low | medium | high | critical
status: draft               # draft | testing | production | deprecated
owner: SOC Detection Team
last_reviewed: YYYY-MM-DD
fmo: [all]                  # all | banking | healthcare | insurance
category: [it]              # it | ot | ai | cloud
source_type: [windows]      # see schema/vocabulary.yml
tactics: [credential-access]
techniques: [T1110]
related: []                 # other files by path, e.g. SOPs/Account compromise response.md
---

# Title in sentence case

## Query

```spl
TODO replace with your query
index=demo_index sourcetype=demo:sourcetype
| stats count by host
```

## Description

TODO: What this detects, why it matters, and the logic in one or two sentences.

## Tuning

TODO: Known false positives and how to exclude them.

## Response

TODO: What the analyst does first. Link the SOP in `related`.

## References

- TODO: Links to vendor docs, blog posts or ATT&CK pages.
