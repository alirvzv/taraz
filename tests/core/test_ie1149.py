#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: discrete berth
allocation (step 1149, ext/misc/ext_ie1149.py, builtin
berthalloc).

The witness is independent of the solver's subset DP:
the course optimum and the four scenario optima are
re-derived by a time-indexed MILP (SciPy/HiGHS:
binary vessel-berth-start-hour variables, one
vessel per berth-hour), and the solver is
checked against exhaustive assignment-and-permutation
enumeration on 40 seeded small instances.  The two
dispatch rules (FCFS and WSPT priority, each onto the
earliest-finishing berth) are reimplemented from their
stated definitions and every printed schedule is
re-priced from the model definition.  This guard
additionally drives the builtin and its help example
end to end through mr.py and checks the named-error
cases.  Headline: optimum 449 against 503 FCFS
(+12.0%) and 497 WSPT (+10.7%) -- a berth plan is a
reservation decision, not a dispatch decision.
"""
import importlib.util
import itertools
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
VESSELS = [[0, 4], [0, 2], [1, 9], [2, 3],
           [3, 12], [4, 2], [6, 6], [8, 3]]
HANDLING = [[6, 9, 14], [4, 6, 9], [8, 11, 20],
            [5, 7, 10], [7, 10, 18], [3, 5, 7],
            [6, 8, 13], [4, 6, 8]]
SCENARIOS = [
    ("twoberth", VESSELS, [row[:2] for row in HANDLING]),
    ("equalw", [[a, 1] for a, _w in VESSELS], HANDLING),
    ("heavy5",
     VESSELS[:4] + [[3, 24]] + VESSELS[5:], HANDLING),
    ("craneupgrade", VESSELS,
     [[row[0] - 2] + row[1:] for row in HANDLING]),
]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1149.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1149", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def price(vessels, handling, seqs):
    """Re-price per-berth sequences (0-based vessels)
    from the model definition.  Returns (cost, start,
    finish)."""
    n = len(vessels)
    start = [0.0] * n
    finish = [0.0] * n
    total = 0.0
    for j, seq in enumerate(seqs):
        t = 0.0
        for i in seq:
            start[i] = max(t, vessels[i][0])
            finish[i] = start[i] + handling[i][j]
            total += vessels[i][1] * (finish[i]
                                      - vessels[i][0])
            t = finish[i]
    return total, start, finish


def exhaustive(vessels, handling):
    """Best cost over every assignment of vessels to
    berths and every sequence within each berth."""
    n = len(vessels)
    m = len(handling[0])
    best = float("inf")
    for assign in itertools.product(range(m), repeat=n):
        groups = [[i for i in range(n) if assign[i] == j]
                  for j in range(m)]
        for perms in itertools.product(
                *[itertools.permutations(g)
                  for g in groups]):
            cost, _s, _f = price(vessels, handling,
                                 [list(p) for p in perms])
            if cost < best:
                best = cost
    return best


def milp_optimum(vessels, handling):
    """Time-indexed MILP via SciPy/HiGHS: binary
    x[i, j, t] starts vessel i on berth j at hour t;
    each vessel starts once and each berth-hour holds
    at most one vessel.  Course and scenario data are
    integer, which this formulation requires; the
    horizon (latest arrival plus every vessel on its
    slowest berth in turn) bounds any optimal start."""
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)
    n = len(vessels)
    m = len(handling[0])
    for a, _w in vessels:
        assert a == int(a)
    for row in handling:
        for v in row:
            assert v == int(v)
    horizon = int(max(a for a, _w in vessels)
                  + sum(max(row) for row in handling))
    index = {}
    c = []
    for i in range(n):
        for j in range(m):
            for t in range(int(vessels[i][0]),
                           horizon - int(handling[i][j])
                           + 1):
                index[i, j, t] = len(c)
                c.append(vessels[i][1]
                         * (t + handling[i][j]
                            - vessels[i][0]))
    nv = len(c)
    rows, lo, hi = [], [], []
    for i in range(n):
        r = np.zeros(nv)
        for (ii, _j, _t), k in index.items():
            if ii == i:
                r[k] = 1.0
        rows.append(r)
        lo.append(1.0)
        hi.append(1.0)
    for j in range(m):
        for slot in range(horizon):
            r = np.zeros(nv)
            for (i, jj, t), k in index.items():
                if jj == j and t <= slot \
                        < t + handling[i][j]:
                    r[k] = 1.0
            rows.append(r)
            lo.append(-np.inf)
            hi.append(1.0)
    res = milp(np.array(c), integrality=np.ones(nv),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(
                   np.array(rows), lo, hi))
    assert res.success, res.message
    return float(res.fun)


def dispatch(vessels, handling, order):
    """Commit vessels in order, each to the berth that
    finishes it earliest; ties to the lower berth."""
    m = len(handling[0])
    free = [0.0] * m
    assign = [0] * len(vessels)
    total = 0.0
    for i in order:
        j = min(range(m),
                key=lambda j: (max(free[j], vessels[i][0])
                               + handling[i][j], j))
        finish = max(free[j], vessels[i][0]) \
            + handling[i][j]
        free[j] = finish
        assign[i] = j + 1
        total += vessels[i][1] * (finish - vessels[i][0])
    return total, assign


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_berthalloc(VESSELS, HANDLING)
    check(r["assign"] == [3, 1, 2, 1, 1, 3, 1, 2],
          "optimum sends vessel 1 to the slow berth")
    check(abs(r["cost"] - 449.0) < 1e-9,
          "optimum cost 449")
    check(r["seq"] == [[2, 5, 7, 4], [3, 8], [1, 6]],
          "optimum berth sequences")
    seqs = [[i - 1 for i in seq] for seq in r["seq"]]
    cost, start, finish = price(VESSELS, HANDLING, seqs)
    check(abs(cost - r["cost"]) < 1e-9
          and start == r["start"]
          and finish == r["finish"],
          "optimum re-priced from definition")
    check(r["makespan"] == 22.0, "makespan 22")
    check(abs(milp_optimum(VESSELS, HANDLING)
              - r["cost"]) < 1e-6,
          "MILP witness agrees on course optimum")
    # Dispatch rules from their stated definitions.
    fcfs_order = sorted(range(len(VESSELS)),
                        key=lambda i: (VESSELS[i][0], i))
    wspt_order = sorted(
        range(len(VESSELS)),
        key=lambda i: (-VESSELS[i][1] / min(HANDLING[i]),
                       i))
    for name, order, want_cost, want_assign, pct in (
            ("fcfs", fcfs_order, 503.0,
             [1, 2, 1, 3, 2, 1, 1, 3], 12.0),
            ("wspt", wspt_order, 497.0,
             [2, 3, 2, 1, 1, 1, 1, 3], 10.7)):
        got_cost, got_assign = dispatch(
            VESSELS, HANDLING, order)
        check(got_assign == want_assign,
              "%s assignment" % name)
        check(abs(got_cost - want_cost) < 1e-9,
              "%s cost" % name)
        check(abs((got_cost - r["cost"]) / r["cost"]
                  * 100 - pct) < 0.05,
              "%s %.1f%% above optimum" % (name, pct))
    # Scenarios: MILP witness, solver agreement.
    for name, vessels, handling in SCENARIOS:
        rs = mod.solve_berthalloc(vessels, handling)
        check(abs(milp_optimum(vessels, handling)
                  - rs["cost"]) < 1e-6,
              "scenario %s MILP agrees" % name)
        sseqs = [[i - 1 for i in seq] for seq in rs["seq"]]
        check(abs(price(vessels, handling, sseqs)[0]
                  - rs["cost"]) < 1e-9,
              "scenario %s re-priced" % name)
    # Solver against exhaustive enumeration on seeded
    # small instances.
    rng = random.Random(1149)
    for trial in range(40):
        n = rng.randint(1, 6)
        m = rng.randint(1, 3)
        vessels = [[rng.randint(0, 6),
                    rng.choice([1, 2, 5, 9])]
                   for _ in range(n)]
        handling = [[rng.randint(1, 9) for _ in range(m)]
                    for _ in range(n)]
        want = exhaustive(vessels, handling)
        got = mod.solve_berthalloc(vessels, handling)
        check(abs(got["cost"] - want) < 1e-9,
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
        ("no vessels", [], []),
        ("vessel row width", [[0]], [[5]]),
        ("negative arrival", [[-1, 2]], [[5]]),
        ("zero weight", [[0, 0]], [[5]]),
        ("nonfinite vessel",
         [[float("inf"), 2]], [[5]]),
        ("handling rows mismatch",
         [[0, 2], [1, 3]], [[5]]),
        ("no berths", [[0, 2]], [[]]),
        ("ragged handling",
         [[0, 2], [1, 3]], [[5, 6], [7]]),
        ("zero handling", [[0, 2]], [[0]]),
        ("negative handling", [[0, 2]], [[-3]]),
        ("nonfinite handling",
         [[0, 2]], [[float("nan")]]),
        ("over vessel cap",
         [[0, 1]] * 13, [[5]] * 13),
        ("over berth cap",
         [[0, 1]], [[5, 6, 7, 8, 9, 10]]),
    ]
    for label, vessels, handling in bad:
        try:
            mod.solve_berthalloc(vessels, handling)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_berthalloc([[2, 3]], [[5, 9]])
    check(r["assign"] == [1] and r["cost"] == 15.0
          and r["start"] == [2.0]
          and r["finish"] == [7.0],
          "single vessel takes the fast berth")
    r = mod.solve_berthalloc([[0, 1], [0, 10]],
                             [[5, 9], [5, 6]])
    check(r["assign"] == [2, 1] and r["cost"] == 59.0,
          "help example reserves the fast berth")
    r = mod.solve_berthalloc([[0, 5], [10, 5]],
                             [[4], [4]])
    check(r["assign"] == [1, 1] and r["cost"] == 40.0
          and r["start"] == [0.0, 10.0],
          "one berth idles for a late arrival")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    code = ("[assign, cost, sched] = berthalloc("
            "[0 4; 0 2; 1 9; 2 3; 3 12; 4 2; 6 6; "
            "8 3], [6 9 14; 4 6 9; 8 11 20; 5 7 10; "
            "7 10 18; 3 5 7; 6 8 13; 4 6 8]); "
            "fprintf('COST %.2f MAKESPAN %.2f\\n', cost, "
            "max(sched(:, 4))); "
            "fprintf('ASSIGN %s\\n', "
            "sprintf('%d ', assign));")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("COST 449.00 MAKESPAN 22.00" in lines,
          "builtin prints 449 / makespan 22")
    check("ASSIGN 3 1 2 1 1 3 1 2 " in lines,
          "builtin assignment vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[assign, cost] = berthalloc("
               "[0 1; 0 10], [5 9; 5 6]); "
               "fprintf('EX %.2f %s\\n', cost, "
               "sprintf('%d ', assign));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 59.00 2 1 " in out.stdout.splitlines(),
          "help example cost 59 assign 2 1")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[a, c] = berthalloc([0 0], [5]);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "berthalloc" in (out.stdout + out.stderr),
          "zero weight is a named builtin error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "berthalloc1149.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM vessels 8 berths 3",
            "OPT cost 449.00 assign 3 1 2 1 1 3 1 2 ",
            "OPT makespan 22.00",
            "HEUR fcfs cost 503.00 assign "
            "1 2 1 3 2 1 1 3 ",
            "HEUR wspt cost 497.00 assign "
            "2 3 2 1 1 1 1 3 ",
            "SCEN twoberth cost 504.00 assign "
            "1 1 2 2 1 1 1 2 ",
            "SCEN equalw cost 81.00 assign "
            "1 2 1 3 2 1 2 1 ",
            "SCEN heavy5 cost 545.00 assign "
            "3 1 2 1 1 3 1 2 ",
            "SCEN craneupgrade cost 337.00 assign "
            "1 1 2 3 1 1 1 1 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1149(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1149 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1149 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
