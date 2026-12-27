---
summary: PowerShell starts with an encoded command, often used to hide payloads.
status: production
owner: Threat Hunting Team
last_reviewed: 2026-12-01
fmo: [all]
category: [it]
source_type: [windows, edr]
tactics: [execution, defense-evasion]
techniques: [T1059.001]
---

# Encoded PowerShell command line

## Query

```kql
DeviceProcessEvents
| where FileName =~ "powershell.exe"
| where ProcessCommandLine has_any ("-enc ", "-EncodedCommand")
| project Timestamp, DeviceName, AccountName, InitiatingProcessFileName, ProcessCommandLine
```

## Description

Attackers encode PowerShell to hide what it runs.

## Investigation

Decode the command, then check the parent process. Management agents do this too.
