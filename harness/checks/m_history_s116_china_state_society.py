"""Checks for src/data/items/history/s116-china-state-society.yaml (116 sprint: 歷F-Ⅴ-1, Ga-Ⅴ-1, Ga-Ⅴ-2, Gb-Ⅴ-1,
Gb-Ⅴ-2: contexts for Chinese history, political authority, ruling through registers, land and levies, social
organisations and the state).

Only the ordered key is checked here (社會 rule, harness/README.md); the other items are conceptual and are reviewed
by the facts reviewer, and q8 is a written item with a rubric.
- q5: the accepted years of four levy measures (research/history-batch2-2026-12-05.md, s116-china-state-society):
  北魏 均田制 485, 兩稅法 780, 一條鞭法 nationwide 1581, 「盛世滋丁，永不加賦」 1712. The key is the option whose
  measures are in ascending year order. The stem gives no years (the student recalls the order), so the years are
  fixed constants by design, as in m_history_s116_economy_and_cultures. Labels are matched in both locales, which
  must agree option by option.
"""

from __future__ import annotations

# zh label, en label, year (accepted facts)
MEASURES = [
    ("均田制", "equal-field system", 485),
    ("兩稅法", "two-tax law", 780),
    ("一條鞭法", "single-whip law", 1581),
    ("「盛世滋丁，永不加賦」", "no tax on new adults", 1712),
]


def cs_levy_order(item: dict) -> list[bool]:
    """q5: the option whose measures are in ascending year order."""
    zy = {z: y for z, _, y in MEASURES}
    ey = {e: y for _, e, y in MEASURES}
    out = []
    for oz, oe in zip(item["text"]["zh-tw"]["options"], item["text"]["en"]["options"], strict=True):
        lz = [zy[x.strip()] for x in oz.split("→")]
        le = [ey[x.strip()] for x in oe.split("→")]
        assert lz == le and sorted(lz) == sorted(zy.values()), (oz, oe)
        out.append(lz == sorted(lz))
    return out
