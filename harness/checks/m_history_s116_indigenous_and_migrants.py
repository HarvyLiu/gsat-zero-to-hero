"""Checks for src/data/items/history/s116-indigenous-and-migrants.yaml (116 sprint: 歷Ba-Ⅴ-1, Ba-Ⅴ-2, Bb-Ⅴ-1,
Bb-Ⅴ-2: indigenous peoples and migrants).

Only the computed key is checked here (社會 rule, harness/README.md); the other items are conceptual and are
reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the key is recomputed (never from item["answer"]), with exact integers:
- 民國元年 = 1912, so a 民國 year n is the common-era year n + 1911 (國小 recap, history batch-1 addendum).
- q2: the constitutional rename in that year, from the addendum (s116-indigenous-and-migrants): the 1994
  amendment changed the name to 原住民, the 1997 amendment to 原住民族. Numbers are parsed from both locales,
  which must agree.
"""

from __future__ import annotations

import re

ROC_OFFSET = 1911  # 民國元年 = 1912

# Additional Articles of the Constitution: common-era year -> the name it brought in (addendum)
AMENDMENT_NAME = {1994: "原住民", 1997: "原住民族"}


def roc_to_ce(n: int) -> int:
    return n + ROC_OFFSET


def rename_from_roc_year(item: dict) -> list[bool]:
    """q2: an amendment dated only by a 民國 year; which name did it bring in?"""
    zh = item["text"]["zh-tw"]["stem"]
    en = item["text"]["en"]["stem"]
    mz = re.search(r"民國(\d+)年修憲", zh)
    me = re.search(r"Republic year (\d+)", en)
    assert mz and me, (zh, en)
    roc_z, roc_e = int(mz.group(1)), int(me.group(1))
    assert roc_z == roc_e, (roc_z, roc_e)
    ce = roc_to_ce(roc_z)
    assert ce in AMENDMENT_NAME, ce
    zo = item["text"]["zh-tw"]["options"]
    eo = item["text"]["en"]["options"]
    assert len(zo) == len(eo)
    # each en option starts with the zh name it renders
    for z, e in zip(zo, eo):
        assert e.startswith(z + " "), (z, e)
    # the other amendment's name is a distractor (the wrong-year slip the explanation names)
    assert set(AMENDMENT_NAME.values()) <= set(zo), zo
    return [o == AMENDMENT_NAME[ce] for o in zo]
