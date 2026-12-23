# Claims

Only VERIFIED rows may be used as measured results. Status: PROPOSED, IMPLEMENTED, VERIFIED,
NEEDS HUMAN VALIDATION.

Environment for all runs dated 2026-12-23: Python 3.13.18, numpy 2.5.5, Linux, Intel Xeon 2.1 GHz, 4 cores.
Boards exported with KiCad 7.0.11 (development and first held-out) and 10.0.9 (fresh). The GitLab boards use the netlists their authors committed.

| # | Claim | Status | Code and tests | Artifact |
|---|---|---|---|---|
| 1 | Detects 198 of 238 seeded faults (83%, 95% interval 78% to 87%) on fifteen boards never used for tuning | VERIFIED | `kicad_review/`, `eval/run_eval.py` | `benchmarks/gitlab/after_rules.json` (commit `de5079b`) |
| 2 | Structural rules alone detect 152 of 238 (64%) on the same boards | VERIFIED | `checks.py` | `benchmarks/gitlab/after_rules-basic.json` |
| 3 | Structural rules detect 38 of 66 on the first held-out set | VERIFIED | `checks.py` | `benchmarks/reproduction/heldout_3d2fce7_rules-basic.json` |
| 4 | Full analysis detected 54 of 66 on first look | **NEEDS HUMAN VALIDATION** | Code that produced it was never committed; nearest commit gives 52 of 66 | `benchmarks/reproduction/` |
| 5 | Pull-up faults on the unseen GitLab boards: 27 of 72 before the pull-up work, 33 of 72 (46%) after | VERIFIED | `dcbias.py`, `analysis.py`, `tests/test_pullup_fixes.py` | `benchmarks/gitlab/before_rules.json`, `after_rules.json` |
| 6 | Clean-board findings on ten held-out boards: 78 to 38 | VERIFIED, but tuned on these boards. Say so. | `tests/test_noise_rules.py` | `benchmarks/reproduction/heldout_3d2fce7_rules.json`, `benchmarks/tuned_boards/improved_heldout_rules.json` |
| 7 | Clean-board findings on fresh boards: 93 to 76 with recall unchanged at 103 of 123 | VERIFIED for commit `74edcc0`, when those boards were unseen | same | `benchmarks/fresh/` |
| 8 | Analyses a 1,507-part board in 3.6 s, down from 7.1 s | VERIFIED | `sexpr.py`, `analysis.py`, `eval/bench.py` | `benchmarks/runtime_before.json`, `runtime_after.json` |
| 9 | 65 of 65 on the first held-out set after fixes | VERIFIED, but a tuned score. Do not present as held-out. | same as 1 | `benchmarks/tuned_boards/` |
| 10 | 110 of 123 on the fresh boards after the pull-up work | VERIFIED, but a tuned score. Do not present as held-out. | same as 1 | `benchmarks/tuned_boards/pullup_work_fresh_rules.json` |
| 11 | Optional Claude review pass | IMPLEMENTED | `llm.py`, tested with a fake client only | none |
| 12 | 75% of the 185 clean-board findings on the GitLab boards are false alarms (138 false, 31 real, 16 unclear) | **NEEDS HUMAN VALIDATION**. AI judgments, not an independent check. | `benchmarks/clean_findings/judge.py` | `benchmarks/clean_findings/judged_findings.csv` |

## Who did what

AI agents wrote the protocol, fresh-board evaluation, noise fixes, speed-up, tests and documents on this
branch. The original tool's commits are under Jay's name; how much of that was written by hand is for Jay to
state. Before using these bullets, Jay should be able to do the exercises in `INTERVIEW_GUIDE.md` unaided,
and should review the clean-board findings on at least one board by hand.

## Resume bullets (every number is from a VERIFIED row)

1. Built a Python tool that reviews circuit-board schematics for wiring mistakes before manufacturing; it caught 83% of 238 planted faults on fifteen open-source boards it had never seen. (1)
2. Raised fault detection from 64% to 83% over connectivity rules alone by solving each board's resistor network for the idle voltage of every net. (1, 2)
3. Implemented a DC nodal-analysis solver in NumPy that models boards both as drawn and at power-on reset, exposing floating gates and resets held in the wrong state. (IMPLEMENTED, no number)
4. Committed evaluation protocols before testing, so detection was measured on boards kept apart from rule development, with 95% confidence intervals. (1)
5. Traced missed pull-up faults to unread resistor values, renamed pins in KiCad 10 and unfitted parts; the fixes raised detection of those faults from 38% to 46% on unseen boards. (5)
6. Halved analysis time on a 1,507-part board, from 7.1 s to 3.6 s, by profiling and replacing the parser and repeated lookups. (8)
7. Designed a fault-injection framework with 11 fault types that mutates real KiCad netlists and records ground truth for automated scoring. (1)
8. Encoded datasheet limits for sixteen part families as a JSON database, so voltage and strap violations are reported with their source. (IMPLEMENTED, no number)
9. Showed through held-out testing that pull-up detection fell from 100% on tuned boards to under 50% on new ones, and documented the causes. (5, 9)
10. Added a command-line exit code so design reviews can fail a CI build when an error is found. (IMPLEMENTED, no number)

| Role | Bullets |
|---|---|
| Hardware, PCB, electrical | 1, 3, 8 |
| Hardware test, validation, design verification | 1, 7, 5 |
| Software, tools | 1, 6, 10 |
| Data, ML evaluation | 1, 4, 9 |
