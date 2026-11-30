"""Checks for src/data/items/geography/s116-globalisation.yaml (116 sprint: 地Ci-Ⅴ-1~5 and 田野實察（三）:
uneven conditions, transport innovation and space-time convergence, the reorganisation of economic space,
world cities, globalisation's benefits and challenges, and a home-area field study).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-turn, q-diffuse,
q1, q4, q5, q6) are reviewed by the facts reviewer, and q8 is a written item with a rubric. How the keys
are recomputed (never from item["answer"]):
- Space-time convergence: a trip that took t0 and now takes t1 has shrunk to t1/t0 of its time; the
  smaller that ratio, the stronger the convergence. A place is nearer in time when its new time is shorter.
- Site cost: total cost per unit = wage + the cheapest freight whose transit time meets the stem's deadline
  (exact Fractions); the cheapest site is the minimum, with the deadline and without it.
- Field shares: share = count / that survey's total, as a percentage; the key is the change in points.
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"], re.S)
    me = re.search(en_pat, item["text"]["en"]["stem"], re.S)
    assert mz and me, (zh_pat, en_pat)
    vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def frac_in(text: str) -> F | None:
    m = re.search(r"\\frac\{(\d+)\}\{(\d+)\}", text)
    return F(int(m[1]), int(m[2])) if m else None


# --- space-time convergence --------------------------------------------------------------------------


def shrink_ratio(before: F, after: F) -> F:
    """The new travel time as a fraction of the old one."""
    return F(after) / F(before)


def gl_convergence(item: dict) -> list[bool]:
    """q2: P–Q 12 h → 3 h, P–R 8 h → 6 h. Options: (1) P–Q fell to the stated fraction and Q is nearer in
    time; (2) P–R fell to the stated fraction, so P–R converged more; (3) as (1) with another fraction;
    (4) both lost the same number of hours."""
    c0, c1, y0, y1 = stem_numbers(
        item,
        r"子城到丑城，過去搭火車要(\d+)小時，高速鐵路通車後只要(\d+)小時；子城到寅城，過去搭客運要(\d+)小時，道路拓寬後要(\d+)小時",
        r"from city P to city Q took (\d+) hours by train, and only (\d+) hours.*?From city P to city R took (\d+) hours by coach, and (\d+) hours",
    )
    rc, ry = shrink_ratio(c0, c1), shrink_ratio(y0, y1)
    oz, oe = item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]
    stated = []
    for z, e in zip(oz[:3], oe[:3]):
        fz, fe = frac_in(z), frac_in(e)
        assert fz == fe, (z, e)
        stated.append(fz)
    c_nearer = c1 < y1
    assert (rc, ry) == (F(1, 4), F(3, 4))  # the explain's fractions
    assert (c0 - c1, y0 - y1) == (9, 2)  # the explain's "9 hours" and "2"
    return [
        stated[0] == rc and c_nearer,
        stated[1] == ry and ry < rc,
        stated[2] == rc and c_nearer,
        (c0 - c1) == (y0 - y1),
    ]


# --- site cost ---------------------------------------------------------------------------------------


def cheapest(totals: dict[str, F]) -> str:
    low = min(totals.values())
    winners = [s for s, t in totals.items() if t == low]
    assert len(winners) == 1, totals  # a tie would make the key ambiguous
    return winners[0]


def gl_site_cost(item: dict) -> list[bool]:
    """q3: wage W, standard freight S and express freight E per unit for three sites (stem table). The site
    next to the market (the first row) reaches it by lorry in `lorry` days with either freight; the others take
    `sea` days by standard (sea) and `air` days by express (air). Under a `deadline`-day limit each site uses the
    cheapest mode that arrives in time; without it, the cheapest mode. Options: 'with deadline; without'."""
    zh, en = item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]
    zh_sites, en_sites = ["子", "丑", "寅"], ["P", "Q", "R"]
    rows = {}
    for sz, se in zip(zh_sites, en_sites):
        mz = re.search(r"\\text\{" + sz + r"\}&(\d+)&(\d+)&(\d+)", zh)
        me = re.search(r"\\text\{" + se + r"\}&(\d+)&(\d+)&(\d+)", en)
        assert mz and me, (sz, se)
        vz, ve = tuple(F(g) for g in mz.groups()), tuple(F(g) for g in me.groups())
        assert vz == ve, (vz, ve)
        rows[sz] = vz
    lorry, sea, air = stem_numbers(
        item,
        r"兩種運費都是卡車，(\d+)天就到；丑、寅兩地的一般運費是海運，要(\d+)天，快速運費是空運，要(\d+)天",
        r"both its freights are by lorry, (\d+) days?\. For Q and R, standard freight is by sea, (\d+) days, and "
        r"express freight is by air, (\d+) days",
    )
    (deadline,) = stem_numbers(item, r"必須在(\d+)天內送到市場", r"must reach the market within (\d+) days")
    days = {"子": (lorry, lorry), "丑": (sea, air), "寅": (sea, air)}

    def total(site: str, limit: F | None) -> F:
        w, s_, e = rows[site]
        modes = [(s_, days[site][0]), (e, days[site][1])]
        ok = [cost for cost, d in modes if limit is None or d <= limit]
        assert ok, site  # every site must have a mode that arrives in time
        return w + min(ok)

    with_deadline = cheapest({k: total(k, deadline) for k in rows})
    without = cheapest({k: total(k, None) for k in rows})
    assert (with_deadline, without) == ("子", "寅")
    en_of = dict(zip(zh_sites, en_sites))
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        a, b = oz.split("；")
        ea, eb = (x.strip() for x in oe.split(";"))
        assert (en_of[a], en_of[b]) == (ea, eb), (oz, oe)
        out.append(a == with_deadline and b == without)
    return out


# --- field-study shares ------------------------------------------------------------------------------


def gl_field_share(item: dict) -> list[bool]:
    """q7: two visitor surveys of different sizes; the key is the rise in the share from abroad, in
    percentage points (share = count / that survey's total)."""
    n1, d1, a1, n2, d2, a2 = stem_numbers(
        item,
        r"第一次訪問(\d+)人：國內遊客(\d+)人，國外遊客(\d+)人。幾年後的第二次訪問(\d+)人：國內遊客(\d+)人，國外遊客(\d+)人",
        r"The first time they interview (\d+) people: (\d+) from within Taiwan and (\d+) from abroad\. Some years "
        r"later they interview (\d+) people: (\d+) from within Taiwan and (\d+) from abroad",
    )
    assert d1 + a1 == n1 and d2 + a2 == n2, (n1, d1, a1, n2, d2, a2)
    rise = 100 * a2 / n2 - 100 * a1 / n1
    assert rise == 25  # the explain's figure
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        vz = [F(x) for x in re.findall(r"\d+", oz)]
        ve = [F(x) for x in re.findall(r"\d+", oe)]
        assert vz == ve and len(vz) == 1, (oz, oe)
        out.append(vz[0] == rise)
    return out
