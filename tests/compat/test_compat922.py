#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 922 Deep Learning HDL Toolbox compat (Lane 1).

D1-D8 from fuzz919-fa.md, half-closed honestly in
ext_compat922.py: 8 new documented MathWorks names from
the step-919 remainders -- loadInfoFromPlugin,
saveBitstreamInfoFile, getStatusRegisterList,
readStatusRegister, getExpectedPaddedInputData,
getUnpaddedOutputData, buildCalibrationBitstream,
deployCalibrationBitstream; absence of all eight verified
against mr.BUILTINS before building, total 6884 at the
check (moving with parallel lanes; this file adds exactly
8) and thirteen documented names honestly stay absent and
unbuilt -- plus 8 overrides of the step-919 names.  The
step-919 fuzz basket is preserved exactly, including
argument counts, and only real measurable behaviour and
honest fields were added.  No success is faked:
Launched/Connected are always 0, no network is quantized
or deployed to an FPGA, no SSH connection or bitstream
exists and no activation or estimate is read from hardware
(HasFPGAAccess is 0).  The setters really store in this
process's compat registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on their
inputs (target-name/record counts).  D1 half: Message,
real Kind/Mode/Engine text and compat counts; single
outputs stay registry structs, not the documented network
or options (pinned).  D2 half: honest zero
HasQuantizedNetwork/HasCreatedQuantizationOptions, real
NumQuantizedNetworks/NumQuantizationOptionSets echoes and
compat store; no network quantized (pinned).  D3 half:
honest zero HasDeployedNetwork, real
NumDeployedNetworks echo and compat store; no network
deployed to an FPGA board (pinned).  D4 half: honest zero
HasRetrievedActivations, real NumRetrievedActivations
echo and compat store; no intermediate layer result read
(pinned).  D5 half: honest zero HasValidatedConnection,
real NumValidatedConnections echo and compat store; no
SSH connection or bitstream validated (pinned).  D6 half:
honest zero HasRetrievedBuildInfo, real
NumRetrievedBuildInfos echo and compat store; no resource
utilization read (pinned).  D7 half: honest zero
HasEstimatedPerformance/HasEstimatedResources and
NumNameValuePairs, real
NumPerformanceEstimates/NumResourceEstimates echoes and
compat store; documented workflow/network/configuration
syntax not taken and no latency or resource estimated
(pinned).  D8 half: eight documented remainder names
built and storing in the compat registry and computing on
data, thirteen documented names honestly absent; nothing
launched or connected (pinned).  Labelled guesses are in
the ext_compat922.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("loadInfoFromPlugin saveBitstreamInfoFile "
       "getStatusRegisterList readStatusRegister "
       "getExpectedPaddedInputData "
       "getUnpaddedOutputData "
       "buildCalibrationBitstream "
       "deployCalibrationBitstream").split()
OVERRIDES = ("dlquantizer dlquantizationOptions deploy "
       "activations validateConnection getBuildInfo "
       "estimatePerformance estimateResources").split()
REMAINING = ("optimizeConfigurationForNetwork "
       "getModuleProperty setModuleProperty "
       "openCustomLayerModel registerCustomLayer "
       "verifyCustomLayerModel prepareNetwork calibrate "
       "validate getInt8ToSingleConversionExponent "
       "getSingleToInt8ConversionExponent resetState "
       "predictAndUpdateState").split()
REJECTED = ("loadInfoFromPlugins saveBitstreamInfoFiles "
       "getStatusRegisterLists readStatusRegisters "
       "getExpectedPaddedInputDatas "
       "getUnpaddedOutputDatas "
       "buildCalibrationBitstreams "
       "deployCalibrationBitstreams loadinfofromplugin "
       "readstatusregister getstatusregisterlist "
       "savebitstreaminfofile").split()
MODES = ["Quantize", "Options", "Deploy", "Activations",
         "Validate", "BuildInfo", "Performance",
         "Resources"]
