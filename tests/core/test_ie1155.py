#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: optimal stem bucking
(step 1155, ext/misc/ext_ie1155.py, builtin
stembuck).

The witness is independent of the solver's cut-position
DP: the course optimum and the four scenario optima
are re-derived by a set-covering MILP (SciPy/HiGHS:
binary product-start variables plus a waste variable
per segment, every segment covered exactly once), and
the solver is checked against exhaustive cut-or-waste
enumeration on 40 seeded small instances.  The two
operator rules (longest log first and highest price
per segment first, each cutting where it stands) are
reimplemented from their stated definitions and every
printed plan is re-priced from the model definition.
This guard additionally drives the builtin and its
help example end to end through mr.py and checks the
named-error cases.  Headline: optimum 1230 against
930 longest-first (24.4% below) and 1110 density
(9.8% below) -- a zero-waste plan is worth less than
the optimum that wastes two segments.
"""
import importlib.util
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
DIAMETER = list(range(44, 20, -1))
DEFECT = [0] * 24
DEFECT[9] = 1
DEFECT[17] = 1
PRODUCTS = [[12, 28, 560, 1], [9, 32, 600, 0],
            [6, 26, 400, 0], [4, 22, 140, 1],
            [3, 15, 90, 99]]
SCENARIOS = [
    ("veneer480",
     [row[:] for row in PRODUCTS[:1]]
     + [[9, 32, 480, 0]] + PRODUCTS[2:], DEFECT),
    ("clearstem", PRODUCTS, [0] * 24),
    ("pulp180", PRODUCTS[:4] + [[3, 15, 180, 99]],
     DEFECT),
    ("beam700", [[12, 28, 700, 1]] + PRODUCTS[1:],
     DEFECT),
]
OPT_PLAN = [2] * 9 + [0] + [3] * 6 + [5] * 3 \
    + [4] * 4 + [0]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1155.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1155", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def feasible(diameter, defect, product, i):
    length = int(product[0])
    return (i + length <= len(diameter)
            and diameter[i + length - 1] >= product[1]
            and sum(defect[i:i + length]) <= product[3])


def price(diameter, products, defect, plan):
    """Re-price a plan (product per segment, 0 =
    waste) from the model definition, checking every
    log's length, small-end diameter and defect
    allowance.  Returns total value."""
    n = len(diameter)
    assert len(plan) == n
    total = 0.0
    i = 0
    while i < n:
        if plan[i] == 0:
            i += 1
            continue
        product = products[plan[i] - 1]
        length = int(product[0])
        assert plan[i:i + length] == [plan[i]] * length
        assert feasible(diameter, defect, product, i)
        total += product[2]
        i += length
    return total


def exhaustive(diameter, products, defect):
    """Best value over every cut-or-waste choice,
    enumerated without memoisation."""
    n = len(diameter)

    def rec(i):
        if i >= n:
            return 0.0
        best = rec(i + 1)  # waste segment i
        for product in products:
            if feasible(diameter, defect, product, i):
                cand = product[2] + rec(
                    i + int(product[0]))
                if cand > best:
                    best = cand
        return best

    return rec(0)


def milp_optimum(diameter, products, defect):
    """Set-covering MILP via SciPy/HiGHS: binary
    x[i, k] starts product k at segment i, w[i]
    wastes segment i; every segment is covered
    exactly once.  Maximise total price."""
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)
    n = len(diameter)
    starts = [(i, k) for i in range(n)
              for k, product in enumerate(products)
              if feasible(diameter, defect, product, i)]
    nv = len(starts) + n
    c = np.zeros(nv)
    for idx, (_i, k) in enumerate(starts):
        c[idx] = -products[k][2]
    rows = []
    for seg in range(n):
        r = np.zeros(nv)
        for idx, (i, k) in enumerate(starts):
            if i <= seg < i + int(products[k][0]):
                r[idx] = 1.0
        r[len(starts) + seg] = 1.0
        rows.append(r)
    res = milp(c, integrality=np.ones(nv),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(
                   np.array(rows), np.ones(n),
                   np.ones(n)))
    assert res.success, res.message
    return float(-res.fun)


def greedy(diameter, products, defect, mode):
    """Cut where you stand: mode 1 longest feasible
    product (ties to higher price), mode 2 highest
    price per segment (ties to longer); waste when
    nothing feasible starts here."""
    n = len(diameter)
    plan = [0] * n
    total = 0.0
    i = 0
    while i < n:
        feas = [k for k, product in enumerate(products)
                if feasible(diameter, defect, product, i)]
        if not feas:
            i += 1
            continue
        if mode == 1:
            k = max(feas, key=lambda k: (
                products[k][0], products[k][2]))
        else:
            k = max(feas, key=lambda k: (
                products[k][2] / products[k][0],
                products[k][0]))
        length = int(products[k][0])
        plan[i:i + length] = [k + 1] * length
        total += products[k][2]
        i += length
    return total, plan


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_stembuck(DIAMETER, PRODUCTS, DEFECT)
    check(r["plan"] == OPT_PLAN,
          "optimum wastes the defect segment")
    check(abs(r["value"] - 1230.0) < 1e-9,
          "optimum value 1230")
    check(r["logs"] == [[1, 9, 2, 600.0],
                        [11, 6, 3, 400.0],
                        [17, 3, 5, 90.0],
                        [20, 4, 4, 140.0]],
          "optimum log list")
    check(r["waste"] == 2, "optimum wastes 2 segments")
    check(abs(price(DIAMETER, PRODUCTS, DEFECT,
                    r["plan"]) - r["value"]) < 1e-9,
          "optimum re-priced from definition")
    check(abs(milp_optimum(DIAMETER, PRODUCTS, DEFECT)
              - r["value"]) < 1e-6,
          "MILP witness agrees on course optimum")
    # Operator rules from their stated definitions.
    for name, mode, want_value, want_plan, pct in (
            ("longest", 1, 930.0,
             [1] * 12 + [4] * 8 + [5] * 3 + [0], 24.4),
            ("density", 2, 1110.0,
             [2] * 9 + [4] * 12 + [5] * 3, 9.8)):
        got_value, got_plan = greedy(
            DIAMETER, PRODUCTS, DEFECT, mode)
        check(got_plan == want_plan, "%s plan" % name)
        check(abs(got_value - want_value) < 1e-9,
              "%s value" % name)
        check(abs(price(DIAMETER, PRODUCTS, DEFECT,
                        got_plan) - got_value) < 1e-9,
              "%s re-priced" % name)
        check(abs((r["value"] - got_value) / r["value"]
                  * 100 - pct) < 0.05,
              "%s %.1f%% below optimum" % (name, pct))
    check(greedy(DIAMETER, PRODUCTS, DEFECT, 2)[1]
          .count(0) == 0,
          "density plan wastes nothing yet loses")
    # Scenarios: MILP witness, solver agreement.
    for name, products, defect in SCENARIOS:
        rs = mod.solve_stembuck(DIAMETER, products,
                                defect)
        check(abs(milp_optimum(DIAMETER, products,
                               defect)
                  - rs["value"]) < 1e-6,
              "scenario %s MILP agrees" % name)
        check(abs(price(DIAMETER, products, defect,
                        rs["plan"]) - rs["value"]) < 1e-9,
              "scenario %s re-priced" % name)
    # Solver against exhaustive enumeration on seeded
    # small instances.
    rng = random.Random(1155)
    for trial in range(40):
        n = rng.randint(1, 13)
        top = rng.randint(30, 46)
        diameter = [top - rng.randint(0, 2) * i
                    for i in range(n)]
        diameter = [max(d, 10) for d in diameter]
        defect = [rng.choice([0, 0, 0, 1])
                  for _ in range(n)]
        products = [[rng.randint(2, 7),
                     rng.choice([15, 22, 28, 34]),
                     rng.choice([60, 140, 300, 520]),
                     rng.choice([0, 1, 99])]
                    for _ in range(rng.randint(1, 5))]
        want = exhaustive(diameter, products, defect)
        got = mod.solve_stembuck(diameter, products,
                                 defect)
        check(abs(got["value"] - want) < 1e-9,
              "seeded instance %d" % trial)
        check(abs(price(diameter, products, defect,
                        got["plan"]) - got["value"])
              < 1e-9,
              "seeded instance %d plan valid" % trial)
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    good_p = [[3, 15, 90, 99]]
    bad = [
        ("no segments", [], good_p, []),
        ("zero diameter", [0, 30], good_p, [0, 0]),
        ("negative diameter", [-5], good_p, [0]),
        ("nonfinite diameter",
         [float("inf")], good_p, [0]),
        ("defect length mismatch",
         [30, 29], good_p, [0]),
        ("defect not 0/1", [30], good_p, [2]),
        ("no products", [30], [], [0]),
        ("product row width", [30], [[3, 15, 90]], [0]),
        ("zero length", [30], [[0, 15, 90, 0]], [0]),
        ("fractional length",
         [30], [[2.5, 15, 90, 0]], [0]),
        ("negative min_diameter",
         [30], [[3, -1, 90, 0]], [0]),
        ("negative price", [30], [[3, 15, -9, 0]], [0]),
        ("negative max_defects",
         [30], [[3, 15, 90, -1]], [0]),
        ("fractional max_defects",
         [30], [[3, 15, 90, 0.5]], [0]),
        ("nonfinite product",
         [30], [[3, 15, float("nan"), 0]], [0]),
        ("over segment cap", [30] * 201, good_p,
         [0] * 201),
        ("over product cap", [30], good_p * 21, [0]),
    ]
    for label, diameter, products, defect in bad:
        try:
            mod.solve_stembuck(diameter, products, defect)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_stembuck([20], [[3, 15, 90, 99]], [0])
    check(r["plan"] == [0] and r["value"] == 0.0
          and r["logs"] == [] and r["waste"] == 1,
          "nothing fits: waste the only segment")
    r = mod.solve_stembuck(
        [40, 39, 38, 37, 36, 35],
        [[4, 30, 100, 0], [3, 30, 90, 0]], [0] * 6)
    check(r["plan"] == [2] * 6 and r["value"] == 180.0,
          "help example takes two short logs")
    r = mod.solve_stembuck([40, 39, 38],
                           [[3, 30, 90, 0]], [0, 1, 0])
    check(r["plan"] == [0, 0, 0] and r["value"] == 0.0,
          "defect blocks the only product")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    code = ("diameter = 44:-1:21; "
            "defect = zeros(1, 24); "
            "defect(10) = 1; defect(18) = 1; "
            "products = [12 28 560 1; 9 32 600 0; "
            "6 26 400 0; 4 22 140 1; 3 15 90 99]; "
            "[plan, value, logs] = stembuck(diameter, "
            "products, defect); "
            "fprintf('VALUE %.2f LOGS %d\\n', value, "
            "size(logs, 1)); "
            "fprintf('PLAN %s\\n', sprintf('%d ', plan));")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("VALUE 1230.00 LOGS 4" in lines,
          "builtin prints 1230 / 4 logs")
    check("PLAN " + "".join("%d " % v for v in OPT_PLAN)
          in lines, "builtin plan vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[plan, value] = stembuck("
               "[40 39 38 37 36 35], "
               "[4 30 100 0; 3 30 90 0], "
               "[0 0 0 0 0 0]); "
               "fprintf('EX %.2f %s\\n', value, "
               "sprintf('%d ', plan));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 180.00 2 2 2 2 2 2 "
          in out.stdout.splitlines(),
          "help example value 180 plan all 2")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[p, v] = stembuck([30], "
               "[3 15 90 0], [2]);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "stembuck" in (out.stdout + out.stderr),
          "bad defect is a named builtin error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "stembuck1155.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM segments 24 products 5",
            "OPT value 1230.00 plan "
            "2 2 2 2 2 2 2 2 2 0 3 3 3 3 3 3 "
            "5 5 5 4 4 4 4 0 ",
            "OPT logs 4 waste 2",
            "HEUR longest value 930.00 plan "
            "1 1 1 1 1 1 1 1 1 1 1 1 "
            "4 4 4 4 4 4 4 4 5 5 5 0 ",
            "HEUR density value 1110.00 plan "
            "2 2 2 2 2 2 2 2 2 "
            "4 4 4 4 4 4 4 4 4 4 4 4 5 5 5 ",
            "SCEN veneer480 value 1170.00 plan "
            "3 3 3 3 3 3 4 4 4 4 3 3 3 3 3 3 "
            "5 5 5 4 4 4 4 0 ",
            "SCEN clearstem value 1380.00 plan "
            "3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 "
            "5 5 5 5 5 5 ",
            "SCEN pulp180 value 1500.00 plan "
            "2 2 2 2 2 2 2 2 2 "
            "5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 ",
            "SCEN beam700 value 1230.00 plan "
            "2 2 2 2 2 2 2 2 2 0 3 3 3 3 3 3 "
            "5 5 5 4 4 4 4 0 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1155(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1155 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1155 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
