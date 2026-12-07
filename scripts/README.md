# scripts

- run_dev.py: the development baseline on adult.test (before the seal).
- run_extension.py: the sealed evaluation on adult.data; `--run <name>` writes results/extension/<name>/ and refuses an existing directory.
- analyze_extension.py: computes the sealed ratio, interval, verdict and mechanism counts from a run directory.
- receipted.py: wraps a command and writes one gzip receipt of its output (not sealed).
