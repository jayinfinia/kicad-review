# Interview guide

This is for building understanding, not for memorizing. For each section: write down your prediction, run
the command, then explain any difference out loud. If you can't, that is the part to study.

## The project in three lengths

**Plain English.** Circuit boards often fail because of small wiring mistakes: a chip with no power, a reset
line stuck low. This tool reads the schematic and flags them before the board is made.

**30 seconds: cover these points in your own words.** The problem. Why connection rules alone miss things.
What the voltage solver adds: 16 to 47 of 72 pull-up faults.
60% to 89% overall on unseen boards, and why the solver does not explain all of that gap. What it is still bad at.

**90 seconds: add these.** How faults are planted. Why there is a fresh board set. Why 100% was not a number
you could quote. What the clean-board count says.

## Five-minute walkthrough: follow one net

1. `netlist.load` parses KiCad's S-expression export into components, pins and nets.
2. `checks.py` looks at connections only: what is on this net, and is anything missing?
3. `dcbias.solve` turns resistors into conductances and solves `G v = i` per island of connected nets.
   Supplies are fixed voltages. A net with no resistive path to a supply is floating.
4. It solves twice: as drawn, and at power-on with jumpers open and MCU pins high impedance.
5. `checks_physics.py` compares each pin's voltage with what that pin needs, using `parts.json` for limits.
6. `report.py` prints it. `--fail-on error` sets the exit code.

If something fails: malformed input raises `ValueError`, a missing `kicad-cli` gives a clear error, and a
part not in the database falls back to limits inferred from its supply pins.

Diagrams, how the parts communicate and what happens on failure: `docs/ARCHITECTURE.md`. Draw the first diagram from memory,
then compare.

## Decisions and alternatives

| Decision | Alternative | Cost of the choice |
|---|---|---|
| Netlist from KiCad | Parse schematic drawings | Needs KiCad installed; loses placement |
| Linear DC solve | SPICE | No transistors or time behaviour, but needs no device models |
| Dense matrix per island | Sparse solver | Fine because rails split boards into small islands |
| Hand-written rules | Learned classifier | No labelled data exists; rules can explain themselves |
| Seeded faults | Real bug reports | Ground truth is exact, realism is not |

## Predict, then check

1. A 10k pull-up to 3.3 V and a 1k to ground share a net. Predict the voltage and the Thevenin resistance.
   Check: `pytest tests/test_review.py -k divider`, then read the test.
2. Remove `R1` and its two net entries (`R1.1`, `R1.2`) in `examples/make_demo_board.py`, regenerate and review the board. Which findings appear?
3. In `is_test_point`, return `False` always. Which tests fail, and why should a test pad not count as a driver?
4. Make `UNKNOWN_RAIL_V` 3.3. Which findings can change, and which are suppressed anyway?
5. Double a resistor value in a pull-up. Does any finding change? Should one?

6. `python examples/demo.py` ends with zero findings on the corrected board. Predict whether that board would work, looking
   at its supply voltage and crystal. Then read the end of `docs/BRINGUP_AND_TEST.md`.
7. Add 1% to one conductance in `dcbias.solve`. Predict which of the three comparisons in `eval/spice_check.py` fails first.
   Then predict what kind of solver mistake that script could never find.

## Do these yourself before claiming the project

1. Choose one fresh-board miss in `benchmarks/fresh/improved_rules.json` and explain it from the netlist.
   Suggested: `jetson_agx_thor_baseboard__pullup_wrong_rail__10`, a reset pull-up moved to 20 V. This was missed, then fixed. Find out what the solver saw before and after.
2. Add a part to `parts.json` from a datasheet you read yourself, with a test.
3. Write a new fault type in `seed_bugs.py`. Predict the recall before you run it.
4. Take one board and check every clean-board finding against datasheets. Report a real false-positive rate.
5. Break the solver on purpose (flip one sign) and find it again using only the tests.

## Problems met in this work

- **A result that could not be regenerated.** The first-look result was committed with later code. Lesson:
  commit the code, then score, then change it.
- **A score that did not transfer.** Pull-up detection was 100% on tuned boards and 50% on fresh ones.
  Fixing the fresh boards took them to 64%, but the next unseen set reached only 46%. Be ready to explain why.
- **A silent parsing failure.** The solver ran without error on boards where it had read no resistors at all.
  How would you make a tool notice that by itself?
- **A fix that hid faults.** The first version of the stacked-supply rule stopped reporting a missing
  decoupling fault on BitAxe. The seeded regression caught it. The rule now applies only to supplies that
  nothing external feeds.
- **Slow on large boards.** Profiling showed the same neighbourhood search repeated for every pin of a net,
  and millions of regex calls to classify parts. Caching by net and by part fixed it. Later
  fixes tripled the checking time again, and nobody noticed until the benchmark was re-run. How would you make CI notice?
- **A claim that gave the solver too much credit.** A resume bullet said solving voltages raised detection from 60% to
  89%. Counting by fault type showed 31 of the 77 extra faults came from the solver and 46 from LED and crystal rules.

## Where it could go next

Pick one and sketch it before reading the README's next steps: clock speed against supply voltage, placement checks from
the PCB file, limits read from datasheets, or a test on real hardware. For each: what data is needed, how would you
score it, and which boards could you still use?

## Questions to practise

Foundations
1. What does a pull-up resistor do, and what happens to a CMOS input without one?
2. Why does a chip need decoupling capacitors?
3. What is open-drain, and why does I2C use it?
4. What is a netlist, and what does it lose compared with a schematic?
5. Why must an active-low reset idle high?

The solver

6. Derive the conductance matrix for two resistors in series between 5 V and ground.
7. Why are supply nets boundaries between islands?
8. What makes the matrix singular, and how does the code avoid it?
9. Where does Thevenin resistance come from in the inverse matrix?
10. Why solve twice, and what does each state reveal?
11. What does treating an inductor as 0.1 ohm do to conditioning?
12. When does the 5 V assumption for VCC give a wrong answer?

Evaluation

13. Why is 65/65 not a held-out score?
14. Why is 54/66 not quoted?
15. What is wrong with "100% precision" here?
16. Why report a Wilson interval, and why is it still too narrow?
17. How could the seeder and the rules share a blind spot?
18. How would you measure a true false-positive rate?
19. What does strict recall add?
20. What did you change after seeing the fresh results, and why did that call for the GitLab boards?

Design and extension

21. Which rule would you delete first, and what evidence would you want?
22. How would you add placement checks from the PCB file?
23. How would you handle a 20,000-part board?
24. What would SPICE catch that this can't? What would it cost?
25. How does this compare with KiCad's built-in ERC?
26. How should an LLM's dismissal of a finding be checked?
27. Where would you put this in a hardware team's release process?
28. The false-alarm fixes removed 73% of warnings on the boards they came from. Predict the figure for new boards, then
    look it up in the README. Why the gap, and how would you pick boards to learn from next time?
29. ngspice agrees with the solver on every net. What does that prove, and what does it leave open?
30. Where is the bottleneck on the largest board now, and what would you try first?
