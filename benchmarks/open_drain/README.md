# The open-drain rule fix did not help on unread boards

Protocol: `../PROTOCOL_OPEN_DRAIN.md`. The rule now asks for a pull-up only when something reads the output's voltage and no
coil or supply path already pulls it up.

| | Before (`097bec5`) | Scored version (`d5128c4`) | Corrected (`2d34fff`) |
|---|---|---|---|
| Open-drain warnings, 21 unread boards | 14 | 5 | 14 |
| All warnings there | 120 | 111 | 120 |
| All warnings, 21 boards used for the fix | 120 | 95 | 95 |
| Seeded faults caught, all 42 boards | 234/262 | 234/262 | 234/262 |

**The scored version failed the check on removals.** All nine warnings it removed on unread boards were warranted: status outputs
of three battery chargers wired to a processor with no pull-up on the board (they work only if the firmware turns on
the processor's own pull-ups). The rule recognised chips by reference prefix, and this board calls its processor STM1.
The seeded faults did not show the mistake, so the recall guard alone would have passed it.

**The corrected version removes nothing on those 21 boards.** It was changed after scoring, so its column is not a clean
score. The fix is worth keeping for motor outputs and switching regulators, which exist on 4 of the 21 boards it came
from, but on a new board expect little or no change.

One of the 21 boards (eps_pcb) has now been partly read. `result.json` lists what the scored version removed.
