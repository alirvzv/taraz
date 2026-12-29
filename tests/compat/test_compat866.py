#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 866 MATLAB Support Package for Parrot
Drones compat (Lane 1).

D1-D8 from fuzz863-fa.md, half-closed honestly in
ext_compat866.py: 8 new documented MathWorks names --
the seven-name step-863 remainder moveback, movedown,
moveleft, moveright, moveup, snapshot, closePreview
plus BatteryLevel, the documented parrot-object
property (battery percentage) from the official parrot
page; absence of all eight verified against
mr.BUILTINS before building, total 6660 at the check
-- plus 8 overrides of the step-863 names; this file
adds exactly 8 names.  Sources (from the step-863
catalog, read 2026-12-28): package overview
(se.mathworks.com/help/matlab/parrotio.html); drone
navigation page (uk.mathworks.com/help/matlab/
parrotio-drone-navigation.html); image acquisition
page (se.mathworks.com/help/matlab/
parrotio-drone-camera-image-acquisition.html); parrot
page (se.mathworks.com/help/matlab/supportpkg/
parrot.html).  Four documented parrot-object
properties stay in the labelled remainder, unbuilt:
Name, ID, State, AvailableCameras.  The step-863 fuzz
basket is preserved exactly, including argument
counts, and only real measurable behaviour and honest
fields were added.  No success is faked:
Launched/Connected are always 0, no drone is
connected, no flight happens, no takeoff, landing or
abort runs, no drone moves or turns, no height is
read, no FPV camera opens, no image is acquired, no
preview is closed and no battery level is read and no
hardware runs (HasHardware is 0).  The setters really
store in this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (BatteryPercent,
name/record counts).  D1 half: Message, real
Kind/Mode/Engine text and compat counts; single
outputs stay registry structs, not the documented
drone-connection object (pinned).  D2 half: honest
zero HasDrone, real NumDrones echo and compat store;
no drone connected (pinned).  D3 half: honest zero
HasFlight, real NumTakeoffs/NumLandings/NumAborts
echoes and compat store; no flight (pinned).  D4
half: honest zero HasMovement, real NumMoves/NumTurns
echoes and compat store; no drone moves (pinned).
D5 half: honest zero HasHeightValue, real NumReads
echo and compat store; no height read (pinned).  D6
half: honest zero HasCamera, real NumCameras echo and
compat store; no FPV camera opens (pinned).  D7 half:
honest zero NumNameValuePairs and compat store;
documented drone-object plus optional duration/angle
syntax not taken (pinned).  D8 half: eight documented
names built and storing in the compat registry and
computing on data, four documented properties still
absent; nothing launched, connected or run on
hardware (pinned).  Labelled guesses are in the
ext_compat866.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("moveback movedown moveleft moveright moveup "
       "snapshot closePreview BatteryLevel").split()
OVERRIDES = ("parrot takeoff land abort moveforward "
             "turn readHeight camera").split()
