"""Time the deterministic analysis on real boards: netlist parsing and rule checks, separately.

  python eval/bench.py examples/*_netlists/*.net examples/netlists/*.net -o benchmarks/runtime.json

Each board is run --trials times in one process after one untimed warm-up; the median and the slowest
trial are reported. KiCad's own export step (kicad-cli) and Python start-up are not included.
"""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy  # noqa: E402

from kicad_review import checks, netlist  # noqa: E402


def cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("netlists", nargs="+")
    ap.add_argument("--trials", type=int, default=5)
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args(argv)
    rows = []
    for f in a.netlists:
        parse, check = [], []
        for t in range(a.trials + 1):
            t0 = time.perf_counter()
            d = netlist.load(f)
            t1 = time.perf_counter()
            checks.run_all(d)
            t2 = time.perf_counter()
            if t:
                parse.append((t1 - t0) * 1e3)
                check.append((t2 - t1) * 1e3)
        total = [p + c for p, c in zip(parse, check)]
        rows.append({"board": Path(f).stem, "parts": len(d.components), "nets": len(d.nets),
                     "parse_ms": parse, "check_ms": check, "median_ms": statistics.median(total),
                     "max_ms": max(total)})
        print(f"{Path(f).stem:50s} {len(d.components):5d} parts  parse {statistics.median(parse):7.0f} ms  "
              f"checks {statistics.median(check):7.0f} ms  total {statistics.median(total):7.0f} ms")
    commit = subprocess.run(["git", "describe", "--always", "--dirty"], capture_output=True, text=True,
                            cwd=Path(__file__).parent).stdout.strip()
    Path(a.out).write_text(json.dumps({
        "command": "python eval/bench.py " + " ".join(argv or sys.argv[1:]), "commit": commit,
        "trials": a.trials, "cpu": cpu_model(), "os": platform.platform(),
        "python": platform.python_version(), "numpy": numpy.__version__, "boards": rows}, indent=1) + "\n")


if __name__ == "__main__":
    main()
