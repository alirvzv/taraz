#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 846 Simulink Fault Analyzer compat
(Lane 1).

D1-D8 from fuzz842-fa.md, half-closed honestly in
ext_compat846.py: 8 new documented MathWorks plain
names, the first eight of the fourteen-name step-842
remainder -- ChangeInformation, CellReference,
DocumentFlag, FailureModelParameters, addBehavior,
deleteBehavior, getAssociatedModel, getBehavior;
absence of all fourteen verified against mr.BUILTINS
before building, total 6580 at the check -- plus 8
overrides of the step-842 names; this file adds
exactly 8 names.  Sources (from the step-842 catalog,
read 2026-12-28): Simulink Fault Analyzer function
index (in.mathworks.com/help/fault-analyzer/
referencelist.html); add-on function list
(mathworks.com/add-ons/FA/) for ChangeInformation,
CellReference, DocumentFlag, FailureModelParameters;
Fault page (nl.mathworks.com/help/simscape/ref/
simulink.fault.fault.html) for addBehavior,
deleteBehavior, getAssociatedModel, getBehavior.
Six documented names stay in the labelled remainder,
unbuilt: getFaultInfoFile, getFaultModel, getSymbols,
getTriggeredFaults, openBehavior, activate.  The
step-842 fuzz basket is preserved exactly, including
argument counts, and only real measurable behaviour
and honest fields were added.  No success is faked:
Launched/Connected are always 0, no fault is added
to a model, no fault injection or simulation runs,
no fault tree or safety spreadsheet is built and no
behavior is added, deleted or returned.  The
setters really store in this process's compat
registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (CellProduct, ExpectedFailures,
name/record counts).  D1 half: Message, real
Kind/Mode/Engine text and compat counts; single
outputs stay registry structs, not the documented
fault/conditional/spreadsheet objects (pinned).
D2 half: honest zero HasFaultInModel, real
NumElements echo and compat store; no fault added
to a model element (pinned).  D3 half: honest zero
HasConditional/HasSymbol, real NumConditions/
NumSymbols echoes and compat store; no trigger
condition or symbol defined (pinned).  D4 half:
honest zero HasCutSet/HasFailureModel, real
NumCutSets/NumFailureModes echoes and compat store;
no fault tree analysed (pinned).  D5 half: honest
zero HasSafetySpreadsheet, real NumSheets/NumCells/
NumRows echoes and compat store; no FMEA/FHA safety
spreadsheet built (pinned).  D6 half: honest zero
HasFaultInjection and compat store; no fault
injection simulation run (pinned).  D7 half: honest
zero NumNameValuePairs and compat store; documented
model-element-path/name/property syntax not taken
(pinned).  D8 half: eight plain documented names
built and storing in the compat registry and
computing on data, six documented names still
absent; nothing launched or connected (pinned).
Labelled guesses are in the ext_compat846.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("ChangeInformation CellReference DocumentFlag "
       "FailureModelParameters addBehavior "
       "deleteBehavior getAssociatedModel "
       "getBehavior").split()
OVERRIDES = ("Fault Conditional Symbol CutSet "
             "Spreadsheet SpreadsheetCell "
             "SpreadsheetRow FailureModel").split()
REMAINING = ("getFaultInfoFile getFaultModel "
             "getSymbols getTriggeredFaults "
             "openBehavior activate").split()
