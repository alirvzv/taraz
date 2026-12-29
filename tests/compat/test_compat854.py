#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 854 Wireless Testbench compat
(Lane 1).

D1-D8 from fuzz851-fa.md, half-closed honestly in
ext_compat854.py: 8 new documented MathWorks plain
names, the first eight of the seventeen-name step-851
remainder -- captureOutputs, isCapturing, getRadioTime,
referenceLockedStatus, hasGPSDO, gpsLockedStatus,
setTimeNextPPS, usrp; absence of all seventeen verified
against mr.BUILTINS before building, total 6612 at the
check -- plus 8 overrides of the step-851 names; this
file adds exactly 8 names.  Sources (from the step-851
catalog, read 2026-12-28): basebandTransceiver page
(fr.mathworks.com/help/wireless-testbench/ref/
basebandtransceiver.html); preambleDetector page
(uk.mathworks.com/help/wireless-testbench/ref/
preambledetector.html); time-synchronize page
(mathworks.com/help/wireless-testbench/ug/
time-synchronize-operations.html).  Nine documented
names stay in the labelled remainder, unbuilt:
plotThreshold, plotDetectionSignals, loLockedStatus,
getTimeLastPPS, getGPSTime, getGPSNMEA,
setCommandTime, getCommandTime, clearCommandTime.
The step-851 fuzz basket is preserved exactly,
including argument counts, and only real measurable
behaviour and honest fields were added.  No success
is faked: Launched/Connected are always 0, no radio
is configured, no IQ waveform is transmitted or
captured, no detection happens and no wt.radio.*
object is built and no hardware runs (HasRadio and
HasIQStream are 0).  The setters really store in
this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (PPSOffset, name/record
counts).  D1 half: Message, real Kind/Mode/Engine
text and compat counts; single outputs stay registry
structs, not the documented SDR-configuring program
object (pinned).  D2 half: honest zero
HasTransceiver, real NumRadios echo and compat store;
no baseband transceiver radio configured (pinned).
D3 half: honest zero HasTransmitter/HasReceiver,
real NumSamples echoes and compat store; no IQ
waveform transmitted or captured (pinned).  D4 half:
honest zero HasPreambleDetector/HasEnergyDetector,
real NumSamples echoes and compat store; no signal
detection or capture happens (pinned).  D5 half:
honest zero HasRadioConfig, real NumConfigurations
echo and compat store; no saved radio configuration
listed (pinned).  D6 half: honest zero
HasTransmission/HasCapture, real NumStops echoes and
compat store; no real transmission or capture stopped
(pinned).  D7 half: honest zero NumNameValuePairs and
compat store; documented radio setup name and
name-value property syntax not taken (pinned).  D8
half: eight plain documented names built and storing
in the compat registry and computing on data, nine
documented names and the wt.radio.* classes still
absent; nothing launched, connected or run on
hardware (pinned).  Labelled guesses are in the
ext_compat854.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("captureOutputs isCapturing getRadioTime "
       "referenceLockedStatus hasGPSDO "
       "gpsLockedStatus setTimeNextPPS usrp").split()
OVERRIDES = ("basebandTransceiver basebandTransmitter "
             "basebandReceiver preambleDetector "
             "energyDetector radioConfigurations "
             "stopTransmission stopCapture").split()
REMAINING = ("plotThreshold plotDetectionSignals "
             "loLockedStatus getTimeLastPPS getGPSTime "
             "getGPSNMEA setCommandTime getCommandTime "
             "clearCommandTime").split()
