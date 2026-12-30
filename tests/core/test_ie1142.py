#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: retail shelf-space
allocation (step 1142, ext/misc/ext_ie1142.py, builtin
shelfspace).

The witness is independent of the solver's DP: the
course optimum is re-derived by exhaustive enumeration
of all 749398 allocations of 36 facings over 6
products, the four scenario optima by a facing-level
MILP (SciPy/HiGHS: one binary per product per facing
count), and the solver is checked against brute-force
enumeration on 40 seeded small instances.  The three
shop rules (marginal greedy, proportional to sales
potential, equal facings) are reimplemented from their
stated definitions and every printed allocation is
re-priced from the model definition.  This guard
additionally drives the builtin and its help example
end to end through mr.py, checks the named-error cases
and the DOCS-fa.md index line.  Headline: optimum
895.48 against 802.87 marginal greedy (+11.5%),
725.13 proportional (+23.5%) and 680.86 equal
(+31.5%) -- shelf space is a concentration decision,
not a sharing decision.
"""
import importlib.util
import itertools
import math
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
PRODUCTS = [[180, 8, 1.8, 10, 0.25],
            [140, 6, 2.5, 10, 0.35],
            [140, 6, 2.5, 10, 0.25],
            [50, 4, 1.2, 7, 0.35],
            [50, 8, 3.5, 8, 0],
            [90, 6, 1.8, 8, 0.35]]
SHELF = 36
SCENARIOS = [
    ("longshelf", PRODUCTS, 42),
    ("shortshelf", PRODUCTS, 30),
    ("nouplift",
     [row[:4] + [0] for row in PRODUCTS], SHELF),
    ("margin4",
     PRODUCTS[:3] + [[50, 4, 3.6, 7, 0.35]]
     + PRODUCTS[4:], SHELF),
]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1142.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1142", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def profit_of(products, alloc):
    """Re-price an allocation from the definition."""
    total = 0.0
    for row, x in zip(products, alloc):
        if x > 0:
            a, b, margin, threshold, uplift = row
            rate = a * x / (x + b)
            if x >= threshold:
                rate *= 1.0 + uplift
            total += margin * rate
    return total


def exhaustive(products, shelf):
    """Best profit over every allocation of exactly
    shelf facings, by plain recursion on products.
    Returns (best profit, allocations seen)."""
    n = len(products)
    best = [float("-inf")]
    seen = [0]
    alloc = [0] * n

    def rec(i, left):
        if i == n - 1:
            alloc[i] = left
            seen[0] += 1
            v = profit_of(products, alloc)
            if v > best[0]:
                best[0] = v
            return
        for x in range(left + 1):
            alloc[i] = x
            rec(i + 1, left - x)

    rec(0, shelf)
    return best[0], seen[0]


def milp_optimum(products, shelf):
    """Facing-level MILP via SciPy/HiGHS: binary
    y[i, x] picks product i's facing count."""
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)
    n = len(products)
    width = shelf + 1
    c = np.zeros(n * width)
    for i, row in enumerate(products):
        for x in range(width):
            c[i * width + x] = -profit_of([row], [x])
    rows = []
    lo = []
    hi = []
    for i in range(n):
        r = np.zeros(n * width)
        r[i * width:(i + 1) * width] = 1.0
        rows.append(r)
        lo.append(1.0)
        hi.append(1.0)
    r = np.zeros(n * width)
    for i in range(n):
        for x in range(width):
            r[i * width + x] = float(x)
    rows.append(r)
    lo.append(-np.inf)
    hi.append(float(shelf))
    res = milp(c, integrality=np.ones(n * width),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(
                   np.array(rows), lo, hi))
    assert res.success, res.message
    return -float(res.fun)


def greedy(products, shelf):
    alloc = [0] * len(products)
    for _ in range(shelf):
        pick = max(
            range(len(products)),
            key=lambda i: profit_of(
                products,
                alloc[:i] + [alloc[i] + 1]
                + alloc[i + 1:])
            - profit_of(products, alloc))
        alloc[pick] += 1
    return alloc


