# Audit of kicad-review, 23 December 2026

Starting point: commit `3d2fce7`, three commits, 17 passing tests, no CI.

## Do the published numbers reproduce?

The ten held-out boards were rebuilt at their pinned commits with KiCad 7.0.11 and reseeded with seed 1.

| Published | Regenerated | Verdict |
|---|---|---|
| Structural rules, held-out: 38/66 | 38/66 with both `37fdd48` and `3d2fce7`; every bug-type row and every clean-board count match | **Reproduced** |
| Full analysis, held-out first look: 54/66 | 52/66 with `37fdd48`, the last commit before the fixes | **Not reproducible** |
| Full analysis, held-out after fixes: 65/65 | 65/65, raw 65/66 | **Reproduced** (one small difference: 77 new findings, not 76) |
| Development splits, both modes | Identical files | **Reproduced** |

**Why 54/66 fails.** `eval/results_heldout_firstlook_rules.md` was committed together with the fixes that
followed it, so the analyser that produced it was never saved. Its clean-board counts (16 findings on
Marzipan, 12 on BitAxe) also differ from what `37fdd48` gives (7 and 7), so that analyser had already changed
since the last commit. All 128 mixes of old and new source files and seeders were tried
(`benchmarks/reproduction/file_mix_search.log`). None matches. The number may well be right, but it can't be
checked, so it should not go on a resume. Use the fresh-board result instead.

## What the fresh boards show

See `benchmarks/PROTOCOL.md` for the rules, which were committed (`f8c056e`) before scoring.

- Unseen-board recall for the tool as published: **103/123 (84%)**, against 83/123 (67%) for structural rules.
- After the noise fixes: still 103/123. Clean-board findings fell from 93 to 76.
- 18 of the 20 misses are pull-up bugs. The other two are LED resistors on CM5 Minima.
- Strict recall, where the finding must also have the right category, is 102/123.

The fresh set's misses were then read and used for the pull-up work, so it is now a tuned set.

## Pull-up work

Causes found on the fresh boards, and what was done:

| Cause | Effect | Fix |
|---|---|---|
| Values inside part names (`R_10k_0402`, `R0402_4K7_1%`) not parsed | Solver had no resistors on three of seven boards | Parse tokens with an explicit unit |
| KiCad 10 writes pin names as `~{RESET}_1` | Name rules that end in `$` silently failed | Strip the number when the library name confirms it |
| Do-not-populate parts treated as fitted | Alternative straps looked like real ones | Drop unfitted two-pin parts before analysis |
| 0R links ignored | Nets behind them looked floating | Treat as shorts |
| Any IC pin with LED in its name taken as an LED driver | Missing LED resistors not reported | Require an actual driver part |

Seven of the 13 fresh variants still missed edit a part that is not fitted, so nothing on the assembled board changes.
They are still counted as misses.

Result on the unseen GitLab set (`benchmarks/PROTOCOL_PULLUPS.md`, committed as `80ef48c`; code scored at `de5079b`):
pull-up faults 27/72 to 33/72, all faults 189/238 to 198/238, clean-board findings 197 to 185. The gain is
real but small, and pull-up faults remain the weak spot. The GitLab set is now spent too.

## False-alarm work

The 185 clean-board findings on the first GitLab set were judged one by one (`benchmarks/clean_findings/`, AI verdicts),
and the causes fixed in general form where one existed. Each fix has a test next to the defect that must stay.

Result on 42 unseen boards (`benchmarks/PROTOCOL_FALSE_ALARMS.md`, committed with the code as `097bec5`, before
scoring): **254 to 240 findings, recall 237/262 to 234/262.** On the tuned boards the same change gave 185 to 50. The
fixes mostly removed the noise of particular boards. That is a mostly negative result: judging fifteen boards did
not show what makes noise on the next 42.

- The three lost faults sit on parts marked do-not-fit. They count as misses.
- Two real mistakes were caught by re-running the tuned sets before scoring: unnamed pins (`~`) were taken for mains
  inputs, and dropping the active-low reading of differential nets lost four faults on grounded pairs. A new check
  for grounded differential legs covers those four.
- The seeder shared helper code with the analyser, so changing the analyser moved the planted faults. It now uses a
  frozen copy (`eval/seed_analysis.py`). It also depended on Python's set order: which capacitors some
  decoupling faults removed varied from run to run. Regenerating an older set may therefore swap a few
  decoupling variants for equivalent ones.
- The second GitLab set has been scored, and the lost faults and the count per rule have been read. Its findings
  have not. If they are judged and used, it becomes a tuned set too.

## Weak points in the evaluation

- **Seeded bugs are not real bugs.** They are one-step edits of the author's choosing, and the seeder
  uses a copy of the rules' helper code (`analysis.py`). A net the helpers misread is invisible to both.
- **Matching is lenient.** A finding counts if it names an affected part or net.
- **Some labels are doubtful.** One held-out variant was already excluded. Among the fresh misses, the
  DisplayPort AUX and op-amp bias variants look doubtful too. None was removed.
- **Few boards.** Seven fresh and 57 GitLab boards. Many GitLab boards are hobby projects.
- **The LLM pass has never been evaluated.** No claim should mention it as a result.
- **Netlist only.** Placement, routing and PCB geometry are not checked. Checked against ngspice since 24 December
  (`eval/spice_check.py`), but only the arithmetic. No hardware.

## Changes on this branch

1. Fresh board set, protocol, strict recall, Wilson intervals, parallel evaluation.
2. Faster parser and cached lookups, with findings verified identical on every board and 131 variants.
3. Noise fixes, each with a test that pairs the false alarm with the real defect that must still be caught:
   test points no longer count as drivers or connectors, GPIO pins are not reported as victims of their own
   net, quad-SPI data lines, differential pairs, I2S versus I2C, LED sinks, SD buses, named USB rails,
   stacked core supplies, TVS arrays, mistyped gate drivers, unused connector contacts.
4. Pull-up fixes described above, with `tests/test_pullup_fixes.py`.
5. False-alarm fixes described above, with `tests/test_false_alarms.py`.
6. `CLAIMS.md`, `INTERVIEW_GUIDE.md`, this audit, and a GitHub Actions test run.
