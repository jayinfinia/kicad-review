# Evaluation protocol for the fresh held-out set

Written and committed before the analyser was run on any of these boards. The only thing looked at
beforehand was the part, IC and net count of each exported netlist, to confirm that the export worked.

**Why a new set.** The first held-out set (ten boards) was scored once and then used to fix the rules, so
its 65/65 is a tuned figure. A clean number needs boards the rules have never seen.

**Boards.** Every demo project in KiCad commit `3cc3d4a` (branch 10.0) that is a real board with at least
two ICs, and that was not in the development set or the first held-out set and is not in the older demo
collection the development set came from. That gives seven: CM5 Minima, Jetson AGX Thor baseboard,
multichannel mixer, One Air Max, RoyalBlue54L Feather, Tiny Tapeout demo board, and VME WREN.
Simulation-only demos are left out. Exported with KiCad 10.0.9 by `examples/export_fresh.sh`.

**Seeding.** `eval/seed_bugs.py` as of commit `3d2fce7`, unchanged. Seed 1, 12 variants per bug type
(fewer where a bug type has fewer sites). Sites are sampled round-robin across boards.

**Two analysers, in this order.**
1. *Frozen*: `kicad_review/` at commit `3d2fce7`. This is the honest unseen-board score for the tool as it
   was before this work.
2. *Improved*: the analyser after any changes made on this branch. Changes may be motivated only by the
   development set and the first held-out set. The per-variant rows and clean-board findings from step 1
   stay unread until step 2 has been scored. Only the totals of step 1 may be read earlier.

**Metrics.**
- *Recall*: share of seeded variants where a new warning or error names an affected part or net
  (`hits()` in `eval/run_eval.py`). This is the metric behind the 38/66 and 54/66 figures.
- *Strict recall*: the same, and the finding's category must equal the seeded bug's category.
- *Clean-board findings*: warnings and errors on the unmodified boards, total and per IC. These are an
  upper bound on false positives, because some may be real issues.
- 95% intervals are Wilson intervals over variants. Variants on one board are not independent, so the
  true uncertainty is wider.

**No exclusions.** All variants count, including any the seeder got wrong. If a hand review later finds
variants that are not defects, that is reported next to the raw score and does not replace it.
