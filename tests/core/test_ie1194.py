#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: exact two-way
arterial signal offset coordination (step 1194,
ext/misc/ext_ie1194.py, builtin greenwave).

The witness shares no code with the solver's
interval branch and bound: the course optimum
and five scenario optima are re-derived by a
mixed-integer program (SciPy/HiGHS: integer
offsets, one band-start and one band-active
binary per direction, MAXBAND-style loop
integers wrapping each arrival phase into its
green), the solver is checked against exhaustive
enumeration with a candidate-start bandwidth
formula on 40 seeded small instances, and the
three planner rules (same-clock, outbound-greedy,
inbound-greedy) are reimplemented from their
stated definitions.  Headline: optimum 42 s of
band (22 outbound, 20 inbound) at offsets
0 34 2 30 58, against 34 s for either one-way
greedy rule (22 + 12) and 0 s for same-clock
offsets.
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

# Course instance, synthetic and stated here:
# 5 intersections, 60 s common cycle, arterial
# greens and platoon travel times in seconds.
CYCLE = 60
GREENS = [30, 22, 22, 30, 30]
TRAVEL_OUT = [34, 28, 36, 28]
TRAVEL_IN = [36, 30, 32, 34]

SCENARIOS = [
    # label, cycle, greens, out, in, weights,
    # total, band_out, band_in, offsets
    ("base", 60, GREENS, TRAVEL_OUT, TRAVEL_IN,
     (1, 1), 42, 22, 20, [0, 34, 2, 30, 58]),
    ("cycle70", 70, GREENS, TRAVEL_OUT, TRAVEL_IN,
     (1, 1), 30, 22, 8, [0, 34, 62, 28, 56]),
    ("greenCut", 60, [30, 16, 22, 30, 30],
     TRAVEL_OUT, TRAVEL_IN,
     (1, 1), 32, 16, 16, [0, 38, 2, 28, 0]),
    ("congestion", 60, GREENS,
     [t + 6 for t in TRAVEL_OUT],
     [t + 6 for t in TRAVEL_IN],
     (1, 1), 22, 22, 0, [0, 48, 22, 0, 30]),
    ("inboundPeak", 60, GREENS, TRAVEL_OUT,
     TRAVEL_IN, (1, 2), 64, 20, 22,
     [0, 32, 2, 28, 56]),
    ("greenAllPlus4", 60, [g + 4 for g in GREENS],
     TRAVEL_OUT, TRAVEL_IN,
     (1, 1), 50, 24, 26, [0, 32, 2, 28, 56]),
]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1194.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1194", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def phases(travel_out, travel_in):
    n = len(travel_out) + 1
    out = [0.0]
    for t in travel_out:
        out.append(out[-1] + t)
    inn = [0.0] * n
    for i in range(n - 2, -1, -1):
        inn[i] = inn[i + 1] + travel_in[i]
    return out, inn


def band_candidate(cycle, greens, phase, offsets):
    """Independent bandwidth: try every green-arc
    start as the band start; the width is the
    shortest remaining green, or infeasible."""
    starts = [(offsets[i] - phase[i]) % cycle
              for i in range(len(greens))]
    best = 0.0
    for s in starts:
        width = None
        for i, a in enumerate(starts):
            rel = (s - a) % cycle
            if rel > greens[i]:
                width = -1.0
                break
            remain = greens[i] - rel
            width = remain if width is None \
                else min(width, remain)
        best = max(best, width)
    return best


def bands_candidate(cycle, greens, travel_out,
                    travel_in, offsets):
    out, inn = phases(travel_out, travel_in)
    return (band_candidate(cycle, greens, out,
                           offsets),
            band_candidate(cycle, greens, inn,
                           offsets))


