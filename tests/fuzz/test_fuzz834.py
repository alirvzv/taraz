#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 834 Simscape Battery (Lane 2).

Zero-mention candidates honestly rejected: Statistics
and Machine Learning Toolbox (zero in PHASES-fa.md/
DOCS-fa.md, but core names fitlm/kmeans/fitctree are
already present); Predictive Maintenance Toolbox
(zero full name, but the core was built at step 530
under Predictive Maintenance and bearingFaultBands/
diagnosticFeatureDesigner are present); Global
Optimization Toolbox (zero full name, but built at
step 502 and ga/particleswarm are present); MATLAB
Coder (zero, but only three plain documented names
coder/codegen/coderTypeEditor, the rest are coder.*
namespaced); Deep Learning HDL Toolbox (zero, but its
core classes are dlhdl.* namespaced and its plain
names are object methods).  Simscape Battery has zero
mentions in both files and was never built.  From the
official MathWorks documentation twenty-four plain
documented names were counted and checked against
mr.BUILTINS before building (total 6529 at the check,
moving with parallel lanes; this file adds exactly 8):
all twenty-four absent.  This step builds the eight
battery* quick-create functions
batteryCylindricalGeometry, batteryPouchGeometry,
batteryPrismaticGeometry, batteryCell,
batteryParallelAssembly, batteryModule,
batteryModuleAssembly, batteryPack.  Sixteen more
documented plain names remain absent and unbuilt:
Cell, ParallelAssembly, Module, ModuleAssembly, Pack,
CellModelBlock, CylindricalGeometry, PouchGeometry,
PrismaticGeometry, BatteryChart, buildBattery,
modifyCell, modifyParallelAssembly, modifyModule,
modifyModuleAssembly, modifyBattery.  Contracts from
official MathWorks documentation:
batteryCylindricalGeometry, batteryPouchGeometry and
batteryPrismaticGeometry create the cylindrical, pouch
and prismatic cell geometry objects; batteryCell
creates an electrochemical Cell from a geometry;
batteryParallelAssembly creates a ParallelAssembly
from a Cell; batteryModule creates a Module from a
ParallelAssembly; batteryModuleAssembly creates a
ModuleAssembly from Modules; batteryPack creates a
Pack from ModuleAssemblies.  No real engine: no
geometry, cell or pack object is created, no Simscape
model or library is generated and no electrochemical
or thermal simulation runs; Launched/Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz834-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("batteryCylindricalGeometry "
         "batteryPouchGeometry "
         "batteryPrismaticGeometry "
         "batteryCell "
         "batteryParallelAssembly "
         "batteryModule "
         "batteryModuleAssembly "
         "batteryPack").split()
REJECTED = ("batteryCylindricalGeometries "
            "batteryPouchGeometries "
            "batteryPrismaticGeometries "
            "batteryCells "
            "batteryParallelAssemblies "
            "batteryModules "
            "batteryModuleAssemblies "
            "batteryPacks "
            "batterycell BatteryCell "
            "BatteryPack batterypack").split()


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


class TestFuzz834(unittest.TestCase):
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
            "a=batteryCylindricalGeometry(11,4);"
            " b=batteryPouchGeometry(11,4);"
            " c=batteryPrismaticGeometry(11,4);"
            " d=batteryCell(11,4);"
            " e=batteryParallelAssembly(11,4);"
            " f=batteryModule(11,4);"
            " g=batteryModuleAssembly(11,4);"
            " h=batteryPack(11,4);"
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
                "h=batteryCylindricalGeometry(0,4);"
                " s=h.Stored;",
                "h=batteryCylindricalGeometry(2,-1);"
                " s=h.Stored;",
                "h=batteryPouchGeometry(2); s=h.Stored;",
                "h=batteryPouchGeometry(2.5,4);"
                " s=h.Stored;",
                "h=batteryPrismaticGeometry(3,1.5);"
                " s=h.Stored;",
                "h=batteryPrismaticGeometry([3 3],4);"
                " s=h.Stored;",
                "h=batteryCell(0,1); s=h.Stored;",
                "h=batteryCell(3,1,2); s=h.Stored;",
                "h=batteryParallelAssembly(0,4);"
                " s=h.Stored;",
                "h=batteryParallelAssembly(2.5,4);"
                " s=h.Stored;",
                "h=batteryModule(-3,4); s=h.Stored;",
                "h=batteryModule(); s=h.Stored;",
                "h=batteryModuleAssembly([2 2],4);"
                " s=h.Stored;",
                "h=batteryModuleAssembly(2,4,5);"
                " s=h.Stored;",
                "h=batteryPack(0,4); s=h.Stored;",
                "h=batteryPack(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((834, 1834, 2834)):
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
                    f"a=batteryCylindricalGeometry({m},{p});"
                    f" b=batteryPouchGeometry({m},{p});"
                    f" c=batteryPrismaticGeometry({m},{p});"
                    f" d=batteryCell({m},{p});"
                    f" e=batteryParallelAssembly({m},{p});"
                    f" f=batteryModule({m},{p});"
                    f" g=batteryModuleAssembly({m},{p});"
                    f" h=batteryPack({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz834 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented names return geometry/cell/pack
        # objects; registry core Launched is 0
        e = env("h=batteryCell(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_geometry_objects(self):
        # documented battery*Geometry functions create
        # Cylindrical/Pouch/PrismaticGeometry objects;
        # Launched is 0
        e = env("h=batteryPouchGeometry(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_cell_parallel(self):
        # documented batteryCell/batteryParallelAssembly
        # link real geometry and cell objects;
        # Connected is 0
        e = env("h=batteryParallelAssembly(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_module_assembly(self):
        # documented batteryModule/batteryModuleAssembly
        # link real assembly and module objects;
        # Connected is 0
        e = env("h=batteryModuleAssembly(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_pack_object(self):
        # documented batteryPack creates a Pack object
        # from ModuleAssemblies; Connected is 0
        e = env("h=batteryPack(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_simscape_library(self):
        # documented workflow builds Simscape library
        # blocks from the pack object; Connected is 0
        e = env("h=batteryModule(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_name_value_syntax(self):
        # documented constructors take geometry/cell/
        # module objects, counts and name-value options,
        # not two analytic dimensions; Launched is 0
        e = env("h=batteryCylindricalGeometry(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented Cell/Module/Pack/buildBattery etc.
        # remain unbuilt and nothing is simulated;
        # Launched is 0
        e = env("h=batteryPrismaticGeometry(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
