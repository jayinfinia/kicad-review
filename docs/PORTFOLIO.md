# Project description

**One line.** A command-line tool that finds wiring mistakes in circuit-board schematics before the board is made, tested
on 42 open-source boards it had never seen.

**Short description.** Small schematic mistakes cost weeks: a pull-up to the wrong supply passes every connection check
and then damages a sensor. kicad-review reads a KiCad design, works out the voltage every net rests at from its
resistors, and compares that with what each chip can take. On 262 faults planted in 42 unseen boards it catches 89%,
against 60% for connection rules alone. It also gives too many false warnings, and the repository measures that too.

## What sets this apart from a beginner project

- **It calculates voltages instead of matching patterns.** A beginner's checker asks "is there a resistor here?" This one
  asks "what voltage does the pin see, and is that allowed?" The first question passes the wrong-supply fault. The
  second caught 19 of 24.
- **The solver has a second opinion.** ngspice, an independent circuit simulator, agrees on all 3,762 voltages compared.
- **The test boards were kept separate.** Scoring rules were committed before each run. When a board set was used to fix
  something, it stopped counting as a test and a new one was found.
- **Failures are in the README.** A number that could not be reproduced was withdrawn. A fix that removed 73% of warnings
  on familiar boards removed 6% on new ones, and the 6% is what gets quoted.

## Show it

```
pip install -e .
python examples/demo.py --step
```

Three parts, about two minutes: a board with six planted mistakes, the arithmetic behind one finding, and the corrected
board. `docs/img/demo.gif` is a recording, and `python examples/record_demo.py` makes it again. Be ready for the obvious question:
does zero findings mean the board is right? `BRINGUP_AND_TEST.md` shows a mistake that is still there.

## Who did what

See "Who did what" in `CLAIMS.md`. Say plainly that AI agents wrote much of the evaluation work, and be able to explain
and change any part of it.