REJECTED = ("captureOutputss isCapturings "
            "getRadioTimes referenceLockedStatuss "
            "hasGPSDOs gpsLockedStatuss "
            "setTimeNextPPSs usrps CaptureOutputs "
            "IsCapturing GetRadioTime Usrp").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat854(unittest.TestCase):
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

    def test_d1_message_and_kind(self):
        e = env(
            "a=energyDetector(854101,4);"
            " b=stopCapture(854101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasRadio b.HasIQStream];")
        np.testing.assert_allclose(
            val(e), [1, 14, 6, 17, 0, 0, 1, 1, 2,
                     11, 4, 0, 2, 4, 0, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_transceiver_fields(self):
        e = env(
            "a=basebandTransceiver(854102,3);"
            " s=[a.HasTransceiver a.NumRadios"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 854102, 0, 1, 2, 19, 9],
            rtol=1e-12, atol=1e-12)

    def test_d3_transmitter_receiver_fields(self):
        e = env(
            "a=basebandTransmitter(854103,2);"
            " b=basebandReceiver(854103,2);"
            " s=[a.HasTransmitter a.NumSamples"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasReceiver b.NumSamples"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 854103, 0, 1, 2, 19,
                     0, 854103, 0, 2, 4, 16],
            rtol=1e-12, atol=1e-12)

    def test_d4_detector_fields(self):
        e = env(
            "a=preambleDetector(854104,4);"
            " b=energyDetector(854104,4);"
            " s=[a.HasPreambleDetector a.NumSamples"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasEnergyDetector b.NumSamples"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 854104, 0, 1, 2, 16,
                     0, 854104, 0, 2, 4, 14],
            rtol=1e-12, atol=1e-12)

    def test_d5_configurations_fields(self):
        e = env(
            "a=radioConfigurations(854105,5);"
            " s=[a.HasRadioConfig a.NumConfigurations"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasIQStream];")
        np.testing.assert_allclose(
            val(e), [0, 854105, 0, 1, 2, 19, 5, 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_stop_fields(self):
        e = env(
            "a=stopTransmission(854106,5);"
            " b=stopCapture(854106,5);"
            " s=[a.HasTransmission a.NumStops"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasCapture b.NumStops"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 854106, 0, 1, 2, 16,
                     0, 854106, 0, 2, 4, 11],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=preambleDetector(854108,2);"
            " b=radioConfigurations(854109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 9)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=captureOutputs('radio854a',854201);"
            " b=isCapturing('radio854b',854202);"
            " c=getRadioTime('radio854c',854203);"
            " d=referenceLockedStatus"
            "('radio854d',854204);"
            " e=hasGPSDO('radio854e',854205);"
            " f=gpsLockedStatus('radio854f',854206);"
            " g=setTimeNextPPS('radio854g',0.25);"
            " h=usrp('radio854h',854208);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.RadioNameLength a.NumOutputs"
            " a.HasCaptureOutputs a.OutputsReturned"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.RadioNameLength"
            " b.NumChannels b.IsCapturing"
            " b.HasCaptureState length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.RadioNameLength"
            " c.NumSamples c.RadioTimeSeconds"
            " c.HasRadioTime length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.RadioNameLength"
            " d.NumChecks d.ReferenceLocked"
            " d.HasReferenceLock length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.RadioNameLength"
            " e.NumDevices e.GPSDOAvailable"
            " e.HasGPSDOCheck length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.RadioNameLength"
            " f.NumChecks f.GPSLocked"
            " f.HasGPSLock length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.RadioNameLength"
            " g.PPSOffset g.TimeSet"
            " g.HasPPSTime length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.RadioNameLength"
            " h.NumRadios h.HasUSRPDevice"
            " h.DevicesReturned length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 9, 854201, 0, 0, 14,
             1, 1, 0, 0, 9, 854202, 0, 0, 11,
             1, 1, 0, 0, 9, 854203, 0, 0, 12,
             1, 1, 0, 0, 9, 854204, 0, 0, 21,
             1, 1, 0, 0, 9, 854205, 0, 0, 8,
             1, 1, 0, 0, 9, 854206, 0, 0, 15,
             1, 1, 0, 0, 9, 0.25, 0, 0, 14,
             1, 1, 0, 0, 9, 854208, 0, 0, 4],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=captureOutputs(123,3);"
                " s=h.RadioNameLength;",
                "h=captureOutputs('',3);"
                " s=h.RadioNameLength;",
                "h=captureOutputs('a',-1);"
                " s=h.NumOutputs;",
                "h=isCapturing(123,2);"
                " s=h.NumChannels;",
                "h=isCapturing('a',0);"
                " s=h.NumChannels;",
                "h=getRadioTime('',2); s=h.NumSamples;",
                "h=getRadioTime('a',-1);"
                " s=h.NumSamples;",
                "h=referenceLockedStatus('a',1.5);"
                " s=h.NumChecks;",
                "h=hasGPSDO('a',-1); s=h.NumDevices;",
                "h=gpsLockedStatus(123,2);"
                " s=h.NumChecks;",
                "h=setTimeNextPPS('a',-0.5);"
                " s=h.PPSOffset;",
                "h=setTimeNextPPS('a',1);"
                " s=h.PPSOffset;",
                "h=usrp('a',0); s=h.NumRadios;",
                "h=usrp('a'); s=h.NumRadios;",
                "h=usrp('',1); s=h.NumRadios;",
                "h=hasGPSDO('a',1.5); s=h.NumDevices;",
                "h=gpsLockedStatus('a',-2);"
                " s=h.NumChecks;",
                "h=basebandTransceiver(0,4);"
                " s=h.Stored;",
                "h=stopCapture(2,-1); s=h.Stored;"):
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
            # step-851 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("WirelessTestbench"),
                    1, count, 2 * count, 0, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 0, 1,
                    len(kind),
                    len("WirelessTestbench"),
                    1] + specific

        radio = "radio854x"

        for si, seed in enumerate((854, 1854, 2854)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 954000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                num_outputs = 630000 + si * 1000 + case
                num_channels = 640000 + si * 1000 + case
                num_samples = 650000 + si * 1000 + case
                num_checks_d = 660000 + si * 1000 + case
                num_devices = 670000 + si * 1000 + case
                num_checks_f = 680000 + si * 1000 + case
                offset = 0.01 * (1 + case % 9)
                num_radios = 700000 + si * 1000 + case
                want = (
                    basket(1, m, p, 1,
                           "basebandTransceiver",
                           "Configure", [0, m])
                    + basket(2, m, p, 2,
                             "basebandTransmitter",
                             "Configure", [0, m])
                    + basket(3, m, p, 3,
                             "basebandReceiver",
                             "Configure", [0, m])
                    + basket(4, m, p, 4,
                             "preambleDetector",
                             "Detect", [0, m])
                    + basket(5, m, p, 5, "energyDetector",
                             "Detect", [0, m])
                    + basket(6, m, p, 6,
                             "radioConfigurations",
                             "Query", [0, m])
                    + basket(7, m, p, 7,
                             "stopTransmission",
                             "Stop", [0, m])
                    + basket(8, m, p, 8, "stopCapture",
                             "Stop", [0, m])
                    + new_row(9, 2, len(radio),
                              num_outputs, 2, [radio], 0,
                              "CaptureOutputs",
                              [len(radio), num_outputs,
                               0, 0])
                    + new_row(10, 2, len(radio),
                              num_channels, 2, [radio], 0,
                              "IsCapturing",
                              [len(radio), num_channels,
                               0, 0])
                    + new_row(11, 2, len(radio),
                              num_samples, 2, [radio], 0,
                              "GetRadioTime",
                              [len(radio), num_samples,
                               0, 0])
                    + new_row(12, 2, len(radio),
                              num_checks_d, 2, [radio], 0,
                              "ReferenceLockedStatus",
                              [len(radio), num_checks_d,
                               0, 0])
                    + new_row(13, 2, len(radio),
                              num_devices, 2, [radio], 0,
                              "HasGPSDO",
                              [len(radio), num_devices,
                               0, 0])
                    + new_row(14, 2, len(radio),
                              num_checks_f, 2, [radio], 0,
                              "GPSLockedStatus",
                              [len(radio), num_checks_f,
                               0, 0])
                    + new_row(15, 2, len(radio), offset, 2,
                              [radio], 0, "SetTimeNextPPS",
                              [len(radio), offset, 0, 0])
                    + new_row(16, 2, len(radio),
                              num_radios, 2, [radio], 0,
                              "USRP",
                              [len(radio), num_radios,
                               0, 0]))
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasRadio"
                      " {v}.HasIQStream"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasTransceiver a.NumRadios",
                    "b.HasTransmitter b.NumSamples",
                    "c.HasReceiver c.NumSamples",
                    "d.HasPreambleDetector d.NumSamples",
                    "e.HasEnergyDetector e.NumSamples",
                    "f.HasRadioConfig"
                    " f.NumConfigurations",
                    "g.HasTransmission g.NumStops",
                    "h.HasCapture h.NumStops"]
                fields = " ".join(
                    ov.format(v=v) + " " + spec
                    for v, spec in zip("abcdefgh",
                                       specifics))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasRadio"
                      " {v}.HasIQStream"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.RadioNameLength i.NumOutputs"
                    " i.HasCaptureOutputs"
                    " i.OutputsReturned",
                    "j.RadioNameLength j.NumChannels"
                    " j.IsCapturing"
                    " j.HasCaptureState",
                    "k.RadioNameLength k.NumSamples"
                    " k.RadioTimeSeconds"
                    " k.HasRadioTime",
                    "l.RadioNameLength l.NumChecks"
                    " l.ReferenceLocked"
                    " l.HasReferenceLock",
                    "m.RadioNameLength m.NumDevices"
                    " m.GPSDOAvailable"
                    " m.HasGPSDOCheck",
                    "n.RadioNameLength n.NumChecks"
                    " n.GPSLocked"
                    " n.HasGPSLock",
                    "o.RadioNameLength o.PPSOffset"
                    " o.TimeSet"
                    " o.HasPPSTime",
                    "p.RadioNameLength p.NumRadios"
                    " p.HasUSRPDevice"
                    " p.DevicesReturned"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=basebandTransceiver({m},{p});"
                    f" b=basebandTransmitter({m},{p});"
                    f" c=basebandReceiver({m},{p});"
                    f" d=preambleDetector({m},{p});"
                    f" e=energyDetector({m},{p});"
                    f" f=radioConfigurations({m},{p});"
                    f" g=stopTransmission({m},{p});"
                    f" h=stopCapture({m},{p});"
                    f" i=captureOutputs('{radio}',"
                    f"{num_outputs});"
                    f" j=isCapturing('{radio}',"
                    f"{num_channels});"
                    f" k=getRadioTime('{radio}',"
                    f"{num_samples});"
                    f" l=referenceLockedStatus"
                    f"('{radio}',{num_checks_d});"
                    f" m=hasGPSDO('{radio}',"
                    f"{num_devices});"
                    f" n=gpsLockedStatus('{radio}',"
                    f"{num_checks_f});"
                    f" o=setTimeNextPPS('{radio}',"
                    f"{offset!r});"
                    f" p=usrp('{radio}',{num_radios});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz854 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=basebandTransceiver(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_transceiver_object(self):
        e = env("h=basebandTransceiver(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_transmit_capture(self):
        e = env("h=basebandTransmitter(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_detectors(self):
        e = env("h=preambleDetector(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_radio_configurations(self):
        e = env("h=radioConfigurations(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_stop_functions(self):
        e = env("h=stopTransmission(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_radio_syntax(self):
        e = env("h=energyDetector(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=captureOutputs('radio854z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
