"""Checks for src/data/items/geography/s116-global-south.yaml (116 sprint: 地Ch-Ⅴ-1~5).

One item has a computed key (illustrative data):
- q4: two countries with different copper shares; after a copper price fall, how many percentage points larger
  the fall in B's export income is than C's (share x fall for each; volumes and other income unchanged).
Every number is parsed from BOTH locales, which must agree, and the options' numbers are parsed from both
locales too. Everything is exact (Fractions); item["answer"] is never read. The other items are conceptual and
are checked by the facts reviewer.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

NUM = re.compile(r"\d+(?:\.\d+)?")


def _options(item: dict) -> list[F]:
    """The single number in each option, from both locales (they must agree)."""
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"], strict=True):
        nz = [F(x) for x in NUM.findall(oz)]
        ne = [F(x) for x in NUM.findall(oe)]
        assert len(nz) == 1 and nz == ne, (oz, oe)
        out.append(nz[0])
    return out


def gs_export_price(item: dict) -> list[bool]:
    """q4: copper earns `b`% of B's export income and `c`% of C's; its price falls `fall`%, all else unchanged.
    Each country's income falls by share * fall/100 percent of its former income; the key is the difference
    B - C in percentage points."""
    zh = item["text"]["zh-tw"]["stem"]
    en = item["text"]["en"]["stem"]
    mz = re.search(r"乙國的出口收入有(\d+)%來自銅礦；丙國的出口分散在五種產品，銅礦只占(\d+)%。"
                   r"某年銅的國際價格下跌(\d+)%", zh)
    me = re.search(r"(\d+)% of country B's export income comes from copper; country C's exports are spread over "
                   r"five products, with copper only (\d+)%\. One year the world price of copper falls (\d+)%", en)
    assert mz and me, (mz, me)
    vz = tuple(F(g) for g in mz.groups())
    ve = tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    b, c, fall = vz
    assert 0 < c < b <= 100 and 0 < fall < 100, vz
    diff = b * fall / 100 - c * fall / 100
    return [opt == diff for opt in _options(item)]
