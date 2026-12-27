---
summary: Collect Windows security events with the right audit policy.
status: production
owner: SOC Engineering
last_reviewed: 2026-09-15
platforms: [splunk, sentinel]
source_type: [windows]
---

# Windows event forwarding

## Overview

Onboards Windows Security events, which the authentication detections need.

## Steps

1. Enable success and failure auditing for **Logon**, **Security Group Management** and **Process Creation**, with command line logging.
2. Deploy this `inputs.conf` to the Splunk universal forwarder:

```ini
[WinEventLog://Security]
disabled = 0
index = demo_windows
```

## Validation

Search `index=demo_windows EventCode=4625` and confirm events from the last hour.
