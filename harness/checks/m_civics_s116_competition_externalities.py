"""Checks for src/data/items/civics/s116-competition-externalities.yaml (116 sprint: 公Cf-Ⅴ-1, Cf-Ⅴ-2, Cg-Ⅴ-1,
Cg-Ⅴ-2: one firm vs all firms raising prices, collusion, external costs and how government deals with them).

Only the computed keys are checked here (社會 rule, harness/README.md): q2 (change in the rental shops' total
revenue after a joint rent rise) and q4 (total external cost borne when the market runs by itself). The conceptual
items (q-turn, q-external, q1, q3, q5, q6, q7) are reviewed by the facts reviewer, and q8 is a written item.

Every number is parsed from BOTH stems (zh and en state the same amounts in the same units) and must agree;
keys are recomputed in exact Fractions, never read from item["answer"].
- q2: revenue = rent x bikes rented; change = after - before.
- q4: left to itself, the market produces every unit whose willingness to pay exceeds the PRIVATE cost (textbook
  framework accepted 2026-12-03: supply reflects the firm's own cost); residents bear (units) x (external cost).
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def _both(zh: str, en: str, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    mz, me = re.search(zh_pat, zh), re.search(en_pat, en)
    assert mz and me, (zh_pat, en_pat)
    vz = tuple(F(g) for g in mz.groups())
    ve = tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def ce_rental_revenue(item: dict) -> list[bool]:
    """q2: four shops at p0 renting q0 bikes, then jointly p1 renting q1; options are the change in total income."""
    zh, en = _stems(item)
    p0, q0 = _both(zh, en, r"租金(\d+)元，每天共租出(\d+)輛", r"charging (\d+) 元 a bike per day, and together rent out (\d+) bikes")
    p1, q1 = _both(zh, en, r"提高到(\d+)元後，每天共租出(\d+)輛", r"together to (\d+) 元, they rent out (\d+) bikes")
    change = p1 * q1 - p0 * q0

    def val_zh(o: str) -> F:
        if o == "不變":
            return F(0)
        m = re.fullmatch(r"([多少])(\d+)元", o)
        assert m, o
        return F(m.group(2)) * (1 if m.group(1) == "多" else -1)

    def val_en(o: str) -> F:
        if o == "No change":
            return F(0)
        m = re.fullmatch(r"(Up|Down) by (\d+) 元", o)
        assert m, o
        return F(m.group(2)) * (1 if m.group(1) == "Up" else -1)

    out = []
    for oz, oe in _opts(item):
        vz, ve = val_zh(oz), val_en(oe)
        assert vz == ve, (oz, oe)
        out.append(vz == change)
    return out


def ce_farm_external_total(item: dict) -> list[bool]:
    """q4: private cost and external cost per batch, willingness to pay per batch from the stem table."""
    zh, en = _stems(item)
    (cost,) = _both(zh, en, r"自己的成本都是(\d+)萬元", r"costs a farm (\d+) to raise")
    (ext,) = _both(zh, en, r"每批承擔(\d+)萬元的外部成本", r"external cost of (\d+) per batch")
    rows_zh = [(int(a), F(b)) for a, b in re.findall(r"(\d+)&(\d+)", zh)]
    rows_en = [(int(a), F(b)) for a, b in re.findall(r"(\d+)&(\d+)", en)]
    assert rows_zh and rows_zh == rows_en, (rows_zh, rows_en)
    assert [r[0] for r in rows_zh] == list(range(1, len(rows_zh) + 1))
    wtp = [w for _, w in rows_zh]
    assert all(w != cost for w in wtp), "a tie with the private cost would make the market quantity ambiguous"
    units = sum(1 for w in wtp if w > cost)
    total = units * ext
    out = []
    for oz, oe in _opts(item):
        vz = F(re.fullmatch(r"(\d+)萬元", oz).group(1))
        ve = F(re.fullmatch(r"(\d+)", oe).group(1))
        assert vz == ve, (oz, oe)
        out.append(vz == total)
    return out
