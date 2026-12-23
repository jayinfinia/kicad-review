"""Frozen copy of kicad_review/analysis.py at 95b9eb0, used only by seed_bugs.py.

The seeder decides where faults go with these helpers. If it used the live ones, every improvement to the analyser
would move the seeded faults and old and new scores would no longer be about the same boards. Do not edit.
"""
from __future__ import annotations

import re
from functools import lru_cache

from kicad_review.netlist import Component, Design, Net, Pin

_GND_RE = re.compile(r"^(GND\w*|\w*GND|VSS\w*|0V|EARTH|COM|AGND|DGND|PGND)$", re.I)
_PWR_RE = re.compile(r"^([+-]\d+(\.\d+)?V\d*|[+-]?\d+V\d+|VCC\w*|VDD\w*|VBUS\w*|VBAT\w*|VIN\w*|V\+|VEE\w*|"
                     r"\+?VPP\d*|VAA\w*|AVDD\w*|DVDD\w*|IOVDD\w*|VIO\w*|VREF\w*|VSYS\w*|\+?\d+V\d*_\w+)$", re.I)
_SUPPLY_PIN_RE = re.compile(r"^(V(CC|DD|BAT|BUS|IN|IO|DDA|DDIO|CCA|CCIO|CCINT|CCAUX|\+)\w*|AVDD\w*|DVDD\w*|IOVDD\w*|V\d\w*|PWR\w*|[+]?\d+V\d*)$", re.I)
_GND_PIN_RE = re.compile(r"^(GND\w*|\w*GND|VSS\w*|AGND|DGND|PGND|EP|PAD|0V)$", re.I)


def leaf(net: str) -> str:
    """'/sheet/+3V3' -> '+3V3'"""
    return net.rsplit("/", 1)[-1] if net else ""


@lru_cache(maxsize=None)
def is_ground(net: str | None) -> bool:
    return bool(net) and bool(_GND_RE.match(leaf(net)))


@lru_cache(maxsize=None)
def is_power(net: str | None) -> bool:
    return bool(net) and not is_ground(net) and bool(_PWR_RE.match(leaf(net)))


def is_unconnected(net: str | None) -> bool:
    return not net or leaf(net).startswith("unconnected-")


def rail_voltage(net: str | None) -> float | None:
    """'+3V3' -> 3.3, '+3.3V' -> 3.3, '+5V' -> 5, '+1V8' -> 1.8, '-12V' -> -12, 'VCC' -> None."""
    if not net:
        return None
    s = leaf(net).upper()
    m = re.match(r"^([+-]?)(\d+)V(\d+)", s) or re.match(r"^([+-]?)(\d+(?:\.\d+)?)V", s)
    if not m:
        m2 = re.match(r"^V(?:CC|DD|IN|BUS)?_?(\d+)V(\d*)$", s)
        if m2:
            return float(f"{m2.group(1)}.{m2.group(2) or 0}")
        return None
    sign = -1.0 if m.group(1) == "-" else 1.0
    if len(m.groups()) == 3 and m.group(3) is not None:
        return sign * float(f"{m.group(2)}.{m.group(3)}")
    return sign * float(m.group(2))


def supply_pin_name(name: str) -> bool:
    return bool(_SUPPLY_PIN_RE.match(name.lstrip("~/")))


def ground_pin_name(name: str) -> bool:
    return bool(_GND_PIN_RE.match(name.lstrip("~/")))


# ---- component classification ------------------------------------------------------

def is_capacitor(c: Component) -> bool:
    return c.prefix in ("C", "CP", "CV", "CT", "CE", "CA") and len(c.pins) == 2


def is_resistor(c: Component) -> bool:
    return c.prefix == "R" and len(c.pins) == 2


_CONNECTOR_PREFIXES = ("J", "P", "CONN", "X", "BUS", "CN", "SLOT")


_CONNECTOR_FP = re.compile(r"(Connector|PinHeader|PinSocket|Dsub|D-?SUB|USB_|Header|TerminalBlock|JST|Molex|"
                           r"IDC|BNC|SMA_|U\.FL|Jack|Banana|TestPoint)", re.I)


@lru_cache(maxsize=None)
def _is_connector(prefix: str, lib: str, part: str, footprint: str) -> bool:
    return prefix in _CONNECTOR_PREFIXES or prefix == "TP" or "conn" in lib.lower() \
        or "conn" in part.lower() or (prefix not in ("U", "IC") and bool(_CONNECTOR_FP.search(footprint or "")))


def is_connector(c: Component) -> bool:
    return _is_connector(c.prefix, c.lib, c.part, c.footprint)


def is_test_point(c: Component) -> bool:
    """A probe pad. Connector-like in the parts list, but it never drives or biases a net."""
    return c.prefix == "TP" or bool(re.search(r"test_?-?point", f"{c.part} {c.value} {c.footprint}", re.I))


def is_led(c: Component) -> bool:
    return c.prefix == "LED" or bool(re.search(r"(^|[_\-\s:])(RGB_?)?LED([_\-\s:]|$)", f"{c.part} {c.value} {c.footprint}", re.I))


def is_clamp(c: Component) -> bool:
    """ESD/TVS protection array: has a VCC pin, but draws no switching current that needs decoupling."""
    return bool(re.search(r"(^|[^A-Z])(TVS|ESD)([^A-Z]|$)|USBLC6|^TPD\d|PRTR5V0|SP05\d\d", f"{c.value} {c.part} {c.description}", re.I))


