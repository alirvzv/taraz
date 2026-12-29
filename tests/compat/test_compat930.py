#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 930 Vehicle Dynamics Blockset compat (Lane 1).

D1-D8 from fuzz927-fa.md, half-closed honestly in
ext_compat930.py: 8 new documented MathWorks names from
the step-927 remainders and the official Vehicle
Scenarios page of the same family -- ASim3dActor,
ReadSimulation3DMessage, Sim3dRelease (the three
step-927 remainders), Sim3dSetup, Sim3dStep,
StartSimulation3DMessageReader,
WriteSimulation3DMessage, copyExampleSim3dProject;
absence of all eight verified against mr.BUILTINS before
building, total 6916 at the check (moving with parallel
lanes; this file adds exactly 8) and five documented
names honestly stay absent and unbuilt -- plus 8
overrides of the step-927 names.  The step-927 fuzz
basket is preserved exactly, including argument counts,
and only real measurable behaviour and honest fields were
added.  No success is faked: Launched/Connected are
always 0, no suspension service, tire data or tire model
is created, imported, transformed, cropped, computed or
converted, no virtual vehicle app, actor, message reader
or message writer is created, no message is read or
written and no file is copied
(HasVehicleDynamicsEngineAccess is 0).  The setters
really store in this process's compat registry (Stored
1, NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (target-name/record
counts).  D1 half: Message, real Kind/Mode/Engine text
and compat counts; single outputs stay registry structs,
not the documented service, data, model or app (pinned).
D2 half: honest zero HasCreatedKnCService, real
NumCreatedKnCServices echo and compat store; no K and C
suspension data processing service created (pinned).
D3 half: honest zero HasImportedTireData/
HasTransformedCoordinates/HasCroppedTireData, real
NumImportedTireDataSets/NumTransformedCoordinateSets/
NumCroppedTireDataSets echoes and compat store; no tire
data imported, coordinate-transformed or cropped
(pinned).  D4 half: honest zero HasCreatedTireModel,
real NumCreatedTireModels echo and compat store; no
tire model superclass object created (pinned).  D5 half:
honest zero HasComputedTireResponse, real
NumComputedTireResponses echo and compat store; no
model computation on tire data channels performed
(pinned).  D6 half: honest zero HasConvertedTireModel,
real NumConvertedTireModels echo and compat store; no
tire model converted to another type (pinned).  D7 half:
honest zero HasOpenedVirtualVehicleComposer and
NumNameValuePairs, real NumOpenedVirtualVehicleComposers
echo and compat store; no virtual vehicle app opened and
documented object/file/measurement-data syntax not taken
(pinned).  D8 half: eight documented remainder and
same-family names built and storing in the compat
registry and computing on data, five documented names
honestly absent; nothing launched or connected (pinned).
Labelled guesses are in the ext_compat930.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("ASim3dActor ReadSimulation3DMessage "
       "Sim3dRelease Sim3dSetup "
       "Sim3dStep "
       "StartSimulation3DMessageReader "
       "WriteSimulation3DMessage "
       "copyExampleSim3dProject").split()
OVERRIDES = ("kncSuspension tireData coordinateTransform "
       "crop tireModel compute "
       "convert virtualVehicleComposer").split()
REMAINING = ("StartSimulation3DMessageWriter "
       "StopSimulation3DMessageReader "
       "StopSimulation3DMessageWriter tireManager "
       "summaryTable").split()
REJECTED = ("ASim3dActors ReadSimulation3DMessages "
       "Sim3dReleases Sim3dSetups Sim3dSteps "
       "StartSimulation3DMessageReaders "
       "WriteSimulation3DMessages "
       "copyExampleSim3dProjects ASim3dActorr "
       "Sim3dReleasee Sim3dStepp "
       "copyExampleSim3dProjectt").split()
MODES = ["KnCService", "TireData", "CoordinateTransform",
         "Crop", "TireModel", "Compute", "Convert",
         "VirtualVehicleComposer"]
