"""Checks for src/data/items/geography/s116-europe.yaml (116 sprint: 地Cf-Ⅴ-1~4).

Two items have computed keys (illustrative data):
- q1: a station's annual rainfall = the sum of its four seasons, the summer (6–8) share of it in %, and the
  climate the chapter's rule gives (winter season wettest and summer share under 10%: Mediterranean);
- q2: the tariff rate on the outside supplier above which the tariff-free member supplier is cheaper.
Every number is parsed from BOTH locales, which must agree, and the options' numbers are parsed from both
locales too. Everything is exact (Fractions); item["answer"] is never read. The other items are conceptual and
are checked by the facts reviewer.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

ROW = re.compile(r"\\text\{(\d+)–(\d+)\}&(\d+)")
NUM = re.compile(r"\d+(?:\.\d+)?")


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _option_pairs(item: dict) -> list[tuple[str, str]]:
    zh = item["text"]["zh-tw"]["options"]
    en = item["text"]["en"]["options"]
    assert len(zh) == len(en)
    return list(zip(zh, en))


def _nums(s: str) -> tuple[F, ...]:
    return tuple(F(x) for x in NUM.findall(s))


def _seasons(stem: str) -> dict[int, F]:
    body = stem.split(r"\hline", 1)[1]
    rows = {int(a): F(r) for a, _b, r in ROW.findall(body)}
    assert sorted(rows) == [3, 6, 9, 12], rows
    return rows


def eu_seasonal_rain(item: dict) -> list[bool]:
    """q1: (annual total, summer share %, climate) against each option."""
    zh, en = _stems(item)
    rz, re_ = _seasons(zh), _seasons(en)
    assert rz == re_, (rz, re_)
    total = sum(rz.values())
    share = rz[6] / total * 100
    wettest = max(rz, key=lambda k: rz[k])
    mediterranean = wettest == 12 and share < 10
    assert mediterranean
    out = []
    for oz, oe in _option_pairs(item):
        nz, ne = _nums(oz), _nums(oe)
        assert len(nz) == 2 and nz == ne, (oz, oe)
        med_z, med_e = "地中海型" in oz, "Mediterranean" in oe
        assert med_z == med_e, (oz, oe)
        out.append(nz[0] == total and nz[1] == share and med_z == mediterranean)
    return out


def eu_tariff_choice(item: dict) -> list[bool]:
    """q2: the tariff rate (in % of the outsider F's price) above which the member E's tariff-free price is
    cheaper: F * (1 + t/100) > E  <=>  t > (E - F) / F * 100."""
    zh, en = _stems(item)
    mz = re.search(r"戊國買，每公升(\d+)元，免關稅；向同盟外的己國買，每公升(\d+)元，另加關稅", zh)
    me = re.search(r"From country E, another member, it costs (\d+) 元 a litre with no tariff; from country F, "
                   r"outside the union, it costs (\d+) 元 a litre plus a tariff", en)
    assert mz and me, (mz, me)
    member, outside = (F(g) for g in mz.groups())
    assert (member, outside) == tuple(F(g) for g in me.groups())
    assert member > outside, (member, outside)
    threshold = (member - outside) / outside * 100
    out = []
    for oz, oe in _option_pairs(item):
        nz, ne = _nums(oz), _nums(oe)
        assert len(nz) == 1 and nz == ne, (oz, oe)
        out.append(nz[0] == threshold)
    return out
