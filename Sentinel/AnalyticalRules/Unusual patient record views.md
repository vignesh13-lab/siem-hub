---
summary: One user opens far more patient records than normal in an hour.
severity: medium
status: draft
owner: Healthcare Detection Team
last_reviewed: 2026-03-10
fmo: [healthcare]
category: [it]
source_type: [application]
tactics: [collection]
techniques: [T1213]
---

# Unusual patient record views

## Query

```kql
DemoEhrAudit_CL
| where Action_s == "record_view"
| summarize Patients = dcount(PatientId_s) by User_s, bin(TimeGenerated, 1h)
| where Patients > 50
```

## Description

Counts distinct patient records each user views per hour.

## Tuning

Ward clerks and billing staff view many records. Set per-role thresholds.

## Response

Check with the user's manager before contacting the user.
