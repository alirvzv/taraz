#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 951 three-seed differential fuzzer (Lane 2):
Streaming Data Framework for MATLAB Production Server
(event stream processing), never cored before; the only
prior mention (step 851) rejected MATLAB Production
Server as server deployment with few plain names, and
the recount of the official MathWorks page "Event
Stream Processing" disproved it: 29 entries, 27 unique
plain documented names after dropping the duplicated
seek and stop, verified against mr.BUILTINS before
building (total 7004 at check time, moving with
parallel lanes; ext_fuzz951 adds exactly 8): 21 absent
and 6 already present (preview, detectImportOptions,
flush, stop, execute, start), passing the threshold of
eight.  This step builds the eight core names
kafkaStream, inMemoryStream, testStream, readtimetable,
writetimetable, seek, eventStreamProcessor, package.
Thirteen more documented plain names remain absent and
unbuilt: identifyingName, eventStreamImportOptions,
ImportOptions, getvartype, setvartype,
detectExportOptions, ExportOptions, readevents,
createTopic, deleteTopic, loggederror, startServer,
stopServer.  Contracts from official MathWorks
documentation: kafkaStream creates a connection to an
event stream in a Kafka topic; inMemoryStream creates
a connection to an event stream hosted by MATLAB
without schema processing applied; testStream creates
the same connection with schema processing applied;
readtimetable reads a timetable from an event stream;
writetimetable writes a timetable to an event stream;
seek sets the read position in an event stream;
eventStreamProcessor applies a stream analytic
function to an event stream; package packages a stream
processing function into a deployable archive
configured by EventStreamProcessor.  No real engine:
no Kafka or server connection is made, no event is
read or written, no position is set, no analytic
function is applied and no archive is packaged;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each
name really stores in this process's registry (Stored
1; NumModels counts that dimension pair, NumType that
type for the pair) and TotalParams/Checksum are
recomputed in closed form from the inputs, Simulated
1.  The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz951-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("kafkaStream inMemoryStream testStream "
         "readtimetable writetimetable seek "
         "eventStreamProcessor package").split()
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
    for si, seed in enumerate((951, 1951, 2951)):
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
    print(f"fuzz951 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
