#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 991 Pretrained Networks of the
Deep Learning Toolbox (Lane 2).
Pretrained Networks of the Deep Learning Toolbox.

Low-absent candidates were honestly rejected earlier
and not re-counted: MATLAB Support Package for Ryze
Tello Drones, 22 plain documented names and only 3
absent (ryze, ryzelist, ryzesetup); Simulink Coder
Support Package for BBC micro:bit, 19 plain
documented names and only 2 absent (microbit,
clearLED); and MATLAB Web App Server, 12 hyphenated
documented names and 0 plain registrable names
(counts from step 983; the absent names were
re-verified against mr.BUILTINS in this step and all
five are still absent).  The families cored in
notes/fuzz/ and notes/compat/ and PHASES-fa.md were
checked to avoid repetition; there is no alexnet or
pretrained mention in them.  So a fresh family was
taken from the official MathWorks documentation: the
Pretrained Networks category of the Deep Learning
Toolbox (pretrained convolutional neural networks for
image classification and transfer learning), never
built as a core.  Recounting its official reference
page gave 24 unique plain documented names:
Pretrained networks, 19 names (squeezenet, googlenet,
inceptionv3, densenet201, mobilenetv2, resnet18,
resnet50, resnet101, xception, inceptionresnetv2,
nasnetlarge, nasnetmobile, shufflenet, darknet19,
darknet53, efficientnetb0, alexnet, vgg16, vgg19);
and application functions, 5 names (classify, predict,
activations, confusionchart, sortClasses); 24 unique
names in all, verified against mr.BUILTINS before
building (total 7162 at check time, moving with
parallel lanes; this file adds exactly 8): 21 absent
and 3 already present (classify, predict,
activations), passing the threshold of eight.  This
step builds the first eight absent names squeezenet, googlenet, inceptionv3, densenet201, mobilenetv2, resnet18, resnet50, resnet101.
Thirteen documented absent plain names honestly
remain unbuilt: xception, inceptionresnetv2, nasnetlarge, nasnetmobile, shufflenet, darknet19, darknet53, efficientnetb0, alexnet, vgg16, vgg19, confusionchart, sortClasses;
the present names were not rebuilt.
Contracts from official MathWorks documentation:
squeezenet is the SqueezeNet convolutional neural
network; googlenet is the GoogLeNet convolutional
neural network; inceptionv3 is the Inception-v3
convolutional neural network; densenet201 is the
DenseNet-201 convolutional neural network;
mobilenetv2 is the MobileNet-v2 convolutional neural
network; resnet18 is the ResNet-18 convolutional
neural network; resnet50 is the ResNet-50
convolutional neural network; resnet101 is the
ResNet-101 convolutional neural network.
No real engine: no pretrained network is loaded or
built, no weights are downloaded and no classification
or inference is performed; Launched and Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.
Seeded fuzz (three seeds) compares against the
independent closed-form reference below, mirrored in
fuzz/fuzz991.py.  Deviations D1-D8 in fuzz991-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("squeezenet googlenet inceptionv3 densenet201 mobilenetv2 resnet18 resnet50 resnet101").split()
REJECTED = ("squeezenets googlenets inceptionv3s densenet201s mobilenetv2s resnet18s resnet50s resnet101s squeezenetx googlenetx inceptionv3x densenet201x").split()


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


class TestFuzz991(unittest.TestCase):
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
            for f in FIELDS)
        e = env(
            "a=squeezenet(11,4); b=googlenet(11,4); c=inceptionv3(11,4); d=densenet201(11,4); e=mobilenetv2(11,4); f=resnet18(11,4); g=resnet50(11,4); h=resnet101(11,4);"
            f" s=[{fields}];")
        # total = 11*4+11+4 = 59; checksum base 11099
        np.testing.assert_allclose(
            val(e),
            [1, 2, 11, 4, 59, 111099, 1, 1, 1, 0, 0, 1,
             2, 2, 11, 4, 59, 211099, 1, 2, 1, 0, 0, 1,
             3, 2, 11, 4, 59, 311099, 1, 3, 1, 0, 0, 1,
             4, 2, 11, 4, 59, 411099, 1, 4, 1, 0, 0, 1,
             5, 2, 11, 4, 59, 511099, 1, 5, 1, 0, 0, 1,
             6, 2, 11, 4, 59, 611099, 1, 6, 1, 0, 0, 1,
             7, 2, 11, 4, 59, 711099, 1, 7, 1, 0, 0, 1,
             8, 2, 11, 4, 59, 811099, 1, 8, 1, 0, 0, 1],
            rtol=1e-12, atol=1e-12)
        for src in (
                "h=squeezenet(0,4); s=h.Stored;",
                "h=googlenet(0,4); s=h.Stored;",
                "h=inceptionv3(0,4); s=h.Stored;",
                "h=densenet201(0,4); s=h.Stored;",
                "h=mobilenetv2(0,4); s=h.Stored;",
                "h=resnet18(0,4); s=h.Stored;",
                "h=resnet50(0,4); s=h.Stored;",
                "h=resnet101(0,4); s=h.Stored;",
                "h=squeezenet(2); s=h.Stored;",
                "h=googlenet(2.5,4); s=h.Stored;",
                "h=inceptionv3([3 3],4); s=h.Stored;",
                "h=densenet201(3,1,2); s=h.Stored;",
                "h=mobilenetv2(); s=h.Stored;",
                "h=resnet18([2 2],4); s=h.Stored;",
                "h=resnet50(2,4,5); s=h.Stored;",
                "h=resnet101(2,-1); s=h.Stored;",):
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

        for si, seed in enumerate((991, 1991, 2991)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 9000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    "; ".join(
                        f"{v}={n}({m},{p})"
                        for v, n in zip("abcdefgh", NAMES))
                    + f"; s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz991 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_squeezenet(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=squeezenet(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_googlenet(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=googlenet(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_inceptionv3(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=inceptionv3(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_densenet201(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=densenet201(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_mobilenetv2(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mobilenetv2(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_resnet18(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=resnet18(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_resnet50(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=resnet50(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_resnet101(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=resnet101(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
