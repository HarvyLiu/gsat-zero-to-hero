"""Checks for src/data/items/history/s116-how-we-know-the-past.yaml (116 sprint: 歷A-Ⅴ-1: sources, facts and
interpretations).

Only the computed key is checked here (社會 rule, harness/README.md); the other items are conceptual and are
reviewed by the facts reviewer, and q8 is a written item with a rubric.
How the key is recomputed (never from item["answer"]), with exact integers:
- 民國元年 = 1912, so a 民國 year n is the common-era year n + 1911 (國小 recap, history batch-1 addendum).
- q3: the span between a 民國 year and a common-era year in the stem. Numbers are parsed from both locales, which
  must agree.
"""

from __future__ import annotations

import re

ROC_OFFSET = 1911  # 民國元年 = 1912


def roc_to_ce(n: int) -> int:
    return n + ROC_OFFSET


def _years(s: str) -> int:
    m = re.fullmatch(r"(\d+)\s*(?:年|years?)", s.strip())
    assert m, s
    return int(m.group(1))


def hk_diary_span(item: dict) -> list[bool]:
    """q3: first page dated 民國 n, last page dated a common-era year; how many years apart?"""
    zh = item["text"]["zh-tw"]["stem"]
    en = item["text"]["en"]["stem"]
    mz = re.search(r"「民國(\d+)年」.*「(\d{4})年」", zh)
    me = re.search(r'"Republic year (\d+)".*"(\d{4})"', en)
    assert mz and me, (zh, en)
    roc_z, ce_z = int(mz.group(1)), int(mz.group(2))
    roc_e, ce_e = int(me.group(1)), int(me.group(2))
    assert (roc_z, ce_z) == (roc_e, ce_e), ((roc_z, ce_z), (roc_e, ce_e))
    span = ce_z - roc_to_ce(roc_z)
    assert span > 0
    zo = [_years(o) for o in item["text"]["zh-tw"]["options"]]
    eo = [_years(o) for o in item["text"]["en"]["options"]]
    assert zo == eo, (zo, eo)
    # the distractors come from the wrong offsets the explanation names: +1912, +1910 and +1900
    assert {ce_z - (roc_z + 1912), ce_z - (roc_z + 1910), ce_z - (roc_z + 1900)} <= set(zo)
    return [v == span for v in zo]