def is_supply_net(d: Design, net: str | None) -> bool:
    """A supply by name, or by function: some part's power pin sits on it (switched rails such as PWR_SDCARD)."""
    if not net or is_ground(net) or is_unconnected(net):
        return False
    if is_power(net):
        return True
    types = {p.base_type for p in d.pins_on(net)}
    if "power_out" in types:
        return True
    # Symbols sometimes type an enable as power_in, so a power input alone needs a bypass capacitor beside it.
    return "power_in" in types and any(
        is_capacitor(c) and is_ground((other_pin(c, p) or p).net)
        for p in d.pins_on(net) if (c := d.components.get(p.ref)))


def is_differential(c: Component, pin: Pin) -> bool:
    """True for the negative half of a differential pair (TXBBI-/TXBBI+, CLK_N/CLK_P), whose '-' or '_N'
    is not an active-low mark."""
    name = pin.name or ""
    for neg, poss in (("-", ("+",)), ("_N", ("_P",)), ("_n", ("_p",))):
        if name.endswith(neg):
            stem = name[: -len(neg)]
            return any((q.name or "") == stem + pos for q in c.pins.values() for pos in poss)
    return False


def is_ic(c: Component) -> bool:
    if is_connector(c):
        return False
    if c.prefix in ("U", "IC"):
        return True
    return c.prefix not in ("J", "P", "CONN", "X", "Y", "SW", "TP", "BT", "D", "LED", "Q", "F", "FB", "L", "K", "H", "MH") \
        and len(c.pins) >= 5 and any(p.base_type == "power_in" for p in c.pins.values())


def other_pin(c: Component, pin: Pin) -> Pin | None:
    for p in c.pins.values():
        if p is not pin:
            return p
    return None


_UNITS = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "μ": 1e-6, "m": 1e-3, "k": 1e3, "K": 1e3, "M": 1e6, "R": 1.0,
          "Ω": 1.0, "": 1.0}
_CAP_UNITS = {"P": 1e-12, "N": 1e-9, "U": 1e-6}   # upper case only counts next to an F: 100NF, 4.7UF
_INFIX = re.compile(r"(\d+)([pnuµμmkKMR])(\d+)")                       # 4k7, 2M2, 49R9
_SUFFIX = re.compile(r"(\d+(?:\.\d+)?)\s?(?:([PNU])F|([pnuµμmkKMRΩ])(?:F|H|Ω|[Oo]hms?)?)(?![A-Za-z])")


def _match_value(text: str, full: bool) -> float | None:
    find = "fullmatch" if full else "match"
    m = getattr(_INFIX, find)(text)
    if m:
        return float(f"{m.group(1)}.{m.group(3)}") * _UNITS[m.group(2)]
    m = getattr(_SUFFIX, find)(text)
    if m:
        return float(m.group(1)) * (_CAP_UNITS[m.group(2)] if m.group(2) else _UNITS[m.group(3)])
    return None


@lru_cache(maxsize=None)
def parse_value(s: str) -> float | None:
    """'4.7k' -> 4700, '4k7' -> 4700, '100n' -> 1e-7, '10K 1%' -> 10000, '1uF 10V' -> 1e-6.
    Also finds the value inside a part name: 'R_10k_0402' -> 10000, 'CC0402_100NF_16V' -> 1e-7."""
    if not s:
        return None
    s = s.strip().replace(",", ".")
    v = _match_value(s, full=False)
    if v is not None:
        return v
    m = re.match(r"\d+(?:\.\d+)?", s)
    if m:
        return float(m.group(0))
    # Inside a name only tokens with an explicit unit count, so package sizes (0402) and tolerances don't.
    for tok in re.split(r"[_\s/-]+", s):
        v = _match_value(tok, full=True)
        if v is not None:
            return v
    return None


def not_fitted(c: Component) -> bool:
    """Marked do-not-populate, by KiCad's DNP attribute or by the usual text in the value."""
    return c.dnp or bool(re.search(r"(^|[\s_/(,-])(DNP|DNI|DNF|DNM)($|[\s_/),-])", c.value or "", re.I))


def as_fitted(d: Design) -> Design:
    """The board as assembled: passives marked do-not-populate are open circuits, so drop them."""
    gone = {c.ref for c in d.components.values() if len(c.pins) == 2 and not_fitted(c)}
    if not gone:
        return d
    out = Design(d.name, {r: c for r, c in d.components.items() if r not in gone}, raw=d.raw)
    out.nets = {n: Net(n, net.code, [p for p in net.nodes if p.ref not in gone]) for n, net in d.nets.items()}
    return out


def supply_voltage(d: Design, net: str) -> float | None:
    """Voltage of a rail, also when the name only contains it (M2_3V3) and a power pin confirms it is a supply."""
    if is_power(net):
        return rail_voltage(net)
    m = re.search(r"(?:^|[_+-])(\d+)V(\d*)(?:$|_)", leaf(net), re.I)
    if m and is_supply_net(d, net):
        return float(f"{m.group(1)}.{m.group(2) or 0}")
    return None


def cap_voltage_rating(c: Component) -> float | None:
    for k in ("Voltage", "voltage", "Rating", "V"):
        if k in c.fields:
            m = re.search(r"(\d+(?:\.\d+)?)\s*V", c.fields[k])
            if m:
                return float(m.group(1))
    m = re.search(r"(\d+(?:\.\d+)?)\s*V\b", c.value)
    return float(m.group(1)) if m else None


def ic_supply_rails(d: Design, c: Component) -> set[str]:
    return {p.net for p in c.pins.values()
            if p.base_type == "power_in" and p.net and not is_ground(p.net) and not is_unconnected(p.net)}


def fmt_value(v: float) -> str:
    for unit, mul in (("M", 1e6), ("k", 1e3), ("", 1)):
        if abs(v) >= mul:
            return f"{v / mul:g}{unit}"
    return f"{v:g}"
