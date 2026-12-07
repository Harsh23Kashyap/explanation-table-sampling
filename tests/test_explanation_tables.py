import math
import os
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import explanation_tables as et  # noqa: E402

EXERCISE = [
    ("Fri", "Dawn", "Banana", 1), ("Fri", "Night", "Green salad", 1), ("Sun", "Dusk", "Oatmeal", 1),
    ("Sun", "Morning", "Banana", 1), ("Mon", "Afternoon", "Oatmeal", 1), ("Mon", "Midday", "Banana", 1),
    ("Tue", "Morning", "Green salad", 0), ("Wed", "Night", "Burgers", 0), ("Thu", "Dawn", "Oatmeal", 1),
    ("Sat", "Afternoon", "Nuts", 0), ("Sat", "Dawn", "Banana", 0), ("Sat", "Dawn", "Oatmeal", 0),
    ("Sat", "Dusk", "Rice", 0), ("Sat", "Midday", "Toast", 0),
]


def exercise_table():
    df = pd.DataFrame([r[:3] for r in EXERCISE], columns=["day", "time", "meal"])
    return df, np.array([r[3] for r in EXERCISE]), et.Table(df, np.array([r[3] for r in EXERCISE]))


def test_paper_worked_example_second_pattern():
    _, _, table = exercise_table()
    rows = [3, 8, 10]  # rows 4, 9 and 11 of Table 1, the sample used in the paper
    patterns, est, trace = et.build(table, 2, sample_size=3, rng=np.random.default_rng(0), sample_rows=rows)
    assert table.readable(patterns[1]) == ("Sat", "*", "*")
    assert math.isclose(trace[1]["approx_gain"], 5 * math.log(2), rel_tol=1e-6)
    sat = table.matches(patterns[1])
    assert np.allclose(est[~sat], 7 / 9, atol=1e-6)
    assert np.all(est[sat] < 1e-6)


def test_exact_greedy_also_picks_saturday_first():
    _, _, table = exercise_table()
    patterns, _, _ = et.build(table, 2)
    assert table.readable(patterns[1]) == ("Sat", "*", "*")


def test_info_gain_is_monotone():
    _, _, table = exercise_table()
    _, _, trace = et.build(table, 5)
    gains = [r["info_gain"] for r in trace]
    assert all(b >= a - 1e-6 for a, b in zip(gains, gains[1:]))


def test_extension_runner_refuses_without_valid_seal(tmp_path):
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_extension.py"), "--package", str(tmp_path)],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert "seal" in (proc.stderr + proc.stdout).lower()


def test_ratio_verdicts():
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import analyze_extension as an

    assert an.ratio_summary([0.998, 1.0, 0.999, 1.001, 0.997])["verdict"].startswith("tie")
    assert an.ratio_summary([0.95, 0.951, 0.949, 0.952, 0.95])["verdict"].startswith("Flashlight worse")
    assert an.ratio_summary([0.9, 1.1, 0.95, 1.05, 1.0])["verdict"].startswith("inconclusive")
