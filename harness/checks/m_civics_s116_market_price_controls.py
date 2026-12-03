"""Checks for src/data/items/civics/s116-market-price-controls.yaml (116 sprint: 公Ce-Ⅴ-1~4: market price,
the market mechanism, economic efficiency and price controls).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q2, q4, q5,
q6) are reviewed by the facts reviewer, and q7 is a written item with a rubric.
How the keys are recomputed (never from item["answer"]), in exact Fractions, with numbers parsed from both locales,
which must agree:
- q-floor: a price floor binds only if it is above the equilibrium price; below it, nothing changes.
- q1: the equilibrium price lies where excess demand (quantity demanded - quantity supplied) changes sign.
- q3: in a discrete market, total surplus is the sum of (willingness to pay - willingness to sell) over the trades
  made; buyers are paired from the highest willingness to pay and sellers from the lowest. Under a ceiling only
  sellers with willingness to sell <= the ceiling sell, and the units go to the highest-paying buyers (the stem's
  assumption).
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def _num(s: str) -> F:
    return F(s.replace(",", ""))


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def mpc_floor_binding(item: dict) -> list[bool]:
    """q-floor: equilibrium price and quantity and a floor; does the floor bind?"""
    zh, en = _stems(item)
    mz = re.search(r"均衡價格是每杯([\d,]+)元，均衡數量是每天([\d,]+)杯。如果政府規定每杯不得低於([\d,]+)元", zh)
    me = re.search(r"equilibrium price is ([\d,]+) 元 a cup and the equilibrium quantity ([\d,]+) cups a day\. If government rules that a cup may not sell for less than ([\d,]+) 元", en)
    assert mz and me, (zh, en)
    pe, qe, floor = (_num(g) for g in mz.groups())
    assert (pe, qe, floor) == tuple(_num(g) for g in me.groups())
    binds = floor > pe
    (o0, _), (o1, o1e), (o2, _), (o3, _) = _opts(item)
    assert "超額供給" in o0 and "短缺" in o2 and "無謂損失" in o3
    # option 2 names the unchanged equilibrium: its numbers must be the stem's
    nums_zh = [_num(x) for x in re.findall(r"[\d,]+", o1)]
    nums_en = [_num(x) for x in re.findall(r"[\d,]+", o1e)]
    assert sorted(nums_zh) == sorted([pe, qe]) == sorted(nums_en), (o1, o1e)
    return [
        binds,  # a binding floor leaves goods unsold
        not binds,  # a floor at or below equilibrium changes nothing
        False,  # a floor never causes a shortage
        binds,  # only a binding floor cuts the quantity traded
    ]


def _table(stem: str) -> list[tuple[F, F, F]]:
    body = stem.split(r"\hline", 1)[1].split(r"\end{array}", 1)[0]
    rows = []
    for row in body.split(r"\\"):
        cells = [c.strip() for c in row.split("&")]
        if len(cells) == 3 and all(cells):
            rows.append(tuple(_num(c) for c in cells))
    return rows


def mpc_interval(item: dict) -> list[bool]:
    """q1: the price interval in which excess demand changes sign."""
    zh, en = _stems(item)
    tz, te = _table(zh), _table(en)
    assert tz == te and len(tz) == 4, (tz, te)
    prices = [r[0] for r in tz]
    assert prices == sorted(prices)
    excess = [qd - qs for _, qd, qs in tz]
    assert all(e != 0 for e in excess), "no row is an exact equilibrium in this item"
    # the interval (p_i, p_{i+1}) where excess demand turns from positive to negative
    flips = [i for i in range(3) if excess[i] > 0 > excess[i + 1]]
    assert len(flips) == 1
    i = flips[0]
    intervals = [(prices[0], prices[1]), (prices[1], prices[2]), (prices[2], prices[3])]
    opts = _opts(item)
    for k, (lo, hi) in enumerate(intervals):
        nz = [_num(x) for x in re.findall(r"[\d,]+", opts[k][0])]
        ne = [_num(x) for x in re.findall(r"[\d,]+", opts[k][1])]
        assert nz == ne == [lo, hi], (opts[k], lo, hi)
    assert [_num(x) for x in re.findall(r"[\d,]+", opts[3][0])] == [prices[3]]
    above_top = excess[3] > 0
    return [i == 0, i == 1, i == 2, above_top]


def _max_surplus(wtp: list[F], wta: list[F], ceiling: F | None = None) -> F:
    buyers = sorted(wtp, reverse=True)
    sellers = sorted(s for s in wta if ceiling is None or s <= ceiling)
    if ceiling is not None:
        buyers = [b for b in buyers if b >= ceiling] or []
    total = F(0)
    for b, s in zip(buyers, sellers):
        if b < s:
            break
        total += b - s
    return total


def mpc_discrete_ceiling(item: dict) -> list[bool]:
    """q3: fall in total surplus when a ceiling binds in a four-buyer, four-seller market."""
    zh, en = _stems(item)
    bz = re.search(r"願付價格分別是([\d,]+)、([\d,]+)、([\d,]+)、([\d,]+)元", zh)
    sz = re.search(r"願售價格分別是([\d,]+)、([\d,]+)、([\d,]+)、([\d,]+)元", zh)
    cz = re.search(r"不得超過([\d,]+)元", zh)
    be = re.search(r"willingness to pay of ([\d,]+), ([\d,]+), ([\d,]+) and ([\d,]+) 元", en)
    se = re.search(r"willingness to sell of ([\d,]+), ([\d,]+), ([\d,]+) and ([\d,]+) 元", en)
    ce = re.search(r"may sell for more than ([\d,]+) 元", en)
    assert bz and sz and cz and be and se and ce, (zh, en)
    wtp = [_num(g) for g in bz.groups()]
    wta = [_num(g) for g in sz.groups()]
    cap = _num(cz.group(1))
    assert wtp == [_num(g) for g in be.groups()] and wta == [_num(g) for g in se.groups()] and cap == _num(ce.group(1))
    free = _max_surplus(wtp, wta)
    capped = _max_surplus(wtp, wta, cap)
    loss = free - capped
    vals = []
    for oz, oe in _opts(item):
        vz = [_num(x) for x in re.findall(r"[\d,]+", oz)]
        ve = [_num(x) for x in re.findall(r"[\d,]+", oe)]
        assert len(vz) == 1 and vz == ve, (oz, oe)
        vals.append(vz[0])
    return [v == loss for v in vals]
