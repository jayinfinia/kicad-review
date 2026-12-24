# What are the remaining warnings on the new boards?

A random sample from the 240 warnings and errors on the 42 boards of the second GitLab set (code `097bec5`).

**Status: NEEDS HUMAN VALIDATION.** Claude wrote every verdict and also much of the analyser, so this is not an
independent check. Verdict rules are those of `../clean_findings/README.md`.

**How it was drawn** (`sample.py`, committed before any finding on these boards was read). Half of the 42 boards were
picked at random and opened. At most three findings were drawn from each, so no single board dominates: 49 findings
from the 17 opened boards that have any, standing for 120. The other 21 boards (`boards.txt`) stay unread, so a later
fix can be scored on their warnings. Their fault-detection scores have been seen, but not their findings.

**Result** (`summary.md`): 31 of 49 are false alarms (63%; 68% after weighting by board), 13 are real (11 distinct
problems on 8 boards) and 5 are unclear. The sample is small and findings on one board are related, so read these as
rough shares.

**What repeats across boards**

- *Open-drain outputs that need no pull-up* (8 findings, 4 boards): regulator switch pins with an inductor, driver
  outputs to a motor plug, unused outputs. 41 of the 240 warnings come from this rule, so it is the first one to fix.
- *Bias inside the chip* (4 findings, 3 boards) and *supplies the chip makes itself* (3 findings, 2 boards): these need
  datasheet facts. A supply pin with only a capacitor on it could be recognised without one.
- The other causes appear on one to three boards each.

`verdicts.csv` holds every verdict with its reason and source; `tally.py` rebuilds the summary. Datasheet text was
read through a tool that summarises, so check the wording at the source before relying on it.
