"""Causes of false alarms found by judging every clean-board finding, each next to a real defect that must stay."""
import pytest

from kicad_review import checks
from kicad_review.analysis import supply_pin_name
from test_noise_rules import board, cap, found, header, res


@pytest.mark.parametrize("name,supply", [
    ("PWR", True), ("PWR_IN", True), ("VCC", True), ("PWR_RET", False), ("PWR_RTN", False), ("PWR_GOOD", False),
    ("PWR_EN", False), ("PWRDN", False)])
def test_power_return_and_status_pins_are_not_supplies(name, supply):
    assert supply_pin_name(name) is supply


def module(**nets):
    return "U1", "Module", [(n, "input", net) for n, net in nets.items()]


def test_module_symbol_with_every_pin_an_input_can_still_drive():
    radio = ("U2", "RADIO", [("DIN", "input", "TXNET")])
    assert not found(board(module(MOSI="TXNET", MISO="B"), radio), "undriven-input-net")
    assert not found(board(module(MOSI="TXNET", MISO="B"), radio), "floating-signal-input")
    # an ordinary symbol: two inputs facing each other are still a fault, and so is a reset input on a module
    assert found(board(module(MOSI="TXNET", IRQ="B"), radio), "floating-signal-input")
    assert found(board(module(MOSI="A", MISO="B", RESET="NRST"), ("U2", "RADIO", [("RST", "input", "NRST")])),
                 "floating-signal-input")


def test_open_input_of_a_module_is_still_reported():
    d = board(module(MOSI="A", MISO="B", EN="unconnected-(U1-EN-Pad3)"), header("J1", "A", "B"))
    assert found(d, "floating-input")


def test_resistor_array_named_like_an_ic_is_not_one():
    pins = [("R1.1", "power_in", "+5V"), ("R1.2", "passive", "A"), ("R2.1", "passive", "B"), ("R2.2", "passive", "C")]
    assert not found(board(("U1", "R-array", pins)), "missing-decoupling")
    assert found(board(("U1", "TPS62130", pins)), "missing-decoupling")


def test_relay_contacts_are_not_supply_pins():
    pins = [("COIL+", "power_in", "+5V"), ("COIL-", "passive", "X"), ("COM", "power_in", "LINE"), ("NO", "passive", "Y")]
    assert not found(board(("K1", "Relay", pins)), "missing-decoupling")


def isolated(*extra, ret="VRTN"):
    return board(("U1", "BRICK", [("VIN", "power_in", "P48"), (ret, "power_in", "N48"), *extra]), cap("C1", "P48", "N48"),
                 res("R1", "P48", "X"), res("R2", "N48", "Y"))


def test_isolated_input_is_decoupled_across_its_own_pair():
    assert not found(isolated(), "missing-decoupling")
    assert found(isolated(("VSS", "power_in", "GND")), "missing-decoupling")
    assert found(isolated(ret="VDD2"), "missing-decoupling")


def test_unconnected_supply_pin_is_one_finding():
    d = board(("U1", "MUX", [("VCC", "power_in", "+5V"), ("VEE", "power_in", "Net-(U1-Pad7)")]), cap("C1", "+5V"))
    assert found(d, "unconnected-power-pin", "error")
    assert not found(d, "undriven-supply") and not found(d, "missing-decoupling")


@pytest.mark.parametrize("name,flagged", [("NC", False), ("VCC_B64_NC", False), ("PGOOD", False), ("CT", False),
                                          ("NCS", True), ("A0", True), ("SYNC", True)])
def test_pins_that_are_open_by_design(name, flagged):
    assert bool(found(board(("U1", "X", [(name, "input", None)])), "floating-input")) is flagged


def test_database_says_which_pins_may_float():
    assert not found(board(("U1", "FT230XS", [("~{RESET}", "input", None)])), "floating-input")
    assert found(board(("U1", "FT999", [("~{RESET}", "input", None)])), "floating-input")


def test_unfitted_part_has_no_open_pins():
    assert not found(board(("U1", "DNP", [("A0", "input", None)])), "floating-input")


def regulator(top, value="XREG", extra=()):
    return board(("U1", value, [("SW", "output", "SW"), ("FB", "input", "FB")]), ("L1", "10u", [("1", "passive", "SW"), ("2", "passive", "RAW")]),
                 res("R9", "RAW", "+3V3", "0.01"), res("R1", top, "FB", "30k"), res("R2", "FB", "GND"), *extra)


def test_feedback_after_a_current_sense_resistor():
    assert not found(regulator("+3V3"), "feedback-wrong-rail")
    assert found(regulator("+5V"), "feedback-wrong-rail")


def test_five_volt_tolerant_part():
    def mcu(value, rail):
        return board(("U1", value, [("VDD", "power_in", "+3V3"), ("PTA1", "input", "SIG")]), cap("C1", "+3V3"), res("R1", "SIG", rail))
    assert not found(mcu("MK20DX256", "+5V"), "bias-overvoltage")
    assert found(mcu("MK20DX256", "+12V"), "bias-overvoltage")
    assert found(mcu("MCU", "+5V"), "bias-overvoltage")


def test_unnamed_pin_is_not_taken_for_a_mains_pin():
    d = board(("U1", "OPAMP", [("~", "input", "SIG"), ("V+", "power_in", "+5V")]), cap("C1", "+5V"), res("R1", "SIG", "+12V"))
    assert found(d, "bias-overvoltage")


def test_scl_pin_used_as_plain_io():
    def mcu(net, pin2="LED_IN", typ="input"):
        return board(("U1", "MCU", [("SCL", "bidirectional", net)]), ("U2", "X", [(pin2, typ, net)]))
    assert not found(mcu("MOTOR_EN"), "i2c-missing-pullup")
    assert found(mcu("MOTOR_EN", "SCL", "bidirectional"), "i2c-missing-pullup")
    assert found(mcu("I2C_SCL"), "i2c-missing-pullup")
    assert not found(mcu("LED_SDA", "SDO", "output"), "i2c-missing-pullup")


def pair(n_rail, value="49.9"):
    return board(("U1", "RX", [("IN_P", "input", "CLK_P"), ("IN_N", "input", "CLK_N")]),
                 res("R1", "CLK_P", "+1V8", value), res("R2", "CLK_N", n_rail, value))


def test_differential_leg_is_not_active_low_but_a_grounded_leg_is_a_fault():
    assert not checks.run_all(pair("+1V8"))
    assert found(pair("GND"), "differential-leg-grounded", "error")
    assert not found(pair("GND", "10k"), "differential-leg-grounded")      # fail-safe bias


def test_rp2040_io_is_pulled_down_at_reset():
    def gate(value):
        return board(("U1", value, [("GPIO21", "bidirectional", "G")]),
                     ("Q1", "NMOS", [("G", "input", "G"), ("D", "passive", "D"), ("S", "passive", "GND")]))
    assert not found(gate("RP2040"), "gate-floating-at-reset")
    assert found(gate("OTHER"), "gate-floating-at-reset")
