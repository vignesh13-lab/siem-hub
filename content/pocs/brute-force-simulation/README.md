---
title: Brute force simulation
summary: Generates synthetic failed-login events to test the brute force detection.
status: testing
owner: SOC Detection Team
last_reviewed: 2026-11-20
fmo: [all]
source_type: [identity]
tactics: [credential-access]
techniques: [T1110.003]
platforms: [splunk]
related: [detections/brute-force-login]
---

## What it does

`generate_events.py` prints fake failed logins as JSON lines, from documentation IP ranges. It sends nothing over the network.

## How to run

1. `python generate_events.py > events.json`
2. Upload `events.json` to a lab Splunk index named `demo_auth`.
3. Run the brute force detection and confirm it fires for `192.0.2.10`.
