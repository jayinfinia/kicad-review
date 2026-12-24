# Claims

Only VERIFIED rows may be used as measured results. Status: PROPOSED, IMPLEMENTED, VERIFIED,
NEEDS HUMAN VALIDATION.

Environment for all runs dated 2026-12-23: Python 3.13.18, numpy 2.5.5, Linux, Intel Xeon 2.1 GHz, 4 cores.
Boards exported with KiCad 7.0.11 (development and first held-out) and 10.0.9 (fresh). The first GitLab set uses the netlists its authors committed; the second is exported with 10.0.9.

| # | Claim | Status | Code and tests | Artifact |
|---|---|---|---|---|
| 1 | Detected 198 of 238 seeded faults (83%, 95% interval 78% to 87%) on fifteen boards, unseen at the time | VERIFIED for commit `de5079b`. These boards are now tuned on. | `kicad_review/`, `eval/run_eval.py` | `benchmarks/gitlab/after_rules.json` (commit `de5079b`) |
| 2 | Structural rules alone detected 152 of 238 (64%) on the same boards | VERIFIED for commit `de5079b` | `checks.py` | `benchmarks/gitlab/after_rules-basic.json` |
| 3 | Structural rules detect 38 of 66 on the first held-out set | VERIFIED | `checks.py` | `benchmarks/reproduction/heldout_3d2fce7_rules-basic.json` |
| 4 | Full analysis detected 54 of 66 on first look | **NEEDS HUMAN VALIDATION** | Code that produced it was never committed; nearest commit gives 52 of 66 | `benchmarks/reproduction/` |
| 5 | Pull-up faults on the unseen GitLab boards: 27 of 72 before the pull-up work, 33 of 72 (46%) after | VERIFIED | `dcbias.py`, `analysis.py`, `tests/test_pullup_fixes.py` | `benchmarks/gitlab/before_rules.json`, `after_rules.json` |
| 6 | Clean-board findings on ten held-out boards: 78 to 38 | VERIFIED, but tuned on these boards. Say so. | `tests/test_noise_rules.py` | `benchmarks/reproduction/heldout_3d2fce7_rules.json`, `benchmarks/tuned_boards/improved_heldout_rules.json` |
| 7 | Clean-board findings on fresh boards: 93 to 76 with recall unchanged at 103 of 123 | VERIFIED for commit `74edcc0`, when those boards were unseen | same | `benchmarks/fresh/` |
| 8 | Analyses a 1,507-part board in 3.2 s, down from 6.5 s | VERIFIED for that board only (median of three alternating rounds, 2.6 GHz Xeon). Of 25 boards, 9 are slower than with the original code. | `sexpr.py`, `analysis.py`, `eval/bench.py` | `benchmarks/runtime/` |
| 9 | 65 of 65 on the first held-out set after fixes | VERIFIED, but a tuned score. Do not present as held-out. | same as 1 | `benchmarks/tuned_boards/` |
| 10 | 110 of 123 on the fresh boards after the pull-up work | VERIFIED, but a tuned score. Do not present as held-out. | same as 1 | `benchmarks/tuned_boards/pullup_work_fresh_rules.json` |
| 11 | Optional Claude review pass | IMPLEMENTED | `llm.py`, tested with a fake client only | none |
| 12 | 75% of the 185 clean-board findings on the GitLab boards are false alarms (138 false, 31 real, 16 unclear) | **NEEDS HUMAN VALIDATION**. AI judgments, not an independent check. | `benchmarks/clean_findings/judge.py` | `benchmarks/clean_findings/judged_findings.csv` |
| 13 | Detects 234 of 262 seeded faults (89%, 95% interval 85% to 93%) on 42 boards never used for tuning | VERIFIED. Current code. Not a gain over row 1: the previous code gets 237 on these boards. | `kicad_review/`, `eval/run_eval.py`, `benchmarks/PROTOCOL_FALSE_ALARMS.md` | `benchmarks/gitlab2/after_rules.json` (commit `097bec5`) |
| 14 | Structural rules alone detect 157 of 262 (60%) on the same boards | VERIFIED | `checks.py` | `benchmarks/gitlab2/after_rules-basic.json` |
| 15 | False-alarm work: warnings on 42 unseen boards 254 to 240 (6% fewer), faults caught 237 to 234 | VERIFIED. A small effect: report it as such. | `tests/test_false_alarms.py` | `benchmarks/gitlab2/before_rules.json`, `after_rules.json` |
| 16 | The same work on the boards it was tuned on: warnings 185 to 50, faults caught 198 of 238 both times | VERIFIED, but a tuned score. Never quote it without row 15. | same | `benchmarks/tuned_boards/false_alarm_work_gitlab_rules.json` |
| 17 | Of 49 randomly drawn warnings on unseen boards, 31 (63%) are false alarms, 13 real, 5 unclear | **NEEDS HUMAN VALIDATION**. AI judgments, small sample. | `benchmarks/warning_sample/sample.py`, `tally.py` | `benchmarks/warning_sample/verdicts.csv` |
| 18 | Open-drain rule fix: no warnings removed on 21 unread boards (120 before and after), 25 of 120 on the boards it came from | VERIFIED, a negative result. The first version wrongly removed nine and was corrected after scoring. | `tests/test_open_drain.py` | `benchmarks/open_drain/` |
| 19 | The voltage solver matches ngspice on 41 boards in two states: 3,762 voltages within 0.03 mV, the same nets floating, 1,064 sampled resistances within 0.1% | VERIFIED. Simulation against simulation with the same board model. Not a hardware measurement. | `eval/spice_check.py`, `tests/test_spice_check.py` | `benchmarks/spice/result.json` (commit `67e8dad`) |
| 20 | Pull-up faults on the 42 unseen boards: 47 of 72 with the solver, 16 of 72 with connection rules alone | VERIFIED | `dcbias.py`, `checks_physics.py` | `benchmarks/gitlab2/after_rules.json`, `after_rules-basic.json` |

