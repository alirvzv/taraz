#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 979 three-seed differential fuzzer (Lane 2):
AVEVA PI Server Access (Industrial Communication
Toolbox).

The queued candidates of this step were already
cored or mentioned in notes/ and PHASES-fa.md --
OPC UA, ThingSpeak, Database Toolbox, Text
Analytics, Parallel Computing, Instrument Control,
Data Acquisition, OPC Toolbox, Modbus, CAN, XCP,
DDS, ROS, Navigation, Sensor Fusion, Phased Array,
Antenna, RF, Mixed-Signal, SerDes, LTE, 5G, WLAN
and Bluetooth (grep in notes/ and PHASES-fa.md).
The fresh candidate MQTT was also honestly counted
and rejected: 7 plain documented names in Industrial
Communication Toolbox (mqttclient, subscribe, read,
write, unsubscribe, peek, flush) and only 3 absent
(mqttclient, unsubscribe, peek; subscribe, read,
write and flush are present), below the threshold
of eight.  The families cored in notes/fuzz/ and
notes/compat/ were checked to avoid repetition.  So
a fresh family was taken from the official MathWorks
documentation: AVEVA PI Server Access in Industrial
Communication Toolbox (access to PI Asset Framework
and PI Data Archive), never built as a core and with
no AVEVA, piclient or afclient mention in notes/ or
PHASES-fa.md.  Recounting its official reference page
gave 19 unique plain documented names: the PI Asset
Framework part, 12 names (afclient, listDatabases,
selectDatabase, findElementByName, findElementByPath,
findElementByTemplate, findAttributeByPath,
getRootElements, getChildren, getElement, getParent,
getAttributes); the AF data-reading part, 2 more
names (readHistory, listSupportedUnits, with read
shared); and the PI Data Archive part, 5 names
(piclient, tags, read, write, viewer); 19 unique
names in all, verified against mr.BUILTINS before
building (total 7108 at check time, moving with
parallel lanes; this file adds exactly 8): 14 absent
and 5 already present (getChildren, getParent, read,
write, readHistory), passing the threshold of eight.
This step builds the first eight absent names afclient, listDatabases, selectDatabase, getElement, getAttributes, piclient, tags, viewer.
Six documented absent plain names honestly remain
unbuilt: findElementByName, findElementByPath, findElementByTemplate, findAttributeByPath, getRootElements, listSupportedUnits;
the present names were not rebuilt.
Contracts from official MathWorks documentation:
afclient creates a PI Asset Framework client;
listDatabases lists available databases in the
connected AF server; selectDatabase connects the AF
client to a specified database; getElement returns
the parent element of an AF attribute; getAttributes
gets attributes of an AF element by name; piclient
creates a PI Data Archive client; tags lists tags
from PI Data Archive; viewer visualizes data from PI
Data Archive.
No real engine: no AVEVA PI server is connected, no
database, element, attribute or tag is read and no
viewer is opened; Launched and Connected are always
0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz979-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("afclient listDatabases selectDatabase getElement getAttributes piclient tags viewer").split()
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
    for si, seed in enumerate((979, 1979, 2979)):
        rng = random.Random(seed)
        for case in range(90):
            # fresh dimension pair per case: records
            # accumulate 1..8 for that pair
            m = 9000 + si * 1000 + case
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
    print(f"fuzz979 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
