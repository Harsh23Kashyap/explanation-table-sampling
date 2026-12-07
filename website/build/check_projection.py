"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run-1")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    results = json.load(open(os.path.join(RUN, "results.json")))
    analysis = json.load(open(os.path.join(RUN, "analysis.json")))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim set differs from claims.json")
    problems += [f"app claim {i} unknown" for i in data["app_claim_ids"] if i not in claims]
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    if data["rows"] != results["rows"]:
        problems.append("rows differ")
    for mine, src in zip(data["exact"], results["exact"], strict=True):
        if (mine["k"], mine["pattern"], mine["info_gain"]) != (src["k"], src["pattern"], src["info_gain"]):
            problems.append(f"exact k={src['k']} differs")
    for mine, src in zip(data["trees"], results["trees"], strict=True):
        if (mine["leaves"], mine["info_gain"]) != (src["leaves"], src["info_gain"]):
            problems.append(f"tree leaves={src['leaves']} differs")
    exact_final = results["exact"][-1]["info_gain"]
    for mine, src in zip(data["runs"], results["flashlight"], strict=True):
        if (mine["sample_size"], mine["seed"]) != (src["sample_size"], src["seed"]):
            problems.append("run order differs")
            continue
        for a, b in zip(mine["trace"], src["trace"], strict=True):
            if (a["k"], a["pattern"], a["info_gain"], a["in_cube"], a["approx_gain"], a["exact_argmax_gain"]) != (
                    b["k"], b["pattern"], b["info_gain"], b.get("exact_argmax_in_sample_cube"), b.get("approx_gain"), b.get("exact_argmax_gain")):
                problems.append(f"run s={src['sample_size']} seed={src['seed']} k={b['k']} differs")
        if abs(mine["ratio_k20"] - src["trace"][-1]["info_gain"] / exact_final) > 1e-12:
            problems.append(f"ratio for seed {src['seed']} differs")
    for arm in ("s16", "s4"):
        if data["summary"][arm] != analysis[arm]:
            problems.append(f"summary {arm} differs from analysis.json")
    if data["summary"]["tree_gain"] != analysis["tree_gain"] or data["summary"]["exact_gain_k"] != analysis["exact_gain_k"]:
        problems.append("summary tree or exact gain differs")
    s16 = [r["ratio_k20"] for r in data["runs"] if r["sample_size"] == 16]
    if abs(sum(s16) / len(s16) - analysis["s16"]["ratio"]["mean"]) > 1e-9:
        problems.append("per-seed ratios do not average to the analysed mean")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
