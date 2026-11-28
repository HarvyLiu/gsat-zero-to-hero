"""Checks for src/data/items/geography/s116-maps-contours.yaml (116 sprint: 地Ac-Ⅴ-1~3: map elements and
scale, projection distortion, general and thematic maps, contours and gradients, graduated symbols).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-valley, q2, q4,
q7) are reviewed by the facts reviewer. How the keys are recomputed (never from item["answer"]):
- Scale: a map at 1:d shows d units of ground per unit of paper (exact Fractions). On equal sheets, the
  covered ground area goes as d^2; the map length of a fixed ground distance goes as 1/d (detail).
- Enlarged photocopy: map distances times k, ground distances unchanged, so 1:d becomes 1:d/k. A bar
  scale is drawn on the paper, so it is enlarged with everything else and its ratio to map distances holds.
- Projection: a parallel drawn as long as the equator, though really r times as long, is stretched 1/r
  east-west; keeping local shape needs the same stretch north-south, so area is enlarged 1/r^2.
- Contours: a summit inside a closed contour c with no contour inside lies strictly between c and
  c + interval.
- Gradient: horizontal distance = map cm x scale denominator / 100 m; rise per 100 m = 100 x rise / run.
- Graduated symbols: a population falls in the legend class [lo, hi) the stem states.
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def nums(text: str) -> list[F]:
    """Every number in a text (digits with an optional decimal part), in order."""
    return [F(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"])
    me = re.search(en_pat, item["text"]["en"]["stem"])
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def option_values(item: dict) -> list[F]:
    """The single number in each option, from both locales (they must agree)."""
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        fz = re.search(r"\\frac\{(\d+)\}\{(\d+)\}", oz)
        fe = re.search(r"\\frac\{(\d+)\}\{(\d+)\}", oe)
        if fz and fe:
            vz, ve = F(int(fz[1]), int(fz[2])), F(int(fe[1]), int(fe[2]))
        else:
            (vz,), (ve,) = nums(oz), nums(oe)
        assert vz == ve, (oz, oe)
        out.append(vz)
    return out


# --- scale ----------------------------------------------------------------------------------------


def ground_per_paper(denominator: F) -> F:
    """At 1:d, one unit of paper stands for d units of ground."""
    return F(denominator)


def covered_area(denominator: F, sheet_area: F = F(1)) -> F:
    """Ground area an equal sheet covers: lengths scale by d, so area by d^2."""
    return sheet_area * ground_per_paper(denominator) ** 2


def map_length(ground: F, denominator: F) -> F:
    """Map length of a fixed ground distance: longer means more room for detail."""
    return F(ground) / ground_per_paper(denominator)


def mc_turn_scale_range(item: dict) -> list[bool]:
    """q-turn: equal sheets at 1:a (map A) and 1:b (map B). Options: B larger area and A more detail;
    A larger area and B more detail; same area, B more detail; B larger area and more detail."""
    a, b = stem_numbers(item, r"甲圖的比例尺是1:(\d+)，乙圖是1:(\d+)", r"map A at a scale of 1:(\d+), and map B at 1:(\d+)")
    b_larger = covered_area(b) > covered_area(a)
    a_larger = covered_area(a) > covered_area(b)
    same = covered_area(a) == covered_area(b)
    a_detail = map_length(F(1), a) > map_length(F(1), b)
    b_detail = map_length(F(1), b) > map_length(F(1), a)
    assert covered_area(b) / covered_area(a) == 4  # the explain's "4 times"
    return [b_larger and a_detail, a_larger and b_detail, same and b_detail, b_larger and b_detail]


def enlarged_denominator(denominator: F, k: F) -> F:
    """Photocopy at k times: map distances times k, ground unchanged, so 1:d becomes 1:d/k."""
    return F(denominator) / F(k)


def bar_scale_still_valid(k: F) -> bool:
    """A bar of length L stands for ground G; after enlarging, the bar is kL and every map distance is k
    times longer, so (map distance)/(bar) and hence the ground it reads are unchanged."""
    L, G, m = F(2), F(1000), F(3)  # any bar, ground and map distance
    before = m / L * G
    after = (k * m) / (k * L) * G
    return before == after


# Facts used for q1 (1) and (2): the legend explains the symbols (definition of 圖例); meridians join the
# poles, so along a meridian is north-south (geography.meridian, 樂詞網 經線 meridian).
LEGEND_EXPLAINS_SYMBOLS = True
MERIDIAN_IS_NORTH_SOUTH = True


def copy_factor(zh: str, en: str) -> F:
    """The photocopy factor k an option states, from both locales (they must agree): enlarged n times
    (放大成n倍 / enlarged n times) or reduced to half size (縮小成一半 / reduced to half size)."""
    def one(s: str, up: str, half: str) -> F:
        found = [F(x) for x in re.findall(up, s)] + ([F(1, 2)] if re.search(half, s) else [])
        assert len(found) == 1, s
        return found[0]
    kz = one(zh, r"放大成(\d+)倍", r"縮小成一半")
    ke = one(en, r"enlarged (\d+) times", r"reduced to half size")
    assert kz == ke, (zh, en)
    return kz


def mc_elements(item: dict) -> list[bool]:
    """q1 (multi): (1) legend; (2) meridian direction; (3) 1:10000 smaller scale than 1:100000?;
    (4) bar scale after a photocopy at factor k; (5) 1:d after a photocopy at factor k still 1:d?"""
    oz, oe = item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]
    denoms = lambda s: [F(x) for x in re.findall(r"1:(\d+)", s)]  # noqa: E731
    d_small, d_big = denoms(oz[2])
    assert (d_small, d_big) == tuple(denoms(oe[2]))
    k4 = copy_factor(oz[3], oe[3])
    d5, d5b = denoms(oz[4])
    k5 = copy_factor(oz[4], oe[4])
    assert [d5, d5b] == denoms(oe[4])
    assert enlarged_denominator(d5, k5) == 40000  # the explain's "becomes 1:40000"
    # a smaller denominator is a larger scale; option (3) claims the smaller denominator is the smaller scale
    claim3 = F(1, d_small) < F(1, d_big)
    claim5 = enlarged_denominator(d5, k5) == d5b
    return [LEGEND_EXPLAINS_SYMBOLS, MERIDIAN_IS_NORTH_SOUTH, claim3, bar_scale_still_valid(k4), claim5]


# --- projection -----------------------------------------------------------------------------------


def apparent_area_factor(true_length_ratio: F) -> F:
    """A parallel drawn as long as the equator but really r times as long: stretched 1/r east-west, and
    (shape kept) 1/r north-south, so area is enlarged 1/r^2."""
    stretch = 1 / F(true_length_ratio)
    return stretch * stretch


def mc_projection_area(item: dict) -> list[bool]:
    """q3: islands A (near the parallel) and B (near the equator, unstretched) look the same size; A's
    real area as a fraction of B's."""
    rz = re.search(r"只有赤道的 \$\\frac\{(\d+)\}\{(\d+)\}\$", item["text"]["zh-tw"]["stem"])
    re_ = re.search(r"only \$\\frac\{(\d+)\}\{(\d+)\}\$ as long as the equator", item["text"]["en"]["stem"])
    assert rz and re_
    r = F(int(rz[1]), int(rz[2]))
    assert r == F(int(re_[1]), int(re_[2]))
    shown = F(1)  # both islands' map area, in B's (true) units
    a_real = shown / apparent_area_factor(r)
    b_real = shown
    key = a_real / b_real
    return [v == key for v in option_values(item)]


