# UI spec: Flashlight explanation tables on Adult

## Audience and job

Readers who know data management but not this paper: a professor, a student or a reviewer. In under a minute they should learn the question, what the paper showed, how close our separate reimplementation came, and what our sampling-cost measurement found. Then they can open one real seed, see which patterns Flashlight picked against exact greedy search, and export that comparison.

## Direction (from the research object)

- Product: a study page about explanation tables, short lists of patterns over categorical attributes that summarise where an outcome (income above 50K) is high or low.
- Character: exact, tabular, a little warm.
- World: a printed summary table on paper, the kind a data analyst annotates with a pen. Patterns are rows; a wildcard is an empty cell that means "any value".
- Moment: the explanation table itself, rendered as a ledger whose wildcard cells are recessed and carry a muted star. The one measured chart (information gain against the number of patterns) sits beside it.
- Signature: the wildcard cell. Every pattern on the page, including the saved example on the first screen, uses the same recessed star cell, so the shape of a pattern (how many attributes it fixes) reads before its values.

## Type pairing

Palatino for headings (a book face, matching the printed-table world), Avenir Next for body text, Menlo for pattern cells and numbers so columns align. All three ship with macOS; fallbacks are Georgia, system-ui and ui-monospace. Headings at weight 500, body 400, numbers in tabular figures.

## Palette and contrast

Warm paper neutral ramp with one mulberry accent (#a23b72 light, #e58bb8 dark), claimed in the design registry. The accent marks only Flashlight (the method under study): its chart line, the selected run, and the primary button. Exact greedy is drawn in body ink, the tree control in muted ink. Every text and line pair with its measured ratio is in palette.json (all pass: text 4.5, lines and controls 3.0).

## Spacing

4px grid. Page edge 24 to 32, section gap 48, inside a group 8 to 12. Table rows share one height. Text measure capped at about 68 characters.

## Layout archetype

Pattern ledger split. First screen: question, what the paper showed, our headline measurement with its denominator, the control beside it, one saved pattern row and one action ("Open the run explorer"). Below: the paper half (what it set out to do, the method in plain terms, what we reproduced and how close), our half (the extension, its result, the setting each number belongs to), then the application and disclosures for methods, limits, evidence and sources. Each heading names the table and setting its numbers come from.

## Signature visualisation

One measured chart: information gain (nats) against the number of patterns, k from 1 to 20, on the full 32,561-row table. Exact greedy as an ink line, the selected Flashlight run as an accent line, scikit-learn trees as muted points at each leaf count. Values come from data.json, which is projected only from the validated run.

## Control states

Buttons and selects at least 44px, a 3px focus ring in currentColor, hover is a surface step, pressed is a darker step. Seed buttons use aria-pressed. The explorer's play control is a button that reads Play, Pause or Replay.

## Motion

One user-started playback that adds the patterns k = 1 to 20 to the explorer table and chart, 400 ms per step, finite, pausable, paused when the tab is hidden. Under reduced motion the play button is hidden and the full table is shown at once. No load animation.

## Copy tone

Plain sentences, numbers with denominators, the setting named next to each number. The k = 10 ordering difference against trees sits in the study section, framed as a difference in tree setup; it is not on the first screen.

## References used

1. The paper's own Table 2 layout (pattern rows with stars, count, average outcome): the explorer table's columns and the star cells.
2. The paper's Figure 1 (information gain against number of patterns): the chart's axes and the tree comparison.
3. Unslop by Damir Sokolovsky (CC BY 4.0): quiet chrome, one bright moment, sentence-case labels, no glow or gradient.
4. Printed statistical abstracts (ruled tables with tabular figures): hairline rules, right-aligned numbers, the paper background.
