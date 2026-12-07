# Findings: the cost of sampling in Flashlight explanation tables on Adult

Paper: El Gebaly, Feng, Golab, Korn and Srivastava, "Explanation Tables", IEEE Data Engineering Bulletin 41(3), 2018. The authors release no code, so everything here is a separate reimplementation from Section 2 of the paper (src/explanation_tables.py), run on the 32,561-row adult.data file from the UCI repository. Labels: actual local execution, separately implemented local validation, clean rerun.

## Primary result: inconclusive

At 20 patterns, Flashlight with a 16-row sample kept a mean of 0.9955 of the information gain of exact greedy search, with a 95% interval of [0.9861, 1.0048] over 10 seeds (seeds 10 to 19). The sealed protocol required an interval half-width of at most 0.005 before any verdict. The half-width came out at 0.0094, so the result is inconclusive: it neither confirms nor rules out the planned tie inside [0.99, 1.01]. The evaluation SD of the ratio was about 0.013, against the 0.0078 the protocol planned for. As the protocol requires, no seeds were added after seeing this.

## Control beside it

The control is exact greedy: the same gain formula, the same iterative scaling and the same data, searching all 436,414 patterns instead of the sample's cube. It reached 5,758 nats of information gain at k = 20, against a Flashlight s = 16 mean of 5,732 nats.

## Mechanism

In 110 of 190 Flashlight s = 16 iterations, the exact best pattern was outside the sample's cube. On those 110 iterations, the median ratio of the chosen pattern's approximate gain to the exact best pattern's approximate gain was 0.739, above the 0.5 threshold set in advance. So in at least half of the iterations where sampling missed the best pattern, it found a substitute with more than half of that pattern's approximate gain.

## Secondary results

- Flashlight s = 4: ratio mean 0.9881, 95% interval [0.9675, 1.0088] over 10 seeds, also inconclusive. The exact best pattern was outside the cube in 158 of 190 iterations, with a median gain ratio of 0.488 on those.
- Ordering against decision trees (scikit-learn, same number of leaves as patterns): at k = 20, Flashlight s = 16 was above the tree in 10 of 10 seeds (mean 5,732 nats against 5,505). At k = 10 it was above the tree in 0 of 10 seeds (mean 4,889 nats against 5,109). Exact greedy at k = 10 was also below the tree, at 4,816 nats. For s = 4, the counts were 5 of 10 at k = 10 and 8 of 10 at k = 20.
- Magnitude against Figure 1: the Flashlight s = 16 mean at k = 10 is 4,889 nats, or 7,053 bits. The paper plots about 7,000 at 10 patterns. Bits fit within 1% and nats are 30% off, so the paper probably reports bits. This is a guess; the paper does not state the log base.

## Difference from the paper

The paper reports that explanation tables beat decision trees on Adult. Here that holds at 20 patterns but not at 10. This is most likely a difference in setup rather than in the method. Our trees are scikit-learn trees with binary splits on one-hot columns, capped by leaf count, while the paper tuned Weka J48 trees over a grid of confidence and minimum leaf size. Our explanation tables use natural logs and exact group-bys to build Flashlight's candidate set. On the development file adult.test (16,281 rows), Flashlight beat the tree in 10 of 10 seeds at both k = 10 and k = 20, so the reversal appears only on the full table.

## Checks

- Validation: a separate validator (validate/validate_extension.py) shares no code with the runner and has its own maximum-entropy solver. It passed 24 of 24 checks and rejected 8 of 8 planted corruptions.
- Clean rerun: every arm and the tree control were rerun from scratch in the same locked environment. Outside wall time there were 0 differences at a 1e-9 tolerance, and the largest per-seed difference in the ratio was 0.0.
- Data: the reimplementation gives 436,414 non-empty patterns on adult.data, the count printed in the paper.

## What failed

- The precision target: the half-width of 0.0094 is above the sealed 0.005 floor, because the seed-to-seed spread on the full table was larger than on the development file.
- The paper's ordering at k = 10, as described above.
- On the 14-row worked example, exact greedy picks (*,*,Burgers) third, not the (*,*,Banana) row shown in Table 2. Table 2 may come from a sampled run. This was not followed up.

## Limits

- One table (Adult), one sample size from the paper (16) plus one smaller one (4), 20 patterns rather than the paper's 50, and 10 seeds per arm.
- The decision tree arm differs from the paper's J48 grid, so the tree comparison is not a replication of Figure 1.
- Upgrade, SURPRISE, Cover, IDS and the paper's runtime claims are not covered.

## Unrun

- More seeds to reach the precision floor. Excluded by the sealed protocol after an inconclusive result, so it would need a new protocol.
- A J48 tree grid matching the paper, to test whether the k = 10 reversal comes from the tree setup.
- A novelty search against the 2014 PVLDB Flashlight paper and later work.
