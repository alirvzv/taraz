#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: exact vaccine dose
allocation (step 1168, ext/misc/ext_ie1168.py,
builtin vaccalloc).

The witness is independent of the solver's DP: the
course optimum and the five scenario optima are
re-derived by an incremental-binary MILP (SciPy/
HiGHS: one binary per batch above the floor,
marginal-benefit coefficients from the model
definition, precedence between consecutive batches
of a region, one supply constraint), and the solver
is checked against exhaustive enumeration over
allocation vectors on seeded small instances,
feasible and infeasible alike.  The three planner
rules (proportional to population by largest
deficit, equal batches smallest-first, greedy
marginal) are reimplemented from their stated
definitions and every printed allocation is
re-priced from the model definition.  This guard
additionally drives the builtin and its help example
end to end through mr.py and checks the named-error
cases.  Headline: optimum 8389.12 expected severe
cases averted against 7231.89 proportional to
population (13.8% below) and 8123.99 equal batches
(3.2% below), while greedy marginal lands exactly
on the optimum, as it must for a separable concave
benefit under one supply constraint; raising every
floor to 10% of population costs 80.90 (1.0%).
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
REGIONS = [[420, 7.0, 20, 260], [260, 10.0, 15, 180],
           [180, 14.0, 10, 120], [520, 4.5, 25, 300],
           [95, 17.0, 6, 70], [340, 6.0, 18, 220],
           [140, 12.0, 8, 100], [610, 3.5, 30, 340]]
PARAMS = [600, 1, 2.2]
OPT_ALLOC = [113, 112, 105, 36, 64, 68, 72, 30]
OPT_BENEFIT = 8389.117593896322
SCENARIOS = [
    ("supply450", REGIONS, [450, 1, 2.2],
     [72, 87, 88, 25, 55, 35, 58, 30], 6973.90),
    ("supply750", REGIONS, [750, 1, 2.2],
     [146, 132, 119, 76, 70, 94, 83, 30], 9563.96),
    ("floor10",
     [[r[0], r[1], max(r[2], round(0.1 * r[0])), r[3]]
      for r in REGIONS], PARAMS,
     [99, 104, 99, 52, 61, 57, 67, 61], 8308.22),
    ("cap5",
     [r[:] if i != 4 else [95, 17.0, 6, 40]
      for i, r in enumerate(REGIONS)], PARAMS,
     [119, 116, 107, 42, 40, 72, 74, 30], 8317.86),
    ("nofloor",
     [[r[0], r[1], 0, r[3]] for r in REGIONS], PARAMS,
     [120, 116, 108, 44, 65, 73, 74, 0], 8421.28),
]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1168.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1168", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def benefit(regions, alloc, params):
    """Expected severe cases averted from the model
    definition, checking floors, caps and supply."""
    supply, batch, eff = params
    assert sum(alloc) <= supply, alloc
    total = 0.0
    for row, x in zip(regions, alloc):
        pop, risk, floor, cap = row
        assert floor <= x <= cap, (row, x)
        total += pop * risk * (1.0 - math.exp(
            -eff * x * batch / pop))
    return total


def milp_optimum(regions, params):
    """Incremental-binary MILP via SciPy/HiGHS: one
    binary per batch above the floor, coefficient the
    marginal benefit of that batch, precedence
    y(i,k) <= y(i,k-1), batches above floors bounded
    by the remaining supply."""
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)
    supply, batch, eff = params

    def ben(row, x):
        return row[0] * row[1] * (1.0 - math.exp(
            -eff * x * batch / row[0]))

    variables = []
    for i, row in enumerate(regions):
        for k in range(int(row[2]) + 1, int(row[3]) + 1):
            variables.append(
                (i, k, ben(row, k) - ben(row, k - 1)))
    n = len(variables)
    pos = {(i, k): j for j, (i, k, _m)
           in enumerate(variables)}
    rows = [np.ones(n)]
    lb = [-np.inf]
    ub = [supply - sum(row[2] for row in regions)]
    for j, (i, k, _m) in enumerate(variables):
        if k > regions[i][2] + 1:
            row = np.zeros(n)
            row[j] = 1.0
            row[pos[(i, k - 1)]] = -1.0
            rows.append(row)
            lb.append(-np.inf)
            ub.append(0.0)
    res = milp(-np.array([m for _i, _k, m in variables]),
               integrality=np.ones(n),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(
                   np.array(rows), np.array(lb),
                   np.array(ub)))
    assert res.success, res.message
    base = sum(ben(row, int(row[2])) for row in regions)
    return base - float(res.fun)


