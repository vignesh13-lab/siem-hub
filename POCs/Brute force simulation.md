---
summary: Generates synthetic failed-login events to test the brute force detection.
status: testing
owner: SOC Detection Team
last_reviewed: 2026-11-20
platforms: [splunk]
techniques: [T1110.003]
related: [Splunk/Usecases/Brute force login attempts.md]
---

# Brute force simulation

## Objective

Prove the brute force detection fires on a password spray.

## Prerequisites

A lab Splunk with an index named `demo_auth`. The script sends nothing over the network.

## Steps

1. Save and run the script: `python generate_events.py > events.json`
2. Upload `events.json` to `demo_auth`.
3. Run the detection over the last 24 hours.

```python
import datetime, json, random

start = datetime.datetime(2026, 1, 1, 9, 0, 0)
for i in range(40):
    print(json.dumps({
        "_time": (start + datetime.timedelta(seconds=i * 10)).isoformat(),
        "action": "failure",
        "src": "192.0.2.10",
        "user": f"demo.user{random.randint(1, 8)}",
    }))
```

## Expected result

One alert for source `192.0.2.10`.
