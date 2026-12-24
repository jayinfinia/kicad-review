"""Two-minute demonstration: review a board with six planted mistakes, show the arithmetic behind one finding,
correct the mistakes, and review it again.

  python examples/demo.py               # everything at once
  python examples/demo.py --step        # wait for Enter between parts, for presenting live

The board is synthetic (see make_demo_board.py), so its mistakes are known in advance. Every line below
"$ kicad-review" is the tool's real output, shortened to the findings.
"""
from __future__ import annotations

import argparse
import copy
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import make_demo_board as demo  # noqa: E402

from kicad_review import checks, dcbias, netlist  # noqa: E402


def corrected() -> tuple[dict, dict]:
    """The demo board with each of its six planted mistakes put right."""
    parts, nets = copy.deepcopy(demo.PARTS), copy.deepcopy(demo.NETS)
    cap, res = parts["C2"], parts["R1"]
    for ref, value in (("C5", "1uF 10V"), ("C6", "100nF 10V"), ("C7", "22pF"), ("C8", "22pF")):
        parts[ref] = (value, *cap[1:])
    parts["R4"] = ("330", *res[1:])
    nets["+5V"] = ["J1.1", "U1.1", "U1.3", "C5.1"]                      # 1: LDO input capacitor
    nets["+3V3"] += ["U2.18", "C6.1", "U3.2", "R2.1", "R3.1"]           # 2: AVCC, 3: CSB high, 4: pull-ups to 3.3 V
    nets["/LED"] = ["U2.17", "R4.1"]                                    # 5: LED series resistor
    nets["/LED_A"] = ["R4.2", "D1.2"]
    nets["/XTAL1"].append("C7.1")                                       # 6: crystal load capacitors
    nets["/XTAL2"].append("C8.1")
    nets["GND"] += ["C5.2", "C6.2", "C7.2", "C8.2"]
    return parts, nets


def load(parts: dict, nets: dict) -> netlist.Design:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "board.net"
        path.write_text(demo.build(parts, nets), encoding="utf-8")
        return netlist.load(str(path))


def review(design) -> list:
    findings = checks.run_all(design)
    for f in findings:
        print(f"  {f.severity:7s} {f.rule:22s} {f.message}")
    print(f"  {len(findings)} findings")
    return findings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", action="store_true", help="wait for Enter between parts")
    a = ap.parse_args(argv)

    def part(title):
        if a.step:
            input()
        print(f"\n# {title}")

    broken = load(demo.PARTS, demo.NETS)
    part("1. A small sensor board with six planted mistakes")
    print("$ kicad-review demo_board.net")
    before = review(broken)

    part("2. Why the I2C line is flagged: the solved voltage of the net")
    sda = dcbias.solve(broken)["/SDA"]
    print("  R2 (4.7k) ties /SDA to +5V, and nothing else on the net sets a level.")
    print(f"  Solver: /SDA idles at {sda.describe()}")
    print("  BME280 limit from its datasheet: 4.25 V. The connection exists, so a connection check passes it.")

    part("3. The same board with the six mistakes corrected")
    print("$ kicad-review demo_board_fixed.net")
    after = review(load(*corrected()))
    return 0 if before and not after else 1


if __name__ == "__main__":
    sys.exit(main())
