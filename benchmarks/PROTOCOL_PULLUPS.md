# Protocol for the pull-up work (GitLab board set)

Committed before the analyser was run on any of these boards. Looked at beforehand: part and IC counts, the
number of sites the seeder finds, project names. Not looked at: any finding, any part value.

**Why.** On the fresh set, pull-up faults scored 18/36. Those misses have now been read and used to change the
checks, so another untouched set is needed.

**Boards.** Public GitLab projects returned by topic searches (kicad, kicad-pcb, open-hardware, pcb, hardware)
and fifteen text searches on 23 December 2026, 900 projects in all. Kept: every project with a committed
KiCad S-expression netlist of at least 20 parts, at least 2 ICs and at least one pull-up site. One netlist
per project, the largest that is not in a backup or "old" folder. That gives fifteen boards from thirteen
owners. Pinned in `examples/export_gitlab.sh`.

**Seeding.** `eval/seed_bugs.py` unchanged since `3d2fce7`, seed 1, 24 variants per bug type where enough
sites exist. That gives 238 variants, 72 of them pull-up faults.

**Scored once each, after the new code is committed:** `9f4b87c` (this pull request before the pull-up work)
and the new version. If the new version is changed after scoring, the score stays with the scored commit.

**Primary metric.** Recall on the three pull-up fault types together.
**Secondary.** Overall recall, strict recall, and warnings and errors on the fifteen unmodified boards. A gain
in recall bought with many more clean-board findings will be reported as such.

**No exclusions**, same as `PROTOCOL.md`. Doubtful labels are discussed, not removed.
