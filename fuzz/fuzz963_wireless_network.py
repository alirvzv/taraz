#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 963 three-seed differential fuzzer (Lane 2):
Wireless Network Toolbox.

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
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz963-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("wirelessNetworkSimulator networkTrafficOnOff "
         "networkTrafficVoIP networkTrafficVideoConference networkTrafficFTP "
         "networkTrafficFTPModel1 nodeMobilityRandomWalk nodeMobilityRandomWaypoint").split()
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
    for si, seed in enumerate((963, 1963, 2963)):
        rng = random.Random(seed)
        for case in range(90):
            # fresh dimension pair per case: records
            # accumulate 1..8 for that pair
            m = 7000 + si * 1000 + case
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
    print(f"fuzz963 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
