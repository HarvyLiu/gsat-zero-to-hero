"""Checks for src/data/items/geography/s116-cities.yaml (116 sprint: 地Be-Ⅴ-1~4: urbanisation, rank-size on
log axes and primate cities, bid-rent and land use, urban functions).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q2, q5, q6) are
reviewed by the facts reviewer. How the keys are recomputed (never from item["answer"]):
- Rank-size rule: P_n = P_1 / n (exact Fractions), so P_1 = k * P_k from any known rank k.
- Log-log shape: the slope of the segment from rank n to n+1 is log10(P_{n+1}/P_n) / log10((n+1)/n).
  Logs are irrational, so slopes are floats; the shape is read from their order: strictly rising
  slopes = concave up, strictly falling = concave down, all -1 = the rule's straight line.
- Primacy: the ratio P_1 / P_2 (2 under the rule); the most primate country has the largest ratio.
- Bid-rent: R = a - b d for each use; a use whose R is below 0 does not bid; the highest bid wins.
- Urbanisation: urban share = urban population / total population (exact Fractions).
Populations are parsed from both locales, which must agree: the zh stems count in 萬 (10,000 people)
and the en stems in millions (x 100), except q3, whose en stem keeps the 10,000 unit.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction as F

NUM = r"\d+(?:\.\d+)?"
ORDINAL = {"second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6}


def nums(text: str) -> list[F]:
    """Every number in a text, in order, as exact Fractions."""
    return [F(x) for x in re.findall(NUM, text)]


def zh_stem(item: dict) -> str:
    return item["text"]["zh-tw"]["stem"]


def en_stem(item: dict) -> str:
    return item["text"]["en"]["stem"]


def million_to_wan(values: list[F]) -> list[F]:
    """1 million = 100 x 10,000 people."""
    return [v * 100 for v in values]


def option_wan(item: dict) -> list[F]:
    """The population in each option: zh in 萬, en in millions; they must agree."""
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        (vz,), (ve,) = nums(oz), million_to_wan(nums(oe))
        assert vz == ve, (oz, oe)
        out.append(vz)
    return out


def rank_size(p1: F, n: int) -> F:
    """Population of the nth city under the rank-size rule."""
    return F(p1) / n


def slopes(pops: list[F]) -> list[float]:
    """Log-log slopes between consecutive ranks 1, 2, 3, ..."""
    return [
        math.log10(pops[i + 1] / pops[i]) / math.log10(F(i + 2, i + 1))
        for i in range(len(pops) - 1)
    ]


def shape(pops: list[F]) -> str:
    s = slopes(pops)
    if any(x > 0 for x in s):
        return "rising"
    if all(abs(x + 1) < 1e-9 for x in s):
        return "straight"
    if all(b > a for a, b in zip(s, s[1:])):
        return "concave up"
    if all(b < a for a, b in zip(s, s[1:])):
        return "concave down"
    return "mixed"


# --- rank-size ------------------------------------------------------------------------------------


def ct_turn_third_city(item: dict) -> list[bool]:
    """q-turn: the largest city and the rank asked; the rule gives P_1 / n."""
    mz = re.search(r"最大的都市有(\d+)萬人。第(\d+)大", zh_stem(item))
    me = re.search(rf"largest city has ({NUM}) million.*?its (\w+)-largest", en_stem(item))
    assert mz and me
    p1, n = F(mz[1]), int(mz[2])
    assert p1 == F(me[1]) * 100 and n == ORDINAL[me[2]], (mz.groups(), me.groups())
    key = rank_size(p1, n)
    return [v == key for v in option_wan(item)]


def ct_rank_size_sixth(item: dict) -> list[bool]:
    """q1: rank k has P_k, so P_1 = k * P_k; the key is P_1 / m for the rank m asked."""
    mz = re.search(r"第(\d+)大的都市有(\d+)萬人。第(\d+)大", zh_stem(item))
    me = re.search(rf"its (\w+)-largest city has ({NUM}) million people\. About how many people live in its (\w+)-largest", en_stem(item))
    assert mz and me
    k, pk, m = int(mz[1]), F(mz[2]), int(mz[3])
    assert (k, pk, m) == (ORDINAL[me[1]], F(me[2]) * 100, ORDINAL[me[3]]), (mz.groups(), me.groups())
    p1 = k * pk
    key = rank_size(p1, m)
    assert p1 == 480 and key == 80  # the explain's 480 and 80 (萬)
    return [v == key for v in option_wan(item)]


def ct_shape_primate(item: dict) -> list[bool]:
    """q-shape: country B's six cities. Options: concave up with a steep first drop; concave down;
    straight line of slope -1; rising."""
    mz = re.search(r"最大的都市有(\d+)萬人，第2到第6大的都市依序是(.*?)人。", zh_stem(item))
    me = re.search(rf"largest city has ({NUM}) million people, and its second to sixth largest have (.*?)\. Plot", en_stem(item))
    assert mz and me
    pz = [F(mz[1])] + nums(mz[2])
    pe = million_to_wan([F(me[1])] + nums(me[2]))
    assert pz == pe and len(pz) == 6, (pz, pe)
    s = slopes(pz)
    # the slopes quoted in the explain and in the chapter
    assert [round(x, 2) for x in s] == [-2.32, -0.71, -0.63, -0.57, -0.52], s
    kind = shape(pz)
    steep_first = s[0] < -1 < s[1]
    return [kind == "concave up" and steep_first, kind == "concave down", kind == "straight", kind == "rising"]


def ct_primacy_ratio(item: dict) -> list[bool]:
    """q3: four countries' P_1 and P_2 from the stem tables; the key is the largest P_1 / P_2, which must
    be far above the rule's 2 while the others stay near it."""
    rz = [(F(a), F(b)) for a, b in re.findall(r"\\text\{[^}]\}&(\d+)&(\d+)", zh_stem(item))]
    re_ = [(F(a), F(b)) for a, b in re.findall(r"\\text\{[A-D]\}&(\d+)&(\d+)", en_stem(item))]
    assert rz == re_ and len(rz) == 4, (rz, re_)
    ratios = [a / b for a, b in rz]
    best = max(range(4), key=lambda i: ratios[i])
    others = [r for i, r in enumerate(ratios) if i != best]
    assert ratios[best] == 6 and all(abs(r - 2) < F(1, 4) for r in others), ratios
    return [i == best for i in range(4)]


