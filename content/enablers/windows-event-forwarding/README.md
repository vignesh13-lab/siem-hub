---
title: Windows event forwarding setup
summary: Collect Windows security events into the SIEM with the right audit policy.
status: production
owner: SOC Engineering
last_reviewed: 2026-09-15
fmo: [all]
source_type: [windows]
platforms: [splunk, sentinel]
---

## Audit policy

Enable success and failure auditing for **Logon**, **Security Group Management** and **Process Creation**, with command line logging.

## Splunk

Deploy `inputs.conf` to the universal forwarder.

## Sentinel

Use the Windows Security Events connector through the Azure Monitor Agent, with the **Common** event set.
