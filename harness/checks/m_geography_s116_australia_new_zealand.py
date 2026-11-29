"""Checks for src/data/items/geography/s116-australia-new-zealand.yaml (116 sprint: 地Cd-Ⅴ-1~4: Australia and
New Zealand: position and environment, indigenous and immigrant societies, industry and hub, native species).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-turn, q-alps,
q-invasive, q2-q6, q8) are reviewed by the facts reviewer. How the keys are recomputed (never from
item["answer"]):
- Climograph (q1): from the stem table, the warmest and coldest listed months; a coldest month in Jun-Aug
  (warmest in Dec-Feb) means the southern hemisphere. Local summer is Dec-Feb in the south and Jun-Aug in
  the north; rain is "mainly in winter" when the listed winter month is wetter than the listed summer
  month. The chapter's climate table (climate-system): Mediterranean = dry summer, wet mild winter
  (coldest month above 0 °C and below 18 °C); tropical savanna = hot all year (coldest month at least
  18 °C) with summer rain. The range is warmest minus coldest of the listed months.
- Voyage (q7): ground distance in km = map cm x scale denominator / 100000; days = km / km per day.
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"])
    me = re.search(en_pat, item["text"]["en"]["stem"])
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def table_rows(item: dict) -> list[tuple[int, F, F]]:
    """(month, temperature, rain) rows of the stem's array, from both locales (they must agree)."""
    pat = r"(\d+)&(\d+(?:\.\d+)?)&(\d+(?:\.\d+)?)"
    rz = [(int(m), F(t), F(r)) for m, t, r in re.findall(pat, item["text"]["zh-tw"]["stem"])]
    re_ = [(int(m), F(t), F(r)) for m, t, r in re.findall(pat, item["text"]["en"]["stem"])]
    assert rz and rz == re_, (rz, re_)
    return rz


def option_number(item: dict, i: int) -> F:
    """The one number in option i, from both locales (they must agree)."""
    oz = item["text"]["zh-tw"]["options"][i]
    oe = item["text"]["en"]["options"][i]
    nz = [F(x) for x in re.findall(r"\d+(?:\.\d+)?", oz)]
    ne = [F(x) for x in re.findall(r"\d+(?:\.\d+)?", oe)]
    assert len(nz) == 1 and nz == ne, (oz, oe)
    return nz[0]


SOUTH_SUMMER, SOUTH_WINTER = {12, 1, 2}, {6, 7, 8}


def anz_climograph(item: dict) -> list[bool]:
    """q1. Options: coldest in July, southern hemisphere, winter rain, Mediterranean; warmest in July,
    northern hemisphere; listed range equals the option's number; summer rain, tropical savanna."""
    rows = table_rows(item)
    temp = {m: t for m, t, _ in rows}
    rain = {m: r for m, _, r in rows}
    warmest = max(temp, key=temp.get)
    coldest = min(temp, key=temp.get)
    south = coldest in SOUTH_WINTER and warmest in SOUTH_SUMMER
    north = coldest in SOUTH_SUMMER and warmest in SOUTH_WINTER
    assert south or north, (warmest, coldest)
    summer = SOUTH_SUMMER if south else SOUTH_WINTER
    winter = SOUTH_WINTER if south else SOUTH_SUMMER
    (s_month,) = [m for m in rain if m in summer]
    (w_month,) = [m for m in rain if m in winter]
    winter_rain = rain[w_month] > rain[s_month]
    summer_rain = rain[s_month] > rain[w_month]
    t_min = temp[coldest]
    mediterranean = winter_rain and F(0) < t_min < F(18)
    savanna = summer_rain and t_min >= F(18)
    listed_range = temp[warmest] - t_min
    return [
        coldest == 7 and south and winter_rain and mediterranean,
        warmest == 7 and north,
        listed_range == option_number(item, 2),
        summer_rain and savanna,
    ]


def anz_voyage(item: dict) -> list[bool]:
    """q7: map length (cm) at 1:d, freighter speed (km/day); options are voyage times in days."""
    (d,) = stem_numbers(item, r"比例尺1:(\d+)", r"scale of 1:(\d+)")
    (cm,) = stem_numbers(item, r"航線長(\d+(?:\.\d+)?)公分", r"is (\d+(?:\.\d+)?) cm long")
    (speed,) = stem_numbers(item, r"每天航行(\d+)公里", r"averages (\d+) km a day")
    km = cm * d / 100000
    days = km / speed
    return [option_number(item, i) == days for i in range(len(item["text"]["zh-tw"]["options"]))]