def exhaustive(regions, params):
    """Best benefit over every allocation vector in
    the floor..cap box within supply, or None when
    the floors exceed the supply.  No memoisation, no
    shared code path."""
    supply = params[0]
    if sum(row[2] for row in regions) > supply:
        return None
    best = None
    ranges = [range(int(row[2]), int(row[3]) + 1)
              for row in regions]
    for alloc in itertools.product(*ranges):
        if sum(alloc) > supply:
            continue
        total = benefit(regions, list(alloc), params)
        if best is None or total > best:
            best = total
    return best


def rule(regions, params, mode):
    """Planner rules from their stated definitions,
    one batch at a time from the floors, caps
    respected, ties to the lowest region number:
    mode 1 proportional to population (largest deficit
    to floor + remaining * pop / total pop), mode 2
    equal batches (smallest current allocation first),
    mode 3 greedy marginal (highest marginal benefit
    of the next batch).  Returns (benefit, alloc)."""
    supply = int(params[0])
    alloc = [int(row[2]) for row in regions]
    total_pop = sum(row[0] for row in regions)
    target = [alloc[i] + (supply - sum(alloc))
              * regions[i][0] / total_pop
              for i in range(len(regions))]
    while sum(alloc) < supply:
        best = None
        best_key = None
        for i, row in enumerate(regions):
            if alloc[i] >= row[3]:
                continue
            if mode == 1:
                key = target[i] - alloc[i]
            elif mode == 2:
                key = -alloc[i]
            else:
                up = list(alloc)
                up[i] += 1
                key = (benefit(regions, up, params)
                       - benefit(regions, alloc, params))
            if best_key is None or key > best_key:
                best, best_key = i, key
        if best is None:
            break
        alloc[best] += 1
    return benefit(regions, alloc, params), alloc


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_vaccalloc(REGIONS, PARAMS)
    check(r["alloc"] == OPT_ALLOC, "optimum allocation")
    check(abs(r["benefit"] - OPT_BENEFIT) < 1e-9,
          "optimum benefit 8389.12")
    check(r["used"] == 600 and r["regions"] == 8,
          "600 batches over 8 regions")
    check(abs(benefit(REGIONS, r["alloc"], PARAMS)
              - r["benefit"]) < 1e-9,
          "optimum re-priced from definition")
    check(abs(milp_optimum(REGIONS, PARAMS)
              - r["benefit"]) < 1e-6,
          "MILP witness agrees on course optimum")
    # Marginal equalisation at the optimum: last-batch
    # marginals of unfloored, uncapped regions within
    # 0.1 of each other near 8.5; floored region 8
    # below at 6.92.
    def raw(row, x):
        return row[0] * row[1] * (1.0 - math.exp(
            -PARAMS[2] * x * PARAMS[1] / row[0]))

    last = [raw(row, x) - raw(row, x - 1)
            for row, x in zip(REGIONS, r["alloc"])]
    interior = [last[i] for i in range(8)
                if REGIONS[i][2] < r["alloc"][i]
                < REGIONS[i][3]]
    check(len(interior) == 7
          and max(interior) - min(interior) < 0.1
          and abs(sum(interior) / len(interior) - 8.5)
          < 0.1,
          "interior marginals equalised near 8.5")
    check(r["alloc"][7] == REGIONS[7][2]
          and abs(last[7] - 6.92) < 0.01
          and last[7] < min(interior),
          "floored region 8 marginal 6.92 below band")
    # Planner rules from their stated definitions.
    for name, mode, want_alloc, want_ben, pct in (
            ("prop", 1, [97, 62, 43, 120, 23, 80, 34, 141],
             7231.89, 13.8),
            ("equal", 2, [76, 76, 76, 76, 70, 76, 75, 75],
             8123.99, 3.2)):
        got_ben, got_alloc = rule(REGIONS, PARAMS, mode)
        check(got_alloc == want_alloc, "%s allocation"
              % name)
        check(abs(got_ben - want_ben) < 0.01,
              "%s benefit" % name)
        check(abs((r["benefit"] - got_ben)
                  / r["benefit"] * 100 - pct) < 0.05,
              "%s %.1f%% below optimum" % (name, pct))
    got_ben, got_alloc = rule(REGIONS, PARAMS, 3)
    check(got_alloc == OPT_ALLOC
          and abs(got_ben - r["benefit"]) < 1e-9,
          "greedy marginal is exact here")
    # Scenarios: MILP witness, solver agreement, and
    # the priced equity / cap / floor statements.
    scen_ben = {}
    for name, regions, params, want_alloc, want_ben \
            in SCENARIOS:
        rs = mod.solve_vaccalloc(regions, params)
        scen_ben[name] = rs["benefit"]
        check(rs["alloc"] == want_alloc,
              "scenario %s allocation" % name)
        check(abs(rs["benefit"] - want_ben) < 0.01,
              "scenario %s benefit" % name)
        check(abs(milp_optimum(regions, params)
                  - rs["benefit"]) < 1e-6,
              "scenario %s MILP agrees" % name)
        check(abs(benefit(regions, rs["alloc"], params)
                  - rs["benefit"]) < 1e-9,
              "scenario %s re-priced" % name)
    check(abs((r["benefit"] - scen_ben["floor10"])
              - 80.90) < 0.01,
          "equity floor 10% costs 80.90")
    check(abs((r["benefit"] - scen_ben["cap5"])
              - 71.26) < 0.01,
          "region 5 cap 40 costs 71.26")
    check(abs((scen_ben["nofloor"] - r["benefit"])
              - 32.17) < 0.01,
          "removing floors gains only 32.17")
    # Solver against exhaustive enumeration on seeded
    # small instances; every fifth has floors pushed
    # past the supply (infeasible by construction).
    rng = random.Random(1168)
    trials = 0
    infeasible = 0
    while trials < 40:
        n = rng.randint(2, 4)
        regions = []
        for _i in range(n):
            floor = rng.randint(0, 3)
            regions.append([
                rng.choice([50, 80, 120, 200]),
                rng.choice([0.0, 3.5, 7.0, 12.0]),
                floor,
                floor + rng.randint(0, 6)])
        params = [sum(row[2] for row in regions)
                  + rng.randint(0, 10),
                  rng.choice([0.5, 1.0, 2.0]),
                  rng.choice([0.8, 1.5, 2.2])]
        if trials % 5 == 4:
            regions[0][2] = params[0] + 1
            regions[0][3] = max(regions[0][3],
                                regions[0][2])
        want = exhaustive(regions, params)
        if want is None:
            infeasible += 1
            try:
                mod.solve_vaccalloc(regions, params)
                check(False,
                      "seeded instance %d infeasible"
                      % trials)
            except ValueError:
                check(True,
                      "seeded instance %d infeasible"
                      % trials)
        else:
            got = mod.solve_vaccalloc(regions, params)
            check(abs(got["benefit"] - want) < 1e-9,
                  "seeded instance %d" % trials)
            check(abs(benefit(regions, got["alloc"],
                              params)
                      - got["benefit"]) < 1e-9,
                  "seeded instance %d plan valid"
                  % trials)
        trials += 1
    check(trials == 40, "40 seeded instances checked")
    check(infeasible == 8,
          "seeded set includes 8 infeasible instances")
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    good = [[100, 10.0, 0, 50], [100, 5.0, 0, 50]]
    good_params = [50, 1, 2.0]
    bad = [
        ("no regions", [], good_params),
        ("over region cap", good * 7, good_params),
        ("region row width", [[100, 10.0, 0]] * 2,
         good_params),
        ("nonfinite region",
         [[100, float("inf"), 0, 50]] + good[1:],
         good_params),
        ("zero pop", [[0, 10.0, 0, 50]] + good[1:],
         good_params),
        ("negative pop", [[-100, 10.0, 0, 50]] + good[1:],
         good_params),
        ("negative risk", [[100, -1.0, 0, 50]] + good[1:],
         good_params),
        ("fractional floor",
         [[100, 10.0, 0.5, 50]] + good[1:], good_params),
        ("negative floor",
         [[100, 10.0, -1, 50]] + good[1:], good_params),
        ("fractional cap",
         [[100, 10.0, 0, 50.5]] + good[1:], good_params),
        ("cap below floor",
         [[100, 10.0, 10, 5]] + good[1:], good_params),
        ("params width", good, good_params[:2]),
        ("nonfinite params", good, [50, 1, float("nan")]),
        ("fractional supply", good, [50.5, 1, 2.0]),
        ("negative supply", good, [-1, 1, 2.0]),
        ("over supply cap", good, [1001, 1, 2.0]),
        ("zero batch", good, [50, 0, 2.0]),
        ("negative batch", good, [50, -1, 2.0]),
        ("zero eff", good, [50, 1, 0]),
        ("negative eff", good, [50, 1, -2.0]),
        ("floors exceed supply",
         [[100, 10.0, 40, 50], [100, 5.0, 20, 50]],
         good_params),
    ]
    for label, regions, params in bad:
        try:
            mod.solve_vaccalloc(regions, params)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_vaccalloc(good, good_params)
    check(r["alloc"] == [42, 8]
          and abs(r["benefit"] - 642.2176) < 1e-3
          and r["used"] == 50,
          "help example allocation 42/8")
    r = mod.solve_vaccalloc(good, [0, 1, 2.0])
    check(r["alloc"] == [0, 0] and r["benefit"] == 0.0
          and r["used"] == 0,
          "zero supply allocates nothing")
    r = mod.solve_vaccalloc(
        [[100, 0.0, 0, 50], [100, 5.0, 0, 50]],
        good_params)
    check(r["alloc"] == [0, 50],
          "zero-risk region gets nothing")
    r = mod.solve_vaccalloc(good, [200, 1, 2.0])
    check(r["alloc"] == [50, 50] and r["used"] == 100,
          "supply beyond caps stays unused")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    regions_m = "; ".join(
        "%g %g %d %d" % tuple(row) for row in REGIONS)
    code = ("regions = [%s]; "
            "params = [600 1 2.2]; "
            "[alloc, benefit, used] = "
            "vaccalloc(regions, params); "
            "fprintf('BEN %%.2f USED %%d\\n', benefit, "
            "used); "
            "fprintf('ALLOC %%s\\n', "
            "sprintf('%%d ', alloc.'));" % regions_m)
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("BEN 8389.12 USED 600" in lines,
          "builtin prints 8389.12 / 600 used")
    check("ALLOC 113 112 105 36 64 68 72 30 " in lines,
          "builtin allocation vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[alloc, benefit] = vaccalloc("
               "[100 10 0 50; 100 5 0 50], [50 1 2]); "
               "fprintf('EX %.2f %s\\n', benefit, "
               "sprintf('%d ', alloc.'));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 642.22 42 8 " in out.stdout.splitlines(),
          "help example benefit 642.22 alloc 42 8")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[a, b] = vaccalloc("
               "[100 10 40 50; 100 5 20 50], "
               "[50 1 2]);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "vaccalloc" in (out.stdout + out.stderr),
          "floors over supply is a named error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "vaccalloc1168.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM regions 8 supply 600",
            "OPT benefit 8389.12 used 600 alloc "
            "113 112 105 36 64 68 72 30 ",
            "OPT coverage 26.9 43.1 58.3 6.9 67.4 "
            "20.0 51.4 4.9 ",
            "HEUR prop benefit 7231.89 alloc "
            "97 62 43 120 23 80 34 141 ",
            "HEUR equal benefit 8123.99 alloc "
            "76 76 76 76 70 76 75 75 ",
            "HEUR greedy benefit 8389.12 alloc "
            "113 112 105 36 64 68 72 30 ",
            "SCEN supply450 benefit 6973.90 alloc "
            "72 87 88 25 55 35 58 30 ",
            "SCEN supply750 benefit 9563.96 alloc "
            "146 132 119 76 70 94 83 30 ",
            "SCEN floor10 benefit 8308.22 alloc "
            "99 104 99 52 61 57 67 61 ",
            "SCEN cap5 benefit 8317.86 alloc "
            "119 116 107 42 40 72 74 30 ",
            "SCEN nofloor benefit 8421.28 alloc "
            "120 116 108 44 65 73 74 0 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1168(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1168 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1168 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
