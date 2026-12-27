---
summary: Collect Windows security events with the right audit policy.
status: production
owner: SOC Engineering
last_reviewed: 2026-09-15
platforms: [splunk, sentinel]
source_type: [windows]
---

# Windows event forwarding

Enable success and failure auditing for **Logon**, **Security Group Management** and **Process Creation**, with command line logging.

Splunk universal forwarder `inputs.conf`:

```ini
[WinEventLog://Security]
disabled = 0
index = demo_windows
```
