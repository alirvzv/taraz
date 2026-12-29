#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 879 Simulink Report Generator (Lane 2).

Candidates from the fuzz879 deferred list were checked
in order: IEC Certification Kit, DO Qualification Kit
and Polyspace Bug Finder each have zero exact-name
mentions in PHASES-fa.md/DOCS-fa.md but none yielded
eight documented absent plain names, so each was
honestly rejected (IEC Certification Kit is a tool
qualification documentation kit with no official
plain-function reference, count 0; DO Qualification
Kit is documentation, test cases and procedures with
no documented public plain functions, its hRptEval
functions being undocumented internals, count 0;
Polyspace Bug Finder has four plain documented names,
polyspaceBugFinder, polyspaceArtifact,
polyspaceBugFinderServer and polyspace_report, of
which the first three were built in the Polyspace core
of steps 786/789 and only polyspace_report is absent,
count 1).  The next candidate, Simulink Report
Generator, has zero mentions in PHASES-fa.md/DOCS-fa.md,
was never built as a core (MATLAB Report Generator of
step 782 is a different product), and met the
threshold, so the later candidate Apple iOS Sensors was
not needed and stays deferred; no Simulink Coder name
from step 879 is built here.  A recount of the web-view
and embedded-web-view categories of the official
MathWorks page gave thirteen plain documented names,
checked against mr.BUILTINS before building (total 6708
at check time, moving with parallel lanes; this file
adds exactly 8): twelve names absent, one already
present (append).  This step builds the eight core
names slwebview, fillslwebview, fill, getExportDiagrams,
getExportModels, createDiagramLink,
createDiagramTwoWayLink, getReportObject.  Four more
documented plain names remain absent and unbuilt:
getExportSimulinkSubSystems,
getExportStateflowDiagrams, createElementLink,
createElementTwoWayLink.  Contracts from official
MathWorks documentation: slwebview exports Simulink
models to web views; fillslwebview creates and inserts
a web view in an HTML document; fill fills report
holes; getExportDiagrams gets names of diagram paths
and handles to export; getExportModels gets model paths
and handles to export; createDiagramLink links to an
embedded web view report; createDiagramTwoWayLink makes
a link and anchor in an embedded web view report;
getReportObject returns the report object for an
embedded web view report.  No real engine: no model is
loaded, no report or web view is generated or exported;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each name
really stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that type
for the pair) and TotalParams/Checksum are recomputed
in closed form from the inputs, Simulated 1.  Seeded
fuzz (three seeds) compares against the independent
closed-form reference below.  Deviations D1-D8 in
fuzz879-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("slwebview fillslwebview fill "
         "getExportDiagrams getExportModels "
         "createDiagramLink createDiagramTwoWayLink "
         "getReportObject").split()
REJECTED = ("slwebviews fillslwebviews fills "
            "getExportDiagram getExportModel "
            "createDiagramLinks createDiagramTwoWayLinks "
            "getReportObjects Slwebview Fillslwebview "
            "GetExportDiagrams CreateDiagramLink").split()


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


class TestFuzz879(unittest.TestCase):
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
            "a=slwebview(11,4);"
            " b=fillslwebview(11,4);"
            " c=fill(11,4);"
            " d=getExportDiagrams(11,4);"
            " e=getExportModels(11,4);"
            " f=createDiagramLink(11,4);"
            " g=createDiagramTwoWayLink(11,4);"
            " h=getReportObject(11,4);"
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
                "h=slwebview(0,4); s=h.Stored;",
                "h=slwebview(2,-1); s=h.Stored;",
                "h=fillslwebview(2); s=h.Stored;",
                "h=fillslwebview(2.5,4); s=h.Stored;",
                "h=fill(3,1.5); s=h.Stored;",
                "h=fill([3 3],4); s=h.Stored;",
                "h=getExportDiagrams(0,1); s=h.Stored;",
                "h=getExportDiagrams(3,1,2); s=h.Stored;",
                "h=getExportModels(0,4); s=h.Stored;",
                "h=getExportModels(2.5,4); s=h.Stored;",
                "h=createDiagramLink(-3,4); s=h.Stored;",
                "h=createDiagramLink(); s=h.Stored;",
                "h=createDiagramTwoWayLink([2 2],4); s=h.Stored;",
                "h=createDiagramTwoWayLink(2,4,5); s=h.Stored;",
                "h=getReportObject(0,4); s=h.Stored;",
                "h=getReportObject(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((879, 1879, 2879)):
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
                    f"a=slwebview({m},{p});"
                    f" b=fillslwebview({m},{p});"
                    f" c=fill({m},{p});"
                    f" d=getExportDiagrams({m},{p});"
                    f" e=getExportModels({m},{p});"
                    f" f=createDiagramLink({m},{p});"
                    f" g=createDiagramTwoWayLink({m},{p});"
                    f" h=getReportObject({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz879 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented functions act on a real model/web view
        # document; registry Launched is 0
        e = env("h=slwebview(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_slwebview(self):
        # documented slwebview exports a model web view;
        # Launched is 0
        e = env("h=slwebview(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_fillslwebview_fill(self):
        # documented fillslwebview/fill fill report holes;
        # Connected is 0
        e = env("h=fillslwebview(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_export(self):
        # documented getExportDiagrams/getExportModels list
        # export paths and handles; Connected is 0
        e = env("h=getExportDiagrams(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_diagram_link(self):
        # documented createDiagramLink links into the web
        # view report; Connected is 0
        e = env("h=createDiagramLink(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_two_way_link(self):
        # documented createDiagramTwoWayLink makes a two-way
        # link and anchor; Connected is 0
        e = env("h=createDiagramTwoWayLink(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_model_syntax(self):
        # documented functions take a model/web view document
        # object, not two analytic dimensions; Launched is 0
        e = env("h=getExportDiagrams(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented getExportSimulinkSubSystems and three
        # more remain unbuilt and no report generation is
        # simulated; Launched is 0
        e = env("h=createDiagramTwoWayLink(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
