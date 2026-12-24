"""The solver against ngspice on the demo board, plus proof that the comparison notices a wrong solver."""
import dataclasses
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
import spice_check  # noqa: E402

from kicad_review import dcbias, netlist  # noqa: E402

pytestmark = pytest.mark.skipif(not shutil.which("ngspice"), reason="ngspice not installed")


@pytest.fixture
def design():
    return netlist.load(str(ROOT / "examples" / "demo_board.net"))


@pytest.mark.parametrize("standalone", [False, True])
def test_solver_agrees_with_ngspice(design, standalone):
    row = spice_check.compare(design, standalone, 20, "test")
    assert row["solved"] == row["rth_checked"] == 3
    assert row["floating"] > 0
    assert row["mismatches"] == []


@pytest.mark.parametrize("kind, change", [
    ("voltage", {"volts": 4.99}),
    ("thevenin", {"r_thevenin": 4700 * 1.01}),
    ("floating", {"volts": None}),
])
def test_a_wrong_solver_is_noticed(design, monkeypatch, kind, change):
    real = dcbias.solve

    def wrong(d, standalone=False):
        out = real(d, standalone=standalone)
        out["/SDA"] = dataclasses.replace(out["/SDA"], **change)
        return out

    monkeypatch.setattr(dcbias, "solve", wrong)
    row = spice_check.compare(design, False, 20, "test")
    assert [(m["net"], m["kind"]) for m in row["mismatches"]] == [("/SDA", kind)]
