#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 974 three-seed differential fuzzer (Lane 1):
TI mmWave Radar compat, half-closing D1-D8 of step
971 (fuzz971-fa.md) in ext_compat974.py.  The step-971
basket is preserved exactly and only real measurable
behaviour and honest fields were added.  Eight new
documented names: the step-971 remainder hasData,
updateProcessingChain from the official MathWorks
category pages, and six documented property names of
the mmWaveRadar, dca1000 and dca1000FileReader
objects (ConfigPort, DataPort, ConfigFile,
RecordLocation, NumDataCubes, CurrentPosition);
eight further documented property names honestly stay
absent (RecordFilePrefix, RecordDuration, MaxFileSize,
ProcessingChain, UpdateRate, RangeResolution,
NumSubframes, FramePeriodicity).  No success is
faked: Launched/Connected and HasMmWaveRadarAccess
are always 0, no radar sensor is connected, no
Hardware Setup screen is launched, no raw serial
command is sent, no ADC data is captured or recorded,
no recording is started or stopped, no recording
status or data availability is checked, no IQ file
is read, no processing chain is updated and no
property is set on real hardware.
The independent reference below is pure-Python closed
form; it does not import the ext module.
"""
import random
import sys

import numpy as np

import mr

OVERRIDES = ("mmWaveRadar mmWaveRadarSetup sendCommand "
             "dca1000 startRecording stopRecording "
             "isRecording dca1000FileReader").split()
NEW = ("hasData updateProcessingChain ConfigPort "
       "DataPort ConfigFile RecordLocation "
       "NumDataCubes CurrentPosition").split()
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


def csum(s):
    return sum(ord(c) for c in s)


def basket(code, dim1, dim2, count, kind, mode,
           specific):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000
            + dim2 * 10 + total,
            1, count, 1, 0, 0, 1,
            len(kind), len(mode),
            len("TIMmWaveRadar"),
            1, count, 2 * count, 0, 0, 1] + specific


def new_row(code, nargs, dim1, dim2, total, texts,
            extra_sum, kind, specific):
    return [code, nargs, dim1, dim2, total,
            code * 100000 + dim1 * 1000
            + dim2 * 10 + total
            + sum(csum(t) for t in texts)
            + extra_sum,
            1, 1, 1, 0, 0, 0, 0, 1,
            len(kind), len("TIMmWaveRadar"),
            1] + specific


def main():
    cases = elements = mismatches = 0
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
            src = "".join(
                f" {v}={OVERRIDES[i]}({m},{p});"
                for i, v in enumerate("abcdefgh"))
            src += "".join(
                f" {v}={NEW[i]}"
                f"('{targets[i]}',{counts[i]});"
                for i, v in enumerate("ijklmnoq"))
            src += f" s=[{fields}];"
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
    print(f"fuzz974 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
