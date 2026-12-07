"""Independent validator for results/extension/<run>: recomputes gains, the primary endpoint and every reported count.

Written from PROTOCOL.md, the paper's metric definitions and the raw outputs; imports nothing from src/ or scripts/.
Information gain of a table = KL(data || all-wildcard estimate) - KL(data || maximum-entropy estimate), natural log.
Usage: validate_extension.py <package> <run name> <output json>
"""
import copy
import hashlib
import itertools
import json
import math
import os
import sys

import numpy as np
import pandas as pd

DATA_SHA256 = "5b00264637dbfec36bdeaab5676b0b309ff9eb788d63554ca0a249491c86603d"
COLS = ["age", "workclass", "fnlwgt", "education", "education-num", "marital-status", "occupation",
        "relationship", "race", "sex", "capital-gain", "capital-loss", "hours-per-week", "native-country", "income"]
DIMS = ["workclass", "education", "marital-status", "occupation", "relationship", "race", "sex", "native-country"]
SEEDS = list(range(10, 20))
SIZES = [16, 4]
K = 20
T975_DF9 = 2.2621571627409915  # Student t 0.975 quantile, 9 degrees of freedom
FLOOR, MARGIN = 0.005, 0.01
GAIN_TOL = 1e-4  # relative, between two different maximum-entropy solvers
EXACT_TOL = 1e-9


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


class Data:
    def __init__(self, path):
        df = pd.read_csv(path, header=None, names=COLS, skipinitialspace=True)
        df = df[df["income"].notna()]
        self.rows = len(df)
        y = (df["income"].str.strip().str.rstrip(".") == ">50K").to_numpy(float)
        codes = np.stack([pd.factorize(df[c].astype(str))[0] for c in DIMS], axis=1)
        key, inv = np.unique(codes, axis=0, return_inverse=True)
        inv = inv.ravel()
        self.t = key
        self.n = np.bincount(inv).astype(float)
        self.y = np.bincount(inv, weights=y)
        self.patterns = sum(len(np.unique(key[:, list(c)], axis=0)) if c else 1
                            for r in range(len(DIMS) + 1) for c in itertools.combinations(range(len(DIMS)), r))
        self.cache = {}

    def mask(self, p):
        m = np.ones(len(self.t), bool)
        for j, v in enumerate(p):
            if v >= 0:
                m &= self.t[:, j] == v
        return m

    def loglik(self, est):
        est = np.clip(est, 1e-12, 1 - 1e-12)
        return float((self.y * np.log(est) + (self.n - self.y) * np.log(1 - est)).sum())

    def gain(self, patterns):
        """Max-entropy estimates by cyclic coordinate ascent on logit weights (Newton per pattern)."""
        key = tuple(tuple(p) for p in patterns)
        if key in self.cache:
            return self.cache[key]
        ms = [self.mask(p) for p in patterns]
        tg = [self.y[m].sum() for m in ms]
        z = np.zeros(len(self.t))
        for _ in range(2000):
            moved = 0.0
            for m, target in zip(ms, tg):
                nm = self.n[m]
                d = 0.0
                for _ in range(60):
                    s = 1 / (1 + np.exp(-(z[m] + d)))
                    g = (nm * s).sum() - target
                    h = (nm * s * (1 - s)).sum()
                    if h <= 0 or abs(g) < 1e-11 * nm.sum():
                        break
                    d -= max(-20.0, min(20.0, g / h))
                z[m] += d
                moved = max(moved, abs(d))
            if moved < 1e-12:
                break
        f0 = self.y.sum() / self.n.sum()
        g = self.loglik(1 / (1 + np.exp(-z))) - self.loglik(np.full(len(self.t), f0))
        self.cache[key] = g
        return g


def tci(v):
    v = np.asarray(v, float)
    half = T975_DF9 * v.std(ddof=1) / math.sqrt(len(v))
    return float(v.mean()), float(v.mean() - half), float(v.mean() + half), float(half)


def verdict(lo, hi, half):
    if half > FLOOR:
        return "inconclusive (CI half-width above the precision floor)"
    if lo >= 1 - MARGIN and hi <= 1 + MARGIN:
        return "tie (CI inside 1 +/- margin)"
    if hi < 1 - MARGIN:
        return "Flashlight worse than exact greedy"
    if lo > 1 + MARGIN:
        return "Flashlight better than exact greedy"
    return "inconclusive (CI crosses a margin bound)"


def close(a, b, tol):
    return abs(a - b) <= tol * max(1.0, abs(b))


