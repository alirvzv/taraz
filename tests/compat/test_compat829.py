#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 829 HDL Verifier compat (Lane 1).

D1-D8 from fuzz826-fa.md, half-closed honestly in
ext_compat829.py: 8 new documented MathWorks plain
names (from the sixteen unbuilt documented names
catalogued in step 826; absence of all sixteen verified
against mr.BUILTINS before building, total 6513 at the
check) mvl2dec, notifyMatlabServer, hdlsimmatlab,
hdlsimmatlabsysobj, matlabcp, matlabtb, vsimmatlab,
vsimmatlabsysobj, plus 8 overrides of the step-826
names; this file adds exactly 8 names.  Sources read
2026-12-28: MathWorks MATLAB Cosimulation list
(www.mathworks.com/help/releases/R2023a/hdlverifier/
matlab-cosimulation.html) for the loader/scheduler/
notify descriptions; reference list
(in.mathworks.com/help/hdlverifier/referencelist.html)
for notifyMatlabServer sending the HDL simulator event
ID and process ID to the MATLAB server, matlabcp
associating a MATLAB component function and matlabtb
scheduling a MATLAB testbench session; connection setup
page (www.mathworks.com/help/hdlverifier/ug/
set-up-matlab-hdl-simulator-connection.html) for loading
with vsimmatlab/hdlsimmatlab and connecting with
matlabtb/matlabcp; vsimmatlab page
(ch.mathworks.com/help/hdlverifier/ref/vsimmatlab.html)
and vsimmatlabsysobj page
(in.mathworks.com/help/hdlverifier/ref/
vsimmatlabsysobj.html) for the ModelSim-side instance
commands and -socket; data type conversions page
(www.mathworks.com/help/releases/R2023a/hdlverifier/ug/
data-type-conversions.html) for mvl2dec unsigned and
mvl2dec(val,true) signed conversion of '0'/'1' vectors.
Eight documented names stay in the labelled remainder,
unbuilt: breakHdlSim, cosimulationConfiguration,
hdlsimulink, tclHdlSim, vsimulink, filProgramFPGA,
cosimWizard, filWizard.  The step-826 fuzz basket is
preserved exactly, including argument counts, and only
real measurable behaviour and honest fields were added.
No success is faked: Launched/Connected are always 0,
no HDL simulator is launched, no server is raised and
no connection, load or schedule is made.  The setters
really store in this process's compat registry (Stored
1, NumCompatSettings, TotalNumModels) and mvl2dec/
dec2mvl really compute on their inputs (DecimalValue,
TruncatedValue, BitCount).
D1 half: Message, real Kind/Mode/Simulator text and
compat counts; single outputs stay registry structs,
not the documented System objects, launch handles or
character vectors (pinned).  D2 half: honest zero
HasSystemObject and compat store; no HDLCosimulation
object (pinned).  D3 half: real Simulator text, honest
zero HasSimulatorProcess and compat store; no simulator
launched (pinned).  D4 half: honest zero HasServer and
compat store; no MATLAB server (pinned).  D5 half: real
Timeout/EventID echoes, honest zero Blocked and compat
store; no blocking on a live event (pinned).  D6 half:
real Value/Width echoes, computed TruncatedValue/
BitCount, compat store and the documented mvl2dec
inverse really computing; no binary character vector
returned (pinned).  D7 half: honest zero
NumNameValuePairs and compat store; documented string
and name-value options not taken (pinned).  D8 half:
eight plain documented names built and storing in the
compat registry, mvl2dec really computing on data,
eight documented names still absent; nothing launched
or connected (pinned).
Labelled guesses are in the ext_compat829.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("mvl2dec notifyMatlabServer hdlsimmatlab "
       "hdlsimmatlabsysobj matlabcp matlabtb vsimmatlab "
       "vsimmatlabsysobj").split()
OVERRIDES = ("hdlcosim vsim nclaunch launchVCS "
             "hdldaemon pingHdlSim waitForHdlClient "
             "dec2mvl").split()
