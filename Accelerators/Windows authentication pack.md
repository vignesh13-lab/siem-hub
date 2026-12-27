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

Deploy the enabler first, then the detections for your SIEM, then the dashboard.
