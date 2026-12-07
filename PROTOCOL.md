# Protocol: cost of sampling in Flashlight explanation tables on Adult

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal`. No explanation table, tree or gain has been computed on adult.data. The development slice (adult.test) was used before the seal; see results/exposure-ledger.md.

## Question

At 20 patterns on Adult, how much average information gain does Flashlight (a fresh 16-row sample per iteration) give up compared with greedy search over every pattern in the data cube?

## Hypothesis

Flashlight at sample size 16 ties exact greedy: the ratio R of their information gains at k = 20 has a 95% interval inside [0.99, 1.01]. Mechanism: when the exact best pattern is outside the sample's cube, a sampled substitute with a large share of its gain exists (median ratio of approximate gains at least 0.5 over those iterations).

## Data

adult.data from the UCI Machine Learning Repository (32,561 rows, sha256 5b00264637dbfec36bdeaab5676b0b309ff9eb788d63554ca0a249491c86603d, CC BY 4.0). Dimensions: workclass, education, marital-status, occupation, relationship, race, sex, native-country, with "?" kept as a value; outcome income >50K. This yields 436,414 non-empty patterns, the count printed in the paper.

## Evaluation cohort

The whole of adult.data, the table the paper used. Flashlight seeds 10 to 19 (10 runs per sample size), none used before the seal. The development slice was adult.test with seeds 0 to 9; no development numbers enter the evaluation.

## Methods

src/explanation_tables.py, reimplemented from Section 2 of the paper: all-wildcard start, the paper's approximate gain count x (f log(f/fhat) + (1 - f) log((1 - f)/(1 - fhat))) for selection, iterative scaling to the maximum-entropy estimates after each addition, natural log. Arms, each to k = 20 patterns:
- Flashlight s = 16 (the paper's setting), seeds 10 to 19.
- Flashlight s = 4, seeds 10 to 19 (secondary).
- Exact greedy: the same selection rule over all 436,414 patterns, deterministic, one run.
Runner: scripts/run_extension.py (checks the seal and the data hash, refuses to overwrite). Analysis: scripts/analyze_extension.py.

## Control

Exact greedy with the same gain formula, the same scaling and the same data. It is the strongest equally informed comparison: it sees every candidate Flashlight could see, and more.

## Primary endpoint

R = information gain of Flashlight (s = 16) at k = 20 divided by the information gain of exact greedy at k = 20, mean over 10 seeds with a t-based 95% interval. Target for a tie: interval inside [0.99, 1.01].

## Analysis plan

- Independent unit: one Flashlight seed. The exact arm is a single deterministic value, so seeds are paired with it and there is no clustering.
- Development estimate: on adult.test, R had mean 0.998 and SD 0.0052 over 10 seeds (range 0.989 to 1.006).
- Precision floor: interval half-width at most 0.005. With SD inflated by 1.5 to 0.0078 for the larger table, n = (1.96 x 0.0078 / 0.005)^2 = 9.3, so 10 seeds is the smallest cohort that clears it. At the development SD, 10 seeds give a half-width of 0.0037 and the minimum detectable shortfall is a mean R about 0.006 away from a margin bound.
- Equivalence margin for a tie: 0.01 either side of 1.
- Verdict rule (coded in scripts/analyze_extension.py): half-width above 0.005 is inconclusive; interval inside [0.99, 1.01] is a tie; upper bound below 0.99 is a loss for Flashlight; lower bound above 1.01 is a gain; anything else is inconclusive.
- Discordant-pair floor: not applicable, the endpoint is continuous.
- Discriminating power (checked on the development slice): Flashlight beat the decision tree in 10 of 10 seeds at k = 10 and k = 20, so the design can show the paper's ordering, and the SD above resolves R at 10 seeds.
- Mechanism check: over all s = 16 iterations where the exact best pattern lies outside the sample cube, the median of (chosen pattern's approximate gain / exact best pattern's approximate gain). Supports substitution if at least 0.5. Development value: 0.773 over 110 of 190 iterations.
- Seeds: 10 to 19 through numpy default_rng.

## Secondary measures

- R for Flashlight s = 4, same rule. Expected to be lower than at s = 16 if support drives the misses.
- Paper ordering on the full table: seeds (of 10) where Flashlight s = 16 is above the scikit-learn tree with the same leaf count at k = 10 and k = 20.
- Magnitude against Figure 1: Flashlight s = 16 mean at k = 10 compared with the plotted value of about 7,000, in nats and in bits (nats / ln 2). Within 15% in either unit is read as consistent, and the unit that fits is reported as a guess, not a finding.
- Wall time per run.

## Costs

Under 5 minutes of CPU on one core, estimated from the 38 s development run scaled by the tuple count. No downloads beyond the cached Adult files. Run through `python3 -m prt heavy`.

## Rerun tolerance

Everything is seeded and single-threaded in numpy, so a clean rerun must match R to 1e-9 per seed. A difference above that is a defect to explain before any claim.

## Failure handling

A crash, a timeout or a failed seal check leaves the run directory and its log in place; the fix goes in AMENDMENT-1.md and runs in results/extension/run-2. A run that finishes with an inconclusive verdict is reported as inconclusive, with no added seeds.

## Validation scope

Separately implemented local validation of one comparison on one public table. It does not cover Upgrade, SURPRISE, Cover or IDS, nor the paper's runtime claims, and the tree arm uses scikit-learn with max_leaf_nodes in place of the paper's Weka J48 grid.

## Unrun

- The evaluation itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The analysis: `./environment/.venv/bin/python ./scripts/analyze_extension.py ./results/extension/run-1`
- Novelty search against the 2014 PVLDB paper and later work.
