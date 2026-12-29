#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 837 Simscape Battery compat (Lane 1).

D1-D8 from fuzz834-fa.md, half-closed honestly in
ext_compat837.py: 8 new documented MathWorks plain
names from the sixteen-name step-834 remainder --
Cell, ParallelAssembly, Module, ModuleAssembly, Pack,
CellModelBlock, CylindricalGeometry, PouchGeometry;
absence of all sixteen verified against mr.BUILTINS
before building, total 6545 at the check -- plus 8
overrides of the step-834 names; this file adds
exactly 8 names.  Sources (from the step-834 catalog,
read 2026-12-28): Battery Pack Modeling page
(mathworks.com/help/releases/R2023b/simscape-battery/
create-battery-pack.html) for the Cell-to-Pack objects
and CellModelBlock; official pack-building example
(in.mathworks.com/help/simscape-battery/ug/
build-battery-pack.html); cylindrical-cell example
(uk.mathworks.com/help/simscape-battery/ug/
build-battery-pack-from-cylindrical-cells.html);
prismatic-cell example (uk.mathworks.com/help/
simscape-battery/ug/
build-battery-pack-grid-application.html);
PouchGeometry page (mathworks.com/help/
simscape-battery/ref/
simscape.battery.builder.pouchgeometry.html).  Eight
documented names stay in the labelled remainder,
unbuilt: PrismaticGeometry, BatteryChart, buildBattery,
modifyCell, modifyParallelAssembly, modifyModule,
modifyModuleAssembly, modifyBattery.  The step-834
fuzz basket is preserved exactly, including argument
counts, and only real measurable behaviour and honest
fields were added.  No success is faked:
Launched/Connected are always 0, no geometry, cell,
assembly, module or pack object is created, no
Simscape model or block library is generated and no
electrochemical or thermal simulation runs.  The
setters really store in this process's compat registry
(Stored 1, NumCompatSettings, TotalNumModels) and the
new names really compute on their inputs (EnergyWh,
TotalCapacityAh, ModuleVoltage, TotalVoltage,
PackVoltage, Volume, SurfaceArea, Area, Perimeter).
D1 half: Message, real Kind/Mode/Engine text and
compat counts; single outputs stay registry structs,
not the documented geometry/cell/pack objects
(pinned).  D2 half: honest zero HasGeometryObject and
compat store; no geometry objects created (pinned).
D3 half: honest zero HasCellObject/
HasParallelAssemblyObject, real NumCells echo and
compat store; not connected to real geometry or cells
(pinned).  D4 half: honest zero HasModuleObject/
HasModuleAssemblyObject, real NumSeries/NumModules
echoes and compat store; no real module or assembly
(pinned).  D5 half: honest zero HasPackObject, real
NumModuleAssemblies echo and compat store; no Pack
object built (pinned).  D6 half: honest zero
HasSimscapeLibrary/SimulationRun and compat store; no
Simscape library or simulation (pinned).  D7 half:
honest zero NumNameValuePairs and compat store;
documented object/count/name-value options not taken
(pinned).  D8 half: eight plain documented names built
and storing in the compat registry and computing on
data, eight documented names still absent; nothing
launched or connected (pinned).  Labelled guesses are
in the ext_compat837.py docstring.
"""
import math
import random
import unittest

import numpy as np

import mr

NEW = ("Cell ParallelAssembly Module ModuleAssembly "
       "Pack CellModelBlock CylindricalGeometry "
       "PouchGeometry").split()
OVERRIDES = ("batteryCylindricalGeometry "
             "batteryPouchGeometry "
             "batteryPrismaticGeometry batteryCell "
             "batteryParallelAssembly batteryModule "
             "batteryModuleAssembly batteryPack").split()
REMAINING = ("PrismaticGeometry BatteryChart "
             "buildBattery modifyCell "
             "modifyParallelAssembly modifyModule "
             "modifyModuleAssembly "
             "modifyBattery").split()
REJECTED = ("Cells ParallelAssemblies Modules "
            "ModuleAssemblies Packs CellModelBlocks "
            "CylindricalGeometries PouchGeometries "
            "module buildbattery modifyCells "
            "BuildBattery").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat837(unittest.TestCase):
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

    def test_d1_message_and_kind(self):
        e = env(
            "a=batteryCell(837101,4);"
            " b=batteryPack(837101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs];")
        np.testing.assert_allclose(
            val(e), [1, 4, 6, 15, 0, 0, 1, 1, 2,
                     4, 6, 0, 2, 4, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_geometry_fields(self):
        e = env(
            "a=batteryCylindricalGeometry(837102,3);"
            " b=batteryPouchGeometry(837102,3);"
            " c=batteryPrismaticGeometry(837102,3);"
            " s=[a.HasGeometryObject a.Launched"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind)"
            " b.HasGeometryObject b.Launched"
            " b.NumCompatSettings b.TotalNumModels"
            " length(b.Kind)"
            " c.HasGeometryObject c.Launched"
            " c.NumCompatSettings c.TotalNumModels"
            " length(c.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 0, 1, 2, 19,
                     0, 0, 2, 4, 13,
                     0, 0, 3, 6, 17],
            rtol=1e-12, atol=1e-12)

    def test_d3_cell_parallel_fields(self):
        e = env(
            "a=batteryCell(837103,2);"
            " b=batteryParallelAssembly(837103,2);"
            " s=[a.HasCellObject a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind)"
            " b.HasParallelAssemblyObject b.NumCells"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 0, 1, 2, 4,
                     0, 837103, 0, 2, 4, 16],
            rtol=1e-12, atol=1e-12)

    def test_d4_module_assembly_fields(self):
        e = env(
            "a=batteryModule(837104,4);"
            " b=batteryModuleAssembly(837104,4);"
            " s=[a.HasModuleObject a.NumSeries"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasModuleAssemblyObject b.NumModules"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 837104, 0, 1, 2, 6,
                     0, 837104, 0, 2, 4, 14],
            rtol=1e-12, atol=1e-12)

    def test_d5_pack_fields(self):
        e = env(
            "a=batteryPack(837105,4);"
            " s=[a.TypeCode a.HasPackObject"
            " a.NumModuleAssemblies a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [8, 0, 837105, 0, 1, 2, 4, 6],
            rtol=1e-12, atol=1e-12)

    def test_d6_simscape_library_fields(self):
        e = env(
            "a=batteryPack(837106,5);"
            " s=[a.TypeCode a.HasSimscapeLibrary"
            " a.SimulationRun a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [8, 0, 0, 0, 1, 2, 4, 6],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=batteryCylindricalGeometry(837107,2);"
            " b=batteryPack(837108,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 8)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        vol = math.pi * 0.011 * 0.011 * 0.07
        surf = 2.0 * math.pi * 0.011 * (0.011 + 0.07)
        e = env(
            "a=Cell(3.25,3.85);"
            " b=ParallelAssembly(37,2.75);"
            " c=Module(19,3.85);"
            " d=ModuleAssembly(11,73.15);"
            " e=Pack(7,804.65);"
            " f=CellModelBlock('cell837block',837202);"
            " g=CylindricalGeometry(0.011,0.07);"
            " h=PouchGeometry(0.21,0.11);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected a.CapacityAh"
            " a.NominalVoltage a.EnergyWh"
            " a.HasCellObject length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.NumCells"
            " b.CellCapacityAh b.TotalCapacityAh"
            " b.HasParallelAssemblyObject"
            " length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.NumSeries"
            " c.AssemblyVoltage c.ModuleVoltage"
            " c.HasModuleObject length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.NumModules"
            " d.ModuleVoltageInput d.TotalVoltage"
            " d.HasModuleAssemblyObject"
            " length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected"
            " e.NumModuleAssembliesInput"
            " e.AssemblyVoltage e.PackVoltage"
            " e.HasPackObject e.HasSimscapeLibrary"
            " e.SimulationRun length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected"
            " f.BlockNameLength f.NumBlocks"
            " f.HasBlockObject f.ModelGenerated"
            " length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.Radius"
            " g.Height g.Volume g.SurfaceArea"
            " g.HasGeometryObject length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.Length"
            " h.Width h.Area h.Perimeter"
            " h.HasGeometryObject length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 3.25, 3.85, 12.5125, 0, 10,
             1, 1, 0, 0, 37, 2.75, 101.75, 0, 22,
             1, 1, 0, 0, 19, 3.85, 73.15, 0, 12,
             1, 1, 0, 0, 11, 73.15, 804.65, 0, 20,
             1, 1, 0, 0, 7, 804.65, 5632.55, 0, 0,
             0, 10,
             1, 1, 0, 0, 12, 837202, 0, 0, 20,
             1, 1, 0, 0, 0.011, 0.07, vol, surf, 0, 25,
             1, 1, 0, 0, 0.21, 0.11, 0.0231, 0.64,
             0, 19],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=Cell(0,3.7); s=h.EnergyWh;",
                "h=Cell(2.5,-1); s=h.EnergyWh;",
                "h=Cell(2.5); s=h.EnergyWh;",
                "h=ParallelAssembly(0,2.5);"
                " s=h.TotalCapacityAh;",
                "h=ParallelAssembly(2.5,2.5);"
                " s=h.TotalCapacityAh;",
                "h=Module(0,3.7); s=h.ModuleVoltage;",
                "h=Module(12,'x'); s=h.ModuleVoltage;",
                "h=ModuleAssembly(-1,44.4);"
                " s=h.TotalVoltage;",
                "h=Pack(0,355.2); s=h.PackVoltage;",
                "h=Pack(6,0); s=h.PackVoltage;",
                "h=CellModelBlock(123);"
                " s=h.BlockNameLength;",
                "h=CellModelBlock('');"
                " s=h.BlockNameLength;",
                "h=CellModelBlock('a',-1);"
                " s=h.NumBlocks;",
                "h=CylindricalGeometry(0,0.07);"
                " s=h.Volume;",
                "h=CylindricalGeometry(0.01,-1);"
                " s=h.Volume;",
                "h=PouchGeometry(0,0.1); s=h.Area;",
                "h=PouchGeometry(0.2); s=h.Area;",
                "h=batteryCell(0,4); s=h.Stored;",
                "h=batteryPack(2,-1); s=h.Stored;"):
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
                   kind, specific):
            # step-834 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len("Create"),
                    len("SimscapeBattery"),
                    1, count, 2 * count, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 1,
                    len(kind),
                    len("SimscapeBattery"),
                    1] + specific

        block = "cell837x"

        for si, seed in enumerate((837, 1837, 2837)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 910000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                cap = 2.0 + si * 0.5 + case * 0.01
                volt = 3.7
                num_cells = 1000 + si * 100 + case
                cell_cap = 2.5 + case * 0.001
                num_series = 2000 + si * 100 + case
                asm_volt = 3.6 + case * 0.001
                num_modules = 3000 + si * 100 + case
                mod_volt = 40.0 + case * 0.01
                num_asm = 4000 + si * 100 + case
                pack_volt = 300.0 + case * 0.1
                num_blocks = 500000 + si * 1000 + case
                radius = (0.005 + si * 0.001
                          + case * 0.0001)
                height = 0.07
                length = 0.15 + si * 0.01 + case * 0.001
                width = 0.1
                want = (
                    basket(1, m, p, 1,
                           "CylindricalGeometry", [0])
                    + basket(2, m, p, 2,
                             "PouchGeometry", [0])
                    + basket(3, m, p, 3,
                             "PrismaticGeometry", [0])
                    + basket(4, m, p, 4, "Cell", [0])
                    + basket(5, m, p, 5,
                             "ParallelAssembly", [0, m])
                    + basket(6, m, p, 6, "Module",
                             [0, m])
                    + basket(7, m, p, 7,
                             "ModuleAssembly", [0, m])
                    + basket(8, m, p, 8, "Pack",
                             [0, m, 0, 0])
                    + new_row(9, 2, cap, volt, 2, [], 0,
                              "CellObject",
                              [cap, volt, cap * volt, 0])
                    + new_row(10, 2, num_cells, cell_cap,
                              2, [], 0,
                              "ParallelAssemblyObject",
                              [num_cells, cell_cap,
                               num_cells * cell_cap, 0])
                    + new_row(11, 2, num_series,
                              asm_volt, 2, [], 0,
                              "ModuleObject",
                              [num_series, asm_volt,
                               num_series * asm_volt, 0])
                    + new_row(12, 2, num_modules,
                              mod_volt, 2, [], 0,
                              "ModuleAssemblyObject",
                              [num_modules, mod_volt,
                               num_modules * mod_volt,
                               0])
                    + new_row(13, 2, num_asm, pack_volt,
                              2, [], 0, "PackObject",
                              [num_asm, pack_volt,
                               num_asm * pack_volt,
                               0, 0, 0])
                    + new_row(14, 2, len(block),
                              num_blocks, 2, [block], 0,
                              "CellModelBlockObject",
                              [len(block), num_blocks,
                               0, 0])
                    + new_row(15, 2, radius, height, 2,
                              [], 0,
                              "CylindricalGeometryObject",
                              [radius, height,
                               math.pi * radius * radius
                               * height,
                               2.0 * math.pi * radius
                               * (radius + height), 0])
                    + new_row(16, 2, length, width, 2,
                              [], 0,
                              "PouchGeometryObject",
                              [length, width,
                               length * width,
                               2.0 * (length + width),
                               0]))
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasGeometryObject",
                    "b.HasGeometryObject",
                    "c.HasGeometryObject",
                    "d.HasCellObject",
                    "e.HasParallelAssemblyObject"
                    " e.NumCells",
                    "f.HasModuleObject f.NumSeries",
                    "g.HasModuleAssemblyObject"
                    " g.NumModules",
                    "h.HasPackObject"
                    " h.NumModuleAssemblies"
                    " h.HasSimscapeLibrary"
                    " h.SimulationRun"]
                fields = " ".join(
                    ov.format(v=v) + " " + spec
                    for v, spec in zip("abcdefgh",
                                       specifics))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.CapacityAh i.NominalVoltage"
                    " i.EnergyWh i.HasCellObject",
                    "j.NumCells j.CellCapacityAh"
                    " j.TotalCapacityAh"
                    " j.HasParallelAssemblyObject",
                    "k.NumSeries k.AssemblyVoltage"
                    " k.ModuleVoltage"
                    " k.HasModuleObject",
                    "l.NumModules"
                    " l.ModuleVoltageInput"
                    " l.TotalVoltage"
                    " l.HasModuleAssemblyObject",
                    "m.NumModuleAssembliesInput"
                    " m.AssemblyVoltage"
                    " m.PackVoltage m.HasPackObject"
                    " m.HasSimscapeLibrary"
                    " m.SimulationRun",
                    "n.BlockNameLength n.NumBlocks"
                    " n.HasBlockObject"
                    " n.ModelGenerated",
                    "o.Radius o.Height o.Volume"
                    " o.SurfaceArea"
                    " o.HasGeometryObject",
                    "p.Length p.Width p.Area"
                    " p.Perimeter"
                    " p.HasGeometryObject"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=batteryCylindricalGeometry"
                    f"({m},{p});"
                    f" b=batteryPouchGeometry({m},{p});"
                    f" c=batteryPrismaticGeometry"
                    f"({m},{p});"
                    f" d=batteryCell({m},{p});"
                    f" e=batteryParallelAssembly"
                    f"({m},{p});"
                    f" f=batteryModule({m},{p});"
                    f" g=batteryModuleAssembly"
                    f"({m},{p});"
                    f" h=batteryPack({m},{p});"
                    f" i=Cell({cap!r},{volt!r});"
                    f" j=ParallelAssembly({num_cells},"
                    f"{cell_cap!r});"
                    f" k=Module({num_series},"
                    f"{asm_volt!r});"
                    f" l=ModuleAssembly({num_modules},"
                    f"{mod_volt!r});"
                    f" m=Pack({num_asm},{pack_volt!r});"
                    f" n=CellModelBlock('{block}',"
                    f"{num_blocks});"
                    f" o=CylindricalGeometry"
                    f"({radius!r},{height!r});"
                    f" p=PouchGeometry({length!r},"
                    f"{width!r});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz837 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=batteryCell(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_geometry_objects(self):
        e = env("h=batteryPouchGeometry(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_cell_parallel(self):
        e = env("h=batteryParallelAssembly(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_module_assembly(self):
        e = env("h=batteryModuleAssembly(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_pack_object(self):
        e = env("h=batteryPack(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_simscape_library(self):
        e = env("h=batteryModule(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_name_value_syntax(self):
        e = env("h=batteryCylindricalGeometry(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=Cell(2.5,3.7); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
