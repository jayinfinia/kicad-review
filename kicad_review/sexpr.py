"""Minimal S-expression reader/writer for KiCad files (netlists, schematics).

KiCad's format is simple: parenthesised lists of atoms and double-quoted strings.
We keep atoms as Python str; quoted strings are returned as `QStr` so that the
writer can round-trip them faithfully.
"""
from __future__ import annotations

import re


class QStr(str):
    """A string that was double-quoted in the source."""


_TOKEN = re.compile(r'\s+|([()])|"((?:[^"\\]|\\.)*)"|([^\s()"]+)', re.S)
_ESCAPE = re.compile(r"\\(.)", re.S)
_ESCAPES = {"n": "\n", "t": "\t"}


def _unescape(m: re.Match) -> str:
    return _ESCAPES.get(m.group(1), m.group(1))


def loads(text: str):
    stack: list[list] = [[]]
    pos = 0
    for m in _TOKEN.finditer(text):
        if m.start() != pos:
            break
        pos = m.end()
        kind = m.lastindex
        if kind == 1:
            if m.group(1) == "(":
                stack.append([])
            elif len(stack) == 1:
                raise ValueError("unbalanced parentheses")
            else:
                done = stack.pop()
                stack[-1].append(done)
        elif kind == 2:
            s = m.group(2)
            stack[-1].append(QStr(_ESCAPE.sub(_unescape, s) if "\\" in s else s))
        elif kind == 3:
            stack[-1].append(m.group(3))
    if pos != len(text):
        raise ValueError(f"unterminated string at offset {pos}")
    if len(stack) != 1:
        raise ValueError("unbalanced parentheses")
    return stack[0][0] if len(stack[0]) == 1 else stack[0]


def _atom(x) -> str:
    if isinstance(x, QStr) or (isinstance(x, str) and (x == "" or any(c in x for c in ' ()"\n\t'))):
        return '"' + str(x).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    return str(x)


def dumps(expr, indent: int = 0) -> str:
    if not isinstance(expr, list):
        return _atom(expr)
    if all(not isinstance(e, list) for e in expr):
        return "(" + " ".join(_atom(e) for e in expr) + ")"
    pad = "  " * (indent + 1)
    parts = []
    for e in expr:
        parts.append(dumps(e, indent + 1) if isinstance(e, list) else _atom(e))
    head = []
    while parts and not isinstance(expr[len(head)], list):
        head.append(parts.pop(0))
    return "(" + " ".join(head) + "".join("\n" + pad + p for p in parts) + ")"


def find(expr, key):
    """First child list whose head is `key`."""
    for e in expr:
        if isinstance(e, list) and e and e[0] == key:
            return e
    return None


def find_all(expr, key):
    return [e for e in expr if isinstance(e, list) and e and e[0] == key]


def value(expr, key, default=None):
    f = find(expr, key)
    return str(f[1]) if f is not None and len(f) > 1 else default
