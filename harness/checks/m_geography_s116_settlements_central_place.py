"""Checks for src/data/items/geography/s116-settlements-central-place.yaml (116 sprint: 地Bd-Ⅴ-1~4:
settlement systems, transport, central place theory, central-place ideas in everyday life).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-turn, q-clinic,
q1, q4, q5, q6) are reviewed by the facts reviewer. How the keys are recomputed (never from item["answer"]):
- Flows: a town belongs to the daily-life zone (生活圈) of the centre it sends the most trips to; towns are
  compared by the share of their outflow going to a centre, flow / (sum of the town's flows), as exact
  Fractions.
- Threshold: a service survives where the people within its range, density x range area, reach its
  threshold (>=).
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def table_rows(item: dict, zh_names: str, en_names: str) -> dict[str, tuple[F, F]]:
    """Rows `\\text{name}&x&y` of the stem's array, from both locales (zh name -> numbers); they must agree."""
    pat = r"\\text\{(.)\}&(\d+)&(\d+)"
    rz = re.findall(pat, item["text"]["zh-tw"]["stem"])
    re_ = re.findall(pat, item["text"]["en"]["stem"])
    assert [r[0] for r in rz] == list(zh_names), rz
    assert [r[0] for r in re_] == list(en_names), re_
    out = {}
    for (nz, xz, yz), (_, xe, ye) in zip(rz, re_):
        assert (xz, yz) == (xe, ye), (nz, xz, yz, xe, ye)
        out[nz] = (F(xz), F(yz))
    return out


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"])
    me = re.search(en_pat, item["text"]["en"]["stem"])
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def zone(flows: tuple[F, F]) -> int:
    """Index of the centre a town sends the most trips to (0 = first column, 1 = second)."""
    a, b = flows
    assert a != b
    return 0 if a > b else 1


def share(flows: tuple[F, F], centre: int) -> F:
    return flows[centre] / sum(flows)


def sc_flow_shares(item: dict) -> list[bool]:
    """q2: weekend trips from 己, 庚, 辛 to 甲市 (column 0) and 乙市 (column 1). Options: (1) 庚 is in 乙's zone
    and has the largest share to 乙; (2) 辛 sends the most to 乙, so it also has the largest share; (3) 己 sends
    fewer to 乙 than to 甲 yet is in 乙's zone; (4) all three are in 甲's zone."""
    rows = table_rows(item, "己庚辛", "FGH")
    most_count = max(rows, key=lambda t: rows[t][1])
    most_share = max(rows, key=lambda t: share(rows[t], 1))
    opt1 = zone(rows["庚"]) == 1 and most_share == "庚"
    opt2 = most_count == "辛" and most_share == "辛"
    opt3 = rows["己"][1] < rows["己"][0] and zone(rows["己"]) == 1
    opt4 = all(zone(f) == 0 for f in rows.values())
    return [opt1, opt2, opt3, opt4]


def sc_threshold(item: dict) -> list[bool]:
    """q3: density d; services 甲乙丙 with (threshold, range area). Options are sets of services, read from
    the zh text (甲乙丙 named, or 都可以 = all) and matched to the en letters."""
    (d,) = stem_numbers(item, r"每平方公里(\d+)人", r"evenly at (\d+) people per square kilometre")
    rows = table_rows(item, "甲乙丙", "ABC")
    viable = {s for s, (threshold, area) in rows.items() if d * area >= threshold}
    letters = dict(zip("甲乙丙", "ABC"))
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        named = set("甲乙丙") if "都可以" in oz else {c for c in "甲乙丙" if c in oz}
        named_en = set("ABC") if oe == "All three" else set(re.findall(r"\b([ABC])\b", oe))
        assert {letters[c] for c in named} == named_en, (oz, oe)
        out.append(named == viable)
    return out


def sc_arrow(item: dict) -> bool:
    """q7 (mixed): trips from 寅 to 子市 and 丑市; the rubric and model point the one arrow at the larger
    flow, and the explain's share is that flow over the town's total, rounded to a whole percent."""
    to_p, to_q = stem_numbers(item, r"往子市的通勤通學人次是(\d+)，往丑市是(\d+)", r"sends (\d+) commuters and students a day to city P and (\d+) to city Q")
    target = zone((to_p, to_q))
    pct = round(share((to_p, to_q), target) * 100)
    crit = {c["id"]: c["text"] for c in item["rubric"]["criteria"]}
    name_zh, name_en = ("子市", "city P") if target == 0 else ("丑市", "city Q")
    return bool(
        f"指向{name_zh}" in crit["direction"]["zh-tw"] and f"to {name_en}" in crit["direction"]["en"]
        and f"尖端在{name_zh}" in crit["one-arrow"]["zh-tw"] and f"ending at {name_en}" in crit["one-arrow"]["en"]
        and f"約占{pct}%" in crit["reason"]["zh-tw"] and f"about {pct}%" in crit["reason"]["en"]
        and f"尖端指向{name_zh}" in item["model"]["zh-tw"] and f"point at {name_en}" in item["model"]["en"]
        and f"{pct}\\%" in item["text"]["zh-tw"]["explain"] and f"{pct}\\%" in item["text"]["en"]["explain"]
    )
