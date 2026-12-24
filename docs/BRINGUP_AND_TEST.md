# Bring-up and test plan for the demo board

**No board has been built.** This is a plan, not a record of measurements. Every expected value is calculated from
the netlist or taken from a datasheet, and the "Measured" column is empty until someone with hardware fills it in.

It applies to the corrected demo board (`examples/demo.py`, part 3): 5 V in, AP2112K-3.3 regulator, ATmega328P,
BME280 sensor on I2C.

## Order of work

Each step makes the next one safe. Stop at the first value that is off.

| # | Step | Expected | Why now | Measured |
|---|---|---|---|---|
| 1 | Power off. Resistance from +5V to GND, then +3V3 to GND | No short | A short found now costs nothing | |
| 2 | Power off. SDA to +3V3, SCL to +3V3 | 4.7k each | Confirms the pull-ups go to 3.3 V, the mistake planted as number 4 | |
| 3 | Power off. SDA to +5V | Well above 4.7k | A 4.7k reading means the wrong rail | |
| 4 | Apply 5 V from a bench supply with its current limit set low | Current settles, no hot part | A limit turns a mistake into a reading instead of smoke | |
| 5 | +3V3 with a multimeter | 3.3 V within the regulator's datasheet tolerance | Everything else depends on it | |
| 6 | +3V3 with an oscilloscope, AC coupled | No oscillation | Checks the regulator's capacitors, planted mistake 1 | |
| 7 | AVCC pin and CSB pin | 3.3 V | Planted mistakes 2 and 3 | |
| 8 | RESET, SDA, SCL with no firmware loaded | 3.3 V each | This is the power-on state the solver predicts | |
| 9 | Read the processor signature with a programmer | ATmega328P signature | First proof that the digital side is alive | |
| 10 | Blink the LED, measure the voltage across R4 | About 4 mA, from (3.3 V minus the LED drop) / 330 ohm | Planted mistake 5 | |
| 11 | Clock output frequency | 16 MHz | Planted mistake 6 shows up as an error or no start | |
| 12 | Read the BME280 chip ID register over I2C | 0x60 | Proves address, strap and pull-ups together | |

## If a step fails

Compare the measured voltage with the solver's figure and its source resistance. A net that reads low when the solver
says 3.3 V through 4.7k has something pulling it down, and the size of the drop gives the current: I = (3.3 - V) / 4700.
Then remove or lift one suspect at a time and measure again.

## What the tool does not catch on this very board

The corrected board has zero findings, and it is still not right. A 16 MHz crystal with a 3.3 V supply is outside the
ATmega328P's rated speed range (the datasheet's limit falls from 20 MHz at 4.5 V to 10 MHz at 2.7 V, so roughly 13 MHz
at 3.3 V). No rule checks clock speed against supply voltage. Zero findings means that none of the rules fired, not that
the board is good.

## Test method for the tool itself

Four levels, cheapest first:

1. **Unit tests** (`pytest`): each fix has a test next to the real defect that must still be caught.
2. **Solver against a second simulator** (`eval/spice_check.py`): ngspice must agree on every voltage.
3. **Fault injection** (`eval/seed_bugs.py`): known mistakes planted in real boards, scored automatically.
4. **Unseen boards**: rules for scoring are committed before the analyser runs.

The missing fifth level is hardware: build a board, plant a fault, and check that the measured voltage matches.
