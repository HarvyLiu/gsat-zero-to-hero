"""Checks for src/data/items/geography/s116-population.yaml (116 sprint: 地Bc-Ⅴ-1~3: natural increase,
demographic-transition stages, dependency ratio, population density).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-pyramid,
q-capacity, q3, q5, q6) are reviewed by the facts reviewer. How the keys are recomputed (never from
item["answer"]):
- Natural increase (per thousand) = birth rate - death rate. A rate per 1000 people needs no total
  population to be compared.
- Transition stage, as the chapter teaches it: stage 1 both rates high and steady; stage 2 the death rate
  falls while the birth rate stays high; stage 3 the birth rate falls; stage 4 both low and steady.
- Dependency ratio = (children + old) / working age x 100.
- Population density = population / area.
Numbers are parsed from both locales, which must agree (zh 萬 = 10000).
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def nums(text: str) -> list[F]:
    """Every number in a text (digits with an optional decimal part), in order."""
    return [F(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]


def stem_numbers(item: dict, zh_pat: str, en_pat: str, zh_scale: F = F(1)) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; zh values times zh_scale must equal en values."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"])
    me = re.search(en_pat, item["text"]["en"]["stem"])
    assert mz and me, (zh_pat, en_pat)
    vz = tuple(F(g) * zh_scale for g in mz.groups())
    ve = tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def options(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def option_numbers(item: dict, i: int, pat: str = r"\d+(?:\.\d+)?") -> list[F]:
    """The numbers option i states (matching pat), from both locales (they must agree)."""
    oz, oe = options(item)[i]
    vz = [F(x) for x in re.findall(pat, oz)]
    ve = [F(x) for x in re.findall(pat, oe)]
    assert vz == ve, (oz, oe)
    return vz


def natural_increase(birth: F, death: F) -> F:
    return F(birth) - F(death)


# A rate per 1000 is already normalised by population, so comparing two rates needs no totals.
RATE_NEEDS_TOTAL_POPULATION = False


def pop_turn_natural_increase(item: dict) -> list[bool]:
    """q-turn: options (1) B higher, stating B's and A's gains per 1000; (2) A higher; (3) the same;
    (4) cannot compare without totals."""
    ba, da, bb, db = stem_numbers(
        item,
        r"甲國每年的出生率是(\d+)‰、死亡率是(\d+)‰；乙國的出生率是(\d+)‰、死亡率是(\d+)‰",
        r"country A has a birth rate of (\d+)‰ a year and a death rate of (\d+)‰; country B has a birth rate of (\d+)‰ and a death rate of (\d+)‰",
    )
    a, b = natural_increase(ba, da), natural_increase(bb, db)
    # option 1 states "per 1000 ... B gains n_B ... A n_A" in that order
    per, nb, na = option_numbers(item, 0)
    opt1 = b > a and per == 1000 and (nb, na) == (b, a)
    return [opt1, a > b, a == b, RATE_NEEDS_TOTAL_POPULATION]


def stage(birth_start: F, birth_end: F, death_start: F, death_end: F) -> int:
    """The chapter's four stages, from how each rate moves. 'High' and 'low' are read against each other
    and the stage 1 level: a steady birth rate well above the final death rate counts as high."""
    birth_falls = birth_end < birth_start
    death_falls = death_end < death_start
    if birth_falls:
        return 3
    if death_falls:
        return 2  # births steady (still high) while deaths fall
    # neither moves: both high (stage 1) or both low (stage 4); not needed for q1's data
    raise AssertionError("q1's data always has a moving rate")


def pop_stage(item: dict) -> list[bool]:
    """q1: death rate d0 -> d1, birth rate steady at b. Options claim stages 2, 1, 3, 4; option 1 also
    states natural increase rising from b - d0 to b - d1."""
    d0, d1, b = stem_numbers(
        item,
        r"死亡率由(\d+)‰降到(\d+)‰，出生率一直維持在約(\d+)‰",
        r"death rate fell from (\d+)‰ to (\d+)‰, while the birth rate stayed at about (\d+)‰",
    )
    s = stage(b, b, d0, d1)
    claimed = [2, 1, 3, 4]
    lo, hi = option_numbers(item, 0, r"(\d+)‰")
    ok1 = (lo, hi) == (natural_increase(b, d0), natural_increase(b, d1)) and hi > lo
    assert (lo, hi) == (8, 28)  # the explain's 8‰ and 28‰
    return [s == c and (i != 0 or ok1) for i, c in enumerate(claimed)]


def dependency_ratio(children: F, working: F, old: F) -> F:
    return (F(children) + F(old)) / F(working) * 100


def pop_dependency(item: dict) -> list[bool]:
    """q2: children, working age and old from the stem (zh in 萬); each option's number."""
    c, w, o = stem_numbers(
        item,
        r"幼年人口（0–14歲）(\d+)萬人、青壯年人口（15–64歲）(\d+)萬人、老年人口（65歲以上）(\d+)萬人",
        r"(\d+) children \(aged 0–14\), (\d+) working-age people \(aged 15–64\) and (\d+) old people",
        zh_scale=F(10000),
    )
    key = dependency_ratio(c, w, o)
    assert key == 60
    # the distractors the explain names: old only, children only, dependants over total population
    assert F(o) / w * 100 == 44 and F(c) / w * 100 == 16 and (c + o) / (c + w + o) * 100 == F(75, 2)
    vals = [option_numbers(item, i)[0] for i in range(4)]
    return [v == key for v in vals]


def density(pop: F, area: F) -> F:
    return F(pop) / F(area)


def pop_density(item: dict) -> list[bool]:
    """q4: areas and populations of districts A and B (zh in 萬). Options: (1) B higher, about r times A;
    (2) A has more people so higher density; (3) equal; (4) B higher, about r times A."""
    mz = re.search(
        r"甲區面積(\d+)平方公里，人口(\d+)萬人；乙區面積(\d+)平方公里，人口(\d+)萬人", item["text"]["zh-tw"]["stem"]
    )
    me = re.search(
        r"district A covers (\d+) square kilometres and has (\d+) people; district B covers (\d+) square kilometres and has (\d+) people",
        item["text"]["en"]["stem"],
    )
    assert mz and me
    # zh populations are in 萬 (10000); areas are in square kilometres in both
    vz = (F(mz[1]), F(mz[2]) * 10000, F(mz[3]), F(mz[4]) * 10000)
    ve = tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    area_a, pop_a, area_b, pop_b = vz
    da, db = density(pop_a, area_a), density(pop_b, area_b)
    ratio = db / da
    assert (da, db, ratio) == (2000, 3000, F(3, 2))
    r1 = option_numbers(item, 0)[0]
    r4 = option_numbers(item, 3)[0]
    return [db > da and r1 == ratio, pop_a > pop_b and da > db, da == db, db > da and r4 == ratio]
