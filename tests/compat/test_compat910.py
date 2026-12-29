#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 910 Model-Based Calibration Toolbox
compat (Lane 1).

D1-D8 from fuzz907-fa.md, half-closed honestly in
ext_compat910.py: 8 new documented MathWorks names
from the fourteen step-907 remainders --
Augment, AddFilter, AddVariable, CopyData, AddDesign,
CreateData, CreateTestplan, ValidationRMSE; absence
of all fourteen remainders verified against
mr.BUILTINS before building, total 6836 at the check
(moving with parallel lanes; this file adds exactly
8) and six step-907 remainder names honestly stay
absent and unbuilt -- plus 8 overrides of the
step-907 names.  The step-907 fuzz basket is
preserved exactly, including argument counts, and
only real measurable behaviour and honest fields were
added.  No success is faked: Launched/Connected are
always 0, no table is fitted, no calibration
optimized, no model evaluated, no constraint or
design created and no project, runner, or CAGE
browser opened (HasCalibrationAccess is 0).  The
setters really store in this process's compat
registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (target-name/record counts).  D1 half:
Message, real Kind/Mode/Engine text and compat
counts; single outputs stay registry structs, not
the documented table or model (pinned).  D2 half:
honest zero HasFittedLookupTable/
HasOptimalPmsmTables, real NumFittedLookupTables/
NumOptimalPmsmTables echoes and compat store; no
table fitted or optimized (pinned).  D3 half:
honest zero HasEvaluatedModel, real
NumEvaluatedModels echo and compat store; no model
evaluated (pinned).  D4 half: honest zero
HasAddedConstraint/HasConstrainedDesign, real
NumAddedConstraints/NumConstrainedDesigns echoes
and compat store; no constraint or design created
(pinned).  D5 half: honest zero
HasCalibrationProject/HasCageRunner, real
NumCalibrationProjects/NumCageRunners echoes and
compat store; no project or runner created (pinned).
D6 half: honest zero HasCageBrowser, real
NumCageBrowsers echo and compat store; no CAGE
browser opened (pinned).  D7 half: honest zero
NumNameValuePairs and compat store; documented
data/model/file syntax not taken (pinned).  D8
half: eight documented remainder names built and
storing in the compat registry and computing on
data, six remainder names honestly absent; nothing
launched or connected (pinned).  Labelled guesses
are in the ext_compat910.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("Augment AddFilter AddVariable CopyData "
       "AddDesign CreateData CreateTestplan "
       "ValidationRMSE").split()
OVERRIDES = ("fitlookupn calibratepmsm xregstatsmodel "
       "mbcproject mbcrunner cage "
       "AddConstraint ConstrainedGenerate").split()
REMAINING = ("Generate Correlation GetAllTerms Add "
       "updateBreakpoints updateConstraints").split()
REJECTED = ("Augments AddFilters AddVariables "
       "CopyDatas AddDesigns CreateDatas "
       "CreateTestplans ValidationRMSEs addFilter "
       "copyData ValidationRmse CreateTestPlan").split()
