---
title: User added to a privileged group
summary: An account is added to a local or domain admin group.
severity: medium
status: production
owner: SOC Detection Team
last_reviewed: 2026-10-05
fmo: [all]
source_type: [windows]
tactics: [persistence, privilege-escalation]
techniques: [T1098]
related: [sops/account-compromise]
---

## Description

Alerts when a user joins a security-enabled group (Windows events 4728, 4732 and 4756). Attackers add accounts to admin groups to keep access.

## Tuning and false positives

Suppress approved change windows and provisioning service accounts.
