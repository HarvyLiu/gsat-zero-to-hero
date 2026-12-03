# CLAUDE.md

Read docs/status.md first, then run git status and git log -5, and summarize before changing anything.

Teaching style: docs/teaching-style.md (binding pacing targets and the model chapter per Part), together with docs/authoring.md.

English spelling: British, with -ise (organise, ionise, oxidise, neutralisation), -our (colour, vapour) and -re (centre, metre, litre). This is what most existing lessons already use. Code identifiers and component props (color=, center:) stay as they are, and glossary NAER locators keep NAER's own spelling.

公民 en convention (owner, 2026-12-03): the statute terms 自由地區, 臺灣地區 and 大陸地區 are written lower case in prose ("the free area", "the Taiwan area", "the mainland area"); capitals appear only inside a statute's English name (the Act Governing Relations between the People of the Taiwan Area and the Mainland Area).

Units in 地理 (owner, 2026-11-30): millimetres are written mm in both locales, never 毫米 or 公釐. In zh, a number takes a space before mm (300 mm), and mm next to Han takes none (單位mm, 雨量（mm）).

## Cost rules (owner, 2026-11-21)
- Research is FROZEN. Never read research/verified-2026-11-15.json whole (1.68 MB). Extract only the current subject's or chapter's entries with a short `python -X utf8` query into a slice file in the scratchpad, and give each writer agent only that slice. If a fact is not in the frozen research, flag it to the owner. No web search.
- Agents: never use Fable. Reviewers get a narrow scope: name the exact files and what to check.
- Lesson content (quality first, owner 2026-11-22): writers on Opus (medium effort) in every batch. New or edited lesson content gets up to 2 reviewers on Opus (high effort): one for facts and answers, one for teaching (pacing against the model chapter in the course's teaching-style doc) and wording.
- Site-code or UI changes get at most 1 reviewer, on Sonnet.
- Main session: high effort. Final milestone: ultracode full adversarial review, one subject at a time.
- Don't weaken correctness checks: source packs, harness `--strict`, and chapter content review stay.
- Checks: run tests and the harness only on what changed while iterating (`npx vitest run <dir>`, `verify_items.py <bank>`). Run the full suite and `npm run build` once before a commit. Run the site-wide link/href check once before a push.
- Visuals: check rendered pages with text/DOM checks first (scratchpad scan script, `javascript_exec`, `get_page_text`). Use screenshots only for visual changes: one phone-width check and one dark-mode check, at low scale. After each lesson batch, one Sonnet visual reviewer looks at the pages that batch changed.
- Batch independent tool calls into one message. Prefer one script over many small commands. Don't re-read files already in context.
- Keep reports short: ask agents for findings only (file:line, severity, fix), no recaps.
- Keep sessions short: one subject or one feature per session, and hand off through docs/status.md.
- Don't push unless the owner asks.
