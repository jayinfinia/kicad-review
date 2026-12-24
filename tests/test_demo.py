"""The demonstration finds every planted mistake, and is quiet once they are corrected."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
import demo  # noqa: E402

from kicad_review import checks  # noqa: E402

PLANTED = {"missing-decoupling", "unconnected-power-pin", "part-strap", "bias-overvoltage", "led-no-current-limit",
           "crystal-no-load-caps"}


def test_all_six_mistakes_are_found():
    found = {f.rule for f in checks.run_all(demo.load(demo.demo.PARTS, demo.demo.NETS))}
    assert PLANTED <= found


def test_corrected_board_is_clean():
    assert checks.run_all(demo.load(*demo.corrected())) == []
