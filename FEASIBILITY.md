# Feasibility

Checked 2026-12-02 on an Apple silicon Mac (macOS 26.6), all commands local.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- numpy 2.2.6, pandas 2.2.3, scikit-learn 1.6.1, scipy 1.18.1 (pulled in by scikit-learn), pytest 8.3.5. Full pins in environment/uv.lock.

## Install commands used

```
cd environment
UV_CACHE_DIR=<workspace>/cache/uv uv lock --python 3.12
UV_CACHE_DIR=<workspace>/cache/uv uv sync --python 3.12
```

## Inputs

UCI Adult, https://archive.ics.uci.edu/dataset/2/adult (DOI 10.24432/C5XW20, CC BY 4.0), stored in the shared cache at cache/datasets/uci-adult/.

| File | Rows | sha256 |
|---|---|---|
| adult.zip | archive | 7537312dd56c2b98035880805ce99e68183a30ee468aa5329d6df0fbb3cc21bb |
| adult.data | 32,561 | 5b00264637dbfec36bdeaab5676b0b309ff9eb788d63554ca0a249491c86603d |
| adult.test | 16,281 | a2a9044bc167a35b2361efbabec64e89d69ce82d9790d2980119aac5fd7e9c05 |

## Preflight

- Unit tests: 5 of 5 passed (`environment/.venv/bin/python -m pytest -q tests`), including the paper's worked example.
- adult.data with the 8 categorical attributes gives 8,688 distinct tuples and 436,414 non-empty patterns, equal to the count printed in the paper.
- Development run on adult.test (exact greedy plus 10 Flashlight runs to k = 20 plus 19 trees): 38 s wall time. One Flashlight run to 20 patterns took 2.0 to 2.2 s.
- Estimated evaluation cost on adult.data: 1 exact run plus 20 Flashlight runs plus 19 trees, under 5 minutes by scaling the development time by the tuple count (8,688 / 5,335).
