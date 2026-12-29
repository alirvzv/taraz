#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 955 three-seed differential fuzzer (Lane 2):
Communications Toolbox Support Package for Analog
Devices ADALM-Pluto Radio.

The queued candidates did not pass the threshold of
eight absent plain documented names: Simulink Check
one, Wireless HDL Toolbox two, MATLAB Coder three,
Motor Control Blockset zero and Simulink Desktop
Real-Time and Vision HDL Toolbox six each (step 943
recount, confirmed at step 947).  Fresh candidates in
this step were also honestly counted and rejected:
MATLAB Support Package for Ryze Tello Drones, 22
unique plain documented names but only 3 absent (ryze,
ryzelist, ryzesetup; the other 19 already present from
Parrot); MATLAB Support Package for USB Webcams, 6
names and 1 absent (webcamlist); MATLAB Support
Package for IP Cameras, 4 names and 1 absent (ipcam);
MATLAB Support Package for Apple iOS Sensors, 12 names
and 0 absent; Image Acquisition Toolbox Support
Package for GigE Vision Hardware, 7 names and 3 absent
(gigecamlist, gigecam, executeCommand); and ThingSpeak,
2 documented names (thingSpeakRead, thingSpeakWrite),
both absent but below threshold.  The families cored
in notes/fuzz/ were checked to avoid repetition.  So a
fresh family was taken from the official MathWorks
documentation: Communications Toolbox Support Package
for Analog Devices ADALM-Pluto Radio, never built as a
core.  Recounting its official category pages
(Installation and Setup 4 entries, Radio Configuration
8 entries, Radio I/O 6 entries; the other categories
list no functions) gave 18 entries, 10 unique plain
documented names after dropping duplicates, verified
against mr.BUILTINS before building (total 7020 at
check time, moving with parallel lanes; this file adds
exactly 8): 8 absent and 2 already present (info,
capture), exactly passing the threshold of eight.
This step builds all eight absent names findsdr, configurePlutoRadio, findPlutoRadio, sdrdev, sdrrx, sdrtx, designCustomFilter, transmitRepeat.
No other documented plain name remains absent; the two
present names info and capture were not rebuilt.
Contracts from official MathWorks documentation: findsdr reports the status of software-defined radios connected to the host computer; configurePlutoRadio configures ADALM-PLUTO radio firmware; findPlutoRadio reports information about attached radios; sdrdev creates a radio object for specific radio hardware; sdrrx creates a receiver System object for radio hardware; sdrtx creates a transmitter System object for radio hardware; designCustomFilter designs a custom filter for the Analog Devices AD936x RF chip; transmitRepeat downloads a waveform to the radio and repeatedly transmits it over the air.
No real engine: no radio is searched or configured, no
radio/receiver/transmitter object is created, no
filter is designed and no waveform is transmitted;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each
name really stores in this process's registry (Stored
1; NumModels counts that dimension pair, NumType that
type for the pair) and TotalParams/Checksum are
recomputed in closed form from the inputs, Simulated
1.
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz955-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("findsdr configurePlutoRadio findPlutoRadio sdrdev "
         "sdrrx sdrtx designCustomFilter transmitRepeat").split()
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
    for si, seed in enumerate((955, 1955, 2955)):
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
    print(f"fuzz955 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
