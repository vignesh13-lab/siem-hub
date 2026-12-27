---
summary: A payment message's amount changes after it was first created.
severity: critical
status: testing
owner: Banking Detection Team
last_reviewed: 2026-11-28
fmo: [banking]
source_type: [application]
tactics: [impact]
techniques: [T1565.002]
---

# SWIFT payment amount changed

```spl
index=demo_swift sourcetype=demo:swift:audit event=message_modified
| where amount != previous_amount AND isnull(ticket)
| table _time, message_ref, user, previous_amount, amount
```

Corrections by payments operations carry a ticket number and are excluded.
