#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: exact repair-kit
stocking under weight and volume (step 1173,
ext/misc/ext_ie1173.py, builtin repairkit).

The witness is independent of the solver's DP: the
course optimum and the five scenario optima are
re-derived by an incremental-binary MILP (SciPy/
HiGHS: one binary per stocked unit, marginal-saving
coefficients from the model definition, precedence
between consecutive units of a part, one weight and
one volume constraint), and the solver is checked
against exhaustive enumeration over stock vectors
on seeded small instances.  The three greedy rules
(marginal saving, saving per hectogram, saving per
combined resource share) are reimplemented from
their stated definitions and every printed stock
vector is re-priced from the model definition.
This guard additionally drives the builtin and its
help example end to end through mr.py and checks
the named-error cases.  Headline: optimum 7546.38
expected shortage cost a week against 8873.92
marginal greedy (17.6% above) and 8211.20
saving-per-kilogram greedy (8.8% above), while
even combined-resource greedy stays 1.8% above --
two scarcities at once break greedy exactness.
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
PARTS = [[2.4, 900, 14, 9, 8], [3.8, 350, 6, 14, 10],
         [1.2, 2400, 38, 30, 5], [5.1, 120, 3, 5, 12],
         [0.7, 5200, 55, 42, 3], [2.9, 480, 11, 18, 8],
         [4.4, 210, 5, 7, 11], [1.6, 1500, 24, 16, 6],
         [3.3, 260, 8, 22, 9], [0.9, 3100, 30, 20, 4]]
CAPS = [260, 210]
OPT_STOCK = [3, 2, 1, 0, 1, 0, 1, 2, 0, 2]
OPT_COST = 7546.384001809232
SCENARIOS = [
    ("weight200", PARTS, [200, 210],
     [2, 2, 1, 1, 1, 0, 2, 1, 0, 1], 9036.21),
    ("volume150", PARTS, [260, 150],
     [2, 0, 1, 0, 1, 0, 1, 2, 0, 1], 9293.54),
    ("both20", PARTS, [312, 252],
     [3, 1, 2, 1, 1, 1, 2, 2, 0, 2], 6280.17),
    ("motorsurge",
     [r[:] if i != 4 else [1.4, 5200, 55, 42, 3]
      for i, r in enumerate(PARTS)], CAPS,
     [3, 2, 1, 1, 2, 0, 0, 1, 0, 1], 9270.04),
    ("compcost",
     [r[:] if i != 2 else [1.2, 4800, 38, 30, 5]
      for i, r in enumerate(PARTS)], CAPS,
     [2, 1, 2, 2, 1, 0, 2, 2, 0, 1], 8103.96),
]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1173.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1173", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def shortage(lam, x):
    """E[(D-x)+], D ~ Poisson(lam), direct pmf sum."""
    pmf = math.exp(-lam)
    total = 0.0
    for d in range(0, 200):
        if d > 0:
            pmf = pmf * lam / d if lam > 0 else 0.0
        if d > x:
            total += (d - x) * pmf
    return total


def costof(parts, stock, caps):
    """Expected shortage cost from the model
    definition, checking caps and both scarcities."""
    assert sum(x * r[2] for x, r in zip(stock, parts)) \
        <= caps[0], stock
    assert sum(x * r[3] for x, r in zip(stock, parts)) \
        <= caps[1], stock
    total = 0.0
    for row, x in zip(parts, stock):
        assert 0 <= x <= row[4], (row, x)
        total += row[1] * shortage(row[0], x)
    return total


def milp_optimum(parts, caps):
    """Incremental-binary MILP via SciPy/HiGHS: one
    binary per stocked unit, coefficient the marginal
    saving of that unit, precedence y(i,k) <=
    y(i,k-1), one weight and one volume constraint."""
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)
    variables = []
    for i, row in enumerate(parts):
        for k in range(1, int(row[4]) + 1):
            saving = row[1] * (shortage(row[0], k - 1)
                               - shortage(row[0], k))
            variables.append((i, k, saving))
    n = len(variables)
    pos = {(i, k): j for j, (i, k, _s)
           in enumerate(variables)}
    rows = [np.array([parts[i][2]
                      for i, _k, _s in variables],
                     dtype=float),
            np.array([parts[i][3]
                      for i, _k, _s in variables],
                     dtype=float)]
    lb = [-np.inf, -np.inf]
    ub = [float(caps[0]), float(caps[1])]
    for j, (i, k, _s) in enumerate(variables):
        if k > 1:
            row = np.zeros(n)
            row[j] = 1.0
            row[pos[(i, k - 1)]] = -1.0
            rows.append(row)
            lb.append(-np.inf)
            ub.append(0.0)
    res = milp(-np.array([s for _i, _k, s in variables]),
               integrality=np.ones(n),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(
                   np.array(rows), np.array(lb),
                   np.array(ub)))
    assert res.success, res.message
    empty = sum(row[1] * shortage(row[0], 0)
                for row in parts)
    return empty + float(res.fun)


