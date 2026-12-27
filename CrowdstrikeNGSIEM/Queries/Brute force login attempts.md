---
summary: One source fails to log in to many accounts in a short window.
severity: high
status: testing
owner: SOC Detection Team
last_reviewed: 2026-11-20
fmo: [all]
category: [it]
source_type: [windows, edr]
tactics: [credential-access]
techniques: [T1110]
related: [SOPs/Account compromise response.md]
---

# Brute force login attempts

## Query

```cql
#event_simpleName=UserLogonFailed2
| groupBy([RemoteAddressIP4], function=[count(as=failures), count(UserName, distinct=true, as=users)])
| failures > 20
| users > 3
```

## Description

Same logic as the Splunk version, on Falcon sensor logon events.

## Tuning

Set the search window to 10 minutes.

## Response

Follow the account compromise SOP.
