---
title: Detection lifecycle
summary: How a detection moves from draft to production and when it is retired.
status: production
owner: SOC Detection Team
last_reviewed: 2026-12-10
fmo: [all]
---

| Status | Meaning |
|---|---|
| draft | Idea or first query, not running anywhere. |
| testing | Running in a lab or in report-only mode. |
| production | Alerting, with an SOP and an owner. |
| deprecated | Kept for reference, not deployed. |

Review every production detection at least every six months and update `last_reviewed`.
