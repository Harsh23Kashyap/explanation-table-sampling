# Unslop review

Audit against the signs list in Unslop (Damir Sokolovsky, CC BY 4.0, commit 620163e), done on the QA screenshots desktop-home, phone-text-250 and tablet-text-200 (3 of 3 allowed screenshots opened).

## Direction

- Product: a study page on the cost of sampling in Flashlight explanation tables, for readers in data management.
- Character: exact, tabular, a little warm.
- World: a printed summary table on paper.
- Moment: the explanation table ledger in the run explorer and the one information gain chart.
- Signature: the recessed wildcard cell with a muted star, used in the first-screen example and in every table row.

## Signs found and fixed

- Copy: automatic hyphenation split words mid-line at desktop width ("com-binations", "maximum-en-tropy"). Fixed: hyphens set to manual for body text.
- Components: pattern values wrapped inside table cells ("Never-/married"). Fixed: pattern cells stay on one line inside the scrollable table region.
- Spacing (first QA run): the comparison list squeezed values into a narrow column at 200% text and the export button overflowed at 250% text on a phone. Fixed: the comparison list stacks label over value, buttons wrap, page edges use 16, 24 and 32 px steps.
- Motion (first QA run): layout shift when results appeared (CLS 0.215 mobile). Fixed: main reserves the viewport height so the footer does not jump.

## Signs checked and absent

No gradients, glows, blobs, glass cards, emoji, badges, uppercase tracked labels, exclamation marks or hype words. Headings at weight 500. One accent, used for Flashlight only (chart line, selected run, primary actions). Numbers in a monospace face with tabular figures. No load animation; playback is user-started and finite.

## Kept on purpose

The live status line ("Saved results loaded") stays visible above the page: hiding it visually made the QA squeeze check fail, and it is a real loading status.

## QA

Four runs, the first three kept in qa/history. Run 1: 34 of 39 passed. Run 2, after the layout fixes: 39 of 39. Run 3, with the hyphenation and cell fixes and the status line visually hidden: 37 of 39 (the hidden status counted as squeezed text). Run 4, status line restored: 39 of 39.
