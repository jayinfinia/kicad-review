# Claims

Only VERIFIED rows may be used as measured results. Status: PROPOSED, IMPLEMENTED, VERIFIED,
NEEDS HUMAN VALIDATION.

Environment for all runs dated 2026-12-23: Python 3.13.18, numpy 2.5.5, Linux, Intel Xeon 2.1 GHz, 4 cores.
Boards exported with KiCad 7.0.11 (development and first held-out) and 10.0.9 (fresh).

| # | Claim | Status | Code and tests | Artifact |
|---|---|---|---|---|
| 1 | Detects 103 of 123 seeded faults (84%, 95% interval 76% to 89%) on seven boards never used for tuning | VERIFIED | `kicad_review/`, `eval/run_eval.py` | `benchmarks/fresh/frozen_rules.json`, `improved_rules.json` |
| 2 | Structural rules alone detect 83 of 123 (67%) on the same boards | VERIFIED | `checks.py` | `benchmarks/fresh/frozen_rules-basic.json` |
| 3 | Structural rules detect 38 of 66 on the first held-out set | VERIFIED | `checks.py` | `benchmarks/reproduction/heldout_3d2fce7_rules-basic.json` |
| 4 | Full analysis detected 54 of 66 on first look | **NEEDS HUMAN VALIDATION** | Code that produced it was never committed; nearest commit gives 52 of 66 | `benchmarks/reproduction/` |
| 5 | Warnings and errors on unmodified fresh boards fell from 93 to 76 with no loss of recall | VERIFIED | `tests/test_noise_rules.py` | `benchmarks/fresh/` |
| 6 | Same, on the ten tuned held-out boards: 78 to 38 | VERIFIED, but tuned on these boards. Say so. | same | `benchmarks/reproduction/heldout_3d2fce7_rules.json`, `benchmarks/tuned_boards/` |
| 7 | Pull-up faults: 18 of 36 (50%) on fresh boards | VERIFIED (negative result) | `checks_physics.py`, `dcbias.py` | `benchmarks/fresh/improved_rules.json` |
| 8 | Analyses a 1,507-part board in 2.5 s, down from 6.2 s | VERIFIED | `sexpr.py`, `analysis.py`, `eval/bench.py` | `benchmarks/runtime_before.json`, `runtime_after.json` |
| 9 | 65 of 65 on the first held-out set after fixes | VERIFIED, but a tuned score. Do not present as held-out. | same as 1 | `benchmarks/tuned_boards/improved_heldout_rules.json` |
| 10 | Optional Claude review pass | IMPLEMENTED | `llm.py`, tested with a fake client only | none |
| 11 | A true false-positive rate | PROPOSED | needs each clean-board finding checked against datasheets | none |

## Who did what

AI agents wrote the protocol, fresh-board evaluation, noise fixes, speed-up, tests and documents on this
branch. The original tool's commits are under Jay's name; how much of that was written by hand is for Jay to
state. Before using these bullets, Jay should be able to do the exercises in `INTERVIEW_GUIDE.md` unaided,
and should review the clean-board findings on at least one board by hand.

## Resume bullets (every number is from a VERIFIED row)

1. Built a Python tool that reviews circuit-board schematics for wiring mistakes before manufacturing; it caught 84% of 123 planted faults on seven open-source boards it had never seen. (1)
2. Raised fault detection from 67% to 84% over connectivity rules alone by solving each board's resistor network for the idle voltage of every net. (1, 2)
3. Implemented a DC nodal-analysis solver in NumPy that models boards both as drawn and at power-on reset, exposing floating gates and resets held in the wrong state. (IMPLEMENTED, no number)
4. Wrote and committed an evaluation protocol before testing, so detection was measured on boards kept apart from rule development, with 95% confidence intervals. (1)
5. Cut warnings on unmodified, unseen boards from 93 to 76 with no loss in fault detection, pairing each fix with a test for the real defect it must still catch. (5)
6. Reduced analysis time on a 1,507-part board from 6.2 s to 2.5 s by profiling and replacing the parser and repeated lookups, with identical findings. (8)
7. Designed a fault-injection framework with 11 fault types that mutates real KiCad netlists and records ground truth for automated scoring. (1)
8. Encoded datasheet limits for about sixteen part families as a JSON database, so voltage and strap violations are reported with their source. (IMPLEMENTED, no number)
9. Found through held-out testing that pull-up fault detection dropped from 100% on tuned boards to 50% on new ones, and documented the gap. (7, 9)
10. Added a command-line exit code so design reviews can fail a CI build when an error is found. (IMPLEMENTED, no number)

| Role | Bullets |
|---|---|
| Hardware, PCB, electrical | 1, 3, 8 |
| Hardware test, validation, design verification | 1, 7, 5 |
| Software, tools | 1, 6, 10 |
| Data, ML evaluation | 1, 4, 9 |
