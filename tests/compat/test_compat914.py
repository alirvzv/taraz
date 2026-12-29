#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 914 SoC Blockset compat (Lane 1).

D1-D8 from fuzz911-fa.md, half-closed honestly in
ext_compat914.py: 8 new documented MathWorks names --
the seven step-911 remainders socWriteSDCardImage,
socHardwareUsage, socTaskTimes, socHardwareBoard,
socIPCore, socModelCreator, soc_blockset_profile plus
socMemoryProfiler, another documented SoC Blockset
name; absence of all eight verified against
mr.BUILTINS before building, total 6852 at the check
(moving with parallel lanes; this file adds exactly
8) and six documented names honestly stay absent and
unbuilt -- plus 8 overrides of the step-911 names.
The step-911 fuzz basket is preserved exactly,
including argument counts, and only real measurable
behaviour and honest fields were added.  No success
is faked: Launched/Connected are always 0, no model
is analyzed, created, or executed on a board, no
report or reference design exported and no SD card
image written (HasSoCAccess is 0).  The setters
really store in this process's compat registry
(Stored 1, NumCompatSettings, TotalNumModels) and
the new names really compute on their inputs
(target-name/record counts).  D1 half: Message, real
Kind/Mode/Engine text and compat counts; single
outputs stay registry structs, not the documented
model or report (pinned).  D2 half: honest zero
HasModelOperationEstimate/
HasFunctionOperationEstimate, real
NumModelOperationEstimates/
NumFunctionOperationEstimates echoes and compat
store; no operation count estimated (pinned).  D3
half: honest zero HasOpenedAlgorithmReport, real
NumOpenedAlgorithmReports echo and compat store; no
report opened (pinned).  D4 half: honest zero
HasExportedReferenceDesign, real
NumExportedReferenceDesigns echo and compat store;
no reference design exported (pinned).  D5 half:
honest zero HasTaskSchedulabilityResult, real
NumTaskSchedulabilityResults echo and compat store;
no schedulability determined (pinned).  D6 half:
honest zero HasCreatedSkeletonModel, real
NumCreatedSkeletonModels echo and compat store; no
skeleton model created (pinned).  D7 half: honest
zero HasBuiltBoardModel/HasSDCardImagePath and
NumNameValuePairs, real NumBuiltBoardModels/
NumSDCardImagePaths echoes and compat store;
documented model/function/board syntax not taken and
nothing built or executed on a board (pinned).  D8
half: eight documented names built and storing in
the compat registry and computing on data, six
documented names honestly absent; nothing launched
or connected (pinned).  Labelled guesses are in the
ext_compat914.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("socWriteSDCardImage socHardwareUsage "
       "socTaskTimes socHardwareBoard socIPCore "
       "socModelCreator soc_blockset_profile "
       "socMemoryProfiler").split()
OVERRIDES = ("socModelAnalyzer socFunctionAnalyzer "
       "socAlgorithmAnalyzerReport "
       "socExportReferenceDesign "
       "socTaskSchedulability socCreateModel "
       "socModelBuilder socSDCardImage").split()
REMAINING = ("socAXIManager socFileReader "
       "xilinxsoclib socAXIMaster zynqlib "
       "xilinxsoc").split()
REJECTED = ("socWriteSDCardImages socHardwareUsages "
       "socHardwareBoards socIPCores socModelCreators "
       "socMemoryProfilers SocWriteSDCardImage "
       "SocHardwareUsage SocTaskTimes SocHardwareBoard "
       "SocIPCore SocModelCreator").split()
