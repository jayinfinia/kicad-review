"""Tally verdicts.csv. Weighted shares scale each board's drawn findings up to all of its findings.
Usage: python benchmarks/warning_sample/tally.py"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).with_name("verdicts.csv"))))
n, weight = Counter(r["verdict"] for r in rows), Counter()
for r in rows:
    weight[r["verdict"]] += float(r["weight"])
total = sum(weight.values())
lines = [f"{len(rows)} findings judged, standing for {total:.0f} on 21 boards.", "",
         "| Verdict | Judged | Share | Share after weighting |", "|---|---|---|---|"]
lines += [f"| {v} | {n[v]} | {n[v] / len(rows):.0%} | {weight[v] / total:.0%} |" for v in ("real", "false", "unclear")]
for verdict, title in (("false", "Cause of the false alarm"), ("unclear", "Why unclear"), ("real", "Real problem")):
    groups = defaultdict(list)
    for r in rows:
        if r["verdict"] == verdict:
            groups[r["defect_or_cause"] or "other"].append(r["board"])
    lines += ["", f"| {title} | Findings | Boards |", "|---|---|---|"]
    lines += [f"| {k} | {len(b)} | {len(set(b))} |" for k, b in sorted(groups.items(), key=lambda x: (-len(set(x[1])), -len(x[1])))]
Path(__file__).with_name("summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
