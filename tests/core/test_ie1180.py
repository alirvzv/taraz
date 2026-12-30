#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: exact empty
container repositioning (step 1180,
ext/misc/ext_ie1180.py, builtin emptyrepo,
sample samples/ie-course/emptyrepo1180.m).

The witness lives in
samples/ie-course/emptyrepo1180_witness.py and
shares no code with the solver's min-cost-flow
algorithm: the course optimum and the five
scenario optima are re-derived by a mixed-integer
program (SciPy/HiGHS: integer lease, carry, move,
dispose and terminal variables under one balance
equation per port-week), the solver is checked
against the same MILP on 40 seeded small
instances, the two planner rules are
reimplemented from their stated definitions and
every printed plan is re-priced from the model
definition.  This guard runs that witness, then
drives the builtin and its help example end to
end through mr.py and checks the named-error
cases.  Headline: optimum 13625 with 23 leased
and 64 boxes sailed empty, against 14640 for
next-week greedy (7.4% above, same 23 leases --
it sails 16 boxes on the 260 lane where the
optimum prepositioned on the capped cheap lane
and sails 5) and 23050 for never repositioning
(69.2% above).
"""
import importlib.util
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
SUPPLY = [[50, 10, 0, 0, 0], [0, 0, 0, 30, 0],
          [0, 0, 0, 0, 0], [12, 0, 12, 0, 0]]
DEMAND = [[6, 6, 6, 6, 6], [4, 4, 4, 4, 10],
          [2, 3, 5, 8, 38], [5, 5, 5, 5, 5]]
LANE_COST = [[0, 70, 40, 50], [80, 0, 260, 100],
             [90, 110, 0, 70], [60, 110, 90, 0]]
LANE_CAP = [[0, 8, 5, 8], [8, 0, 20, 8],
            [8, 8, 0, 8], [8, 8, 3, 0]]
PARAMS = [300, 15, 20, 60]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1180.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1180", path)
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
        [sys.executable, os.path.join(
            ROOT, "samples", "ie-course",
            "emptyrepo1180_witness.py")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "witness script runs")
    lines = out.stdout.splitlines()
    check("PASS 112/112" in lines,
          "witness PASS 112/112")
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    good_s = [[10, 0], [0, 0]]
    good_d = [[2, 2], [0, 6]]
    good_c = [[0, 40], [90, 0]]
    good_cap = [[0, 5], [5, 0]]
    good_p = [300, 15, 20, 60]
    bad = [
        ("empty supply", [], good_d, good_c,
         good_cap, good_p),
        ("demand shape", good_s, [[2, 2]], good_c,
         good_cap, good_p),
        ("over port cap", [[0]] * 9, [[0]] * 9,
         [[0] * 9 for _ in range(9)],
         [[0] * 9 for _ in range(9)], good_p),
        ("over week cap", [[0] * 9], [[0] * 9],
         [[0]], [[0]], good_p),
        ("cost shape", good_s, good_d, [[0]],
         good_cap, good_p),
        ("cap shape", good_s, good_d, good_c,
         [[0, 5]], good_p),
        ("fractional supply", [[10.5, 0], [0, 0]],
         good_d, good_c, good_cap, good_p),
        ("negative demand", good_s,
         [[2, 2], [0, -6]], good_c, good_cap,
         good_p),
        ("over box cap", [[600, 0], [0, 0]],
         [[0, 401], [0, 0]], good_c, good_cap,
         good_p),
        ("negative lane cost", good_s, good_d,
         [[0, -40], [90, 0]], good_cap, good_p),
        ("fractional lane cap", good_s, good_d,
         good_c, [[0, 2.5], [5, 0]], good_p),
        ("params width", good_s, good_d, good_c,
         good_cap, [300, 15, 20]),
        ("negative lease", good_s, good_d, good_c,
         good_cap, [-300, 15, 20, 60]),
        ("nonfinite hold", good_s, good_d, good_c,
         good_cap, [300, float("inf"), 20, 60]),
        ("salvage above lease", good_s, good_d,
         good_c, good_cap, [100, 15, 200, 60]),
    ]
    for label, s, d, c, cap, p in bad:
        try:
            mod.solve_emptyrepo(s, d, c, cap, p)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_emptyrepo(good_s, good_d, good_c,
                            good_cap, good_p)
    check(r["cost"] == 525.0 and r["leased"] == 1
          and r["moved"] == 5 and r["leftover"] == 1,
          "help example cost 525 leased 1 moved 5")
    r = mod.solve_emptyrepo([[0, 0], [0, 0]],
                            [[0, 0], [0, 0]],
                            good_c, good_cap, good_p)
    check(r["cost"] == 0.0 and r["leased"] == 0
          and r["moved"] == 0,
          "empty network costs nothing")
    r = mod.solve_emptyrepo([[0, 0], [0, 0]],
                            [[3, 0], [0, 4]],
                            good_c, good_cap, good_p)
    check(r["cost"] == 2100.0 and r["leased"] == 7,
          "no supply leases every demand")
    r = mod.solve_emptyrepo([[20, 0], [0, 0]],
                            [[0, 0], [0, 0]],
                            good_c, good_cap,
                            [300, 15, 0, 5])
    check(r["disposed"] == 20
          and r["cost"] == 100.0,
          "cheap dispose beats holding surplus")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    def mat(rows):
        return "[" + "; ".join(
            " ".join("%g" % x for x in row)
            for row in rows) + "]"

    code = ("[cost, leased, moved, leftover, lease, "
            "moves] = emptyrepo(%s, %s, %s, %s, "
            "[300 15 20 60]); "
            "fprintf('COST %%.0f LEASED %%d MOVED %%d "
            "LEFT %%d\\n', cost, leased, moved, "
            "leftover); "
            "fprintf('AC %%d BC %%d DC %%d\\n', "
            "moves(1, 3), moves(2, 3), moves(4, 3));"
            % (mat(SUPPLY), mat(DEMAND), mat(LANE_COST),
               mat(LANE_CAP)))
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("COST 13625 LEASED 23 MOVED 64 LEFT 0"
          in lines,
          "builtin prints 13625 / 23 / 64 / 0")
    check("AC 20 BC 5 DC 12" in lines,
          "builtin lane totals AC 20 BC 5 DC 12")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[cost, leased] = emptyrepo("
               "[10 0; 0 0], [2 2; 0 6], "
               "[0 40; 90 0], [0 5; 5 0], "
               "[300 15 20 60]); "
               "fprintf('EX %.0f %d\\n', cost, "
               "leased);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 525 1" in out.stdout.splitlines(),
          "help example cost 525 leased 1")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[a, b] = emptyrepo([10 0; 0 0], "
               "[2 2; 0 6], [0 40; 90 0], "
               "[0 5; 5 0], [100 15 200 60]);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "emptyrepo" in (out.stdout + out.stderr),
          "salvage above lease is a named error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "emptyrepo1180.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM ports 4 weeks 5 supply 114 "
            "demand 137",
            "OPT cost 13625 leased 23 moved 64 "
            "leftover 0",
            "MOVES 1 0 8 20 8 ",
            "MOVES 2 6 0 5 5 ",
            "MOVES 4 0 0 12 0 ",
            "LEASE 3 2 0 0 0 17 ",
            "HEUR nomove cost 23050 leased 69 "
            "moved 0 leftover 46",
            "HEUR greedy cost 14640 leased 23 "
            "moved 49 leftover 0",
            "SCEN lease180 cost 10350 leased 34 "
            "moved 41 leftover 11",
            "SCEN capAC3 cost 14895 leased 23 "
            "moved 58 leftover 0",
            "SCEN surge48 cost 16625 leased 33 "
            "moved 64 leftover 0",
            "SCEN hold50 cost 17370 leased 23 "
            "moved 64 leftover 0",
            "SCEN laneBC120 cost 12230 leased 23 "
            "moved 47 leftover 0"):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1180(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1180 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1180 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
