"""Checks for src/data/items/civics/s116-technology-trade.yaml (116 sprint: 公De-Ⅴ-1~2 technology and participation,
ethical and legal problems; 公Df-Ⅴ-1~3 trade liberalisation, who gains and loses, and the WTO).

Only the computed key is checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q-lose, q1-q4, q6,
q7) are reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the key is recomputed (never from item["answer"]), in exact Fractions, from numbers parsed in BOTH locales
(which must agree):
- with a tariff t on a world price w, the domestic price is w + t (the chapter's small-country graph);
- imports at a price are quantity demanded minus quantity supplied in that row of the stem's table;
- tariff revenue = t x imports at the domestic price w + t.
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


def _table(stem: str) -> list[tuple[F, ...]]:
    """Rows of the stem's \\begin{array} table below the \\hline, as Fractions (price, Qd, Qs)."""
    m = re.search(r"\\hline(.*?)\\end\{array\}", stem, re.S)
    assert m, stem
    rows = []
    for raw in m.group(1).split(r"\\"):
        cells = [c.strip() for c in raw.split("&")]
        if cells == [""]:
            continue
        rows.append(tuple(_num(c) for c in cells))
    return rows


def _first_int(s: str) -> F:
    m = re.search(r"\d+", s)
    assert m, s
    return F(m.group(0))


def tt_tariff_revenue(item: dict) -> list[bool]:
    """q5: revenue = t * (Qd - Qs) at the domestic price w + t, read from the table."""
    zh, en = _stems(item)
    tz, te = _table(zh), _table(en)
    assert tz == te, (tz, te)
    wz = F(re.search(r"世界價格每盒(\d+)元", zh).group(1))
    we = F(re.search(r"world price is (\d+) 元 a box", en).group(1))
    t_z = F(re.search(r"每盒課(\d+)元關稅", zh).group(1))
    t_e = F(re.search(r"tariff of (\d+) 元 a box", en).group(1))
    assert (wz, t_z) == (we, t_e), ((wz, t_z), (we, t_e))
    pz = F(re.search(r"國內價格變成(\d+)元", zh).group(1))
    pe = F(re.search(r"domestic price becomes (\d+) 元", en).group(1))
    assert pz == pe == wz + t_z, (pz, pe, wz, t_z)
    rows = {r[0]: r for r in tz}
    _, qd, qs = rows[pz]
    imports = qd - qs
    assert imports > 0
    revenue = t_z * imports
    vals = []
    for oz, oe in _opts(item):
        vz, ve = _first_int(oz), _first_int(oe)
        assert vz == ve, (oz, oe)
        vals.append(vz)
    return [v == revenue for v in vals]
