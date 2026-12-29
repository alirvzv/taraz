#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 974 TI mmWave Radar compat
(Lane 1).

D1-D8 from fuzz971-fa.md, half-closed honestly in
ext_compat974.py.  The one documented absent remainder
of step 971 is taken (hasData) plus seven further
documented names of the same family from the official
MathWorks category pages "Connectivity to TI mmWave
Radar Sensor EVMs" and "Connectivity to TI mmWave
Radar and DCA1000EVM to Capture Raw ADC Data"
(updateProcessingChain) and the documented properties
of the mmWaveRadar, dca1000 and dca1000FileReader
objects of the same support package (ConfigPort,
DataPort, ConfigFile, RecordLocation, NumDataCubes,
CurrentPosition; property-name pattern of step 958);
absence of all eight verified against mr.BUILTINS
before building, total 7092 at the check (moving with
parallel lanes; this file adds exactly 8) and eight
further documented property names of the same objects
honestly stay absent and unbuilt (RecordFilePrefix,
RecordDuration, MaxFileSize, ProcessingChain,
UpdateRate, RangeResolution, NumSubframes,
FramePeriodicity) -- plus 8 overrides of the step-971
names.  The step-971 fuzz basket is preserved exactly,
including argument counts, and only real measurable
behaviour and honest fields were added.  No success is
faked: Launched/Connected are always 0, no radar
sensor is connected, no Hardware Setup screen is
launched, no raw serial command is sent, no ADC data
is captured or recorded, no recording is started or
stopped, no recording status or data availability is
checked, no IQ file is read, no processing chain is
updated and no property is set on real hardware
(HasMmWaveRadarAccess is 0).  The setters really
store in this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (target-name/record
counts).  D1 half: Message, real Kind/Mode/Engine
text and compat counts; single outputs stay registry
structs, not the documented mmWave radar sensor
connection object (pinned).  D2 half: honest zero
HasLaunchedHardwareSetup, real
NumMmWaveRadarSetupSets echo and compat store; no
Hardware Setup screen launched (pinned).  D3 half:
honest zero HasSentRawSerialCommand, real
NumSendCommandSets echo and compat store; no raw
serial command sent (pinned).  D4 half: honest zero
HasConnectedDca1000, real NumDca1000Sets echo and
compat store; no DCA1000EVM connection and no raw ADC
capture (pinned).  D5 half: honest zero
HasStartedRecording, real NumStartRecordingSets echo
and compat store; no recording started (pinned).  D6
half: honest zero HasStoppedRecording, real
NumStopRecordingSets echo and compat store; no
recording stopped (pinned).  D7 half: honest zero
HasCheckedRecordingStatus, real NumIsRecordingSets
echo and compat store; no recording status checked
and documented dca1000-object syntax not taken
(pinned).  D8 half: honest zero HasReadIqDataCube,
real NumDca1000FileReaderSets echo and compat store,
eight documented names built and storing in the
compat registry and computing on data, eight
documented property names honestly absent; nothing
launched or connected (pinned).  Labelled guesses are
in the ext_compat974.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("hasData updateProcessingChain ConfigPort "
       "DataPort ConfigFile RecordLocation "
       "NumDataCubes CurrentPosition").split()
OVERRIDES = ("mmWaveRadar mmWaveRadarSetup sendCommand "
       "dca1000 startRecording stopRecording "
       "isRecording dca1000FileReader").split()
REMAINING = ("RecordFilePrefix RecordDuration "
       "MaxFileSize ProcessingChain UpdateRate "
       "RangeResolution NumSubframes "
       "FramePeriodicity").split()
REJECTED = ("hasDatas updateProcessingChains "
       "ConfigPorts DataPorts ConfigFiles "
       "RecordLocations NumDataCubess "
       "CurrentPositions hasDatax "
       "updateProcessingChainx ConfigPortx "
       "DataPortx").split()
MODES = ["MmWaveRadar", "MmWaveRadarSetup",
         "SendCommand", "Dca1000", "StartRecording",
         "StopRecording", "IsRecording",
         "Dca1000FileReader"]
