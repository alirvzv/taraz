#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 935 GPU Coder (Lane 2).

The nearest queued candidate, GPU Coder, had never been
built as a core; earlier steps rejected it with eight
plain documented names, all absent, because it did not
pass the threshold and left no remainder (codegen,
gpucoder, cudaMemoryManager, half, selectdata,
stencilfun, analyzeNetworkForCodegen, cnncodegen).
Recounting its plain documented names on the official
MathWorks GPU Coder pages -- kernel creation, deep
learning, performance and memory -- added three more:
gpuPerformanceAnalyzer, gpuprofile, freeUnusedMemory;
eleven plain documented names in all, verified against
mr.BUILTINS before building (total 6940 at check time,
moving with parallel lanes; this file adds exactly 8):
all eleven absent and none already present, passing
the threshold of eight and correcting the earlier
eight-with-no-remainder reading.  This step builds the
eight core names codegen, gpucoder, cudaMemoryManager,
half, selectdata, stencilfun, analyzeNetworkForCodegen,
cnncodegen.  Three more documented plain names remain
absent and unbuilt: gpuPerformanceAnalyzer, gpuprofile,
freeUnusedMemory.  Rejected queued candidates recorded
with their counts: Simulink Design Optimization four,
Motor Control Blockset zero, Simulink Check one,
Simulink Test seven, Vision HDL Toolbox four, Wireless
HDL Toolbox two, MATLAB Coder three and Simulink
Desktop Real-Time six absent plain documented names;
the fourteen later candidates of step 931 were already
built as cores.  Contracts from official MathWorks
documentation: codegen generates C or C++ code from
MATLAB code; gpucoder opens the GPU Coder app;
cudaMemoryManager queries memory usage by the shared
GPU memory manager for MEX functions; half constructs
a half-precision numeric object; selectdata selects
slices of arrays and generates CUDA code; stencilfun
generates CUDA code for stencil functions;
analyzeNetworkForCodegen analyzes a deep learning
network for code generation; cnncodegen generates code
for a deep learning network to target the ARM Mali GPU.
No real engine: no C, C++ or CUDA code is generated, no
app is opened, no GPU memory is queried or freed, no
half-precision object, kernel or network is built or
analyzed; Launched/Connected are always 0 and no
success is faked.  A real in-memory state/registry
core: each name really stores in this process's
registry (Stored 1; NumModels counts that dimension
pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz935-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("codegen gpucoder cudaMemoryManager half selectdata stencilfun analyzeNetworkForCodegen cnncodegen").split()
REJECTED = ("codegens gpucoders cudaMemoryManagers halfs selectdatas stencilfuns analyzeNetworkForCodegens cnncodegens codegenn gpucoderr halff stencilfunn").split()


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


class TestFuzz935(unittest.TestCase):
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
            "a=codegen(11,4); b=gpucoder(11,4); c=cudaMemoryManager(11,4); d=half(11,4); e=selectdata(11,4); f=stencilfun(11,4); g=analyzeNetworkForCodegen(11,4); h=cnncodegen(11,4);"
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
                "h=codegen(0,4); s=h.Stored;",
                "h=codegen(2); s=h.Stored;",
                "h=gpucoder(0,4); s=h.Stored;",
                "h=gpucoder(2.5,4); s=h.Stored;",
                "h=cudaMemoryManager(0,4); s=h.Stored;",
                "h=cudaMemoryManager([3 3],4); s=h.Stored;",
                "h=half(0,4); s=h.Stored;",
                "h=half(3,1,2); s=h.Stored;",
                "h=selectdata(0,4); s=h.Stored;",
                "h=selectdata(); s=h.Stored;",
                "h=stencilfun(0,4); s=h.Stored;",
                "h=stencilfun([2 2],4); s=h.Stored;",
                "h=analyzeNetworkForCodegen(0,4); s=h.Stored;",
                "h=analyzeNetworkForCodegen(2,4,5); s=h.Stored;",
                "h=cnncodegen(0,4); s=h.Stored;",
                "h=cnncodegen(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((935, 1935, 2935)):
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
                    f"a=codegen({m},{p});"
                    f" b=gpucoder({m},{p});"
                    f" c=cudaMemoryManager({m},{p});"
                    f" d=half({m},{p});"
                    f" e=selectdata({m},{p});"
                    f" f=stencilfun({m},{p});"
                    f" g=analyzeNetworkForCodegen({m},{p});"
                    f" h=cnncodegen({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz935 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=codegen(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_put(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=gpucoder(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_get(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=cudaMemoryManager(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_var(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=half(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_put_ranges(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=selectdata(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_eval_string(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=stencilfun(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_figure_request(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=analyzeNetworkForCodegen(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=cnncodegen(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