def proportional(products, shelf):
    w = [row[0] * row[2] for row in products]
    raw = [shelf * wi / sum(w) for wi in w]
    alloc = [int(math.floor(r)) for r in raw]
    order = sorted(range(len(products)),
                   key=lambda i: raw[i] - alloc[i],
                   reverse=True)
    for i in order[:shelf - sum(alloc)]:
        alloc[i] += 1
    return alloc


def equal(products, shelf):
    n = len(products)
    alloc = [shelf // n] * n
    for i in range(shelf - sum(alloc)):
        alloc[i] += 1
    return alloc


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_shelfspace(PRODUCTS, SHELF)
    check(r["alloc"] == [10, 10, 10, 0, 3, 3],
          "optimum parks three products on threshold, "
          "delists product 4")
    check(abs(r["profit"] - 895.4772727272727) < 1e-9,
          "optimum profit 895.4773")
    check(abs(profit_of(PRODUCTS, r["alloc"])
              - r["profit"]) < 1e-9,
          "optimum re-priced from definition")
    best, seen = exhaustive(PRODUCTS, SHELF)
    check(seen == 749398,
          "exhaustive saw 749398 allocations")
    check(abs(best - r["profit"]) < 1e-9,
          "exhaustive enumeration agrees with DP")
    # Threshold structure of the optimum.
    for i in range(3):
        check(r["alloc"][i] == PRODUCTS[i][3],
              "product %d exactly on threshold" % (i + 1))
    check(r["listed"] == 5 and r["used"] == SHELF,
          "five listed, shelf full")
    # Shop rules from their stated definitions.
    for name, fn, want_alloc, want_profit, pct in (
            ("greedy", greedy, [8, 11, 8, 1, 4, 4],
             802.8686274509804, 11.5),
            ("proportional", proportional,
             [8, 9, 9, 2, 4, 4], 725.1333333333333,
             23.5),
            ("equal", equal, [6, 6, 6, 6, 6, 6],
             680.8571428571429, 31.5)):
        alloc = fn(PRODUCTS, SHELF)
        check(alloc == want_alloc,
              "%s allocation" % name)
        v = profit_of(PRODUCTS, alloc)
        check(abs(v - want_profit) < 1e-9,
              "%s profit" % name)
        check(abs((r["profit"] - v) / v * 100 - pct)
              < 0.05,
              "optimum beats %s by %.1f%%" % (name, pct))
    # Scenarios: MILP witness, solver agreement.
    for name, products, shelf in SCENARIOS:
        rs = mod.solve_shelfspace(products, shelf)
        check(abs(milp_optimum(products, shelf)
                  - rs["profit"]) < 1e-6,
              "scenario %s MILP agrees" % name)
        check(sum(rs["alloc"]) <= shelf
              and abs(profit_of(products, rs["alloc"])
                      - rs["profit"]) < 1e-9,
              "scenario %s allocation re-priced" % name)
    # Without uplift, marginal greedy must be exact:
    # the threshold is the whole lesson.
    plain = [row[:4] + [0] for row in PRODUCTS]
    check(abs(profit_of(plain, greedy(plain, SHELF))
              - mod.solve_shelfspace(plain, SHELF)
              ["profit"]) < 1e-9,
          "greedy exact when uplift is zero")
    # Solver against brute force on seeded instances.
    rng = random.Random(1142)
    for trial in range(40):
        n = rng.randint(1, 5)
        shelf = rng.randint(0, 12)
        products = [[rng.choice([30, 60, 100, 150]),
                     rng.choice([1, 2, 4, 7]),
                     rng.choice([0.8, 1.5, 3.0]),
                     rng.randint(1, 8),
                     rng.choice([0, 0.2, 0.5])]
                    for _ in range(n)]
        want = max(
            profit_of(products, alloc)
            for alloc in itertools.product(
                range(shelf + 1), repeat=n)
            if sum(alloc) <= shelf)
        got = mod.solve_shelfspace(products, shelf)
        check(abs(got["profit"] - want) < 1e-9,
              "seeded instance %d" % trial)
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    bad = [
        ("no products", [], SHELF),
        ("row width", [[100, 2, 2, 3]], SHELF),
        ("zero A", [[0, 2, 2, 3, 0.5]], SHELF),
        ("negative b", [[100, -2, 2, 3, 0.5]], SHELF),
        ("zero margin", [[100, 2, 0, 3, 0.5]], SHELF),
        ("zero threshold",
         [[100, 2, 2, 0, 0.5]], SHELF),
        ("fractional threshold",
         [[100, 2, 2, 2.5, 0.5]], SHELF),
        ("negative uplift",
         [[100, 2, 2, 3, -0.1]], SHELF),
        ("nonfinite product",
         [[float("inf"), 2, 2, 3, 0.5]], SHELF),
        ("negative shelf", PRODUCTS, -1),
        ("fractional shelf", PRODUCTS, 36.5),
        ("nonfinite shelf", PRODUCTS, float("nan")),
        ("over product cap",
         [[100, 2, 2, 3, 0.5]] * 13, SHELF),
        ("over shelf cap", PRODUCTS, 201),
    ]
    for label, products, shelf in bad:
        try:
            mod.solve_shelfspace(products, shelf)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_shelfspace(PRODUCTS, 0)
    check(r["alloc"] == [0] * 6 and r["profit"] == 0,
          "empty shelf delists everything")
    r = mod.solve_shelfspace([[100, 2, 2, 3, 0.5]], 5)
    check(r["alloc"] == [5]
          and abs(r["profit"]
                  - 2 * 100 * 5 / 7 * 1.5) < 1e-9,
          "single product takes the shelf")
    r = mod.solve_shelfspace(
        [[100, 2, 2, 3, 0.5], [100, 2, 2, 3, 0.5]], 4)
    check(r["alloc"] == [1, 3]
          and abs(r["profit"] - 246.66666666666669)
          < 1e-9,
          "help example concentrates on one threshold")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    # DOCS index line (the step-1137 carseq lesson).
    with open(os.path.join(ROOT, "DOCS-fa.md"),
              encoding="utf-8") as fh:
        docs = fh.read()
    check("`shelfspace` — [alloc, profit, info] = "
          "shelfspace(products, shelf)" in docs,
          "shelfspace in DOCS-fa.md index")
    code = ("[alloc, profit, info] = shelfspace("
            "[180 8 1.8 10 0.25; 140 6 2.5 10 0.35; "
            "140 6 2.5 10 0.25; 50 4 1.2 7 0.35; "
            "50 8 3.5 8 0; 90 6 1.8 8 0.35], 36); "
            "fprintf('PROFIT %.2f INFO %s\\n', profit, "
            "sprintf('%d ', info)); "
            "fprintf('ALLOC %s\\n', "
            "sprintf('%d ', alloc));")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("PROFIT 895.48 INFO 36 6 5 " in lines,
          "builtin prints 895.48 / 36 6 5")
    check("ALLOC 10 10 10 0 3 3 " in lines,
          "builtin allocation vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[alloc, profit] = shelfspace("
               "[100 2 2 3 0.5; 100 2 2 3 0.5], 4); "
               "fprintf('EX %.2f %s\\n', profit, "
               "sprintf('%d ', alloc));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 246.67 1 3 " in out.stdout.splitlines(),
          "help example profit 246.67 alloc 1 3")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[a, p] = shelfspace("
               "[100 2 2 2.5 0.5], 4);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "shelfspace" in (out.stdout + out.stderr),
          "fractional threshold is a named builtin "
          "error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "shelfspace1142.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM shelf 36 products 6",
            "OPT profit 895.48 alloc 10 10 10 0 3 3 ",
            "HEUR greedy profit 802.87 alloc "
            "8 11 8 1 4 4 ",
            "HEUR proportional profit 725.13 alloc "
            "8 9 9 2 4 4 ",
            "HEUR equal profit 680.86 alloc "
            "6 6 6 6 6 6 ",
            "SCEN longshelf profit 978.45 alloc "
            "10 10 10 1 3 8 ",
            "SCEN shortshelf profit 793.75 alloc "
            "10 10 10 0 0 0 ",
            "SCEN nouplift profit 726.66 alloc "
            "9 9 9 1 4 4 ",
            "SCEN margin4 profit 930.84 alloc "
            "10 10 10 3 1 2 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1142(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1142 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1142 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