def exhaustive(parts, caps):
    """Least cost over every stock vector in the
    0..cap box within both scarcities.  No
    memoisation, no shared code path."""
    best = None
    ranges = [range(int(row[4]) + 1) for row in parts]
    for stock in itertools.product(*ranges):
        if sum(x * r[2] for x, r in zip(stock, parts)) \
                > caps[0]:
            continue
        if sum(x * r[3] for x, r in zip(stock, parts)) \
                > caps[1]:
            continue
        total = costof(parts, list(stock), caps)
        if best is None or total < best:
            best = total
    return best


def rule(parts, caps, mode):
    """Greedy rules from their stated definitions, one
    unit at a time while it fits both scarcities and
    the part cap, ties to the lowest part number:
    mode 1 marginal saving, mode 2 saving per
    hectogram, mode 3 saving per combined resource
    share weight/W + volume/V.  Returns (cost,
    stock)."""
    stock = [0] * len(parts)
    w = v = 0
    while True:
        best = None
        best_key = None
        for i, row in enumerate(parts):
            if stock[i] >= row[4] \
                    or w + row[2] > caps[0] \
                    or v + row[3] > caps[1]:
                continue
            gain = row[1] * (
                shortage(row[0], stock[i])
                - shortage(row[0], stock[i] + 1))
            if mode == 1:
                key = gain
            elif mode == 2:
                key = gain / row[2]
            else:
                key = gain / (row[2] / caps[0]
                              + row[3] / caps[1])
            if best_key is None or key > best_key:
                best, best_key = i, key
        if best is None:
            break
        stock[best] += 1
        w += parts[best][2]
        v += parts[best][3]
    return costof(parts, stock, caps), stock


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_repairkit(PARTS, CAPS)
    check(r["stock"] == OPT_STOCK, "optimum stock")
    check(abs(r["cost"] - OPT_COST) < 1e-9,
          "optimum cost 7546.38")
    check(r["wused"] == 260 and r["vused"] == 206
          and r["parts"] == 10,
          "weight filled exactly, 206 of 210 volume")
    check(abs(costof(PARTS, r["stock"], CAPS)
              - r["cost"]) < 1e-9,
          "optimum re-priced from definition")
    check(abs(milp_optimum(PARTS, CAPS)
              - r["cost"]) < 1e-6,
          "MILP witness agrees on course optimum")
    check(abs(costof(PARTS, [0] * 10, CAPS)
              - 18986.00) < 0.01,
          "empty van costs 18986.00")
    # Frequency is not value: the most frequent part
    # (filters, lambda 5.1) stocks zero, the rarest
    # (motor, lambda 0.7) stocks one.
    check(r["stock"][3] == 0 and r["stock"][4] == 1,
          "frequent cheap part zero, rare dear part one")
    # Greedy rules from their stated definitions.
    for name, mode, want_stock, want_cost, pct in (
            ("marginal", 1,
             [1, 1, 2, 0, 2, 0, 0, 1, 0, 1],
             8873.92, 17.6),
            ("perkg", 2,
             [2, 3, 1, 2, 1, 1, 2, 1, 0, 1],
             8211.20, 8.8),
            ("combined", 3,
             [3, 1, 1, 2, 1, 1, 2, 2, 0, 1],
             7679.63, 1.8)):
        got_cost, got_stock = rule(PARTS, CAPS, mode)
        check(got_stock == want_stock,
              "%s stock" % name)
        check(abs(got_cost - want_cost) < 0.01,
              "%s cost" % name)
        check(abs((got_cost - r["cost"]) / r["cost"]
                  * 100 - pct) < 0.05,
              "%s %.1f%% above optimum" % (name, pct))
    # Scenarios: MILP witness, solver agreement,
    # re-pricing from the definition.
    for name, parts, caps, want_stock, want_cost \
            in SCENARIOS:
        rs = mod.solve_repairkit(parts, caps)
        check(rs["stock"] == want_stock,
              "scenario %s stock" % name)
        check(abs(rs["cost"] - want_cost) < 0.01,
              "scenario %s cost" % name)
        check(abs(milp_optimum(parts, caps)
                  - rs["cost"]) < 1e-6,
              "scenario %s MILP agrees" % name)
        check(abs(costof(parts, rs["stock"], caps)
                  - rs["cost"]) < 1e-9,
              "scenario %s re-priced" % name)
    # Solver against exhaustive enumeration on seeded
    # small instances.
    rng = random.Random(1173)
    trials = 0
    while trials < 40:
        n = rng.randint(2, 4)
        parts = [[
            rng.choice([0.0, 0.5, 1.5, 3.0, 5.0]),
            rng.choice([0, 100, 700, 3000]),
            rng.randint(1, 30),
            rng.randint(1, 30),
            rng.randint(0, 4)] for _i in range(n)]
        caps = [rng.randint(0, 60), rng.randint(0, 60)]
        want = exhaustive(parts, caps)
        got = mod.solve_repairkit(parts, caps)
        check(abs(got["cost"] - want) < 1e-9,
              "seeded instance %d" % trials)
        check(abs(costof(parts, got["stock"], caps)
                  - got["cost"]) < 1e-9,
              "seeded instance %d plan valid" % trials)
        trials += 1
    check(trials == 40, "40 seeded instances checked")
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    good = [[2, 100, 10, 10, 5], [1, 300, 20, 10, 5]]
    good_caps = [60, 60]
    bad = [
        ("no parts", [], good_caps),
        ("over part-count cap", good * 7, good_caps),
        ("part row width", [[2, 100, 10, 10]] * 2,
         good_caps),
        ("nonfinite part",
         [[float("inf"), 100, 10, 10, 5]] + good[1:],
         good_caps),
        ("negative lambda",
         [[-1, 100, 10, 10, 5]] + good[1:], good_caps),
        ("negative cost",
         [[2, -100, 10, 10, 5]] + good[1:], good_caps),
        ("zero weight",
         [[2, 100, 0, 10, 5]] + good[1:], good_caps),
        ("fractional weight",
         [[2, 100, 10.5, 10, 5]] + good[1:], good_caps),
        ("zero volume",
         [[2, 100, 10, 0, 5]] + good[1:], good_caps),
        ("fractional volume",
         [[2, 100, 10, 10.5, 5]] + good[1:], good_caps),
        ("negative cap",
         [[2, 100, 10, 10, -1]] + good[1:], good_caps),
        ("fractional cap",
         [[2, 100, 10, 10, 2.5]] + good[1:], good_caps),
        ("over units cap",
         [[2, 100, 10, 10, 31]] + good[1:], good_caps),
        ("caps width", good, [60]),
        ("nonfinite caps", good, [60, float("nan")]),
        ("fractional weight limit", good, [60.5, 60]),
        ("negative volume limit", good, [60, -1]),
        ("over weight limit cap", good, [501, 60]),
        ("over volume limit cap", good, [60, 501]),
    ]
    for label, parts, caps in bad:
        try:
            mod.solve_repairkit(parts, caps)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_repairkit(good, good_caps)
    check(r["stock"] == [2, 2]
          and abs(r["cost"] - 85.2256) < 1e-3
          and r["wused"] == 60 and r["vused"] == 40,
          "help example stock 2/2")
    r = mod.solve_repairkit(good, [0, 0])
    check(r["stock"] == [0, 0]
          and abs(r["cost"] - 500.0) < 1e-9,
          "zero limits stock nothing")
    r = mod.solve_repairkit(
        [[2, 0, 10, 10, 5], [1, 300, 20, 10, 5]],
        good_caps)
    check(r["stock"] == [0, 3],
          "zero-cost part stocks nothing")
    r = mod.solve_repairkit(good, [500, 500])
    check(r["stock"] == [5, 5],
          "limits beyond caps stock to cap")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    parts_m = "; ".join(
        "%g %g %d %d %d" % tuple(row) for row in PARTS)
    code = ("parts = [%s]; "
            "caps = [260 210]; "
            "[stock, cost, wused, vused] = "
            "repairkit(parts, caps); "
            "fprintf('COST %%.2f W %%d V %%d\\n', cost, "
            "wused, vused); "
            "fprintf('STOCK %%s\\n', "
            "sprintf('%%d ', stock.'));" % parts_m)
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("COST 7546.38 W 260 V 206" in lines,
          "builtin prints 7546.38 / 260 / 206")
    check("STOCK 3 2 1 0 1 0 1 2 0 2 " in lines,
          "builtin stock vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[stock, cost] = repairkit("
               "[2 100 10 10 5; 1 300 20 10 5], "
               "[60 60]); "
               "fprintf('EX %.2f %s\\n', cost, "
               "sprintf('%d ', stock.'));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 85.23 2 2 " in out.stdout.splitlines(),
          "help example cost 85.23 stock 2 2")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[a, b] = repairkit("
               "[2 100 0 10 5], [60 60]);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "repairkit" in (out.stdout + out.stderr),
          "zero weight is a named error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "repairkit1173.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM parts 10 caps 260 210",
            "OPT cost 7546.38 wused 260 vused 206 "
            "stock 3 2 1 0 1 0 1 2 0 2 ",
            "EMPTY cost 18986.00",
            "HEUR marginal cost 8873.92 stock "
            "1 1 2 0 2 0 0 1 0 1 ",
            "HEUR perkg cost 8211.20 stock "
            "2 3 1 2 1 1 2 1 0 1 ",
            "HEUR combined cost 7679.63 stock "
            "3 1 1 2 1 1 2 2 0 1 ",
            "SCEN weight200 cost 9036.21 stock "
            "2 2 1 1 1 0 2 1 0 1 ",
            "SCEN volume150 cost 9293.54 stock "
            "2 0 1 0 1 0 1 2 0 1 ",
            "SCEN both20 cost 6280.17 stock "
            "3 1 2 1 1 1 2 2 0 2 ",
            "SCEN motorsurge cost 9270.04 stock "
            "3 2 1 1 2 0 0 1 0 1 ",
            "SCEN compcost cost 8103.96 stock "
            "2 1 2 2 1 0 2 2 0 1 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1173(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1173 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1173 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
