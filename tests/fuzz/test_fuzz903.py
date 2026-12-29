#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 903 Simscape Multibody (Lane 2).

Given candidates were checked in order and the first
four honestly set aside because their cores are
already built: Satellite Communications Toolbox at
step 646 with twenty-four names in ext_fuzz646;
Bluetooth Toolbox at step 642 with twenty-four names
in ext_fuzz642; WLAN Toolbox at step 634 with
twenty-four names in ext_fuzz634; 5G Toolbox at step
630 with twenty-four names in ext_fuzz630 (its cat is
"5G NR").  The next candidate, Simscape Multibody,
was never built as a core (no cat for it in ext/; its
mentions in ext/ and notes/ are only as a rejected
candidate in earlier steps, with four plain names at
step 891 and two import names at step 838, and zero
in DOCS-fa.md and once in PHASES-fa.md) and a recount
of its plain documented names on the official
MathWorks pages -- the top-level functions on the
Bodies and Model Import pages and the plain methods
of the simscape.multibody classes on the Multibody
and RigidBody pages and the release notes -- gave
twenty-one plain names, checked against mr.BUILTINS
before building (total 6812 at check time, moving
with parallel lanes; this file adds exactly 8):
eighteen absent, three already present, so it passed
the sixteen threshold and the earlier only-four-plain
assumption was corrected by this method recount;
Model-Based Calibration Toolbox was not reached.
This step builds the eight core names smnew,
smimport, smexportonshape, addConnector, compile,
componentPaths, connectVia, makeBlockDiagram.  Ten
more documented plain names remain absent and
unbuilt: sm_lib, component, removeConnector,
addFrame, plotStructure, computeState, visualize,
jointPrimitivePaths, computeDynamics,
jointPrimitiveAcceleration.  Contracts from official
MathWorks documentation: smnew opens the Simscape
Multibody model template and block library; smimport
creates a Simscape Multibody model from a CAD, URDF,
or Robotics System Toolbox model; smexportonshape
exports a CAD assembly model from Onshape;
addConnector adds a connector to a Multibody object;
compile compiles a Multibody object and checks its
semantic correctness; componentPaths returns paths of
component objects; connectVia links two connectors
via an intermediate object; makeBlockDiagram creates
a Simulink model from a Multibody object.  No real
engine: no multibody model is built, imported, or
compiled, no connector is linked; Launched/Connected
are always 0 and no success is faked.  A real
in-memory state/registry core: each name really stores
in this process's registry (Stored 1; NumModels counts
that dimension pair, NumType that type for the pair)
and TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz903-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("smnew smimport smexportonshape addConnector compile componentPaths connectVia makeBlockDiagram").split()
REJECTED = ("smnews smimports smexportonshapes addConnectors Smnew Smimport Smexportonshape AddConnector Compile ComponentPaths ConnectVia MakeBlockDiagram").split()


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


class TestFuzz903(unittest.TestCase):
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
            "a=smnew(11,4); b=smimport(11,4); c=smexportonshape(11,4); d=addConnector(11,4); e=compile(11,4); f=componentPaths(11,4); g=connectVia(11,4); h=makeBlockDiagram(11,4);"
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
                "h=smnew(0,4); s=h.Stored;",
                "h=smnew(2); s=h.Stored;",
                "h=smimport(0,4); s=h.Stored;",
                "h=smimport(2.5,4); s=h.Stored;",
                "h=smexportonshape(0,4); s=h.Stored;",
                "h=smexportonshape([3 3],4); s=h.Stored;",
                "h=addConnector(0,4); s=h.Stored;",
                "h=addConnector(3,1,2); s=h.Stored;",
                "h=compile(0,4); s=h.Stored;",
                "h=compile(); s=h.Stored;",
                "h=componentPaths(0,4); s=h.Stored;",
                "h=componentPaths([2 2],4); s=h.Stored;",
                "h=connectVia(0,4); s=h.Stored;",
                "h=connectVia(2,4,5); s=h.Stored;",
                "h=makeBlockDiagram(0,4); s=h.Stored;",
                "h=makeBlockDiagram(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((903, 1903, 2903)):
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
                    f"a=smnew({m},{p});"
                    f" b=smimport({m},{p});"
                    f" c=smexportonshape({m},{p});"
                    f" d=addConnector({m},{p});"
                    f" e=compile({m},{p});"
                    f" f=componentPaths({m},{p});"
                    f" g=connectVia({m},{p});"
                    f" h=makeBlockDiagram({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz903 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented functions build real multibody
        # models; registry Launched is 0
        e = env("h=smnew(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_template_import(self):
        # documented smnew/smimport open a template and
        # import a model; Launched is 0
        e = env("h=smimport(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_onshape_export(self):
        # documented smexportonshape exports a CAD
        # assembly from Onshape; Connected is 0
        e = env("h=smexportonshape(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_connector_link(self):
        # documented addConnector/connectVia add and link
        # real connectors; Connected is 0
        e = env("h=connectVia(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_compile_paths(self):
        # documented compile/componentPaths compile a real
        # Multibody object and return component paths;
        # Connected is 0
        e = env("h=compile(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_block_diagram(self):
        # documented makeBlockDiagram creates a Simulink
        # model; Launched is 0
        e = env("h=makeBlockDiagram(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_object_syntax(self):
        # documented functions take model, object, or file
        # arguments, not two analytic dimensions;
        # Launched is 0
        e = env("h=addConnector(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented sm_lib and nine more remain unbuilt
        # and no multibody system is simulated;
        # Launched is 0
        e = env("h=makeBlockDiagram(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
