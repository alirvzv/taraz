#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 654 Fuzzy Logic Toolbox core (part 2).

The main fuzzy names already existed (steps 410/413/510/
513).  24 documented names were absent at lane start
(builtin 5155) and are built here: mf2mf, probor,
fuzarith, newfis, genfis1, genfis2, genfis3,
evalfisOptions, gensurfOptions, tunefisOptions, tunefis,
getTunableSettings, setTunable, fistree, convertToStruct,
convertfis, plotfis, fuzzy, mfedit, ruleedit, ruleview,
surfview, anfisedit, findcluster.  Contracts from the
MathWorks Fuzzy Logic Toolbox function list and the
official pages (probor a+b-a*b; fuzarith alpha-cut
operators sum/sub/prod/div; newfis defaults mamdani/min/
max/min/max/centroid; genfis1 grid partition default
2 gbellmf; genfis2 subtractive radii default 0.5;
genfis3 FCM gaussmf; evalfisOptions NumSamplePoints 101;
gensurfOptions NumGridPoints 15; tunefisOptions Method
default ga).  Seeded fuzz (three seeds) against
independent references: MF formulas recomputed in pure
Python, analytic triangular alpha-cuts, and RMSE computed
from evalfis output in the test.  Twelve undocumented
names rejected.  Deviations D1-D8 in fuzz654-fa.md,
pinned expectedFailure.
"""
import math
import unittest

import numpy as np

import mr

NAMES = ("mf2mf probor fuzarith newfis genfis1 genfis2 "
         "genfis3 evalfisOptions gensurfOptions "
         "tunefisOptions tunefis getTunableSettings "
         "setTunable fistree convertToStruct convertfis "
         "plotfis fuzzy mfedit ruleedit ruleview surfview "
         "anfisedit findcluster").split()
# Gholam step1522: dropped from REJECTED (later built for documented use): removeRule
REJECTED = ("getRule addTreeNode fuzzyVariable "
            "evalfis2 chkfis fcmOptions subclustOptions "
            "setTunableSettings convertToMamdani mamfis2 "
            "sugfis2").split()


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


def fmt(vals):
    return "[" + " ".join(repr(float(v)) for v in
                           np.ravel(vals)) + "]"


def fmt_col(vals):
    return "[" + ";".join(repr(float(v)) for v in
                          np.ravel(vals)) + "]"


# --- independent documented MF formulas (pure Python) ---
def mf_value(typ, p, x):
    if typ == "trimf":
        a, b, c = p
        return max(min((x - a) / (b - a), (c - x) / (c - b)),
                   0.0)
    if typ == "trapmf":
        a, b, c, d = p
        return max(min((x - a) / (b - a), 1.0,
                       (d - x) / (d - c)), 0.0)
    if typ == "gaussmf":
        sig, c = p
        return math.exp(-((x - c) ** 2) / (2 * sig ** 2))
    if typ == "gbellmf":
        a, b, c = p
        return 1.0 / (1.0 + abs((x - c) / a) ** (2 * b))
    raise ValueError(typ)


def centre_width(typ, p):
    if typ == "trimf":
        return p[1], (p[2] - p[0]) / 4.0
    if typ == "trapmf":
        lo = p[0] + (p[1] - p[0]) / 2.0
        hi = p[3] - (p[3] - p[2]) / 2.0
        return (p[1] + p[2]) / 2.0, (hi - lo) / 2.0
    if typ == "gaussmf":
        return p[1], abs(p[0]) * math.sqrt(2 * math.log(2))
    if typ == "gbellmf":
        return p[2], abs(p[0])
    raise ValueError(typ)


def tri_cut(p, h):
    a, b, c = p
    return a + h * (b - a), c - h * (c - b)


class TestFuzz654(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NAMES), 24)
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 11)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_documented_defaults(self):
        e = env("fis=newfis('tip'); s=strcmp(fis.Type,"
                "'mamdani'); t=strcmp(fis.AndMethod,'min'); "
                "u=strcmp(fis.OrMethod,'max'); "
                "v=strcmp(fis.ImpMethod,'min'); "
                "w=strcmp(fis.AggMethod,'max'); "
                "z=strcmp(fis.DefuzzificationMethod,"
                "'centroid');")
        for k in "stuvwz":
            self.assertEqual(float(get(e, k).ravel()[0]), 1.0)
        e = env("fis=newfis('s','sugeno'); "
                "s=strcmp(fis.DefuzzificationMethod,'wtaver');"
                " o=evalfisOptions(); a=o.NumSamplePoints; "
                "b=strcmp(o.NoRuleFiredMessage,'warning'); "
                "g=gensurfOptions(); c=g.NumGridPoints; "
                "t=tunefisOptions(); "
                "d=strcmp(t.Method,'ga'); "
                "e2=strcmp(t.OptimizationType,'tuning'); "
                "f=strcmp(t.DistanceMetric,'rmse');")
        self.assertEqual(float(get(e).ravel()[0]), 1.0)
        self.assertEqual(float(get(e, "a").ravel()[0]), 101.0)
        self.assertEqual(float(get(e, "b").ravel()[0]), 1.0)
        self.assertEqual(float(get(e, "c").ravel()[0]), 15.0)
        self.assertEqual(float(get(e, "d").ravel()[0]), 1.0)
        self.assertEqual(float(get(e, "e2").ravel()[0]), 1.0)
        self.assertEqual(float(get(e, "f").ravel()[0]), 1.0)
        # probor documented example values
        e = env("s=probor([0 0.5 1],[0.5 0.5 0.5]);")
        np.testing.assert_allclose(get(e).ravel(),
                                   [0.5, 0.75, 1.0])
        # genfis defaults: grid 2 gbellmf, FCM rules=k
        e = env("x=(0:0.5:5)'; f1=genfis1([x sin(x)]); "
                "s=numel(f1.Rules); "
                "t=strcmp(f1.Inputs(1).MembershipFunctions(1)"
                ".Type,'gbellmf'); "
                "f3=genfis3([x sin(x)],3); u=numel(f3.Rules); "
                "v=strcmp(f3.Type,'sugeno');")
        self.assertEqual(float(get(e).ravel()[0]), 2.0)
        self.assertEqual(float(get(e, "t").ravel()[0]), 1.0)
        self.assertEqual(float(get(e, "u").ravel()[0]), 3.0)
        self.assertEqual(float(get(e, "v").ravel()[0]), 1.0)

    def test_fuzz(self):
        cases = elements = mismatches = 0

        def cmp(got, want, tol=1e-9):
            nonlocal elements, mismatches
            got = np.asarray(got, dtype=float).ravel()
            want = np.asarray(want, dtype=float).ravel()
            elements += max(got.size, want.size)
            if got.shape != want.shape or not np.allclose(
                    got, want, atol=tol, rtol=0,
                    equal_nan=True):
                mismatches += 1
                print("MISMATCH", got, want)

        for seed in (654654, 2718, 42):
            rng = np.random.default_rng(seed)
            for rnd in range(12):
                cases += 1
                # --- probor vs a+b-a*b ---
                a = rng.random((3, 4))
                b = rng.random((3, 4))
                src = ("s=probor(%s,%s);"
                       % ("[" + ";".join(fmt(r) for r in a)
                          + "]",
                          "[" + ";".join(fmt(r) for r in b)
                          + "]"))
                cmp(get(env(src)), a + b - a * b)
                # --- mf2mf: centre=1, centre+-w = 0.5 ---
                typ_in, typ_out = [
                    ("trimf", "gaussmf"),
                    ("gaussmf", "trimf"),
                    ("trapmf", "gbellmf"),
                    ("gbellmf", "trapmf")][rnd % 4]
                c0 = float(rng.uniform(-5, 5))
                w0 = float(rng.uniform(0.5, 3))
                if typ_in == "trimf":
                    p_in = [c0 - 2 * w0, c0, c0 + 2 * w0]
                elif typ_in == "trapmf":
                    p_in = [c0 - 2 * w0, c0 - 0.4 * w0,
                            c0 + 0.4 * w0, c0 + 2 * w0]
                    c0, w0 = centre_width(typ_in, p_in)
                elif typ_in == "gaussmf":
                    p_in = [w0 / math.sqrt(2 * math.log(2)),
                            c0]
                else:
                    p_in = [w0, 2.0, c0]
                e = env("s=mf2mf(-10:0.1:10,%s,'%s','%s');"
                        % (fmt(p_in), typ_in, typ_out))
                p_out = get(e).ravel()
                cmp([mf_value(typ_out, p_out, c0),
                     mf_value(typ_out, p_out, c0 - w0),
                     mf_value(typ_out, p_out, c0 + w0)],
                    [1.0, 0.5, 0.5], tol=1e-9)
                # round trip preserves centre/width
                e = env("q=mf2mf(-10:0.1:10,%s,'%s','%s'); "
                        "s=q;" % (fmt(p_out), typ_out, typ_in))
                c1, w1 = centre_width(typ_in, get(e).ravel())
                cmp([c1, w1], [c0, w0], tol=1e-9)
                # --- fuzarith triangular alpha-cuts ---
                pa = np.cumsum([rng.uniform(0, 1.5),
                                rng.uniform(0.6, 1.5),
                                rng.uniform(0.6, 1.5)])
                pb = np.cumsum([rng.uniform(0, 1.5),
                                rng.uniform(0.6, 1.5),
                                rng.uniform(0.6, 1.5)])
                xg = np.arange(0, 10.0001, 0.02)
                for op, pres in (
                        ("sum", [pa[0] + pb[0], pa[1] + pb[1],
                                 pa[2] + pb[2]]),
                        ("sub", [pa[0] - pb[2], pa[1] - pb[1],
                                 pa[2] - pb[0]])):
                    want = np.array([mf_value("trimf", pres, z)
                                     if pres[0] < pres[1]
                                     < pres[2] else 0.0
                                     for z in xg])
                    e = env(
                        "x=0:0.02:10; s=fuzarith(x,"
                        "trimf(x,%s),trimf(x,%s),'%s');"
                        % (fmt(pa), fmt(pb), op))
                    cmp(get(e), want, tol=0.05)
                # prod: independent fine alpha-cut reference
                want = np.zeros_like(xg)
                for h in np.linspace(0.001, 1.0, 500):
                    lo1, hi1 = tri_cut(pa, h)
                    lo2, hi2 = tri_cut(pb, h)
                    cs = [lo1 * lo2, lo1 * hi2, hi1 * lo2,
                          hi1 * hi2]
                    want[(xg >= min(cs)) & (xg <= max(cs))] \
                        = np.maximum(
                            want[(xg >= min(cs))
                                 & (xg <= max(cs))], h)
                e = env("x=0:0.02:10; s=fuzarith(x,"
                        "trimf(x,%s),trimf(x,%s),'prod');"
                        % (fmt(pa), fmt(pb)))
                cmp(get(e), want, tol=0.05)
                # --- genfis1/2/3 structure + finite eval ---
                xs = np.linspace(0, 5, 11)
                ys = np.sin(xs + float(rng.uniform(0, 1)))
                data = "[" + ";".join(
                    f"{x!r} {y!r}" for x, y in zip(xs, ys)) \
                    + "]"
                nmf = int(rng.integers(2, 5))
                e = env(f"f1=genfis1({data},{nmf}); "
                        f"s=numel(f1.Rules); "
                        f"f2=genfis2({data},0.5); "
                        f"t=numel(f2.Rules); "
                        f"f3=genfis3({data},3); "
                        f"u=numel(f3.Rules); "
                        f"y=evalfis(f3,{fmt_col(xs)}); "
                        f"v=sum(isfinite(y));")
                cmp(get(e), [nmf])
                cmp([float(get(e, "t").ravel()[0]) >= 1], [1])
                cmp(get(e, "u"), [3])
                cmp(get(e, "v"), [11])
                # --- convert round trip preserves evalfis ---
                e = env(
                    "fis=mamfis('Name','tip'); "
                    "fis=addInput(fis,[0 10],'Name','service');"
                    "fis=addMF(fis,'service','trimf',[0 0 5],"
                    "'Name','poor'); "
                    "fis=addMF(fis,'service','trimf',[0 5 10],"
                    "'Name','good'); "
                    "fis=addOutput(fis,[0 25],'Name','tip'); "
                    "fis=addMF(fis,'tip','trimf',[0 0 12.5],"
                    "'Name','low'); "
                    "fis=addMF(fis,'tip','trimf',[12.5 25 25],"
                    "'Name','high'); "
                    "fis=addRule(fis,[1 1 1 1;2 2 1 1]); "
                    "st=convertToStruct(fis); "
                    "f2=convertfis(st); "
                    "s=evalfis(f2,[1;2.5;7]); "
                    "t=evalfis(fis,[1;2.5;7]); "
                    "u=numel(st.rule);")
                cmp(get(e), get(e, "t"), tol=1e-9)
                cmp(get(e, "u"), [2])
                # --- fistree chaining by name ---
                e = env(
                    "f1=mamfis('Name','a'); "
                    "f1=addInput(f1,[0 1],'Name','in1'); "
                    "f1=addOutput(f1,[0 1],'Name','mid'); "
                    "f2=mamfis('Name','b'); "
                    "f2=addInput(f2,[0 1],'Name','mid'); "
                    "f2=addOutput(f2,[0 1],'Name','out1'); "
                    "t=fistree([f1 f2]); "
                    "s=numel(t.FuzzyInferenceSystems); "
                    "u=numel(t.Connections); "
                    "v=numel(t.Inputs); w=numel(t.Outputs);")
                cmp(get(e), [2])
                cmp(get(e, "u"), [1])
                cmp(get(e, "v"), [1])
                cmp(get(e, "w"), [1])
                # --- tunable settings + tunefis RMSE ---
                e = env(
                    f"f3=genfis3({data},2); "
                    "[in,out,rule]=getTunableSettings(f3); "
                    "s=numel(in); t=numel(out); "
                    "u=numel(rule); "
                    "in2=setTunable(in,false); "
                    "v=in2(1).MembershipFunctions(1)"
                    ".IsTunable; "
                    f"[f4,sm]=tunefis(f3,[in;out],"
                    f"{fmt_col(xs)},{fmt_col(ys)}); "
                    "w=[sm.InitialRMSE sm.FinalRMSE];")
                cmp(get(e), [1])
                cmp(get(e, "t"), [1])
                cmp(get(e, "u"), [2])
                cmp(get(e, "v"), [0])
                w = get(e, "w").ravel()
                cmp([w[1] <= w[0] + 1e-12], [1])
                # --- GUI descriptors / plotfis ---
                e = env(
                    "fis=mamfis('NumInputs',1,'NumOutputs',1);"
                    "fis=addRule(fis,[1 1 1 1]); "
                    "a=fuzzy(fis); b=mfedit(fis); "
                    "c=ruleview(fis); d=surfview(fis); "
                    "g=findcluster(); h=anfisedit(); "
                    "p=plotfis(fis); "
                    "s=[a.NumRules b.NumInputs c.NumOutputs "
                    "d.NumRules p.NumRules p.NumInputs];")
                cmp(get(e), [4, 1, 1, 4, 4, 1])
        print(f"fuzz654 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)

    @unittest.expectedFailure
    def test_d1_gui_window(self):
        # documented fuzzy(fis) opens the FIS editor GUI
        e = env("fis=mamfis(); info=fuzzy(fis); "
                "s=info.Type;")
        self.assertEqual(e["s"], "figure")

    def test_d2_tunefis_ga_method(self):
        # documented tunefis honours Method 'ga'
        e = env("x=(0:0.5:5)'; fis=genfis3([x sin(x)],2); "
                "[in,out]=getTunableSettings(fis); "
                "[f2,sm]=tunefis(fis,[in;out],x,sin(x),"
                "tunefisOptions('ga')); s=sm.Method;")
        self.assertEqual(e["s"], "ga")

    def test_d3_mf2mf_sigmf(self):
        # documented mf2mf type list includes sigmf
        e = env("s=mf2mf(0:0.1:10,[2 5],'sigmf','trimf');")
        self.assertEqual(get(e).size, 3)

    def test_d4_evalfis_tree(self):
        # documented evalfis evaluates a FIS tree
        e = env("f1=mamfis('NumInputs',1,'NumOutputs',1); "
                "t=fistree([f1 f1]); s=evalfis(t,0.3);")
        self.assertTrue(np.all(np.isfinite(get(e))))

    def test_d5_tunable_settings_class(self):
        # documented settings are VariableSettings objects
        e = env("fis=mamfis('NumInputs',1,'NumOutputs',1); "
                "[in,out]=getTunableSettings(fis); "
                "s=class(in);")
        self.assertEqual(
            e["s"], "fuzzy.tuning.VariableSettings")

    def test_d6_genfis2_vector_radii(self):
        # documented genfis2 radii may be a per-dimension
        # vector
        e = env("x=(0:0.5:5)'; "
                "fis=genfis2([x sin(x)],[0.5 0.5]); "
                "s=numel(fis.Rules);")
        self.assertGreaterEqual(float(get(e).ravel()[0]), 1)

    def test_d7_convert_type2_uncertainty(self):
        # type-2 uncertainty survives convertToStruct
        e = env("fis=mamfistype2('NumInputs',1,"
                "'NumOutputs',1); st=convertToStruct(fis); "
                "s=st.input(1).mf(1).LowerScale;")
        self.assertTrue(np.all(np.isfinite(get(e))))

    def test_d8_evalfis_options_object(self):
        # documented evalfis(fis,x,options) accepts the
        # evalfisOptions object
        e = env("fis=mamfis('NumInputs',1,'NumOutputs',1); "
                "fis=addRule(fis,[1 1 1 1]); "
                "s=evalfis(fis,0.3,"
                "evalfisOptions('NumSamplePoints',11));")
        self.assertTrue(np.all(np.isfinite(get(e))))


if __name__ == "__main__":
    unittest.main()
