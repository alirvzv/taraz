#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 842 Simulink Fault Analyzer (Lane 2).

Given candidates honestly checked and rejected: Antenna
Toolbox (PHASES 2, steps 514/718), Phased Array (4),
Radar Toolbox (1, step 702), Sensor Fusion (3), Robotics
System (1, step 542), UAV Toolbox (1, step 554) and
Automated Driving (2) already have built cores;
Powertrain Blockset (1) was honestly rejected at step
726 (fewer than twenty plain documented names, the rest
Simulink blocks); RF Blockset is zero in both files but
its only plain documented name is rfsystem (the rest is
Simulink blocks or generic Simulink functions such as
open_system), short of eight; Vehicle Dynamics Blockset
is zero in both files but has only four plain documented
names (kncSuspension, tireData, tireModel,
virtualVehicleComposer), the rest blocks or object
methods.  Other zero-mention candidates also rejected:
Simulink Check (Advisor.*/ModelAdvisor.*/slmetric.*
namespaced API, only three plain names modeladvisor,
metricsdashboard, modelDesignDashboard); Aerospace
Blockset (Aero.trajectory.*/sim3d.* namespaced, the rest
blocks); Simulink Design Optimization (sdo.*
namespaced API).  Simulink Fault Analyzer has zero
mentions in PHASES-fa.md/DOCS-fa.md and was never built.
From the official MathWorks documentation twenty-two
plain documented names were counted and checked against
mr.BUILTINS before building (total 6569 at the check,
moving with parallel lanes; this file adds exactly 8):
all twenty-two absent.  This step builds the eight core
classes Fault, Conditional, Symbol, CutSet, Spreadsheet,
SpreadsheetCell, SpreadsheetRow, FailureModel.  Fourteen
more documented plain names remain absent and unbuilt:
ChangeInformation, CellReference, DocumentFlag,
FailureModelParameters and the object functions
addBehavior, deleteBehavior, getAssociatedModel,
getBehavior, getFaultInfoFile, getFaultModel,
getSymbols, getTriggeredFaults, openBehavior, activate.
Contracts from official MathWorks documentation: Fault
creates or modifies faults in models; Conditional
creates or modifies conditionals; Symbol is a symbol in
conditionals; CutSet is a fault-tree cut set;
Spreadsheet/SpreadsheetCell/SpreadsheetRow are the
safety-analysis spreadsheet, cell and row; FailureModel
is a fault-tree failure model.  No real engine: no fault
is added to any model, no fault injection or simulation
runs, no real fault tree or safety spreadsheet is built;
Launched/Connected are always 0 and no success is faked.
A real in-memory state/registry core: each name really
stores in this process's registry (Stored 1; NumModels
counts that dimension pair, NumType that type for the
pair) and TotalParams/Checksum are recomputed in closed
form from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz842-fa.md, all
pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("Fault Conditional Symbol CutSet Spreadsheet "
         "SpreadsheetCell SpreadsheetRow "
         "FailureModel").split()
REJECTED = ("Faults Conditionals Symbols CutSets "
            "Spreadsheets SpreadsheetCells "
            "SpreadsheetRows FailureModels "
            "fault conditional symbol "
            "spreadsheet").split()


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


class TestFuzz842(unittest.TestCase):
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
            "a=Fault(11,4);"
            " b=Conditional(11,4);"
            " c=Symbol(11,4);"
            " d=CutSet(11,4);"
            " e=Spreadsheet(11,4);"
            " f=SpreadsheetCell(11,4);"
            " g=SpreadsheetRow(11,4);"
            " h=FailureModel(11,4);"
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
                "h=Fault(0,4); s=h.Stored;",
                "h=Fault(2,-1); s=h.Stored;",
                "h=Conditional(2); s=h.Stored;",
                "h=Conditional(2.5,4); s=h.Stored;",
                "h=Symbol(3,1.5); s=h.Stored;",
                "h=Symbol([3 3],4); s=h.Stored;",
                "h=CutSet(0,1); s=h.Stored;",
                "h=CutSet(3,1,2); s=h.Stored;",
                "h=Spreadsheet(0,4); s=h.Stored;",
                "h=Spreadsheet(2.5,4); s=h.Stored;",
                "h=SpreadsheetCell(-3,4); s=h.Stored;",
                "h=SpreadsheetCell(); s=h.Stored;",
                "h=SpreadsheetRow([2 2],4); s=h.Stored;",
                "h=SpreadsheetRow(2,4,5); s=h.Stored;",
                "h=FailureModel(0,4); s=h.Stored;",
                "h=FailureModel(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((842, 1842, 2842)):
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
                    f"a=Fault({m},{p});"
                    f" b=Conditional({m},{p});"
                    f" c=Symbol({m},{p});"
                    f" d=CutSet({m},{p});"
                    f" e=Spreadsheet({m},{p});"
                    f" f=SpreadsheetCell({m},{p});"
                    f" g=SpreadsheetRow({m},{p});"
                    f" h=FailureModel({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz842 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented classes return fault/conditional/
        # spreadsheet objects; registry Launched is 0
        e = env("h=Fault(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_fault_modeling(self):
        # documented Fault adds a fault to a model
        # element; Launched is 0
        e = env("h=Fault(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_conditional_symbol(self):
        # documented Conditional/Symbol define trigger
        # conditions and symbols; Connected is 0
        e = env("h=Conditional(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_fault_tree(self):
        # documented CutSet/FailureModel analyse fault
        # trees; Connected is 0
        e = env("h=CutSet(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_safety_spreadsheet(self):
        # documented Spreadsheet* hold FMEA/FHA safety
        # analysis; Connected is 0
        e = env("h=Spreadsheet(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_fault_injection(self):
        # documented fault injection simulation runs on
        # the model; Connected is 0
        e = env("h=FailureModel(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_model_syntax(self):
        # documented classes take model element paths,
        # names and properties, not two analytic
        # dimensions; Launched is 0
        e = env("h=Symbol(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented ChangeInformation/CellReference/
        # addBehavior etc. remain unbuilt and nothing
        # is simulated; Launched is 0
        e = env("h=SpreadsheetRow(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
