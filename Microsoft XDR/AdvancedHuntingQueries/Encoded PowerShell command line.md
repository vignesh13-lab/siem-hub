---
summary: PowerShell starts with an encoded command, often used to hide payloads.
status: production
owner: Threat Hunting Team
last_reviewed: 2026-12-01
fmo: [all]
source_type: [windows, edr]
tactics: [execution, defense-evasion]
techniques: [T1059.001]
---

# Encoded PowerShell command line

```kql
DeviceProcessEvents
| where FileName =~ "powershell.exe"
| where ProcessCommandLine has_any ("-enc ", "-EncodedCommand")
| project Timestamp, DeviceName, AccountName, InitiatingProcessFileName, ProcessCommandLine
```

Check the parent process before escalating; management agents do this too.
