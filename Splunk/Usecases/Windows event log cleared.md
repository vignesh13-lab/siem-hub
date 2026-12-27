# Windows event log cleared

Alerts when the Security event log is cleared on a Windows host.

```
index=demo_windows EventCode=1102
| table _time, host, user
```
