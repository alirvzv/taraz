#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: shipment consolidation
/ vehicle dispatching (step 1132,
ext/misc/ext_ie1132.py, builtin shipconsol).

The independent witness lives in
fuzz/shipconsol1132_witness.py and is run here as a
subprocess: it re-derives the base and scenario optima
by MILP set partition (scipy/HiGHS), checks the solver
against brute-force partition enumeration on 40 seeded
small instances, reimplements the three dock rules
(FIFO loading, fixed two-hour clock, two-hour max
wait), re-costs every printed assignment and parses
the sample output.  This guard additionally drives the
builtin and its help example end to end through mr.py
and checks the named-error cases.  Headline: optimum
1098 with 5 exactly-full trucks against 1390 FIFO
(+26.6%), 1762 fixed clock (+60.5%) and 1492 max-wait
(+35.9%) -- consolidation is bin packing over time,
not a queue discipline.
"""
import importlib.util
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
ORDERS = [[0.5, 3], [1.5, 4], [2.0, 4], [2.5, 7],
          [4.0, 6], [4.5, 6], [8.0, 4], [9.5, 4],
          [10.5, 3], [11.0, 2], [11.5, 2], [12.0, 5]]
PARAMS = [10, 180, 4]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1132.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1132", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable,
         os.path.join(ROOT, "fuzz",
                      "shipconsol1132_witness.py")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "witness exits clean")
    check("PASS 117/117" in out.stdout.splitlines(),
          "witness PASS 117/117")
    check("FAIL" not in out.stdout,
          "witness reports no failure")
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    bad = [
        ("no orders", [], PARAMS),
        ("row wrong length", [[0.5, 3, 1]], PARAMS),
        ("negative ready", [[-1, 3]], PARAMS),
        ("zero size", [[0.5, 0]], PARAMS),
        ("nonfinite order",
         [[0.5, float("inf")]], PARAMS),
        ("order larger than truck", [[0.5, 11]], PARAMS),
        ("zero capacity", ORDERS, [0, 180, 4]),
        ("negative fixed", ORDERS, [10, -1, 4]),
        ("negative holding", ORDERS, [10, 180, -1]),
        ("params wrong length", ORDERS, [10, 180]),
        ("over order cap",
         [[i * 0.5, 1] for i in range(17)], PARAMS),
    ]
    for label, orders, params in bad:
        try:
            mod.solve_shipconsol(orders, params)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_shipconsol([[3, 10]], PARAMS)
    check(r["cost"] == 180 and r["vehicles"] == 1
          and r["dispatch"] == [3.0],
          "single full order ships at its ready time")
    r = mod.solve_shipconsol([[0, 5], [10, 5]],
                             [10, 180, 0])
    check(r["cost"] == 180 and r["vehicles"] == 1,
          "zero holding waits for the full truck")
    r = mod.solve_shipconsol([[0, 5], [10, 5]],
                             [10, 0, 4])
    check(r["cost"] == 0 and r["vehicles"] == 2,
          "zero fixed cost ships each order at once")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    orders_m = ("[0.5 3; 1.5 4; 2 4; 2.5 7; 4 6; "
                "4.5 6; 8 4; 9.5 4; 10.5 3; 11 2; "
                "11.5 2; 12 5]")
    code = ("[assign, cost, veh, dispatch, info] = "
            "shipconsol(" + orders_m + ", [10 180 4]); "
            "fprintf('COST %.0f VEH %d HOLD %.0f\\n', "
            "cost, veh, info(3)); "
            "fprintf('ASSIGN %s\\n', "
            "sprintf('%d ', assign)); "
            "fprintf('DISPATCH %s\\n', "
            "sprintf('%.1f ', dispatch));")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("COST 1098 VEH 5 HOLD 198" in lines,
          "builtin prints 1098 / 5 / 198")
    check("ASSIGN 1 2 3 1 2 3 4 4 5 4 5 5 " in lines,
          "builtin assignment vector")
    check("DISPATCH 2.5 4.0 4.5 11.0 12.0 " in lines,
          "builtin dispatch vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[assign, cost] = shipconsol("
               "[0 6; 1 4; 2 6], [10 180 4]); "
               "fprintf('EX %.0f %s\\n', cost, "
               "sprintf('%d ', assign));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 376 1 2 2 " in out.stdout.splitlines(),
          "help example cost 376 assign 1 2 2")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[a, c] = shipconsol([0 11], "
               "[10 180 4]);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "shipconsol" in (out.stdout + out.stderr),
          "oversize order is a named builtin error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "shipconsol1132.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "OPT cost 1098 vehicles 5 holding 198",
            "HEUR fifo vehicles 7 cost 1390",
            "HEUR interval vehicles 9 cost 1762",
            "HEUR maxwait vehicles 8 cost 1492",
            "SCEN rush cost 1242 vehicles 6 assign "
            "2 1 1 2 3 4 5 5 6 5 6 6 4 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1132(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1132 witness checks %d/%d"
              % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1132 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1132 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
