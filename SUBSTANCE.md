# Substance

## What an expert learns

On the full Adult table, Flashlight with a 16-row sample kept a mean of 0.9955 of exact greedy's information gain at 20 patterns (95% interval [0.9861, 1.0048], 10 seeds), too wide to call a tie under the sealed 0.005 floor, and missed the exact best pattern in 110 of 190 iterations while still picking substitutes with a median 0.739 of its approximate gain.

## Strongest objection

This is a reimplementation without author code, with natural logs and scikit-learn trees in place of the paper's J48 grid. The k = 10 reversal against trees (0 of 10 seeds) may come from the tree setup rather than from explanation tables, and the inconclusive primary rests on 10 seeds whose spread was larger than planned.

## Auditor verdict

Accept. All 15 of 15 claims in claims.json resolve to their evidence files and pointers, and the numbers match analysis.json, results.json, extension-validation.json and rerun.json. The primary is stated as inconclusive (half-width 0.0094 against the sealed 0.005 floor), the k = 10 reversal against trees is reported rather than hidden, and the tree-setup explanation is labelled as the likely cause, not a measured one. Not thin: the package has a real measured extension (110 of 190 missed iterations, median substitute ratio 0.739), an independent validator and a matching clean rerun.
