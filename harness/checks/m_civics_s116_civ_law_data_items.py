"""Checks for src/data/items/civics/s116-civ-law-data-items.yaml (116 sprint, civics exam skills: statute scenarios,
data items and written answers).

Only the computed keys are checked here (社會 rule, harness/README.md): q1 counts who meets both requirements of
Civil Code Art. 13's second sentence, q3 computes turnout from a table, q4 reads a truncated-axis bar chart. The
conceptual items (q-turn, q-agree, q2, q5, q6) are reviewed by the facts reviewer, and q7 is a written item with a
rubric. Every key is recomputed from the stem (never from item["answer"]) in exact Fractions, and the numbers are
parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

ZH_NUMERALS = {"七": 7, "十八": 18}
EN_NUMERALS = {"seven": 7, "eighteen": 18}


def _num(s: str) -> F:
    return F(s.replace(",", ""))


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def cdi_capacity_count(item: dict) -> list[bool]:
    """q1: how many of four people have limited capacity under Civil Code Arts. 12 and 13 (both given in the stem).

    Art. 13, second sentence: a minor (under the age of majority, Art. 12) aged seven "or over" (以上, inclusive).
    """
    zh, en = _stems(item)
    adult_z = re.search(r"滿(十八|七)歲為成年", zh)
    lower_z = re.search(r"滿(七|十八)歲以上之未成年人，有限制行為能力", zh)
    adult_e = re.search(r"reached (\w+) years of age is an adult", en)
    lower_e = re.search(r"minor of (\w+) years of age or over has limited capacity", en)
    assert adult_z and lower_z and adult_e and lower_e, (zh, en)
    adult = ZH_NUMERALS[adult_z.group(1)]
    lower = ZH_NUMERALS[lower_z.group(1)]
    assert (adult, lower) == (EN_NUMERALS[adult_e.group(1)], EN_NUMERALS[lower_e.group(1)])
    ages_z = [int(a) for a in re.findall(r"[甲乙丙丁](?:剛滿)?(\d+)歲", zh)]
    ages_e = [int(a) for a in re.findall(r"[ABCD] (?:is|has just turned) (\d+)", en)]
    assert len(ages_z) == 4 and ages_z == ages_e, (ages_z, ages_e)
    count = sum(1 for a in ages_z if lower <= a < adult)
    out = []
    for oz, oe in _opts(item):
        nz = int(re.fullmatch(r"(\d)位", oz).group(1))
        ne = int(oe)
        assert nz == ne, (oz, oe)
        out.append(nz == count)
    return out


def cdi_turnout_table(item: dict) -> list[bool]:
    """q3: turnout = voters / electors for two towns; the population is on offer as a wrong denominator."""
    zh, en = _stems(item)
    pz = re.search(r"甲鎮人口([\d,]+)人，乙鎮人口([\d,]+)人", zh)
    pe = re.search(r"town A has ([\d,]+) residents and town B ([\d,]+)", en)
    assert pz and pe, (zh, en)
    pop = tuple(_num(g) for g in pz.groups())
    assert pop == tuple(_num(g) for g in pe.groups())
    rz = re.findall(r"\\text\{([甲乙])\}&(\d+)&(\d+)", zh)
    re_ = re.findall(r"\\text\{([AB])\}&(\d+)&(\d+)", en)
    assert [r[0] for r in rz] == ["甲", "乙"] and [r[0] for r in re_] == ["A", "B"], (rz, re_)
    assert [r[1:] for r in rz] == [r[1:] for r in re_]
    (ea, va), (eb, vb) = [(F(r[1]), F(r[2])) for r in rz]
    assert "投票人數÷選舉人數" in zh and "voters ÷ electors" in en
    ra, rb = va / ea, vb / eb
    # the wrong denominator gives exactly the numbers option 3 offers
    wrong_a, wrong_b = va / pop[0], vb / pop[1]
    (o0, e0), (o1, e1), (o2, e2), (o3, e3) = _opts(item)
    assert "5個百分點" in o0 and o0.startswith("甲鎮")
    assert o1.startswith("乙鎮的投票率較高")
    m2 = re.search(r"甲鎮的投票率是(\d+)%，乙鎮是(\d+)%", o2)
    assert m2 and (F(int(m2.group(1)), 100), F(int(m2.group(2)), 100)) == (wrong_a, wrong_b)
    assert o3.startswith("兩鎮的投票率相同")
    # the en options must state the same claims and numbers as zh
    pe0 = re.search(r"^A's turnout is higher, by (\d+) percentage points", e0)
    assert pe0 and F(pe0.group(1)) == 5, e0
    assert e1.startswith("B's turnout is higher"), e1
    me2 = re.search(r"^A's turnout is (\d+)%, and B's is (\d+)%", e2)
    assert me2 and me2.groups() == m2.groups(), (e2, o2)
    assert e3.startswith("The two towns' turnout is the same"), e3
    return [
        ra > rb and ra - rb == F(5, 100),
        rb > ra,
        (ra, rb) == (F(int(m2.group(1)), 100), F(int(m2.group(2)), 100)),
        ra == rb,
    ]


def cdi_axis(item: dict) -> list[bool]:
    """q4: bar values 80% and 75% on an axis that starts at 70%; which inference holds."""
    zh, en = _stems(item)
    bz = re.search(r"縱軸從(\d+)%開始畫，甲區的長條看起來是乙區的(\d+)倍高；長條上標的數值是甲區(\d+)%、乙區(\d+)%", zh)
    be = re.search(r"axis starts at (\d+)%, and A's bar looks twice as tall as B's; the values printed on the bars are A (\d+)% and B (\d+)%", en)
    assert bz and be, (zh, en)
    base, times, a, b = (F(g) for g in bz.groups())
    assert (base, a, b) == tuple(F(g) for g in be.groups()) and times == 2
    # the stem's "looks twice as tall" must match the drawn heights above the axis start
    assert (a - base) / (b - base) == times
    assert "選舉人數" not in zh and "electors" not in en  # no head counts are given, so option 3 cannot follow
    (o0, e0), (o1, e1), (o2, e2), (o3, e3) = _opts(item)
    p0 = F(re.search(r"高(\d+)個百分點", o0).group(1))
    m1 = F(re.search(r"是乙區的(\d+)倍", o1).group(1))
    assert "去投票的人" in o2
    p3 = F(re.search(r"高(\d+)%", o3).group(1))
    # the en options must state the same claims and numbers as zh
    assert F(re.search(r"is (\d+) percentage points higher", e0).group(1)) == p0, e0
    assert e1 == "A's turnout is twice B's" and m1 == 2, e1
    assert e2.startswith("More people voted in A"), e2
    assert F(re.search(r"is (\d+)% higher", e3).group(1)) == p3, e3
    return [
        a - b == p0,
        a / b == m1,
        False,
        (a - b) / b == p3 / 100,
    ]
