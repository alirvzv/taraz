#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 738 SimBiology Toolbox (Lane 2).

Candidates checked by grep in PHASES-fa.md/BACKLOG-fa.md
and the fuzz*.md list: Simulink Design Verifier,
Polyspace, HDL Verifier and Simulink PLC Coder give
fewer than twenty absent documented simple names, and
Simulink Real-Time, Simulink Design Optimization,
Model-Based Calibration Toolbox and Embedded Coder are
almost entirely dotted APIs (slrealtime.*, sdo.*,
mbc.*, coder.*), so all eight were rejected honestly
and SimBiology chosen, never fuzzed before: 30 absent
documented simple names, absence verified against
mr.BUILTINS before building (total 5885 at the check,
moving with parallel lanes); this file adds exactly 30.
Contracts from the official MathWorks SimBiology
reference pages: sbiomodel, addcompartment,
addspecies, addparameter, addreaction with reaction
strings 'A -> B' / 'null' / reversible '<->',
addevent trigger/action, sbiovariant/addvariant/
addcontent with {'parameter','k','Value',v} content,
sbiodose 'schedule'/'repeat' with TargetName/Amount/
Time/Rate/Interval/RepeatCount, adddose,
addobservable, addconfigset/sbioconfigset with
StopTime/SolverType, getvariant/getdose/getconfigset,
sbioselect 'Type'/'Name' pairs, sbiosimulate returning
SimData or [t,x,names] with dose and variant arguments,
sbiosteadystate, sbiofit, sbioensemblerun,
sbioensemblestats, sbioaccelerate, sbioexport,
sbioimport, sbiosaveproject, sbioloadproject,
sbioroot, selectbyname.  There is no real SimBiology
engine: an in-memory registry, RK4 on a fixed 51-point
output grid, reaction rates from the ReactionRate
expression or a default mass-action law.  Seeded fuzz
(three seeds) compares a random linear chain with
source, bolus dose and variant against an independent
matrix-exponential reference below.  Deviations D1-D8
in fuzz738-fa.md; D1, D2, D3, D5, D6 and D7 pins
removed by step 741 (ext_compat741.py), D4 and D8
remain pinned expectedFailure.
"""
import math
import random
import unittest

import numpy as np
from scipy.linalg import expm

import mr

NAMES = ("sbiomodel sbioroot addcompartment addspecies "
         "addparameter addreaction addevent addvariant "
         "adddose addobservable addconfigset getvariant "
         "getdose getconfigset sbioselect sbiovariant "
         "sbiodose sbioconfigset sbiosimulate "
         "sbiosteadystate sbiofit sbioensemblerun "
         "sbioensemblestats sbioaccelerate sbioexport "
         "sbioimport sbioloadproject sbiosaveproject "
         "addcontent selectbyname").split()
# Gholam step1522: dropped from REJECTED (later built for documented use): addParameter
REJECTED = ("sbioModel sbioSimulate addSpecies "
            "addReaction addCompartment "
            "sbioSelect sbioVariant sbioDose "
            "sbioConfigset sbioSteadystate "
            "sbioFit").split()
SETUP = ("m=sbiomodel('pk738'); "
         "c=addcompartment(m,'central',1); "
         "addspecies(c,'A',10); addspecies(c,'B',0); "
         "addparameter(m,'k',0.5); "
         "addreaction(m,'A -> B','ReactionRate','k*A'); ")


def env(src):
    return mr.run_source(src).env


def reference_chain(k0, exits, init, stop, dose_t=None,
                    dose_amt=0.0, rows=(0, 10, 25, 50)):
    """Independent matrix-exponential chain solution.

    x' = A x + b with source k0 into S1, exit rates
    exits[i] from Si to Si+1 (last to null); optional
    bolus into S1 at dose_t, recorded post-dose.
    Returns {row: [species..., total]} on the 51-point
    output grid.
    """
    n = len(exits)
    A = np.zeros((n, n))
    for i, e in enumerate(exits):
        A[i, i] = -e
        if i:
            A[i, i - 1] = exits[i - 1]
    b = np.zeros(n)
    b[0] = k0
    aug = np.zeros((n + 1, n + 1))
    aug[:n, :n] = A
    aug[:n, n] = b

    def advance(x, dt):
        if dt <= 0:
            return x
        v = expm(aug * dt) @ np.append(x, 1.0)
        return v[:n]

    out = {}
    x = np.asarray(init, dtype=float)
    t = 0.0
    dosed = dose_t is None
    for row in range(51):
        tt = stop * row / 50.0
        if not dosed and tt >= dose_t - 1e-12:
            x = advance(x, dose_t - t)
            t = dose_t
            x = x.copy()
            x[0] += dose_amt
            dosed = True
        x = advance(x, tt - t)
        t = tt
        if row in rows:
            out[row] = list(x) + [float(x.sum())]
    return out


class TestFuzz738(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NAMES), 30)
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 11)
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
        # documented PK workflow: A -> B, k=0.5, StopTime
        # default 10; exact exponential decay
        e = env(SETUP + "[t,x,names]=sbiosimulate(m);"
                " s=[x(end,1) x(end,2) numel(t)];")
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(),
            [10 * math.exp(-5), 10 - 10 * math.exp(-5),
             51], rtol=1e-6)
        # schedule bolus dose at t=2 and repeat dose
        e = env(SETUP +
                "d=sbiodose('bolus','schedule');"
                " d.TargetName='A'; d.Amount=5; d.Time=2;"
                " cs=sbioconfigset('cs','StopTime',10);"
                " sd=sbiosimulate(m,cs,d);"
                " r=sbiodose('rep','repeat');"
                " r.TargetName='A'; r.Amount=5; r.Time=0;"
                " r.Interval=2; r.RepeatCount=1;"
                " sd2=sbiosimulate(m,cs,r);"
                " s=[sd.Data(end,1) sd2.Data(end,1)];")
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(),
            [(10 * math.exp(-1) + 5) * math.exp(-4),
             (10 + 5) * math.exp(-5)
             + 5 * math.exp(-4)], rtol=1e-6)
        # infusion dose: Rate 2 over Amount 4 from t=0
        e = env(SETUP +
                "d=sbiodose('inf','schedule');"
                " d.TargetName='A'; d.Amount=4; d.Time=0;"
                " d.Rate=2;"
                " sd=sbiosimulate(m,getconfigset(m),d);"
                " s=sd.Data(11,1);")
        # t=2: A = 10 e^-1 + (2/0.5)(1-e^-1)
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(),
            [10 * math.exp(-1)
             + 4 * (1 - math.exp(-1))], rtol=1e-6)
        # variant + addcontent, observable, selectbyname,
        # sbioselect, steady state (mass conserved)
        e = env(SETUP +
                "addobservable(m,'total','A + B');"
                " v=sbiovariant('fast');"
                " v=addcontent(v,"
                "{'parameter','k','Value',1});"
                " addvariant(m,v);"
                " sd=sbiosimulate(m,getconfigset(m),"
                "getvariant(m,'fast'));"
                " sel=selectbyname(sd,'total');"
                " p=sbioselect(m,'Type','parameter',"
                "'Name','k');"
                " [ok,ss]=sbiosteadystate(m);"
                " s=[sd.Data(end,1) sel.Data(end,1) "
                "p.Value ok ss.Data(1,2)];")
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(),
            [10 * math.exp(-10), 10, 0.5, 1, 10],
            rtol=1e-6, atol=1e-8)
        # event: at t>=5 add 10 to A
        e = env(SETUP +
                "addevent(m,'time >= 5',{'A = A + 10'});"
                " sd=sbiosimulate(m); s=sd.Data(end,1);")
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(),
            [(10 * math.exp(-2.5) + 10)
             * math.exp(-2.5)], rtol=1e-5)
        # reversible reaction equilibrium A<->B, k=0.5
        # both ways via explicit rate expression
        e = env("m=sbiomodel('rev738');"
                " c=addcompartment(m,'central',1);"
                " addspecies(c,'A',10);"
                " addspecies(c,'B',0);"
                " addparameter(m,'k',0.5);"
                " addreaction(m,'A <-> B',"
                "'ReactionRate','k*A - k*B');"
                " sd=sbiosimulate(m);"
                " s=[sd.Data(end,1) sd.Data(end,2)];")
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(), [5, 5],
            atol=1e-3)
        # bimolecular A + B -> C against independent RK4
        e = env("m=sbiomodel('bi738');"
                " c=addcompartment(m,'central',1);"
                " addspecies(c,'A',3);"
                " addspecies(c,'B',2);"
                " addspecies(c,'C',0);"
                " addparameter(m,'k',0.4);"
                " addreaction(m,'A + B -> C',"
                "'ReactionRate','k*A*B');"
                " cs=sbioconfigset('cs','StopTime',5);"
                " sd=sbiosimulate(m,cs);"
                " s=sd.Data(end,:);")
        y = np.array([3.0, 2.0, 0.0])
        h = 5.0 / 20000
        for _ in range(20000):
            def f(v):
                r = 0.4 * v[0] * v[1]
                return np.array([-r, -r, r])
            k1, k2 = f(y), f(y + h * f(y) / 2)
            k3 = f(y + h * k2 / 2)
            k4 = f(y + h * k3)
            y = y + h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(), y,
            rtol=1e-6)
        # ensemble + stats, fit recovery, export/import,
        # save/load project, accelerate, sbioroot
        e = env(SETUP +
                "v1=sbiovariant('a',"
                "{'parameter','k','Value',0.25});"
                " v2=sbiovariant('b',"
                "{'parameter','k','Value',1});"
                " st=sbioensemblestats("
                "sbioensemblerun(m,{v1,v2}));"
                " t=[0;2;4;6;10]; y=10*exp(-0.5*t);"
                " r=sbiofit(m,t,y,'k','A',0.3);"
                " sbioexport(m,'pk738exp');"
                " m2=sbioimport('pk738exp');"
                " sbiosaveproject('pk738proj',m);"
                " m3=sbioloadproject('pk738proj');"
                " acc=sbioaccelerate(m).Accelerated;"
                " root=sbioroot;"
                " s=[st.Mean(end,1) st.Std(end,1) "
                "r.Estimate acc numel(root.Models)>0 "
                "strcmp(m2.Name,'pk738') "
                "strcmp(m3.Name,'pk738')];")
        a1, a2 = 10 * math.exp(-2.5), 10 * math.exp(-10)
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(),
            [(a1 + a2) / 2,
             abs(a1 - a2) / math.sqrt(2), 0.5, 1, 1, 1,
             1], rtol=1e-4, atol=1e-8)
        # configset snapshot edit is honoured
        e = env(SETUP +
                "cs=getconfigset(m); cs.StopTime=2;"
                " sd=sbiosimulate(m,cs);"
                " s=[sd.Time(end) sd.Data(end,1)];")
        np.testing.assert_allclose(
            np.asarray(e["s"], float).ravel(),
            [2, 10 * math.exp(-1)], rtol=1e-6)
        # validation errors
        for src in (
                "m=sbiomodel('e738');"
                " c=addcompartment(m,'central',1);"
                " addspecies(c,'A',1);"
                " addreaction(m,'A -> Z'); s=1;",
                "m=sbiomodel('e738');"
                " c=addcompartment(m,'central',1);"
                " addspecies(c,'A',1);"
                " addspecies(c,'A',2); s=1;",
                SETUP + "d=sbiodose('d','schedule');"
                " d.TargetName='Z'; d.Amount=1;"
                " sd=sbiosimulate(m,getconfigset(m),d);"
                " s=1;",
                SETUP + "sd=sbiosimulate(m);"
                " s=selectbyname(sd,'Z').Data(end,1);",
                SETUP + "s=getvariant(m,'nope').Name;",
                "d=sbiodose('d','bogus'); s=1;",
                "m=sbiomodel('e738');"
                " a=addspecies(m,'A',1); s=1;",
                SETUP + "addreaction(m,'A B'); s=1;",
                "v=sbiovariant('v',"
                "{'bogus','k','Value',1}); s=1;",
                SETUP + "t=[0;1]; y=[10;6];"
                " r=sbiofit(m,t,y,'nope','A'); s=1;"):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0

        def check(got, want, tol=1e-6):
            nonlocal elements, mismatches
            g = np.asarray(got, dtype=float).ravel()
            w = np.asarray(want, dtype=float).ravel()
            elements += w.size
            if g.shape != w.shape or not np.allclose(
                    g, w, rtol=tol, atol=1e-8):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", g, w)

        for seed in (738, 1738, 2738):
            rng = random.Random(seed)
            for case in range(90):
                n = rng.randint(2, 4)
                k0 = rng.uniform(0.1, 2.0)
                exits = [rng.uniform(0.1, 2.0)
                         for _ in range(n)]
                init = [rng.uniform(0.0, 10.0)
                        for _ in range(n)]
                stop = rng.choice([2.0, 5.0, 10.0, 20.0])
                dose_row = rng.choice([0, 10, 25, 40])
                dose_t = stop * dose_row / 50.0
                dose_amt = rng.uniform(0.5, 8.0)
                factor = rng.uniform(0.3, 3.0)
                rows = (0, 10, 25, 50)
                ref = reference_chain(
                    k0, exits, init, stop, dose_t,
                    dose_amt, rows)
                vexits = [exits[0] * factor] + exits[1:]
                vref = reference_chain(
                    k0, vexits, init, stop, None, 0.0,
                    (50,))
                eref = reference_chain(
                    k0, [exits[0] / factor] + exits[1:],
                    init, stop, None, 0.0, (50,))
                src = [f"m=sbiomodel('fz{seed}_{case}');",
                       "c=addcompartment(m,'central',1);"]
                for i in range(n):
                    src.append(
                        f"addspecies(c,'S{i + 1}',"
                        f"{init[i]!r});")
                src.append(f"addparameter(m,'k0',{k0!r});")
                for i, e_ in enumerate(exits):
                    src.append(
                        f"addparameter(m,'k{i + 1}',{e_!r});")
                src.append(
                    "addreaction(m,'null -> S1',"
                    "'ReactionRate','k0');")
                for i in range(n):
                    dst = f"S{i + 2}" if i + 1 < n \
                        else "null"
                    src.append(
                        f"addreaction(m,'S{i + 1} -> {dst}',"
                        f"'ReactionRate',"
                        f"'k{i + 1}*S{i + 1}');")
                total = " + ".join(f"S{i + 1}"
                                   for i in range(n))
                src.append(
                    f"addobservable(m,'total','{total}');")
                src.append(
                    f"cs=sbioconfigset('cs','StopTime',"
                    f"{stop!r});")
                src.append(
                    "d=sbiodose('bolus','schedule');"
                    " d.TargetName='S1';"
                    f" d.Amount={dose_amt!r};"
                    f" d.Time={dose_t!r};")
                src.append("sd=sbiosimulate(m,cs,d);")
                src.append(
                    f"v=sbiovariant('fast',"
                    f"{{'parameter','k1','Value',"
                    f"{exits[0] * factor!r}}});")
                src.append("sdv=sbiosimulate(m,cs,v);")
                src.append(
                    f"v2=sbiovariant('slow',"
                    f"{{'parameter','k1','Value',"
                    f"{exits[0] / factor!r}}});")
                src.append(
                    "st=sbioensemblestats("
                    "sbioensemblerun(m,cs,{v,v2}));")
                src.append(
                    "[ok,ss]=sbiosteadystate(m);")
                src.append(
                    "sel=selectbyname(sd,'total');")
                src.append("s=1;")
                e = env(" ".join(src))
                data = np.asarray(e["sd"].data[0][0]["Data"],
                                  dtype=float)
                for row in rows:
                    check(data[row], ref[row])
                vdata = np.asarray(
                    e["sdv"].data[0][0]["Data"], dtype=float)
                check(vdata[50], vref[50])
                mean = np.asarray(e["st"].data[0][0]["Mean"],
                                  dtype=float)
                std = np.asarray(e["st"].data[0][0]["Std"],
                                 dtype=float)
                check(mean[50],
                      (np.asarray(vref[50])
                       + np.asarray(eref[50])) / 2)
                check(std[50],
                      np.abs(np.asarray(vref[50])
                             - np.asarray(eref[50]))
                      / math.sqrt(2))
                ss = np.asarray(e["ss"].data[0][0]["Data"],
                                dtype=float)
                check([float(np.asarray(e["ok"], float)
                             .ravel()[0])], [1])
                check(ss[0], [k0 / e_ for e_ in exits],
                      tol=1e-5)
                sel = np.asarray(
                    e["sel"].data[0][0]["Data"], dtype=float)
                check([sel[50, 0]], [ref[50][-1]])
                if case % 15 == 0:
                    # fit k1 from exact no-dose S1 data
                    tt = [stop * i / 10.0 for i in range(11)]
                    fit_ref = reference_chain(
                        k0, exits, init, stop, None, 0.0,
                        tuple(range(0, 51, 5)))
                    yy = [fit_ref[r][0] for r in
                          range(0, 51, 5)]
                    tlit = "[" + ";".join(repr(x)
                                          for x in tt) + "]"
                    ylit = "[" + ";".join(repr(y)
                                          for y in yy) + "]"
                    fe = env(
                        " ".join(src[:-1])
                        + f" r=sbiofit(m,{tlit},{ylit},"
                          f"'k1','S1',{exits[0] * 1.7!r});"
                          " s=r.Estimate;")
                    check(fe["s"], [exits[0]], tol=2e-3)
                cases += 1
        print(f"fuzz738 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 3000)

    # ---- D1-D8 pins (expectedFailure) ----




    @unittest.expectedFailure
    def test_d4_solver_output_grid(self):
        # documented ode15s variable-step output, not a
        # fixed 51-point grid
        e = env(SETUP + "sd=sbiosimulate(m);"
                " s=numel(sd.Time);")
        self.assertNotEqual(
            float(np.asarray(e["s"], float).ravel()[0]),
            51)




    @unittest.expectedFailure
    def test_d8_scenarios_and_acceleration(self):
        # documented SimBiology.Scenarios object and
        # real MEX acceleration
        e = env(SETUP + "sc=SimBiology.Scenarios;"
                " s=class(sc);")
        self.assertEqual(e["s"], "SimBiology.Scenarios")


if __name__ == "__main__":
    unittest.main()