SPECIFIC = [
    ("HasConnectedMmWaveSensor", "NumMmWaveRadarSets"),
    ("HasLaunchedHardwareSetup",
     "NumMmWaveRadarSetupSets"),
    ("HasSentRawSerialCommand", "NumSendCommandSets"),
    ("HasConnectedDca1000", "NumDca1000Sets"),
    ("HasStartedRecording", "NumStartRecordingSets"),
    ("HasStoppedRecording", "NumStopRecordingSets"),
    ("HasCheckedRecordingStatus", "NumIsRecordingSets"),
    ("HasReadIqDataCube", "NumDca1000FileReaderSets"),
]
NEW_SPECIFIC = [
    ("NumHasDataSets", "HasCheckedDataAvailability",
     "HasDataSetsSet"),
    ("NumUpdateProcessingChainSets",
     "HasUpdatedProcessingChain",
     "UpdateProcessingChainSetsSet"),
    ("NumConfigPortSets", "HasSetConfigPort",
     "ConfigPortSetsSet"),
    ("NumDataPortSets", "HasSetDataPort",
     "DataPortSetsSet"),
    ("NumConfigFileSets", "HasSetConfigFile",
     "ConfigFileSetsSet"),
    ("NumRecordLocationSets", "HasSetRecordLocation",
     "RecordLocationSetsSet"),
    ("NumNumDataCubesSets", "HasReadNumDataCubes",
     "NumDataCubesSetsSet"),
    ("NumCurrentPositionSets", "HasReadCurrentPosition",
     "CurrentPositionSetsSet"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat974(unittest.TestCase):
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
                f" {v}.HasMmWaveRadarAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("TIMmWaveRadar")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([0, 1], 974101, 4)

    def test_d2_setup_fields(self):
        self._pair([1], 974102, 3)

    def test_d3_sendcommand_fields(self):
        self._pair([2], 974103, 2)

    def test_d4_dca1000_fields(self):
        self._pair([3], 974104, 4)

    def test_d5_startrecording_fields(self):
        self._pair([4], 974105, 5)

    def test_d6_stoprecording_fields(self):
        self._pair([5], 974106, 5)

    def test_d7_isrecording_fields(self):
        self._pair([6, 7], 974108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 8)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt974a", "tgt974bb", "tgt974ccc",
                   "tgt974dddd", "tgt974eeeee",
                   "tgt974ffffff", "tgt974ggggggg",
                   "tgt974hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 974201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasMmWaveRadarAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=hasData(123,3); s=h.TargetNameLength;",
                "h=hasData('',3); s=h.TargetNameLength;",
                "h=hasData('a',-1); s=h.NumHasDataSets;",
                "h=updateProcessingChain('a',-1); s=h.NumUpdateProcessingChainSets;",
                "h=ConfigPort('a',-1); s=h.NumConfigPortSets;",
                "h=DataPort('a',-1); s=h.NumDataPortSets;",
                "h=ConfigFile('a',-1); s=h.NumConfigFileSets;",
                "h=RecordLocation('a',-1); s=h.NumRecordLocationSets;",
                "h=NumDataCubes('a',-1); s=h.NumNumDataCubesSets;",
                "h=CurrentPosition('a',-1); s=h.NumCurrentPositionSets;",
                "h=updateProcessingChain('',2); s=h.NumUpdateProcessingChainSets;",
                "h=updateProcessingChain('a',1.5); s=h.NumUpdateProcessingChainSets;",
                "h=ConfigPort(123,1); s=h.NumConfigPortSets;",
                "h=DataPort('a'); s=h.NumDataPortSets;",
                "h=DataPort('a',2,3); s=h.NumDataPortSets;",
                "h=mmWaveRadar(0,4); s=h.Stored;",
                "h=dca1000FileReader(2,-1); s=h.Stored;",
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
            # step-971 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("TIMmWaveRadar"),
                    1, count, 2 * count, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 1,
                    len(kind), len("TIMmWaveRadar"),
                    1] + specific

        targets = ["tgt974a", "tgt974bb", "tgt974ccc",
                   "tgt974dddd", "tgt974eeeee",
                   "tgt974ffffff", "tgt974ggggggg",
                   "tgt974hhhhhhhh"]

        for si, seed in enumerate((974, 1974, 2974)):
            rng = random.Random(seed)
            for case in range(60):
                m = 974000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [974000 + si * 1000 + case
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
                      " {v}.HasMmWaveRadarAccess"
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
                      " {v}.HasMmWaveRadarAccess"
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
        print(f"fuzz974 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=mmWaveRadar(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_setup(self):
        e = env("h=mmWaveRadarSetup(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_sendcommand(self):
        e = env("h=sendCommand(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_dca1000(self):
        e = env("h=dca1000(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_startrecording(self):
        e = env("h=startRecording(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_stoprecording(self):
        e = env("h=stopRecording(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_isrecording(self):
        e = env("h=isRecording(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=hasData('tgt974z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

if __name__ == "__main__":
    unittest.main()
