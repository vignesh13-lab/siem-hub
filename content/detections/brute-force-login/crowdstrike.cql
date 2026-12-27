#event_simpleName=UserLogonFailed2
| groupBy([RemoteAddressIP4], function=[count(as=failures), count(UserName, distinct=true, as=users)])
| failures > 20
| users > 3
