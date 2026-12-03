"""Checks for src/data/items/civics/s116-justice-social-security.yaml (116 sprint: 公Da-Ⅴ-1~3, 公Db-Ⅴ-1~2: justice,
differential treatment, social insurance, social assistance and social welfare).

Only the computed key is checked here (社會 rule, harness/README.md); the conceptual items are reviewed by the facts
reviewer, and q8 is a written item with a rubric.
q7 recomputes, in exact Fractions, the number of payers per person drawing benefits in two years of an
illustrative social insurance scheme (zh numbers in 萬人, en numbers in millions; both locales must agree), then
decides each option from three parts: the first ratio, the second ratio, and the direction of each payer's burden.
With benefits per person unchanged, the same spending per recipient is shared by fewer payers when the ratio falls,
so the burden per payer rises exactly when the ratio falls (owner-accepted framework: ageing strains social
insurance finances, research/civics-batch4-2026-12-03.md).
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> tuple[list[str], list[str]]:
    return item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]


def jss_support_ratio(item: dict) -> list[bool]:
    """q7: payers per recipient in year 1 and year 20, and whether each payer's burden rises."""
    zh, en = _stems(item)
    mz = re.search(r"第1年有([\d.]+)萬人繳費、([\d.]+)萬人領給付；第20年有([\d.]+)萬人繳費、([\d.]+)萬人領給付", zh)
    me = re.search(
        r"in year 1, ([\d.]+) million people pay in and ([\d.]+) million draw benefits; "
        r"in year 20, ([\d.]+) million pay in and ([\d.]+) million draw benefits",
        en,
    )
    assert mz and me, (zh, en)
    vz = [F(g) * 10**4 for g in mz.groups()]
    ve = [F(g) * 10**6 for g in me.groups()]
    assert vz == ve, (vz, ve)
    pay1, draw1, pay2, draw2 = vz
    r1, r2 = pay1 / draw1, pay2 / draw2
    heavier = r2 < r1  # fewer payers per recipient -> more per payer, benefits unchanged

    oz, oe = _opts(item)
    out = []
    for o_zh, o_en in zip(oz, oe):
        a = re.search(r"從(\d+)人(降|升)為(\d+)人", o_zh)
        b = re.search(r"(Falls|Rises) from (\d+) to (\d+)", o_en)
        assert a and b, (o_zh, o_en)
        z_from, z_to = F(a.group(1)), F(a.group(3))
        e_from, e_to = F(b.group(2)), F(b.group(3))
        assert (z_from, z_to) == (e_from, e_to), (o_zh, o_en)
        # the direction word must agree with the numbers in both locales
        assert (a.group(2) == "降") == (z_to < z_from) and (b.group(1) == "Falls") == (e_to < e_from)
        z_heavy = ("變重" in o_zh) or ("壓力變大" in o_zh)
        z_light = ("變輕" in o_zh) or ("壓力變小" in o_zh)
        e_heavy = ("carries more" in o_en) or ("more strain" in o_en)
        e_light = ("carries less" in o_en) or ("less strain" in o_en)
        assert z_heavy != z_light and e_heavy != e_light and z_heavy == e_heavy, (o_zh, o_en)
        out.append(z_from == r1 and z_to == r2 and z_heavy == heavier)
    return out
