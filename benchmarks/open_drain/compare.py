"""Warnings before and after the open-drain fix on the 21 boards that were kept unread.
Usage: python benchmarks/open_drain/compare.py CHECKOUT_BEFORE CHECKOUT_AFTER
See ../PROTOCOL_OPEN_DRAIN.md. Writes result.json, with every warning that was removed or added."""
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = """import sys, json; sys.path.insert(0, sys.argv[1])
from kicad_review.checks import run_all
from kicad_review.netlist import load
print(json.dumps([[f.rule, f.severity, f.message] for f in run_all(load(sys.argv[2])) if f.severity != "info"]))"""
boards = (ROOT / "benchmarks/warning_sample/boards.txt").read_text().split("unread:")[1].split()
out = {"boards": len(boards), "commits": [], "total": [], "open-drain-no-pullup": [], "removed": [], "added": []}
found = []
for tree in sys.argv[1:3]:
    out["commits"].append(subprocess.check_output(["git", "-C", tree, "rev-parse", "--short", "HEAD"], text=True).strip())
    found.append(Counter((b, *f) for b in boards for f in json.loads(subprocess.check_output(
        [sys.executable, "-c", RUN, tree, str(ROOT / f"examples/gitlab2_netlists/{b}.net")], text=True))))
    out["total"].append(sum(found[-1].values()))
    out["open-drain-no-pullup"].append(sum(n for k, n in found[-1].items() if k[1] == "open-drain-no-pullup"))
out["removed"] = sorted((found[0] - found[1]).elements())
out["added"] = sorted((found[1] - found[0]).elements())
Path(__file__).with_name("result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(json.dumps(out, indent=1, ensure_ascii=False))
