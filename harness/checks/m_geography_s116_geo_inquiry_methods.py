"""Checks for src/data/items/geography/s116-geo-inquiry-methods.yaml (116 sprint: 地Aa-Ⅴ-1~5: geographic
viewpoints and scale, research questions, data sources, organising and charting data, inquiry steps).

Only the computed keys are checked here (社會 harness rule); the conceptual items carry explanations that
refute every wrong option instead.

How the keys are recomputed (never from item["answer"]):
- q2: rates at two scales. The county-wide rate is total clinics / total population (exact Fractions); each
  township's rate is its own clinics / population. The plain mean of the township rates is computed too,
  because one option claims it is the county rate.
- q8: yearly rises in a table (differences of consecutive rows); the model answer's claims (rises every year,
  the largest rise is year 2 to 3 and equals 4) must hold.
Numbers are parsed from both locales' stems, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

ROW_PAIR = r"&\s*(\d+)\s*&\s*(\d+)"
ROW_ONE = r"&\s*(\d+)\s*(?:\\\\|\\end)"


def _rows(item: dict, pat: str) -> list[tuple[F, ...]]:
    """Table rows of numbers from both locales' stems; they must agree."""
    rz = [tuple(F(g) for g in m) if isinstance(m, tuple) else (F(m),) for m in re.findall(pat, item["text"]["zh-tw"]["stem"])]
    re_ = [tuple(F(g) for g in m) if isinstance(m, tuple) else (F(m),) for m in re.findall(pat, item["text"]["en"]["stem"])]
    assert rz and rz == re_, (rz, re_)
    return rz


def gim_county_clinic_rate(item: dict) -> list[bool]:
    """q2: three townships (population in 10 000s, clinics). Options: (1) county ≈ 2.9 per 10 000, the mean of
    the township rates; (2) county 2.4 and township A ≈ 2.5 times it; (3) county 2.4 and township C above it;
    (4) B has the most clinics, so B has the highest rate."""
    rows = _rows(item, ROW_PAIR)
    assert len(rows) == 3
    pops = [p for p, _ in rows]
    clinics = [c for _, c in rows]
    county = sum(clinics) / sum(pops)
    rates = [c / p for p, c in rows]
    mean_of_rates = sum(rates) / 3
    a, b, c = rates
    near = lambda x, v: abs(x - v) <= F(5, 100)  # "about" to one decimal place
    opt1 = near(county, F(29, 10))  # the claim is about the county rate, which is not the mean of rates
    assert near(mean_of_rates, F(29, 10))  # the option's number is that mean, as its explanation says
    opt2 = county == F(24, 10) and near(a / county, F(25, 10))
    opt3 = county == F(24, 10) and c > county
    most_clinics = max(range(3), key=lambda i: clinics[i])
    opt4 = most_clinics == 1 and max(range(3), key=lambda i: rates[i]) == 1
    return [opt1, opt2, opt3, opt4]


def gim_bike_station_line_graph(item: dict) -> bool:
    """q8: the model answer says the count rose every year, the rises were 2, 4, 2, and the largest rise (4) was
    from year 2 to year 3."""
    vals = [r[0] for r in _rows(item, ROW_ONE)]
    assert len(vals) == 4
    rises = [y - x for x, y in zip(vals, vals[1:])]
    every_year = all(r > 0 for r in rises)
    largest = max(rises)
    where = rises.index(largest)  # 0 = year 1→2, 1 = year 2→3, ...
    return every_year and rises == [2, 4, 2] and largest == 4 and where == 1 and rises.count(largest) == 1
