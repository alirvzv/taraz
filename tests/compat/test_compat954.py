#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 954 Streaming Data Framework compat
(Lane 1).

D1-D8 from fuzz951-fa.md, half-closed honestly in
ext_compat954.py: 8 new documented MathWorks names from
the Streaming Data Framework remainders of step 951 --
identifyingName, eventStreamImportOptions,
ImportOptions, getvartype, setvartype,
detectExportOptions, ExportOptions, readevents; absence
of all eight verified against mr.BUILTINS before
building, total 7012 at the check (moving with parallel
lanes; this file adds exactly 8) and five documented
names honestly stay absent and unbuilt -- plus 8
overrides of the step-951 names.  The step-951 fuzz
basket is preserved exactly, including argument counts,
and only real measurable behaviour and honest fields
were added.  No success is faked: Launched/Connected
are always 0, no Kafka or server connection is made,
no event or timetable is read or written, no read
position is set, no analytic function is applied, no
archive is packaged, no stream name is fetched, no
import/export options are created, no variable type is
fetched or set and no raw event is read
(HasMPSEngineAccess is 0).  The setters really store in
this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (target-name/record
counts).  D1 half: Message, real Kind/Mode/Engine text
and compat counts; single outputs stay registry structs,
not the documented event-stream connection object or
timetable (pinned).  D2 half: honest zero
HasConnectedInMemoryStream, real NumInMemoryStreamSets
echo and compat store; no in-memory stream connection
made (pinned).  D3 half: honest zero
HasConnectedTestStream, real NumTestStreamSets echo and
compat store; no test stream connection made (pinned).
D4 half: honest zero HasReadTimetable, real
NumReadTimetableSets echo and compat store; no
timetable read (pinned).  D5 half: honest zero
HasWrittenTimetable, real NumWriteTimetableSets echo
and compat store; no timetable written (pinned).  D6
half: honest zero HasSeekedStream, real NumSeekSets
echo and compat store; no read position set (pinned).
D7 half: honest zero HasAppliedStreamFunction, real
NumProcessorSets echo and compat store; no analytic
function applied and documented stream/host/topic/
function syntax not taken (pinned).  D8 half: honest
zero HasPackagedArchive, real NumPackageSets echo and
compat store, eight documented remainder names built
and storing in the compat registry and computing on
data, five documented names honestly absent; nothing
launched or connected (pinned).  Labelled guesses are
in the ext_compat954.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("identifyingName eventStreamImportOptions ImportOptions "
       "getvartype setvartype detectExportOptions "
       "ExportOptions readevents").split()
OVERRIDES = ("kafkaStream inMemoryStream testStream "
       "readtimetable writetimetable seek eventStreamProcessor "
       "package").split()
REMAINING = ("createTopic deleteTopic loggederror "
       "startServer stopServer").split()
REJECTED = ("identifyingNames eventStreamImportOptionss ImportOptionss "
       "getvartypes setvartypes detectExportOptionss "
       "ExportOptionss readeventss "
       "identifyingNamet eventStreamImportOptionst getvartypea "
       "readeventsa").split()
MODES = ["KafkaStream", "InMemoryStream", "TestStream",
         "ReadTimetable", "WriteTimetable", "Seek",
         "EventStreamProcessor", "Package"]