SPECIFIC = [
    ("HasQuantizedNetwork", "NumQuantizedNetworks"),
    ("HasCreatedQuantizationOptions",
     "NumQuantizationOptionSets"),
    ("HasDeployedNetwork", "NumDeployedNetworks"),
    ("HasRetrievedActivations",
     "NumRetrievedActivations"),
    ("HasValidatedConnection",
     "NumValidatedConnections"),
    ("HasRetrievedBuildInfo",
     "NumRetrievedBuildInfos"),
    ("HasEstimatedPerformance",
     "NumPerformanceEstimates"),
    ("HasEstimatedResources",
     "NumResourceEstimates"),
]
NEW_SPECIFIC = [
    ("NumLoadedPluginInfos", "HasLoadedPluginInfo",
     "PluginInfosLoaded"),
    ("NumSavedBitstreamInfoFiles",
     "HasSavedBitstreamInfoFile",
     "BitstreamInfoFilesSaved"),
    ("NumStatusRegisterLists", "HasStatusRegisterList",
     "StatusRegisterListsRetrieved"),
    ("NumReadStatusRegisters", "HasReadStatusRegister",
     "StatusRegistersRead"),
    ("NumPaddedInputData", "HasPaddedInputData",
     "InputDataPadded"),
    ("NumUnpaddedOutputData", "HasUnpaddedOutputData",
     "OutputDataUnpadded"),
    ("NumBuiltCalibrationBitstreams",
     "HasBuiltCalibrationBitstream",
     "CalibrationBitstreamsBuilt"),
    ("NumDeployedCalibrationBitstreams",
     "HasDeployedCalibrationBitstream",
     "CalibrationBitstreamsDeployed"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat922(unittest.TestCase):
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
                f" {v}.HasFPGAAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("DeepLearningHDL")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([6, 7], 922101, 4)

    def test_d2_quantize_fields(self):
        self._pair([0, 1], 922102, 3)

    def test_d3_deploy_fields(self):
        self._pair([2], 922103, 2)

    def test_d4_activations_fields(self):
        self._pair([3], 922104, 4)

    def test_d5_validate_connection_fields(self):
        self._pair([4], 922105, 5)

    def test_d6_get_build_info_fields(self):
        self._pair([5], 922106, 5)

    def test_d7_estimate_fields(self):
        self._pair([6, 7], 922108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 13)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt922a", "tgt922bb", "tgt922ccc",
                   "tgt922dddd", "tgt922eeeee",
                   "tgt922ffffff", "tgt922ggggggg",
                   "tgt922hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 922201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasFPGAAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=loadInfoFromPlugin(123,3); s=h.TargetNameLength;",
                "h=loadInfoFromPlugin('',3); s=h.TargetNameLength;",
                "h=loadInfoFromPlugin('a',-1); s=h.NumLoadedPluginInfos;",
                "h=saveBitstreamInfoFile('a',-1); s=h.NumSavedBitstreamInfoFiles;",
                "h=getStatusRegisterList('a',-1); s=h.NumStatusRegisterLists;",
                "h=readStatusRegister('a',-1); s=h.NumReadStatusRegisters;",
                "h=getExpectedPaddedInputData('a',-1); s=h.NumPaddedInputData;",
                "h=getUnpaddedOutputData('a',-1); s=h.NumUnpaddedOutputData;",
                "h=buildCalibrationBitstream('a',-1); s=h.NumBuiltCalibrationBitstreams;",
                "h=deployCalibrationBitstream('a',-1); s=h.NumDeployedCalibrationBitstreams;",
                "h=saveBitstreamInfoFile('',2); s=h.NumSavedBitstreamInfoFiles;",
                "h=saveBitstreamInfoFile('a',1.5); s=h.NumSavedBitstreamInfoFiles;",
                "h=getStatusRegisterList(123,1); s=h.NumStatusRegisterLists;",
                "h=readStatusRegister('a'); s=h.NumReadStatusRegisters;",
                "h=readStatusRegister('a',2,3); s=h.NumReadStatusRegisters;",
                "h=dlquantizer(0,4); s=h.Stored;",
                "h=estimateResources(2,-1); s=h.Stored;",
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
            # step-919 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("DeepLearningHDL"),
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
                    len("DeepLearningHDL"),
                    1] + specific

        targets = ["tgt922a", "tgt922bb", "tgt922ccc",
                   "tgt922dddd", "tgt922eeeee",
                   "tgt922ffffff", "tgt922ggggggg",
                   "tgt922hhhhhhhh"]

        for si, seed in enumerate((922, 1922, 2922)):
            rng = random.Random(seed)
            for case in range(60):
                m = 997000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [922000 + si * 1000 + case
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
                      " {v}.HasCompatDeepLearningHDL"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasFPGAAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatDeepLearningHDL"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasFPGAAccess"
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
        print(f"fuzz922 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=dlquantizer(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_quantize(self):
        e = env("h=dlquantizationOptions(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_deploy(self):
        e = env("h=deploy(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_activations(self):
        e = env("h=activations(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_validate_connection(self):
        e = env("h=validateConnection(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_get_build_info(self):
        e = env("h=getBuildInfo(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_estimate(self):
        e = env("h=estimatePerformance(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=deployCalibrationBitstream('tgt922z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
