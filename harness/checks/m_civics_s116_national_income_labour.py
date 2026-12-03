"""Checks for src/data/items/civics/s116-national-income-labour.yaml (116 sprint: 公Bq-Ⅴ-1~3, 公Cd-Ⅴ-1~2: GDP, GNI
and national income; labour participation; individual and collective labour rights; the Minimum Wage Act).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q-abroad,
q-wage, q4, q6, q7) are reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the keys are recomputed (never from item["answer"]), in exact Fractions, from the owner-accepted textbook
frameworks (research/civics-batch3-2026-12-03.md, national-income-labour):
- expenditure approach: GDP = C + I + G + X - M, solved for M;
- value added: a domestic chain that starts from an imported input adds final price - imported input to GDP;
- GNI = GDP + net factor income from abroad (nationals' factor income abroad - foreigners' factor income at home);
- labour force = participation rate x civilian population aged 15 and over.
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def _num(s: str) -> F:
    return F(s.replace(",", ""))


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> tuple[list[str], list[str]]:
    return item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]


def nil_imports(item: dict) -> list[bool]:
    """q2: solve GDP = C + I + G + X - M for the imports M (unit 億元 = 100 million 元 in both locales)."""
    zh, en = _stems(item)
    mz = re.search(r"民間消費為([\d,]+)、投資為([\d,]+)、政府支出為([\d,]+)、出口為([\d,]+)，國內生產毛額為([\d,]+)", zh)
    me = re.search(
        r"household consumption is ([\d,]+), investment ([\d,]+), government spending ([\d,]+), exports ([\d,]+), "
        r"and its gross domestic product ([\d,]+)",
        en,
    )
    assert mz and me, (zh, en)
    vz = tuple(_num(g) for g in mz.groups())
    ve = tuple(_num(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    assert "億元" in zh and "100 million" in en
    c, i, g, x, gdp = vz
    m = c + i + g + x - gdp
    assert m > 0
    oz, oe = _opts(item)
    assert [_num(o) for o in oz] == [_num(o) for o in oe]
    return [_num(o) == m for o in oz]


def nil_gni(item: dict) -> list[bool]:
    """q3: GNI = GDP + (nationals' factor income abroad - foreigners' factor income at home)."""
    zh, en = _stems(item)
    mz = re.search(r"國內生產毛額為([\d,]+)；丙國國民在國外賺得的要素所得為([\d,]+)，外國人在丙國賺得的要素所得為([\d,]+)", zh)
    me = re.search(
        r"gross domestic product is ([\d,]+); C's nationals earn factor income of ([\d,]+) abroad, "
        r"and foreigners earn factor income of ([\d,]+) in C",
        en,
    )
    assert mz and me, (zh, en)
    vz = tuple(_num(g) for g in mz.groups())
    ve = tuple(_num(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    gdp, out_in, in_out = vz
    gni = gdp + (out_in - in_out)
    oz, oe = _opts(item)
    assert [_num(o) for o in oz] == [_num(o) for o in oe]
    return [_num(o) == gni for o in oz]


def nil_participation(item: dict) -> list[bool]:
    """q5: growth of the labour force when the rate changes and the population aged 15+ stays the same.
    zh options are in 萬人 (10^4 people); en options are in people."""
    zh, en = _stems(item)
    mz = re.search(r"15歲以上民間人口為([\d,]+)萬人，一年後人數不變；勞動力參與率由(\d+)%升為(\d+)%", zh)
    me = re.search(r"aged 15 and over is ([\d,]+) million and is the same a year later; .*? from (\d+)% to (\d+)%", en)
    assert mz and me, (zh, en)
    pz = _num(mz.group(1)) * 10**4
    pe = _num(me.group(1)) * 10**6
    assert pz == pe, (pz, pe)
    r0z, r1z = F(int(mz.group(2)), 100), F(int(mz.group(3)), 100)
    r0e, r1e = F(int(me.group(2)), 100), F(int(me.group(3)), 100)
    assert (r0z, r1z) == (r0e, r1e)
    growth = pz * r1z - pz * r0z
    oz, oe = _opts(item)
    vz = [_num(o) * 10**4 for o in oz]
    ve = [_num(o) for o in oe]
    assert vz == ve, (vz, ve)
    return [v == growth for v in vz]


def nil_import_chain(item: dict) -> list[bool]:
    """q1: imported input (bought abroad) -> domestic maker -> domestic shop -> domestic consumers. GDP rises by the
    value added at home: (maker's sale - import) + (final sale - maker's sale) = final sale - import."""
    zh, en = _stems(item)
    mz = re.search(r"從乙國進口木材，花了([\d,]+)；.*?以([\d,]+)賣給甲國的家具行；家具行再以([\d,]+)賣給甲國的消費者", zh)
    me = re.search(r"imports timber from country B for ([\d,]+); .*?furniture shop in A for ([\d,]+); the shop sells them to consumers in A for ([\d,]+)", en)
    assert mz and me, (zh, en)
    vz = tuple(_num(g) for g in mz.groups())
    ve = tuple(_num(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    assert "萬元" in zh and "10,000" in en
    imported, mid, final = vz
    assert imported < mid < final
    added = (mid - imported) + (final - mid)
    oz, oe = _opts(item)
    assert [_num(o) for o in oz] == [_num(o) for o in oe]
    return [_num(o) == added for o in oz]
