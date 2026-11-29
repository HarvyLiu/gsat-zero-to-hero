"""Checks for src/data/items/geography/s116-taiwan-and-world.yaml (116 sprint: 地Ca-Ⅴ-1~4: Taiwan's position and
environment, indigenous peoples and the Austronesian languages, place names and the immigrant society, and
Taiwan's economy in the world).

Only the computed key is checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q-name, q2-q7)
and the drawing item q8 are reviewed by the facts reviewer. How the key is recomputed (never from item["answer"]):
- Temperature falls linearly with height at the rate the stem gives (degrees per step of metres), so the lowest
  elevation where the yearly mean is at most T_max is base + (T_base - T_max) / rate * step (exact Fractions).
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re
from fractions import Fraction as F


def stem_values(item: dict, zh_pat: str, en_pat: str) -> dict[str, F]:
    """Named numbers a stem states, parsed from both locales; they must agree."""
    mz = re.search(zh_pat, item["text"]["zh-tw"]["stem"])
    me = re.search(en_pat, item["text"]["en"]["stem"])
    assert mz and me, (zh_pat, en_pat)
    vz = {k: F(v) for k, v in mz.groupdict().items()}
    ve = {k: F(v) for k, v in me.groupdict().items()}
    assert vz == ve, (vz, ve)
    return vz


def option_values(item: dict) -> list[F]:
    """The single number in each option, from both locales (they must agree)."""
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]):
        (vz,) = [F(x) for x in re.findall(r"\d+(?:\.\d+)?", oz)]
        (ve,) = [F(x) for x in re.findall(r"\d+(?:\.\d+)?", oe)]
        assert vz == ve, (oz, oe)
        out.append(vz)
    return out


def temp_at(elev: F, base: F, t_base: F, rate: F, step: F) -> F:
    """Yearly mean at an elevation, falling `rate` degrees per `step` metres above the base."""
    return t_base - rate * (elev - base) / step


def tw_farm_elevation(item: dict) -> list[bool]:
    """q1: foot elevation and yearly mean, lapse (degrees per step of metres), crop's maximum yearly mean.
    Key: the least elevation whose yearly mean is at most the maximum."""
    v = stem_values(
        item,
        r"山腳海拔(?P<base>\d+)公尺，年均溫(?P<t0>\d+)℃。題目給定：氣溫隨高度每升高(?P<step>\d+)公尺，降低約(?P<rate>\d+)℃。.*年均溫不高於(?P<tmax>\d+)℃",
        r"foot of a mountain is at (?P<base>\d+) metres, with a mean annual temperature of (?P<t0>\d+)℃\. Given: temperature falls by about (?P<rate>\d+)℃ for every (?P<step>\d+) metres of height\..*no more than (?P<tmax>\d+)℃",
    )
    base, t0, step, rate, tmax = v["base"], v["t0"], v["step"], v["rate"], v["tmax"]
    key = base + (t0 - tmax) / rate * step
    opts = option_values(item)
    # the explain: 9 degrees, 1500 m above the foot, 1700 m; distractor temperatures 14.2, 15.4 and 11.2
    assert t0 - tmax == 9 and key == 1700
    temps = {o: temp_at(o, base, t0, rate, step) for o in opts}
    assert temps[F(1500)] == F("14.2") and temps[F(1300)] == F("15.4") and temps[F(2000)] == F("11.2")
    # exactly one option is the least height that is cold enough; every lower option is too warm
    assert all(temps[o] > tmax for o in opts if o < key) and temps[key] == tmax
    return [o == key for o in opts]
