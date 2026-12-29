#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 951 MATLAB Production Server event
stream processing (Lane 2).

The queued candidates did not pass the threshold of
eight absent plain documented names: Simulink Check
one, Wireless HDL Toolbox two, MATLAB Coder three,
Motor Control Blockset zero and Simulink Desktop
Real-Time and Vision HDL Toolbox six each (step 943
recount, confirmed at step 947).  The families cored
in notes/fuzz/ were checked to avoid repetition.  So a
fresh family was taken from the official MathWorks
documentation: the Streaming Data Framework for MATLAB
Production Server (event stream processing, including
Kafka), never built as a core; the only prior mention
(step 851) rejected MATLAB Production Server as server
deployment with few plain names, and the recount of
the official MathWorks page "Event Stream Processing"
disproved it: 29 entries, 27 unique plain documented
names after dropping the duplicated seek and stop,
verified against mr.BUILTINS before building (total
7004 at check time, moving with parallel lanes; this
file adds exactly 8): 21 absent and 6 already present
(preview, detectImportOptions, flush, stop, execute,
start), passing the threshold of eight.  This step
builds the eight core names kafkaStream,
inMemoryStream, testStream, readtimetable,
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
1.  Seeded fuzz (three seeds) compares against the
independent closed-form reference below, mirrored in
fuzz/fuzz951_mps_stream.py.  Deviations D1-D8 in
fuzz951-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("kafkaStream inMemoryStream testStream readtimetable writetimetable seek eventStreamProcessor package").split()
REJECTED = ("kafkaStreams inMemoryStreams testStreams readtimetables writetimetables seeks eventStreamProcessors packages kafkaStreamm inMemoryStreamm testStreamm seekk").split()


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


class TestFuzz951(unittest.TestCase):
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
            "a=kafkaStream(11,4); b=inMemoryStream(11,4); c=testStream(11,4); d=readtimetable(11,4); e=writetimetable(11,4); f=seek(11,4); g=eventStreamProcessor(11,4); h=package(11,4);"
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
                "h=kafkaStream(0,4); s=h.Stored;",
                "h=kafkaStream(2); s=h.Stored;",
                "h=inMemoryStream(0,4); s=h.Stored;",
                "h=inMemoryStream(2.5,4); s=h.Stored;",
                "h=testStream(0,4); s=h.Stored;",
                "h=testStream([3 3],4); s=h.Stored;",
                "h=readtimetable(0,4); s=h.Stored;",
                "h=readtimetable(3,1,2); s=h.Stored;",
                "h=writetimetable(0,4); s=h.Stored;",
                "h=writetimetable(); s=h.Stored;",
                "h=seek(0,4); s=h.Stored;",
                "h=seek([2 2],4); s=h.Stored;",
                "h=eventStreamProcessor(0,4); s=h.Stored;",
                "h=eventStreamProcessor(2,4,5); s=h.Stored;",
                "h=package(0,4); s=h.Stored;",
                "h=package(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((951, 1951, 2951)):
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
                    f"a=kafkaStream({m},{p});"
                    f" b=inMemoryStream({m},{p});"
                    f" c=testStream({m},{p});"
                    f" d=readtimetable({m},{p});"
                    f" e=writetimetable({m},{p});"
                    f" f=seek({m},{p});"
                    f" g=eventStreamProcessor({m},{p});"
                    f" h=package({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz951 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=kafkaStream(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_in_memory(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=inMemoryStream(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_test_stream(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=testStream(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_read(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=readtimetable(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_write(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=writetimetable(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_seek(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=seek(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_processor(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=eventStreamProcessor(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=package(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
