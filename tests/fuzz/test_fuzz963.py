#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 963 Wireless Network Toolbox
(Lane 2).

The queued candidates did not pass the threshold of
eight absent plain documented names: Simulink Check
one, Wireless HDL Toolbox two, MATLAB Coder three,
Motor Control Blockset zero and Simulink Desktop
Real-Time and Vision HDL Toolbox six each (step 943
recount, confirmed at step 947), and the below-
threshold candidates of step 959 were not cored
without a fresh recount: USRP Radio six, BBC
micro:bit two, IVI four and Kinect zero absent.
Fresh candidates in this step were also honestly
counted and rejected: Simulink Compiler, 5 unique
plain documented names (mcc, sim, deploytool,
exportToFMU, fetchJobs; the rest are dotted) and
only 2 absent; MATLAB Web App Server, 12 hyphenated
webapps commands and 0 plain MATLAB names; Simscape
Fluids, 2 plain documented names
(hydraulicToIsothermalLiquid,
hydraulicToIsothermalLiquidPostProcess), both absent
but below threshold; Simscape Driveline, only the
dotted sdlUtility.tirread in its function list and 0
plain names; MATLAB Support Package for USB Webcams,
fresh recount 6 names and 1 absent (webcamlist); and
Trading Toolbox has been merged into Datafeed Toolbox
since R2021a.  The families cored in notes/fuzz/ were
checked to avoid repetition.  So a fresh family was
taken from the official MathWorks documentation:
Wireless Network Toolbox, never built as a core.
Recounting its official category pages (Wireless
Network Modeling 12 names and Standard-Compliant
Network Modeling 2 names; Get Started, Coexistence
Modeling, Mobile Ad Hoc Network Modeling and Logging,
Visualization, and Analysis list no functions) gave
14 unique plain documented names, verified against
mr.BUILTINS before building (total 7052 at check
time, moving with parallel lanes; this file adds
exactly 8): all 14 absent and 0 already present,
passing the threshold of eight.  This step builds
eight absent names wirelessNetworkSimulator, networkTrafficOnOff, networkTrafficVoIP, networkTrafficVideoConference, networkTrafficFTP, networkTrafficFTPModel1, nodeMobilityRandomWalk, nodeMobilityRandomWaypoint.
Six documented absent names honestly remain unbuilt:
nodeMobilityConstantVelocity, wirelessPacket,
nodePositionRandom, nodePositionGrid, nrGNB, nrUE;
no present name existed to rebuild.
Contracts from official MathWorks documentation: wirelessNetworkSimulator is a wireless network simulator; networkTrafficOnOff is an On-Off application traffic pattern generator; networkTrafficVoIP is a VoIP application traffic pattern generator; networkTrafficVideoConference is a video conference application traffic pattern generator; networkTrafficFTP is an FTP application traffic pattern generator; networkTrafficFTPModel1 generates an FTP model 1 application traffic pattern; nodeMobilityRandomWalk implements a random walk 2-D mobility model; nodeMobilityRandomWaypoint implements a random waypoint mobility model.
No real engine: no wireless network is simulated, no
traffic pattern is generated and no mobility model is
implemented or run; Launched and Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.
Seeded fuzz (three seeds) compares against the
independent closed-form reference below, mirrored in
fuzz/fuzz963_wireless_network.py.  Deviations D1-D8
in fuzz963-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("wirelessNetworkSimulator networkTrafficOnOff networkTrafficVoIP networkTrafficVideoConference networkTrafficFTP networkTrafficFTPModel1 nodeMobilityRandomWalk nodeMobilityRandomWaypoint").split()
REJECTED = ("wirelessNetworkSimulators networkTrafficOnOffs networkTrafficVoIPs networkTrafficVideoConferences networkTrafficFTPs networkTrafficFTPModel1s nodeMobilityRandomWalks nodeMobilityRandomWaypoints networkTrafficFTPx networkTrafficFTPModel1x nodeMobilityRandomWalkx nodeMobilityRandomWaypointx").split()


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


class TestFuzz963(unittest.TestCase):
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
            "a=wirelessNetworkSimulator(11,4); b=networkTrafficOnOff(11,4); c=networkTrafficVoIP(11,4); d=networkTrafficVideoConference(11,4); e=networkTrafficFTP(11,4); f=networkTrafficFTPModel1(11,4); g=nodeMobilityRandomWalk(11,4); h=nodeMobilityRandomWaypoint(11,4);"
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
                "h=wirelessNetworkSimulator(0,4); s=h.Stored;",
                "h=networkTrafficOnOff(0,4); s=h.Stored;",
                "h=networkTrafficVoIP(0,4); s=h.Stored;",
                "h=networkTrafficVideoConference(0,4); s=h.Stored;",
                "h=networkTrafficFTP(0,4); s=h.Stored;",
                "h=networkTrafficFTPModel1(0,4); s=h.Stored;",
                "h=nodeMobilityRandomWalk(0,4); s=h.Stored;",
                "h=nodeMobilityRandomWaypoint(0,4); s=h.Stored;",
                "h=wirelessNetworkSimulator(2); s=h.Stored;",
                "h=networkTrafficOnOff(2.5,4); s=h.Stored;",
                "h=networkTrafficVoIP([3 3],4); s=h.Stored;",
                "h=networkTrafficVideoConference(3,1,2); s=h.Stored;",
                "h=networkTrafficFTP(); s=h.Stored;",
                "h=networkTrafficFTPModel1([2 2],4); s=h.Stored;",
                "h=nodeMobilityRandomWalk(2,4,5); s=h.Stored;",
                "h=nodeMobilityRandomWaypoint(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((963, 1963, 2963)):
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
                    f"a=wirelessNetworkSimulator({m},{p});"
                    f" b=networkTrafficOnOff({m},{p});"
                    f" c=networkTrafficVoIP({m},{p});"
                    f" d=networkTrafficVideoConference({m},{p});"
                    f" e=networkTrafficFTP({m},{p});"
                    f" f=networkTrafficFTPModel1({m},{p});"
                    f" g=nodeMobilityRandomWalk({m},{p});"
                    f" h=nodeMobilityRandomWaypoint({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz963 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_wirelessnetworksimulator(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=wirelessNetworkSimulator(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_networktrafficonoff(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=networkTrafficOnOff(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_networktrafficvoip(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=networkTrafficVoIP(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_networktrafficvideoconference(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=networkTrafficVideoConference(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_networkTrafficFTP(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=networkTrafficFTP(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_networkTrafficFTPModel1(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=networkTrafficFTPModel1(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_nodeMobilityRandomWalk(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=nodeMobilityRandomWalk(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_nodeMobilityRandomWaypoint(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=nodeMobilityRandomWaypoint(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
