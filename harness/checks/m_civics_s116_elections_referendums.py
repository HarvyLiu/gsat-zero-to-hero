"""Checks for src/data/items/civics/s116-elections-referendums.yaml (116 sprint: 公Cc-Ⅴ-1, 公Cc-Ⅴ-2: the right
to vote and to stand, electoral systems, referendums and other channels of participation).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q1, q5, q6,
q7) are reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the keys are recomputed (never from item["answer"]), in exact Fractions:
- Referendum Act Art. 29: a case passes when yes > no AND yes >= 1/4 of all those entitled to vote.
- Voting and candidacy: the age and residence bounds are 題目給定 in the stem ("以上" / "at least" include the bound).
- Seats by vote share: parties below the threshold get none; the rest share the seats in proportion to their votes
  among the parties above it (the stem says every result is a whole number, which is asserted).
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction as F

ZH_LETTERS = "甲乙丙丁戊"
EN_LETTERS = "ABCDE"


def _num(s: str) -> F:
    return F(s.replace(",", ""))


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def passes_art29(total: F, yes: F, no: F) -> bool:
    """Referendum Act Art. 29(1): valid yes votes outnumber no votes and reach at least a quarter of the total."""
    return yes > no and yes >= total * F(1, 4)


def er_threshold(item: dict) -> list[bool]:
    """q-threshold: total entitled, turnout, yes, no; zh in 萬 (10^4), en in millions (10^6)."""
    zh, en = _stems(item)
    mz = re.search(r"投票權人總額([\d,]+)萬人，有([\d,]+)萬人投票，同意([\d,]+)萬票、不同意([\d,]+)萬票", zh)
    me = re.search(r"there are ([\d.]+) million people entitled to vote\. ([\d.]+) million vote: ([\d.]+) million yes, ([\d.]+) million no", en)
    assert mz and me, (zh, en)
    vz = tuple(_num(g) * 10**4 for g in mz.groups())
    ve = tuple(F(g) * 10**6 for g in me.groups())
    assert vz == ve, (vz, ve)
    total, turnout, yes, no = vz
    assert yes + no == turnout, "the stem's votes should add up to the turnout"
    assert "第29條" in zh and "Article 29" in en
    ok = passes_art29(total, yes, no)
    (o0z, _), (o1z, _), (o2z, _), (o3z, _) = _opts(item)
    assert o0z.startswith("通過") and "多於" in o0z
    assert o1z.startswith("不通過") and "四分之一" in o1z
    assert o2z.startswith("不通過") and "投票的人" in o2z
    assert o3z.startswith("通過") and "投票人數的一半" in o3z
    # Art. 29 has no turnout condition, and "more than half of those voting" is not its rule: options 3 and 4
    # give reasons the article does not contain, so they are never the key.
    return [
        ok,
        (not ok) and yes > no and yes < total * F(1, 4),
        False,
        False,
    ]


def er_min_yes(item: dict) -> list[bool]:
    """q4: the smallest whole number of yes votes passing Art. 29, given the total entitled and the no votes."""
    zh, en = _stems(item)
    tz = re.search(r"投票權人總額為([\d,]+)人", zh)
    nz = re.search(r"不同意票為([\d,]+)票", zh)
    te = re.search(r"([\d,]+) people are entitled to vote", en)
    ne = re.search(r"([\d,]+) no votes", en)
    assert tz and nz and te and ne, (zh, en)
    total, no = _num(tz.group(1)), _num(nz.group(1))
    assert (total, no) == (_num(te.group(1)), _num(ne.group(1)))
    assert "第29條" in zh and "Article 29" in en
    need = max(no + 1, F(math.ceil(total * F(1, 4))))
    assert passes_art29(total, need, no) and not passes_art29(total, need - 1, no)
    out = []
    for oz, oe in _opts(item):
        vz = _num(re.fullmatch(r"([\d,]+)票", oz).group(1))
        ve = _num(re.fullmatch(r"([\d,]+) votes", oe).group(1))
        assert vz == ve, (oz, oe)
        out.append(vz == need)
    return out


def er_eligibility(item: dict) -> list[bool]:
    """q2: four people with age and months of residence; who is an elector, who may stand for township head."""
    zh, en = _stems(item)
    rz = re.search(r"年滿(\d+)歲、在該選舉區繼續居住(\d+)個月以上", zh)
    cz = re.search(r"且年滿(\d+)歲", zh)
    re_ = re.search(r"aged at least (\d+) who have lived in the district continuously for at least (\d+) months", en)
    ce = re.search(r"and at least (\d+)\.", en)
    assert rz and cz and re_ and ce, (zh, en)
    v_age, v_months, c_age = int(rz.group(1)), int(rz.group(2)), int(cz.group(1))
    assert (v_age, v_months, c_age) == (int(re_.group(1)), int(re_.group(2)), int(ce.group(1)))
    rows_z = re.findall(r"\\text\{([甲乙丙丁])\}&(\d+)&(\d+)", zh)
    rows_e = re.findall(r"\\text\{([A-D])\}&(\d+)&(\d+)", en)
    assert len(rows_z) == 4 and [r[1:] for r in rows_z] == [r[1:] for r in rows_e], (rows_z, rows_e)
    assert [ZH_LETTERS.index(r[0]) for r in rows_z] == [EN_LETTERS.index(r[0]) for r in rows_e]
    people = {r[0]: (int(r[1]), int(r[2])) for r in rows_z}

    def voter(p: str) -> bool:
        age, months = people[p]
        return age >= v_age and months >= v_months

    def cand(p: str) -> bool:
        return voter(p) and people[p][0] >= c_age

    opts = _opts(item)
    assert opts[0][0].startswith("甲可以") and "投票" in opts[0][0]
    assert opts[1][0].startswith("乙可以") and "投票" in opts[1][0]
    assert opts[2][0].startswith("丙可以投票，但不能登記")
    assert opts[3][0].startswith("丁可以登記")
    assert opts[4][0].startswith("四人之中只有一人可以投票")
    return [
        voter("甲"),
        voter("乙"),
        voter("丙") and not cand("丙"),
        cand("丁"),
        sum(voter(p) for p in people) == 1,
    ]


def er_party_seats(item: dict) -> list[bool]:
    """q3: seats shared by vote share among the parties at or above the threshold."""
    zh, en = _stems(item)
    sz, se = re.search(r"另有(\d+)席", zh), re.search(r"another (\d+) seats", en)
    tz, te = re.search(r"須達(\d+)%以上", zh), re.search(r"at least (\d+)% of the vote", en)
    assert sz and se and tz and te, (zh, en)
    seats, thr = int(sz.group(1)), F(int(tz.group(1)), 100)
    assert (seats, thr) == (int(se.group(1)), F(int(te.group(1)), 100))
    vz = re.findall(r"([甲乙丙丁戊])黨(\d+)%", zh)
    ve = re.findall(r"party ([A-E]) (\d+)%", en)
    assert len(vz) == 5 and [ZH_LETTERS.index(a) for a, _ in vz] == [EN_LETTERS.index(a) for a, _ in ve]
    assert [b for _, b in vz] == [b for _, b in ve]
    share = {a: F(int(b), 100) for a, b in vz}
    assert sum(share.values()) == 1
    qual = {a: s for a, s in share.items() if s >= thr}
    base = sum(qual.values())
    won = {a: (qual[a] / base * seats if a in qual else F(0)) for a in share}
    assert all(w.denominator == 1 for w in won.values()), "the stem says every result is a whole number"
    opts = _opts(item)
    m = re.fullmatch(r"甲黨分得(\d+)席", opts[1][0])
    me = re.fullmatch(r"Party A gets (\d+) seats", opts[1][1])
    assert m and me and m.group(1) == me.group(1)
    assert opts[0][0] == "戊黨分不到席次" and opts[2][0].startswith("甲黨的席次比率高於")
    assert opts[3][0].startswith("丙黨分得的席次比丁黨多") and opts[4][0].startswith("各黨的席次比率都等於")
    return [
        won["戊"] == 0,
        won["甲"] == int(m.group(1)),
        won["甲"] / seats > share["甲"],
        won["丙"] > won["丁"],
        all(won[a] / seats == share[a] for a in share),
    ]
