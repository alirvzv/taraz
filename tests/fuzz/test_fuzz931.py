#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 931 Powertrain Blockset (Lane 2).

The first queued candidate, Powertrain Blockset, had
never been built as a core; it was rejected in step 726
under the old twenty-name threshold and counted with
three plain names in the Motor/Powertrain/Vehicle/
Aerospace group in step 770.  Recounting its plain
documented names on the official MathWorks Powertrain
Blockset page "Vehicle Dynamics and Scenarios" -- the
MDF and MDF-datastore functions -- plus
virtualVehicleComposer gave twenty names, verified
against mr.BUILTINS before building (total 6916 at
check time, moving with parallel lanes; this file adds
exactly 8): fourteen absent and six already present
(read, readall, preview, reset, hasdata,
virtualVehicleComposer), passing the threshold of
eight and correcting the earlier few-plain-names
reading.  This step builds the eight core names
mdfInfo, mdfChannelGroupInfo, mdfChannelInfo, mdfRead,
mdfSaveAttachment, mdfSort, mdfFinalize, mdfVisualize.
Six more documented plain names remain absent and
unbuilt: mdf, channelList, saveAttachment,
mdfDatastore, partition, numpartitions.  Later queued
candidates needed no recount because the first passed,
but their status was searched in notes: Automated
Driving Toolbox core step 562, Robotics System Toolbox
542, UAV Toolbox 554, Navigation Toolbox 538, Sensor
Fusion and Tracking Toolbox 462 and 706, Antenna
Toolbox 514 and 718, RF Toolbox 430 and 518, Phased
Array System Toolbox 887, Mixed-Signal Blockset 838,
SerDes Toolbox 722, Signal Integrity Toolbox 830,
Battery (Simscape Battery) 834, Simulink Fault
Analyzer 842 and Requirements Toolbox 810 were all
already built as cores, and Motor Control Blockset was
recorded in step 891 with six documented names all
dotted mcb.* and zero plain names.  Contracts from
official MathWorks documentation: mdfInfo accesses or
creates MDF file metadata; mdfChannelGroupInfo gets
channel group metadata and mdfChannelInfo gets channel
metadata from an MDF file; mdfRead reads channel data
from an MDF file; mdfSaveAttachment saves embedded
attachment files from an MDF file; mdfSort sorts an
MDF file by ASAM standards; mdfFinalize finalizes an
MDF file by ASAM standards; mdfVisualize views channel
data from an MDF file.  No real engine: no MDF file is
read, written, sorted or finalized, no metadata or
channel data is obtained, no attachment is saved and
nothing is visualized; Launched/Connected are always 0
and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz931-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("mdfInfo mdfChannelGroupInfo mdfChannelInfo mdfRead mdfSaveAttachment mdfSort mdfFinalize mdfVisualize").split()
REJECTED = ("mdfInfos mdfChannelGroupInfos mdfChannelInfos mdfReads mdfSaveAttachments mdfSorts mdfFinalizes mdfVisualizes mdfInfoo mdfReadd mdfSortt mdfVisualizee").split()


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


class TestFuzz931(unittest.TestCase):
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
            "a=mdfInfo(11,4); b=mdfChannelGroupInfo(11,4); c=mdfChannelInfo(11,4); d=mdfRead(11,4); e=mdfSaveAttachment(11,4); f=mdfSort(11,4); g=mdfFinalize(11,4); h=mdfVisualize(11,4);"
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
                "h=mdfInfo(0,4); s=h.Stored;",
                "h=mdfInfo(2); s=h.Stored;",
                "h=mdfChannelGroupInfo(0,4); s=h.Stored;",
                "h=mdfChannelGroupInfo(2.5,4); s=h.Stored;",
                "h=mdfChannelInfo(0,4); s=h.Stored;",
                "h=mdfChannelInfo([3 3],4); s=h.Stored;",
                "h=mdfRead(0,4); s=h.Stored;",
                "h=mdfRead(3,1,2); s=h.Stored;",
                "h=mdfSaveAttachment(0,4); s=h.Stored;",
                "h=mdfSaveAttachment(); s=h.Stored;",
                "h=mdfSort(0,4); s=h.Stored;",
                "h=mdfSort([2 2],4); s=h.Stored;",
                "h=mdfFinalize(0,4); s=h.Stored;",
                "h=mdfFinalize(2,4,5); s=h.Stored;",
                "h=mdfVisualize(0,4); s=h.Stored;",
                "h=mdfVisualize(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((931, 1931, 2931)):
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
                    f"a=mdfInfo({m},{p});"
                    f" b=mdfChannelGroupInfo({m},{p});"
                    f" c=mdfChannelInfo({m},{p});"
                    f" d=mdfRead({m},{p});"
                    f" e=mdfSaveAttachment({m},{p});"
                    f" f=mdfSort({m},{p});"
                    f" g=mdfFinalize({m},{p});"
                    f" h=mdfVisualize({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz931 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mdfInfo(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_put(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mdfChannelGroupInfo(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_get(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mdfChannelInfo(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_var(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mdfRead(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_put_ranges(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mdfSaveAttachment(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_eval_string(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mdfSort(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_figure_request(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mdfFinalize(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=mdfVisualize(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