# --- bid-rent -------------------------------------------------------------------------------------


def bid_lines(stem: str) -> list[tuple[F, F]]:
    """Each R = a - b d in a stem (b omitted means 1)."""
    return [(F(a), F(b) if b else F(1)) for a, b in re.findall(r"R=(\d+)-(\d*)d", stem)]


def ct_bid_rent_use(item: dict) -> list[bool]:
    """q4: commerce, housing and farming lines and a distance; options: commerce, housing, farming wins,
    all three equal."""
    lz, le = bid_lines(zh_stem(item)), bid_lines(en_stem(item))
    assert lz == le and len(lz) == 3, (lz, le)
    dz = re.search(r"離市中心(\d+)公里處", zh_stem(item))
    de = re.search(r"land (\d+) kilometres from", en_stem(item))
    assert dz and de and dz[1] == de[1]
    d = F(dz[1])
    bids = [a - b * d for a, b in lz]
    assert bids == [-30, 10, 12], bids  # the explain's values
    valid = [x if x >= 0 else None for x in bids]
    top = max(x for x in valid if x is not None)
    winners = [i for i, x in enumerate(valid) if x == top]
    all_equal = len(set(bids)) == 1
    return [winners == [0], winners == [1], winners == [2], all_equal]


# --- urbanisation ---------------------------------------------------------------------------------


def ct_urban_share(item: dict) -> list[bool]:
    """q7: total and urban population in years A and B. Options: B more urban people but lower share;
    B more and higher; equal shares; A more urban people and higher share."""
    mz = re.search(r"甲年的總人口是(\d+)萬人，其中都市人口(\d+)萬人；乙年的總人口是(\d+)萬人，其中都市人口(\d+)萬人", zh_stem(item))
    me = re.search(rf"total population of ({NUM}) million, of whom ({NUM}) million.*?total was ({NUM}) million, of whom ({NUM}) million", en_stem(item))
    assert mz and me
    tz = [F(g) for g in mz.groups()]
    te = million_to_wan([F(g) for g in me.groups()])
    assert tz == te, (tz, te)
    ta, ua, tb, ub = tz
    sa, sb = ua / ta, ub / tb
    assert (sa, sb) == (F(60, 100), F(55, 100)), (sa, sb)  # the explain's 60% and 55%
    return [ub > ua and sb < sa, ub > ua and sb > sa, sa == sb, ua > ub and sa > sb]


# --- drawing item ---------------------------------------------------------------------------------


def ct_draw_primate(item: dict) -> bool:
    """q8 (mixed): country D's five cities must plot concave up with a steep first drop and P_1/P_2 = 4;
    the rubric and model must ask for that shape and for the two keywords."""
    mz = re.search(r"人口依序是(.*?)人。", zh_stem(item))
    me = re.search(r"cities have (.*?) people\. Trace", en_stem(item))
    assert mz and me
    pz, pe = nums(mz[1]), million_to_wan(nums(me[1]))
    assert pz == pe and len(pz) == 5, (pz, pe)
    s = slopes(pz)
    assert [round(x, 2) for x in s] == [-2.0, -1.0, -0.78, -0.6], s  # the explain's slopes
    crit = {c["id"]: c["text"] for c in item["rubric"]["criteria"]}
    mzh, men = item["model"]["zh-tw"], item["model"]["en"]
    return bool(
        shape(pz) == "concave up"
        and s[0] < -1
        and pz[0] / pz[1] == 4
        and "凹口向上" in crit["shape"]["zh-tw"] and "concave up" in crit["shape"]["en"]
        and "凹口向下" in crit["shape"]["zh-tw"] and "concave-down" in crit["shape"]["en"]
        and "殖民地式" in crit["economy"]["zh-tw"] and "colonial" in crit["economy"]["en"]
        and "假性都市化" in crit["phenomenon"]["zh-tw"] and "pseudo-urbanisation" in crit["phenomenon"]["en"]
        and "凹口向上" in mzh and "殖民地式" in mzh and "假性都市化" in mzh
        and "concave up" in men and "colonial" in men and "pseudo-urbanisation" in men
        and sum(c["points"] for c in item["rubric"]["criteria"]) == 4
    )
