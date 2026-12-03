"""Checks for src/data/items/civics/s116-supply-demand.yaml (116 sprint: 公Bo-Ⅴ-1~6: willingness to pay and the
market demand curve, change in demand vs quantity demanded, willingness to sell and the market supply curve, change
in supply vs quantity supplied).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q-supply, q3,
q4, q7) are reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the keys are recomputed (never from item["answer"]), in exact Fractions, from numbers parsed in BOTH locales
(which must agree):
- a buyer buys a unit when its willingness to pay is at least the price (textbook rule taught in the chapter);
- a seller sells a unit when the price is at least its willingness to sell;
- a market quantity is the sum of every buyer's (seller's) quantity at the same price;
- a change caused by anything other than the good's own price (here: a new seller joining) is a change in supply,
  not in quantity supplied.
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


def _table(stem: str) -> list[tuple[F, ...]]:
    """Rows of the stem's \\begin{array} table below the \\hline, as Fractions."""
    m = re.search(r"\\hline(.*?)\\end\{array\}", stem, re.S)
    assert m, stem
    rows = []
    for raw in m.group(1).split(r"\\"):
        cells = [c.strip() for c in raw.split("&")]
        if cells == [""]:
            continue
        rows.append(tuple(_num(c) for c in cells))
    return rows


def _first_int(s: str) -> F:
    m = re.search(r"\d+", s)
    assert m, s
    return F(m.group(0))


def sd_wtp_bounds(item: dict) -> list[bool]:
    """q1: buys n_hi units at p_hi and n_lo units at p_lo (n_lo = n_hi + 1). Then units 1..n_hi have WTP >= p_hi, unit
    n_hi+1 has p_lo <= WTP < p_hi. Options: (1) unit 3 lies in [p_lo, p_hi); (2) unit 3 above unit 2 (contradicts
    'falls volume by volume'); (3) unit 2 below p_hi; (4) unit 1 exactly p_hi (not determined: only >= p_hi)."""
    zh, en = _stems(item)
    mz = re.findall(r"每本(\d+)元時，她會買(\d+)本", zh)
    me = re.findall(r"[Aa]t (\d+) 元 a volume she would buy (\d+)", en)
    assert len(mz) == 2 and len(me) == 2, (zh, en)
    pz = [(F(p), F(n)) for p, n in mz]
    pe = [(F(p), F(n)) for p, n in me]
    assert pz == pe, (pz, pe)
    (p_hi, n_hi), (p_lo, n_lo) = sorted(pz, reverse=True)
    assert p_hi > p_lo and n_lo == n_hi + 1
    assert "一本比一本低" in zh and "falls volume by volume" in en
    extra = int(n_lo)  # the unit bought only at the lower price
    lo, hi = p_lo, p_hi  # its WTP lies in [lo, hi)
    (o0z, o0e), (o1z, o1e), (o2z, o2e), (o3z, o3e) = _opts(item)
    # option 1: "unit k: at least a, below b"
    k0 = int(_first_int(o0z.split("本")[0]))
    a0, b0 = [F(x) for x in re.findall(r"(\d+)元", o0z)]
    assert (k0, a0, b0) == (int(_first_int(o0e)), *[F(x) for x in re.findall(r"(\d+) 元", o0e)])
    opt1 = k0 == extra and a0 == lo and b0 == hi
    # option 2: unit 3 higher than unit 2: impossible when WTP falls unit by unit
    assert "第3本" in o1z and "高於第2本" in o1z and "higher than the 2nd" in o1e
    opt2 = False
    # option 3: "unit 2 below p_hi": unit 2 <= n_hi was bought at p_hi, so its WTP >= p_hi
    k2 = int(_first_int(o2z.split("本")[0]))
    v2 = F(re.search(r"低於(\d+)元", o2z).group(1))
    assert v2 == F(re.search(r"below (\d+) 元", o2e).group(1))
    opt3 = not (k2 <= n_hi and v2 <= p_hi)
    # option 4: "unit 1 exactly p_hi": only WTP >= p_hi is known, so it is not determined
    assert "正好" in o3z and "exactly" in o3e
    opt4 = False
    return [opt1, opt2, opt3, opt4]


def sd_market_demand_change(item: dict) -> list[bool]:
    """q2: market quantity = sum of the two buyers' quantities at a price; key = Q(low price) - Q(high price)."""
    zh, en = _stems(item)
    tz, te = _table(zh), _table(en)
    assert tz == te, (tz, te)
    mz = re.search(r"由(\d+)元降到(\d+)元", zh)
    me = re.search(r"from (\d+) 元 to (\d+) 元", en)
    assert mz and me and mz.groups() == me.groups(), (zh, en)
    p_from, p_to = F(mz.group(1)), F(mz.group(2))
    market = {row[0]: sum(row[1:]) for row in tz}
    rise = market[p_to] - market[p_from]
    vals = []
    for oz, oe in _opts(item):
        vz, ve = _first_int(oz), _first_int(oe)
        assert vz == ve, (oz, oe)
        vals.append(vz)
    return [v == rise for v in vals]


def sd_wts_min_price(item: dict) -> list[bool]:
    """q5: the lowest price at which the k-th unit is sold is that unit's willingness to sell (price >= WTS)."""
    zh, en = _stems(item)
    wz = [F(x) for x in re.findall(r"(\d+)元", zh.split("依序是")[1].split("。")[0])]
    we = [F(x) for x in re.findall(r"(\d+) 元", en.split("bars is")[1].split(".")[0])]
    assert wz == we and len(wz) == 4, (wz, we)
    assert wz == sorted(wz), "willingness to sell should rise unit by unit"
    kz = int(re.search(r"賣出第(\d+)塊", zh).group(1))
    ke = {"1st": 1, "2nd": 2, "3rd": 3, "4th": 4}[re.search(r"sell a (\d+(?:st|nd|rd|th)) bar", en).group(1)]
    assert kz == ke
    need = wz[kz - 1]
    vals = []
    for oz, oe in _opts(item):
        vz, ve = _first_int(oz), _first_int(oe)
        assert vz == ve, (oz, oe)
        vals.append(vz)
    return [v == need for v in vals]


def sd_new_seller(item: dict) -> list[bool]:
    """q6: market quantity at price p after a new seller joins = A(p) + B(p) + C(p); a new seller is a change in a
    factor other than the good's own price, so it is a change in supply (supply rises), not in quantity supplied."""
    zh, en = _stems(item)
    tz, te = _table(zh), _table(en)
    assert tz == te, (tz, te)
    mz = re.search(r"丙攤在價格(\d+)元時每晚願意賣(\d+)支", zh)
    me = re.search(r"willing to sell (\d+) cobs a night at (\d+) 元", en)
    assert mz and me, (zh, en)
    p, c = F(mz.group(1)), F(mz.group(2))
    assert (c, p) == (F(me.group(1)), F(me.group(2)))
    mq = re.search(r"價格(\d+)元時，丙攤加入後", zh)
    assert mq and F(mq.group(1)) == p
    row = {r[0]: r[1:] for r in tz}[p]
    total = sum(row) + c
    kind_is_supply = True  # the price stays at p; the number of sellers changed
    out = []
    for oz, oe in _opts(item):
        vz, ve = _first_int(oz), _first_int(oe)
        assert vz == ve, (oz, oe)
        says_supply = oz.endswith("供給增加") and "供給量" not in oz
        assert says_supply == ("quantity supplied" not in oe and oe.endswith("supply rises")), (oz, oe)
        out.append(vz == total and says_supply == kind_is_supply)
    return out
