---
summary: One source fails to log in to many accounts in a short window.
severity: high
status: production
owner: SOC Detection Team
last_reviewed: 2026-11-20
fmo: [all]
category: [it]
source_type: [identity]
tactics: [credential-access]
techniques: [T1110, T1110.003]
related: [SOPs/Account compromise response.md]
---

# Brute force login attempts

## Query

```kql
SigninLogs
| where ResultType != "0"
| summarize Failures = count(), Users = dcount(UserPrincipalName)
    by IPAddress, bin(TimeGenerated, 10m)
| where Failures > 20 and Users > 3
```

## Description

Same logic as the Splunk version, on Entra ID sign-in logs.

## Tuning

Exclude known scanner IPs with a watchlist.

## Response

Follow the account compromise SOP.
