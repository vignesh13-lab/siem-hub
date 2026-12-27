#event_simpleName=ProcessRollup2
| groupBy([ParentBaseFileName, FileName], function=count(as=executions))
| executions < 3
| sort(executions, order=asc, limit=200)