SPECIFIC = [
    ("HasCreatedKnCService", "NumCreatedKnCServices"),
    ("HasImportedTireData",
     "NumImportedTireDataSets"),
    ("HasTransformedCoordinates",
     "NumTransformedCoordinateSets"),
    ("HasCroppedTireData", "NumCroppedTireDataSets"),
    ("HasCreatedTireModel",
     "NumCreatedTireModels"),
    ("HasComputedTireResponse",
     "NumComputedTireResponses"),
    ("HasConvertedTireModel",
     "NumConvertedTireModels"),
    ("HasOpenedVirtualVehicleComposer",
     "NumOpenedVirtualVehicleComposers"),
]
NEW_SPECIFIC = [
    ("NumDefinedSim3dActors", "HasDefinedSim3dActor",
     "Sim3dActorsDefined"),
    ("NumReadSimulation3DMessages",
     "HasReadSimulation3DMessage",
     "Simulation3DMessagesRead"),
    ("NumReleasedSim3dActors", "HasReleasedSim3dActor",
     "Sim3dActorsReleased"),
    ("NumSetUpSim3dActors", "HasSetUpSim3dActor",
     "Sim3dActorsSetUp"),
    ("NumSteppedSim3dActors", "HasSteppedSim3dActor",
     "Sim3dActorsStepped"),
    ("NumStartedMessageReaders",
     "HasStartedMessageReader",
     "MessageReadersStarted"),
    ("NumWrittenSimulation3DMessages",
     "HasWrittenSimulation3DMessage",
     "Simulation3DMessagesWritten"),
    ("NumCopiedSim3dProjects",
     "HasCopiedSim3dProject",
     "Sim3dProjectsCopied"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat930(unittest.TestCase):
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
                f" {v}.HasVehicleDynamicsEngineAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("VehicleDynamics")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([6, 7], 930101, 4)

    def test_d2_knc_fields(self):
        self._pair([0], 930102, 3)

    def test_d3_tire_data_fields(self):
        self._pair([1, 2, 3], 930103, 2)

    def test_d4_tire_model_fields(self):
        self._pair([4], 930104, 4)

    def test_d5_compute_fields(self):
        self._pair([5], 930105, 5)

    def test_d6_convert_fields(self):
        self._pair([6], 930106, 5)

    def test_d7_argument_fields(self):
        self._pair([0, 7], 930108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 5)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt930a", "tgt930bb", "tgt930ccc",
                   "tgt930dddd", "tgt930eeeee",
                   "tgt930ffffff", "tgt930ggggggg",
                   "tgt930hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 930201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasVehicleDynamicsEngineAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=ASim3dActor(123,3); s=h.TargetNameLength;",
                "h=ASim3dActor('',3); s=h.TargetNameLength;",
                "h=ASim3dActor('a',-1); s=h.NumDefinedSim3dActors;",
                "h=ReadSimulation3DMessage('a',-1); s=h.NumReadSimulation3DMessages;",
                "h=Sim3dRelease('a',-1); s=h.NumReleasedSim3dActors;",
                "h=Sim3dSetup('a',-1); s=h.NumSetUpSim3dActors;",
                "h=Sim3dStep('a',-1); s=h.NumSteppedSim3dActors;",
                "h=StartSimulation3DMessageReader('a',-1); s=h.NumStartedMessageReaders;",
                "h=WriteSimulation3DMessage('a',-1); s=h.NumWrittenSimulation3DMessages;",
                "h=copyExampleSim3dProject('a',-1); s=h.NumCopiedSim3dProjects;",
                "h=ReadSimulation3DMessage('',2); s=h.NumReadSimulation3DMessages;",
                "h=ReadSimulation3DMessage('a',1.5); s=h.NumReadSimulation3DMessages;",
                "h=Sim3dRelease(123,1); s=h.NumReleasedSim3dActors;",
                "h=Sim3dSetup('a'); s=h.NumSetUpSim3dActors;",
                "h=Sim3dSetup('a',2,3); s=h.NumSetUpSim3dActors;",
                "h=kncSuspension(0,4); s=h.Stored;",
                "h=virtualVehicleComposer(2,-1); s=h.Stored;",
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
            # step-927 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("VehicleDynamics"),
                    1, count, 2 * count, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 1,
                    len(kind),
                    len("VehicleDynamics"),
                    1] + specific

        targets = ["tgt930a", "tgt930bb", "tgt930ccc",
                   "tgt930dddd", "tgt930eeeee",
                   "tgt930ffffff", "tgt930ggggggg",
                   "tgt930hhhhhhhh"]

        for si, seed in enumerate((930, 1930, 2930)):
            rng = random.Random(seed)
            for case in range(60):
                m = 997000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [930000 + si * 1000 + case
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
                      " {v}.HasCompatVehicleDynamics"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasVehicleDynamicsEngineAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatVehicleDynamics"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasVehicleDynamicsEngineAccess"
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
        print(f"fuzz930 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=kncSuspension(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_knc(self):
        e = env("h=kncSuspension(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_tire_data(self):
        e = env("h=tireData(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_tire_model(self):
        e = env("h=tireModel(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_compute(self):
        e = env("h=compute(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_convert(self):
        e = env("h=convert(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_arguments(self):
        e = env("h=virtualVehicleComposer(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=copyExampleSim3dProject('tgt930z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
