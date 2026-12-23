"""Causes of missed pull-up faults, found on the fresh boards: values, pin names and unfitted parts."""
import pytest

from kicad_review import dcbias, netlist
from kicad_review.analysis import as_fitted, not_fitted, parse_value, supply_voltage
from test_noise_rules import board, cap, found, header, res


@pytest.mark.parametrize("text,value", [
    ("R_10k_0402", 10e3), ("R_2k2_0402", 2200), ("R_0R_0402", 0), ("R_49R9_0402", 49.9),
    ("R0402_4K7_1%_0.0625W_100PPM", 4700), ("R0402_0R_JUMPER", 0), ("CC0402_100NF_16V_10%_X7R", 100e-9),
    ("CC0402_4.7UF_6.3V", 4.7e-6), ("C_1u_25V_0402", 1e-6), ("10UF", 10e-6), ("10 k", 10e3), ("0R", 0),
    ("100", 100), ("10kΩ", 10e3), ("R_0402", None), ("DNP", None), ("R", None)])
def test_values_inside_part_names(text, value):
    assert parse_value(text) == (None if value is None else pytest.approx(value))


def reset_board(resistor):
    return board(("U1", "MCU", [("~{RESET}", "input", "NRST"), ("VDD", "power_in", "+3V3")]), cap("C1", "+3V3"), resistor)


def test_long_resistor_names_reach_the_solver():
    assert not found(reset_board(res("R1", "NRST", "+3V3", "R_10k_0402")), "active-low-asserted")
    assert found(reset_board(res("R1", "NRST", "GND", "R_10k_0402")), "active-low-asserted", "error")
    assert found(reset_board(res("R1", "NRST", "+12V", "R0402_10K_1%")), "bias-overvoltage", "error")


def test_zero_ohm_link_is_a_short_and_unreadable_value_still_biases():
    assert dcbias.solve(reset_board(res("R1", "NRST", "+3V3", "0R")))["NRST"].volts == pytest.approx(3.3)
    assert dcbias.solve(reset_board(res("R1", "NRST", "+3V3", "R")))["NRST"].volts == pytest.approx(3.3)


def test_unfitted_pullup_does_not_count():
    d = reset_board(res("R1", "NRST", "+3V3", "10k DNP"))
    assert not_fitted(d.components["R1"]) and found(d, "floating-input")
    assert "R1" in d.components and "R1" not in as_fitted(d).components      # the input design is left alone
    d = reset_board(res("R1", "NRST", "+3V3"))
    assert not found(d, "floating-input")
    d.components["R1"].dnp = True
    assert found(d, "floating-input")


NET = '''(export (version "E") (design)
 (components (comp (ref "U1") (value "X") (libsource (lib "l") (part "p")) (property (name "dnp"))))
 (libparts (libpart (lib "l") (part "p") (pins (pin (num "1") (name "~{{RESET}}") (type "input"))
   (pin (num "2") (name "GPIO_2") (type "bidirectional")))))
 (nets (net (code "1") (name "A") (node (ref "U1") (pin "1") (pinfunction "{0}") (pintype "input")))
       (net (code "2") (name "B") (node (ref "U1") (pin "2") (pinfunction "{1}") (pintype "bidirectional")))))'''


@pytest.mark.parametrize("names", [("~{RESET}", "GPIO_2"), ("~{RESET}_1", "GPIO_2_2")])
def test_kicad10_pin_number_suffix_and_dnp_attribute(names):
    d = netlist.parse(NET.format(*names))
    c = d.components["U1"]
    assert [p.name for p in c.pins.values()] == ["~{RESET}", "GPIO_2"] and c.dnp


def test_rail_voltage_from_a_supply_net_only():
    d = board(("U1", "MCU", [("VDD", "power_in", "M2_3V3"), ("EN", "input", "EN_3V3")]), cap("C1", "M2_3V3"))
    assert supply_voltage(d, "M2_3V3") == 3.3 and supply_voltage(d, "EN_3V3") is None


def test_i2c_pullup_behind_a_series_resistor():
    parts = [("U1", "MCU", [("P1", "bidirectional", "SCL_A")]), res("R1", "SCL_A", "SCL_B", "33R"), header("J1", "SCL_B")]
    assert found(board(*parts), "i2c-missing-pullup")
    assert not found(board(*parts, res("R2", "SCL_B", "+3V3", "2k2")), "i2c-missing-pullup")


def test_feedback_divider_without_a_top_resistor():
    reg = ("U1", "BUCK", [("FB", "input", "FB1"), ("SW", "power_out", "LX")])
    assert found(board(reg, res("R1", "FB1", "GND")), "feedback-open-top")
    assert not found(board(reg, res("R1", "FB1", "GND"), res("R2", "FB1", "VOUT")), "feedback-open-top")


def test_status_led_pin_needs_a_resistor_but_led_driver_does_not():
    led = ("D1", "LED", [("K", "passive", "N1"), ("A", "passive", "+3V3")])
    assert found(board(("U1", "MCU", [("LED_nACT", "open_collector", "N1")]), led), "led-no-current-limit")
    assert not found(board(("U1", "LED_Driver", [("LED0", "open_collector", "N1")]), led), "led-no-current-limit")


def test_repeated_floating_gates_are_one_finding_naming_every_part():
    fets = [(f"Q{i}", "NMOS", [("G", "input", f"EN{i}"), ("S", "passive", "GND")]) for i in range(8)]
    fpga = ("U1", "FPGA", [(f"IO{i}", "bidirectional", f"EN{i}") for i in range(8)])
    (f,) = found(board(fpga, *fets), "gate-floating-at-reset")
    assert len(f.refs) == len(f.nets) == 8


def test_esd_clamp_does_not_hold_a_net():
    d = board(("U1", "MCU", [("~{RESET}", "input", "NRST"), ("VDD", "power_in", "+3V3")]), cap("C1", "+3V3"),
              ("D1", "TPD1E0B04", [("K", "passive", "NRST"), ("A", "passive", "GND")]), res("R1", "NRST", "GND"))
    assert found(d, "active-low-asserted")
