"""Checks for src/data/items/geography/s116-landform-system.yaml (116 sprint: 地Bb-Ⅴ-1~4 and 田野實察（一）).

Only the two items with computed keys are checked here (the 社會 harness rule): q5 and q6 read a field-data
table of horizontal distance from the coast and height at four road junctions. The average gradient of a
stretch is its height difference divided by its horizontal distance (metres per kilometre, taken as a size,
uphill or downhill), computed with exact Fractions from the table in the stem, never from item["answer"]. The
table and the option numbers are parsed from BOTH locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

# One table row: \text{<site>}&<distance km>&<height m>
ROW = re.compile(r"\\text\{[^}]*\}&(\d+)&(\d+)")


def table_rows(item: dict) -> list[tuple[F, F]]:
    """(distance, height) rows of the stem's table, from both locales; they must agree."""
    zh = [(F(a), F(b)) for a, b in ROW.findall(item["text"]["zh-tw"]["stem"])]
    en = [(F(a), F(b)) for a, b in ROW.findall(item["text"]["en"]["stem"])]
    assert len(zh) == 4 and zh == en, (zh, en)
    dists = [d for d, _ in zh]
    assert dists == sorted(dists), "sites must run in order along the road"
    return zh


def gradients(rows: list[tuple[F, F]]) -> list[F]:
    """Average gradient (height change per km, as a size) of each stretch between consecutive sites."""
    return [abs(h1 - h0) / (d1 - d0) for (d0, h0), (d1, h1) in zip(rows, rows[1:])]


def lf_gentlest_stretch(item: dict) -> list[bool]:
    """Options: A–B, B–C, C–D, all three the same."""
    g = gradients(table_rows(item))
    lo = min(g)
    same = len(set(g)) == 1
    return [gi == lo and not same for gi in g] + [same]


def lf_gradient_ratio(item: dict) -> list[bool]:
    """q6 (single): gradient C–D divided by gradient A–B; options are "<n>倍" / "<n> times"."""
    g = gradients(table_rows(item))
    r = g[2] / g[0]
    truths = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"], strict=True):
        (vz,) = re.findall(r"(\d+)倍", oz)
        (ve,) = re.findall(r"(\d+) times", oe)
        assert vz == ve, (oz, oe)
        truths.append(F(vz) == r)
    return truths
