"""Check an exported run comparison against the site's saved data. Usage: python3 website/tools/check_export.py <export.json>"""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("no data.json found; run npm run build first")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("saved data does not match its own hash")
    if exp.get("schema") != 1 or exp.get("kind") != "flashlight-run-comparison":
        problems.append("not a run comparison export")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package version differs")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data hash differs from the saved data")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or any(i not in known for i in exp["claim_ids"]):
        problems.append("claim ids missing or unknown")
    run = next((r for r in data["runs"] if r["sample_size"] == exp.get("sample_size") and r["seed"] == exp.get("seed")), None)
    if run is None:
        problems.append("no saved run with that sample size and seed")
    else:
        if [p["pattern"] for p in exp["patterns"]] != [s["pattern"] for s in run["trace"]]:
            problems.append("patterns differ from the saved run")
        for p in exp["patterns"]:
            want = ["*" if v < 0 else data["labels"][j][v] for j, v in enumerate(p["pattern"])]
            if p["values"] != want:
                problems.append(f"decoded values differ at k={p['k']}")
        exact = data["exact"][-1]["info_gain"]
        tree = next(t["info_gain"] for t in data["trees"] if t["leaves"] == 20)
        for key, want in (("info_gain_k20", run["trace"][-1]["info_gain"]), ("exact_info_gain_k20", exact),
                          ("tree_info_gain_k20", tree), ("ratio_k20", run["trace"][-1]["info_gain"] / exact)):
            if abs(exp.get(key, float("nan")) - want) > 1e-9:
                problems.append(f"{key} differs from the saved data")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"(s={exp.get('sample_size')}, seed={exp.get('seed')})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
