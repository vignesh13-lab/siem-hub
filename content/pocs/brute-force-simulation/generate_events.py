"""Print synthetic failed-login events as JSON lines. Lab use only."""
import datetime
import json
import random

start = datetime.datetime(2026, 1, 1, 9, 0, 0)
for i in range(40):
    print(json.dumps({
        "_time": (start + datetime.timedelta(seconds=i * 10)).isoformat(),
        "action": "failure",
        "src": "192.0.2.10",
        "user": f"demo.user{random.randint(1, 8)}",
    }))
