"""Checks for src/data/items/history/s116-economy-and-cultures.yaml (116 sprint: 歷Ca-Ⅴ-1, Ca-Ⅴ-2, Cb-Ⅴ-1,
Cb-Ⅴ-2, Cb-Ⅴ-3: trade, land, indigenous cultures, religions, literature and art).

Only the computed or ordered keys are checked here (社會 rule, harness/README.md); the other items are conceptual
and are reviewed by the facts reviewer, and q8 is a written item with a rubric.
How each key is recomputed (never from item["answer"]), with exact integers:
- 民國元年 = 1912, so a 民國 year n is the common-era year n + 1911 (國小 recap, history batch-1 addendum).
- q2: the 民國 year in the stem -> common-era year, and the post-war stage by the accepted textbook periods
  (1950s import substitution, 1960s export expansion, 1980 Hsinchu science park as high technology).
- q7: the accepted years of four literature and art events; the key is the option in ascending year order.
Numbers and labels are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re

ROC_OFFSET = 1911  # 民國元年 = 1912

# post-war stages (accepted facts, research/history-batch1-2026-12-05.md); label in zh and en
STAGES = {
    "import": ("進口替代", "import substitution"),
    "export": ("出口擴張", "export expansion"),
    "hitech": ("高科技產業", "high-technology industry"),
}


def roc_to_ce(n: int) -> int:
    return n + ROC_OFFSET


def stage_of(year: int) -> str:
    if 1950 <= year <= 1959:
        return "import"
    if 1960 <= year <= 1969:
        return "export"
    if year >= 1980:
        return "hitech"
    raise AssertionError(year)


def ec_kaohsiung_zone(item: dict) -> list[bool]:
    """q2: 民國 n -> common-era year, and the post-war stage it falls in."""
    zh = item["text"]["zh-tw"]
    en = item["text"]["en"]
    mz = re.search(r"民國(\d+)年", zh["stem"])
    me = re.search(r"Republic year (\d+)", en["stem"])
    assert mz and me, (zh["stem"], en["stem"])
    n = int(mz.group(1))
    assert n == int(me.group(1))
    year = roc_to_ce(n)
    stage = stage_of(year)
    out = []
    for oz, oe in zip(zh["options"], en["options"], strict=True):
        yz, sz = re.fullmatch(r"(\d{4})年；(.+)", oz).groups()
        ye, se = re.fullmatch(r"(\d{4}); (.+)", oe).groups()
        assert yz == ye, (oz, oe)
        kz = [k for k, (z, _) in STAGES.items() if z == sz]
        ke = [k for k, (_, e) in STAGES.items() if e == se]
        assert kz and kz == ke, (oz, oe)
        out.append(int(yz) == year and kz[0] == stage)
    return out


# accepted years (research/history-batch1-2026-12-05.md): label -> (zh label, en label, year). These are fixed
# constants by design: the q7 stem gives no years (the student recalls the order), so they cannot be parsed from it.
EVENTS = [
    ("櫟社成立", "Li Society founded", 1902),
    ("陳澄波入選帝展", "Chen Cheng-po at Teiten", 1926),
    ("陳進入選帝展", "Chen Jin at Teiten", 1934),
    ("鄉土文學論戰", "nativist debate", 1977),
]


def ec_lit_art_order(item: dict) -> list[bool]:
    """q7: the option whose events are in ascending year order."""
    zy = {z: y for z, _, y in EVENTS}
    ey = {e: y for _, e, y in EVENTS}
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"], strict=True):
        lz = [zy[x.strip()] for x in oz.split("→")]
        le = [ey[x.strip()] for x in oe.split("→")]
        assert lz == le and sorted(lz) == sorted(zy.values()), (oz, oe)
        out.append(lz == sorted(lz))
    return out
