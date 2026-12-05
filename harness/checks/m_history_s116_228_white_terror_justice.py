"""Checks for src/data/items/history/s116-228-white-terror-justice.yaml (116 sprint: 歷Db-Ⅴ-2: the 228 Incident,
the White Terror and transitional justice).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q-ends, q-oral, q1, q3,
q4, q6) are reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the keys are recomputed (never from item["answer"]):
- q-turn: the earliest of four milestones by year.
- q2: four events ordered by year.
- q5: which pair of milestones is (a 228 measure, then a martial-law-period measure of the same kind), earlier first.
- q7: 民國 year to 公元 by 公元 = 民國 + 1911 (民國元年 = 1912), then the event of that year.
Every year is an owner-accepted textbook fact (research/history-batch2-2026-12-05.md, s116-228-white-terror-justice).
Numbers are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re

MINGUO_OFFSET = 1911  # 公元 = 民國 + 1911

# q-turn: option text (zh, en) -> year
TURN = {
    "政府發表二二八事件的研究報告": ("The government published a research report on the 228 Incident", 1992),
    "總統代表政府道歉": ("The president apologised on behalf of the government", 1995),
    "民間團體開始公開紀念二二八": ("A civic group began public commemoration of 228", 1987),
    "2月28日成為國定假日": ("28 February became a national holiday", 1997),
}

# q2 and q7: events (zh label -> (en label, year))
EVENTS = {
    "雷震被捕": ("Lei Chen is arrested", 1960),
    "鄒族領袖高一生遭處決": ("Kao Yi-sheng, a Tsou leader, is executed", 1954),
    "高雄發生美麗島事件": ("the Formosa Incident takes place in Kaohsiung", 1979),
    "《懲治叛亂條例》廢止": ("the Statute for the Punishment of Rebellion is repealed", 1991),
    "美麗島事件": ("The Formosa Incident", 1979),
    "柏楊被捕": ("Bo Yang is arrested", 1968),
    "陳文成被發現死在臺大": ("Chen Wen-chen is found dead at National Taiwan University", 1981),
}

# q5: milestone keyword (zh, en) -> (topic, kind, year); topic "228" or "ml" (martial-law-period cases), or "all"
MILESTONES = {
    ("二二八補償條例", "228 compensation act"): ("228", "redress", 1995),
    ("戒嚴時期審判案件補償條例", "compensation act for martial-law trial cases"): ("ml", "redress", 1998),
    ("二二八紀念碑", "228 Memorial Monument"): ("228", "memory", 1995),
    ("和平紀念日", "Peace Memorial Day"): ("228", "memory", 1997),
    ("促進轉型正義條例", "Act on Promoting Transitional Justice"): ("all", "law", 2017),
    ("促進轉型正義委員會", "Transitional Justice Commission"): ("all", "body", 2018),
    ("二二八事件研究報告", "Research Report on the 228 Incident"): ("228", "truth", 1992),
    ("總統代表政府道歉", "president's apology"): ("228", "apology", 1995),
}

ZH_LETTERS = "甲乙丙丁"
EN_LETTERS = "ABCD"


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def tw_first(item: dict) -> list[bool]:
    """q-turn: which of four milestones came first?"""
    years = []
    for oz, oe in _opts(item):
        assert oz in TURN, oz
        en, year = TURN[oz]
        assert oe == en, (oz, oe)
        years.append(year)
    return [y == min(years) for y in years]


def tw_order(item: dict) -> list[bool]:
    """q2: order four events of the martial-law period by year."""
    zh, en = _stems(item)
    zh_events = dict(re.findall(r"([甲乙丙丁])：([^。]+)。", zh))
    en_events = dict(re.findall(r"\b([A-D]): ([^.]+)\.", en))
    assert set(zh_events) == set(ZH_LETTERS), zh_events
    assert set(en_events) == set(EN_LETTERS), en_events
    year = {}
    for lz, le in zip(ZH_LETTERS, EN_LETTERS):
        label = zh_events[lz]
        assert label in EVENTS, label
        assert EVENTS[label][0] == en_events[le], (label, en_events[le])
        year[lz] = EVENTS[label][1]
    order = "".join(sorted(ZH_LETTERS, key=lambda c: year[c]))
    to_zh = dict(zip(EN_LETTERS, ZH_LETTERS))
    out = []
    for oz, oe in _opts(item):
        seq_z = "".join(re.findall(r"[甲乙丙丁]", oz))
        seq_e = "".join(to_zh[c] for c in re.findall(r"[A-D]", oe))
        assert seq_z == seq_e and len(seq_z) == 4, (oz, oe)
        out.append(seq_z == order)
    return out


def _milestones(text: str, lang: int) -> list[tuple[int, tuple[str, str, int]]]:
    """Milestones named in an option, with their position, so the pair keeps the option's order."""
    found = []
    for keys, info in MILESTONES.items():
        pos = text.find(keys[lang])
        if pos >= 0:
            found.append((pos, info))
    return sorted(found)


def tw_pair(item: dict) -> list[bool]:
    """q5: which pair shows a 228 measure starting before a martial-law-period measure of the same kind?"""
    out = []
    for oz, oe in _opts(item):
        mz = _milestones(oz, 0)
        me = _milestones(oe, 1)
        assert len(mz) == 2 and [i for _, i in mz] == [i for _, i in me], (oz, oe)
        # the years the option states must be the accepted years, in both locales
        yz = [int(y) for y in re.findall(r"(\d{4})年", oz)]
        ye = [int(y) for y in re.findall(r"\b(\d{4})\b", oe)]
        expected = [i[2] for _, i in mz]
        assert yz == expected and ye == expected, (oz, oe, expected)
        (t1, k1, y1), (t2, k2, y2) = (i for _, i in mz)
        out.append(t1 == "228" and t2 == "ml" and k1 == k2 and y1 < y2)
    return out


def tw_minguo(item: dict) -> list[bool]:
    """q7: an interviewee remembers something from 民國68年; which event matches that year?"""
    zh, en = _stems(item)
    mz = re.search(r"民國(\d+)年", zh)
    me = re.search(r"Republic year (\d+)", en)
    assert mz and me and mz.group(1) == me.group(1), (zh, en)
    year = int(mz.group(1)) + MINGUO_OFFSET
    out = []
    for oz, oe in _opts(item):
        assert oz in EVENTS, oz
        en_label, y = EVENTS[oz]
        assert oe == en_label, (oz, oe)
        out.append(y == year)
    return out
