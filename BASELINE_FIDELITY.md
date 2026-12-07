# Baseline fidelity

Written 2026-12-02 before the baseline ran. The Verdict section was filled in after the run.

## Reported

- Source: Figure 1 (right panel, Adult), page 50 of El Gebaly et al., IEEE Data Engineering Bulletin 41(3), 2018. Values read by eye from the plot, so they are approximate.
- Explanation tables (Flashlight, sample size 16, mean of 5 runs): about 7,000 average information gain at 10 patterns, about 9,000 at 50 patterns.
- Weka J48 decision trees (grid over confidence 0.01 to 0.59 and minimum leaf size 2 to 20): about 7,500 between 20 and 50 leaves.
- Ordering stated in the text: explanation tables beat every method except SURPRISE below 8 patterns on Adult.
- The authors release no code, outputs or logs, so there is nothing to replay. The baseline is a separately implemented local validation.

## Ours

- Implementation: src/explanation_tables.py, written from Section 2 of the paper. The worked example passes: with sample rows 4, 9 and 11 of Table 1 the second pattern is (Sat,*,*) with approximate gain 5 log 2, and every non-Saturday estimate becomes 7/9 (tests/test_explanation_tables.py, 3 of 3 tests passed before this file was written).
- Attributes: the 8 categorical Adult columns (workclass, education, marital-status, occupation, relationship, race, sex, native-country), with "?" kept as a value and the 6 numeric columns dropped. On adult.data this gives 436,414 non-empty patterns, the exact count printed in the paper, so the choice matches the paper's table.
- Development slice: adult.test (16,281 rows, a file disjoint from the 32,561-row adult.data the paper used). adult.data is not run before the seal.
- Candidate search: Flashlight's candidate set (every pattern that matches at least one sampled row) is taken from exact group-bys rather than the LCA join. The candidates and their aggregates are the same; only the computation differs.
- Information gain: natural log (nats), KL divergence of the all-wildcard table minus KL divergence of the table, summed over rows. The paper does not state the log base.
- Decision trees: scikit-learn 1.6.1 DecisionTreeClassifier, entropy criterion, binary splits on one-hot columns, with max_leaf_nodes set to the target leaf count (2 to 20). This replaces the J48 confidence and minimum-leaf grid. The tree is fit and scored on the same rows, as the paper treats the task as summarization.
- Seeds: Flashlight seeds 0 to 9 (10 runs) at k = 20 patterns, instead of 5 runs to k = 50, to fit the time box.

## Tolerance

- Pass if the reported ordering holds on the development slice: mean Flashlight information gain exceeds the decision tree with the same number of leaves at k = 10 and at k = 20, and the ordering holds in at least 8 of 10 seeds at each k.
- Magnitudes are not compared on the development slice, because the paper's numbers are for a table twice the size. The magnitude comparison on adult.data is a secondary measure in PROTOCOL.md.
- Fail, and report the discrepancy, if the decision tree is higher than the Flashlight mean at either k.

## Verdict

Filled in after the run, below.

Run 2026-12-02 (actual local execution, separately implemented local validation): `python3 -m prt heavy -- environment/.venv/bin/python scripts/run_dev.py`, 38 s wall time. Outputs: results/dev-baseline/dev_results.json, results/dev-baseline/progress.jsonl, results/dev-baseline.log. Input adult.test sha256 a2a9044bc167a35b2361efbabec64e89d69ce82d9790d2980119aac5fd7e9c05.

| k (patterns or leaves) | Flashlight mean (10 seeds), nats | Flashlight SD | Decision tree, nats | Seeds with Flashlight above the tree | Exact greedy, nats |
|---|---|---|---|---|---|
| 5 | 2,446 | 19 | 2,195 | 10 of 10 | 2,465 |
| 8 | 2,606 | 10 | 2,502 | 10 of 10 | 2,612 |
| 10 | 2,704 | 22 | 2,572 | 10 of 10 | 2,721 |
| 20 | 2,961 | 15 | 2,758 | 10 of 10 | 2,966 |

Verdict: within tolerance. The reported ordering holds on the development slice at k = 10 and k = 20 in 10 of 10 seeds. This is a reimplementation on a different Adult file, not a replay of author outputs; the absolute numbers are not comparable to Figure 1. One side note: on the 14-row Exercise table, exact greedy with the paper's gain formula picks (*,*,Burgers) third, not the (*,*,Banana) row shown in Table 2. Table 2 may come from a sampled run; this was not followed up.