def milp_total(cycle, greens, travel_out,
               travel_in, weights):
    """Independent optimum by mixed-integer
    programming (SciPy/HiGHS).  A band-active
    binary per direction lets a zero band stay
    feasible when no platoon window exists."""
    import numpy as np
    from scipy import sparse
    from scipy.optimize import (Bounds,
                                LinearConstraint,
                                milp)
    n = len(greens)
    out, inn = phases(travel_out, travel_in)
    io = list(range(n - 1))
    iso, isi = n - 1, n
    ibo, ibi = n + 1, n + 2
    izo, izi = n + 3, n + 4
    ik, im = n + 5, n + 5 + n
    size = n + 5 + 2 * n
    big = 4 * cycle + max(out + inn) + max(greens)
    cost = np.zeros(size)
    cost[ibo] = -weights[0]
    cost[ibi] = -weights[1]
    integrality = np.zeros(size)
    integrality[:n - 1] = 1
    integrality[izo:] = 1
    lb = np.zeros(size)
    ub = np.full(size, np.inf)
    ub[:n - 1] = cycle - 1
    ub[iso] = ub[isi] = cycle
    ub[ibo] = ub[ibi] = min(greens)
    ub[izo] = ub[izi] = 1
    lb[ik:] = -3
    ub[ik:] = 3
    rows, lo, hi = [], [], []

    def add(coefs, low, high):
        row = np.zeros(size)
        for j, v in coefs:
            row[j] += v
        rows.append(row)
        lo.append(low)
        hi.append(high)

    add([(ibo, 1), (izo, -min(greens))],
        -np.inf, 0)
    add([(ibi, 1), (izi, -min(greens))],
        -np.inf, 0)
    for i in range(n):
        off = [(io[i - 1], -1)] if i > 0 else []
        # s + phase_i - o_i - cycle*k_i in
        # [0, greens_i - band], relaxed by big-M
        # when the direction's band is inactive.
        add([(iso, 1), (ik + i, -cycle),
             (izo, -big)] + off,
            -out[i] - big, np.inf)
        add([(iso, 1), (ik + i, -cycle),
             (izo, big), (ibo, 1)] + off,
            -np.inf, greens[i] - out[i] + big)
        add([(isi, 1), (im + i, -cycle),
             (izi, -big)] + off,
            -inn[i] - big, np.inf)
        add([(isi, 1), (im + i, -cycle),
             (izi, big), (ibi, 1)] + off,
            -np.inf, greens[i] - inn[i] + big)
    # Presolve off: with it on, HiGHS returned a
    # suboptimal 56 for the inbound-peak scenario
    # whose feasible 64 is exhibited in the note;
    # the witness must not inherit that defect.
    res = milp(
        cost, integrality=integrality,
        options={"presolve": False},
        bounds=Bounds(lb, ub),
        constraints=LinearConstraint(
            sparse.csr_array(np.array(rows)),
            np.array(lo, dtype=float),
            np.array(hi, dtype=float)))
    if res.x is None:
        raise AssertionError("MILP witness failed")
    return -res.fun


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    for (label, cycle, greens, tout, tin, weights,
         total, bo, bi, offsets) in SCENARIOS:
        r = mod.solve_greenwave(cycle, greens, tout,
                                tin, weights)
        check(abs(r["total"] - total) < 1e-9
              and abs(r["band_out"] - bo) < 1e-9
              and abs(r["band_in"] - bi) < 1e-9
              and r["offsets"] == offsets,
              "scenario %s solver %s/%s/%s"
              % (label, total, bo, bi))
        witness = milp_total(cycle, greens, tout,
                             tin, weights)
        check(abs(witness - total) < 1e-6,
              "scenario %s MILP optimum %s"
              % (label, total))
        # Printed offsets re-priced by the
        # independent candidate-start formula.
        got = bands_candidate(cycle, greens, tout,
                              tin, offsets)
        check(abs(got[0] - bo) < 1e-9
              and abs(got[1] - bi) < 1e-9,
              "scenario %s offsets re-priced"
              % label)

    # Planner rules from their stated definitions.
    out, inn = phases(TRAVEL_OUT, TRAVEL_IN)
    rules = [
        ("same-clock", [0] * 5, (0, 0)),
        ("outbound-greedy",
         [int(t % CYCLE) for t in out], (22, 12)),
        ("inbound-greedy",
         [int(t % CYCLE) for t in inn], (12, 22)),
    ]
    for label, offsets, want in rules:
        got = bands_candidate(CYCLE, GREENS,
                              TRAVEL_OUT, TRAVEL_IN,
                              offsets)
        check(got == want,
              "rule %s bands %s" % (label, want))

    # Exhaustive enumeration on seeded small
    # instances, candidate-start bandwidth.
    rng = random.Random(1194)
    for trial in range(40):
        cycle = rng.choice([8, 10, 12, 14, 16])
        n = rng.choice([3, 4])
        greens = [rng.randint(2, max(2, cycle * 2 // 3))
                  for _ in range(n)]
        tout = [rng.randint(0, cycle)
                for _ in range(n - 1)]
        tin = [rng.randint(0, cycle)
               for _ in range(n - 1)]
        weights = rng.choice([(1, 1), (2, 1),
                              (1, 3)])
        brute = max(
            weights[0] * bo + weights[1] * bi
            for offsets in itertools.product(
                [0], *([range(cycle)] * (n - 1)))
            for bo, bi in [bands_candidate(
                cycle, greens, tout, tin, offsets)])
        r = mod.solve_greenwave(cycle, greens, tout,
                                tin, weights)
        check(abs(r["total"] - brute) < 1e-9,
              "small instance %d exhaustive" % trial)
        got = bands_candidate(cycle, greens, tout,
                              tin, r["offsets"])
        check(abs(got[0] - r["band_out"]) < 1e-9
              and abs(got[1] - r["band_in"]) < 1e-9,
              "small instance %d bands" % trial)
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    bad = [
        ("fractional cycle", (60.5, GREENS,
         TRAVEL_OUT, TRAVEL_IN, (1, 1))),
        ("cycle above cap", (91, GREENS,
         TRAVEL_OUT, TRAVEL_IN, (1, 1))),
        ("cycle below 2", (1, [1, 1], [0], [0],
         (1, 1))),
        ("one intersection", (60, [30], [], [],
         (1, 1))),
        ("over intersection cap", (60, [30] * 7,
         [10] * 6, [10] * 6, (1, 1))),
        ("zero green", (60, [30, 0, 22, 30, 30],
         TRAVEL_OUT, TRAVEL_IN, (1, 1))),
        ("green over cycle", (60,
         [30, 61, 22, 30, 30],
         TRAVEL_OUT, TRAVEL_IN, (1, 1))),
        ("nonfinite green", (60,
         [30, float("inf"), 22, 30, 30],
         TRAVEL_OUT, TRAVEL_IN, (1, 1))),
        ("travel length mismatch", (60, GREENS,
         [34, 28], TRAVEL_IN, (1, 1))),
        ("negative travel", (60, GREENS,
         [34, -1, 36, 28], TRAVEL_IN, (1, 1))),
        ("weights length", (60, GREENS,
         TRAVEL_OUT, TRAVEL_IN, (1,))),
        ("zero weight", (60, GREENS,
         TRAVEL_OUT, TRAVEL_IN, (1, 0))),
    ]
    for label, args in bad:
        try:
            mod.solve_greenwave(*args)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_greenwave(20, [10, 10, 10],
                            [10, 10], [10, 10])
    check(r["total"] == 20 and r["band_out"] == 10
          and r["band_in"] == 10
          and r["offsets"] == [0, 10, 0],
          "help example 20 = 10 + 10")
    r = mod.solve_greenwave(20, [20, 20], [5], [7])
    check(r["total"] == 40 and r["band_out"] == 20
          and r["band_in"] == 20,
          "full-cycle greens band the whole cycle")
    r1 = mod.solve_greenwave(CYCLE, GREENS,
                             TRAVEL_OUT, TRAVEL_IN)
    r2 = mod.solve_greenwave(CYCLE, GREENS,
                             TRAVEL_OUT, TRAVEL_IN)
    check(r1 == r2 and r1["total"] == 42,
          "course answer deterministic")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    code = ("[total, bo, bi, off] = greenwave(60, "
            "[30 22 22 30 30], [34 28 36 28], "
            "[36 30 32 34]); "
            "fprintf('TOTAL %.0f OUT %.0f IN %.0f\\n',"
            " total, bo, bi); "
            "fprintf('OFF %d %d %d %d %d\\n', off(1),"
            " off(2), off(3), off(4), off(5));")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("TOTAL 42 OUT 22 IN 20" in lines,
          "builtin prints 42 / 22 / 20")
    check("OFF 0 34 2 30 58" in lines,
          "builtin offsets 0 34 2 30 58")
    # Help example from the docstring, as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[total, bandOut, bandIn] = "
               "greenwave(20, [10 10 10], [10 10], "
               "[10 10]); "
               "fprintf('EX %.0f %.0f %.0f\\n', "
               "total, bandOut, bandIn);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 20 10 10" in out.stdout.splitlines(),
          "help example 20 = 10 + 10")
    # Weighted call through the builtin.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[total, bo, bi] = greenwave(60, "
               "[30 22 22 30 30], [34 28 36 28], "
               "[36 30 32 34], [1 2]); "
               "fprintf('W %.0f %.0f %.0f\\n', total, "
               "bo, bi);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "W 64 20 22" in out.stdout.splitlines(),
          "weighted builtin 64 = 20 + 2*22")
    # Named error through the builtin.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[a, b] = greenwave(60, [30 61], "
               "[10], [10]);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "greenwave" in (out.stdout + out.stderr),
          "green over cycle is a named error")
    return checks


class TestIe1194(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1194 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1194 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
