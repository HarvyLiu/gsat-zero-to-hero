"""Checks for src/data/items/civics/s116-choices-incentives-trade.yaml (116 sprint: 公Bl-Ⅴ-1, Bm-Ⅴ-1, Bm-Ⅴ-2,
Bn-Ⅴ-1, Bn-Ⅴ-2: opportunity cost, incentives, specialisation, comparative advantage and trade direction).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q1, q3, q4, q6, q7)
are reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the keys are recomputed (never from item["answer"]), in exact Fractions, with the owner-accepted textbook
frameworks (2026-12-03):
- Opportunity cost = the highest-valued option given up (not the sum of the options given up).
- Comparative advantage = the lower opportunity cost; absolute advantage = more output (or fewer hours) per unit.
Numbers are parsed from both locales' stems and options, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def _num(s: str) -> F:
    return F(s.replace(",", ""))


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def opportunity_cost(values_given_up: list[F]) -> F:
    """The highest-valued option given up."""
    return max(values_given_up)


def ct_opportunity_cost(item: dict) -> list[bool]:
    """q-turn: three oven uses, bread (the first) is chosen; options are amounts in 元."""
    zh, en = _stems(item)
    vz = [_num(v) for v in re.findall(r"(?:賺|收)(\d+)元", zh)]
    ve = [_num(v) for v in re.findall(r"(?:earning|fee of) (\d+) 元", en)]
    assert len(vz) == 3 and vz == ve, (vz, ve)
    assert "烤麵包來賣" in zh and "選了烤麵包" in zh and zh.index("烤麵包來賣") < zh.index("蛋糕")
    assert "bake bread to sell" in en and "chooses bread" in en
    cost = opportunity_cost(vz[1:])
    out = []
    for oz, oe in _opts(item):
        a = _num(re.fullmatch(r"(\d+)元", oz).group(1))
        b = _num(re.fullmatch(r"(\d+) 元", oe).group(1))
        assert a == b, (oz, oe)
        out.append(a == cost)
    return out


def _two_rows(zh: str, en: str, zl: str, el: str) -> dict[str, tuple[F, F]]:
    rz = re.findall(r"\\text\{([" + zl + r"])\}&(\d+)&(\d+)", zh)
    re_ = re.findall(r"\\text\{([" + el + r"])\}&(\d+)&(\d+)", en)
    assert len(rz) == 2 and len(re_) == 2, (rz, re_)
    assert [zl.index(r[0]) for r in rz] == [el.index(r[0]) for r in re_]
    assert [r[1:] for r in rz] == [r[1:] for r in re_], (rz, re_)
    return {r[0]: (_num(r[1]), _num(r[2])) for r in rz}


def ct_advantage(item: dict) -> list[bool]:
    """q-advantage: output per working day (backpacks, umbrellas) for 甲/A and 乙/B; which good B should make."""
    zh, en = _stems(item)
    rows = _two_rows(zh, en, "甲乙", "AB")
    (a_bag, a_umb), (b_bag, b_umb) = rows["甲"], rows["乙"]
    assert a_bag > b_bag and a_umb > b_umb, "the stem says A makes more of both"
    # opportunity cost of 1 umbrella, in backpacks: the day's backpacks / the day's umbrellas
    oc_umb_a, oc_umb_b = a_bag / a_umb, b_bag / b_umb
    assert oc_umb_a != oc_umb_b
    b_good = "umb" if oc_umb_b < oc_umb_a else "bag"
    opts = _opts(item)
    assert opts[0][0] == "背包" and opts[1][0] == "雨傘"
    assert opts[2][0].startswith("兩樣都不做") and opts[3][0].startswith("兩樣都照舊")
    # with different opportunity costs, specialising always beats both "no trade-off" options
    return [b_good == "bag", b_good == "umb", False, False]


def ct_print_job(item: dict) -> list[bool]:
    """q2: one press, three jobs (posters, flyers, cards); posters are chosen. Each option changes one alternative
    (a new amount, or cancelled); the option is true when, after that change, the posters earn less than their
    opportunity cost (the highest-earning job still given up)."""
    zh, en = _stems(item)
    mz = re.search(r"印海報，收入(\d+)元；印傳單，收入(\d+)元；印名片，收入(\d+)元", zh)
    me = re.search(r"posters, earning (\d+) 元; flyers, earning (\d+) 元; or business cards, earning (\d+) 元", en)
    assert mz and me, (zh, en)
    poster, flyer, card = (_num(g) for g in mz.groups())
    assert (poster, flyer, card) == tuple(_num(g) for g in me.groups())
    assert "選了印海報" in zh and "chooses posters" in en
    assert poster > opportunity_cost([flyer, card]), "the stated choice must be worth it before any change"
    zh_job = {"傳單": "flyer", "名片": "card"}
    out = []
    for oz, oe in _opts(item):
        alts = {"flyer": flyer, "card": card}
        mz_ = re.fullmatch(r"(傳單|名片)的收入提高到(\d+)元", oz)
        me_ = re.fullmatch(r"The (flyer|card) job rises to (\d+) 元", oe)
        if mz_:
            assert me_ and zh_job[mz_.group(1)] == me_.group(1) and mz_.group(2) == me_.group(2), (oz, oe)
            alts[me_.group(1)] = _num(me_.group(2))
        else:
            cz = re.fullmatch(r"(傳單|名片)的訂單取消", oz)
            ce = re.fullmatch(r"The (flyer|card) job is cancelled", oe)
            assert cz and ce and zh_job[cz.group(1)] == ce.group(1), (oz, oe)
            del alts[ce.group(1)]
        out.append(poster < opportunity_cost(list(alts.values())))
    return out


def ct_hours_table(item: dict) -> list[bool]:
    """q5: hours to make one shoe and one hat in 丙/C and 丁/D."""
    zh, en = _stems(item)
    rows = _two_rows(zh, en, "丙丁", "CD")
    (c_shoe, c_hat), (d_shoe, d_hat) = rows["丙"], rows["丁"]
    # opportunity cost of 1 shoe in hats = shoe hours / hat hours; of 1 hat in shoes = hat hours / shoe hours
    oc_shoe = {"C": c_shoe / c_hat, "D": d_shoe / d_hat}
    oc_hat = {"C": c_hat / c_shoe, "D": d_hat / d_shoe}
    opts = _opts(item)
    assert opts[0][0] == "丙國做兩樣都有絕對利益" and opts[0][1] == "C has absolute advantage in both goods"
    m2 = re.fullmatch(r"丙國做1雙鞋的機會成本是(\d+)頂帽子", opts[1][0])
    m2e = re.fullmatch(r"C's opportunity cost of 1 pair of shoes is (\d+) hats", opts[1][1])
    m3 = re.fullmatch(r"丁國做1頂帽子的機會成本是(\d+)雙鞋", opts[2][0])
    m3e = re.fullmatch(r"D's opportunity cost of 1 hat is (\d+) pairs of shoes", opts[2][1])
    assert m2 and m2e and m3 and m3e and m2.group(1) == m2e.group(1) and m3.group(1) == m3e.group(1)
    assert opts[3][0] == "丁國在帽子有比較利益" and opts[3][1] == "D has comparative advantage in hats"
    assert opts[4][0] == "丙國在兩樣都有比較利益" and opts[4][1] == "C has comparative advantage in both goods"
    return [
        c_shoe < d_shoe and c_hat < d_hat,
        oc_shoe["C"] == _num(m2.group(1)),
        oc_hat["D"] == _num(m3.group(1)),
        oc_hat["D"] < oc_hat["C"],
        oc_shoe["C"] < oc_shoe["D"] and oc_hat["C"] < oc_hat["D"],
    ]
