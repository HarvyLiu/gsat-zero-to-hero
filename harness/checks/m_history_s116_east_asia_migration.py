"""Checks for src/data/items/history/s116-east-asia-migration.yaml (116 sprint: 歷Ha-Ⅴ-1, Ha-Ⅴ-2, Hb-Ⅴ-1,
Hb-Ⅴ-2: people on the move in East Asia).

Only the computed key is checked here (社會 rule, harness/README.md); the other items are conceptual and are
reviewed by the facts reviewer, and q7 is a written item with a rubric.
How the key is recomputed (never from item["answer"]), with exact integers:
- 民國元年 = 1912, so a 民國 year n is the common-era year n + 1911 (history batch-1 addendum, period labels).
- q8: the United States repealed the Chinese Exclusion Act in 1943 (history batch-2 addendum,
  s116-east-asia-migration). A letter dated 民國 n that reports the repeal "just now" agrees with the record
  exactly when n + 1911 == 1943. The 民國 year is parsed from both locales, which must agree; each option's
  common-era year is parsed from both locales too, and an option is right when it gives the correct conversion
  AND the matching verdict (agree / not agree).
"""

from __future__ import annotations

import re

ROC_OFFSET = 1911  # 民國元年 = 1912
EXCLUSION_ACT_REPEALED = 1943


def roc_to_ce(n: int) -> int:
    return n + ROC_OFFSET


def letter_date_matches_repeal(item: dict) -> list[bool]:
    """q8: a letter dated only by a 民國 year reports the repeal; do date and content agree?"""
    zh = item["text"]["zh-tw"]
    en = item["text"]["en"]
    mz = re.search(r"民國(\d+)年", zh["stem"])
    me = re.search(r"Republic year (\d+)", en["stem"])
    assert mz and me, (zh["stem"], en["stem"])
    roc_z, roc_e = int(mz.group(1)), int(me.group(1))
    assert roc_z == roc_e, (roc_z, roc_e)
    ce = roc_to_ce(roc_z)
    agrees = ce == EXCLUSION_ACT_REPEALED
    zo, eo = zh["options"], en["options"]
    assert len(zo) == len(eo) == 4
    result = []
    for z, e in zip(zo, eo):
        yz = re.search(r"是(\d{4})年", z)
        ye = re.search(r"is (\d{4})", e)
        assert bool(yz) == bool(ye), (z, e)
        if not yz:
            # "cannot tell": a 民國 year always converts, so this option is never right
            result.append(False)
            continue
        year_z, year_e = int(yz.group(1)), int(ye.group(1))
        assert year_z == year_e, (z, e)
        says_agree_z = z.startswith("相合")
        says_agree_e = e.startswith("They agree")
        assert says_agree_z == says_agree_e, (z, e)
        result.append(year_z == ce and says_agree_z == agrees)
    assert sum(result) == 1, result
    return result
