---
summary: Groups events by fields and runs aggregate functions.
status: production
owner: SOC Engineering
last_reviewed: 2026-12-01
---

# groupBy

## Syntax

```cql
groupBy([field1, field2], function=[count(as=total)])
```

## Example

```cql
#event_simpleName=ProcessRollup2
| groupBy([ComputerName], function=count(as=processes))
```

## Equivalent in other SIEMs

Splunk: `stats count by ComputerName`. KQL: `summarize count() by ComputerName`.
