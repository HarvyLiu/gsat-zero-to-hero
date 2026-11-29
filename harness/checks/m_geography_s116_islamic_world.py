"""Checks for src/data/items/geography/s116-islamic-world.yaml (116 sprint: 地Ce-Ⅴ-1~4).

Two items have computed keys (illustrative data):
- q1: irrigation an oasis crop needs = its water need minus the local annual precipitation (all usable, as the
  stem assumes), and that irrigation as a percentage of the need;
- q2: years until an aquifer runs dry = storage / (pumping - recharge).
Every number is parsed from BOTH locales, which must agree, and the options' numbers are parsed from both
locales too. Everything is exact (Fractions); item["answer"] is never read. The other items are conceptual and
are checked by the facts reviewer.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

ROW = re.compile(r"(\d+)&(\d+(?:\.\d+)?)")
NUM = re.compile(r"\d+(?:\.\d+)?")


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _options(item: dict) -> list[tuple[F, ...]]:
    zh = item["text"]["zh-tw"]["options"]
    en = item["text"]["en"]["options"]
    out = []
    for oz, oe in zip(zh, en, strict=True):
        nz = tuple(F(x) for x in NUM.findall(oz))
        ne = tuple(F(x) for x in NUM.findall(oe))
        assert nz and nz == ne, (oz, oe)
        out.append(nz)
    return out


def _table(stem: str) -> list[tuple[int, F]]:
    body = stem.split(r"\hline", 1)[1]
    rows = [(int(m), F(p)) for m, p in ROW.findall(body)]
    months = [m for m, _ in rows]
    assert len(rows) >= 1 and len(set(months)) == len(months) and all(1 <= m <= 12 for m in months), rows
    return rows


def iw_oasis_irrigation(item: dict) -> list[bool]:
    """q1: which (irrigation needed, irrigation share of the need in %) pair matches the stem.
    irrigation = need - precipitation (all precipitation usable, as the stem assumes)."""
    zh, en = _stems(item)
    nz = re.search(r"相當於(\d+) mm的水深；當地年降水量只有(\d+) mm", zh)
    ne = re.search(r"equal to a depth of (\d+) mm; the local annual precipitation is only (\d+) mm", en)
    assert nz and ne, (nz, ne)
    need, rain = F(nz.group(1)), F(nz.group(2))
    assert (need, rain) == (F(ne.group(1)), F(ne.group(2))) and need > rain
    irrigation = need - rain
    share = irrigation / need * 100
    out = []
    for opt in _options(item):
        assert len(opt) == 2, opt
        out.append(opt[0] == irrigation and opt[1] == share)
    return out


def iw_aquifer_years(item: dict) -> list[bool]:
    """q2: years until the aquifer is empty = storage / (pumping - recharge)."""
    zh, en = _stems(item)
    sz = re.search(r"存有(\d+)單位", zh)
    rz = re.search(r"補注(\d+)單位", zh)
    pz = re.search(r"抽取(\d+)單位", zh)
    se = re.search(r"holds about (\d+) units", en)
    re_ = re.search(r"(\d+) units a year seep in", en)
    pe = re.search(r"pumps out (\d+) units", en)
    assert all((sz, rz, pz, se, re_, pe)), (sz, rz, pz, se, re_, pe)
    storage, recharge, pumping = F(sz.group(1)), F(rz.group(1)), F(pz.group(1))
    assert (storage, recharge, pumping) == (F(se.group(1)), F(re_.group(1)), F(pe.group(1)))
    assert pumping > recharge
    years = storage / (pumping - recharge)
    out = []
    for opt in _options(item):
        assert len(opt) == 1, opt
        out.append(opt[0] == years)
    return out
