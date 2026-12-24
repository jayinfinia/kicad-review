# kicad-review

Finds wiring mistakes in KiCad schematics before the board is made. It solves for the voltage every net rests at and
compares that with what each chip can take. **On 42 open-source boards it had never seen, it caught 234 of 262
planted faults (89%). Connection rules alone caught 157 (60%).** It still gives too many false warnings, and
[that is measured too](#false-positives-on-unmodified-designs).

![Recording of the tool finding six planted mistakes on a demo board](docs/img/demo.gif)

```
pip install -e .
python examples/demo.py     # the recording above, about two minutes with --step
```

[Architecture](docs/ARCHITECTURE.md) · [Benchmarks](benchmarks/README.md) · [What sets it apart](docs/PORTFOLIO.md) ·
[Bring-up plan](docs/BRINGUP_AND_TEST.md) · [Claims](CLAIMS.md) · [Release checklist](docs/RELEASE_CHECKLIST.md)

## What it does

Automated schematic design review for KiCad. It reads a schematic or netlist and runs four kinds of
analysis. The first three are deterministic and need no API key. The fourth is an optional Claude pass
that reviews the results of the first three:

1. **Structural rules.** Graph checks on the netlist: floating pins, missing decoupling, split or
   misspelled rails, supply pins on ground, capacitor voltage ratings.
2. **DC bias solver.** Nodal analysis of the resistor network (numpy) gives every net's idle voltage and
   how strongly it is held, in two board states. That turns pull-up review into a physics question.
   Is this active-low input held asserted? Does this pin idle above its I/O voltage limit? Does a
   MOSFET gate float while the MCU is still in reset?
3. **Part-constraint database.** Datasheet facts the netlist can't tell you, with the source cited:
   BME280 pins max 4.25 V and CSB must be high for I²C, AP2112 needs 1 µF in and out, MAX202 needs V+/V-
   reservoir caps, 24Cxx SDA is open-drain, ATmega RESET has an internal pull-up.
4. **LLM review (optional).** Claude gets the netlist, the solved bias voltages and every finding.
   It confirms or dismisses each finding with a reason, and it adds issues that need broader part
   knowledge.

```
python -m kicad_review board.kicad_sch               # analyses 1-3, no API key
python -m kicad_review board.net --llm -o review.md  # + Claude review
python -m kicad_review board.net --fail-on error     # CI gate
```

## Methods

### DC bias solver (`dcbias.py`)

Every net becomes a node. Supply and ground nets are fixed-voltage nodes, with the voltage parsed from
the name (`+3V3`, `+3.3V`, `VDD_1V8`). Plain `VCC` is assumed to be 5 V, and findings that depend on
that assumption are suppressed. Resistors (including bussed and isolated resistor networks) are
conductances. Inductors, ferrites and net ties are near-shorts. Capacitors are open at DC. Rails bound
the islands, so each resistive island is solved on its own:

```
G_ff · v_f = -G_fk · v_k
```

This is solved for the free nodes. The diagonal of `G_ff⁻¹` gives each net's Thevenin resistance. A net
with no resistive path to a rail is *floating*.

The solver runs twice, for two board states:

- **As drawn.** Jumpers are closed. Connectors, MCU/FPGA I/O and passive-typed IC pins may drive a net.
- **Power-on.** Jumpers are open, headers are unplugged, and MCU/FPGA I/O is high-Z (as it is in reset).
  Only push-pull outputs of ICs drive. This is the state where a missing or inverted pull-up matters,
  and it is reported only when a jumper or connector makes it differ from the drawn state.

The solver is checked against ngspice, an independent circuit simulator: on 41 boards in both states the two agree
on all 3,762 voltages (within 0.03 mV), on which nets float, and on 1,064 sampled source resistances
(`eval/spice_check.py`). This shows the arithmetic is right. It does not show that the simplified model matches a real board.

Transistor gates and bases never count as drivers. Diodes count as drivers only when fed from a rail or
a push-pull net. Old KiCad 5 pin types (`BiDi`, `3state`, `openCol`) are normalised.

Checks on the result:
- `bias-overvoltage`: a signal pin idles above its abs-max (parts DB, or the IC's I/O rail + 0.3 V).
  This also catches pull-ups to the wrong rail through dividers and series resistors.
- `active-low-asserted` / `active-low-indeterminate`: a RESET#, ~{CS}, nEN-style input idles below 30%,
  or between 30% and 70%, of its I/O rail. Polarity comes from the pin name. It also comes from a
  designer-named net when the pin is an input, or the only IC pin on the net (a card-detect or cable
  signal arriving from off-board).
- `floating-signal-input`: an input, or a configuration pin (BOOT, MODE, TCK, …), with no driver and no
  bias resistor.
- `gate-floating-at-reset` / `gate-asserted-at-reset`: a MOSFET gate or BJT base that floats, or sits
  on, while the MCU driving it is still in reset.
- `supply-pin-unpowered`: a VCC/VDD pin drawn as an input in an old symbol, with no DC path to a rail.
- `part-strap`: a pin the datasheet says must be high or low isn't.

### Part-constraint database (`data/parts.json`)

28 part families, matched by regex on value or library part. Each entry can set an I/O
voltage limit, pins with internal pull-ups, open-drain pins, and requirements for each pin
(`connected`, `high`, `low`, `cap_to_gnd` with a minimum µF). Each entry has a `source` field citing
the datasheet, and that citation is printed with the finding. Adding a part is a JSON edit.

### Structural, protocol and topology rules (`checks.py`, `checks_physics.py`)

| Category | Rules |
|---|---|
| Decoupling | `missing-decoupling`, `thin-decoupling`, `part-missing-cap`, `part-cap-too-small` |
| Connectivity | `floating-input`, `floating-signal-input`, `unconnected-power-pin`, `undriven-input-net`, `part-pin-unconnected` |
| Pull-ups / bias | `bias-overvoltage`, `active-low-asserted`, `part-strap`, `gate-floating-at-reset`, `open-drain-no-pullup`, `reset-floating` |
| Buses | `i2c-missing-pullup`, `i2c-pullup-value`, `sdio-missing-pullup`, `rs485-no-failsafe-bias` |
| Power | `supply-pin-on-ground`, `ground-pin-on-supply`, `split-rail`, `single-pin-rail`, `undriven-supply`, `supply-pin-unpowered`, `feedback-wrong-rail`, `cap-overvoltage`, `cap-low-derating`, `led-no-current-limit` |
| Other | `crystal-no-load-caps` |

`feedback-wrong-rail` follows a regulator's FB divider to check that its top connects to the regulator's
own output. Analysis is at netlist level only, so placement, trace length and cap-to-pin distance are
out of scope.

### LLM review (`llm.py`)

The design is rendered as compact text: components with values and MPNs, every net as
`REF.PIN/NAME[type]`, the solved DC bias table, and the numbered findings. Claude (`claude-opus-5-5`,
adaptive thinking, `high` effort) returns a Pydantic-validated `Review`. That contains a verdict for
each finding (dismissed findings stay in the report as info, with the reason) and new findings with a
confidence score.

Diagrams, failure behaviour and where the time goes: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Evaluation

There is no public dataset of buggy KiCad designs, so the eval plants bugs into clean ones.
`eval/seed_bugs.py` applies one mutation per variant and records ground truth. There are 11 bug types.
`eval/run_eval.py` reviews the clean design and the variant, and scores only the findings that are new in
the variant. A bug counts as caught if a new finding names one of the affected refs or nets (or a net one
resistor away). Precision is the share of new findings that point at the planted bug.

Two sets of source designs:

- **Development:** eight demo projects that ship with KiCad 7 (USB hub, PIC programmer, ColdFire dev
  kit, video board, tube amp and others, 15 to 189 parts). Two random splits, seeds 7 and 42, were used
  while writing the rules.
- **Held-out:** ten designs from open-source hardware on GitHub, scored once before any tuning on them:
  OtterCast Audio V2, the MCH2022 badge, Haxophone, HackRF One, Marzipan, Neapolitan and Opera Cake,
  the splitflap sensor, BitAxe Ultra and Stack-chan's pan-tilt board. `examples/export_heldout.sh`
  rebuilds them at pinned commits. They are not committed because each project has its own license.

### Results (no LLM)

| Bug type | Structural rules only (held-out) | Full analysis, held-out first look | Full analysis, held-out after fixes | Full analysis, dev (both splits) |
|---|---|---|---|---|
| Remove all decoupling caps on a rail | 6/6 | 6/6 | 6/6 | 12/12 |
| Disconnect an IC input / remove its tie-off | 6/6 | 6/6 | 6/6 | 12/12 |
| Disconnect an IC supply pin | 6/6 | 6/6 | 6/6 | 12/12 |
| Move an IC supply pin to ground | 6/6 | 6/6 | 6/6 | 12/12 |
| Misspell an IC's rail (`+3.3V` → `+3V3`) | 6/6 | 6/6 | 6/6 | 12/12 |
| Capacitor voltage rating below its rail | 6/6 | 6/6 | 6/6 | 12/12 |
| Remove a pull-up | 2/6 | 2/6 | 6/6 | 12/12 |
| Turn a pull-up into a pull-down | 0/6 | 2/6 | 6/6 | 12/12 |
| Move a pull-up to a higher rail | 0/6 | 2/6 | 5/5 † | 12/12 |
| Replace an LED's series resistor with a wire | 0/6 | 6/6 | 6/6 | 12/12 |
| Remove a crystal's load capacitors | 0/6 | 6/6 | 6/6 | 10/10 |
| **All** | **38/66 (58%)** | **54/66 (82%)** | **65/65 (100%)** | **130/130 (100%)** |
| Precision of new findings | 100% | 100% | 100% (76/76) | 100% (155/155) |

† One held-out variant was taken out after a hand review (`eval/label_audit.json`). It moved the bias
resistor on an RS-485 B line from +3.3 V to +5 V, but RS-485 pins are rated −7 V to +12 V, so that is
not a defect. Counting it as a miss gives 65/66.

**Read the numbers this way.** The 65/65 above is tuned: the rules were fixed after looking at those
boards. The 54/66 first-look score cannot be regenerated. The code that produced it was changed before it
was committed, and the nearest committed version scores 52/66 on the same variants. The 38/66
structural-only score reproduces exactly. Details are in [docs/LARP_AUDIT.md](docs/LARP_AUDIT.md).

### Unseen boards: the numbers to quote

Three more board sets were chosen, and their scoring rules committed, before the analyser ran on them.

- **Second GitLab set** ([protocol](benchmarks/PROTOCOL_FALSE_ALARMS.md)): 42 boards from public GitLab projects,
  262 seeded variants. This is the clean score for the current code (scored at `097bec5`).
- **First GitLab set** ([protocol](benchmarks/PROTOCOL_PULLUPS.md)): fifteen boards, 238 variants. It gave a clean score
  for the code before the false-alarm work. Its warnings were then judged one by one and used to change the
  rules, so it is now tuned.
- **Fresh set** ([protocol](benchmarks/PROTOCOL.md)): seven KiCad 10 demo boards, 123 variants. It gave a
  clean score for the earlier code. Its misses were then used to fix the pull-up checks, so it is now tuned.

| Second GitLab set, current code | Detected | 95% interval |
|---|---|---|
| Structural rules only | 157/262 (60%) | 54% to 66% |
| **Full analysis** | **234/262 (89%)** | 85% to 93% |
| Pull-up faults only | 47/72 (65%) | 54% to 75% |
| All other faults | 187/190 (98%) | 95% to 99% |

![Share of planted faults detected by type, connection rules against full analysis](docs/img/detection.png)

Of the 77 extra faults, 31 are pull-up faults found with the solved voltages. The other 46 are LED and crystal faults
found by circuit-shape rules that don't need the solver.

This is not an improvement over the first GitLab set's 198/238 (83%, pull-ups 33/72). The boards are different, and the
previous code scores 237/262 on them. The fresh set gave 103/123 (84%) for the earliest code, 18/36 on pull-ups.
Expect somewhere in the eighties on a new board, and about half of the pull-up faults.

### Did the pull-up work help?

Some, but much less on new boards than on the ones it was tuned on.

| Pull-up faults detected | Before | After |
|---|---|---|
| Fresh boards (tuned on) | 18/36 (50%) | 23/36 (64%) |
| **GitLab boards (unseen)** | **27/72 (38%)** | **33/72 (46%)** |

On the GitLab boards it found six pull-up faults the old version missed and lost none (exact McNemar test,
p = 0.03, treating variants as independent). Over all faults the count went from 189 to 198. One was lost:
the seeder cut an input that hung on a resistor marked do-not-fit, and the tool now reports that input as
floating on the unmodified board too.

What was wrong: resistor values inside part names (`R_10k_0402`) were not read, so the solver saw no
resistors on three of the seven fresh boards. KiCad 10 appends the pin number to pin names, which broke name
matching. Parts marked do-not-populate were treated as fitted.

What is still missed on the GitLab boards: 17 of the 39 misses involve an IC pin that the netlist leaves
unnamed, so the tool can't tell what level it needs. Several others are analogue bias resistors on op-amp
inputs, which the seeder counts as pull-ups. Reading the solver's output shows it usually has the right
voltage. The gap is in knowing what the pin needs.

The intervals treat variants as independent. Several share a board, so the real uncertainty is wider.
"Precision of new findings" in the result files is a weak metric, because each variant differs from its
clean board by one fault and almost any new finding will point at it.

### Did the false-alarm work help?

A lot on the boards it was tuned on, and very little on new ones.

![Warnings before and after the false-alarm work, on tuned and unseen boards](docs/img/warnings.png)

| | Before (`95b9eb0`) | After (`097bec5`) |
|---|---|---|
| Warnings on the first GitLab set (tuned on) | 185 | 50 |
| Faults caught there | 198/238 | 198/238 |
| **Warnings on the second GitLab set (unseen)** | **254** | **240** |
| **Faults caught there** | **237/262** | **234/262** |

Of the 138 findings judged false alarms, 128 are gone. On 42 new boards only 6% of the warnings went away: ten boards got
fewer, none got more. Most of the first set's noise had causes that belonged to one or two boards, such as one
carrier board with 74 warnings. The three faults lost are all planted on parts marked do-not-fit, whose open pins
are no longer reported, so nothing on the assembled board is missed. They still count as misses. The recall guard
in the protocol (at most two points) held.

On the new boards the largest groups are floating signals (50), open-drain lines without a pull-up (41) and floating
inputs (39). In a random sample of 49 warnings, an AI review called 31 false, 13 real and 5 unclear
([details](benchmarks/warning_sample/README.md)); no person has checked that. The most common repeating cause was the
open-drain rule. A fix for it removed 25 of 120 warnings on the boards it came from and none of 120 on 21 unread boards
([details](benchmarks/open_drain/README.md)). Its first version wrongly removed nine there and was corrected after
scoring, so that last figure is not a clean held-out result. Tuning rule by rule has stopped: it does not carry over. One fault on the fresh set is also no
longer caught: a DisplayPort AUX resistor that used to be flagged by accident, as if AUX- were an active-low signal.

### False positives on unmodified designs

Every warning or error on a board with no planted fault:

| Boards | Original tool | After noise fixes | After pull-up work | After false-alarm work |
|---|---|---|---|---|
| Development (8) | 24 | 18 | 18 | 16 |
| First held-out (10) | 78 | 38 | 37 | 36 |
| Fresh (7) | 93 | 76 (unseen at that point) | 77 | 73 |
| First GitLab (15) | not run | 197 (unseen) | 185 (unseen) | 50 |
| **Second GitLab (42), unseen** | not run | not run | **254** | **240** |

240 findings on 42 boards is still too many. Half the boards have three or fewer, and one has 44. These are upper bounds
on false positives, not counts of them. An AI review of the earlier 185 ([details](benchmarks/clean_findings/README.md))
called 138 false alarms, 31 real and 16 unclear. No person has checked those verdicts yet. Part of the drop
comes from grouping: a control level or floating gate repeated across a net or a numbered array is now one
finding that names every part. An SD bus with no pull-ups at all is `info`, and ESP32 GPIO0 is trusted to its
internal pull-up.

### Run time

The largest board (VME WREN, 1,507 parts) takes 3.2 s, down from 6.5 s with the original code: parsing plus checks, median
of three rounds on a 2.6 GHz Xeon. Smaller boards take under a second and did not get clearly faster. Nine of 25 are
slower, because more resistors are now solved and more rules run. [Details](benchmarks/README.md#analysis-time-in-detail).

### LLM results: not run yet

This version was built without API credentials. To fill in the LLM rows:

```
export ANTHROPIC_API_KEY=...
python eval/run_eval.py --variants eval/variants_heldout --mode llm-only --limit 2   # Claude alone
python eval/run_eval.py --variants eval/variants_heldout --mode hybrid               # everything
```

The questions are whether Claude alone matches the deterministic analysis, and whether the hybrid
reduces the false positives above without losing recall.

## Demo board

`examples/make_demo_board.py` builds a small synthetic board (5 V → AP2112 LDO → ATmega328P + BME280
over I²C) with six planted bugs: a missing LDO input cap, unconnected AVCC, a floating BME280 CSB, I²C
pull-ups to 5 V, an LED with no resistor, and a crystal with no load caps. The analysis catches all
six without an LLM ([report](examples/demo_board_review_rules.md)).

## Setup

```
pip install -e .[dev]
sudo apt install kicad kicad-demos            # KiCad 7+, only needed for .kicad_sch input and the eval
examples/export_kicad_demos.sh                # -> examples/netlists/*.net
examples/export_heldout.sh                    # -> examples/heldout_netlists/*.net
examples/export_fresh.sh                      # -> examples/fresh_netlists/*.net (needs KiCad 10)
examples/export_gitlab.sh                     # -> examples/gitlab_netlists/*.net (git only)
examples/export_gitlab2.sh                    # -> examples/gitlab2_netlists/*.net (needs KiCad 10)
python eval/seed_bugs.py examples/netlists/*.net -o eval/variants_test --seed 42
python eval/seed_bugs.py examples/heldout_netlists/*.net -o eval/variants_heldout --seed 1
python eval/seed_bugs.py examples/fresh_netlists/*.net -o eval/variants_fresh --seed 1 --per-type 12
python eval/seed_bugs.py examples/gitlab_netlists/*.net -o eval/variants_gitlab --seed 1 --per-type 24
python eval/seed_bugs.py examples/gitlab2_netlists/*.net -o eval/variants_gitlab2 --seed 1 --per-type 24
python eval/run_eval.py --variants eval/variants_heldout --mode rules         # full deterministic analysis
python eval/run_eval.py --variants eval/variants_heldout --mode rules-basic   # structural rules only
python eval/spice_check.py examples/demo_board.net examples/netlists/*.net     # needs ngspice
pytest
ruff check .
```

## Next steps

- Run the LLM and hybrid evals and add the numbers above.
- Infer pin needs for old symbols with unnamed pins, from the part number. Score it on a new board set.
- Have a person check the warning verdicts.
- Check clock speed against supply voltage. The demo board breaks that limit and no rule notices.
- Grow the parts DB, ideally by extracting pin constraints from datasheet PDFs.
- Give Claude datasheet excerpts for the parts on the board instead of relying on memory.
- Add PCB-level checks from `.kicad_pcb` (decoupling cap distance to pin, return paths).
- Run as a GitHub Action that comments the report on pull requests that touch `*.kicad_sch`.
