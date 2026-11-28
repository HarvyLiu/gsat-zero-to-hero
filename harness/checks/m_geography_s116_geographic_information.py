"""Checks for src/data/items/geography/s116-geographic-information.yaml (116 sprint: 地Ab-Ⅴ-1~3:
geographic information, GIS functions, everyday uses incl. satellite images and digital terrain models).

Only the computed keys are checked here (q2, q5, q6, q7); conceptual items are recomputed by the facts
reviewer. Every number is parsed from BOTH locales' stems (they must agree), and the key is recomputed with
exact Fractions, never read from item["answer"]:
- Cell counts: spatial resolution r means one cell covers r × r of ground; a rectangle L × W lined up on
  the grid covers (L / r) × (W / r) cells.
- Distance range from a map: at scale 1:n, 1 cm on the map is n cm on the ground; a village is within the
  range when its map distance × n is at most the range.
- Gradient: rise ÷ horizontal distance, both in metres.
- Resolution choice: a feature's shape can be seen only when it is wider than one cell (the chapter's rule:
  a feature smaller than one cell cannot show its shape).
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def _num(s: str) -> F:
    return F(s.replace(",", ""))


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"])
    me = re.search(en_pat, item["text"]["en"]["stem"])
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(_num(g) for g in mz.groups()), tuple(_num(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def option_numbers(item: dict) -> list[F]:
    """The leading number of each option, parsed from both locales; they must agree."""
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        nz = _num(re.match(r"\s*([\d,]+(?:\.\d+)?)", oz).group(1))
        ne = _num(re.match(r"\s*([\d,]+(?:\.\d+)?)", oe).group(1))
        assert nz == ne, (oz, oe)
        out.append(nz)
    return out


def _frac_option(s: str) -> F:
    m = re.fullmatch(r"\$\\frac\{(\d+)\}\{(\d+)\}\$", s.strip())
    if m:
        return F(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"\$(\d+)\$", s.strip())
    assert m, s
    return F(int(m.group(1)))


def gi_lake_cells(item: dict) -> list[bool]:
    """q2: a rectangular lake L × W at resolution r covers (L/r)(W/r) cells."""
    (r,) = stem_numbers(item, r"空間解析度為([\d,]+)公尺", r"spatial resolution of ([\d,]+) metres")
    length, width = stem_numbers(item, r"長([\d,]+)公尺、寬([\d,]+)公尺", r"([\d,]+) metres long and ([\d,]+) metres wide")
    cells = (length / r) * (width / r)
    assert cells.denominator == 1  # sides line up on the grid lines
    return [o == cells for o in option_numbers(item)]


VILLAGES_ZH = "甲乙丙丁"
VILLAGES_EN = "ABCD"


def gi_fire_station_range(item: dict) -> list[bool]:
    """q5: which villages lie within the range, from map distances (cm) and the scale 1:n."""
    (n,) = stem_numbers(item, r"比例尺1:([\d,]+)", r"scale of 1:([\d,]+)")
    dists = stem_numbers(
        item,
        r"依序是([\d.]+)、([\d.]+)、([\d.]+)、([\d.]+)公分",
        r"are ([\d.]+), ([\d.]+), ([\d.]+) and ([\d.]+) cm",
    )
    (range_km,) = stem_numbers(item, r"直線距離([\d.]+)公里以內", r"distance of ([\d.]+) km")
    range_cm = range_km * 1000 * 100
    inside = {i for i, d in enumerate(dists) if d * n <= range_cm}
    truths = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        sz = {VILLAGES_ZH.index(c) for c in oz if c in VILLAGES_ZH}
        se = {VILLAGES_EN.index(c) for c in re.findall(r"\b[A-D]\b", oe)}
        assert sz == se, (oz, oe)
        truths.append(sz == inside)
    return truths


def gi_road_gradient(item: dict) -> list[bool]:
    """q6: gradient = (pass elevation − village elevation) ÷ horizontal distance, the distance given in km
    and converted to metres (1 km = 1000 m) so both are in the same unit."""
    start, end = stem_numbers(
        item, r"乙村海拔([\d,]+)公尺，一條公路通往海拔([\d,]+)公尺", r"elevation of ([\d,]+) metres, and a road from it leads to a pass at ([\d,]+) metres"
    )
    (dist_km,) = stem_numbers(item, r"水平距離是([\d.]+)公里", r"horizontal distance between them is ([\d.]+) km")
    gradient = (end - start) / (dist_km * 1000)
    zh = [_frac_option(o) for o in item["text"]["zh-tw"]["options"]]
    en = [_frac_option(o) for o in item["text"]["en"]["options"]]
    assert zh == en, (zh, en)
    return [o == gradient for o in zh]


def gi_path_resolution(item: dict) -> list[bool]:
    """q7: the shape of a feature shows only when it is wider than one cell; exactly one option may pass."""
    (width,) = stem_numbers(item, r"邊長約([\d.]+)公尺", r"about ([\d.]+) metres on each side")
    return [r < width for r in option_numbers(item)]
