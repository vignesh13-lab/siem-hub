---
title: Encoded PowerShell command line
summary: PowerShell starts with an encoded command, often used to hide payloads.
severity: high
status: testing
owner: SOC Detection Team
last_reviewed: 2026-12-01
fmo: [all]
source_type: [windows, edr]
tactics: [execution, defense-evasion]
techniques: [T1059.001]
---

## Description

Finds `powershell.exe` started with `-enc` or `-EncodedCommand`. Admin tools do this too, so check the parent process before escalating.

## Tuning and false positives

Allowlist known management agents by parent process and signer.
