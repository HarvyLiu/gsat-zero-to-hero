"""Checks for src/data/items/geography/s116-geo-map-items.yaml (116 sprint, geography exam skills:
reading maps and tables, drawing by the rules, short written answers; no curriculum codes).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q-turn,
q-mid, q1, q6, q8) and the written q7 are reviewed by the facts reviewer. How the keys are recomputed
(never from item["answer"]), with exact Fractions and numbers parsed from BOTH locales, which must agree:
- Table statements (q2): the three rows of the stem table; a statement about a cause the table does not
  give ("because slopes are poor for farming") is "not covered" and so not supported.
- Between contours (q3): a point between neighbouring contours lo and hi = lo + interval, with nothing
  between them, lies strictly between lo and hi; the key is the option outside that range.
- Legend design (q4): the model's three classes [0, a), [a, b), [b, inf) must cover every catch without
  overlap, and each port the model lists in a class must fall in it.
- Line graph (q5): each period's average narrowing is drop / years; the fastest period is the unique
  maximum, and the model states the three divisions and that period.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def stem_numbers(item: dict, zh_pat: str, en_pat: str, flags: int = 0) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"], flags)
    me = re.search(en_pat, item["text"]["en"]["stem"], flags)
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def table_rows(stem: str) -> list[tuple[F, F]]:
    """(elevation, population) rows of a 3-column array table: name & number & number."""
    body = re.search(r"\\hline(.*?)\\end\{array\}", stem, re.S)
    assert body, stem
    rows = re.findall(r"\\text\{[^}]+\}&(\d+)&(\d+)", body.group(1))
    return [(F(e), F(p)) for e, p in rows]


def gm_table_statements(item: dict) -> list[bool]:
    """q2 (multi): towns A, B, C with (elevation m, population thousand). Options: (1) the most populous
    is the lowest; (2) A is k times C (k from the option); (3) B and C differ by d m (d from the option);
    (4) a cause the table does not give; (5) the fall per 100 m is the same for A->B and B->C."""
    rz = table_rows(item["text"]["zh-tw"]["stem"])
    re_ = table_rows(item["text"]["en"]["stem"])
    assert rz == re_ and len(rz) == 3, (rz, re_)
    (ea, pa), (eb, pb), (ec, pc) = rz
    oz, oe = item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]
    kz, ke = re.search(r"(\d+)倍", oz[1]), re.search(r"(\d+) times", oe[1])
    dz, de = re.search(r"(\d+)公尺", oz[2]), re.search(r"(\d+) m", oe[2])
    assert kz and ke and dz and de and kz[1] == ke[1] and dz[1] == de[1]
    k, d = F(kz[1]), F(dz[1])
    elev, pop = [ea, eb, ec], [pa, pb, pc]
    most = pop.index(max(pop))
    s1 = elev[most] == min(elev)
    s2 = pa == k * pc
    s3 = abs(ec - eb) == d
    s4 = False  # a cause: the table has no slope or farming data, so it is not covered
    s5 = (pa - pb) / (eb - ea) == (pb - pc) / (ec - eb)
    return [s1, s2, s3, s4, s5]


def option_metres(item: dict) -> list[F]:
    """The number in each option, from both locales (they must agree)."""
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        (vz,) = re.findall(r"\d+", oz)
        (ve,) = re.findall(r"\d+", oe)
        assert vz == ve, (oz, oe)
        out.append(F(vz))
    return out


def gm_summit_range(item: dict) -> list[bool]:
    """q3: a point between two neighbouring contours lo and hi (hi - lo = the interval i, nothing between
    them) lies strictly between them; the key is the one option that CANNOT be its elevation."""
    i, lo, hi = stem_numbers(
        item,
        r"等高距是(\d+)公尺。甲點位在相鄰的兩條等高線之間：靠海的一條是(\d+)公尺，靠山頂的一條是(\d+)公尺",
        r"contour interval of (\d+) m\. Point A lies between two neighbouring contours: the one towards the sea is "
        r"(\d+) m and the one towards the summit is (\d+) m",
    )
    assert hi - lo == i, (i, lo, hi)
    return [not (lo < v < hi) for v in option_metres(item)]


def legend_class(v: F, a: F, b: F) -> str:
    """Class of a value under the limits [0, a), [a, b), [b, inf)."""
    return "small" if v < a else ("medium" if v < b else "large")


def gm_legend_classes(item: dict) -> bool:
    """q4 (mixed): catches of ports A-E from the stem; the model's limits a, b and its port lists."""
    zh_pat = r"甲(\d+)、乙(\d+)、丙(\d+)、丁(\d+)、戊(\d+)"
    en_pat = r"A (\d+), B (\d+), C (\d+), D (\d+), E (\d+)"
    vals = dict(zip("ABCDE", stem_numbers(item, zh_pat, en_pat)))
    mz, me = item["model"]["zh-tw"], item["model"]["en"]
    lz = re.search(r"小圓，未滿(\d+)；中圓，(\d+)以上未滿(\d+)；大圓，(\d+)以上", mz)
    le = re.search(r"small circle, under (\d+); medium circle, (\d+) or more but under (\d+); large circle, (\d+) or more", me)
    assert lz and le and lz.groups() == le.groups(), (lz, le)
    a1, a2, b1, b2 = (F(g) for g in lz.groups())
    contiguous = a1 == a2 and b1 == b2 and a1 < b1  # no gap, no overlap
    a, b = a1, b1
    zh_names = dict(zip("甲乙丙丁戊", "ABCDE"))
    listed = {}
    for cls, zh_word, en_word in (("small", "小圓", "Small circle"), ("medium", "中圓", "medium circle"), ("large", "大圓", "large circle")):
        gz = re.search(zh_word + r"：([^；。]+)", mz.split("(2)")[1])
        ge = re.search(en_word + r": ([^;.]+)", me.split("(2)")[1])
        assert gz and ge, cls
        pz = {zh_names[n] for n, _ in re.findall(r"([甲乙丙丁戊])（(\d+)）", gz[1])}
        pe = {n for n, _ in re.findall(r"([A-E]) \((\d+)\)", ge[1])}
        assert pz == pe, (cls, pz, pe)
        listed[cls] = pz
    computed = {cls: {p for p, v in vals.items() if legend_class(v, a, b) == cls} for cls in ("small", "medium", "large")}
    every_class_used = all(computed.values())
    return bool(contiguous and every_class_used and listed == computed)


