# Environment

Needs uv and network access once to fetch wheels.

```
cd environment
uv sync --python 3.12          # installs the pins from uv.lock into environment/.venv
cd ..
environment/.venv/bin/python -m pytest -q tests
```

Data: download https://archive.ics.uci.edu/static/public/2/adult.zip, unzip it to cache/datasets/uci-adult/ under the project root, and check the sha256 values listed in FEASIBILITY.md. The scripts read adult.data and adult.test from that path; edit the DATA constant in scripts/run_dev.py and scripts/run_extension.py if the data lives elsewhere (this changes a sealed file, so do it only on a fresh copy).
