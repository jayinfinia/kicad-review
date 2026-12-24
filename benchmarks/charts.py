"""Draw the README charts from the committed result files. No number is typed in here.

  pip install -e .[media]
  python benchmarks/charts.py      # writes docs/img/*.png
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "img"
INK, SOFT, GRID, SURFACE = "#191919", "#666666", "#e4e4e4", "#ffffff"
BASE, FULL = "#f47230", "#257de0"  # orange: baseline or before. blue: full analysis or after

LABELS = {
    "remove_decoupling": "Decoupling capacitors removed", "float_input": "Chip input disconnected",
    "float_power_pin": "Supply pin disconnected", "supply_to_ground": "Supply pin moved to ground",
    "rail_typo": "Supply rail misspelled", "cap_undervoltage": "Capacitor voltage too low",
    "remove_pullup": "Pull-up removed", "pullup_to_ground": "Pull-up turned into pull-down",
    "pullup_wrong_rail": "Pull-up on a higher rail", "short_led_resistor": "LED resistor removed",
    "remove_crystal_caps": "Crystal capacitors removed",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT,
    "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": GRID, "axes.spines.top": False,
    "axes.spines.right": False, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.dpi": 200,
})


def rows(path: str) -> list[dict]:
    return [r for r in json.loads((HERE / path).read_text())["rows"] if not r.get("excluded")]


def finish(fig, name: str):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)
    print("wrote", OUT / name)


def heading(fig, title: str, subtitle: str):
    """Title and subtitle, left-aligned with the axis labels and just above the plot."""
    fig.canvas.draw()
    box = fig.axes[0].get_tightbbox().transformed(fig.transFigure.inverted())
    inch = 1 / fig.get_figheight()
    fig.text(box.x0, box.y1 + 0.38 * inch, title, fontsize=13, fontweight="bold", va="bottom")
    fig.text(box.x0, box.y1 + 0.15 * inch, subtitle, fontsize=9.5, color=SOFT, va="bottom")


def detection():
    """Share of planted faults found per fault type, connection rules against the full analysis."""
    counts = {}
    for name, path in (("base", "gitlab2/after_rules-basic.json"), ("full", "gitlab2/after_rules.json")):
        data = rows(path)
        counts[name] = Counter(r["bug"] for r in data if r["detected"])
        total = Counter(r["bug"] for r in data)
        boards = len({r["id"].split("__")[0] for r in data})
    share = {n: {b: c[b] / total[b] for b in total} for n, c in counts.items()}
    order = sorted(total, key=lambda b: (share["full"][b], share["base"][b], b))
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for y, bug in enumerate(order):
        a, b = 100 * share["base"][bug], 100 * share["full"][bug]
        ax.plot([a, b], [y, y], color=GRID, lw=2, zorder=1, solid_capstyle="round")
        same = abs(a - b) < 0.5
        ax.scatter([a], [y + (0.13 if same else 0)], s=70, color=BASE, edgecolor=SURFACE, lw=1.5, zorder=3)
        ax.scatter([b], [y - (0.13 if same else 0)], s=70, color=FULL, edgecolor=SURFACE, lw=1.5, zorder=4)
        ax.text(104, y, f"{counts['full'][bug]} of {total[bug]}", va="center", fontsize=9, color=INK)
    ax.text(104, len(order) - 0.3, "Full analysis", fontsize=8.5, color=SOFT)
    ax.set_yticks(range(len(order)), [LABELS[b] for b in order])
    ax.set_xlim(-3, 102)
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.set_xticks(range(0, 101, 25), [f"{t}%" for t in range(0, 101, 25)])
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Share of planted faults detected")
    sums = {n: sum(c.values()) for n, c in counts.items()}
    n = sum(total.values())
    for color, text in ((BASE, f"Connection rules only ({sums['base']} of {n})"),
                        (FULL, f"Full analysis with voltage solver ({sums['full']} of {n})")):
        ax.scatter([], [], s=70, color=color, label=text)
    ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.13), ncol=2, frameon=False, fontsize=9)
    heading(fig, "Pull-up, LED and crystal faults need more than connection rules",
            f"{n} faults planted on {boards} boards that were never used to write the rules")
    finish(fig, "detection.png")


def warnings():
    """Warnings on unmodified boards before and after the false-alarm work: tuned boards, then unseen ones."""
    def noise(path):
        summary = json.loads((HERE / path).read_text())["summary"]
        return int(re.search(r"unmodified designs: (\d+) in total", summary)[1])
    groups = [("Boards the fixes were written on", "gitlab/after_rules.json",
               "tuned_boards/false_alarm_work_gitlab_rules.json"),
              ("Boards not seen before", "gitlab2/before_rules.json", "gitlab2/after_rules.json")]
    fig, ax = plt.subplots(figsize=(8, 2.5))
    ticks = []
    for i, (label, before, after) in enumerate(groups):
        y = -i * 2.7
        ticks.append((y - 0.5, label))
        for dy, path, color in ((0, before, BASE), (-1, after, FULL)):
            value = noise(path)
            ax.barh(y + dy, value, height=0.88, color=color)
            ax.text(value + 3, y + dy, str(value), va="center")
    ax.set_yticks([t for t, _ in ticks], [t for _, t in ticks])
    ax.set_xticks([])
    ax.tick_params(length=0)
    ax.spines["bottom"].set_visible(False)
    for color, text in ((BASE, "Before the false-alarm work"), (FULL, "After")):
        ax.barh([0], [0], color=color, label=text)
    ax.legend(loc="upper center", bbox_to_anchor=(0.3, -0.02), ncol=2, frameon=False, fontsize=9)
    heading(fig, "The false-alarm fixes barely carried over to new boards",
            "Warnings and errors on boards with no planted fault (15 tuned boards, 42 unseen)")
    finish(fig, "warnings.png")


if __name__ == "__main__":
    detection()
    warnings()
