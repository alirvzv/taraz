#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 899 System Composer (Lane 2).

Given candidates were checked in order and all four
honestly set aside: Vehicle Dynamics Blockset was
rejected at step 895 with nine plain documented names
checked and eight absent; Simulink Real-Time already
has a built core (its cat is in ext_fuzz798 and
ext_compat801); Motor Control Blockset was rejected at
step 891 with six documented names all mcb.* dotted
and zero plain names; Powertrain Blockset was rejected
at step 726 because it gave no twenty fresh plain
documented names and is almost entirely Simulink
blocks.  The next candidate, System Composer, was
never built as a core (no cat for it in ext/; its only
PHASES-fa.md mention is once, at step 674 as a dotted
candidate, and zero in DOCS-fa.md) and a recount of
its plain method names on the official MathWorks
Author Architecture Models page gave thirty-six plain
names, checked against mr.BUILTINS before building
(total 6796 at check time, moving with parallel lanes;
this file adds exactly 8): thirty absent, six already
present, so it passed the sixteen threshold and the
earlier all-dotted assumption was corrected by this
recount.  This step builds the eight core names
createArchitectureModel, createArchitectureSubsystem,
inlineComponent, smartConnect, getUnconnectedPorts,
getQualifiedName, addParameter, resetToDefault.
Twenty-two more documented plain names remain absent
and unbuilt: linkToModel, addComponent, getComponent,
addPort, getPort, getConnectorTo, setName, getShown,
setShown, getSmartConnectPolicy,
setSmartConnectPolicy, IsAdapterComponent,
setMaskImage, destroy, getParameter,
getParameterPromotedFrom, getEvaluatedParameterValue,
getParameterNames, getParameterValue,
setParameterValue, setUnit, resetParameterToDefault.
Contracts from official MathWorks documentation:
createArchitectureModel creates an architecture model
from a component; createArchitectureSubsystem creates
an architecture subsystem from a component;
inlineComponent removes reference architecture or
behavior from a component; smartConnect auto-connects
select components using port names or a custom policy;
getUnconnectedPorts gets unconnected ports;
getQualifiedName gets a model element qualified name;
addParameter adds a parameter to an architecture;
resetToDefault resets a parameter value to default.
No real engine: no architecture model is built, no
component or port is connected; Launched/Connected
are always 0 and no success is faked.  A real
in-memory state/registry core: each name really stores
in this process's registry (Stored 1; NumModels counts
that dimension pair, NumType that type for the pair)
and TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz899-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("createArchitectureModel createArchitectureSubsystem inlineComponent smartConnect getUnconnectedPorts getQualifiedName addParameter resetToDefault").split()
REJECTED = ("createArchitectureModels createArchitectureSubsystems inlineComponents smartConnects CreateArchitectureModel CreateArchitectureSubsystem InlineComponent SmartConnect GetUnconnectedPorts GetQualifiedName AddParameter ResetToDefault").split()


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


class TestFuzz899(unittest.TestCase):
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
            "a=createArchitectureModel(11,4); b=createArchitectureSubsystem(11,4); c=inlineComponent(11,4); d=smartConnect(11,4); e=getUnconnectedPorts(11,4); f=getQualifiedName(11,4); g=addParameter(11,4); h=resetToDefault(11,4);"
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
                "h=createArchitectureModel(0,4); s=h.Stored;",
                "h=createArchitectureModel(2); s=h.Stored;",
                "h=createArchitectureSubsystem(0,4); s=h.Stored;",
                "h=createArchitectureSubsystem(2.5,4); s=h.Stored;",
                "h=inlineComponent(0,4); s=h.Stored;",
                "h=inlineComponent([3 3],4); s=h.Stored;",
                "h=smartConnect(0,4); s=h.Stored;",
                "h=smartConnect(3,1,2); s=h.Stored;",
                "h=getUnconnectedPorts(0,4); s=h.Stored;",
                "h=getUnconnectedPorts(); s=h.Stored;",
                "h=getQualifiedName(0,4); s=h.Stored;",
                "h=getQualifiedName([2 2],4); s=h.Stored;",
                "h=addParameter(0,4); s=h.Stored;",
                "h=addParameter(2,4,5); s=h.Stored;",
                "h=resetToDefault(0,4); s=h.Stored;",
                "h=resetToDefault(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((899, 1899, 2899)):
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
                    f"a=createArchitectureModel({m},{p});"
                    f" b=createArchitectureSubsystem({m},{p});"
                    f" c=inlineComponent({m},{p});"
                    f" d=smartConnect({m},{p});"
                    f" e=getUnconnectedPorts({m},{p});"
                    f" f=getQualifiedName({m},{p});"
                    f" g=addParameter({m},{p});"
                    f" h=resetToDefault({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz899 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented functions build real architecture
        # models; registry Launched is 0
        e = env("h=createArchitectureModel(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_create_model(self):
        # documented createArchitectureModel builds an
        # architecture model; Launched is 0
        e = env("h=createArchitectureModel(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_create_subsystem(self):
        # documented createArchitectureSubsystem builds an
        # architecture subsystem; Launched is 0
        e = env("h=createArchitectureSubsystem(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_connect(self):
        # documented smartConnect/getUnconnectedPorts
        # connect real ports; Connected is 0
        e = env("h=smartConnect(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_qualified_name(self):
        # documented getQualifiedName reads a real model
        # element; Connected is 0
        e = env("h=getQualifiedName(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_parameter(self):
        # documented addParameter/resetToDefault act on
        # a real architecture parameter; Connected is 0
        e = env("h=addParameter(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_object_syntax(self):
        # documented functions take architecture objects,
        # not two analytic dimensions; Launched is 0
        e = env("h=smartConnect(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented linkToModel and twenty-one more remain
        # unbuilt and no architecture is simulated;
        # Launched is 0
        e = env("h=resetToDefault(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
