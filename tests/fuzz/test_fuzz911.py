#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 911 SoC Blockset (Lane 2).

Candidates were recounted in order and the first,
SoC Blockset, passed the eight threshold: recounting
its plain documented names on the official MathWorks
pages -- System on Chip, Processor Software, the SoC
Blockset function list and the release notes -- gave
fifteen plain names: socModelAnalyzer,
socFunctionAnalyzer, socAlgorithmAnalyzerReport,
socExportReferenceDesign, socTaskSchedulability,
socCreateModel, socModelBuilder, socSDCardImage,
socWriteSDCardImage, socHardwareUsage, socTaskTimes,
socHardwareBoard, socIPCore, socModelCreator,
soc_blockset_profile.  Checked against mr.BUILTINS
before building (total 6844 at check time, moving
with parallel lanes; this file adds exactly 8): all
fifteen absent; earlier textual mentions of some
names in candidate notes are not BUILTINS presence.
Spreadsheet Link (thirteen plain documented absent:
MLPutMatrix, MLPutVar, MLGetMatrix, MLGetVar,
MLPutRanges, MLEvalString, MLGetFigure,
MatlabRequest, MLAppendMatrix, MLOpen, MLClose,
MLDeleteMatrix, MLShowMatlabErrors), Simulink Design
Optimization (five plain documented, four absent:
setup present, restore, evalRequirement,
prepareToDeploy, updateIOData absent; the rest are
dotted sdo.* names) and Motor Control Blockset
(zero plain documented, blocks only) were not
reached.  This step builds the eight core names
socModelAnalyzer, socFunctionAnalyzer,
socAlgorithmAnalyzerReport, socExportReferenceDesign,
socTaskSchedulability, socCreateModel, socModelBuilder,
socSDCardImage.  Seven more documented plain names
remain absent and unbuilt: socWriteSDCardImage,
socHardwareUsage, socTaskTimes, socHardwareBoard,
socIPCore, socModelCreator, soc_blockset_profile.
Contracts from official MathWorks documentation:
socModelAnalyzer estimates the number of operations
in a Simulink model; socFunctionAnalyzer estimates
the number of operations in a MATLAB function;
socAlgorithmAnalyzerReport opens the algorithm
analysis report; socExportReferenceDesign exports a
custom reference design for HDL Workflow Advisor;
socTaskSchedulability determines whether a set of
tasks can be scheduled for specified core
assignments; socCreateModel creates a skeleton SoC
Blockset model for a task set; socModelBuilder
builds, loads and executes an SoC model on SoC and
FPGA boards; socSDCardImage gets the SD card image
path.  No real engine: no model is analyzed, created
or executed on a board, no report or design exported;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each
name really stores in this process's registry
(Stored 1; NumModels counts that dimension pair,
NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz911-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("socModelAnalyzer socFunctionAnalyzer socAlgorithmAnalyzerReport socExportReferenceDesign socTaskSchedulability socCreateModel socModelBuilder socSDCardImage").split()
REJECTED = ("socModelAnalyzers socFunctionAnalyzers socAlgorithmAnalyzerReports socExportReferenceDesigns socTaskSchedulabilitys socCreateModels SocModelAnalyzer SocFunctionAnalyzer SocAlgorithmAnalyzerReport SocExportReferenceDesign SocTaskSchedulability SocCreateModel").split()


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


class TestFuzz911(unittest.TestCase):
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
            "a=socModelAnalyzer(11,4); b=socFunctionAnalyzer(11,4); c=socAlgorithmAnalyzerReport(11,4); d=socExportReferenceDesign(11,4); e=socTaskSchedulability(11,4); f=socCreateModel(11,4); g=socModelBuilder(11,4); h=socSDCardImage(11,4);"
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
                "h=socModelAnalyzer(0,4); s=h.Stored;",
                "h=socModelAnalyzer(2); s=h.Stored;",
                "h=socFunctionAnalyzer(0,4); s=h.Stored;",
                "h=socFunctionAnalyzer(2.5,4); s=h.Stored;",
                "h=socAlgorithmAnalyzerReport(0,4); s=h.Stored;",
                "h=socAlgorithmAnalyzerReport([3 3],4); s=h.Stored;",
                "h=socExportReferenceDesign(0,4); s=h.Stored;",
                "h=socExportReferenceDesign(3,1,2); s=h.Stored;",
                "h=socTaskSchedulability(0,4); s=h.Stored;",
                "h=socTaskSchedulability(); s=h.Stored;",
                "h=socCreateModel(0,4); s=h.Stored;",
                "h=socCreateModel([2 2],4); s=h.Stored;",
                "h=socModelBuilder(0,4); s=h.Stored;",
                "h=socModelBuilder(2,4,5); s=h.Stored;",
                "h=socSDCardImage(0,4); s=h.Stored;",
                "h=socSDCardImage(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((911, 1911, 2911)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 1000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    f"a=socModelAnalyzer({m},{p});"
                    f" b=socFunctionAnalyzer({m},{p});"
                    f" c=socAlgorithmAnalyzerReport({m},{p});"
                    f" d=socExportReferenceDesign({m},{p});"
                    f" e=socTaskSchedulability({m},{p});"
                    f" f=socCreateModel({m},{p});"
                    f" g=socModelBuilder({m},{p});"
                    f" h=socSDCardImage({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz911 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=socModelAnalyzer(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_model_analysis(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=socFunctionAnalyzer(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_report_export(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=socAlgorithmAnalyzerReport(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_reference_design(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=socExportReferenceDesign(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_schedulability(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=socTaskSchedulability(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_model_creation(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=socCreateModel(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_board_execution(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=socModelBuilder(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=socSDCardImage(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
