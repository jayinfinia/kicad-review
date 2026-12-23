"""An open-drain output needs a pull-up only when something reads its voltage."""
import pytest

from test_noise_rules import board, found, header, res

RULE = "open-drain-no-pullup"


def oc(net="N", value="CHIP", name="OUT"):
    return "U1", value, [(name, "open_collector", net)]


def two(ref, value, a, b):
    return ref, value, [("1", "passive", a), ("2", "passive", b)]


READER = ("U2", "MCU", [("IO", "input", "N")])
GATE = ("Q1", "PMOS", [("G", "input", "G"), ("D", "passive", "D"), ("S", "passive", "V")])


@pytest.mark.parametrize("parts", [
    [READER],
    [("STM1", "MCU", [("PB10", "input", "N")])],            # a chip whose reference is not U or IC
    [READER, two("C1", "1n", "N", "GND")],
    [header("J1", "N")],
    [res("R1", "N", "G", "1k"), GATE],
    [oc(value="ULN2803"), READER],                          # a driver chip used as a logic output
])
def test_output_that_is_read_still_needs_a_pullup(parts):
    parts = parts if parts[0][0] == "U1" else [oc(), *parts]
    assert found(board(*parts), RULE)


@pytest.mark.parametrize("parts", [
    [("TP1", "TestPoint", [("1", "passive", "N")])],                                # nobody reads it
    [res("R1", "N", "GND", "90k")],                                                 # setting resistor
    [two("L1", "68uH", "N", "X"), two("D1", "SS14", "N", "+12V")],                  # switching regulator
    [("J1", "MotorJST", [("Pin_1", "passive", "N")])],
    [res("R1", "N", "X", "180"), res("R2", "X", "+5V", "0.39"), READER],            # pulled up in two steps
])
def test_output_without_a_reader_or_with_a_load_does_not(parts):
    assert not found(board(oc(), *parts), RULE)


def test_relay_driver_output_to_a_plug():
    assert not found(board(oc(value="ULN2803"), header("J1", "N")), RULE)
    assert found(board(oc(value="LM393"), header("J1", "N")), RULE)
