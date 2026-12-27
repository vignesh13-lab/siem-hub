---
summary: A Modbus write command comes from a host not on the engineering workstation list.
severity: high
status: testing
owner: OT Detection Team
last_reviewed: 2026-12-05
fmo: [all]
source_type: [ot, firewall]
tactics: [impact]
techniques: [T0836]
---

# Modbus write from unapproved host

## Query

```spl
index=demo_ot sourcetype=demo:ot:modbus function_code IN (5, 6, 15, 16)
| lookup demo_engineering_workstations src OUTPUT approved
| where isnull(approved)
| stats count by src, dest, function_code
```

## Description

Modbus write function codes change values on a controller. Only engineering workstations should send them.

## Tuning

Keep the engineering workstation lookup current after every change window.

## Response

Contact the plant OT engineer before any containment. Never block OT traffic without approval.
