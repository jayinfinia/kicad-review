# Protocol for the open-drain rule fix

Committed before the changed analyser was run on the unread boards.

**Why.** In a random sample of warnings (`warning_sample/`) the rule `open-drain-no-pullup` was the most common cause of
false alarms that repeats across boards. It fired on outputs whose voltage nobody reads, or that a coil already pulls up.

**Boards.** The 21 boards listed as unread in `warning_sample/boards.txt`. Known beforehand: their total number of warnings,
the count per rule over all 42 boards, and their seeded-fault scores. Not looked at: any finding. The other 21 boards
and all earlier sets are used to develop the fix.

**Compared:** `097bec5` (before) and the commit with the fix (after), each scored once.

**Primary metric.** Number of `open-drain-no-pullup` warnings on the 21 boards, and the total of all warnings.
**Check on the removals.** Every warning the fix removes there is then read and judged. A removal of a real problem
is reported as a loss.
**Guard.** Seeded faults caught on all 42 boards (234 of 262 before) must not fall. The 262 have been scored before,
so this is a regression check, not a fresh recall figure.
