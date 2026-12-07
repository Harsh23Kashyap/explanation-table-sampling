# Ideas

## Candidates

1. Sampling cost: compare Flashlight (sample size 16, and 4) with exact greedy over the full data cube at 20 patterns on Adult. Cheap, since all 256 group-bys fit in memory.
2. Tree-seeded candidates: add decision tree leaves (as patterns) to Flashlight's candidate set and measure the gain change at 10 patterns. Mechanism less clear, since tree leaves with negated splits are not patterns.
3. Log base and scale: report whether the Figure 1 magnitudes are in bits or nats by comparing our full-data gain at 10 patterns to the plotted value of about 7,000. A bookkeeping check, not a hypothesis.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is K. El Gebaly, P. Agrawal, L. Golab, F. Korn, D. Srivastava, "Interpretable and Informative Explanations of Outcomes", PVLDB 8(1):61-72, 2014 (reference [6] of the 2018 paper), which introduced Flashlight and Laserlight. It may already compare Flashlight with exact search; that is unchecked.

## Chosen hypothesis

Candidate 1. Flashlight's candidate set is the data cube of a 16-row sample, so it misses the exact best pattern whenever that pattern has low support. The mechanism we expect is substitution: when the best pattern is missed, a sampled pattern with a large share of its gain is available, so the total loss stays small.

Prediction on adult.data (32,561 rows), k = 20, 10 fresh seeds:
- Primary: the ratio R of Flashlight (s = 16) to exact greedy information gain has a 95% interval inside [0.99, 1.01] (tie).
- Mechanism check: in iterations where the exact best pattern is outside the sample cube, the median ratio of the chosen pattern's approximate gain to the exact best pattern's approximate gain is at least 0.5. A median below 0.5 together with a tie would mean later iterations recover the loss, not substitution.
- Told apart: a tie with median at least 0.5 supports substitution; R below 0.99 means sampling has a real cost; s = 4 is expected to lose more than s = 16 if support is the driver.
