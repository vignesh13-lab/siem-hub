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

Prints fake failed logins as JSON lines from a documentation IP range. It sends nothing over the network.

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

Upload the output to a lab index named `demo_auth` and run the detection.
