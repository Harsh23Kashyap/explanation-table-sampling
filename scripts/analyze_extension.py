"""Primary endpoint and secondary measures from a sealed extension run. Writes analysis.json next to results.json."""
import json
import math
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

MARGIN = 0.01
FLOOR = 0.005


def ratio_summary(values):
    v = np.asarray(values)
    half = stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / math.sqrt(len(v))
    lo, hi = v.mean() - half, v.mean() + half
    if half > FLOOR:
        verdict = "inconclusive (CI half-width above the precision floor)"
    elif lo >= 1 - MARGIN and hi <= 1 + MARGIN:
        verdict = "tie (CI inside 1 +/- margin)"
    elif hi < 1 - MARGIN:
        verdict = "Flashlight worse than exact greedy"
    elif lo > 1 + MARGIN:
        verdict = "Flashlight better than exact greedy"
    else:
        verdict = "inconclusive (CI crosses a margin bound)"
    return {"n": len(v), "mean": float(v.mean()), "ci95": [float(lo), float(hi)], "half_width": float(half),
            "verdict": verdict}


def main(run_dir):
    r = json.load(open(os.path.join(run_dir, "results.json")))
    k = r["k"]
    exact_k = r["exact"][-1]["info_gain"]
    trees = {t["leaves"]: t["info_gain"] for t in r["trees"]}
    out = {"exact_gain_k": exact_k}
    for s in sorted({run["sample_size"] for run in r["flashlight"]}, reverse=True):
        runs = [run for run in r["flashlight"] if run["sample_size"] == s]
        ratios = [run["trace"][-1]["info_gain"] / exact_k for run in runs]
        missed = [t for run in runs for t in run["trace"][1:] if not t["exact_argmax_in_sample_cube"]]
        gain_ratio = [t["approx_gain"] / t["exact_argmax_gain"] for t in missed]
        ordering = {str(kk): int(sum(run["trace"][kk - 1]["info_gain"] > trees[kk] for run in runs)) for kk in (10, k)}
        out[f"s{s}"] = {
            "ratio": ratio_summary(ratios),
            "missed_iterations": len(missed), "iterations": sum(len(run["trace"]) - 1 for run in runs),
            "median_gain_ratio_on_missed": float(np.median(gain_ratio)) if gain_ratio else None,
            "flashlight_gain_k10_mean": float(np.mean([run["trace"][9]["info_gain"] for run in runs])),
            "flashlight_gain_k_mean": float(np.mean([run["trace"][-1]["info_gain"] for run in runs])),
            "seeds_above_tree": ordering, "n_seeds": len(runs),
        }
    out["tree_gain"] = {"10": trees[10], str(k): trees[k]}
    with integrity.open_new(os.path.join(run_dir, "analysis.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
