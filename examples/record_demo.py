"""Record examples/demo.py as an animated GIF and a still, from its real output.

  pip install -e .[media]
  python examples/record_demo.py      # writes docs/img/demo.gif and docs/img/demo.png
"""
from __future__ import annotations

import subprocess
import sys
import textwrap
from pathlib import Path

from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "img"
COLS, ROWS, SIZE, PAD = 112, 27, 20, 24
BACK, TEXT, DIM, TITLE = "#191919", "#efefef", "#9c9c9c", "#ffffff"
SEVERITY = {"error": "#eb6263", "warning": "#d28e05"}
READ_MS, LINE_MS, HOLD_MS = 2500, 350, 6000


def font(bold=False):
    path = font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans Mono", weight="bold" if bold else "normal"))
    return ImageFont.truetype(path, SIZE)


def screens() -> list[list[str]]:
    """The demo's output, one list of wrapped lines per part."""
    text = subprocess.run([sys.executable, str(ROOT / "examples" / "demo.py")], capture_output=True, text=True,
                          check=True).stdout
    parts = []
    for block in text.strip().split("\n\n"):
        lines = []
        for line in block.splitlines():
            indent = 33 if line[2:9].strip() in SEVERITY else 4
            lines += textwrap.wrap(line, COLS, subsequent_indent=" " * indent, drop_whitespace=True,
                                   replace_whitespace=False) or [""]
        parts.append(lines)
    return parts


def draw(lines: list[str]) -> Image.Image:
    normal, bold = font(), font(bold=True)
    width, height = int(normal.getlength("M") * COLS) + 2 * PAD, int(SIZE * 1.35) * ROWS + 2 * PAD
    img = Image.new("RGB", (width, height), BACK)
    pen = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        y = PAD + i * int(SIZE * 1.35)
        word = line[2:9].strip()
        if line.startswith("# "):
            pen.text((PAD, y), line[2:], font=bold, fill=TITLE)
        elif word in SEVERITY:
            pen.text((PAD, y), line, font=normal, fill=TEXT)
            pen.text((PAD, y), "  " + word, font=normal, fill=SEVERITY[word])
        else:
            pen.text((PAD, y), line, font=normal, fill=DIM if line.startswith("$") else TEXT)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frames, times = [], []
    parts = screens()
    if max(map(len, parts)) > ROWS:
        sys.exit("a part of the demo no longer fits on one screen: raise ROWS")
    for lines in parts:
        frames.append(draw(lines[:2]))
        times.append(READ_MS // 2)
        for n in range(3, len(lines) + 1):
            frames.append(draw(lines[:n]))
            times.append(LINE_MS)
        times[-1] = HOLD_MS
    draw(parts[0]).save(OUT / "demo.png")
    palette = [f.quantize(32, dither=Image.Dither.NONE) for f in frames]
    palette[0].save(OUT / "demo.gif", save_all=True, append_images=palette[1:], duration=times, loop=0)
    print(f"wrote {OUT / 'demo.gif'} ({len(frames)} frames, {sum(times) / 1000:.0f} s) and {OUT / 'demo.png'}")


if __name__ == "__main__":
    main()
