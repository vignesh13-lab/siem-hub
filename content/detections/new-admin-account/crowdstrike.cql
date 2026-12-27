#event_simpleName=UserAccountAddedToGroup
| table([@timestamp, ComputerName, UserName, GroupRid])
