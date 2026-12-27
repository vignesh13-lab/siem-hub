---
title: Brute force login attempts
summary: One source fails to log in to many accounts in a short window.
severity: high
status: production
owner: SOC Detection Team
last_reviewed: 2026-11-20
fmo: [all]
source_type: [windows, identity]
tactics: [credential-access]
techniques: [T1110, T1110.003]
related: [sops/account-compromise, pocs/brute-force-simulation, assets/auth-dashboard]
---

## Description

Flags a source IP that fails more than 20 logins across more than 3 accounts within 10 minutes. This pattern matches password guessing and password spraying.

## Tuning and false positives

- Exclude vulnerability scanners with the `scanner_allowlist.csv` lookup from the auth dashboard asset.
- Shared NAT and VPN gateways can trip the threshold. Raise it for those sources only.

## Response

Follow the account compromise SOP.
