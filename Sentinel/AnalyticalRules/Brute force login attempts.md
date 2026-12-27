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
---

# Brute force login attempts

```kql
SigninLogs
| where ResultType != "0"
| summarize Failures = count(), Users = dcount(UserPrincipalName)
    by IPAddress, bin(TimeGenerated, 10m)
| where Failures > 20 and Users > 3
```
