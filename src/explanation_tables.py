"""Explanation tables (El Gebaly et al., IEEE DEB 2018), reimplemented from Section 2 of the paper.

Rows with identical dimension values share one maximum-entropy estimate, so the table is held as
distinct tuples with a row count n and an outcome sum y. A pattern is a tuple of codes with -1 as
the wildcard. Candidate aggregates come from one group-by per subset of attributes. Flashlight keeps
only the patterns that match at least one sampled row (the data cube of the sample), which is the
candidate set the paper's LCA procedure produces; the aggregates over T are exact either way.
"""
import itertools

import numpy as np
import pandas as pd

ADULT_COLUMNS = ["age", "workclass", "fnlwgt", "education", "education-num", "marital-status", "occupation",
                 "relationship", "race", "sex", "capital-gain", "capital-loss", "hours-per-week", "native-country",
                 "income"]
ADULT_DIMENSIONS = ["workclass", "education", "marital-status", "occupation", "relationship", "race", "sex",
                    "native-country"]
EPS = 1e-9


def load_adult(path):
    df = pd.read_csv(path, header=None, names=ADULT_COLUMNS, skipinitialspace=True, comment="|")
    df = df.dropna(subset=["income"])
    outcome = df["income"].str.rstrip(".").eq(">50K").astype(int).to_numpy()
    return df[ADULT_DIMENSIONS].astype(str).reset_index(drop=True), outcome


class Table:
    def __init__(self, dims, outcome):
        codes = np.stack([pd.factorize(dims[c])[0] for c in dims.columns], axis=1)
        self.labels = [list(pd.factorize(dims[c])[1]) for c in dims.columns]
        self.tuples, self.row_to_tuple = np.unique(codes, axis=0, return_inverse=True)
        self.row_to_tuple = self.row_to_tuple.ravel()
        self.n = np.bincount(self.row_to_tuple).astype(float)
        self.y = np.bincount(self.row_to_tuple, weights=outcome).astype(float)
        self.n_rows = len(outcome)
        d = codes.shape[1]
        self.groups = []
        for mask in itertools.product([0, 1], repeat=d):
            cols = [j for j in range(d) if mask[j]]
            if cols:
                keys, inv = np.unique(self.tuples[:, cols], axis=0, return_inverse=True)
                inv = inv.ravel()
            else:
                keys, inv = np.zeros((1, 0), dtype=int), np.zeros(len(self.tuples), dtype=int)
            cnt = np.bincount(inv, weights=self.n, minlength=len(keys))
            ysum = np.bincount(inv, weights=self.y, minlength=len(keys))
            self.groups.append({"cols": cols, "keys": keys, "inv": inv, "count": cnt, "ysum": ysum})

    def pattern(self, g, k):
        grp = self.groups[g]
        p = [-1] * self.tuples.shape[1]
        for j, c in enumerate(grp["cols"]):
            p[c] = int(grp["keys"][k, j])
        return tuple(p)

    def matches(self, p):
        m = np.ones(len(self.tuples), dtype=bool)
        for j, v in enumerate(p):
            if v >= 0:
                m &= self.tuples[:, j] == v
        return m

    def readable(self, p):
        return tuple("*" if v < 0 else self.labels[j][v] for j, v in enumerate(p))

    def kl(self, est):
        est = np.clip(est, EPS, 1 - EPS)
        return float(-(self.y * np.log(est) + (self.n - self.y) * np.log(1 - est)).sum())


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def fit_max_entropy(table, patterns, sweeps=500, tol=1e-9):
    """Iterative scaling: adjust one weight per pattern until each pattern's mean estimate equals its true mean."""
    masks = [table.matches(p) for p in patterns]
    targets = []
    for m in masks:
        f = table.y[m].sum() / table.n[m].sum()
        targets.append(min(max(f, EPS), 1 - EPS) * table.n[m].sum())
    z = np.zeros(len(table.tuples))
    for _ in range(sweeps):
        worst = 0.0
        for m, target in zip(masks, targets):
            nm, zm = table.n[m], z[m]
            delta = 0.0
            for _ in range(100):
                s = _sigmoid(zm + delta)
                g = (nm * s).sum() - target
                h = (nm * s * (1 - s)).sum()
                if abs(g) < tol * nm.sum() or h <= 0:
                    break
                delta -= float(np.clip(g / h, -20, 20))
            z[m] = zm + delta
            worst = max(worst, abs(delta))
        if worst < 1e-10:
            break
    return _sigmoid(z)


