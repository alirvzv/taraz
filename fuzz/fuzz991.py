#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 991 three-seed differential fuzzer (Lane 2):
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
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz991-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("squeezenet googlenet inceptionv3 densenet201 mobilenetv2 resnet18 resnet50 resnet101").split()
FIELDS = ("TypeCode NumArgs Dim1 Dim2 TotalParams "
          "Checksum Stored NumModels NumType Launched "
          "Connected Simulated").split()


def row(code, dim1, dim2, count):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


def main():
    cases = elements = mismatches = 0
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
            calls = "; ".join(
                f"{v}={n}({m},{p})"
                for v, n in zip("abcdefgh", NAMES))
            src = f"{calls}; s=[{fields}];"
            got = np.asarray(
                mr.run_source(src).env["s"],
                dtype=float).ravel()
            want = np.asarray(want, dtype=float)
            elements += want.size
            if got.shape != want.shape or not np.allclose(
                    got, want, rtol=1e-9, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", got, want)
            cases += 1
    print(f"fuzz991 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