def run_checks(res, ana, prog, data):
    checks, rec = [], {}

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    add("data sha256 is the sealed adult.data hash", res.get("data_sha256") == DATA_SHA256, res.get("data_sha256"))
    add("row count recomputed from adult.data", res.get("rows") == data.rows == 32561, f"{res.get('rows')} vs {data.rows}")
    loaded = prog[0] if prog else {}
    add("tuple and pattern counts recomputed (8688 tuples, 436,414 patterns as in the paper)",
        loaded.get("tuples") == len(data.t) and loaded.get("patterns") == data.patterns == 436414,
        f"progress {loaded.get('tuples')}/{loaded.get('patterns')}, recomputed {len(data.t)}/{data.patterns}")
    add("k is 20", res.get("k") == K)

    runs = res.get("flashlight", [])
    labels = [(r.get("sample_size"), r.get("seed")) for r in runs]
    want = [(s, sd) for s in SIZES for sd in SEEDS]
    add("split: Flashlight runs are exactly sizes 16 and 4 x seeds 10 to 19, in order, no development seeds",
        labels == want, f"{len(labels)} runs")

    def trace_ok(tr):
        return (len(tr) == K and [r.get("k") for r in tr] == list(range(1, K + 1))
                and tr[0]["pattern"] == [-1] * len(DIMS)
                and len({tuple(r["pattern"]) for r in tr}) == K)
    add("exact trace: k = 1..20, root first, 20 distinct patterns", trace_ok(res.get("exact", [])))
    add("every Flashlight trace: k = 1..20, root first, 20 distinct patterns", all(trace_ok(r["trace"]) for r in runs))

    # Recompute information gain from the recorded patterns, at k = 10 and k = 20 for every trace,
    # and at every k for the exact trace.
    ex = res["exact"]
    bad = []
    for r in ex:
        g = data.gain([e["pattern"] for e in ex[: r["k"]]])
        if not close(g, r["info_gain"], GAIN_TOL):
            bad.append((r["k"], g, r["info_gain"]))
    add("exact trace info_gain recomputed at every k (rel tol 1e-4)", not bad, bad[:3])
    exact_k = data.gain([e["pattern"] for e in ex])
    rec["exact_gain_k20"] = exact_k
    bad = []
    fk = {}
    for r in runs:
        tr = r["trace"]
        for kk in (10, K):
            g = data.gain([e["pattern"] for e in tr[:kk]])
            fk[(r["sample_size"], r["seed"], kk)] = g
            if not close(g, tr[kk - 1]["info_gain"], GAIN_TOL):
                bad.append((r["sample_size"], r["seed"], kk, g, tr[kk - 1]["info_gain"]))
    add("Flashlight info_gain recomputed at k = 10 and k = 20 for 20 traces (rel tol 1e-4)", not bad, bad[:3])

    add("progress.jsonl gain_k matches each trace's k = 20 gain exactly",
        len(prog) == 2 + len(runs) and close(prog[1]["gain_k"], ex[-1]["info_gain"], EXACT_TOL)
        and all(close(p["gain_k"], r["trace"][-1]["info_gain"], EXACT_TOL) for p, r in zip(prog[2:], runs)))

    for s in SIZES:
        sel = [r for r in runs if r["sample_size"] == s]
        ratios = [fk[(s, r["seed"], K)] / exact_k for r in sel]
        mean, lo, hi, half = tci(ratios)
        a = ana.get(f"s{s}", {})
        ar = a.get("ratio", {})
        add(f"s{s}: R mean, CI and verdict recomputed from recomputed gains (tol 1e-4)",
            ar.get("n") == len(ratios) == 10 and close(ar.get("mean", -1), mean, GAIN_TOL)
            and close(ar.get("ci95", [-1, -1])[0], lo, GAIN_TOL) and close(ar.get("ci95", [-1, -1])[1], hi, GAIN_TOL)
            and ar.get("verdict") == verdict(lo, hi, half),
            f"mean {mean:.6f} CI [{lo:.6f}, {hi:.6f}] half {half:.6f}")
        # Same statistic from recorded gains must match the analysis to 1e-9.
        rr = [r["trace"][-1]["info_gain"] / ex[-1]["info_gain"] for r in sel]
        m2, l2, h2, _ = tci(rr)
        add(f"s{s}: analysis.json R equals the statistic from recorded gains (tol 1e-9)",
            close(ar.get("mean", -1), m2, EXACT_TOL) and close(ar.get("ci95", [-1, -1])[0], l2, EXACT_TOL)
            and close(ar.get("ci95", [-1, -1])[1], h2, EXACT_TOL))
        missed = [it for r in sel for it in r["trace"][1:] if it.get("exact_argmax_in_sample_cube") is False]
        iters = sum(len(r["trace"]) - 1 for r in sel)
        med = float(np.median([it["approx_gain"] / it["exact_argmax_gain"] for it in missed])) if missed else None
        add(f"s{s}: missed-iteration count, iteration count and median gain ratio recounted",
            a.get("missed_iterations") == len(missed) and a.get("iterations") == iters == 190
            and med is not None and close(a.get("median_gain_ratio_on_missed", -1), med, EXACT_TOL),
            f"{len(missed)} of {iters}, median {med}")
        # Label identity: an iteration flagged in-cube must have picked the exact argmax gain.
        inc = [it for r in sel for it in r["trace"][1:] if it.get("exact_argmax_in_sample_cube") is True]
        add(f"s{s}: in-cube iterations have approx_gain equal to exact_argmax_gain, missed ones lower",
            all(close(it["approx_gain"], it["exact_argmax_gain"], 1e-9) for it in inc)
            and all(it["approx_gain"] < it["exact_argmax_gain"] for it in missed), f"{len(inc)} in-cube")
        trees = {t["leaves_requested"]: t["info_gain"] for t in res["trees"]}
        above = {str(kk): sum(r["trace"][kk - 1]["info_gain"] > trees[kk] for r in sel) for kk in (10, K)}
        add(f"s{s}: seeds above the tree at k = 10 and 20 recounted", a.get("seeds_above_tree") == above, above)
        add(f"s{s}: k = 10 and k = 20 mean gains recomputed",
            close(a.get("flashlight_gain_k10_mean", -1), float(np.mean([fk[(s, r['seed'], 10)] for r in sel])), GAIN_TOL)
            and close(a.get("flashlight_gain_k_mean", -1), float(np.mean([fk[(s, r['seed'], K)] for r in sel])), GAIN_TOL))
        rec[f"s{s}_R"] = {"mean": mean, "ci95": [lo, hi], "half_width": half, "verdict": verdict(lo, hi, half),
                          "missed": len(missed), "iterations": iters, "median_ratio_on_missed": med,
                          "seeds_above_tree": above}
    add("analysis exact_gain_k recomputed", close(ana.get("exact_gain_k", -1), exact_k, GAIN_TOL))
    add("trees: leaf counts 2 to 20, leaves equal to the request",
        [t["leaves_requested"] for t in res["trees"]] == list(range(2, K + 1))
        and all(t["leaves"] == t["leaves_requested"] for t in res["trees"]))
    rec["primary_endpoint"] = rec["s16_R"]["mean"]
    return checks, rec


