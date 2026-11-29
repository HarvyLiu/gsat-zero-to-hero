"""Checks for src/data/items/geography/s116-southeast-south-asia.yaml (116 sprint: 地Cc-Ⅴ-1~4: the setting of
East–West contact, cultural landscapes, economic development and change, ASEAN and South Asia's emerging economies).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-turn, q-layer, q1, q2,
q4, q5, q7) are reviewed by the facts reviewer, and q8 is a written item with a rubric. How the keys are
recomputed (never from item["answer"]):
- q3 (climate table): annual rainfall = sum of the 12 months; annual temperature range = warmest minus coldest
  monthly mean; a season's share = its rainfall over the annual total; warmest and wettest months by argmax.
- q6 (export table): three countries in one year; shares are read from the labelled table rows (each row must
  sum to 100); raw materials = farm + mineral; the transition ranking orders the manufactured shares; "main
  export" is the largest share in a row; "k times" is an exact ratio.
Tables and option thresholds are parsed from both locales, which must agree; all arithmetic uses Fractions.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def table_rows(item: dict, cols: int) -> list[tuple[F, ...]]:
    """Numeric rows of the \\begin{array} table in the stem, from both locales (they must agree)."""
    pat = r"(?:\\\\|\\hline)\s*" + r"\s*&\s*".join([r"(\d+)"] * cols) + r"(?=\s*(?:\\\\|\\end))"
    out = []
    for loc in ("zh-tw", "en"):
        stem = item["text"][loc]["stem"]
        rows = [tuple(F(g) for g in m.groups()) for m in re.finditer(pat, stem)]
        assert rows, (loc, "no table rows")
        out.append(rows)
    assert out[0] == out[1], out
    return out[0]


def option_nums(item: dict, i: int) -> list[F]:
    """Numbers stated in option i (℃ and per-cent signs ignored), from both locales (they must agree)."""
    vz = [F(x) for x in re.findall(r"\d+", item["text"]["zh-tw"]["options"][i])]
    ve = [F(x) for x in re.findall(r"\d+", item["text"]["en"]["options"][i])]
    assert vz == ve, (vz, ve)
    return vz


def sesa_station(item: dict) -> list[bool]:
    """q3: a 12-month table (month, mean temperature, rainfall). Options: annual rainfall above t; annual range
    below r; months a..b bring at least p% of the rain; the warmest month is also the wettest."""
    rows = table_rows(item, 3)
    assert [r[0] for r in rows] == list(range(1, 13)), rows
    temp = {int(m): t for m, t, _ in rows}
    rain = {int(m): r for m, _, r in rows}
    total = sum(rain.values())
    (t,) = option_nums(item, 0)
    (r,) = option_nums(item, 1)
    a, b, p = option_nums(item, 2)
    wet = sum(rain[m] for m in range(int(a), int(b) + 1))
    warmest = max(temp, key=lambda m: temp[m])
    wettest = max(rain, key=lambda m: rain[m])
    assert list(temp.values()).count(temp[warmest]) == 1 and list(rain.values()).count(rain[wettest]) == 1
    assert option_nums(item, 3) == []
    return [
        total > t,
        max(temp.values()) - min(temp.values()) < r,
        F(wet, 1) / total >= p / 100,
        warmest == wettest,
    ]


def labelled_rows(item: dict) -> tuple[list[tuple[F, ...]], dict[str, list[str]]]:
    """Rows '\\text{label}&a&b&c' of the stem table: the numbers from both locales (they must agree) and the
    row labels of each locale, in table order."""
    pat = r"\\text\{([^}]*)\}&(\d+)&(\d+)&(\d+)"
    nums, labels = [], {}
    for loc in ("zh-tw", "en"):
        found = re.findall(pat, item["text"][loc]["stem"])
        assert len(found) == 3, (loc, found)
        labels[loc] = [f[0] for f in found]
        nums.append([tuple(F(x) for x in f[1:]) for f in found])
    assert nums[0] == nums[1], nums
    return nums[0], labels


def sesa_exports(item: dict) -> list[bool]:
    """q6: three countries in one year, rows (farm, mineral, manufactured) in per cent. Options: (1) row 2's raw
    share (farm + mineral) is higher than row 1's; (2) ranked by manufactured share, from highest to lowest, the
    rows are 3, 2, 1 (the further the transition has gone, the larger the manufactured share); (3) row 2's
    largest share is manufactured goods; (4) row 3's manufactured share is k times row 2's. Each option must
    name the rows it is about, in both locales."""
    rows, labels = labelled_rows(item)
    assert all(sum(r) == 100 for r in rows), rows
    goods = [r[2] for r in rows]
    raw = [r[0] + r[1] for r in rows]
    assert len(set(goods)) == 3
    for loc in ("zh-tw", "en"):
        a, b, c = labels[loc]
        o = item["text"][loc]["options"]
        assert o[0].index(b) < o[0].index(a), o[0]
        assert o[1].index(c) < o[1].index(b) < o[1].rindex(a), o[1]
        assert b in o[2] and a not in o[2] and c not in o[2], o[2]
        assert o[3].index(c) < o[3].index(b), o[3]
    (k,) = option_nums(item, 3)
    order = sorted(range(3), key=lambda i: -goods[i])
    return [
        raw[1] > raw[0],
        order == [2, 1, 0],
        max(rows[1]) == rows[1][2] and list(rows[1]).count(rows[1][2]) == 1,
        goods[2] == k * goods[1],
    ]
