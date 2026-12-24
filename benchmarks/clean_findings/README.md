# Are the clean-board findings real?

The analyser reports 185 warnings and errors on the fifteen unmodified GitLab boards (code at `de5079b`; the later
speed fix does not change them). This folder records a verdict on each one.

**Status: NEEDS HUMAN VALIDATION.** Claude wrote every verdict, and Claude also wrote much of the analyser, so this is
not an independent check. Do not quote these numbers on a resume until a person has checked at least a random sample.

- `verdicts.csv`: the verdicts, with reason, evidence type and source link.
- `judge.py`: re-runs the analyser, attaches a verdict to each finding and stops if any finding lacks one.
- `judged_findings.csv` and `summary.md`: its output.

## How a finding was judged

- **Real**: the circuit as drawn breaks a datasheet limit, leaves out something required, or goes against the maker's
  guidance, and the finding points at it. Low-impact problems count and are labelled as such.
- **False alarm**: the circuit is fine as drawn, or the tool misread a part, pin or net.
- **Unclear**: it depends on firmware, on an off-board connection, or on a datasheet that was missing or silent.

Datasheet text was read through a page-reading tool that summarises, so check the wording at the source before
relying on it. Verdicts marked `reasoning` have no source.

## Result

See `summary.md`. 138 of 185 findings (75%) are false alarms, 31 are real and 16 are unclear. The 31 real findings
describe 10 distinct problems on 4 of the 15 boards, because one problem often triggers several rules.

The findings come from only fifteen boards and one of them supplies 74, so no confidence interval is given.

## What causes the false alarms

- 20: a connector pin called `PWR_RET` (power return) is read as a supply pin.
- 12: a 3.3 V part is assumed to have 3.3 V pins, although its datasheet allows 5.5 V or 65 V.
- Many of the rest: module symbols that type every pin as an input, pins with pull-ups inside the chip, and
  parts whose job the tool guessed from the reference letter or the pin name.

The rules were later changed because of this review (`../PROTOCOL_FALSE_ALARMS.md`), and 128 of the 138 false alarms no
longer appear. These boards are therefore tuning data. The verdicts belong to the analyser at `95b9eb0`, and
`judge.py` has to be pointed at a checkout of it:

```
git worktree add /tmp/old 95b9eb0
python benchmarks/clean_findings/judge.py /tmp/old
```
