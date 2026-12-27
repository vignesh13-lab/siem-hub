---
summary: Steps to contain and investigate a suspected compromised account.
status: production
owner: SOC
last_reviewed: 2026-10-17
fmo: [all]
platforms: [splunk, sentinel, crowdstrike]
tactics: [credential-access]
related: [Splunk/Usecases/Brute force login attempts.md]
---

# Account compromise response

## Purpose

Use when a detection suggests an account is in the wrong hands.

## Steps

1. Confirm the alert and identify the affected user and source IP.
2. Check recent logins and privilege changes for that user.
3. Reset credentials and revoke active sessions.
4. Isolate affected hosts if lateral movement is suspected.
5. Document findings in the ticket.

## Escalation

Escalate to the incident response lead if privileged access was involved.
