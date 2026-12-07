"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import csv
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run-1")
ADULT_COLUMNS = ["age", "workclass", "fnlwgt", "education", "education-num", "marital-status", "occupation",
                 "relationship", "race", "sex", "capital-gain", "capital-loss", "hours-per-week", "native-country",
                 "income"]
DIMENSIONS = ["workclass", "education", "marital-status", "occupation", "relationship", "race", "sex", "native-country"]
CLAIM_IDS = ["C1", "C2", "C3", "C4", "C6"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def check_validations():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    return json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["inputs"]


def read_adult(path):
    """Same value codes as src/explanation_tables.py: pandas factorize order, which is order of first appearance."""
    idx = [ADULT_COLUMNS.index(c) for c in DIMENSIONS]
    labels = [[] for _ in DIMENSIONS]
    seen = [{} for _ in DIMENSIONS]
    rows = []
    with open(path, newline="") as f:
        for rec in csv.reader(f, skipinitialspace=True):
            if len(rec) < len(ADULT_COLUMNS) or rec[0].startswith("|"):
                continue
            codes = []
            for j, i in enumerate(idx):
                v = rec[i]
                if v not in seen[j]:
                    seen[j][v] = len(labels[j])
                    labels[j].append(v)
                codes.append(seen[j][v])
            rows.append((codes, 1 if rec[14].rstrip(".") == ">50K" else 0))
    return labels, rows


def pattern_stats(patterns, rows):
    stats = {}
    for p in patterns:
        key = ",".join(map(str, p))
        if key in stats:
            continue
        fixed = [(j, v) for j, v in enumerate(p) if v >= 0]
        n = pos = 0
        for codes, y in rows:
            if all(codes[j] == v for j, v in fixed):
                n += 1
                pos += y
        stats[key] = [n, pos]
    return stats


def main():
    inputs = check_validations()
    results_path = os.path.join(RUN, "results.json")
    results = json.load(open(results_path))
    analysis = json.load(open(os.path.join(RUN, "analysis.json")))
    data_path = results["data"]
    assert sha256(data_path) == inputs[data_path] == results["data_sha256"], "adult.data does not match the validated run"
    labels, rows = read_adult(data_path)
    assert len(rows) == results["rows"], "row count differs from the run"
    exact_final = results["exact"][-1]["info_gain"]
    runs = []
    for run in results["flashlight"]:
        trace = [{"k": t["k"], "pattern": t["pattern"], "info_gain": t["info_gain"],
                  "in_cube": t.get("exact_argmax_in_sample_cube"), "approx_gain": t.get("approx_gain"),
                  "exact_argmax_gain": t.get("exact_argmax_gain")} for t in run["trace"]]
        runs.append({"sample_size": run["sample_size"], "seed": run["seed"], "trace": trace,
                     "ratio_k20": trace[-1]["info_gain"] / exact_final})
    patterns = [t["pattern"] for t in results["exact"]] + [t["pattern"] for r in runs for t in r["trace"]]
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "source": {"results": "results/extension/run-1/results.json", "results_sha256": sha256(results_path),
                   "validation": "results/extension-validation.json"},
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "app_claim_ids": CLAIM_IDS,
        "rows": results["rows"],
        "attributes": DIMENSIONS,
        "labels": labels,
        "exact": [{"k": t["k"], "pattern": t["pattern"], "info_gain": t["info_gain"]} for t in results["exact"]],
        "trees": [{"leaves": t["leaves"], "info_gain": t["info_gain"]} for t in results["trees"]],
        "runs": runs,
        "pattern_stats": pattern_stats(patterns, rows),
        "summary": {"s16": analysis["s16"], "s4": analysis["s4"], "tree_gain": analysis["tree_gain"],
                    "exact_gain_k": analysis["exact_gain_k"]},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(runs), "runs", len(data["pattern_stats"]), "patterns")


if __name__ == "__main__":
    main()
