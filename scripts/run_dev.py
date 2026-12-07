"""Development-slice baseline and discriminating-power check (adult.test only). Writes a new directory each time."""
import argparse
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import explanation_tables as et  # noqa: E402
from prt import integrity  # noqa: E402

DATA = "../../cache/datasets/uci-adult/adult.test"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(PKG, "results", "dev-baseline"))
    ap.add_argument("--k", type=int, default=20)
    ap.add_argument("--seeds", type=int, default=10)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=False)
    progress = os.path.join(a.out, "progress.jsonl")
    dims, y = et.load_adult(DATA)
    table = et.Table(dims, y)
    integrity.append_progress(progress, {"event": "loaded", "rows": len(y), "tuples": len(table.tuples),
                                         "input_sha256": integrity.sha256_file(DATA)})
    t0 = time.time()
    _, _, exact = et.build(table, a.k)
    integrity.append_progress(progress, {"event": "exact", "seconds": round(time.time() - t0, 1)})
    runs = []
    for seed in range(a.seeds):
        t0 = time.time()
        _, _, tr = et.build(table, a.k, sample_size=16, rng=np.random.default_rng(seed), record_misses=True)
        runs.append({"seed": seed, "seconds": round(time.time() - t0, 1), "trace": tr})
        integrity.append_progress(progress, {"event": "flashlight", "seed": seed, "seconds": runs[-1]["seconds"],
                                             "gain_k": tr[-1]["info_gain"]})
    trees = []
    for leaves in range(2, a.k + 1):
        g, n = et.tree_gain(dims, y, leaves, table)
        trees.append({"leaves_requested": leaves, "leaves": n, "info_gain": g})
    out = {"data": DATA, "rows": len(y), "k": a.k, "sample_size": 16, "exact": exact, "flashlight": runs, "trees": trees}
    with integrity.open_new(os.path.join(a.out, "dev_results.json")) as f:
        json.dump(out, f, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else int(o))


if __name__ == "__main__":
    main()
