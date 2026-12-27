---
title: Unusual volume of patient record views
summary: One user opens far more patient records than normal in an hour.
severity: medium
status: draft
owner: Healthcare Detection Team
last_reviewed: 2026-03-10
fmo: [healthcare]
source_type: [application]
tactics: [collection]
techniques: [T1213]
---

## Description

Counts distinct patient records each user views per hour in the EHR audit log and flags users above 50.

## Tuning and false positives

Ward clerks and billing staff view many records. Set per-role thresholds with a lookup.
