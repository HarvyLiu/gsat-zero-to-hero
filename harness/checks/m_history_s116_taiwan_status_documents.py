"""Checks for src/data/items/history/s116-taiwan-status-documents.yaml (116 sprint: 歷Da-Ⅴ-2, international politics
and Taiwan's status: treaties, declarations, resolutions and communiqués).

Only the computed keys are checked here (社會 rule, harness/README.md); the conceptual items (q-turn, q-2758, q3-q6)
are reviewed by the facts reviewer, and q7 is a written item with a rubric.
How the keys are recomputed (never from item["answer"]):
- q1: four documents ordered by year; the years are owner-accepted textbook facts
  (research/history-batch2-2026-12-05.md, s116-taiwan-status-documents), kept in YEARS below.
- q2: 民國 year and month to 公元 by 公元 = 民國 + 1911 (民國元年 = 1912), then the one event whose year AND month
  match; the event dates are owner-accepted textbook facts (same file), kept in EVENTS below.
Numbers and labels are parsed from both locales, which must agree.
"""

from __future__ import annotations

import re

MINGUO_OFFSET = 1911  # 公元 = 民國 + 1911

# q1: owner-accepted years (research/history-batch2-2026-12-05.md)
YEARS = {
    "聯合國大會通過第2758號決議": 1971,  # 1971-10-25
    "舊金山和約簽署": 1951,  # 1951-09-08
    "開羅宣言發表": 1943,  # released 1943-12-01
    "中美共同防禦條約簽署": 1954,  # 1954-12
}
EN_LABELS = {
    "the UN General Assembly adopts Resolution 2758": "聯合國大會通過第2758號決議",
    "the San Francisco treaty is signed": "舊金山和約簽署",
    "the Cairo Declaration is released": "開羅宣言發表",
    "the Sino-American Mutual Defense Treaty is signed": "中美共同防禦條約簽署",
}
ZH_LETTERS = "甲乙丙丁"
EN_LETTERS = "ABCD"

# q2: owner-accepted (year, month) of each option's event (same file)
EVENTS = {
    "聯合國大會通過第2758號決議": (1971, 10),  # 1971-10-25
    "美國與中華人民共和國發表上海公報": (1972, 2),  # 1972-02-28
    "日本與中華人民共和國發表聯合聲明": (1972, 9),  # 1972-09-29
    "中美共同防禦條約簽署": (1954, 12),  # 1954-12
}
EN_EVENTS = {
    "The UN General Assembly adopts Resolution 2758": "聯合國大會通過第2758號決議",
    "The US and the People's Republic of China issue the Shanghai Communiqué": "美國與中華人民共和國發表上海公報",
    "Japan and the People's Republic of China issue a joint statement": "日本與中華人民共和國發表聯合聲明",
    "The Sino-American Mutual Defense Treaty is signed": "中美共同防禦條約簽署",
}


def _stems(item: dict) -> tuple[str, str]:
    return item["text"]["zh-tw"]["stem"], item["text"]["en"]["stem"]


def _opts(item: dict) -> list[tuple[str, str]]:
    return list(zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"]))


def tsd_order(item: dict) -> list[bool]:
    """q1: order 2758, San Francisco, Cairo and the Mutual Defense Treaty by year."""
    zh, en = _stems(item)
    events = {}
    for letter in ZH_LETTERS:
        m = re.search(letter + r"、([^　\s]+)", zh)
        assert m, (letter, zh)
        events[letter] = m.group(1)
    assert set(events.values()) == set(YEARS), events
    assert len(set(YEARS[e] for e in events.values())) == 4, "years must differ"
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


def tsd_folder(item: dict) -> list[bool]:
    """q2: a folder dated only 民國Y年M月; which event matches the converted year and month."""
    zh, en = _stems(item)
    mz = re.search(r"民國(\d+)年(\d+)月", zh)
    me = re.search(r"Republic year (\d+), month (\d+)", en)
    assert mz and me, (zh, en)
    assert (mz.group(1), mz.group(2)) == (me.group(1), me.group(2)), (mz.groups(), me.groups())
    target = (int(mz.group(1)) + MINGUO_OFFSET, int(mz.group(2)))
    out = []
    for oz, oe in _opts(item):
        assert oz in EVENTS, oz
        assert EN_EVENTS[oe] == oz, (oz, oe)
        out.append(EVENTS[oz] == target)
    assert sum(out) == 1, out
    return out
