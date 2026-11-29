"""Checks for src/data/items/geography/s116-industries.yaml (116 sprint: 地Bf-Ⅴ-1~4: industry types,
location of farming and manufacturing, division of labour, knowledge economy, industrial change).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-turn,
q-division, q1, q4, q5, q6) are reviewed by the facts reviewer. How the keys are recomputed (never from
item["answer"]):
- Crop boundary (q2): revenue per hectare falls linearly with distance d from the market, a - r*d. Farmers
  grow the crop that earns more, so the inner crop extends to where a1 - r1*d = a2 - r2*d.
- Plant site (q3): with the plant x km from the raw-material site, the daily cost is proportional to
  m*x + p*(D - x) tonne-kilometres (m t of material, p t of product, D km apart). It is linear in x, so the
  cheapest site is an end point; the options are the site (x = 0), halfway (x = D/2) and the market (x = D).
- Sector shares (q7): the three shares add to 100%, so tertiary = 100 - primary - secondary.
Numbers are parsed from both locales, which must agree; all arithmetic is in exact Fractions.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def nums(text: str) -> list[F]:
    """Every number in a text (digits with an optional decimal part), in order."""
    return [F(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"], re.S)
    me = re.search(en_pat, item["text"]["en"]["stem"], re.S)
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def option_values(item: dict) -> list[F]:
    """The single number in each option, from both locales (they must agree)."""
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        (vz,), (ve,) = nums(oz), nums(oe)
        assert vz == ve, (oz, oe)
        out.append(vz)
    return out


# --- farming: where one crop gives way to another -------------------------------------------------


def crossing(a1: F, r1: F, a2: F, r2: F) -> F:
    """Distance where a1 - r1*d = a2 - r2*d (the steeper, richer crop gives way)."""
    assert r1 > r2 and a1 > a2
    return (a1 - a2) / (r1 - r2)


def mc_crop_boundary(item: dict) -> list[bool]:
    """q2: flowers 48 - 1.5d, pasture 18 - 0.3d; flowers extend to the crossing distance. The distractors
    are the slips the explain names: the gap divided by the flower rate only, and each crop's zero."""
    a1, r1, a2, r2 = stem_numbers(
        item,
        r"種花卉每公頃的收益，在城市旁是(\d+)萬元，每離城市1公里少([\d.]+)萬元；種牧草，在城市旁是(\d+)萬元，每離城市1公里少([\d.]+)萬元",
        r"Flowers earn (\d+) next to the city, ([\d.]+) less for every 1 km from it; pasture earns (\d+) next to the city, ([\d.]+) less",
    )
    d = crossing(a1, r1, a2, r2)
    assert d == 25  # the explain's d = 25
    opts = option_values(item)
    # the explain's account of each distractor
    assert (a1 - a2) / r1 in opts and a1 / r1 in opts and a2 / r2 in opts
    assert ((a1 - a2) / r1, a1 / r1, a2 / r2) == (20, 32, 60)
    return [v == d for v in opts]


# --- manufacturing: transport cost along a line ---------------------------------------------------


def freight(x: F, material_t: F, product_t: F, length_km: F) -> F:
    """Tonne-kilometres per day with the plant x km from the raw-material site."""
    return material_t * x + product_t * (length_km - x)


def mc_freight_site(item: dict) -> list[bool]:
    """q3: 3 t of concentrate in, 12 t of drinks out, 80 km apart. Options: site, halfway, market, all
    equal. The cheapest is found over every whole-km position, not only the three options."""
    product_t, material_t, length_km = stem_numbers(
        item,
        r"每天生產(\d+)噸瓶裝飲料，要從原料地運入(\d+)噸濃縮原料.*?相距(\d+)公里",
        r"makes (\d+) t of bottled drinks a day from (\d+) t of concentrate.*?are (\d+) km apart",
    )
    costs = {x: freight(F(x), material_t, product_t, length_km) for x in range(int(length_km) + 1)}
    best = min(costs.values())
    cheapest = [x for x, c in costs.items() if c == best]
    site, half, market = F(0), length_km / 2, length_km
    c_site, c_half, c_market = (freight(p, material_t, product_t, length_km) for p in (site, half, market))
    assert (c_site, c_half, c_market) == (960, 600, 240)  # the explain's tonne-kilometres
    return [
        cheapest == [int(site)],
        cheapest == [int(half)],
        cheapest == [int(market)],
        len(set(costs.values())) == 1,
    ]


# --- industrial change: employment shares ---------------------------------------------------------


def table_rows(stem: str) -> list[tuple[F, F]]:
    """(primary, secondary) per row of the stem's array: rows look like \\text{甲}&40&25."""
    rows = re.findall(r"\\text\{[^}]+\}&(\d+)&(\d+)", stem)
    return [(F(a), F(b)) for a, b in rows]


def mc_sector_shares(item: dict) -> list[bool]:
    """q7: tertiary = 100 - primary - secondary for periods A, B, C; options (1) tertiary rises steadily,
    (2) secondary rises steadily, (3) tertiary in C is under half, (4) tertiary is the largest in A."""
    rz, re_ = table_rows(item["text"]["zh-tw"]["stem"]), table_rows(item["text"]["en"]["stem"])
    assert rz == re_ and len(rz) == 3, (rz, re_)
    prim = [p for p, _ in rz]
    sec = [s for _, s in rz]
    ter = [100 - p - s for p, s in rz]
    assert ter == [35, 42, 62]  # the explain's values
    rising = lambda v: all(a < b for a, b in zip(v, v[1:]))  # noqa: E731
    return [
        rising(ter),
        rising(sec),
        ter[2] < 50,
        ter[0] > prim[0] and ter[0] > sec[0],
    ]
