"""Draw the warnings to judge from the second GitLab set. Written before any finding on these boards was read.

Half of the 42 boards, picked at random, are opened; the other half stay unread so that fixes can still get a clean
score. From each opened board at most three warnings or errors are drawn at random, so one noisy board can't fill
the sample. `weight` is how many findings of its board each drawn one stands for.
Usage: python benchmarks/warning_sample/sample.py     (needs examples/export_gitlab2.sh first)
"""
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from kicad_review.checks import run_all  # noqa: E402
from kicad_review.netlist import load  # noqa: E402

rng = random.Random(1)
files = sorted((ROOT / "examples/gitlab2_netlists").glob("*.net"))
opened = sorted(rng.sample(files, len(files) // 2))
rows = []
for f in opened:
    found = sorted((x.rule, x.severity, x.message) for x in run_all(load(f)) if x.severity in ("warning", "error"))
    drawn = sorted(rng.sample(found, min(3, len(found))))
    rows += [[f.stem, *x, f"{len(found) / len(drawn):.4g}"] for x in drawn]
here = Path(__file__).parent
(here / "boards.txt").write_text("opened:\n" + "\n".join(f.stem for f in opened) + "\n\nunread:\n"
                                 + "\n".join(f.stem for f in files if f not in opened) + "\n")
with open(here / "sample.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["board", "rule", "severity", "message", "weight"])
    w.writerows(rows)
print(len(opened), "boards opened,", len(rows), "findings drawn of", round(sum(float(r[4]) for r in rows)))
