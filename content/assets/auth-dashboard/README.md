---
title: Authentication overview dashboard
summary: Splunk dashboard and allowlist lookup for authentication monitoring.
status: production
owner: SOC Engineering
last_reviewed: 2026-11-02
fmo: [all]
source_type: [windows, identity]
platforms: [splunk]
related: [detections/brute-force-login]
---

## Files

- `auth_overview.xml`: Simple XML dashboard with failed logins by source and user.
- `scanner_allowlist.csv`: lookup of scanner IPs to exclude from auth detections.

## Install

Upload the dashboard in **Dashboards > Create > Source**, and the lookup in **Settings > Lookups**.
