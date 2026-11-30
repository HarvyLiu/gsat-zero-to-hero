"""Checks for src/data/items/geography/s116-united-states.yaml (116 sprint: 地Cg-Ⅴ-1~4).

Three items have computed keys (illustrative data):
- q2: January rainfall / July rainfall from the stem's table, and the climate that the seasonal pattern decides
  (winter-wet and summer-dry -> Mediterranean; summer-wet -> monsoon; otherwise rain all year -> temperate marine);
- q5: the saving from moving assembly = hours x wage in A - (hours x wage in B + transport), and the orientation
  (a location chosen by wages is labour oriented);
- q7: the suburbs' share of jobs = suburbs / (central city + suburbs) in each period.
Every number is parsed from BOTH locales, which must agree, and the options' numbers and words are parsed from
both locales too. Everything is exact (Fractions); item["answer"] is never read. The other items are conceptual
and are checked by the facts reviewer.
"""

from __future__ import annotations

import re
from fractions import Fraction as F

NUM = re.compile(r"\d+(?:\.\d+)?")


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"], strict=True))


def _nums(oz: str, oe: str) -> tuple[F, ...]:
    nz = tuple(F(x) for x in NUM.findall(oz))
    ne = tuple(F(x) for x in NUM.findall(oe))
    assert nz and nz == ne, (oz, oe)
    return nz


def _rows(stem: str) -> list[tuple[F, ...]]:
    body = stem.split(r"\hline", 1)[1].split("\\end{array}", 1)[0]
    rows = []
    for line in body.split(r"\\"):
        cells = [c.strip() for c in line.split("&")]
        if len(cells) >= 2 and all(NUM.fullmatch(c) for c in cells):
            rows.append(tuple(F(c) for c in cells))
    assert rows, stem
    return rows


def us_station_rain(item: dict) -> list[bool]:
    """q2: (January / July rainfall, climate decided by the seasonal pattern)."""
    zh, en = _stems(item)
    rz, re_ = _rows(zh), _rows(en)
    assert rz == re_ and all(len(r) == 2 for r in rz), (rz, re_)
    rain = {int(m): p for m, p in rz}
    assert 1 in rain and 7 in rain and rain[7] > 0, rain
    ratio = rain[1] / rain[7]
    # the chapter's rule: winter-wet, summer-dry -> Mediterranean; summer-wet, winter-dry -> monsoon; else marine
    if rain[1] >= 3 * rain[7]:
        climate = "med"
    elif rain[7] >= 3 * rain[1]:
        climate = "monsoon"
    else:
        climate = "marine"
    words = {"med": ("地中海", "Mediterranean"), "marine": ("海洋性", "marine"), "monsoon": ("季風", "monsoon")}
    out = []
    for oz, oe in _opts(item):
        (n,) = _nums(oz, oe)
        kinds = [k for k, (wz, we) in words.items() if wz in oz]
        kinds_en = [k for k, (wz, we) in words.items() if we in oe]
        assert len(kinds) == 1 and kinds == kinds_en, (oz, oe)
        out.append(n == ratio and kinds[0] == climate)
    return out


def us_assembly_saving(item: dict) -> list[bool]:
    """q5: saving per batch from moving assembly to B, and the orientation (by wages -> labour)."""
    zh, en = _stems(item)
    bz = re.search(r"每組裝(\d+)件產品需要(\d+)小時的人工", zh)
    wz = re.search(r"甲地是(\d+)元，乙地是(\d+)元", zh)
    tz = re.search(r"每\d+件產品要多付(\d+)元的運費", zh)
    be = re.search(r"Assembling (\d+) products takes (\d+) hours of labour", en)
    we = re.search(r"costs (\d+) 元 in A and (\d+) 元 in B", en)
    te = re.search(r"pays an extra (\d+) 元 of transport", en)
    assert all((bz, wz, tz, be, we, te)), (bz, wz, tz, be, we, te)
    vz = tuple(F(x) for x in (*bz.groups(), *wz.groups(), *tz.groups()))
    ve = tuple(F(x) for x in (*be.groups(), *we.groups(), *te.groups()))
    assert vz == ve, (vz, ve)
    _batch, hours, wage_a, wage_b, transport = vz
    saving = hours * wage_a - (hours * wage_b + transport)
    assert saving > 0
    out = []
    for oz, oe in _opts(item):
        (n,) = _nums(oz, oe)
        labour = "勞力" in oz
        assert labour == ("labour" in oe) and (labour or ("技術" in oz and "technology" in oe)), (oz, oe)
        out.append(n == saving and labour)
    return out


def us_suburb_jobs(item: dict) -> list[bool]:
    """q7: suburbs' share of all jobs (%) in period 1 and in period 2."""
    zh, en = _stems(item)
    rz, re_ = _rows(zh), _rows(en)
    assert rz == re_ and len(rz) == 2 and all(len(r) == 3 for r in rz), (rz, re_)
    rows = {int(r[0]): r[1:] for r in rz}
    shares = tuple(s / (c + s) * 100 for c, s in (rows[1], rows[2]))
    out = []
    for oz, oe in _opts(item):
        nums = _nums(oz, oe)
        assert len(nums) == 2, (oz, oe)
        out.append(nums == shares)
    return out
