---
summary: One source fails to log in to many accounts in a short window.
severity: high
status: testing
owner: SOC Detection Team
last_reviewed: 2026-11-20
fmo: [all]
source_type: [windows, edr]
tactics: [credential-access]
techniques: [T1110]
---

# Brute force login attempts

```cql
#event_simpleName=UserLogonFailed2
| groupBy([RemoteAddressIP4], function=[count(as=failures), count(UserName, distinct=true, as=users)])
| failures > 20
| users > 3
```
