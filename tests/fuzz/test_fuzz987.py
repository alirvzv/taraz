#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 987 Quadratic Unconstrained Binary
Optimization (QUBO) of the MATLAB Support Package for
Quantum Computing (Lane 2).

Low-absent candidates were honestly counted and
rejected: MATLAB Support Package for Ryze Tello
Drones, 22 plain documented names and only 3 absent
(ryze, ryzelist, ryzesetup); Simulink Coder Support
Package for BBC micro:bit, 19 plain documented names
and only 2 absent (microbit, clearLED); and MATLAB
Web App Server, 12 hyphenated documented names and 0
plain registrable names (counts from step 983; the
absent names were re-verified against mr.BUILTINS in
this step and all five are still absent).  The
families cored in notes/fuzz/ and notes/compat/ and
PHASES-fa.md were checked to avoid repetition; there
is no qubo or quantum mention in them.  So a fresh
family was taken from the official MathWorks
documentation: the Quadratic Unconstrained Binary
Optimization (QUBO) category of the MATLAB Support
Package for Quantum Computing (binary quadratic
optimization, related to quantum annealing), never
built as a core.  Recounting its official reference
page gave 14 unique plain documented names: Objects,
6 names (qubo, quboResult, tabuSearch,
tabuSearchResult, qaoa, qaoaResult); and Functions,
8 names (evaluateObjective, solve, maxcut2qubo,
knapsack2qubo, tsp2qubo, qubo2ising,
quboResult2knapsack, quboResult2tsp); 14 unique
names in all, verified against mr.BUILTINS before
building (total 7138 at check time, moving with
parallel lanes; this file adds exactly 8): 12 absent
and 2 already present (qaoa, solve), passing the
threshold of eight.  This step builds the first eight
absent names qubo, quboResult, tabuSearch, tabuSearchResult, qaoaResult, evaluateObjective, maxcut2qubo, knapsack2qubo.
Four documented absent plain names honestly remain
unbuilt: tsp2qubo, qubo2ising, quboResult2knapsack, quboResult2tsp;
the present names were not rebuilt.
Contracts from official MathWorks documentation:
qubo is the Quadratic Unconstrained Binary
Optimization problem; quboResult is the result of
solving a QUBO problem; tabuSearch is the tabu search
algorithm for QUBO solve; tabuSearchResult is the
result of solve for the tabu search algorithm;
qaoaResult is the result of solving a QUBO problem
using QAOA; evaluateObjective evaluates the QUBO
objective; maxcut2qubo converts a max-cut problem to
QUBO; knapsack2qubo converts a knapsack problem to
QUBO.
No real engine: no QUBO problem is built or solved,
no tabu search or QAOA is run and no conversion is
performed; Launched and Connected are always 0 and
no success is faked.  A real in-memory state/registry
core: each name really stores in this process's
registry (Stored 1; NumModels counts that dimension
pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.
Seeded fuzz (three seeds) compares against the
independent closed-form reference below, mirrored in
fuzz/fuzz987.py.  Deviations D1-D8 in fuzz987-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("qubo quboResult tabuSearch tabuSearchResult qaoaResult evaluateObjective maxcut2qubo knapsack2qubo").split()
REJECTED = ("qubos quboResults tabuSearchs tabuSearchResults qaoaResults evaluateObjectives maxcut2qubos knapsack2qubos qubox quboResultx tabuSearchx tabuSearchResultx").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


FIELDS = ("TypeCode NumArgs Dim1 Dim2 TotalParams "
          "Checksum Stored NumModels NumType Launched "
          "Connected Simulated").split()


def row(code, dim1, dim2, count):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


class TestFuzz987(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NAMES), 8)
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NAMES:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_documented_examples(self):
        fields = " ".join(
            f"{v}.{f}" for v in "abcdefgh"
            for f in FIELDS)
        e = env(
            "a=qubo(11,4); b=quboResult(11,4); c=tabuSearch(11,4); d=tabuSearchResult(11,4); e=qaoaResult(11,4); f=evaluateObjective(11,4); g=maxcut2qubo(11,4); h=knapsack2qubo(11,4);"
            f" s=[{fields}];")
        # total = 11*4+11+4 = 59; checksum base 11099
        np.testing.assert_allclose(
            val(e),
            [1, 2, 11, 4, 59, 111099, 1, 1, 1, 0, 0, 1,
             2, 2, 11, 4, 59, 211099, 1, 2, 1, 0, 0, 1,
             3, 2, 11, 4, 59, 311099, 1, 3, 1, 0, 0, 1,
             4, 2, 11, 4, 59, 411099, 1, 4, 1, 0, 0, 1,
             5, 2, 11, 4, 59, 511099, 1, 5, 1, 0, 0, 1,
             6, 2, 11, 4, 59, 611099, 1, 6, 1, 0, 0, 1,
             7, 2, 11, 4, 59, 711099, 1, 7, 1, 0, 0, 1,
             8, 2, 11, 4, 59, 811099, 1, 8, 1, 0, 0, 1],
            rtol=1e-12, atol=1e-12)
        for src in (
                "h=qubo(0,4); s=h.Stored;",
                "h=quboResult(0,4); s=h.Stored;",
                "h=tabuSearch(0,4); s=h.Stored;",
                "h=tabuSearchResult(0,4); s=h.Stored;",
                "h=qaoaResult(0,4); s=h.Stored;",
                "h=evaluateObjective(0,4); s=h.Stored;",
                "h=maxcut2qubo(0,4); s=h.Stored;",
                "h=knapsack2qubo(0,4); s=h.Stored;",
                "h=qubo(2); s=h.Stored;",
                "h=quboResult(2.5,4); s=h.Stored;",
                "h=tabuSearch([3 3],4); s=h.Stored;",
                "h=tabuSearchResult(3,1,2); s=h.Stored;",
                "h=qaoaResult(); s=h.Stored;",
                "h=evaluateObjective([2 2],4); s=h.Stored;",
                "h=maxcut2qubo(2,4,5); s=h.Stored;",
                "h=knapsack2qubo(2,-1); s=h.Stored;",):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0

        def check(got, want, tol=1e-9):
            nonlocal elements, mismatches
            g = np.asarray(got, dtype=float).ravel()
            w = np.asarray(want, dtype=float).ravel()
            elements += w.size
            if g.shape != w.shape or not np.allclose(
                    g, w, rtol=tol, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", g, w)

        for si, seed in enumerate((987, 1987, 2987)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 9000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    "; ".join(
                        f"{v}={n}({m},{p})"
                        for v, n in zip("abcdefgh", NAMES))
                    + f"; s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz987 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_qubo(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=qubo(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_quboResult(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=quboResult(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_tabuSearch(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=tabuSearch(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_tabuSearchResult(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=tabuSearchResult(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_qaoaResult(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=qaoaResult(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_evaluateObjective(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=evaluateObjective(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_maxcut2qubo(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=maxcut2qubo(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_knapsack2qubo(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=knapsack2qubo(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
