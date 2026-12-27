---
# Everything here is optional, but filled-in fields power the explorer filters.
summary: One line on what it detects.
severity: medium            # low | medium | high | critical
status: draft               # draft | testing | production | deprecated
owner: SOC Detection Team
last_reviewed: 2026-01-01
fmo: [all]                  # sectors, see schema/vocabulary.yml
category: [it]              # it | ot | ai | cloud
source_type: [windows]
tactics: [credential-access]
techniques: [T1110]
related: []                 # other files, e.g. SOPs/Account compromise response.md
---

# Short name in sentence case

```spl
index=demo_index sourcetype=demo:sourcetype
| stats count by host
```

## Description

What this detects and why it matters.

## Tuning

Known benign causes and how to exclude them.
