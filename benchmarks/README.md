# Benchmarks

What each benchmark measures, how to run it again, and what it can't tell you. `CLAIMS.md` says which figures may
be quoted.

| Benchmark | Baseline | Measured code | Raw results | Protocol |
|---|---|---|---|---|
| Fault detection, 42 unseen boards | Connection rules only: 157/262 | 234/262 at `097bec5` | `gitlab2/after_rules*.json` | `PROTOCOL_FALSE_ALARMS.md` |
| Warnings on the same boards, no fault planted | 254 at `95b9eb0` | 240 at `097bec5` | `gitlab2/` | same |
| Open-drain rule, 21 unread boards | 120 warnings | 120 at `2d34fff`, corrected after scoring | `open_drain/` | `PROTOCOL_OPEN_DRAIN.md` |
| Share of warnings that are false | none | 31 of 49 sampled, AI verdicts | `warning_sample/` | its `README.md` |
| Solver against ngspice, 41 boards | ngspice 42 | 0 disagreements at `67e8dad` | `spice/result.json` | `eval/spice_check.py` docstring |
| Analysis time, 25 boards | Original code `3d2fce7` | `0b07dfa` | `runtime/` | below |

Older sets that are now used for tuning: `reproduction/`, `fresh/`, `gitlab/`, `tuned_boards/`.

## Exact definitions

- **Detected**: the analyser gives a warning or error on the damaged board that it did not give on the clean one, and
  that finding names an affected part or net, or a net one resistor away. *Strict* detection also requires the right
  category: 224/262 on the unseen boards.
- **Warning count**: warnings and errors on boards with no planted fault. An upper bound on false alarms, because
  some are real defects.
- **Agreement with ngspice**: every net's voltage within 1 mV, every sampled source resistance within 0.1%, and the
  same nets floating.
- **Analysis time**: parsing plus all checks for a netlist already on disk. KiCad's export and Python start-up are not
  included.

## Commands

Board sets are rebuilt from public projects by the scripts in `examples/` (see Setup in the main README). They are not
committed, because each has its own license.

```
python eval/seed_bugs.py examples/gitlab2_netlists/*.net -o eval/variants_gitlab2 --seed 1 --per-type 24
python eval/run_eval.py --variants eval/variants_gitlab2 --mode rules -o out.json        # 234/262
python eval/run_eval.py --variants eval/variants_gitlab2 --mode rules-basic -o base.json # 157/262
python eval/spice_check.py examples/demo_board.net examples/netlists/*.net examples/heldout_netlists/*.net \
    examples/fresh_netlists/*.net examples/gitlab_netlists/*.net -o spice.json
python eval/bench.py examples/netlists/*.net examples/heldout_netlists/*.net examples/fresh_netlists/*.net -o time.json
python benchmarks/charts.py                                                               # redraws docs/img
```

Detection and the solver comparison are deterministic, so one run is enough. Timing uses five trials per board after a
warm-up, and three rounds that alternate the old and new code.

## Environment

Python 3.13.18, numpy 2.5.5, Linux, 4 cores. Boards exported with KiCad 7.0.11 or 10.0.9 (each protocol says which).
The timing files record their own processor, versions and commit.

## Analysis time in detail

Cloud machine, Intel Xeon 2.6 GHz, median of three rounds:

| Board | Parts | Original | Now |
|---|---|---|---|
| VME WREN | 1,507 | 6.5 s | 3.2 s |
| VME WREN, checks only | 1,507 | 4.4 s | 0.6 s |
| Jetson AGX Thor baseboard | 1,123 | 0.8 s | 0.9 s |
| HackRF One | 418 | 0.18 s | 0.28 s |

**Only the largest board is clearly faster.** 16 of 25 improve and 9 get slower, because the current code solves more
resistors and runs more checks than the original did. The machine is shared and noisy: the same code on the Jetson
board took from 0.8 s to 1.3 s. `runtime/first_run_*.json` is an earlier single run on another processor (7.1 s to 3.6 s).
Later fixes then tripled the checking time without anyone noticing, until this benchmark was run again. Caching how
parts are classified won it back. Findings were compared before and after that change on 901 netlists and are identical.

## Limits that apply to all of these

- Planted faults are one-step edits. Real mistakes are messier.
- Several faults share a board, so the true uncertainty is wider than the intervals.
- Most unseen boards are hobby or research projects from GitLab.
- Agreement with ngspice shows that the arithmetic is right. Both sides use the same simplified model of the board.
- Nothing here was measured on hardware.