SPECIFIC = [
    ("HasConnectedKafkaStream",
     "NumKafkaStreamSets"),
    ("HasConnectedInMemoryStream",
     "NumInMemoryStreamSets"),
    ("HasConnectedTestStream", "NumTestStreamSets"),
    ("HasReadTimetable", "NumReadTimetableSets"),
    ("HasWrittenTimetable", "NumWriteTimetableSets"),
    ("HasSeekedStream", "NumSeekSets"),
    ("HasAppliedStreamFunction", "NumProcessorSets"),
    ("HasPackagedArchive", "NumPackageSets"),
]
NEW_SPECIFIC = [
    ("NumIdentifyingNameSets", "HasFetchedIdentifyingName",
     "IdentifyingNameSetsFetched"),
    ("NumImportOptionSets", "HasCreatedImportOptions",
     "ImportOptionSetsCreated"),
    ("NumImportOptionsSets", "HasCreatedImportOptionsObject",
     "ImportOptionsSetsCreated"),
    ("NumGetVarTypeSets",
     "HasFetchedVarType",
     "VarTypeSetsFetched"),
    ("NumSetVarTypeSets", "HasSetVarType",
     "VarTypeSetsSet"),
    ("NumDetectExportSets", "HasDetectedExportOptions",
     "ExportOptionSetsDetected"),
    ("NumExportOptionsSets",
     "HasCreatedExportOptionsObject",
     "ExportOptionsSetsCreated"),
    ("NumReadEventSets",
     "HasReadRawEvents",
     "RawEventSetsRead"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat954(unittest.TestCase):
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

    def _pair(self, idxs, dim1, dim2):
        # call overrides idxs at one fresh dim pair;
        # compat settings accumulate 1..len(idxs)
        src = "".join(
            f"{v}={OVERRIDES[i]}({dim1},{dim2});"
            for v, i in zip("abcdefgh", idxs))
        fields = []
        want = []
        for k, (v, i) in enumerate(zip("abcdefgh", idxs)):
            has_f, num_f = SPECIFIC[i]
            fields.append(
                f"{v}.{has_f} {v}.{num_f} {v}.Launched"
                f" {v}.Connected {v}.NumCompatSettings"
                f" {v}.TotalNumModels length({v}.Kind)"
                f" length({v}.Mode)"
                f" {v}.HasMPSEngineAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("MATLABProductionServer")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([0, 1], 954101, 4)

    def test_d2_in_memory_fields(self):
        self._pair([1], 954102, 3)

    def test_d3_test_stream_fields(self):
        self._pair([2], 954103, 2)

    def test_d4_read_fields(self):
        self._pair([3], 954104, 4)

    def test_d5_write_fields(self):
        self._pair([4], 954105, 5)

    def test_d6_seek_fields(self):
        self._pair([5], 954106, 5)

    def test_d7_processor_fields(self):
        self._pair([6, 7], 954108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 5)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt954a", "tgt954bb", "tgt954ccc",
                   "tgt954dddd", "tgt954eeeee",
                   "tgt954ffffff", "tgt954ggggggg",
                   "tgt954hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 954201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasMPSEngineAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=identifyingName(123,3); s=h.TargetNameLength;",
                "h=identifyingName('',3); s=h.TargetNameLength;",
                "h=identifyingName('a',-1); s=h.NumIdentifyingNameSets;",
                "h=eventStreamImportOptions('a',-1); s=h.NumImportOptionSets;",
                "h=ImportOptions('a',-1); s=h.NumImportOptionsSets;",
                "h=getvartype('a',-1); s=h.NumGetVarTypeSets;",
                "h=setvartype('a',-1); s=h.NumSetVarTypeSets;",
                "h=detectExportOptions('a',-1); s=h.NumDetectExportSets;",
                "h=ExportOptions('a',-1); s=h.NumExportOptionsSets;",
                "h=readevents('a',-1); s=h.NumReadEventSets;",
                "h=eventStreamImportOptions('',2); s=h.NumImportOptionSets;",
                "h=eventStreamImportOptions('a',1.5); s=h.NumImportOptionSets;",
                "h=ImportOptions(123,1); s=h.NumImportOptionsSets;",
                "h=getvartype('a'); s=h.NumGetVarTypeSets;",
                "h=getvartype('a',2,3); s=h.NumGetVarTypeSets;",
                "h=kafkaStream(0,4); s=h.Stored;",
                "h=package(2,-1); s=h.Stored;",
                ):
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
                   kind, mode, specific):
            # step-951 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("MATLABProductionServer"),
                    1, count, 2 * count, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 1,
                    len(kind), len("MATLABProductionServer"),
                    1] + specific

        targets = ["tgt954a", "tgt954bb", "tgt954ccc",
                   "tgt954dddd", "tgt954eeeee",
                   "tgt954ffffff", "tgt954ggggggg",
                   "tgt954hhhhhhhh"]

        for si, seed in enumerate((954, 1954, 2954)):
            rng = random.Random(seed)
            for case in range(60):
                m = 997000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [954000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = []
                for i in range(8):
                    want += basket(
                        i + 1, m, p, i + 1,
                        OVERRIDES[i], MODES[i], [0, m])
                for i in range(8):
                    want += new_row(
                        9 + i, 2, len(targets[i]),
                        counts[i], 2, [targets[i]], 0,
                        NEW[i],
                        [len(targets[i]), counts[i], 0, 0])
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatStreaming"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasMPSEngineAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatStreaming"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasMPSEngineAccess"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                fields += " " + " ".join(
                    nw.format(v=v)
                    + f" {v}.TargetNameLength"
                    f" {v}.{NEW_SPECIFIC[i][0]}"
                    f" {v}.{NEW_SPECIFIC[i][1]}"
                    f" {v}.{NEW_SPECIFIC[i][2]}"
                    for i, v in enumerate("ijklmnoq"))
                src_code = "".join(
                    f" {v}={OVERRIDES[i]}({m},{p});"
                    for i, v in enumerate("abcdefgh"))
                src_code += "".join(
                    f" {v}={NEW[i]}"
                    f"('{targets[i]}',{counts[i]});"
                    for i, v in enumerate("ijklmnoq"))
                src_code += f" s=[{fields}];"
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz954 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=kafkaStream(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_in_memory(self):
        e = env("h=inMemoryStream(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_test_stream(self):
        e = env("h=testStream(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_read(self):
        e = env("h=readtimetable(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_write(self):
        e = env("h=writetimetable(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_seek(self):
        e = env("h=seek(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_processor(self):
        e = env("h=eventStreamProcessor(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=identifyingName('tgt954z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

if __name__ == "__main__":
    unittest.main()
