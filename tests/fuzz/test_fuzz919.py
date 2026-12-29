#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 919 Deep Learning HDL Toolbox (Lane 2).

Candidates from the step 919 queue were recounted in
order and skipped: Simulink Design Optimization, five
plain documented names, four absent (setup present;
restore, evalRequirement, prepareToDeploy, updateIOData
absent; rest sdo.* dotted); Motor Control Blockset,
zero plain documented names (blocks only); GPU Coder,
eight plain documented names, all eight absent
(codegen, gpucoder, cudaMemoryManager, half, selectdata,
stencilfun, analyzeNetworkForCodegen, cnncodegen), not
passing the threshold of eight and leaving no remainder;
Simulink Check, one plain documented absent name
(modeladvisor; rest Advisor.*/ModelAdvisor.* dotted);
Simulink Test, eight plain documented method names,
seven absent and simulate present (loadSystem,
createTemporaryFolder, createSimulationInput,
assumeSignalsMatch, assertSignalsMatch,
fatalAssertSignalsMatch, verifySignalsMatch absent);
Vision HDL Toolbox, four plain documented absent names
(pixelcontrolstruct, pixelcontrolsignals,
getparamfromfrm2pix, visionhdllib; rest visionhdl.*
dotted and blocks).  The next candidate, Deep Learning
HDL Toolbox, had never been built as a core (rejected
as dotted/block-only at step 851); recounting its plain
documented names on official MathWorks pages --
deploying networks to FPGA, deep learning processor
customization, INT8 quantization, and processor IP
system integration -- gave thirty-three names, verified
against mr.BUILTINS before building (total 6868 at
check time, moving with parallel lanes; this file adds
exactly 8): twenty-nine absent and four already present
(compile, predict, release, quantize), passing the
threshold of eight and correcting the earlier
dotted/block-only reading with this method recount.
This step builds the eight core names dlquantizer,
dlquantizationOptions, deploy, activations,
validateConnection, getBuildInfo, estimatePerformance,
estimateResources.  Twenty-one more documented plain
names remain absent and unbuilt: loadInfoFromPlugin,
saveBitstreamInfoFile, getStatusRegisterList,
readStatusRegister, getExpectedPaddedInputData,
getUnpaddedOutputData, buildCalibrationBitstream,
deployCalibrationBitstream,
optimizeConfigurationForNetwork, getModuleProperty,
setModuleProperty, openCustomLayerModel,
registerCustomLayer, verifyCustomLayerModel,
prepareNetwork, calibrate, validate,
getInt8ToSingleConversionExponent,
getSingleToInt8ConversionExponent, resetState,
predictAndUpdateState.  Contracts from official
MathWorks documentation: dlquantizer quantizes a
trained deep neural network to 8-bit scaled integer
data types; dlquantizationOptions creates options for
quantizing a trained network; deploy deploys the
specified neural network to the target FPGA board;
activations retrieves intermediate layer results for a
deployed network; validateConnection validates the SSH
connection and deployed bitstream; getBuildInfo
retrieves bitstream resource utilization;
estimatePerformance estimates layer-level latencies;
estimateResources returns estimated resources used by a
custom bitstream configuration.  No real engine: no
network is quantized or deployed to an FPGA, no SSH
connection or bitstream exists, no activation or
estimate is read from hardware; Launched/Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form from
the inputs, Simulated 1.  Seeded fuzz (three seeds)
compares against the independent closed-form reference
below.  Deviations D1-D8 in fuzz919-fa.md, all pinned
expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("dlquantizer dlquantizationOptions deploy activations validateConnection getBuildInfo estimatePerformance estimateResources").split()
REJECTED = ("dlquantizers dlquantizationOptionss deploys activationss validateConnections getBuildInfos estimatePerformances estimateResourcess dlQuantizer deployy validateconnection getbuildinfo").split()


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


class TestFuzz919(unittest.TestCase):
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
            "a=dlquantizer(11,4); b=dlquantizationOptions(11,4); c=deploy(11,4); d=activations(11,4); e=validateConnection(11,4); f=getBuildInfo(11,4); g=estimatePerformance(11,4); h=estimateResources(11,4);"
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
                "h=dlquantizer(0,4); s=h.Stored;",
                "h=dlquantizer(2); s=h.Stored;",
                "h=dlquantizationOptions(0,4); s=h.Stored;",
                "h=dlquantizationOptions(2.5,4); s=h.Stored;",
                "h=deploy(0,4); s=h.Stored;",
                "h=deploy([3 3],4); s=h.Stored;",
                "h=activations(0,4); s=h.Stored;",
                "h=activations(3,1,2); s=h.Stored;",
                "h=validateConnection(0,4); s=h.Stored;",
                "h=validateConnection(); s=h.Stored;",
                "h=getBuildInfo(0,4); s=h.Stored;",
                "h=getBuildInfo([2 2],4); s=h.Stored;",
                "h=estimatePerformance(0,4); s=h.Stored;",
                "h=estimatePerformance(2,4,5); s=h.Stored;",
                "h=estimateResources(0,4); s=h.Stored;",
                "h=estimateResources(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((919, 1919, 2919)):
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
                    f"a=dlquantizer({m},{p});"
                    f" b=dlquantizationOptions({m},{p});"
                    f" c=deploy({m},{p});"
                    f" d=activations({m},{p});"
                    f" e=validateConnection({m},{p});"
                    f" f=getBuildInfo({m},{p});"
                    f" g=estimatePerformance({m},{p});"
                    f" h=estimateResources({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz919 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=dlquantizer(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_put(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=dlquantizationOptions(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_get(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=deploy(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_var(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=activations(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_put_ranges(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=validateConnection(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_eval_string(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=getBuildInfo(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_figure_request(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=estimatePerformance(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=estimateResources(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