def _gains(table, g, est):
    grp = table.groups[g]
    cnt, f = grp["count"], grp["ysum"] / grp["count"]
    fhat = np.bincount(grp["inv"], weights=table.n * est, minlength=len(cnt)) / cnt
    fhat = np.clip(fhat, EPS, 1 - EPS)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(f > 0, f * np.log(f / fhat), 0.0)
        b = np.where(f < 1, (1 - f) * np.log((1 - f) / (1 - fhat)), 0.0)
    return cnt * (a + b)


def build(table, k, sample_size=None, rng=None, sample_rows=None, record_misses=False):
    """Greedy explanation table with k patterns.

    sample_size=None searches every pattern in the data cube of T (exact greedy). Otherwise each iteration
    draws a fresh sample of rows (or uses sample_rows for the first iteration) and searches its data cube.
    """
    root = tuple([-1] * table.tuples.shape[1])
    patterns = [root]
    est = fit_max_entropy(table, patterns)
    trace = [{"k": 1, "pattern": root, "info_gain": 0.0}]
    kl0 = table.kl(est)
    for it in range(k - 1):
        if sample_size is not None:
            if it == 0 and sample_rows is not None:
                rows = np.asarray(sample_rows)
            else:
                rows = rng.choice(table.n_rows, size=sample_size, replace=False)
            sample_tuples = np.unique(table.row_to_tuple[rows])
        best, best_exact = (-1.0, None), (-1.0, None)
        for g in range(len(table.groups)):
            gains = _gains(table, g, est)
            for p_idx in np.argsort(-gains)[: len(patterns) + 1]:
                if table.pattern(g, p_idx) not in patterns:
                    if gains[p_idx] > best_exact[0]:
                        best_exact = (float(gains[p_idx]), (g, int(p_idx)))
                    break
            if sample_size is None:
                continue
            cand = np.unique(table.groups[g]["inv"][sample_tuples])
            for p_idx in cand[np.argsort(-gains[cand])][: len(patterns) + 1]:
                if table.pattern(g, int(p_idx)) not in patterns:
                    if gains[p_idx] > best[0]:
                        best = (float(gains[p_idx]), (g, int(p_idx)))
                    break
        chosen = best_exact if sample_size is None else best
        if chosen[1] is None:
            break
        p = table.pattern(*chosen[1])
        patterns.append(p)
        est = fit_max_entropy(table, patterns)
        row = {"k": len(patterns), "pattern": p, "approx_gain": chosen[0], "info_gain": kl0 - table.kl(est)}
        if record_misses and sample_size is not None:
            row["exact_argmax_in_sample_cube"] = table.pattern(*best_exact[1]) == p or bool(
                table.groups[best_exact[1][0]]["inv"][sample_tuples].__eq__(best_exact[1][1]).any())
            row["exact_argmax_gain"] = best_exact[0]
        trace.append(row)
    return patterns, est, trace


def tree_gain(dims, outcome, leaves, table):
    """Information gain of a scikit-learn tree with a fixed leaf count, fit on all rows (summarization, not prediction)."""
    from sklearn.preprocessing import OneHotEncoder
    from sklearn.tree import DecisionTreeClassifier

    x = OneHotEncoder(handle_unknown="ignore").fit_transform(dims)
    clf = DecisionTreeClassifier(criterion="entropy", max_leaf_nodes=leaves, random_state=0).fit(x, outcome)
    p = clf.predict_proba(x)[:, list(clf.classes_).index(1)]
    est_rows = np.clip(p, EPS, 1 - EPS)
    kl_tree = float(-(outcome * np.log(est_rows) + (1 - outcome) * np.log(1 - est_rows)).sum())
    root = np.full(len(table.tuples), table.y.sum() / table.n.sum())
    return table.kl(root) - kl_tree, int(clf.get_n_leaves())
