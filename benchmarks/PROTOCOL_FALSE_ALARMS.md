# Protocol for the false-alarm work (second GitLab board set)

Committed before the analyser was run on any of these boards. Looked at beforehand: part and IC counts, the
number of sites the seeder finds, project names. Not looked at: any finding, any schematic.

**Why.** On the first GitLab set the analyser gave 185 warnings and errors on unmodified boards, and an AI review
called 138 of them false alarms (`clean_findings/`). The checks have now been changed using that review, so the
fifteen boards are tuning data and a score on them no longer counts. The review's verdicts have not been checked
by a person.

**Boards.** Public GitLab projects from the same kind of search as before (892 projects cloned). Candidates: the
114 projects not used before that hold a KiCad 6 or later schematic with a project file of the same name, up to
nine schematics each in path order, exported with kicad-cli 10.0.9. One project was dropped because its boards
are test fixtures for another checker. Kept: every project whose export has at least 20 parts, at least 2 ICs and
at least one pull-up site; one schematic per project, the largest whose path does not say backup, old or archive.
Copies were removed: a board sharing more than half its (reference, value) pairs with a larger one, or with a board
from an earlier set, is out (two were, both copies of the same Sangaboard). That leaves 42 boards. Pinned in
`examples/export_gitlab2.sh`.

**Seeding.** `eval/seed_bugs.py`, seed 1, 24 variants per fault type where enough sites exist: 262 variants. The
seeder now uses a frozen copy of the analyser's helpers (`eval/seed_analysis.py`, from `95b9eb0`), because the
live ones changed and would have moved the faults. It also visits supply nets in sorted order; before, which
capacitors a decoupling fault removed could differ from run to run. Both versions are scored on the same files.

**Scored once each, after the new code is committed:** `95b9eb0` (before) and the new version. If the new version
is changed after scoring, the score stays with the scored commit.

**Primary metric.** Warnings and errors on the 42 unmodified boards, before against after.
**Guard.** Overall recall. The change counts as a success only if recall does not fall by more than two
percentage points. A drop in warnings bought with missed faults will be reported as that.
**Secondary.** Recall per fault type, strict recall, and warnings per board.

**What this does not measure.** Whether each remaining or removed warning on the new boards is right. That needs
someone to judge them one by one. Fewer warnings is evidence of less noise only together with the recall guard.

**No exclusions**, same as `PROTOCOL.md`.
