#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: exact kidney
exchange cycle packing (step 1187,
ext/misc/ext_ie1187.py, builtin kidneyx, sample
samples/ie-course/kidneyx1187.m).

The witness lives in
samples/ie-course/kidneyx1187_witness.py and
shares no code with the solver's subset DP: the
course optimum and the five scenario optima are
re-derived by a mixed-integer program (SciPy/
HiGHS: one binary variable per directed cycle,
one packing constraint per pair), the solver is
checked against the same MILP on 40 seeded small
instances, the two planner rules are
reimplemented from their stated definitions and
every printed cycle is re-priced from the compat
matrix.  This guard runs that witness, then
drives the builtin and its help example end to
end through mr.py and checks the named-error
cases.  Headline: optimum 122 with all 12
patients transplanted in four 3-cycles, against
63 / 6 for pairwise-only exchange and 93 / 9 for
greedy best-cycle-first, whose opening cycle
(6 11 12) at weight 33 steals one pair from
each of three optimal cycles and strands pairs
3, 5 and 9.
"""
import importlib.util
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
COMPAT = [
    [0, 0, 13, 0, 13, 0, 0, 10, 5, 0, 0, 0],
    [12, 0, 0, 11, 0, 11, 9, 0, 0, 0, 12, 0],
    [8, 0, 0, 0, 0, 11, 0, 0, 0, 8, 0, 6],
    [5, 11, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 12, 11],
    [0, 0, 0, 0, 4, 0, 0, 0, 11, 0, 13, 0],
    [11, 0, 0, 9, 0, 0, 0, 0, 0, 0, 13, 0],
    [0, 0, 6, 0, 7, 0, 0, 0, 0, 12, 0, 10],
    [0, 0, 10, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [9, 0, 0, 0, 0, 7, 4, 0, 0, 0, 10, 0],
    [0, 0, 0, 8, 3, 0, 0, 0, 0, 0, 0, 9],
    [0, 0, 10, 0, 9, 11, 0, 0, 0, 11, 0, 0],
]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1187.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1187", path)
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
            "kidneyx1187_witness.py")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "witness script runs")
    lines = out.stdout.splitlines()
    check("PASS 61/61" in lines,
          "witness PASS 61/61")
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    good = [[0, 10, 0], [0, 0, 10], [10, 0, 0]]
    bad = [
        ("empty compat", [], 3),
        ("non-square compat", [[0, 1, 2], [1, 0]], 3),
        ("negative weight",
         [[0, -1], [1, 0]], 3),
        ("nonzero diagonal", [[5, 1], [1, 0]], 3),
        ("nonfinite weight",
         [[0, float("inf")], [1, 0]], 3),
        ("over pair cap",
         [[0] * 17 for _ in range(17)], 3),
        ("maxCycle below 2", good, 1),
        ("maxCycle above 5", good, 6),
        ("fractional maxCycle", good, 2.5),
    ]
    for label, compat, mc in bad:
        try:
            mod.solve_kidneyx(compat, mc)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_kidneyx(good, 3)
    check(r["total"] == 30.0 and r["matched"] == 3
          and r["cycles"] == [(0, 1, 2)],
          "help example total 30 matched 3")
    r = mod.solve_kidneyx(good, 2)
    check(r["total"] == 0.0 and r["matched"] == 0
          and r["unmatched"] == [0, 1, 2],
          "no mutual pair, pairwise matches nobody")
    r = mod.solve_kidneyx([[0]], 3)
    check(r["total"] == 0.0 and r["matched"] == 0,
          "single pair matches nobody")
    # Equal weight: more transplants wins the tie.
    tie = [[0, 15, 10, 0], [15, 0, 0, 0],
           [0, 0, 0, 10], [10, 0, 0, 0]]
    r = mod.solve_kidneyx(tie, 3)
    check(r["total"] == 30.0 and r["matched"] == 3,
          "tie at 30 broken toward 3 transplants")
    r2 = mod.solve_kidneyx(COMPAT, 3)
    r3 = mod.solve_kidneyx(COMPAT, 3)
    check(r2["cycles"] == r3["cycles"]
          and r2["total"] == 122.0,
          "course answer deterministic")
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

    code = ("[total, matched, ncycles, cycles] = "
            "kidneyx(%s, 3); "
            "fprintf('TOTAL %%.0f MATCHED %%d "
            "CYCLES %%d\\n', total, matched, "
            "ncycles); "
            "fprintf('C1 %%d %%d %%d C3 %%d %%d %%d\\n', "
            "cycles(1, 1), cycles(1, 2), "
            "cycles(1, 3), cycles(3, 1), "
            "cycles(3, 2), cycles(3, 3));"
            % mat(COMPAT))
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("TOTAL 122 MATCHED 12 CYCLES 4" in lines,
          "builtin prints 122 / 12 / 4")
    check("C1 1 8 10 C3 3 6 9" in lines,
          "builtin cycles start 1 8 10 and 3 6 9")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[total, matched] = kidneyx("
               "[0 10 0; 0 0 10; 10 0 0], 3); "
               "fprintf('EX %.0f %d\\n', total, "
               "matched);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 30 3" in out.stdout.splitlines(),
          "help example total 30 matched 3")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[a, b] = kidneyx([5 1; 1 0], 3);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "kidneyx" in (out.stdout + out.stderr),
          "nonzero diagonal is a named error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "kidneyx1187.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM pairs 12 edges 40 maxCycle 3",
            "OPT total 122 matched 12 cycles 4",
            "CYCLE 1 8 10 ",
            "CYCLE 2 7 4 ",
            "CYCLE 3 6 9 ",
            "CYCLE 5 11 12 ",
            "HEUR pairwise total 63 matched 6",
            "HEUR greedy total 93 matched 9",
            "SCEN cycle4 total 124 matched 12",
            "SCEN crossmatchFail total 91 matched 9",
            "SCEN withdraw6 total 91 matched 10",
            "SCEN newEdge total 130 matched 12",
            "SCEN equalWeights total 12 matched 12"):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1187(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1187 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1187 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
