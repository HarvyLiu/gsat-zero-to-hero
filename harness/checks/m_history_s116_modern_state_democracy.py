"""Checks for src/data/items/history/s116-modern-state-democracy.yaml (116 sprint: 歷Da-Ⅴ-1, Da-Ⅴ-3, Db-Ⅴ-1,
Db-Ⅴ-3: from local to central, schooling, language and infrastructure, movements under Japanese rule and post-war
social movements).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q-kokugo,
q-before87, q3-q7) are reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the keys are recomputed (never from item["answer"]):
- q1: 民國 year to 公元 by 公元 = 民國 + 1911 (民國元年 = 1912), then whether that year lies inside the Kinmen-Matsu
  battlefield administration (1956-1992, owner-accepted textbook fact, research/history-batch1-2026-12-05.md).
- q2: four events ordered by year; the years are owner-accepted textbook facts (same file), kept in YEARS below.
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re

MINGUO_OFFSET = 1911  # 公元 = 民國 + 1911
BATTLEFIELD_ADMIN = (1956, 1992)  # 金門、馬祖 戰地政務, inclusive
MARTIAL_LAW_LIFTED = 1987  # Taiwan, 1987-07-15

# q2: owner-accepted years (research/history-batch1-2026-12-05.md, s116-modern-state-democracy)
YEARS = {
    "縱貫鐵路通車": 1908,
    "公學校設立": 1898,
    "鐵路由基隆延到新竹": 1893,
    "公學校與小學校改為共學": 1922,
}
# the en stem's labels for the same events (both locales must name the same event under the same letter)
EN_LABELS = {
    "the north–south trunk railway opens": "縱貫鐵路通車",
    "public schools are set up": "公學校設立",
    "the railway is extended from Keelung to Hsinchu": "鐵路由基隆延到新竹",
    "public and primary schools change to shared schooling": "公學校與小學校改為共學",
}
ZH_LETTERS = "甲乙丙丁"
EN_LETTERS = "ABCD"


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def msd_kinmen_doc(item: dict) -> list[bool]:
    """q1: a Kinmen document dated 民國78年 mentions battlefield administration; is "it must be fake" right?"""
    zh, en = _stems(item)
    mz = re.search(r"民國(\d+)年", zh)
    me = re.search(r"Republic year (\d+)", en)
    assert mz and me, (zh, en)
    mg = int(mz.group(1))
    assert mg == int(me.group(1)), (mz.group(1), me.group(1))
    assert str(MARTIAL_LAW_LIFTED) in zh and str(MARTIAL_LAW_LIFTED) in en
    year = mg + MINGUO_OFFSET
    inside = BATTLEFIELD_ADMIN[0] <= year <= BATTLEFIELD_ADMIN[1]
    # the claim "it must be fake because martial law was lifted in 1987" is right only if the date falls outside
    # the battlefield administration; inside it, the claim is wrong
    claim_right = not inside
    out = []
    for oz, oe in _opts(item):
        verdict_right = oz.startswith("小明對")
        assert verdict_right == oe.startswith("Ming is right"), (oz, oe)
        yz = re.search(rf"民國{mg}年是(\d{{4}})年", oz)
        ye = re.search(rf"year {mg} is (\d{{4}})", oe)
        stated = int(yz.group(1)) if yz else None
        assert stated == (int(ye.group(1)) if ye else None), (oz, oe)
        # an option that names no conversion (it reasons only from "after 1987") cannot be the key
        ok = verdict_right == claim_right and stated == year
        if ok and not claim_right:
            # the key must also give the right end year of the battlefield administration
            ok = str(BATTLEFIELD_ADMIN[1]) in oz and str(BATTLEFIELD_ADMIN[1]) in oe
        out.append(ok)
    return out


def msd_order(item: dict) -> list[bool]:
    """q2: order four events (railway to Hsinchu, public schools, trunk railway, shared schooling) by year."""
    zh, en = _stems(item)
    events = {}
    for letter in ZH_LETTERS:
        m = re.search(letter + r"、([^　\s]+)", zh)
        assert m, (letter, zh)
        events[letter] = m.group(1)
    assert set(events.values()) == set(YEARS), events
    en_events = dict(re.findall(r"\(([A-D])\) (.+?)(?= \([A-D]\)|$)", en))
    assert set(en_events) == set(EN_LETTERS), en_events
    for le, lz in zip(EN_LETTERS, ZH_LETTERS):
        assert EN_LABELS[en_events[le].strip()] == events[lz], (le, en_events[le], events[lz])
    order = "".join(sorted(ZH_LETTERS, key=lambda c: YEARS[events[c]]))
    to_zh = dict(zip(EN_LETTERS, ZH_LETTERS))
    out = []
    for oz, oe in _opts(item):
        assert "".join(to_zh[c] for c in oe) == oz, (oz, oe)
        out.append(oz == order)
    return out
