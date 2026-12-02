"""Checks for src/data/items/civics/s116-citizenship-legal-capacity.yaml (116 sprint: 公Aa-Ⅴ-1, Aa-Ⅴ-2,
Ab-Ⅴ-1, Ab-Ⅴ-2: citizenship, civic rights in Taiwan, legal capacity, juridical persons, tribes).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-turn, q1, q2, q4,
q5, q6) are reviewed by the facts reviewer, and q7 is a written item with a rubric. How the keys are
recomputed (never from item["answer"]):
- The amendment bar (增修條文第12條, research/civics-statutes-2026-12-02.md): an amendment passes when
  valid yes votes EXCEED half of all eligible voters (「有效同意票過選舉人總額之半數」), whatever the no
  votes are. A quarter of the electorate is not this bar, and outnumbering the no votes is not enough.
Numbers are parsed from both locales with exact Fractions; zh counts in 萬 and en in millions
(1 million = 100 萬), and the two must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

MILLION_IN_WAN = 100  # 1 million = 100 萬


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, in 萬: zh as written, en (millions) times 100. Both locales must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"], re.S)
    me = re.search(en_pat, item["text"]["en"]["stem"], re.S)
    assert mz and me, (zh_pat, en_pat)
    vz = tuple(F(g) for g in mz.groups())
    ve = tuple(F(g) * MILLION_IN_WAN for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def option_numbers(item: dict, i: int, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers one option states, in 萬, parsed from both locales, which must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["options"][i])
    me = re.search(en_pat, item["text"]["en"]["options"][i])
    assert mz and me, (i, zh_pat, en_pat)
    vz = tuple(F(g) for g in mz.groups())
    ve = tuple(F(g) * MILLION_IN_WAN for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def amendment_passes(yes: F, electorate: F) -> bool:
    """增修條文第12條: valid yes votes exceed half of all eligible voters."""
    return yes > electorate / 2


def cl_referendum(item: dict) -> list[bool]:
    """q-referendum: the 2022 amendment referendum (報導者, approximate): yes, no and electorate in 萬.
    Options: (1) the bar is half the electorate, and the stated yes votes do not exceed the stated half;
    (2) yes fell short of a quarter of the electorate; (3) yes did not outnumber no; (4) the Legislative
    Yuan alone decides (false by 增修條文第12條, which requires the referendum: not computed)."""
    yes, no, electorate = stem_numbers(
        item,
        r"同意票約([\d.]+)萬，不同意票約([\d.]+)萬，選舉人總額約([\d.]+)萬",
        r"about ([\d.]+) million yes votes, about ([\d.]+) million no votes, and about ([\d.]+) million eligible voters",
    )
    o_yes, o_half = option_numbers(
        item, 0, r"約([\d.]+)萬沒有超過約([\d.]+)萬", r"about ([\d.]+) million is not above about ([\d.]+) million"
    )
    assert yes > no  # the stem's "yes outnumbered no"
    assert electorate / 2 == 962 and electorate / 4 == 481  # the explain's 962 萬 and 481 萬
    return [
        o_yes == yes and o_half == electorate / 2 and not amendment_passes(yes, electorate),
        yes < electorate / 4,
        yes <= no,
        False,
    ]


def cl_amendment_bar(item: dict) -> list[bool]:
    """q3: an illustrative electorate and four imagined results (yes, no). An option is true when its result
    passes the amendment bar: yes votes exceed half the electorate (exactly half does not pass), whatever
    the no votes or the turnout."""
    (electorate,) = stem_numbers(item, r"選舉人總額為([\d.]+)萬人", r"there are ([\d.]+) million eligible voters")
    assert electorate / 2 == 800  # the explain's 800 萬
    out = []
    for i in range(len(item["text"]["zh-tw"]["options"])):
        yes, no = option_numbers(item, i, r"同意([\d.]+)萬，不同意([\d.]+)萬", r"([\d.]+)m yes, ([\d.]+)m no")
        out.append(amendment_passes(yes, electorate))
    return out