MODES = ["Fit", "Calibrate", "Evaluate", "Project", "Runner", "Browser", "Constraint", "Generate"]
SPECIFIC = [
    ("HasFittedLookupTable", "NumFittedLookupTables"),
    ("HasOptimalPmsmTables", "NumOptimalPmsmTables"),
    ("HasEvaluatedModel", "NumEvaluatedModels"),
    ("HasCalibrationProject", "NumCalibrationProjects"),
    ("HasCageRunner", "NumCageRunners"),
    ("HasCageBrowser", "NumCageBrowsers"),
    ("HasAddedConstraint", "NumAddedConstraints"),
    ("HasConstrainedDesign", "NumConstrainedDesigns"),
]
NEW_SPECIFIC = [
    ("NumAugmentedDesigns", "HasAugmentedDesign", "DesignsAugmented"),
    ("NumAddedFilters", "HasAddedFilter", "FiltersAdded"),
    ("NumAddedVariables", "HasAddedVariable", "VariablesAdded"),
    ("NumCopiedData", "HasCopiedData", "DataCopied"),
    ("NumAddedDesigns", "HasAddedDesign", "DesignsAdded"),
    ("NumCreatedData", "HasCreatedData", "DataCreated"),
    ("NumCreatedTestplans", "HasCreatedTestplan", "TestplansCreated"),
    ("NumValidationRmseValues", "HasValidationRmse", "ValidationRmseComputed"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat910(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 8)
        self.assertEqual(len(OVERRIDES), 8)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def _pair(self, idxs, dim1, dim2):
        # call overrides idxs at one fresh dim pair;
        # compat settings accumulate 1..len(idxs)
        src = "".join(
            f"{v}={OVERRIDES[i]}({dim1},{dim2});"
            for v, i in zip("abcdefgh", idxs))
        fields = []
        want = []
        for k, (v, i) in enumerate(zip("abcdefgh", idxs)):
            has_f, num_f = SPECIFIC[i]
            fields.append(
                f"{v}.{has_f} {v}.{num_f} {v}.Launched"
                f" {v}.Connected {v}.NumCompatSettings"
                f" {v}.TotalNumModels length({v}.Kind)"
                f" length({v}.Mode)"
                f" {v}.HasCalibrationAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("ModelBasedCalibration")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([6, 7], 910101, 4)

    def test_d2_table_fit_fields(self):
        self._pair([0, 1], 910102, 3)

    def test_d3_model_evaluation_fields(self):
        self._pair([2], 910103, 2)

    def test_d4_constraint_design_fields(self):
        self._pair([6, 7], 910104, 4)

    def test_d5_project_runner_fields(self):
        self._pair([3, 4], 910105, 5)

    def test_d6_cage_browser_fields(self):
        self._pair([5], 910106, 5)

    def test_d7_name_value_fields(self):
        self._pair([0, 3], 910108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 6)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt910a", "tgt910bb", "tgt910ccc",
                   "tgt910dddd", "tgt910eeeee",
                   "tgt910ffffff", "tgt910ggggggg",
                   "tgt910hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 910201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasCalibrationAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=Augment(123,3); s=h.TargetNameLength;",
                "h=Augment('',3); s=h.TargetNameLength;",
                "h=Augment('a',-1); s=h.NumAugmentedDesigns;",
                "h=AddFilter('a',-1); s=h.NumAddedFilters;",
                "h=AddVariable('a',-1); s=h.NumAddedVariables;",
                "h=CopyData('a',-1); s=h.NumCopiedData;",
                "h=AddDesign('a',-1); s=h.NumAddedDesigns;",
                "h=CreateData('a',-1); s=h.NumCreatedData;",
                "h=CreateTestplan('a',-1); s=h.NumCreatedTestplans;",
                "h=ValidationRMSE('a',-1); s=h.NumValidationRmseValues;",
                "h=AddFilter('',2); s=h.NumAddedFilters;",
                "h=AddFilter('a',1.5); s=h.NumAddedFilters;",
                "h=AddVariable(123,1); s=h.NumAddedVariables;",
                "h=CopyData('a'); s=h.NumCopiedData;",
                "h=CopyData('a',2,3); s=h.NumCopiedData;",
                "h=fitlookupn(0,4); s=h.Stored;",
                "h=cage(2,-1); s=h.Stored;",
                ):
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
                    bad = [i for i in range(w.size)
                           if not np.isclose(
                               g[i], w[i], rtol=tol,
                               atol=1e-10)]
                    print("mismatch idx", bad,
                          [(float(g[i]), float(w[i]))
                           for i in bad])

        def basket(code, dim1, dim2, count,
                   kind, mode, specific):
            # step-907 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("ModelBasedCalibration"),
                    1, count, 2 * count, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 1,
                    len(kind),
                    len("ModelBasedCalibration"),
                    1] + specific

        targets = ["tgt910a", "tgt910bb", "tgt910ccc",
                   "tgt910dddd", "tgt910eeeee",
                   "tgt910ffffff", "tgt910ggggggg",
                   "tgt910hhhhhhhh"]

        for si, seed in enumerate((910, 1910, 2910)):
            rng = random.Random(seed)
            for case in range(60):
                m = 998000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [910000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = []
                for i in range(8):
                    want += basket(
                        i + 1, m, p, i + 1,
                        OVERRIDES[i], MODES[i], [0, m])
                for i in range(8):
                    want += new_row(
                        9 + i, 2, len(targets[i]),
                        counts[i], 2, [targets[i]], 0,
                        NEW[i],
                        [len(targets[i]), counts[i], 0, 0])
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatCalibration"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasCalibrationAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatCalibration"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasCalibrationAccess"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                fields += " " + " ".join(
                    nw.format(v=v)
                    + f" {v}.TargetNameLength"
                    f" {v}.{NEW_SPECIFIC[i][0]}"
                    f" {v}.{NEW_SPECIFIC[i][1]}"
                    f" {v}.{NEW_SPECIFIC[i][2]}"
                    for i, v in enumerate("ijklmnoq"))
                src_code = "".join(
                    f" {v}={OVERRIDES[i]}({m},{p});"
                    for i, v in enumerate("abcdefgh"))
                src_code += "".join(
                    f" {v}={NEW[i]}"
                    f"('{targets[i]}',{counts[i]});"
                    for i, v in enumerate("ijklmnoq"))
                src_code += f" s=[{fields}];"
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz910 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=fitlookupn(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_table_fit(self):
        e = env("h=calibratepmsm(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_model_evaluation(self):
        e = env("h=xregstatsmodel(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_constraint_design(self):
        e = env("h=AddConstraint(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_project_runner(self):
        e = env("h=mbcrunner(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_cage_browser(self):
        e = env("h=cage(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_object_syntax(self):
        e = env("h=AddConstraint(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=ValidationRMSE('tgt910z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