REMAINING = "Name ID State AvailableCameras".split()
REJECTED = ("movebacks movedowns movelefts moverights "
            "moveups snapshots closePreviews "
            "BatteryLevels Moveback Moveup Snapshot "
            "ClosePreview").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat866(unittest.TestCase):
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
            "a=readHeight(866101,4);"
            " b=camera(866101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasHardware];")
        np.testing.assert_allclose(
            val(e), [1, 10, 4, 6, 0, 0, 1, 1, 2,
                     6, 7, 0, 2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_drone_fields(self):
        e = env(
            "a=parrot(866102,3);"
            " s=[a.HasDrone a.NumDrones"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 866102, 0, 1, 2, 6, 7],
            rtol=1e-12, atol=1e-12)

    def test_d3_flight_fields(self):
        e = env(
            "a=takeoff(866103,2);"
            " b=land(866103,2);"
            " c=abort(866103,2);"
            " s=[a.HasFlight a.NumTakeoffs"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasFlight b.NumLandings"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " c.HasFlight c.NumAborts"
            " c.Connected c.NumCompatSettings"
            " c.TotalNumModels length(c.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 866103, 0, 1, 2, 7, 6,
                     0, 866103, 0, 2, 4, 4,
                     0, 866103, 0, 3, 6, 5],
            rtol=1e-12, atol=1e-12)

    def test_d4_navigation_fields(self):
        e = env(
            "a=moveforward(866104,4);"
            " b=turn(866104,4);"
            " s=[a.HasMovement a.NumMoves"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasMovement b.NumTurns"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 866104, 0, 1, 2, 11, 8,
                     0, 866104, 0, 2, 4, 4, 8],
            rtol=1e-12, atol=1e-12)

    def test_d5_read_height_fields(self):
        e = env(
            "a=readHeight(866105,5);"
            " s=[a.HasHeightValue a.NumReads"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardware];")
        np.testing.assert_allclose(
            val(e), [0, 866105, 0, 1, 2, 10, 4, 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_camera_fields(self):
        e = env(
            "a=camera(866106,5);"
            " s=[a.HasCamera a.NumCameras"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardware];")
        np.testing.assert_allclose(
            val(e), [0, 866106, 0, 1, 2, 6, 7, 0],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=turn(866108,2);"
            " b=readHeight(866109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 4)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=moveback('drone866a',866201);"
            " b=movedown('drone866b',866202);"
            " c=moveleft('drone866c',866203);"
            " d=moveright('drone866d',866204);"
            " e=moveup('drone866e',866205);"
            " f=snapshot('drone866f',866206);"
            " g=closePreview('drone866g',866207);"
            " h=BatteryLevel('drone866h',50);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.DroneNameLength a.NumMoves"
            " a.HasMovement a.MovesMade"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.DroneNameLength"
            " b.NumMoves b.HasMovement"
            " b.MovesMade length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.DroneNameLength"
            " c.NumMoves c.HasMovement"
            " c.MovesMade length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.DroneNameLength"
            " d.NumMoves d.HasMovement"
            " d.MovesMade length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.DroneNameLength"
            " e.NumMoves e.HasMovement"
            " e.MovesMade length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.DroneNameLength"
            " f.NumSnapshots f.HasImage"
            " f.ImagesAcquired length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.DroneNameLength"
            " g.NumCloses g.HasPreview"
            " g.PreviewsClosed length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.DroneNameLength"
            " h.BatteryPercent h.HasBatteryLevel"
            " h.BatteryLevelsRead length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 9, 866201, 0, 0, 8,
             1, 1, 0, 0, 9, 866202, 0, 0, 8,
             1, 1, 0, 0, 9, 866203, 0, 0, 8,
             1, 1, 0, 0, 9, 866204, 0, 0, 9,
             1, 1, 0, 0, 9, 866205, 0, 0, 6,
             1, 1, 0, 0, 9, 866206, 0, 0, 8,
             1, 1, 0, 0, 9, 866207, 0, 0, 12,
             1, 1, 0, 0, 9, 50, 0, 0, 12],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=moveback(123,3);"
                " s=h.DroneNameLength;",
                "h=moveback('',3);"
                " s=h.DroneNameLength;",
                "h=moveback('a',-1); s=h.NumMoves;",
                "h=movedown('a',-1); s=h.NumMoves;",
                "h=moveleft('',2); s=h.NumMoves;",
                "h=moveleft('a',1.5); s=h.NumMoves;",
                "h=moveright(123,1); s=h.NumMoves;",
                "h=moveup('a',-1); s=h.NumMoves;",
                "h=snapshot('a',-1);"
                " s=h.NumSnapshots;",
                "h=snapshot('',1); s=h.NumSnapshots;",
                "h=closePreview('a',1.5);"
                " s=h.NumCloses;",
                "h=closePreview('',1); s=h.NumCloses;",
                "h=BatteryLevel('a',-1);"
                " s=h.BatteryPercent;",
                "h=BatteryLevel('a',101);"
                " s=h.BatteryPercent;",
                "h=BatteryLevel('a');"
                " s=h.BatteryPercent;",
                "h=moveright('a',-2); s=h.NumMoves;",
                "h=parrot(0,4); s=h.Stored;",
                "h=takeoff(2,-1); s=h.Stored;"):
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
            # step-863 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("PARROT"),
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
                    len("PARROT"),
                    1] + specific

        drone = "drone866x"

        for si, seed in enumerate((866, 1866, 2866)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 966000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                num_back = 630000 + si * 1000 + case
                num_down = 640000 + si * 1000 + case
                num_left = 650000 + si * 1000 + case
                num_right = 660000 + si * 1000 + case
                num_up = 670000 + si * 1000 + case
                num_snap = 680000 + si * 1000 + case
                num_close = 700000 + si * 1000 + case
                battery = 1 + case % 99
                want = (
                    basket(1, m, p, 1, "parrot",
                           "Connect", [0, m])
                    + basket(2, m, p, 2, "takeoff",
                             "Flight", [0, m])
                    + basket(3, m, p, 3, "land",
                             "Flight", [0, m])
                    + basket(4, m, p, 4, "abort",
                             "Flight", [0, m])
                    + basket(5, m, p, 5, "moveforward",
                             "Navigate", [0, m])
                    + basket(6, m, p, 6, "turn",
                             "Navigate", [0, m])
                    + basket(7, m, p, 7, "readHeight",
                             "Read", [0, m])
                    + basket(8, m, p, 8, "camera",
                             "Connect", [0, m])
                    + new_row(9, 2, len(drone),
                              num_back, 2, [drone], 0,
                              "MoveBack",
                              [len(drone), num_back,
                               0, 0])
                    + new_row(10, 2, len(drone),
                              num_down, 2, [drone], 0,
                              "MoveDown",
                              [len(drone), num_down,
                               0, 0])
                    + new_row(11, 2, len(drone),
                              num_left, 2, [drone], 0,
                              "MoveLeft",
                              [len(drone), num_left,
                               0, 0])
                    + new_row(12, 2, len(drone),
                              num_right, 2, [drone], 0,
                              "MoveRight",
                              [len(drone), num_right,
                               0, 0])
                    + new_row(13, 2, len(drone),
                              num_up, 2, [drone], 0,
                              "MoveUp",
                              [len(drone), num_up,
                               0, 0])
                    + new_row(14, 2, len(drone),
                              num_snap, 2, [drone], 0,
                              "Snapshot",
                              [len(drone), num_snap,
                               0, 0])
                    + new_row(15, 2, len(drone),
                              num_close, 2, [drone], 0,
                              "ClosePreview",
                              [len(drone), num_close,
                               0, 0])
                    + new_row(16, 2, len(drone),
                              battery, 2, [drone], 0,
                              "BatteryLevel",
                              [len(drone), battery,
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
                      " {v}.HasHardware"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasDrone a.NumDrones",
                    "b.HasFlight b.NumTakeoffs",
                    "c.HasFlight c.NumLandings",
                    "d.HasFlight d.NumAborts",
                    "e.HasMovement e.NumMoves",
                    "f.HasMovement f.NumTurns",
                    "g.HasHeightValue g.NumReads",
                    "h.HasCamera h.NumCameras"]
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
                      " {v}.HasHardware"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.DroneNameLength i.NumMoves"
                    " i.HasMovement i.MovesMade",
                    "j.DroneNameLength j.NumMoves"
                    " j.HasMovement j.MovesMade",
                    "k.DroneNameLength k.NumMoves"
                    " k.HasMovement k.MovesMade",
                    "l.DroneNameLength l.NumMoves"
                    " l.HasMovement l.MovesMade",
                    "m.DroneNameLength m.NumMoves"
                    " m.HasMovement m.MovesMade",
                    "n.DroneNameLength n.NumSnapshots"
                    " n.HasImage n.ImagesAcquired",
                    "o.DroneNameLength o.NumCloses"
                    " o.HasPreview o.PreviewsClosed",
                    "p.DroneNameLength p.BatteryPercent"
                    " p.HasBatteryLevel"
                    " p.BatteryLevelsRead"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=parrot({m},{p});"
                    f" b=takeoff({m},{p});"
                    f" c=land({m},{p});"
                    f" d=abort({m},{p});"
                    f" e=moveforward({m},{p});"
                    f" f=turn({m},{p});"
                    f" g=readHeight({m},{p});"
                    f" h=camera({m},{p});"
                    f" i=moveback('{drone}',"
                    f"{num_back});"
                    f" j=movedown('{drone}',"
                    f"{num_down});"
                    f" k=moveleft('{drone}',"
                    f"{num_left});"
                    f" l=moveright('{drone}',"
                    f"{num_right});"
                    f" m=moveup('{drone}',"
                    f"{num_up});"
                    f" n=snapshot('{drone}',"
                    f"{num_snap});"
                    f" o=closePreview('{drone}',"
                    f"{num_close});"
                    f" p=BatteryLevel('{drone}',"
                    f"{battery});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz866 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=parrot(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_drone_connection(self):
        e = env("h=parrot(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_flight(self):
        e = env("h=takeoff(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_navigation(self):
        e = env("h=moveforward(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_read_height(self):
        e = env("h=readHeight(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_camera(self):
        e = env("h=camera(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_drone_syntax(self):
        e = env("h=turn(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=moveback('drone866z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
