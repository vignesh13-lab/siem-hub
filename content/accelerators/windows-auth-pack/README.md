---
title: Windows authentication pack
summary: Bundle of detections, a dashboard and an SOP for Windows authentication abuse.
status: production
owner: SOC Detection Team
last_reviewed: 2026-11-20
fmo: [all]
source_type: [windows, identity]
tactics: [credential-access, persistence, privilege-escalation]
platforms: [splunk, sentinel, crowdstrike]
related: [detections/brute-force-login, detections/new-admin-account, assets/auth-dashboard, sops/account-compromise]
---

## What's in the pack

Everything under **Related** below. Deploy the detections first, then the dashboard.

## Prerequisites

Windows security events must be onboarded. See the Windows event forwarding enabler.
