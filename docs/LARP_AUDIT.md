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

The fresh set's misses have now been read, so it can't give another clean number for future changes.

## Weak points in the evaluation

- **Seeded bugs are not real bugs.** They are one-step edits of the author's choosing, and the rules and the
  seeder share helper code (`analysis.py`). A net the helpers misread is invisible to both.
- **Matching is lenient.** A finding counts if it names an affected part or net.
- **Some labels are doubtful.** One held-out variant was already excluded. Among the fresh misses, the
  DisplayPort AUX and op-amp bias variants look doubtful too. None was removed.
- **Few boards.** Seven boards, with the Jetson board supplying many of the pull-up variants.
- **The LLM pass has never been evaluated.** No claim should mention it as a result.
- **Netlist only.** Placement, routing and PCB geometry are not checked. No SPICE simulation, no hardware.

## Changes on this branch

1. Fresh board set, protocol, strict recall, Wilson intervals, parallel evaluation.
2. Faster parser and cached lookups, with findings verified identical on every board and 131 variants.
3. Noise fixes, each with a test that pairs the false alarm with the real defect that must still be caught:
   test points no longer count as drivers or connectors, GPIO pins are not reported as victims of their own
   net, quad-SPI data lines, differential pairs, I2S versus I2C, LED sinks, SD buses, named USB rails,
   stacked core supplies, TVS arrays, mistyped gate drivers, unused connector contacts.
4. `CLAIMS.md`, `INTERVIEW_GUIDE.md`, this audit, and a GitHub Actions test run.
