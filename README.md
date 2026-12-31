# The cost of sampling in Flashlight explanation tables on Adult

[Study website](https://harsh23kashyap.github.io/explanation-table-sampling/)

An explanation table summarizes a table with a binary outcome by a few patterns of fixed values and wildcards, chosen greedily by information gain. Flashlight, from "Explanation Tables" (El Gebaly, Feng, Golab, Korn and Srivastava, IEEE Data Engineering Bulletin 41(3), 2018), makes this faster by scoring only the patterns that match a small random sample. The authors release no code, so this project reimplements the method from Section 2 of the paper and measures what the sample costs.

## Question

At 20 patterns on the 32,561-row UCI Adult table, how much information gain does Flashlight with a 16-row sample give up compared with exact greedy search over all 436,414 patterns?

## Finding

- Primary, inconclusive: Flashlight kept a mean of 0.9955 of exact greedy's gain, 95% interval [0.9861, 1.0048] over 10 seeds. The sealed protocol needed a half-width of at most 0.005; it was 0.0094, so the planned tie inside [0.99, 1.01] is neither confirmed nor ruled out. No seeds were added after the run.
- Control: exact greedy reached 5,758 nats at 20 patterns, against a Flashlight mean of 5,732 nats.
- Mechanism: in 110 of 190 Flashlight iterations the exact best pattern was outside the sample's cube; on those, the median ratio of the substitute's approximate gain was 0.739.
- With a 4-row sample: ratio 0.9881, interval [0.9675, 1.0088], also inconclusive.
- Against scikit-learn decision trees with the same number of leaves: Flashlight was above the tree in 10 of 10 seeds at 20 patterns and 0 of 10 at 10 patterns. The paper used tuned Weka J48 trees, so this is most likely a difference in tree setup. It was not tested.

## What was reproduced, extended and measured

- Reproduced: the pattern count (436,414 on adult.data) and the paper's 14-row worked example; the paper's ordering against trees on the development file adult.test (10 of 10 seeds at 10 and 20 patterns).
- Extended and measured: the gain ratio against exact greedy, the sample-cube miss rate, and a smaller 4-row sample, under a protocol sealed before the run.
- The site in website/ shows the question, the result with its interval, and a run explorer for each sample size and seed, with a JSON export.

## How to run

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_extension.py --run <new-run-name>
environment/.venv/bin/python scripts/analyze_extension.py results/extension/<new-run-name>
environment/.venv/bin/python validate/validate_extension.py . <new-run-name> <output.json>
cd website && npm ci && npm run build && npm run check && npm run preview
```

The scripts read adult.data from the path in the DATA constant of scripts/run_extension.py; see environment/README.md for the download and the sha256 values. Set SITE_BASE before `npm run build` when the site is served under a subpath.

## Evidence labels

- actual local execution: the extension run in results/extension/run-1.
- separately implemented local validation: validate/validate_extension.py, 24 of 24 checks, 8 of 8 planted corruptions rejected.
- clean rerun: results/extension/rerun-1, 0 differences at 1e-9 outside wall time.
- locally QA checked: the site, 39 of 39 QA checks.
- awaiting deployment: the hosted site.

## Limits

One table, 20 patterns rather than the paper's 50, 10 seeds per arm, natural logs (the paper does not state the base), and a tree arm that is not the paper's J48 grid. Upgrade, SURPRISE and the runtime claims are not covered.

## Licenses and credits

Our code is MIT (LICENSE). Data: UCI Adult, CC BY 4.0, not bundled. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written with AI assistance and checked by the author. This is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