## Who did what

AI agents wrote the protocols, evaluations on new boards, noise and false-alarm fixes, speed-up, tests and
documents added since 23 December 2026. The original tool's commits are under Jay's name; how much of that was written by hand is for Jay to
state. Before using these bullets, Jay should be able to do the exercises in `INTERVIEW_GUIDE.md` unaided,
and should review the clean-board findings on at least one board by hand. Say "I built this with AI agents" when asked.
Nothing here has been measured on hardware.

## Resume bullets (every number is from a VERIFIED row)

1. Built a Python tool that reviews circuit-board schematics for wiring mistakes before manufacturing; it caught 89% of 262 planted faults on 42 open-source boards it had never seen. (13)
2. Tripled detection of pull-up resistor faults over connection rules alone, from 16 to 47 of 72 on unseen boards, by solving each board's resistor network for the voltage every net rests at. (20)
3. Implemented a DC nodal-analysis solver in NumPy that models boards both as drawn and at power-on reset, exposing floating gates and resets held in the wrong state. (IMPLEMENTED, no number)
4. Committed evaluation protocols before testing, so detection was measured on boards kept apart from rule development, with 95% confidence intervals. (13)
5. Traced missed pull-up faults to unread resistor values, renamed pins in KiCad 10 and unfitted parts; the fixes raised detection of those faults from 38% to 46% on unseen boards. (5)
6. Halved analysis time on a 1,507-part board, from 6.5 s to 3.2 s, by profiling, rewriting the parser and caching repeated lookups. (8)
7. Designed a fault-injection framework with 11 fault types that mutates real KiCad netlists and records ground truth for automated scoring. (13)
8. Encoded datasheet limits for 28 part families as a JSON database, so voltage and strap violations are reported with their source. (IMPLEMENTED, no number)
9. Showed through held-out testing that a noise fix that removed 73% of warnings on tuned boards removed only 6% on new ones, and reported the smaller number. (15, 16)
10. Added a command-line exit code so design reviews can fail a CI build when an error is found. (IMPLEMENTED, no number)

11. Validated the voltage solver against the ngspice circuit simulator on 41 boards, matching all 3,762 voltages compared to within 0.03 mV. (19)

## Three bullets per role

Lead with bullet 1 everywhere: it says what the tool does and how well.

| Role | Bullets | Why these |
|---|---|---|
| Electrical engineering | 1, 2, 11 | Circuit analysis, checked against SPICE |
| Computer hardware, PCB | 1, 8, 3 | Datasheet limits and power-on behaviour |
| Hardware verification, silicon validation, hardware test | 1, 7, 11 | Fault injection and a reference model, the same ideas as in chip verification |
| Embedded systems, firmware | 1, 3, 8 | Pins before firmware runs: resets, straps, floating gates |
| General software engineering | 1, 6, 10 | A tool, a measured speed-up, use in CI |
| AI/ML, ML systems | 1, 4, 9 | Held-out testing and a fix that did not generalise. This is evaluation work: no model was trained |
| Data engineering | 1, 7, 4 | Weak fit: labelled test data generated from real files. Use only if the posting stresses data quality |

**Do not use this project for** backend, full-stack, cloud infrastructure, automotive, battery systems, robotics, quantitative
development or fintech roles as if it were that kind of work. It has no server, no cloud part and no domain work in those fields. For FPGA, ASIC and
digital design roles, lead with logicforge and add bullet 7 or 11 from here.
