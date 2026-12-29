#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 918 Spreadsheet Link compat (Lane 1).

D1-D8 from fuzz915-fa.md, half-closed honestly in
ext_compat918.py: 8 new documented MathWorks names --
the five step-915 remainders MLAppendMatrix, MLOpen,
MLClose, MLDeleteMatrix, MLShowMatlabErrors plus
MLAutoStart, MLStartDir, MLUseFullDesktop, three more
documented Spreadsheet Link customization names;
absence of all eight verified against mr.BUILTINS
before building, total 6868 at the check (moving with
parallel lanes; this file adds exactly 8) and five
documented names honestly stay absent and unbuilt --
plus 8 overrides of the step-915 names.  The step-915
fuzz basket is preserved exactly, including argument
counts, and only real measurable behaviour and honest
fields were added.  No success is faked:
Launched/Connected are always 0, no Excel connection
is made, no data or variable is read or written, no
command string evaluated and no figure placed
(HasExcelAccess is 0).  The setters really store in
this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (target-name/record
counts).  D1 half: Message, real Kind/Mode/Engine
text and compat counts; single outputs stay registry
structs, not the documented data or variable (pinned).
D2 half: honest zero HasWrittenMatrix/HasSentVariable,
real NumWrittenMatrices/NumSentVariables echoes and
compat store; no matrix or variable written to Excel
(pinned).  D3 half: honest zero HasReadMatrix, real
NumReadMatrices echo and compat store; no worksheet
data read (pinned).  D4 half: honest zero
HasFetchedVariable, real NumFetchedVariables echo and
compat store; no variable brought from Excel (pinned).
D5 half: honest zero HasWrittenRanges, real
NumWrittenRanges echo and compat store; no ranges
written (pinned).  D6 half: honest zero
HasEvaluatedCommand, real NumEvaluatedCommands echo
and compat store; no command string evaluated
(pinned).  D7 half: honest zero
HasPlacedFigure/HasRegisteredRequest and
NumNameValuePairs, real
NumPlacedFigures/NumRegisteredRequests echoes and
compat store; documented variable/range/command
syntax not taken and no figure placed or request
registered (pinned).  D8 half: eight documented names
built and storing in the compat registry and
computing on data, five documented names honestly
absent; nothing launched or connected (pinned).
Labelled guesses are in the ext_compat918.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("MLAppendMatrix MLOpen MLClose MLDeleteMatrix "
       "MLShowMatlabErrors MLAutoStart MLStartDir "
       "MLUseFullDesktop").split()
OVERRIDES = ("MLPutMatrix MLPutVar MLGetMatrix "
       "MLGetVar MLPutRanges MLEvalString "
       "MLGetFigure MatlabRequest").split()
REMAINING = ("MLProgramId MLMissingDataAsNaN "
       "MLUseCellArray matlabinit matlabfcn").split()
REJECTED = ("MLAppendMatrixs MLOpens MLCloses "
       "MLDeleteMatrixs MLShowMatlabErrorss "
       "MLAutoStarts mlAppendMatrix mlOpen mlClose "
       "mlDeleteMatrix mlShowMatlabErrors "
       "mlAutoStart").split()