def corrupt(res, ana, prog):
    out = []
    r = copy.deepcopy(res)
    r["flashlight"][0], r["flashlight"][1] = r["flashlight"][1], r["flashlight"][0]
    out.append(("reorder: swap two Flashlight runs", r, ana, prog))
    r = copy.deepcopy(res)
    t = r["flashlight"][2]["trace"]
    t[4], t[14] = t[14], t[4]
    out.append(("reorder: swap patterns 5 and 15 within one trace", r, ana, prog))
    r = copy.deepcopy(res)
    r["flashlight"][3]["trace"][-1]["info_gain"] *= 1.001
    out.append(("score change: k = 20 gain of one seed up 0.1%", r, ana, prog))
    a = copy.deepcopy(ana)
    a["s16"]["ratio"]["mean"] += 1e-6
    out.append(("score change: primary mean in analysis.json up 1e-6", res, a, prog))
    r = copy.deepcopy(res)
    del r["flashlight"][5]
    out.append(("membership change: drop one s = 16 seed", r, ana, prog))
    r = copy.deepcopy(res)
    r["flashlight"][6]["trace"][10]["pattern"] = r["exact"][10]["pattern"] if \
        r["exact"][10]["pattern"] != r["flashlight"][6]["trace"][10]["pattern"] else r["exact"][11]["pattern"]
    out.append(("membership change: replace one pattern in a trace", r, ana, prog))
    r = copy.deepcopy(res)
    it = next(i for i in r["flashlight"][0]["trace"][1:] if i.get("exact_argmax_in_sample_cube") is True)
    it["exact_argmax_in_sample_cube"] = False
    out.append(("label flip: one in-cube iteration marked missed", r, ana, prog))
    r = copy.deepcopy(res)
    r["flashlight"][7]["seed"] = 3
    out.append(("label flip: one seed relabelled to development seed 3", r, ana, prog))
    return out


def main(pkg, run, out_path):
    rd = os.path.join(pkg, "results", "extension", run)
    paths = {p: os.path.join(rd, p) for p in ("results.json", "analysis.json", "progress.jsonl")}
    res = json.load(open(paths["results.json"]))
    ana = json.load(open(paths["analysis.json"]))
    prog = [json.loads(line) for line in open(paths["progress.jsonl"]) if line.strip()]
    data = Data(res["data"])
    checks, rec = run_checks(res, ana, prog, data)
    ct = []
    for name, r, a, p in corrupt(res, ana, prog):
        c, _ = run_checks(r, a, p, data)
        ct.append({"name": name, "rejected": not all(x["ok"] for x in c),
                   "failed_checks": [x["name"] for x in c if not x["ok"]][:4]})
    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in ct)
    record = {"validator": "validate/validate_extension.py",
              "inputs": {os.path.relpath(v, pkg): sha(v) for v in paths.values()} | {res["data"]: sha(res["data"])},
              "passed": passed, "checks": checks, "corruption_tests": ct, "recomputed": rec}
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "rejected": sum(c["rejected"] for c in ct), "corruptions": len(ct),
                      "primary": rec["primary_endpoint"]}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
