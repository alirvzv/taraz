#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 825 Econometrics compat (Lane 1).

D1-D8 from fuzz822-fa.md, half-closed honestly in
ext_compat825.py: 8 new documented MathWorks plain
names (from the fourteen unbuilt documented names
catalogued in step 822; absence of all fourteen
verified against mr.BUILTINS before building, total
6497 at the check) mixsemiconjugateblm, msVAR,
lagmatrix, price2ret, ret2price, gctest, lmctest,
sampleroptions, plus 8 overrides of the step-822
names; this file adds exactly 8 names.  Sources read
2026-12-28: MathWorks msVAR page
(in.mathworks.com/help/econ/msvar.html) for the
documented msVAR(mc,mdl) composition and NumStates/
NumSeries properties; sampleroptions page
(uk.mathworks.com/help/econ/sampleroptions.html) for
the Slice default, slice/metropolis/hmc values,
positive Width and VerbosityLevel; the gctest page at
mathworks.com for gctest(Y1,Y2) block-wise Granger
causality; specification-testing page
(au.mathworks.com/help/econ/
specification-testing-1.html) for lmctest as the
Leybourne-McCabe stationarity test; Econometrics
release notes at mathworks.com for lagmatrix and
price2ret/ret2price; empiricalblm page
(au.mathworks.com/help/econ/empiricalblm.html) for
BetaDraws/Sigma2Draws.  Six documented names stay in
the labelled remainder, unbuilt: tsVAR, threshold,
recreg, i10test, jcontest, fitrepanel.  The step-822
fuzz basket is preserved exactly, including argument
counts, and only real measurable behaviour and honest
fields were added.  No success is faked:
Estimated/Forecasted are always 0, no parameter is
estimated, no test is conducted and no forecast or
posterior sample is taken.  The setters really store
in this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and lagmatrix/
price2ret/ret2price really compute on their inputs
(LagSum, ReturnSum, FinalPrice).
D1 half: Message, real Kind/PriorKind text and compat
counts; single outputs stay registry structs, not the
documented model objects (pinned).  D2 half: real
NumSeries/P echoes and compat store; no maximum
likelihood estimation (pinned).  D3 half: real
NumSeries/P/PriorKind echoes and compat store; no
prior hyperparameters or posterior sampling (pinned).
D4 half: real NumPredictors/BetaDim/PriorKind echoes
and compat store; no Mu/V/A/B prior properties
(pinned).  D5 half: honest zero NumBetaDraws/
NumSigma2Draws and compat store; documented draws
not taken (pinned).  D6 half: honest zero HasLogPDF,
compat store and the documented sampleroptions
sampler options; no LogPDF handle taken (pinned).
D7 half: honest zero NumForecasts and compat store;
no forecast or simulation (pinned).  D8 half: eight
plain documented names built and storing in the
compat registry, three of them really computing on
data, six documented names still absent; nothing
estimated or forecast (pinned).
Labelled guesses are in the ext_compat825.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("mixsemiconjugateblm msVAR lagmatrix price2ret "
       "ret2price gctest lmctest sampleroptions").split()
OVERRIDES = ("varm bayesvarm normalbvarm "
             "semiconjugateblm diffuseblm empiricalblm "
             "customblm mixconjugateblm").split()
REMAINING = ("tsVAR threshold recreg i10test jcontest "
             "fitrepanel").split()