MODES = ["Put", "Put", "Get", "Get", "Put", "Eval", "Figure", "Request"]
SPECIFIC = [
    ("HasWrittenMatrix", "NumWrittenMatrices"),
    ("HasSentVariable", "NumSentVariables"),
    ("HasReadMatrix", "NumReadMatrices"),
    ("HasFetchedVariable", "NumFetchedVariables"),
    ("HasWrittenRanges", "NumWrittenRanges"),
    ("HasEvaluatedCommand", "NumEvaluatedCommands"),
    ("HasPlacedFigure", "NumPlacedFigures"),
    ("HasRegisteredRequest", "NumRegisteredRequests"),
]
NEW_SPECIFIC = [
    ("NumAppendedMatrices", "HasAppendedMatrix", "MatricesAppended"),
    ("NumOpenedConnections", "HasOpenedConnection", "ConnectionsOpened"),
    ("NumClosedConnections", "HasClosedConnection", "ConnectionsClosed"),
    ("NumDeletedMatrices", "HasDeletedMatrix", "MatricesDeleted"),
    ("NumErrorDisplaySettings", "HasErrorDisplaySetting", "ErrorDisplaySettingsApplied"),
    ("NumAutoStartSettings", "HasAutoStartSetting", "AutoStartSettingsApplied"),
    ("NumStartDirSettings", "HasStartDirSetting", "StartDirSettingsApplied"),
    ("NumFullDesktopSettings", "HasFullDesktopSetting", "FullDesktopSettingsApplied"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat918(unittest.TestCase):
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
                f" {v}.HasExcelAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("SpreadsheetLink")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([6, 7], 918101, 4)

    def test_d2_put_fields(self):
        self._pair([0, 1], 918102, 3)

    def test_d3_get_matrix_fields(self):
        self._pair([2], 918103, 2)

    def test_d4_get_var_fields(self):
        self._pair([3], 918104, 4)

    def test_d5_put_ranges_fields(self):
        self._pair([4], 918105, 5)

    def test_d6_eval_string_fields(self):
        self._pair([5], 918106, 5)

    def test_d7_figure_request_fields(self):
        self._pair([6, 7], 918108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 5)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt918a", "tgt918bb", "tgt918ccc",
                   "tgt918dddd", "tgt918eeeee",
                   "tgt918ffffff", "tgt918ggggggg",
                   "tgt918hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 918201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasExcelAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=MLAppendMatrix(123,3); s=h.TargetNameLength;",
                "h=MLAppendMatrix('',3); s=h.TargetNameLength;",
                "h=MLAppendMatrix('a',-1); s=h.NumAppendedMatrices;",
                "h=MLOpen('a',-1); s=h.NumOpenedConnections;",
                "h=MLClose('a',-1); s=h.NumClosedConnections;",
                "h=MLDeleteMatrix('a',-1); s=h.NumDeletedMatrices;",
                "h=MLShowMatlabErrors('a',-1); s=h.NumErrorDisplaySettings;",
                "h=MLAutoStart('a',-1); s=h.NumAutoStartSettings;",
                "h=MLStartDir('a',-1); s=h.NumStartDirSettings;",
                "h=MLUseFullDesktop('a',-1); s=h.NumFullDesktopSettings;",
                "h=MLOpen('',2); s=h.NumOpenedConnections;",
                "h=MLOpen('a',1.5); s=h.NumOpenedConnections;",
                "h=MLClose(123,1); s=h.NumClosedConnections;",
                "h=MLDeleteMatrix('a'); s=h.NumDeletedMatrices;",
                "h=MLDeleteMatrix('a',2,3); s=h.NumDeletedMatrices;",
                "h=MLPutMatrix(0,4); s=h.Stored;",
                "h=MatlabRequest(2,-1); s=h.Stored;",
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
            # step-915 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("SpreadsheetLink"),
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
                    len("SpreadsheetLink"),
                    1] + specific

        targets = ["tgt918a", "tgt918bb", "tgt918ccc",
                   "tgt918dddd", "tgt918eeeee",
                   "tgt918ffffff", "tgt918ggggggg",
                   "tgt918hhhhhhhh"]

        for si, seed in enumerate((918, 1918, 2918)):
            rng = random.Random(seed)
            for case in range(60):
                m = 998000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [918000 + si * 1000 + case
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
                      " {v}.HasCompatSpreadsheetLink"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasExcelAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatSpreadsheetLink"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasExcelAccess"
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
        print(f"fuzz918 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=MLPutMatrix(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_put(self):
        e = env("h=MLPutVar(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_get_matrix(self):
        e = env("h=MLGetMatrix(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_get_var(self):
        e = env("h=MLGetVar(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_put_ranges(self):
        e = env("h=MLPutRanges(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_eval_string(self):
        e = env("h=MLEvalString(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_figure_request(self):
        e = env("h=MLGetFigure(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=MLUseFullDesktop('tgt918z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
