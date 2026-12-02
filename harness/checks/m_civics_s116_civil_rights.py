"""Checks for src/data/items/civics/s116-civil-rights.yaml (116 sprint: 公Bj-Ⅴ-1 to Bj-Ⅴ-4: freedom of contract and
its limits, ownership, property between spouses, and inheritance: order of heirs, statutory shares and the
reserved portion, with the pre-amendment Civil Code Art. 1223 applying on exam day).

Only the computed keys are checked here (社會 rule, harness/README.md): q5 (spouse's and grandmother's shares with
fourth-order heirs) and q6 (a sibling's reserved portion before and after the amendment). The conceptual items
(q-turn, q-homemaker, q1, q2, q3, q4, q7) are reviewed by the facts reviewer, and q8 is a written item with a rubric.

How keys are recomputed (never from item["answer"]), in exact Fractions:
- Arts. 1138 and 1144: the first order (1 lineal descendants, 2 parents, 3 siblings, 4 grandparents) that has
  anyone inherits with the spouse; later orders get nothing. The spouse's share is equal with order 1, 1/2 with
  orders 2-3, 2/3 with order 4; the rest is split equally within the order (textbook rule).
- Art. 1223 (pre-amendment, on exam day): siblings' reserved portion = 1/3 of their statutory share; the amended
  text (not in force on exam day) removes it.
zh amounts are in 萬元 and en amounts in million 元, so a zh number equals 100 times the en number; both locales
are parsed and must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

ZH_PER_EN = F(100)  # 萬元 per million 元


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _pair(item: dict, zh_pat: str, en_pat: str) -> F:
    """One amount stated in both stems (zh in 萬元, en in million 元); they must agree."""
    zh, en = _stems(item)
    mz, me = re.search(zh_pat, zh, re.S), re.search(en_pat, en, re.S)
    assert mz and me, (zh_pat, en_pat)
    vz, ve = F(mz.group(1)), F(me.group(1))
    assert vz == ve * ZH_PER_EN, (vz, ve)
    return vz


def heir_shares(spouse: bool, orders: dict[int, int]) -> tuple[F, dict[int, F]]:
    """Statutory shares under Arts. 1138 and 1144: (spouse's share, {order: share of EACH person in it})."""
    reached = next((o for o in (1, 2, 3, 4) if orders.get(o, 0) > 0), None)
    if reached is None:
        return (F(1) if spouse else F(0)), {}
    n = orders[reached]
    if not spouse:
        return F(0), {reached: F(1, n)}
    if reached == 1:
        s = F(1, n + 1)
    elif reached in (2, 3):
        s = F(1, 2)
    else:
        s = F(2, 3)
    return s, {reached: (1 - s) / n}


def cr_spouse_grandparents(item: dict) -> list[bool]:
    """q5: spouse, a grandfather and a grandmother (order 4, two people); no children, both parents dead, no
    brothers or sisters. Each option states (spouse's amount, grandmother's amount)."""
    zh, en = _stems(item)
    for kz, ke in (("配偶", "a spouse"), ("祖父", "a grandfather"), ("祖母", "a grandmother"),
                   ("沒有子女", "no children"), ("父母都已過世", "both his parents have died"),
                   ("沒有兄弟姊妹", "no brothers or sisters"), ("沒有遺囑", "without a will")):
        assert kz in zh and ke in en, (kz, ke)
    estate = _pair(item, r"遺產(\d+)萬元", r"estate is (\d+(?:\.\d+)?) million")
    s, each = heir_shares(True, {1: 0, 2: 0, 3: 0, 4: 2})
    spouse_amt, grandma_amt = estate * s, estate * each.get(4, F(0))
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        sz = F(re.search(r"配偶(\d+)萬元", oz).group(1))
        se = F(re.search(r"Spouse (\d+(?:\.\d+)?) million", oe).group(1))
        mz = re.search(r"祖母(\d+)萬元", oz)
        me = re.search(r"grandmother (\d+(?:\.\d+)?) million", oe)
        gz = F(mz.group(1)) if mz else (F(0) if "祖母不繼承" in oz else None)
        ge = F(me.group(1)) if me else (F(0) if "grandmother inherits nothing" in oe else None)
        assert gz is not None and ge is not None, (oz, oe)
        assert sz == se * ZH_PER_EN and gz == ge * ZH_PER_EN, (oz, oe)
        out.append(sz == spouse_amt and gz == grandma_amt)
    return out


def cr_sibling_reserved(item: dict) -> list[bool]:
    """q6: unmarried, no children, parents dead, three older sisters; the will leaves everything to a friend.
    Each option states (reserved portion on exam day under the pre-amendment article, reserved portion once the
    amended article is in force)."""
    zh, en = _stems(item)
    assert "未婚" in zh and "unmarried" in en
    assert "三個姊姊" in zh and "three older sisters" in en
    # the fraction is the given pre-amendment wording; the amendment removes siblings
    assert "應繼分三分之一" in zh and "one third of their statutory share" in en
    assert "刪除了兄弟姊妹的特留分" in zh and "removes siblings' reserved portion" in en
    estate = _pair(item, r"遺產(\d+)萬元", r"estate of (\d+(?:\.\d+)?) million")
    _, each = heir_shares(False, {1: 0, 2: 0, 3: 3})
    exam_day, after = estate * each[3] * F(1, 3), F(0)

    def amounts(text: str, num: str, none_zh_or_en: tuple[str, ...]) -> list[F]:
        parts = re.split(r"[；;]", text)
        assert len(parts) == 2, text
        vals = []
        for p in parts:
            m = re.search(num, p)
            if m:
                vals.append(F(m.group(1)))
            else:
                assert any(w in p for w in none_zh_or_en), p
                vals.append(F(0))
        return vals

    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        vz = amounts(oz, r"(\d+)萬元", ("沒有特留分",))
        ve = amounts(oe, r"(\d+(?:\.\d+)?) million", ("none",))
        assert vz == [v * ZH_PER_EN for v in ve], (oz, oe)
        out.append(vz == [exam_day, after])
    return out
