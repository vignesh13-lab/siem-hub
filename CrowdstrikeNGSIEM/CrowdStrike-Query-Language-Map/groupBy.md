# groupBy

Groups events by one or more fields and runs aggregate functions. The Splunk equivalent is `stats ... by`.

```cql
#event_simpleName=ProcessRollup2
| groupBy([ComputerName], function=count(as=processes))
```

Splunk:

```spl
index=demo_edr | stats count as processes by ComputerName
```
