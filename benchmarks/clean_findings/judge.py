"""Attach a verdict to every warning and error on the unmodified GitLab boards, and tally them.

The verdicts were written by an AI (Claude) from the netlist and the cited sources. No person has checked them.
Usage: python benchmarks/clean_findings/judge.py CHECKOUT_OF_95b9eb0     (needs examples/export_gitlab.sh first)
The verdicts are about that version of the analyser; later versions report fewer findings.
Fails if a finding has no verdict or a verdict matches no finding, so it can't drift from the analyser silently.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if len(sys.argv) != 2:
    sys.exit(__doc__)
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, str(Path(sys.argv[1]) / "eval"))
from kicad_review.checks import run_all  # noqa: E402
from kicad_review.netlist import load  # noqa: E402
from run_eval import wilson  # noqa: E402

HERE = Path(__file__).parent
VERDICTS = ("real", "false", "unclear")

rows = list(csv.DictReader(open(HERE / "verdicts.csv")))
used, out = Counter(), []
for f in sorted((ROOT / "examples/gitlab_netlists").glob("*.net")):
    for x in run_all(load(f)):
        if x.severity not in ("warning", "error"):
            continue
        hits = [i for i, r in enumerate(rows)
                if r["board"] == f.stem and r["rule"] == x.rule and re.search(r["match"], x.message)]
        if len(hits) != 1:
            sys.exit(f"{len(hits)} verdicts for {f.stem} {x.rule}: {x.message}")
        r = rows[hits[0]]
        assert r["verdict"] in VERDICTS, r
        used[hits[0]] += 1
        out.append([f.stem, x.severity, x.rule, x.message, r["verdict"], r["defect"], r["evidence"], r["reason"], r["source"]])
unused = [rows[i] for i in range(len(rows)) if not used[i]]
if unused:
    sys.exit(f"verdicts that match nothing: {unused}")

with open(HERE / "judged_findings.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow("board severity rule message verdict defect evidence reason source".split())
    w.writerows(out)


def table(key, title):
    lines = [f"| {title} | Findings | Real | False alarm | Unclear |", "|---|---|---|---|---|"]
    for k in sorted({key(o) for o in out}):
        c = Counter(o[4] for o in out if key(o) == k)
        lines.append(f"| {k} | {sum(c.values())} | {c['real']} | {c['false']} | {c['unclear']} |")
    return "\n".join(lines)


n, c = len(out), Counter(o[4] for o in out)
defects = {(o[0], o[5]) for o in out if o[4] == "real"}
ev = Counter(o[6] for o in out)
lo, hi = wilson(c["false"], n)
summary = f"""{n} findings: {c['real']} real, {c['false']} false alarms, {c['unclear']} unclear.
False alarms: {c['false'] / n:.0%} (if every unclear one is also false: {(c['false'] + c['unclear']) / n:.0%}).
The {c['real']} real findings point at {len(defects)} distinct problems.
Evidence: {ev['datasheet']} from a datasheet or vendor page, {ev['netlist']} from the netlist alone, {ev['reasoning']} from general engineering knowledge.

{table(lambda o: o[0], 'Board')}

{table(lambda o: o[2], 'Rule')}
"""
(HERE / "summary.md").write_text(summary)
print(summary)