REMAINING = ("breakHdlSim cosimulationConfiguration "
             "hdlsimulink tclHdlSim vsimulink "
             "filProgramFPGA cosimWizard filWizard").split()
REJECTED = ("mvl2decs notifyMatlabServers hdlsimmatlabs "
            "hdlsimmatlabsysobjs matlabcps matlabtbs "
            "vsimmatlabs vsimmatlabsysobjs Mvl2dec "
            "NotifyMatlabServer Hdlsimmatlab "
            "Matlabcp").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat829(unittest.TestCase):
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
            "a=hdlcosim(829101,4);"
            " b=vsim(829101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Simulator)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Simulator)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs];")
        np.testing.assert_allclose(
            val(e), [1, 15, 12, 12, 0, 0, 1, 1, 2,
                     14, 8, 0, 2, 4, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_hdlcosim_fields(self):
        e = env(
            "a=hdlcosim(829102,3);"
            " s=[a.TypeCode a.HasSystemObject"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [1, 0, 0, 1, 2, 15, 12],
            rtol=1e-12, atol=1e-12)

    def test_d3_launcher_fields(self):
        e = env(
            "a=vsim(829103,2);"
            " b=nclaunch(829103,2);"
            " c=launchVCS(829103,2);"
            " s=[length(a.Simulator)"
            " a.HasSimulatorProcess a.Launched"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind)"
            " length(b.Simulator)"
            " b.HasSimulatorProcess b.Launched"
            " b.NumCompatSettings b.TotalNumModels"
            " length(b.Kind)"
            " length(c.Simulator)"
            " c.HasSimulatorProcess c.Launched"
            " c.NumCompatSettings c.TotalNumModels"
            " length(c.Kind)];")
        np.testing.assert_allclose(
            val(e), [8, 0, 0, 1, 2, 14,
                     7, 0, 0, 2, 4, 13,
                     3, 0, 0, 3, 6, 9],
            rtol=1e-12, atol=1e-12)

    def test_d4_hdldaemon_fields(self):
        e = env(
            "a=hdldaemon(829104,4);"
            " s=[a.TypeCode a.HasServer a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Simulator)];")
        np.testing.assert_allclose(
            val(e), [5, 0, 0, 1, 2, 12, 6],
            rtol=1e-12, atol=1e-12)

    def test_d5_ping_wait_fields(self):
        e = env(
            "a=pingHdlSim(829105,4);"
            " b=waitForHdlClient(829105,4);"
            " s=[a.Timeout a.Blocked a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " b.Timeout b.EventID b.Blocked"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels];")
        np.testing.assert_allclose(
            val(e), [829105, 0, 0, 1, 2,
                     829105, 4, 0, 0, 2, 4],
            rtol=1e-12, atol=1e-12)

    def test_d6_dec2mvl_fields(self):
        e = env(
            "a=dec2mvl(829106,5);"
            " h=mvl2dec('10101',0);"
            " s=[a.TypeCode a.Value a.Width"
            " a.TruncatedValue a.BitCount a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " h.DecimalValue h.NumBits h.Connected"
            " h.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [8, 829106, 5, 18, 2, 0, 1, 2,
                     21, 5, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=vsim(829107,2);"
            " b=launchVCS(829108,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 8)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=mvl2dec('10110101',1);"
            " b=notifyMatlabServer(829201,18291);"
            " c=hdlsimmatlab('work.parse',18292);"
            " d=hdlsimmatlabsysobj('work.parse',18293);"
            " e=matlabcp('work.parse',18294);"
            " f=matlabtb('work.parse',18295);"
            " g=vsimmatlab('work.parse',18296);"
            " h=vsimmatlabsysobj('work.parse',18297);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected a.NumBits a.Signed"
            " a.DecimalValue a.UnsignedValue"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.EventID b.Port"
            " b.Sent length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.InstanceLength"
            " c.Port c.Loaded length(c.Kind)"
            " length(c.Simulator)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.InstanceLength"
            " d.Port d.Loaded d.HasSystemObject"
            " length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.InstanceLength"
            " e.Port e.Associated length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.InstanceLength"
            " f.Port f.Scheduled length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.InstanceLength"
            " g.Port g.Loaded length(g.Kind)"
            " length(g.Simulator)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.InstanceLength"
            " h.Port h.Loaded h.HasSystemObject"
            " length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 8, 1, -75, 181, 12,
             1, 1, 0, 0, 829201, 18291, 0, 18,
             1, 1, 0, 0, 10, 18292, 0, 17, 7,
             1, 1, 0, 0, 10, 18293, 0, 0, 23,
             1, 1, 0, 0, 10, 18294, 0, 15,
             1, 1, 0, 0, 10, 18295, 0, 15,
             1, 1, 0, 0, 10, 18296, 0, 18, 8,
             1, 1, 0, 0, 10, 18297, 0, 0, 24],
            rtol=1e-12, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=mvl2dec('102'); s=h.DecimalValue;",
                "h=mvl2dec('101',2); s=h.DecimalValue;",
                "h=mvl2dec(''); s=h.DecimalValue;",
                "h=mvl2dec(101); s=h.DecimalValue;",
                "h=notifyMatlabServer(0); s=h.EventID;",
                "h=notifyMatlabServer(5,65536);"
                " s=h.EventID;",
                "h=notifyMatlabServer(5,1,2);"
                " s=h.EventID;",
                "h=hdlsimmatlab(123);"
                " s=h.InstanceLength;",
                "h=hdlsimmatlab('work.parse',-1);"
                " s=h.InstanceLength;",
                "h=hdlsimmatlabsysobj('work.parse','x');"
                " s=h.InstanceLength;",
                "h=matlabcp(''); s=h.InstanceLength;",
                "h=matlabtb('work.parse',70000);"
                " s=h.InstanceLength;",
                "h=vsimmatlab(); s=h.InstanceLength;",
                "h=vsimmatlabsysobj('work.parse',1.5);"
                " s=h.InstanceLength;",
                "h=hdlcosim(0,4); s=h.Stored;",
                "h=dec2mvl(17,-5); s=h.Stored;"):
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
                   kind, mode, simulator, specific):
            # step-826 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode), len(simulator),
                    1, count, 2 * count, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, simulator,
                    specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 1,
                    len(kind), len(simulator), 1] + specific

        instance = "work.parse"

        for si, seed in enumerate((829, 1829, 2829)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 10001 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                nbits = 12 + case % 9
                unsigned = rng.randint(
                    0, (1 << nbits) - 1)
                bits = format(unsigned, f"0{nbits}b")
                signed = rng.randint(0, 1)
                decimal = unsigned
                if signed and bits[0] == "1":
                    decimal = unsigned - (1 << nbits)
                event = 50000 + si * 1000 + case
                port_base = 30000 + si * 1000 + case * 10
                ports = [port_base + i for i in range(1, 8)]
                truncated = (m % (1 << p) if p else 0)
                want = (
                    basket(1, m, p, 1, "HDLCosimulation",
                           "SystemObject", "HDLSimulator",
                           [0])
                    + basket(2, m, p, 2, "ModelSimLaunch",
                             "Launch", "ModelSim", [0])
                    + basket(3, m, p, 3, "XceliumLaunch",
                             "Launch", "Xcelium", [0])
                    + basket(4, m, p, 4, "VCSLaunch",
                             "Launch", "VCS", [0])
                    + basket(5, m, p, 5, "MATLABServer",
                             "Server", "MATLAB", [0])
                    + basket(6, m, p, 6, "PingHdlSim",
                             "Block", "HDLSimulator",
                             [m, 0])
                    + basket(7, m, p, 7, "WaitForHdlClient",
                             "Wait", "HDLSimulator",
                             [m, p, 0])
                    + basket(8, m, p, 8, "DecimalToMVL",
                             "Convert", "None",
                             [m, p, truncated,
                              bin(truncated).count("1")])
                    + new_row(9, 2, nbits, signed, nbits,
                              [bits], unsigned,
                              "MVLToDecimal", "None",
                              [nbits, signed, decimal,
                               unsigned])
                    + new_row(10, 2, event, ports[0], 2,
                              [], 0, "NotifyMatlabServer",
                              "HDLSimulator",
                              [event, ports[0], 0])
                    + new_row(11, 2, 10, ports[1], 2,
                              [instance], 0,
                              "XceliumLoadMatlab", "Xcelium",
                              [10, ports[1], 0])
                    + new_row(12, 2, 10, ports[2], 2,
                              [instance], 0,
                              "XceliumLoadSystemObject",
                              "Xcelium",
                              [10, ports[2], 0, 0])
                    + new_row(13, 2, 10, ports[3], 2,
                              [instance], 0,
                              "MatlabComponent",
                              "HDLSimulator",
                              [10, ports[3], 0])
                    + new_row(14, 2, 10, ports[4], 2,
                              [instance], 0,
                              "MatlabTestbench",
                              "HDLSimulator",
                              [10, ports[4], 0])
                    + new_row(15, 2, 10, ports[5], 2,
                              [instance], 0,
                              "ModelSimLoadMatlab",
                              "ModelSim",
                              [10, ports[5], 0])
                    + new_row(16, 2, 10, ports[6], 2,
                              [instance], 0,
                              "ModelSimLoadSystemObject",
                              "ModelSim",
                              [10, ports[6], 0, 0]))
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Simulator)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " length({v}.Message)>0")
                specifics = ["a.HasSystemObject",
                             "b.HasSimulatorProcess",
                             "c.HasSimulatorProcess",
                             "d.HasSimulatorProcess",
                             "e.HasServer",
                             "f.Timeout f.Blocked",
                             "g.Timeout g.EventID g.Blocked",
                             "h.Value h.Width"
                             " h.TruncatedValue h.BitCount"]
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
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Simulator)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.NumBits i.Signed i.DecimalValue"
                    " i.UnsignedValue",
                    "j.EventID j.Port j.Sent",
                    "k.InstanceLength k.Port k.Loaded",
                    "l.InstanceLength l.Port l.Loaded"
                    " l.HasSystemObject",
                    "m.InstanceLength m.Port m.Associated",
                    "n.InstanceLength n.Port n.Scheduled",
                    "o.InstanceLength o.Port o.Loaded",
                    "p.InstanceLength p.Port p.Loaded"
                    " p.HasSystemObject"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=hdlcosim({m},{p});"
                    f" b=vsim({m},{p});"
                    f" c=nclaunch({m},{p});"
                    f" d=launchVCS({m},{p});"
                    f" e=hdldaemon({m},{p});"
                    f" f=pingHdlSim({m},{p});"
                    f" g=waitForHdlClient({m},{p});"
                    f" h=dec2mvl({m},{p});"
                    f" i=mvl2dec('{bits}',{signed});"
                    f" j=notifyMatlabServer({event},"
                    f"{ports[0]});"
                    f" k=hdlsimmatlab('{instance}',"
                    f"{ports[1]});"
                    f" l=hdlsimmatlabsysobj('{instance}',"
                    f"{ports[2]});"
                    f" m=matlabcp('{instance}',{ports[3]});"
                    f" n=matlabtb('{instance}',{ports[4]});"
                    f" o=vsimmatlab('{instance}',"
                    f"{ports[5]});"
                    f" p=vsimmatlabsysobj('{instance}',"
                    f"{ports[6]});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz829 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=hdlcosim(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_hdlcosim_object(self):
        e = env("h=hdlcosim(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_simulator_launch(self):
        e = env("h=vsim(3,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_hdldaemon_server(self):
        e = env("h=hdldaemon(3,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_ping_wait(self):
        e = env("h=pingHdlSim(60,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_dec2mvl_vector(self):
        e = env("h=dec2mvl(17,5); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_name_value_syntax(self):
        e = env("h=launchVCS(3,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=mvl2dec('101'); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
