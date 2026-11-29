"""Checks for src/data/items/geography/s116-east-asia.yaml (116 sprint: 地Cb-Ⅴ-1~4 and 田野實察（二）).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-turn, q-dust,
q1, q2, q4, q5, q6, q7) are reviewed by the facts reviewer. How the keys are recomputed (never from
item["answer"]):
- Employment structure (q3): the chapter's rule is that the earlier an economy took off, the earlier its
  workers left primary industry and the larger its tertiary share. The earliest riser is the row with the
  lowest primary share; the check also requires it to have the highest tertiary share (so the rule decides
  the key without ambiguity) and every row to sum to 100.
- Child share (q8): share = people aged 0-14 / total population of each village, as exact Fractions; the
  gap is the difference of the two shares in percentage points.
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def table_rows(stem: str) -> list[tuple[F, F, F]]:
    """The data rows of a stem table: each row is a label in \\text{} followed by three numbers."""
    rows = re.findall(r"\\text\{[^}]*\}&(\d+)&(\d+)&(\d+)", stem)
    return [tuple(F(x) for x in r) for r in rows]


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"])
    me = re.search(en_pat, item["text"]["en"]["stem"])
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def ea_structure(item: dict) -> list[bool]:
    """q3: options are rows 1, 2, 3 of the table, then 'all took off together, cannot compare'."""
    rz, re_ = table_rows(item["text"]["zh-tw"]["stem"]), table_rows(item["text"]["en"]["stem"])
    assert rz == re_ and len(rz) == 3, (rz, re_)
    assert all(sum(r) == 100 for r in rz), rz
    primary = [r[0] for r in rz]
    tertiary = [r[2] for r in rz]
    earliest = primary.index(min(primary))
    assert primary.count(min(primary)) == 1
    assert tertiary.index(max(tertiary)) == earliest and tertiary.count(max(tertiary)) == 1
    differ = len(set(primary)) > 1  # the structures differ, so they can be compared
    return [earliest == 0, earliest == 1, earliest == 2, not differ]


def share(part: F, total: F) -> F:
    """Share of an age group in the total, in per cent."""
    return F(part) / F(total) * 100


def ea_village_written(item: dict) -> bool:
    """q8 (mixed): the child share of each village and the gap in percentage points, from the stem; the
    rubric and model state the same values."""
    ta, ca, tb, cb = stem_numbers(
        item,
        r"「新庄里」有(\d+)人，其中0到14歲(\d+)人；山邊的「石坑里」有(\d+)人，其中0到14歲(\d+)人",
        r"Xinzhuang next to a new industrial park has (\d+) people, (\d+) of them aged 0 to 14; the village of Shikeng at the foot of the hills has (\d+) people, (\d+) of them",
    )
    sa, sb = share(ca, ta), share(cb, tb)
    gap = sa - sb
    assert sa.denominator == 1 and sb.denominator == 1 and gap.denominator == 1 and gap > 0
    crit = {c["id"]: c["text"] for c in item["rubric"]["criteria"]}
    wa = rf"\frac{{{ca}}}{{{ta}}}={sa}\%"
    wb = rf"\frac{{{cb}}}{{{tb}}}={sb}\%"
    models = [item["model"]["zh-tw"], item["model"]["en"]]
    return bool(
        all(wa in t for t in [crit["share-a"]["zh-tw"], crit["share-a"]["en"], *models])
        and all(wb in t for t in [crit["share-b"]["zh-tw"], crit["share-b"]["en"], *models])
        and f"高{gap}個百分點" in crit["gap"]["zh-tw"]
        and f"{gap} percentage points higher" in crit["gap"]["en"]
        and all(f"{sa}-{sb}={gap}" in t for t in models)
    )