MODES = ["Analyze", "Analyze", "Report", "Export", "Schedule", "Create", "Build", "Image"]
SPECIFIC = [
    ("HasModelOperationEstimate", "NumModelOperationEstimates"),
    ("HasFunctionOperationEstimate", "NumFunctionOperationEstimates"),
    ("HasOpenedAlgorithmReport", "NumOpenedAlgorithmReports"),
    ("HasExportedReferenceDesign", "NumExportedReferenceDesigns"),
    ("HasTaskSchedulabilityResult", "NumTaskSchedulabilityResults"),
    ("HasCreatedSkeletonModel", "NumCreatedSkeletonModels"),
    ("HasBuiltBoardModel", "NumBuiltBoardModels"),
    ("HasSDCardImagePath", "NumSDCardImagePaths"),
]
NEW_SPECIFIC = [
    ("NumWrittenSDCardImages", "HasWrittenSDCardImage", "SDCardImagesWritten"),
    ("NumHardwareUsageReports", "HasHardwareUsageReport", "HardwareUsageReportsGenerated"),
    ("NumTaskTimeHistograms", "HasTaskTimeHistogram", "TaskTimeHistogramsPlotted"),
    ("NumHardwareBoardConnections", "HasHardwareBoardConnection", "HardwareBoardConnectionsOpened"),
    ("NumIPCoreObjects", "HasIPCoreObject", "IPCoreObjectsCreated"),
    ("NumCreatedSoCModels", "HasCreatedSoCModel", "SoCModelsCreated"),
    ("NumSoCBlocksetProfiles", "HasSoCBlocksetProfile", "SoCBlocksetProfilesLoaded"),
    ("NumMemoryProfiles", "HasMemoryProfile", "MemoryProfilesRetrieved"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat914(unittest.TestCase):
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
                f" {v}.HasSoCAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("SoCBlockset")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([6, 7], 914101, 4)

    def test_d2_operation_estimate_fields(self):
        self._pair([0, 1], 914102, 3)

    def test_d3_report_fields(self):
        self._pair([2], 914103, 2)

    def test_d4_reference_design_fields(self):
        self._pair([3], 914104, 4)

    def test_d5_schedulability_fields(self):
        self._pair([4], 914105, 5)

    def test_d6_model_creation_fields(self):
        self._pair([5], 914106, 5)

    def test_d7_board_and_name_value_fields(self):
        self._pair([6, 7], 914108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 6)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt914a", "tgt914bb", "tgt914ccc",
                   "tgt914dddd", "tgt914eeeee",
                   "tgt914ffffff", "tgt914ggggggg",
                   "tgt914hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 914201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasSoCAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=socWriteSDCardImage(123,3); s=h.TargetNameLength;",
                "h=socWriteSDCardImage('',3); s=h.TargetNameLength;",
                "h=socWriteSDCardImage('a',-1); s=h.NumWrittenSDCardImages;",
                "h=socHardwareUsage('a',-1); s=h.NumHardwareUsageReports;",
                "h=socTaskTimes('a',-1); s=h.NumTaskTimeHistograms;",
                "h=socHardwareBoard('a',-1); s=h.NumHardwareBoardConnections;",
                "h=socIPCore('a',-1); s=h.NumIPCoreObjects;",
                "h=socModelCreator('a',-1); s=h.NumCreatedSoCModels;",
                "h=soc_blockset_profile('a',-1); s=h.NumSoCBlocksetProfiles;",
                "h=socMemoryProfiler('a',-1); s=h.NumMemoryProfiles;",
                "h=socHardwareUsage('',2); s=h.NumHardwareUsageReports;",
                "h=socHardwareUsage('a',1.5); s=h.NumHardwareUsageReports;",
                "h=socTaskTimes(123,1); s=h.NumTaskTimeHistograms;",
                "h=socHardwareBoard('a'); s=h.NumHardwareBoardConnections;",
                "h=socHardwareBoard('a',2,3); s=h.NumHardwareBoardConnections;",
                "h=socModelAnalyzer(0,4); s=h.Stored;",
                "h=socSDCardImage(2,-1); s=h.Stored;",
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
            # step-911 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("SoCBlockset"),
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
                    len("SoCBlockset"),
                    1] + specific

        targets = ["tgt914a", "tgt914bb", "tgt914ccc",
                   "tgt914dddd", "tgt914eeeee",
                   "tgt914ffffff", "tgt914ggggggg",
                   "tgt914hhhhhhhh"]

        for si, seed in enumerate((914, 1914, 2914)):
            rng = random.Random(seed)
            for case in range(60):
                m = 998000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [914000 + si * 1000 + case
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
                      " {v}.HasCompatSoC"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasSoCAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatSoC"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasSoCAccess"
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
        print(f"fuzz914 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=socModelAnalyzer(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_operation_estimate(self):
        e = env("h=socFunctionAnalyzer(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_report(self):
        e = env("h=socAlgorithmAnalyzerReport(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_reference_design(self):
        e = env("h=socExportReferenceDesign(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_schedulability(self):
        e = env("h=socTaskSchedulability(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_model_creation(self):
        e = env("h=socCreateModel(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_board_execution(self):
        e = env("h=socModelBuilder(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=socMemoryProfiler('tgt914z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