REJECTED = ("mixsemiconjugateblms msVARs lagmatrixs "
            "price2rets ret2prices gctests lmctests "
            "sampleroptionss Lagmatrix Price2ret "
            "Gctest Sampleroptions").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat825(unittest.TestCase):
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
            "a=varm(825101,4);"
            " b=bayesvarm(825101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.PriorKind) a.Estimated"
            " a.Forecasted a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.PriorKind)"
            " b.Estimated b.NumCompatSettings"
            " b.TotalNumModels b.NumForecasts];")
        np.testing.assert_allclose(
            val(e), [1, 3, 17, 0, 0, 1, 1, 2,
                     8, 7, 0, 2, 4, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_varm_fields(self):
        e = env(
            "a=varm(825102,3);"
            " s=[a.TypeCode a.NumSeries a.P"
            " a.Estimated a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)];")
        np.testing.assert_allclose(
            val(e), [1, 825102, 3, 0, 1, 2, 3],
            rtol=1e-12, atol=1e-12)

    def test_d3_bayes_fields(self):
        e = env(
            "a=bayesvarm(825103,2);"
            " b=normalbvarm(825103,2);"
            " s=[a.NumSeries a.P length(a.PriorKind)"
            " a.Estimated a.NumCompatSettings"
            " a.TotalNumModels"
            " b.NumSeries b.P length(b.PriorKind)"
            " length(b.Kind) b.Estimated"
            " b.NumCompatSettings"
            " b.TotalNumModels];")
        np.testing.assert_allclose(
            val(e), [825103, 2, 7, 0, 1, 2,
                     825103, 2, 15, 10, 0, 2, 4],
            rtol=1e-12, atol=1e-12)

    def test_d4_blm_fields(self):
        e = env(
            "a=semiconjugateblm(825104);"
            " b=diffuseblm(825104);"
            " s=[a.NumPredictors a.BetaDim"
            " length(a.PriorKind) length(a.Kind)"
            " a.Estimated a.NumCompatSettings"
            " a.TotalNumModels"
            " b.NumPredictors b.BetaDim"
            " length(b.PriorKind) length(b.Kind)"
            " b.Estimated b.NumCompatSettings"
            " b.TotalNumModels];")
        np.testing.assert_allclose(
            val(e), [825104, 825105, 13, 16, 0, 1, 2,
                     825104, 825105, 7, 10, 0, 2, 4],
            rtol=1e-12, atol=1e-12)

    def test_d5_empirical_fields(self):
        e = env(
            "a=empiricalblm(825105);"
            " s=[a.TypeCode a.NumBetaDraws"
            " a.NumSigma2Draws a.Estimated"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.PriorKind)];")
        np.testing.assert_allclose(
            val(e), [6, 0, 0, 0, 1, 2, 12, 9],
            rtol=1e-12, atol=1e-12)

    def test_d6_custom_fields(self):
        e = env(
            "a=customblm(825106);"
            " h=sampleroptions('Sampler','slice',"
            "'Width',825106,'VerbosityLevel',1);"
            " s=[a.TypeCode a.HasLogPDF a.Estimated"
            " a.NumCompatSettings a.TotalNumModels"
            " h.SamplerLength h.Width h.HasWidth"
            " h.VerbosityLevel h.Estimated"
            " h.NumCompatSettings length(h.Kind)];")
        np.testing.assert_allclose(
            val(e), [7, 0, 0, 1, 2,
                     5, 825106, 1, 1, 0, 1, 14],
            rtol=1e-12, atol=1e-12)

    def test_d7_forecast_fields(self):
        e = env(
            "a=varm(825107,2);"
            " b=diffuseblm(825108);"
            " s=[a.Forecasted a.NumForecasts"
            " a.Estimated a.NumCompatSettings"
            " b.Forecasted b.NumForecasts"
            " b.Estimated b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 6)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=mixsemiconjugateblm(825201);"
            " b=msVAR(2,825202,3);"
            " c=lagmatrix([10 1;11 2;12 3;13 4;"
            "14 5;15 6],2);"
            " d=price2ret([100;110;121;133.1;146.41;"
            "161.051;177.1561],'Periodic');"
            " e=ret2price([0.1;0.1;0.1;0.1;0.1],100,"
            "'Periodic');"
            " f=gctest((1:8)',(2:2:16)');"
            " g=lmctest((1:9)');"
            " h=sampleroptions('Sampler','hmc',"
            "'Width',825203,'VerbosityLevel',2);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Estimated a.BetaDim"
            " length(a.PriorKind)"
            " b.Stored b.NumCompatSettings"
            " b.Estimated b.NumStates b.P"
            " length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Estimated c.LagSum c.NumNaN c.DataSum"
            " d.Stored d.NumCompatSettings"
            " d.Estimated d.ReturnSum d.NumReturns"
            " e.Stored e.NumCompatSettings"
            " e.Estimated e.FinalPrice e.NumPrices"
            " f.Stored f.NumCompatSettings"
            " f.Estimated f.NumObs f.CauseMean"
            " f.EffectMean f.Tested"
            " g.Stored g.NumCompatSettings"
            " g.Estimated g.NumObs g.SeriesMean"
            " g.Tested"
            " h.Stored h.NumCompatSettings"
            " h.Estimated h.SamplerLength h.Width"
            " h.HasWidth h.VerbosityLevel];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 825202, 16,
             1, 1, 0, 2, 3, 18,
             1, 1, 0, 56, 4, 96,
             1, 1, 0, 0.6, 6,
             1, 1, 0, 161.051, 6,
             1, 1, 0, 8, 4.5, 9, 0,
             1, 1, 0, 9, 5, 0,
             1, 1, 0, 3, 825203, 1, 2],
            rtol=1e-12, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=mixsemiconjugateblm(0);"
                " s=h.Stored;",
                "h=mixsemiconjugateblm(2.5);"
                " s=h.Stored;",
                "h=msVAR(1,3,2); s=h.Stored;",
                "h=msVAR(2,0,2); s=h.Stored;",
                "h=msVAR(2,3); s=h.Stored;",
                "h=lagmatrix([1;2;3],3); s=h.LagSum;",
                "h=lagmatrix([1;2;3],0); s=h.LagSum;",
                "h=lagmatrix([1;2],1.5); s=h.LagSum;",
                "h=price2ret([100;-1;110]);"
                " s=h.ReturnSum;",
                "h=price2ret([100]); s=h.ReturnSum;",
                "h=price2ret([100;110],'Bogus');"
                " s=h.ReturnSum;",
                "h=ret2price([-1;0.1],100,'Periodic');"
                " s=h.FinalPrice;",
                "h=ret2price([0.1],0);"
                " s=h.FinalPrice;",
                "h=ret2price([0.1],100,'Bogus');"
                " s=h.FinalPrice;",
                "h=gctest([1;2;3],[1;2]); s=h.NumObs;",
                "h=gctest([1;2],[1;2]); s=h.NumObs;",
                "h=lmctest([1;2]); s=h.NumObs;",
                "h=lmctest(); s=h.NumObs;",
                "h=sampleroptions('Sampler','bogus');"
                " s=h.Width;",
                "h=sampleroptions('Width',-1);"
                " s=h.Width;",
                "h=sampleroptions('Bogus',1);"
                " s=h.Width;",
                "h=sampleroptions('Width'); s=h.Width;",
                "h=varm(0,4); s=h.Stored;",
                "h=empiricalblm(3,4); s=h.Stored;"):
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

        def basket(code, nargs, dim1, dim2, count,
                   kind, prior, echo):
            # step-822 basket fields, then compat fields
            if nargs == 2:
                total = (dim1 * (dim1 * dim2 + 1)
                         + dim1 * (dim1 + 1) // 2)
            else:
                total = dim2 + 1
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(prior), 1, count,
                    2 * count, 0, 1] + echo

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 1,
                    len(kind), 1] + specific

        canon = {"slice": "Slice",
                 "metropolis": "Metropolis",
                 "hmc": "HMC"}

        for si, seed in enumerate((825, 1825, 2825)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pairs per case: compat
                # settings accumulate 1..3 across the
                # VAR overrides and 1..5 across the
                # BLM overrides; new names are fresh
                base = 10000 + si * 10000 + case * 100
                m, q, r = base + 1, base + 2, base + 3
                ms_series, width = base + 4, base + 5
                p = rng.randint(0, 8)
                states = rng.randint(2, 4)
                ms_lags = rng.randint(0, 6)
                sampler = rng.choice(
                    ["slice", "metropolis", "hmc"])
                verbosity = rng.randint(0, 2)
                lag_rows = 400 + si * 1000 + case
                lag = rng.randint(1, 8)
                price_n = 700 + si * 1000 + case
                price_method = rng.choice(
                    ["Continuous", "Periodic"])
                ret_n = 1000 + si * 1000 + case
                start = rng.choice([1, 50, 100])
                ret_method = rng.choice(
                    ["Continuous", "Periodic"])
                gc_n = 1300 + si * 1000 + case
                lm_n = 1600 + si * 1000 + case
                prices = 100 + np.arange(
                    1, price_n + 1, dtype=float)
                if price_method == "Continuous":
                    rets = np.log(
                        prices[1:] / prices[:-1])
                else:
                    rets = prices[1:] / prices[:-1] - 1
                if ret_method == "Continuous":
                    final = start * float(
                        np.exp(0.001 * ret_n))
                else:
                    final = start * 1.001 ** ret_n
                ms_total = states * (
                    ms_series * (ms_series * ms_lags + 1)
                    + ms_series * (ms_series + 1) // 2)
                want = (
                    basket(1, 2, m, p, 1, "VAR",
                           "MaximumLikelihood", [m, p])
                    + basket(2, 2, m, p, 2, "BayesVAR",
                             "Diffuse", [m, p])
                    + basket(3, 2, m, p, 3, "NormalBVAR",
                             "NormalConjugate", [m, p])
                    + basket(4, 1, q, q + 1, 1,
                             "SemiconjugateBLM",
                             "Semiconjugate", [q, q + 1])
                    + basket(5, 1, q, q + 1, 2,
                             "DiffuseBLM", "Diffuse",
                             [q, q + 1])
                    + basket(6, 1, q, q + 1, 3,
                             "EmpiricalBLM", "Empirical",
                             [q, q + 1, 0, 0])
                    + basket(7, 1, q, q + 1, 4,
                             "CustomBLM", "Custom",
                             [q, q + 1, 0])
                    + basket(8, 1, q, q + 1, 5,
                             "MixConjugateBLM",
                             "MixConjugate", [q, q + 1])
                    + new_row(9, 1, r, r + 1, r + 2,
                              [], 0,
                              "MixSemiconjugateBLM",
                              [r, r + 1, 16])
                    + new_row(10, 3, ms_series, ms_lags,
                              ms_total, [],
                              states * 10000,
                              "MarkovSwitchingVAR",
                              [states, ms_series,
                               ms_lags])
                    + new_row(
                        11, 2, lag_rows, 1, lag_rows,
                        [], lag * 10000, "LagMatrix",
                        [lag, lag_rows, 1, lag,
                         (lag_rows - lag)
                         * (lag_rows - lag + 1) // 2,
                         lag_rows * (lag_rows + 1) // 2])
                    + new_row(
                        12, 2, price_n, price_n - 1,
                        price_n - 1, [price_method], 0,
                        "PriceToReturn",
                        [len(price_method), price_n - 1,
                         float(rets.sum()),
                         float(rets[0]),
                         float(rets[-1])])
                    + new_row(
                        13, 3, ret_n, ret_n + 1,
                        ret_n + 1, [ret_method],
                        round(start * 100),
                        "ReturnToPrice",
                        [len(ret_method), start, final,
                         ret_n + 1])
                    + new_row(
                        14, 2, gc_n, 2, 2, [], 0,
                        "GrangerCausalityTest",
                        [gc_n, (gc_n + 1) / 2, gc_n + 1,
                         0])
                    + new_row(
                        15, 1, lm_n, 1, 1, [], 0,
                        "LeybourneMcCabeTest",
                        [lm_n, (lm_n + 1) / 2, 0])
                    + new_row(
                        16, 6, width, verbosity, 3,
                        [canon[sampler]], 0,
                        "SamplerOptions",
                        [len(canon[sampler]), width, 1,
                         verbosity]))
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Estimated {v}.Forecasted"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.PriorKind)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumForecasts"
                      " length({v}.Message)>0")
                echoes = ["a.NumSeries a.P",
                          "b.NumSeries b.P",
                          "c.NumSeries c.P",
                          "d.NumPredictors d.BetaDim",
                          "e.NumPredictors e.BetaDim",
                          "f.NumPredictors f.BetaDim"
                          " f.NumBetaDraws"
                          " f.NumSigma2Draws",
                          "g.NumPredictors g.BetaDim"
                          " g.HasLogPDF",
                          "h.NumPredictors h.BetaDim"]
                fields = " ".join(
                    ov.format(v=v) + " " + echo
                    for v, echo in zip("abcdefgh", echoes))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.Estimated {v}.Forecasted"
                      " {v}.NumForecasts {v}.Simulated"
                      " length({v}.Kind)"
                      " length({v}.Message)>0")
                specifics = [
                    "i.NumPredictors i.BetaDim"
                    " length(i.PriorKind)",
                    "j.NumStates j.NumSeries j.P",
                    "k.Lag k.NumRows k.NumCols k.NumNaN"
                    " k.LagSum k.DataSum",
                    "l.MethodLength l.NumReturns"
                    " l.ReturnSum l.FirstReturn"
                    " l.LastReturn",
                    "m.MethodLength m.StartPrice"
                    " m.FinalPrice m.NumPrices",
                    "n.NumObs n.CauseMean n.EffectMean"
                    " n.Tested",
                    "o.NumObs o.SeriesMean o.Tested",
                    "p.SamplerLength p.Width p.HasWidth"
                    " p.VerbosityLevel"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       specifics))
                src_code = (
                    f"a=varm({m},{p});"
                    f" b=bayesvarm({m},{p});"
                    f" c=normalbvarm({m},{p});"
                    f" d=semiconjugateblm({q});"
                    f" e=diffuseblm({q});"
                    f" f=empiricalblm({q});"
                    f" g=customblm({q});"
                    f" h=mixconjugateblm({q});"
                    f" i=mixsemiconjugateblm({r});"
                    f" j=msVAR({states},{ms_series},"
                    f"{ms_lags});"
                    f" k=lagmatrix((1:{lag_rows})',"
                    f"{lag});"
                    f" l=price2ret(100+(1:{price_n})',"
                    f"'{price_method}');"
                    f" m=ret2price(0.001*ones({ret_n},1),"
                    f"{start},'{ret_method}');"
                    f" n=gctest((1:{gc_n})',"
                    f"(2:2:{2 * gc_n})');"
                    f" o=lmctest((1:{lm_n})');"
                    f" p=sampleroptions('Sampler',"
                    f"'{sampler}','Width',{width},"
                    f"'VerbosityLevel',{verbosity});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz825 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=varm(2,4); s=h.Estimated;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_var_estimation(self):
        e = env("h=varm(2,4); s=h.Estimated;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_bayesvarm_posterior(self):
        e = env("h=bayesvarm(3,4); s=h.Estimated;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_blm_priors(self):
        e = env("h=semiconjugateblm(3);"
                " s=h.Estimated;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_empirical_draws(self):
        e = env("h=empiricalblm(3); s=h.Estimated;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_custom_logpdf(self):
        e = env("h=customblm(3); s=h.Estimated;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_forecast_simulate(self):
        e = env("h=varm(2,4); s=h.Forecasted;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=mixsemiconjugateblm(3);"
                " s=h.Estimated;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
