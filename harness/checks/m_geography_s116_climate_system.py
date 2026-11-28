"""Checks for src/data/items/geography/s116-climate-system.yaml (116 sprint: 地Ba-Ⅴ-1~5).

Only q1 has a computed key: the annual temperature range and the annual precipitation of a station, read from
the 12-row table in the stem (illustrative data). The table is parsed from BOTH locales, which must agree, and
each option's two numbers are parsed from both locales too. Everything is exact (Fractions); item["answer"] is
never read. The other items are conceptual and are checked by the facts reviewer.

Definitions used (as the chapter teaches them):
- annual range = mean of the warmest month minus mean of the coldest month;
- annual precipitation = the sum of the 12 monthly totals.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

ROW = re.compile(r"(\d+)&(-?\d+(?:\.\d+)?)&(\d+(?:\.\d+)?)")
NUM = re.compile(r"\d+(?:\.\d+)?")


def _table(stem: str) -> list[tuple[int, F, F]]:
    rows = [(int(m), F(t), F(p)) for m, t, p in ROW.findall(stem)]
    assert [r[0] for r in rows] == list(range(1, 13)), rows
    return rows


def _option_pairs(item: dict) -> list[tuple[F, F]]:
    zh = item["text"]["zh-tw"]["options"]
    en = item["text"]["en"]["options"]
    out = []
    for oz, oe in zip(zh, en, strict=True):
        nz = tuple(F(x) for x in NUM.findall(oz))
        ne = tuple(F(x) for x in NUM.findall(oe))
        assert len(nz) == 2 and nz == ne, (oz, oe)
        out.append(nz)
    return out


def cs_range_and_total(item: dict) -> list[bool]:
    """q1: which (annual range, annual precipitation) pair matches the table."""
    tz = _table(item["text"]["zh-tw"]["stem"])
    te = _table(item["text"]["en"]["stem"])
    assert tz == te, (tz, te)
    temps = [t for _, t, _ in tz]
    rng = max(temps) - min(temps)
    total = sum((p for _, _, p in tz), F(0))
    return [r == rng and p == total for r, p in _option_pairs(item)]
