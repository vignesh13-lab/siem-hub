---
title: Account compromise response
summary: Steps to contain and investigate a suspected compromised account.
status: production
owner: SOC
last_reviewed: 2026-10-17
fmo: [all]
source_type: [identity, windows]
tactics: [credential-access, persistence]
related: [detections/brute-force-login, detections/new-admin-account]
---

## Steps

1. Confirm the alert and identify the affected user and source IP.
2. Check recent logins and privilege changes for that user.
3. Reset credentials and revoke active sessions.
4. Isolate affected hosts if lateral movement is suspected.
5. Document findings in the ticket and close or escalate.

## Escalation

Escalate to the incident response lead if privileged access was involved.