REJECTED = ("ChangeInformations CellReferences "
            "DocumentFlags FailureModelParameterss "
            "addBehaviors deleteBehaviors "
            "getAssociatedModels getBehaviors "
            "Changeinformation Cellreference "
            "AddBehavior GetBehavior").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat846(unittest.TestCase):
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

    def test_d1_message_and_kind(self):
        e = env(
            "a=CutSet(846101,4);"
            " b=FailureModel(846101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasFaultInjection];")
        np.testing.assert_allclose(
            val(e), [1, 6, 7, 13, 0, 0, 1, 1, 2,
                     12, 6, 0, 2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_fault_fields(self):
        e = env(
            "a=Fault(846102,3);"
            " s=[a.HasFaultInModel a.NumElements"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 846102, 0, 1, 2, 5, 6],
            rtol=1e-12, atol=1e-12)

    def test_d3_conditional_symbol_fields(self):
        e = env(
            "a=Conditional(846103,2);"
            " b=Symbol(846103,2);"
            " s=[a.HasConditional a.NumConditions"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasSymbol b.NumSymbols b.Connected"
            " b.NumCompatSettings b.TotalNumModels"
            " length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 846103, 0, 1, 2, 11,
                     0, 846103, 0, 2, 4, 6],
            rtol=1e-12, atol=1e-12)

    def test_d4_fault_tree_fields(self):
        e = env(
            "a=CutSet(846104,4);"
            " b=FailureModel(846104,4);"
            " s=[a.HasCutSet a.NumCutSets a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind)"
            " b.HasFailureModel b.NumFailureModes"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 846104, 0, 1, 2, 6,
                     0, 846104, 0, 2, 4, 12],
            rtol=1e-12, atol=1e-12)

    def test_d5_spreadsheet_fields(self):
        e = env(
            "a=Spreadsheet(846105,5);"
            " b=SpreadsheetCell(846105,5);"
            " c=SpreadsheetRow(846105,5);"
            " s=[a.HasSafetySpreadsheet a.NumSheets"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasSafetySpreadsheet b.NumCells"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " c.HasSafetySpreadsheet c.NumRows"
            " c.Connected c.NumCompatSettings"
            " c.TotalNumModels length(c.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 846105, 0, 1, 2, 11,
                     0, 846105, 0, 2, 4, 15,
                     0, 846105, 0, 3, 6, 14],
            rtol=1e-12, atol=1e-12)

    def test_d6_injection_fields(self):
        e = env(
            "a=Fault(846106,2);"
            " b=FailureModel(846107,2);"
            " s=[a.HasFaultInjection a.Launched"
            " a.Connected a.NumCompatSettings"
            " b.HasFaultInjection b.Launched"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=Symbol(846108,2);"
            " b=SpreadsheetRow(846109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 6)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=ChangeInformation('chg846a',846201);"
            " b=CellReference(846202,3);"
            " c=DocumentFlag('flag846c',846203);"
            " d=FailureModelParameters(846204,0.25);"
            " e=addBehavior('fault846e',846205);"
            " f=deleteBehavior('fault846f',846206);"
            " g=getAssociatedModel('fault846g',846207);"
            " h=getBehavior('fault846h',846208);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.ChangeNameLength a.NumChanges"
            " a.HasChangeRecord a.ModelChanged"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.Row b.Column"
            " b.CellProduct b.HasCell length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.FlagNameLength"
            " c.NumFlags c.HasDocument c.FlagSet"
            " length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.NumParameters"
            " d.FailureRate d.ExpectedFailures"
            " d.HasFailureModel length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.FaultNameLength"
            " e.NumBehaviors e.BehaviorAdded"
            " e.HasBehavior length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.FaultNameLength"
            " f.NumBehaviors f.BehaviorDeleted"
            " f.HasBehavior length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.FaultNameLength"
            " g.NumModels g.HasAssociatedModel"
            " g.ModelReturned length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.FaultNameLength"
            " h.NumBehaviors h.HasBehavior"
            " h.BehaviorReturned length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 7, 846201, 0, 0, 10,
             1, 1, 0, 0, 846202, 3, 2538606, 0, 13,
             1, 1, 0, 0, 8, 846203, 0, 0, 12,
             1, 1, 0, 0, 846204, 0.25, 211551, 0, 13,
             1, 1, 0, 0, 9, 846205, 0, 0, 11,
             1, 1, 0, 0, 9, 846206, 0, 0, 14,
             1, 1, 0, 0, 9, 846207, 0, 0, 15,
             1, 1, 0, 0, 9, 846208, 0, 0, 11],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=ChangeInformation(123,3);"
                " s=h.ChangeNameLength;",
                "h=ChangeInformation('',3);"
                " s=h.ChangeNameLength;",
                "h=ChangeInformation('a',-1);"
                " s=h.NumChanges;",
                "h=CellReference(0,4); s=h.CellProduct;",
                "h=CellReference(3,1.5);"
                " s=h.CellProduct;",
                "h=CellReference(3); s=h.CellProduct;",
                "h=DocumentFlag(123,2); s=h.NumFlags;",
                "h=DocumentFlag('a',-1); s=h.NumFlags;",
                "h=FailureModelParameters(-1,0.5);"
                " s=h.ExpectedFailures;",
                "h=FailureModelParameters(10,0);"
                " s=h.ExpectedFailures;",
                "h=FailureModelParameters(10,1.5);"
                " s=h.ExpectedFailures;",
                "h=addBehavior(123,2); s=h.NumBehaviors;",
                "h=addBehavior('a',1.5);"
                " s=h.NumBehaviors;",
                "h=deleteBehavior('a',-1);"
                " s=h.NumBehaviors;",
                "h=getAssociatedModel('',1);"
                " s=h.NumModels;",
                "h=getBehavior('a'); s=h.NumBehaviors;",
                "h=getBehavior('a',-2);"
                " s=h.NumBehaviors;",
                "h=Fault(0,4); s=h.Stored;",
                "h=Spreadsheet(2,-1); s=h.Stored;"):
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
            # step-842 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("FaultAnalyzer"),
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
                    len("FaultAnalyzer"),
                    1] + specific

        chg = "chg846x"
        flag = "flag846x"
        fault = "fault846x"

        for si, seed in enumerate((846, 1846, 2846)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 950000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                num_changes = 630000 + si * 1000 + case
                row = 720000 + si * 1000 + case
                col = 3 + case % 5
                num_flags = 640000 + si * 1000 + case
                num_params = 650000 + si * 1000 + case
                rate = 0.01 * (1 + case % 9)
                num_beh_add = 660000 + si * 1000 + case
                num_beh_del = 670000 + si * 1000 + case
                num_models = 680000 + si * 1000 + case
                num_beh_get = 690000 + si * 1000 + case
                want = (
                    basket(1, m, p, 1, "Fault",
                           "Create", [0, m])
                    + basket(2, m, p, 2, "Conditional",
                             "Create", [0, m])
                    + basket(3, m, p, 3, "Symbol",
                             "Define", [0, m])
                    + basket(4, m, p, 4, "CutSet",
                             "Analyze", [0, m])
                    + basket(5, m, p, 5, "Spreadsheet",
                             "Create", [0, m])
                    + basket(6, m, p, 6,
                             "SpreadsheetCell",
                             "Create", [0, m])
                    + basket(7, m, p, 7,
                             "SpreadsheetRow",
                             "Create", [0, m])
                    + basket(8, m, p, 8, "FailureModel",
                             "Create", [0, m])
                    + new_row(9, 2, len(chg),
                              num_changes, 2, [chg], 0,
                              "ChangeInfo",
                              [len(chg), num_changes,
                               0, 0])
                    + new_row(10, 2, row, col, 2, [], 0,
                              "CellReference",
                              [row, col, row * col, 0])
                    + new_row(11, 2, len(flag),
                              num_flags, 2, [flag], 0,
                              "DocumentFlag",
                              [len(flag), num_flags,
                               0, 0])
                    + new_row(12, 2, num_params, rate, 2,
                              [], 0, "FailureParams",
                              [num_params, rate,
                               num_params * rate, 0])
                    + new_row(13, 2, len(fault),
                              num_beh_add, 2, [fault], 0,
                              "AddBehavior",
                              [len(fault), num_beh_add,
                               0, 0])
                    + new_row(14, 2, len(fault),
                              num_beh_del, 2, [fault], 0,
                              "DeleteBehavior",
                              [len(fault), num_beh_del,
                               0, 0])
                    + new_row(15, 2, len(fault),
                              num_models, 2, [fault], 0,
                              "AssociatedModel",
                              [len(fault), num_models,
                               0, 0])
                    + new_row(16, 2, len(fault),
                              num_beh_get, 2, [fault], 0,
                              "GetBehavior",
                              [len(fault), num_beh_get,
                               0, 0]))
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasFaultInjection"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasFaultInModel a.NumElements",
                    "b.HasConditional b.NumConditions",
                    "c.HasSymbol c.NumSymbols",
                    "d.HasCutSet d.NumCutSets",
                    "e.HasSafetySpreadsheet e.NumSheets",
                    "f.HasSafetySpreadsheet f.NumCells",
                    "g.HasSafetySpreadsheet g.NumRows",
                    "h.HasFailureModel"
                    " h.NumFailureModes"]
                fields = " ".join(
                    ov.format(v=v) + " " + spec
                    for v, spec in zip("abcdefgh",
                                       specifics))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasFaultInjection"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.ChangeNameLength i.NumChanges"
                    " i.HasChangeRecord i.ModelChanged",
                    "j.Row j.Column j.CellProduct"
                    " j.HasCell",
                    "k.FlagNameLength k.NumFlags"
                    " k.HasDocument k.FlagSet",
                    "l.NumParameters l.FailureRate"
                    " l.ExpectedFailures"
                    " l.HasFailureModel",
                    "m.FaultNameLength m.NumBehaviors"
                    " m.BehaviorAdded m.HasBehavior",
                    "n.FaultNameLength n.NumBehaviors"
                    " n.BehaviorDeleted n.HasBehavior",
                    "o.FaultNameLength o.NumModels"
                    " o.HasAssociatedModel"
                    " o.ModelReturned",
                    "p.FaultNameLength p.NumBehaviors"
                    " p.HasBehavior p.BehaviorReturned"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=Fault({m},{p});"
                    f" b=Conditional({m},{p});"
                    f" c=Symbol({m},{p});"
                    f" d=CutSet({m},{p});"
                    f" e=Spreadsheet({m},{p});"
                    f" f=SpreadsheetCell({m},{p});"
                    f" g=SpreadsheetRow({m},{p});"
                    f" h=FailureModel({m},{p});"
                    f" i=ChangeInformation('{chg}',"
                    f"{num_changes});"
                    f" j=CellReference({row},{col});"
                    f" k=DocumentFlag('{flag}',"
                    f"{num_flags});"
                    f" l=FailureModelParameters"
                    f"({num_params},{rate!r});"
                    f" m=addBehavior('{fault}',"
                    f"{num_beh_add});"
                    f" n=deleteBehavior('{fault}',"
                    f"{num_beh_del});"
                    f" o=getAssociatedModel('{fault}',"
                    f"{num_models});"
                    f" p=getBehavior('{fault}',"
                    f"{num_beh_get});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz846 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=Fault(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_fault_modeling(self):
        e = env("h=Fault(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_conditional_symbol(self):
        e = env("h=Conditional(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_fault_tree(self):
        e = env("h=CutSet(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_safety_spreadsheet(self):
        e = env("h=Spreadsheet(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_fault_injection(self):
        e = env("h=FailureModel(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_model_syntax(self):
        e = env("h=Symbol(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=addBehavior('faultA',2);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