def gm_beach_line_graph(item: dict) -> bool:
    """q5 (mixed): beach widths at four unevenly spaced years; each period's average narrowing is
    (drop) / (years), the fastest period is the unique maximum, and the model states the three
    divisions and the fastest period in both locales. The rubric's 3:1:5 width ratio is checked too."""
    years_widths = _beach_numbers(item)
    ys, ws = years_widths[:4], years_widths[4:]
    segs = [(ws[k] - ws[k + 1], ys[k + 1] - ys[k]) for k in range(3)]
    rates = [d / g for d, g in segs]
    best = max(rates)
    assert rates.count(best) == 1, rates
    kb = rates.index(best)
    mz, me = item["model"]["zh-tw"], item["model"]["en"]
    dz = [tuple(F(x) for x in t) for t in re.findall(r"\$(\d+)\\div(\d+)=(\d+)\$", mz.split("(2)")[1])]
    de = [tuple(F(x) for x in t) for t in re.findall(r"\$(\d+)\\div(\d+)=(\d+)\$", me.split("(2)")[1])]
    want = [(d, g, d / g) for d, g in segs]
    fz = re.search(r"第(\d+)到第(\d+)年變窄得最快，平均每年(\d+)公尺", mz)
    fe = re.search(r"Years (\d+) to (\d+) narrowed fastest, at (\d+) m per year", me)
    assert fz and fe and fz.groups() == fe.groups(), (fz, fe)
    a, b, r = (F(g) for g in fz.groups())
    gaps = [g for _d, g in segs]
    ratio_ok = gaps == [F(3), F(1), F(5)]  # the rubric's "3:1:5"
    return bool(dz == want and de == want and (a, b, r) == (ys[kb], ys[kb + 1], best) and ratio_ok)


def _beach_numbers(item: dict) -> tuple[F, ...]:
    """Years and widths from both stems (the locales order them differently)."""
    mz = re.search(r"第(\d+)、(\d+)、(\d+)、(\d+)年分別是(\d+)、(\d+)、(\d+)、(\d+)公尺", item["text"]["zh-tw"]["stem"])
    me = re.search(r"(\d+), (\d+), (\d+) and (\d+) metres wide in years (\d+), (\d+), (\d+) and (\d+)", item["text"]["en"]["stem"])
    assert mz and me
    zh = tuple(F(g) for g in mz.groups())
    g = [F(x) for x in me.groups()]
    en = tuple(g[4:] + g[:4])
    assert zh == en, (zh, en)
    return zh
