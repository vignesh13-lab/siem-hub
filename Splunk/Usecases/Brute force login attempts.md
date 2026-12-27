---
summary: One source fails to log in to many accounts in a short window.
severity: high
status: production
owner: SOC Detection Team
last_reviewed: 2026-11-20
fmo: [all]
category: [it]
source_type: [windows, identity]
tactics: [credential-access]
techniques: [T1110, T1110.003]
related:
  - Sentinel/AnalyticalRules/Brute force login attempts.md
  - CrowdstrikeNGSIEM/Queries/Brute force login attempts.md
  - SOPs/Account compromise response.md
---

# Brute force login attempts

## Query

```spl
index=demo_auth action=failure
| bin _time span=10m
| stats dc(user) as users, count as failures by _time, src
| where failures > 20 AND users > 3
```

## Description

Flags a source IP that fails more than 20 logins across more than 3 accounts in 10 minutes.

## Tuning

Exclude vulnerability scanners with the `scanner_allowlist` lookup.

## Response

Follow the account compromise SOP.
