#event_simpleName=ProcessRollup2 FileName=/powershell\.exe/i
| CommandLine=/-(enc|encodedcommand)\s/i
| table([@timestamp, ComputerName, UserName, ParentBaseFileName, CommandLine])
