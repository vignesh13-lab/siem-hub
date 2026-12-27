---
summary: An AI service API key is used from a country not seen for it in 30 days.
severity: medium
status: testing
owner: Cloud Detection Team
last_reviewed: 2026-12-12
fmo: [all]
source_type: [cloud]
tactics: [credential-access, initial-access]
techniques: [T1078]
---

# Model API key used from new country

## Query

```kql
let known = DemoAiGateway_CL
    | where TimeGenerated between (ago(30d) .. ago(1d))
    | distinct KeyId_s, Country_s;
DemoAiGateway_CL
| where TimeGenerated > ago(1d)
| join kind=leftanti known on KeyId_s, Country_s
| project TimeGenerated, KeyId_s, Country_s, ClientIp_s
```

## Description

A leaked API key often shows up first from a new location.

## Tuning

Exclude keys used by CI runners in multiple regions.

## Response

Rotate the key and review its recent usage.
