"""Checks for src/data/items/civics/s116-state-and-government.yaml (116 sprint: 公Bd-Ⅴ-1, 公Be-Ⅴ-1, 公Be-Ⅴ-2:
the constitutional texts on sovereignty, democratic systems of government compared with Taiwan's, and central and
local government).

Only the computed key is checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q-territory,
q1, q3, q4, q5, q6) are reviewed by the facts reviewer, and q7 is a written item with a rubric.
How the key is recomputed (never from item["answer"]):
- A rule "at least p/q of all N members" (以上 counts the bound itself) needs the smallest whole number of
  people k with k >= N * p/q, i.e. ceil(N * p/q), in exact Fractions.
Numbers are parsed from both locales, which must agree; the fractions come from the statute wording in the stem
(三分之一 / one third, 二分之一 / one half) and are checked in both locales too.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction as F


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"], re.S)
    me = re.search(en_pat, item["text"]["en"]["stem"], re.S)
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def at_least(total: F, share: F) -> int:
    """Fewest whole people meeting 'at least share of total' (以上 includes the bound)."""
    return math.ceil(total * share)


def sg_no_confidence(item: dict) -> list[bool]:
    """q2: invented country B with N members; signatures >= 1/3 of N, passing votes >= 1/2 of N. Each option
    states a pair (signatures, yes votes); it is true when both equal the recomputed minimums."""
    (n,) = stem_numbers(item, r"議員總額為(\d+)人", r"parliament has (\d+) members")
    zh, en = item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]
    # the two fractions come from the quoted statute wording, in both locales
    assert "三分之一以上連署" in zh and "二分之一以上贊成" in zh, zh
    assert "at least one third of all members" in en and "at least one half of all members" in en, en
    sign, passing = at_least(n, F(1, 3)), at_least(n, F(1, 2))
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        pz = tuple(int(x) for x in re.findall(r"(\d+)人", oz))
        pe = tuple(int(x) for x in re.findall(r"(\d+) (?:signatures|yes votes)", oe))
        assert len(pz) == 2 and pz == pe, (oz, oe)
        out.append(pz == (sign, passing))
    return out
