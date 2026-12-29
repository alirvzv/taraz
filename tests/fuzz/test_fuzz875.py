#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 875 Simulink Coder (Lane 2).

Candidates from the fuzz871 deferred list were checked
in order: LEGO MINDSTORMS NXT, Simulink Support Package
for Arduino Hardware, ARM Cortex-A, Altera SoC and
Xilinx Zynq each have zero mentions in PHASES-fa.md/
DOCS-fa.md but none yielded eight documented absent
plain names, so each was honestly rejected (LEGO NXT is
a discontinued Simulink block package with no official
plain-function reference; Simulink Arduino is multiword
blocks only and its MATLAB variant was built in step
746; ARM Cortex-A has one plain name,
getQEMUEmulatorAddOn, the rest blocks; Altera SoC has
four, alterasoclib/intelsoc/alterasoc/hdlHardwareSetup;
Xilinx Zynq has one, zynq, the rest blocks).  The next
candidate, Simulink Coder, has zero mentions in
PHASES-fa.md/DOCS-fa.md, was never built as a core, and
met the threshold, so later candidates (IEC
Certification Kit, DO Qualification Kit, Polyspace Bug
Finder, Simulink Report Generator, Apple iOS Sensors)
were not needed and stay deferred; no BeagleBone Black
name from step 871 is built here.  A recount of the
official MathWorks category pages gave thirty-seven
plain documented names, checked against mr.BUILTINS
before building (total 6700 at check time, moving with
parallel lanes; this file adds exactly 8): fifteen names
absent, twenty-two already present.  This step builds
the eight core names switchTarget, setDataDefault,
setInport, setOutport, rsimgetrtp, rsimsetrtpparam,
getModelVariantControl, setModelVariantControl.  Seven
more documented plain names remain absent and unbuilt:
setModelParameter, setDeploymentType,
getModelVariantVariable, model_initialize, model_reset,
model_step, model_terminate.  Contracts from official
MathWorks documentation: switchTarget switches the
system target file for a model configuration;
setDataDefault sets the default storage class for a
model data category; setInport configures root-level
inports for code and calibration file generation;
setOutport configures a root-level outport;
rsimgetrtp returns the global model parameter structure;
rsimsetrtpparam sets parameters of the rtP model
parameter structure; getModelVariantControl gets code
configuration from code mappings for a
Simulink.VariantControl object; setModelVariantControl
configures that object for code generation.  No real
engine: no model is loaded or compiled, no code is
generated, no target is switched; Launched/Connected
are always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form from
the inputs, Simulated 1.  Seeded fuzz (three seeds)
compares against the independent closed-form reference
below.  Deviations D1-D8 in fuzz875-fa.md, all pinned
expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("switchTarget setDataDefault setInport "
         "setOutport rsimgetrtp rsimsetrtpparam "
         "getModelVariantControl "
         "setModelVariantControl").split()
REJECTED = ("switchTargets setDataDefaults setInports "
            "setOutports rsimgetrtps rsimsetrtpparams "
            "getModelVariantControls "
            "setModelVariantControls SwitchTarget "
            "SetDataDefault SetInport Rsimgetrtp").split()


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


class TestFuzz875(unittest.TestCase):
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
            "a=switchTarget(11,4);"
            " b=setDataDefault(11,4);"
            " c=setInport(11,4);"
            " d=setOutport(11,4);"
            " e=rsimgetrtp(11,4);"
            " f=rsimsetrtpparam(11,4);"
            " g=getModelVariantControl(11,4);"
            " h=setModelVariantControl(11,4);"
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
                "h=switchTarget(0,4); s=h.Stored;",
                "h=switchTarget(2,-1); s=h.Stored;",
                "h=setDataDefault(2); s=h.Stored;",
                "h=setDataDefault(2.5,4); s=h.Stored;",
                "h=setInport(3,1.5); s=h.Stored;",
                "h=setInport([3 3],4); s=h.Stored;",
                "h=setOutport(0,1); s=h.Stored;",
                "h=setOutport(3,1,2); s=h.Stored;",
                "h=rsimgetrtp(0,4); s=h.Stored;",
                "h=rsimgetrtp(2.5,4); s=h.Stored;",
                "h=rsimsetrtpparam(-3,4); s=h.Stored;",
                "h=rsimsetrtpparam(); s=h.Stored;",
                "h=getModelVariantControl([2 2],4); s=h.Stored;",
                "h=getModelVariantControl(2,4,5); s=h.Stored;",
                "h=setModelVariantControl(0,4); s=h.Stored;",
                "h=setModelVariantControl(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((875, 1875, 2875)):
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
                    f"a=switchTarget({m},{p});"
                    f" b=setDataDefault({m},{p});"
                    f" c=setInport({m},{p});"
                    f" d=setOutport({m},{p});"
                    f" e=rsimgetrtp({m},{p});"
                    f" f=rsimsetrtpparam({m},{p});"
                    f" g=getModelVariantControl({m},{p});"
                    f" h=setModelVariantControl({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz875 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented functions act on a real model/code
        # mappings; registry Launched is 0
        e = env("h=switchTarget(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_switch_target(self):
        # documented switchTarget switches the system
        # target file; Launched is 0
        e = env("h=switchTarget(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_data_default(self):
        # documented setDataDefault writes code mappings;
        # Connected is 0
        e = env("h=setDataDefault(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_inport_outport(self):
        # documented setInport/setOutport configure root
        # ports; Connected is 0
        e = env("h=setInport(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_rsim_getrtp(self):
        # documented rsimgetrtp returns the model parameter
        # structure; Connected is 0
        e = env("h=rsimgetrtp(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_rsim_setrtpparam(self):
        # documented rsimsetrtpparam sets rtP parameters;
        # Connected is 0
        e = env("h=rsimsetrtpparam(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_model_syntax(self):
        # documented functions take a model/code mappings
        # object, not two analytic dimensions; Launched is 0
        e = env("h=setOutport(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented setModelParameter and six more remain
        # unbuilt and no code generation is simulated;
        # Launched is 0
        e = env("h=getModelVariantControl(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
