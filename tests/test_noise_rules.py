"""Each false-positive fix, next to the real defect that must still be reported."""
import pytest

from kicad_review import checks, sexpr
from kicad_review.analysis import is_differential, is_supply_net
from kicad_review.netlist import Component, Design, Net, Pin


def board(*parts):
    """parts: (ref, value, [(pin name, type, net), ...]) or the same with a footprint at the end."""
    d = Design("t")
    for ref, value, pins, *fp in parts:
        c = Component(ref, value, footprint=fp[0] if fp else "", part=value)
        for i, (name, typ, net) in enumerate(pins, 1):
            p = Pin(ref, str(i), name, typ, net)
            c.pins[str(i)] = p
            d.nets.setdefault(net, Net(net)).nodes.append(p)
        d.components[ref] = c
    return d


def found(d, rule, severity=None):
    return [f for f in checks.run_all(d) if f.rule == rule and severity in (None, f.severity)]


def res(ref, a, b, value="10k"):
    return ref, value, [("~", "passive", a), ("~", "passive", b)]


def cap(ref, a, b="GND"):
    return ref, "1u", [("~", "passive", a), ("~", "passive", b)]


def header(ref, *nets):
    return ref, "Conn", [(f"Pin_{i}", "passive", n) for i, n in enumerate(nets)]


def test_gpio_is_not_the_victim_of_a_floating_net_but_the_receiver_is():
    d = board(("U1", "MCU", [("P4_5", "bidirectional", "RX_EN")]),
              ("U2", "RADIO", [("RX_EN", "input", "RX_EN")]), header("J1", "RX_EN"))
    assert [f.refs for f in found(d, "floating-signal-input")] == [["U2"]]


def test_test_point_does_not_drive_a_net():
    d = board(("U1", "ASIC", [("ADDR0", "input", "A0")]), ("TP1", "TestPoint", [("1", "passive", "A0")]))
    assert found(d, "floating-signal-input", "error")
    d = board(("U1", "ASIC", [("ADDR0", "input", "A0")]), header("J1", "A0"))
    assert not found(d, "floating-signal-input", "error")


def test_quad_spi_data_line_is_not_a_floating_strap():
    flash = ("U2", "W25Q80", [("WP", "bidirectional", "SPIFI_SIO2")])
    assert not found(board(flash, ("U1", "MCU", [("P3_5", "bidirectional", "SPIFI_SIO2")]), header("J1", "SPIFI_SIO2")),
                     "floating-signal-input")
    flash = ("U2", "W25Q80", [("WP", "bidirectional", "FLASH_WP")])
    assert found(board(flash, ("U1", "MCU", [("P3_5", "bidirectional", "FLASH_WP")]), header("J1", "FLASH_WP")),
                 "floating-signal-input")


def test_differential_minus_is_not_active_low():
    d = board(("U1", "RF", [("TX+", "input", "TXP"), ("TX-", "input", "TXN"), ("CS_N", "input", "CSN")]))
    pins = d.components["U1"].pins
    assert is_differential(d.components["U1"], pins["2"]) and not is_differential(d.components["U1"], pins["3"])


SD = [("CMD", "bidirectional", "SD_CMD"), ("DAT0", "bidirectional", "SD_DAT0")]


@pytest.mark.parametrize("pullups,expected", [
    ([], {"SD_CMD": "info", "SD_DAT0": "info"}),                                # whole bus relies on the controller
    ([res("R1", "SD_CMD", "+3V3")], {"SD_DAT0": "warning"}),                    # one line missed
    ([res("R1", "SD_CMD", "+3V3"), res("R2", "SD_DAT0", "PWR_SDCARD")], {}),    # switched supply counts as a rail
])
def test_sdio_pullups(pullups, expected):
    d = board(("U1", "MCU", SD), ("U3", "LOADSW", [("OUT", "power_out", "PWR_SDCARD")]), *pullups)
    assert is_supply_net(d, "PWR_SDCARD") and not is_supply_net(d, "SD_CMD")
    assert {f.nets[0]: f.severity for f in found(d, "sdio-missing-pullup")} == expected


def test_i2s_data_is_not_i2c():
    d = board(("U1", "MCU", [("P1", "bidirectional", "I2S0_RX_SDA")]), header("J1", "I2S0_RX_SDA"))
    assert not found(d, "i2c-missing-pullup")
    d = board(("U1", "MCU", [("P1", "bidirectional", "I2C1_SDA")]), header("J1", "I2C1_SDA"))
    assert found(d, "i2c-missing-pullup")


def test_open_drain_led_sink_needs_no_pullup():
    fpga = ("U1", "FPGA", [("RGB0", "open_collector", "N1")])
    assert not found(board(fpga, ("D1", "LED", [("K", "passive", "N1"), ("A", "passive", "+5V")])),
                     "open-drain-no-pullup")
    assert found(board(fpga, ("U2", "MCU", [("IN", "input", "N1")])), "open-drain-no-pullup")


@pytest.mark.parametrize("other,flagged", [("+5V_USBOTG", False), ("+5V0", True)])
def test_split_rail_is_about_spelling(other, flagged):
    d = board(res("R1", "+5V", "A"), res("R2", "+5V", "B"), res("R3", other, "A"), res("R4", other, "B"))
    assert bool(found(d, "split-rail")) is flagged


def test_stacked_core_domain_counts_as_decoupled_but_a_fed_rail_does_not():
    asic = ("U1", "ASIC", [("VDD1", "power_in", "VDD1_0"), ("VDD2", "power_in", "VDD2_0")])
    assert not found(board(asic, cap("C1", "VDD1_0", "VDD2_0")), "missing-decoupling")
    d = board(asic, cap("C1", "VDD1_0", "VDD2_0"), res("R1", "VDD1_0", "X"), res("R2", "VDD2_0", "Y"))
    assert len(found(d, "missing-decoupling")) == 2


def test_tvs_needs_no_decoupling_and_ic_does():
    pins = [("VDD", "power_in", "VBUS"), ("GND", "power_in", "GND")]
    assert not found(board(("U1", "TVS", pins)), "missing-decoupling")
    assert found(board(("U1", "MCU", pins)), "missing-decoupling")


def test_mistyped_gate_driver_output():
    q = ("Q1", "NMOS", [("G", "input", "GATE_H"), ("S", "passive", "GND")])
    assert not found(board(("U1", "BUCK", [("HDRV", "input", "GATE_H")]), q), "undriven-input-net")
    assert found(board(("U1", "BUCK", [("EN", "input", "GATE_H")]), q), "undriven-input-net")


def test_active_low_pulled_low_at_reset_without_any_connector():
    d = board(("U1", "MCU", [("P1_0", "bidirectional", "OE_N")]), ("U2", "BUF", [("~{OE}", "input", "OE_N")]),
              res("R1", "OE_N", "GND"))
    assert found(d, "active-low-asserted", "warning")


@pytest.mark.parametrize("text", ['(a (b "c)', "(a))", "(a", '(a "b'])
def test_malformed_input_is_rejected(text):
    with pytest.raises(ValueError):
        sexpr.loads(text)


def test_string_escapes():
    assert sexpr.loads(r'(a "x \"y\" \\ z\n" "")') == ["a", 'x "y" \\ z\n', ""]
