"""Sealed evaluation on adult.data: Flashlight (sample sizes 16 and 4) against exact greedy and decision trees.

Refuses to start unless results/freeze.json matches every sealed file, and never overwrites a result.
"""
import argparse
import json
import os
import sys
import time

import numpy as np

PKG_DEFAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG_DEFAULT, "src"))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

DATA = "../../cache/datasets/uci-adult/adult.data"
DATA_SHA256 = "5b00264637dbfec36bdeaab5676b0b309ff9eb788d63554ca0a249491c86603d"
K = 20
SEEDS = list(range(10, 20))
SAMPLE_SIZES = [16, 4]


def check(pkg):
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        sys.exit(f"refusing to run: no seal at {seal}")
    problems = integrity.check_seal(pkg)
    if problems:
        sys.exit("refusing to run: seal check failed: " + "; ".join(problems))
    if integrity.sha256_file(DATA) != DATA_SHA256:
        sys.exit("refusing to run: adult.data sha256 differs from the sealed value")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", default=PKG_DEFAULT)
    ap.add_argument("--run", default="run-1")
    a = ap.parse_args()
    check(a.package)
    import explanation_tables as et

    out = os.path.join(a.package, "results", "extension", a.run)
    os.makedirs(out, exist_ok=False)
    progress = os.path.join(out, "progress.jsonl")
    dims, y = et.load_adult(DATA)
    table = et.Table(dims, y)
    integrity.append_progress(progress, {"event": "loaded", "rows": len(y), "tuples": len(table.tuples),
                                         "patterns": int(sum(len(g["count"]) for g in table.groups))})
    t0 = time.time()
    _, _, exact = et.build(table, K)
    integrity.append_progress(progress, {"event": "exact", "seconds": round(time.time() - t0, 1),
                                         "gain_k": exact[-1]["info_gain"]})
    runs = []
    for s in SAMPLE_SIZES:
        for seed in SEEDS:
            t0 = time.time()
            _, _, tr = et.build(table, K, sample_size=s, rng=np.random.default_rng(seed), record_misses=True)
            runs.append({"sample_size": s, "seed": seed, "seconds": round(time.time() - t0, 1), "trace": tr})
            integrity.append_progress(progress, {"event": "flashlight", "sample_size": s, "seed": seed,
                                                 "seconds": runs[-1]["seconds"], "gain_k": tr[-1]["info_gain"]})
    trees = []
    for leaves in range(2, K + 1):
        g, n = et.tree_gain(dims, y, leaves, table)
        trees.append({"leaves_requested": leaves, "leaves": n, "info_gain": g})
    result = {"data": DATA, "data_sha256": DATA_SHA256, "rows": len(y), "k": K, "exact": exact,
              "flashlight": runs, "trees": trees}
    with integrity.open_new(os.path.join(out, "results.json")) as f:
        json.dump(result, f, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else int(o))


if __name__ == "__main__":
    main()
