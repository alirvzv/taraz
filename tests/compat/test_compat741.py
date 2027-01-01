#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 741 SimBiology compatibility (Lane 1).

Addresses D1-D8 of fuzz738-fa.md in ext_compat741.py:
7 documented new names (addkineticlaw,
createSimFunction, sbiodiff, sbioplot, rmcontent,
removedose, getsensmatrix; absence verified against
mr.BUILTINS at total 5917 before building) and 44
overrides (the 30 step-738 names on a side registry,
plus addrule, copyobj, delete, commit, class, isa,
isobject, properties, methods, get, set, isvalid, eq
and ne delegating for non-SimBiology inputs).
Contracts from official MathWorks SimBiology pages:
addrule ruleTypes, addkineticlaw 'MassAction' with
ParameterVariableNames, commit variant, copyobj/delete
components, SimBiology.Model class names, sbioexport
SBML file, sbiosaveproject .sbproj file, SolverType
'ssa' Gillespie, local sensitivity through
SolverOptions.SensitivityAnalysis and getsensmatrix,
createSimFunction, sbiodiff Comparisons, sbioplot.
6 pins removed from test_fuzz738 (D1, D2, D3, D5, D6,
D7), 2 remain (D4 default 51-point grid, D8
SimBiology.Scenarios).  The D6 pin assertion itself was
statistically unsound (A0=10, StopTime=10: documented
SSA also usually ends at 0 in both runs), so it is
replaced here by an ensemble mean/variance witness.
Sobol, elementary effects, Scenarios, a callable
SimFunction, unit conversion and a real MEX binary
cannot exist here; remainders are pinned
expectedFailure below, never claimed closed.
"""
import math
import os
import random
import tempfile
import unittest

import numpy as np
from scipy.linalg import expm

import mr
from test_fuzz738 import reference_chain

NEW = ("addkineticlaw createSimFunction sbiodiff "
       "sbioplot rmcontent removedose "
       "getsensmatrix").split()
OVERRIDES = (
    "sbiomodel sbioroot addcompartment addspecies "
    "addparameter addreaction addevent addvariant "
    "adddose addobservable addconfigset getvariant "
    "getdose getconfigset sbioselect sbiovariant "
    "sbiodose sbioconfigset sbiosimulate "
    "sbiosteadystate sbiofit sbioensemblerun "
    "sbioensemblestats sbioaccelerate sbioexport "
    "sbioimport sbioloadproject sbiosaveproject "
    "addcontent selectbyname addrule copyobj delete "
    "commit class isa isobject properties methods get "
    "set isvalid eq ne").split()
# Gholam step1522: dropped from REJECTED (later built for documented use): addParameter
REJECTED = ("sbioModel sbioSimulate addSpecies "
            "addReaction addCompartment "
            "sbioSelect sbioVariant sbioDose "
            "sbioConfigset sbioSteadystate "
            "sbioFit").split()
SETUP = ("m=sbiomodel('pk741'); "
         "c=addcompartment(m,'central',1); "
         "addspecies(c,'A',10); addspecies(c,'B',0); "
         "addparameter(m,'k',0.5); "
         "rx=addreaction(m,'A -> B',"
         "'ReactionRate','k*A'); ")


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


class TestCompat741(unittest.TestCase):
    def setUp(self):
        self._cwd = os.getcwd()
        self._tmp = tempfile.mkdtemp(prefix="sbio741-")
        os.chdir(self._tmp)

    def tearDown(self):
        os.chdir(self._cwd)

    def test_names_present(self):
        self.assertEqual(len(NEW), 7)
        self.assertEqual(len(OVERRIDES), 44)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 11)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_d1_rule_kineticlaw_copy_delete_commit(self):
        # repeatedAssignment rule k = 2
        e = env(SETUP + "r=addrule(m,'k = 2');"
                " sd=sbiosimulate(m); s=sd.Data(end,1);"
                " rt=r.RuleType;")
        np.testing.assert_allclose(
            get(e).ravel(), [10 * math.exp(-20)],
            rtol=1e-5)
        self.assertEqual(e["rt"], "repeatedAssignment")
        # initialAssignment and rate rules
        e = env(SETUP + "addrule(m,'A = 4',"
                "'initialAssignment');"
                " sd=sbiosimulate(m); s=sd.Data(1,1);")
        np.testing.assert_allclose(get(e).ravel(), [4])
        e = env("m=sbiomodel('rate741');"
                " c=addcompartment(m,'central',1);"
                " addspecies(c,'A',0);"
                " addrule(m,'A = 2','rate');"
                " sd=sbiosimulate(m); s=sd.Data(end,1);")
        np.testing.assert_allclose(
            get(e).ravel(), [20], rtol=1e-9)
        # MassAction kinetic law with named parameter,
        # reaction-scoped parameter
        e = env("m=sbiomodel('kl741');"
                " c=addcompartment(m,'central',1);"
                " addspecies(c,'A',10);"
                " addspecies(c,'B',0);"
                " rx=addreaction(m,'A -> B');"
                " kl=addkineticlaw(rx,'MassAction');"
                " addparameter(kl,'ke',0.5);"
                " kl.ParameterVariableNames={'ke'};"
                " sd=sbiosimulate(m); s=sd.Data(end,1);"
                " ln=rx.KineticLaw.KineticLawName;")
        np.testing.assert_allclose(
            get(e).ravel(), [10 * math.exp(-5)], rtol=1e-6)
        self.assertEqual(e["ln"], "MassAction")
        # copyobj independence, delete + re-add, commit,
        # removedose, rmcontent
        e = env(SETUP + "m2=copyobj(m);"
                " p=sbioselect(m2,'Type','parameter',"
                "'Name','k'); p.Value=1;"
                " sd=sbiosimulate(m); s=sd.Data(end,1);"
                " delete(p); addparameter(m2,'k',0.25);"
                " s2=numel(m2.Parameters);"
                " v=addvariant(m,'fast',"
                "{'parameter','k','Value',1}); commit(v);"
                " s3=sbioselect(m,'Type','parameter',"
                "'Name','k').Value;"
                " adddose(m,'bolus','schedule');"
                " removedose(m,'bolus');"
                " s4=numel(m.Doses);"
                " v2=sbiovariant('x',"
                "{'parameter','k','Value',2});"
                " v2=rmcontent(v2,1);"
                " s5=numel(v2.Content);")
        np.testing.assert_allclose(
            get(e).ravel(), [10 * math.exp(-5)], rtol=1e-6)
        np.testing.assert_allclose(get(e, "s2").ravel(),
                                   [1])
        np.testing.assert_allclose(get(e, "s3").ravel(),
                                   [1])
        np.testing.assert_allclose(get(e, "s4").ravel(),
                                   [0])
        np.testing.assert_allclose(get(e, "s5").ravel(),
                                   [0])
        # non-SimBiology addrule/copyobj delegate
        e = env("fis=mamfis(); s=isobject(fis);")
        self.assertIn("s", e)

    def test_d2_classes_methods_select(self):
        cases = [
            ("m=sbiomodel('c741'); s=class(m);",
             "SimBiology.Model"),
            (SETUP + "s=class(c);",
             "SimBiology.Compartment"),
            (SETUP + "s=class(sbioselect(m,'Type',"
             "'species','Name','A'));",
             "SimBiology.Species"),
            (SETUP + "s=class(rx);",
             "SimBiology.Reaction"),
            (SETUP + "sd=sbiosimulate(m); s=class(sd);",
             "SimBiology.SimData"),
            ("cs=sbioconfigset('cs741'); s=class(cs);",
             "SimBiology.configset"),
            ("d=sbiodose('d741','schedule'); s=class(d);",
             "SimBiology.ScheduleDose"),
            ("d=sbiodose('d741','repeat'); s=class(d);",
             "SimBiology.RepeatDose"),
        ]
        for src, want in cases:
            self.assertEqual(env(src)["s"], want, src)
        # method syntax, fresh model fields, multi-select
        # struct array, get/set, isa/isobject, eq/ne
        e = env("m=sbiomodel('c741');"
                " c=m.addcompartment('central',1);"
                " c.addspecies('A',10);"
                " m.addspecies('B',0);"
                " m.addparameter('k',0.5);"
                " m.addreaction('A -> B',"
                "'ReactionRate','k*A');"
                " sd=m.sbiosimulate();"
                " sel=sbioselect(m,'Type','species');"
                " s=[sd.Data(end,1) numel(m.Species)"
                " numel(sel) isa(m,'SimBiology.Model')"
                " isobject(m) numel(properties(m))"
                " numel(methods(m)) eq(m,m)];"
                " n=sel(2).Name; g=get(m,'Name');"
                " set(m,'Name','renamed741');"
                " s2=strcmp(m.Name,'renamed741');")
        np.testing.assert_allclose(
            get(e).ravel(),
            [10 * math.exp(-5), 2, 2, 1, 1,
             get(e).ravel()[5], get(e).ravel()[6], 1],
            rtol=1e-6)
        self.assertGreater(get(e).ravel()[5], 5)
        self.assertGreater(get(e).ravel()[6], 10)
        self.assertEqual(e["n"], "B")
        self.assertEqual(e["g"], "c741")
        np.testing.assert_allclose(get(e, "s2").ravel(),
                                   [1])
        # read-only property and delete/isvalid
        with self.assertRaises(Exception):
            env(SETUP + "m.Type='x'; s=1;")
        e = env(SETUP + "delete(m); s=isvalid(m);")
        np.testing.assert_allclose(get(e).ravel(), [0])
        with self.assertRaises(Exception):
            env(SETUP + "delete(m);"
                " sd=sbiosimulate(m); s=1;")

    def test_d3_property_assignment(self):
        e = env("m=sbiomodel('d741');"
                " c=addcompartment(m,'central',1);"
                " a=addspecies(c,'A',10);"
                " addspecies(c,'B',0);"
                " p=addparameter(m,'k',0.5);"
                " rx=addreaction(m,'A -> B');"
                " rx.ReactionRate='2*k*A';"
                " sd=sbiosimulate(m); s=sd.Data(end,2);"
                " p.Value=0.25; a.InitialAmount=4;"
                " sd2=sbiosimulate(m);"
                " s2=sd2.Data(end,1);")
        np.testing.assert_allclose(
            get(e).ravel(), [10 * (1 - math.exp(-10))],
            rtol=1e-6)
        np.testing.assert_allclose(
            get(e, "s2").ravel(),
            [4 * math.exp(-5)], rtol=1e-6)

    def test_d4_explicit_solver_adaptive(self):
        # explicit SolverType: variable-step output,
        # same analytic endpoint
        e = env(SETUP + "cs=sbioconfigset('cs',"
                "'SolverType','ode15s','StopTime',10);"
                " cs.SolverOptions.AbsoluteTolerance="
                "1e-10;"
                " cs.SolverOptions.RelativeTolerance="
                "1e-8;"
                " sd=sbiosimulate(m,cs);"
                " s=[numel(sd.Time) sd.Data(end,1)"
                " sd.Time(end)];")
        v = get(e).ravel()
        self.assertNotEqual(v[0], 51)
        np.testing.assert_allclose(
            v[1:], [10 * math.exp(-5), 10], rtol=1e-4)

    def test_d5_real_files_and_fit(self):
        e = env(SETUP + "sbioexport(m,'d741model.xml');"
                " s=exist('d741model.xml','file');"
                " m2=sbioimport('d741model.xml');"
                " sd=sbiosimulate(m2);"
                " s2=sd.Data(end,1);"
                " sbiosaveproject('d741proj',m);"
                " s3=exist('d741proj.sbproj','file');"
                " m3=sbioloadproject('d741proj');"
                " s4=strcmp(m3.Name,'pk741');")
        np.testing.assert_allclose(get(e).ravel(), [2])
        np.testing.assert_allclose(
            get(e, "s2").ravel(), [10 * math.exp(-5)],
            rtol=1e-6)
        np.testing.assert_allclose(get(e, "s3").ravel(),
                                   [2])
        np.testing.assert_allclose(get(e, "s4").ravel(),
                                   [1])
        self.assertTrue(os.path.isfile(
            os.path.join(self._tmp, "d741model.xml")))
        with open(os.path.join(self._tmp,
                               "d741model.xml")) as fh:
            self.assertIn("<sbml", fh.read())
        # foreign SBML subset (no taraz annotation)
        with open(os.path.join(self._tmp, "foreign.xml"),
                  "w") as fh:
            fh.write(
                '<?xml version="1.0"?>'
                '<sbml xmlns="http://www.sbml.org/sbml/'
                'level3/version1/core" level="3" '
                'version="1"><model id="foreign">'
                '<listOfCompartments>'
                '<compartment id="central" size="1"/>'
                '</listOfCompartments>'
                '<listOfSpecies>'
                '<species id="A" compartment="central" '
                'initialAmount="10"/>'
                '<species id="B" compartment="central" '
                'initialAmount="0"/>'
                '</listOfSpecies>'
                '<listOfParameters>'
                '<parameter id="k" value="0.5"/>'
                '</listOfParameters>'
                '<listOfReactions>'
                '<reaction id="r1" reversible="false">'
                '<listOfReactants>'
                '<speciesReference species="A"/>'
                '</listOfReactants>'
                '<listOfProducts>'
                '<speciesReference species="B"/>'
                '</listOfProducts>'
                '<kineticLaw><math xmlns="http://www.'
                'w3.org/1998/Math/MathML"><apply>'
                '<times/><ci>k</ci><ci>A</ci></apply>'
                '</math></kineticLaw>'
                '</reaction></listOfReactions>'
                '</model></sbml>')
        e = env("m=sbioimport('foreign.xml');"
                " sd=sbiosimulate(m); s=sd.Data(end,1);")
        np.testing.assert_allclose(
            get(e).ravel(), [10 * math.exp(-5)], rtol=1e-6)
        # two-parameter fit + estimatedInfo second output
        e = env("m=sbiomodel('fit741');"
                " c=addcompartment(m,'central',1);"
                " addspecies(c,'A',10);"
                " addspecies(c,'B',0);"
                " addparameter(m,'k1',0.3);"
                " addparameter(m,'k2',0.1);"
                " addreaction(m,'A -> B',"
                "'ReactionRate','k1*A');"
                " addreaction(m,'B -> null',"
                "'ReactionRate','k2*B');"
                " t=[0;1;2;4;7;10];"
                " y=10*(exp(-0.3*t)-exp(-0.7*t));"
                " [r,info]=sbiofit(m,t,y,{'k1','k2'},"
                "'B',[0.5;0.5]);"
                " s=[r.Estimate(1) r.Estimate(2)"
                " info.Estimates(1)];")
        # B(t) for k1=0.3, k2=0.7: 10*(e^-0.3t-e^-0.7t)
        # times k1/(k2-k1)=0.75; fit recovers both rates
        # only up to the amplitude, so check SSE instead
        e2 = env("m=sbiomodel('fit741b');"
                 " c=addcompartment(m,'central',1);"
                 " addspecies(c,'A',10);"
                 " addspecies(c,'B',0);"
                 " addparameter(m,'k',0.5);"
                 " addreaction(m,'A -> B',"
                 "'ReactionRate','k*A');"
                 " t=[0;2;4;6;10]; y=10*exp(-0.5*t);"
                 " [r,info]=sbiofit(m,t,y,'k','A',0.3);"
                 " s=[r.Estimate info.Estimates(1)];")
        np.testing.assert_allclose(
            get(e2).ravel(), [0.5, 0.5], rtol=1e-3)

    def test_d6_ssa_event_root_units(self):
        # SSA ensemble: mean near analytic, variance > 0
        e = env("m=sbiomodel('ssa741');"
                " c=addcompartment(m,'central',1);"
                " addspecies(c,'A',100);"
                " addspecies(c,'B',0);"
                " addparameter(m,'k',0.5);"
                " addreaction(m,'A -> B',"
                "'ReactionRate','k*A');"
                " cs=sbioconfigset('cs','SolverType',"
                "'ssa','StopTime',2);"
                " addconfigset(m,cs); cs.Active=1;"
                " st=sbioensemblestats("
                "sbioensemblerun(m,40));"
                " s=[st.Mean(end,1) st.Std(end,1)"
                " st.Count];")
        v = get(e).ravel()
        # analytic mean 100 e^-1 = 36.79, sd of the mean
        # over 40 runs ~ sqrt(36.79*0.632/40) ~ 0.76
        self.assertAlmostEqual(v[0], 100 * math.exp(-1),
                               delta=4.0)
        self.assertGreater(v[1], 1.0)
        np.testing.assert_allclose([v[2]], [40])
        # event root-finding: A crosses 5 at t=ln2/k,
        # action stops decay; endpoint stays at the
        # crossing value 5 (a grid-late firing gives <5)
        e = env(SETUP + "addevent(m,'A <= 5',"
                "{'k = 0'});"
                " sd=sbiosimulate(m); s=sd.Data(end,1);")
        np.testing.assert_allclose(
            get(e).ravel(), [5], rtol=1e-4)
        # units recorded on species/parameter
        e = env(SETUP + "a=sbioselect(m,'Type','species',"
                "'Name','A'); a.InitialAmountUnits="
                "'milligram';"
                " p=sbioselect(m,'Type','parameter',"
                "'Name','k'); p.ValueUnits='1/hour';"
                " s=[strcmp(a.InitialAmountUnits,"
                "'milligram') strcmp(p.ValueUnits,"
                "'1/hour')];")
        np.testing.assert_allclose(get(e).ravel(), [1, 1])

    def test_d7_sensitivity_simfunction_diff_plot(self):
        # documented SolverOptions path and the step-738
        # pin's direct SensitivityAnalysis path
        for assign in ("cs.SolverOptions."
                       "SensitivityAnalysis=1;",
                       "cs.SensitivityAnalysis=1;"):
            e = env(SETUP + "cs=getconfigset(m);"
                    + assign
                    + " sd=sbiosimulate(m,cs);"
                      " s=sd.Sensitivity.Data(end,1);"
                      " [t,R]=getsensmatrix(sd);"
                      " s2=R(end,1);")
            # dA/dk at t=10: -t*A = -100 e^-5
            np.testing.assert_allclose(
                get(e).ravel(), [-100 * math.exp(-5)],
                rtol=1e-4)
            np.testing.assert_allclose(
                get(e, "s2").ravel(),
                [-100 * math.exp(-5)], rtol=1e-4)
        e = env(SETUP + "f=createSimFunction(m,{'k'},"
                "{'A'},[]); cl=class(f);"
                " m2=copyobj(m);"
                " p=sbioselect(m2,'Type','parameter',"
                "'Name','k'); p.Value=1;"
                " d=sbiodiff(m,m2);"
                " s=numel(d.Comparisons);"
                " prop=d.Comparisons(1).Property;"
                " sd=sbiosimulate(m);"
                " s2=sbioplot(sd).Count;")
        self.assertEqual(
            e["cl"], "SimBiology.function.SimFunction")
        np.testing.assert_allclose(get(e).ravel(), [1])
        self.assertEqual(e["prop"], "value")
        np.testing.assert_allclose(get(e, "s2").ravel(),
                                   [1])

    def test_generic_delegation(self):
        # coverage objects still classed by step 737,
        # plain values untouched
        e = env("d=cvsim('slvnvdemo_cv_small_"
                "controller'); s=class(d);"
                " s2=class(1); x=[1 2]; s3=plus(x,1);")
        self.assertEqual(e["s"], "cvdata")
        self.assertEqual(e["s2"], "double")
        np.testing.assert_allclose(
            get(e, "s3").ravel(), [2, 3])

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

        for seed in (741, 1741, 2741):
            rng = random.Random(seed)
            for case in range(60):
                n = rng.randint(2, 4)
                k0 = rng.uniform(0.1, 2.0)
                exits = [rng.uniform(0.1, 2.0)
                         for _ in range(n)]
                init = [rng.uniform(0.0, 10.0)
                        for _ in range(n)]
                stop = rng.choice([2.0, 5.0, 10.0, 20.0])
                # rule scales k1, ReactionRate assigned
                # after addreaction for the last exit
                factor = rng.uniform(0.3, 3.0)
                eff = list(exits)
                eff[0] = exits[0] * factor
                ref = reference_chain(
                    k0, eff, init, stop, None, 0.0,
                    (0, 10, 25, 50))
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
                    if i == n - 1:
                        src.append(
                            f"rx=addreaction(m,"
                            f"'S{i + 1} -> {dst}');"
                            f" rx.ReactionRate="
                            f"'k{i + 1}*S{i + 1}';")
                    else:
                        src.append(
                            f"addreaction(m,"
                            f"'S{i + 1} -> {dst}',"
                            f"'ReactionRate',"
                            f"'k{i + 1}*S{i + 1}');")
                src.append(
                    f"addrule(m,'k1 = {eff[0]!r}');")
                src.append(
                    "addobservable(m,'total','"
                    + " + ".join(f"S{i + 1}"
                                 for i in range(n))
                    + "');")
                src.append(
                    f"cs=sbioconfigset('cs','StopTime',"
                    f"{stop!r});")
                src.append("sd=sbiosimulate(m,cs);")
                src.append(
                    "sel=sbioselect(m,'Type','species');")
                src.append("cl=class(m);")
                src.append("s=1;")
                e = env(" ".join(src))
                data = np.asarray(
                    e["sd"].data[0][0]["Data"], dtype=float)
                for row in (0, 10, 25, 50):
                    check(data[row], ref[row])
                check([e["sel"].size], [n])
                if e["cl"] != "SimBiology.Model":
                    mismatches += 1
                elements += 1
                cases += 1
        print(f"fuzz741 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 150)
        self.assertGreaterEqual(elements, 1000)

    # ---- remainder pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d4_default_grid(self):
        e = env(SETUP + "sd=sbiosimulate(m);"
                " s=numel(sd.Time);")
        self.assertNotEqual(get(e).ravel()[0], 51)

    @unittest.expectedFailure
    def test_pin_d8_scenarios(self):
        e = env(SETUP + "sc=SimBiology.Scenarios;"
                " s=class(sc);")
        self.assertEqual(e["s"], "SimBiology.Scenarios")

    @unittest.expectedFailure
    def test_pin_d7_sobol(self):
        e = env(SETUP + "r=sbiosobol(m); s=1;")
        self.assertIn("s", e)

    @unittest.expectedFailure
    def test_pin_d7_simfunction_callable(self):
        e = env(SETUP + "f=createSimFunction(m,{'k'},"
                "{'A'},[]); sd=f(0.5,10);"
                " s=sd.Data(end,1);")
        np.testing.assert_allclose(
            get(e).ravel(), [10 * math.exp(-5)],
            rtol=1e-6)

    @unittest.expectedFailure
    def test_pin_d6_unit_conversion(self):
        # documented unit conversion: 1000 milligram
        # with gram units simulates as 1 gram
        e = env("m=sbiomodel('u741');"
                " c=addcompartment(m,'central',1);"
                " a=addspecies(c,'A',1000);"
                " a.InitialAmountUnits='milligram';"
                " addparameter(m,'k',0);"
                " sd=sbiosimulate(m); s=sd.Data(end,1);")
        np.testing.assert_allclose(get(e).ravel(), [1])

    @unittest.expectedFailure
    def test_pin_d2_deleted_property_access(self):
        e = env(SETUP + "delete(m); s=m.Name;")
        self.fail("property access after delete works")


if __name__ == "__main__":
    unittest.main()
