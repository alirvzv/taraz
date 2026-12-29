#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 915 Spreadsheet Link (Lane 2).

The next fresh family was taken from the candidates
recorded in note 911: Spreadsheet Link, counted with
thirteen plain documented absent names -- MLPutMatrix,
MLPutVar, MLGetMatrix, MLGetVar, MLPutRanges,
MLEvalString, MLGetFigure, MatlabRequest,
MLAppendMatrix, MLOpen, MLClose, MLDeleteMatrix,
MLShowMatlabErrors.  Absence of all thirteen was
verified against mr.BUILTINS before building (total
6852 at check time, moving with parallel lanes; this
file adds exactly 8): all thirteen absent; earlier
textual mentions in candidate notes are not BUILTINS
presence.  This step builds the eight core names
MLPutMatrix, MLPutVar, MLGetMatrix, MLGetVar,
MLPutRanges, MLEvalString, MLGetFigure, MatlabRequest.
Five more documented plain names remain absent and
unbuilt: MLAppendMatrix, MLOpen, MLClose,
MLDeleteMatrix, MLShowMatlabErrors.  Contracts from
official MathWorks documentation: MLPutMatrix writes
MATLAB matrix data into an Excel worksheet range;
MLPutVar sends a MATLAB variable to Excel; MLGetMatrix
reads worksheet range data as a MATLAB matrix;
MLGetVar brings a variable from Excel into MATLAB;
MLPutRanges writes data ranges into the worksheet;
MLEvalString evaluates a MATLAB command string from
Excel; MLGetFigure places a MATLAB figure into an
Excel worksheet; MatlabRequest registers an Excel-side
request to run MATLAB.  No real engine: no real Excel
connection is made, no data is read or written, no
command evaluated, no figure placed; Launched/Connected
are always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form from
the inputs, Simulated 1.  Seeded fuzz (three seeds)
compares against the independent closed-form reference
below.  Deviations D1-D8 in fuzz915-fa.md, all pinned
expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("MLPutMatrix MLPutVar MLGetMatrix MLGetVar MLPutRanges MLEvalString MLGetFigure MatlabRequest").split()
REJECTED = ("MLPutMatrixs MLPutVars MLGetMatrixs MLGetVars MLPutRangess MLEvalStrings mlPutMatrix mlPutVar mlGetMatrix mlGetVar mlPutRanges mlEvalString").split()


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


class TestFuzz915(unittest.TestCase):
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
            for f in FIELDS[:-1])
        e = env(
            "a=MLPutMatrix(11,4); b=MLPutVar(11,4); c=MLGetMatrix(11,4); d=MLGetVar(11,4); e=MLPutRanges(11,4); f=MLEvalString(11,4); g=MLGetFigure(11,4); h=MatlabRequest(11,4);"
            f" s=[{fields}];")
        # total = 11*4+11+4 = 59; checksum base 11099
        np.testing.assert_allclose(
            val(e),
            [1, 2, 11, 4, 59, 111099, 1, 1, 1, 0, 0,
             2, 2, 11, 4, 59, 211099, 1, 2, 1, 0, 0,
             3, 2, 11, 4, 59, 311099, 1, 3, 1, 0, 0,
             4, 2, 11, 4, 59, 411099, 1, 4, 1, 0, 0,
             5, 2, 11, 4, 59, 511099, 1, 5, 1, 0, 0,
             6, 2, 11, 4, 59, 611099, 1, 6, 1, 0, 0,
             7, 2, 11, 4, 59, 711099, 1, 7, 1, 0, 0,
             8, 2, 11, 4, 59, 811099, 1, 8, 1, 0, 0],
            rtol=1e-12, atol=1e-12)
        for src in (
                "h=MLPutMatrix(0,4); s=h.Stored;",
                "h=MLPutMatrix(2); s=h.Stored;",
                "h=MLPutVar(0,4); s=h.Stored;",
                "h=MLPutVar(2.5,4); s=h.Stored;",
                "h=MLGetMatrix(0,4); s=h.Stored;",
                "h=MLGetMatrix([3 3],4); s=h.Stored;",
                "h=MLGetVar(0,4); s=h.Stored;",
                "h=MLGetVar(3,1,2); s=h.Stored;",
                "h=MLPutRanges(0,4); s=h.Stored;",
                "h=MLPutRanges(); s=h.Stored;",
                "h=MLEvalString(0,4); s=h.Stored;",
                "h=MLEvalString([2 2],4); s=h.Stored;",
                "h=MLGetFigure(0,4); s=h.Stored;",
                "h=MLGetFigure(2,4,5); s=h.Stored;",
                "h=MatlabRequest(0,4); s=h.Stored;",
                "h=MatlabRequest(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((915, 1915, 2915)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 5000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    f"a=MLPutMatrix({m},{p});"
                    f" b=MLPutVar({m},{p});"
                    f" c=MLGetMatrix({m},{p});"
                    f" d=MLGetVar({m},{p});"
                    f" e=MLPutRanges({m},{p});"
                    f" f=MLEvalString({m},{p});"
                    f" g=MLGetFigure({m},{p});"
                    f" h=MatlabRequest({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz915 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=MLPutMatrix(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_put(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=MLPutVar(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_get(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=MLGetMatrix(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_var(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=MLGetVar(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_put_ranges(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=MLPutRanges(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_eval_string(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=MLEvalString(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_figure_request(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=MLGetFigure(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=MatlabRequest(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