# --- contours ---------------------------------------------------------------------------------------


def summit_possible(elevation: F, enclosing: F, interval: F) -> bool:
    """Inside a closed contour c with no contour inside: strictly above c, and below the next contour
    c + interval (reaching it would draw that contour inside the loop)."""
    return enclosing < elevation < enclosing + interval


def mc_peak(item: dict) -> list[bool]:
    """q5: interval and enclosing contour from the stem; each option's elevation."""
    interval, c = stem_numbers(item, r"等高距為(\d+)公尺.*?標示(\d+)公尺", r"contour interval of (\d+) metres.*?marked (\d+) metres")
    return [summit_possible(v, c, interval) for v in option_values(item)]


def rise_per_100m(map_cm: F, denominator: F, low: F, high: F) -> F:
    """Horizontal distance in metres from the map distance; rise per 100 m of horizontal distance."""
    run_m = F(map_cm) * F(denominator) / 100
    return 100 * (F(high) - F(low)) / run_m


def mc_gradient(item: dict) -> list[bool]:
    """q6: scale, the two contours and the map distance from the stem."""
    d, low, high, cm = stem_numbers(
        item,
        r"比例尺1:(\d+)的地形圖上.*?從(\d+)公尺等高線.*?通到(\d+)公尺等高線.*?水平距離是(\d+)公分",
        r"on a 1:(\d+) topographic map.*?on the (\d+) metre contour to point B on the (\d+) metre contour.*?distance of (\d+) centimetres",
    )
    key = rise_per_100m(cm, d, low, high)
    assert key == 50
    return [v == key for v in option_values(item)]


# --- graduated symbols ------------------------------------------------------------------------------


def symbol_class(population: F, bounds: tuple[F, F]) -> str:
    lo, hi = bounds
    if population < lo:
        return "small"
    if population < hi:
        return "medium"
    return "large"


def mc_symbols(item: dict) -> bool:
    """q8 (mixed): the legend bounds and the two populations from the stem; the rubric and model give B
    the medium circle and C the small one."""
    lo, hi, pb, pc = stem_numbers(
        item,
        r"小圓代表人口未滿(\d+)人，中圓代表\d+人以上、未滿(\d+)人.*?乙聚落有(\d+)人，丙聚落有(\d+)人",
        r"small circle stands for under (\d+) people, a medium circle for \d+ or more but under (\d+).*?Settlement B has (\d+) people and settlement C has (\d+)",
    )
    cb, cc = symbol_class(pb, (lo, hi)), symbol_class(pc, (lo, hi))
    crit = {c["id"]: c["text"] for c in item["rubric"]["criteria"]}
    model_zh, model_en = item["model"]["zh-tw"], item["model"]["en"]
    return bool(
        cb == "medium"
        and cc == "small"
        and "中圓" in crit["class-b"]["zh-tw"] and "medium" in crit["class-b"]["en"]
        and "小圓" in crit["class-c"]["zh-tw"] and "small" in crit["class-c"]["en"]
        and "乙點畫一個和圖例中圓" in model_zh and "丙點畫一個和圖例小圓" in model_zh
        and "medium circle, centred on point B" in model_en and "small circle, centred on point C" in model_en
    )
