---
title: SWIFT payment message amount changed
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

## Description

Watches the payment messaging audit log for messages whose amount changes between creation and release. Sample data uses the demo `demo_swift` index.

## Tuning and false positives

Corrections by the payments operations team are logged with a ticket number. Exclude events that carry one.
