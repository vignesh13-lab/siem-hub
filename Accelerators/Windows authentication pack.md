---
summary: Detections, dashboards and an SOP for Windows authentication abuse, across all three SIEMs.
status: production
owner: SOC Detection Team
last_reviewed: 2026-11-20
platforms: [splunk, sentinel, crowdstrike]
source_type: [windows, identity]
tactics: [credential-access]
related:
  - Splunk/Usecases/Brute force login attempts.md
  - Sentinel/AnalyticalRules/Brute force login attempts.md
  - CrowdstrikeNGSIEM/Queries/Brute force login attempts.md
  - Splunk/Dashboards/Authentication overview.xml
  - CrowdstrikeNGSIEM/Dashboards-Only/Failed logins overview.yaml
  - SOPs/Account compromise response.md
  - Enablers/Windows event forwarding.md
---

# Windows authentication pack

## Overview

Everything a team needs to detect and respond to Windows authentication abuse.

## Deployment

1. Onboard data with the Windows event forwarding enabler.
2. Deploy the detection for your SIEM.
3. Install the dashboard.
