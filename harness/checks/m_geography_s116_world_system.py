"""Checks for src/data/items/geography/s116-world-system.yaml (116 sprint: 地Bg-Ⅴ-1~4: regional
interdependence and unequal exchange, spread and backwash, core-semi-periphery-periphery, flow maps).

Only the computed keys are checked here (社會 rule, harness/README.md); conceptual items (q-spread, q2, q3, q4,
q6) and the written item q8 are reviewed by the facts reviewer. How the keys are recomputed (never from
item["answer"]):
- Terms of exchange: tonnes of raw material per machine = machine price / raw-material price (exact
  Fractions). With price factors, the goods a fixed export buys scale by (export price factor) / (import
  price factor); with price indices, the same holds year by year against year 0.
- Flow maps: a flow is (line width / legend width) x legend amount, so a width difference converts the same
  way; a drawn width is amount / (amount per unit width).
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def stem_numbers(item: dict, zh_pat: str, en_pat: str) -> tuple[F, ...]:
    """Numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"])
    me = re.search(en_pat, item["text"]["en"]["stem"])
    assert mz and me, (zh_pat, en_pat)
    vz = tuple(F(g) for g in mz.groups())
    ve = tuple(F(g) for g in me.groups())
    assert vz == ve, (vz, ve)
    return vz


def option_values(item: dict) -> list[F]:
    """The single number (integer or decimal) in each option, from both locales (they must agree)."""
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        (vz,) = [F(x) for x in re.findall(r"\d+(?:\.\d+)?", oz)]
        (ve,) = [F(x) for x in re.findall(r"\d+(?:\.\d+)?", oe)]
        assert vz == ve, (oz, oe)
        out.append(vz)
    return out


# --- terms of exchange ------------------------------------------------------------------------------


def tonnes_per_machine(machine_price: F, raw_price: F) -> F:
    return F(machine_price) / F(raw_price)


def ws_turn_terms(item: dict) -> list[bool]:
    """q-turn: old and new prices of the raw material (per tonne) and the machine; tonnes per machine now."""
    raw_old, mach_old, raw_new, mach_new = stem_numbers(
        item,
        r"過去原料每噸賣(\d+)元，機械每臺賣(\d+)元；現在原料跌到每噸(\d+)元，機械漲到每臺(\d+)元",
        r"used to sell for (\d+) 元 and a machine for (\d+) 元; now the raw material has fallen to (\d+) 元 a tonne and a machine has risen to (\d+) 元",
    )
    key = tonnes_per_machine(mach_new, raw_new)
    # the dialogue and explain: 5 tonnes before, 10 now, twice as much
    assert tonnes_per_machine(mach_old, raw_old) == 5 and key == 10
    # distractors the explain names: old prices; only the raw price fell; only the machine price rose
    assert {tonnes_per_machine(mach_old, raw_new), tonnes_per_machine(mach_new, raw_old)} == {F(8), F(25, 4)}
    return [v == key for v in option_values(item)]


def stem_table(item: dict) -> list[tuple[F, ...]]:
    """Rows of the three-column array table in a stem (numbers only), from both locales (they must agree)."""
    def rows(s: str) -> list[tuple[F, ...]]:
        return [tuple(F(x) for x in r) for r in re.findall(r"(\d+)&(\d+)&(\d+)(?=\\\\|\\end)", s)]
    rz, ren = rows(item["text"]["zh-tw"]["stem"]), rows(item["text"]["en"]["stem"])
    assert rz and rz == ren, (rz, ren)
    return rz


def ws_terms_index(item: dict) -> list[bool]:
    """q1: year, export (banana) price index and import (tractor) price index; the tractors a shipload buys
    scale by export index / import index relative to year 0. Key: the first year that factor is below 1/2."""
    table = stem_table(item)
    y0, p0, q0 = table[0]
    assert y0 == 0 and p0 == q0 == 100
    factor = {y: (p / p0) / (q / q0) for y, p, q in table}
    key = min(y for y, f in factor.items() if f < F(1, 2))
    assert key == 15 and factor[F(15)] == F(7, 15)  # the explain's 70/150, about 0.47
    # the explain's other values: year 5, 10 and 20
    assert factor[F(5)] == F(9, 14) and factor[F(10)] == F(8, 15) and factor[F(20)] == F(3, 8)
    years = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        (vz,) = re.findall(r"第(\d+)年", oz)
        (ve,) = re.findall(r"Year (\d+)", oe)
        assert vz == ve, (oz, oe)
        years.append(F(vz))
    return [y == key for y in years]


# --- flow maps ----------------------------------------------------------------------------------------


def flow_amount(width: F, legend_width: F, legend_amount: F) -> F:
    return F(width) / F(legend_width) * F(legend_amount)


def ws_flow_difference(item: dict) -> list[bool]:
    """q5: legend width and amount; the two line widths; how many more trips go the wider way."""
    lw, la, w1, w2 = stem_numbers(
        item,
        r"線寬(\d+) mm代表(\d+)人次。從戊地到己地的線寬(\d+) mm，從己地到戊地的線寬(\d+) mm",
        r"line width of (\d+) millimetres stands for (\d+) trips\. The line from place E to place F is (\d+) millimetres wide, and the line from F to E is (\d+) millimetres",
    )
    key = flow_amount(w1, lw, la) - flow_amount(w2, lw, la)
    assert key == 75000
    return [v == key for v in option_values(item)]


def ws_draw_flows(item: dict) -> bool:
    """q7 (mixed): amount per centimetre of width and the two flows; the rubric and model must give the
    widths the legend yields (3 and 0.5 centimetres)."""
    per_cm, ab, ba = stem_numbers(
        item,
        r"線寬1公分代表(\d+)公噸。一年內從庚地運到辛地的貨物有(\d+)公噸，從辛地運到庚地的有(\d+)公噸",
        r"width of 1 centimetre stands for (\d+) tonnes\. In one year (\d+) tonnes of goods go from G to H, and (\d+) tonnes from H to G",
    )
    w_ab, w_ba = F(ab) / per_cm, F(ba) / per_cm
    assert (w_ab, w_ba) == (F(3), F(1, 2))

    def fmt(w: F) -> str:
        return str(w.numerator) if w.denominator == 1 else str(float(w))

    crit = {c["id"]: c["text"] for c in item["rubric"]["criteria"]}
    model_zh, model_en = item["model"]["zh-tw"], item["model"]["en"]
    return bool(
        f"約{fmt(w_ab)}公分" in crit["width-gh"]["zh-tw"] and f"about {fmt(w_ab)} centimetres" in crit["width-gh"]["en"]
        and f"約{fmt(w_ba)}公分" in crit["width-hg"]["zh-tw"] and f"about {fmt(w_ba)} centimetres" in crit["width-hg"]["en"]
        and f"寬{fmt(w_ab)}公分的線，箭頭指向辛地" in model_zh and f"寬{fmt(w_ba)}公分的線，箭頭指向庚地" in model_zh
        and f"{fmt(w_ab)} centimetres wide with its arrowhead pointing to H" in model_en
        and f"{fmt(w_ba)} centimetres wide with its arrowhead pointing to G" in model_en
    )
