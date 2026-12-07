# Gap

## Demonstrated

El Gebaly et al. (IEEE Data Engineering Bulletin 2018) show on two tables, Adult (32,561 rows, 8 categorical attributes, binary income outcome) and Upgrade (airline tickets), that explanation tables built by Flashlight with a 16-row sample per iteration give more average information gain per pattern than decision trees, Cover and IDS, and lose only to SURPRISE below 8 patterns on Adult (Figure 1). The assumption is a summarization setting: the table is fit and scored on the same rows, and interpretability is measured as information gain against the number of patterns. Flashlight needs 252 seconds for 50 patterns on Adult.

## Reproducible here

Adult is public (CC BY 4.0) and the method is fully specified in Section 2. Decision trees come from scikit-learn. Upgrade, SURPRISE, Cover and the authors' code are not available, so only the explanation table versus decision tree comparison on Adult can be redone, as a separately implemented local validation.

## Weakness

The paper reports Flashlight against other summarizers but not against greedy search over the full data cube, which is what the sample stands in for. On Adult the full cube has 436,414 non-empty patterns, so exact greedy is tractable on a laptop, yet the cost of the sampling step in information gain is never reported in this paper. A 16-row sample only contains a pattern with support q with probability 1 - (1 - q)^16, so low-support patterns with high gain can be missed.

## Prior work

The paper names Laserlight (gains computed on the sample) as faster but losing information gain, citing the authors' 2014 PVLDB paper, which we did not read at quick depth. Whether that paper reports Flashlight against exact greedy on Adult is not checked here; the closest work met in this reading is that 2014 PVLDB paper (reference [6] of the 2018 paper).

## Outcomes

- Useful: a measured ratio of Flashlight to exact greedy information gain at 20 patterns on Adult with a 95% interval narrow enough to call a tie or a loss, plus how often the exact best pattern lies outside the sample's cube.
- Tie: the interval sits inside 1 plus or minus 0.01, meaning sampling costs under 1% of gain.
- Failure: the interval is wider than the precision floor (half-width 0.005), or the runner cannot finish.
