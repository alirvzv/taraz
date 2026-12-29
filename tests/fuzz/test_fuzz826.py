#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 826 HDL Verifier (Lane 2).

First candidate Trading Toolbox has zero mentions in
PHASES-fa.md and DOCS-fa.md, but step 818 already
rejected it honestly and its core names bloombergEMSX
and createOrder are now present via ext_compat817 while
emsx and xtrader are the D8 remainders of step 814
Datafeed, so building them under that name would double
count; the next candidates are already built: Database
Toolbox at step 650, Text Analytics Toolbox at 458,
Risk Management Toolbox at 594 and Vehicle Network
Toolbox at 558.  HDL Verifier has zero mentions in both
files and was never built.  From the official MathWorks
list twenty-four plain documented names were counted
and their absence verified against mr.BUILTINS before
building (total 6497 at the check, moving with parallel
lanes; this file adds exactly 8): all twenty-four were
absent.  This step builds the eight core names
hdlcosim, vsim, nclaunch, launchVCS, hdldaemon,
pingHdlSim, waitForHdlClient, dec2mvl.  Sixteen more
documented plain names remain absent and unbuilt:
mvl2dec, notifyMatlabServer, hdlsimmatlab,
hdlsimmatlabsysobj, matlabcp, matlabtb, vsimmatlab,
vsimmatlabsysobj, breakHdlSim, cosimulationConfiguration,
hdlsimulink, tclHdlSim, vsimulink, filProgramFPGA,
cosimWizard, filWizard.  Contracts from official
MathWorks documentation: hdlcosim creates an
HDLCosimulation System object; vsim, nclaunch and
launchVCS start and configure ModelSim, Cadence
Xcelium and Synopsys VCS for HDL Verifier; hdldaemon
controls the MATLAB server supporting HDL simulator
interaction; pingHdlSim blocks cosimulation until the
HDL simulator is ready; waitForHdlClient waits until a
specified event ID is obtained or a time-out occurs;
dec2mvl converts decimal to a binary character vector.
No real cosimulation engine: no HDL simulator is
started, no server is raised and no connection is made;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each name
really stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that type
for the pair) and TotalParams/Checksum are recomputed
in closed form from the inputs, Simulated 1.  Seeded
fuzz (three seeds) compares against the independent
closed-form reference below.  Deviations D1-D8 in
fuzz826-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("hdlcosim vsim nclaunch launchVCS hdldaemon "
         "pingHdlSim waitForHdlClient dec2mvl").split()
REJECTED = ("hdlcosims vsims nclaunchs launchVCSs "
            "hdldaemons pingHdlSims waitForHdlClients "
            "dec2mvls Hdlcosim Vsim Nclaunch "
            "Hdldaemon").split()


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


class TestFuzz826(unittest.TestCase):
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
            "a=hdlcosim(11,4);"
            " b=vsim(11,4);"
            " c=nclaunch(11,4);"
            " d=launchVCS(11,4);"
            " e=hdldaemon(11,4);"
            " f=pingHdlSim(11,4);"
            " g=waitForHdlClient(11,4);"
            " h=dec2mvl(11,4);"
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
                "h=hdlcosim(0,4); s=h.Stored;",
                "h=hdlcosim(2,-1); s=h.Stored;",
                "h=hdlcosim(2); s=h.Stored;",
                "h=hdlcosim(2.5,4); s=h.Stored;",
                "h=vsim(3,1.5); s=h.Stored;",
                "h=vsim([3 3],4); s=h.Stored;",
                "h=nclaunch(0,1); s=h.Stored;",
                "h=nclaunch(3,1,2); s=h.Stored;",
                "h=launchVCS(0,4); s=h.Stored;",
                "h=launchVCS(2.5,4); s=h.Stored;",
                "h=hdldaemon(-3,4); s=h.Stored;",
                "h=hdldaemon(); s=h.Stored;",
                "h=pingHdlSim([60 60],4); s=h.Stored;",
                "h=pingHdlSim(60,4,5); s=h.Stored;",
                "h=waitForHdlClient(0,60); s=h.Stored;",
                "h=dec2mvl(17,-5); s=h.Stored;"):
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

        for si, seed in enumerate((826, 1826, 2826)):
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
                    f"a=hdlcosim({m},{p});"
                    f" b=vsim({m},{p});"
                    f" c=nclaunch({m},{p});"
                    f" d=launchVCS({m},{p});"
                    f" e=hdldaemon({m},{p});"
                    f" f=pingHdlSim({m},{p});"
                    f" g=waitForHdlClient({m},{p});"
                    f" h=dec2mvl({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz826 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented names return System objects, launch
        # handles or character vectors; registry core
        # Launched is 0
        e = env("h=hdlcosim(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_hdlcosim_object(self):
        # documented hdlcosim creates an HDLCosimulation
        # System object with named properties; Launched
        # is 0
        e = env("h=hdlcosim(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_simulator_launch(self):
        # documented vsim/nclaunch/launchVCS start real
        # HDL simulators; Launched is 0
        e = env("h=vsim(3,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_hdldaemon_server(self):
        # documented hdldaemon raises the MATLAB server
        # on shared memory or a socket; Connected is 0
        e = env("h=hdldaemon(3,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_ping_wait(self):
        # documented pingHdlSim/waitForHdlClient block on
        # a live simulator event; Connected is 0
        e = env("h=pingHdlSim(60,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_dec2mvl_vector(self):
        # documented dec2mvl returns a binary character
        # vector; Connected is 0
        e = env("h=dec2mvl(17,5); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_name_value_syntax(self):
        # documented launchers take string and name-value
        # options, not two analytic dimensions;
        # Launched is 0
        e = env("h=launchVCS(3,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented mvl2dec/notifyMatlabServer/
        # hdlsimmatlab etc. remain unbuilt and nothing
        # is launched; Launched is 0
        e = env("h=nclaunch(3,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
