#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 525 (Lane 1, compatibility): closing the
D1-D8 catalogue of step 522 Econometrics remainder.

D1 closed (class/isa/isobject for gjr/regARIMA and the new
D3 classes), D2 half-closed (estimate/simulate/forecast/
infer for gjr and regARIMA, numeric documented syntax;
table presample errors explicitly), D3 half-closed (all 8
catalogue names built: egcitest, jcitest, ssm, dssm,
bayeslm, conjugateblm, cffilter, lassoblm; analysis where
documented/analytic, explicit errors where the critical
table or model is undocumented), D4 half-closed (fieldnames
hides the house Type marker; direct s.Type and isfield
remain), D5 closed (table/timetable input and DataVariable/
DataVariables for pptest/vratiotest/hfilter with the
documented StatTbl shapes), D6/D7 pins kept (bare
constructor list in mr.py; assignment revalidation needs a
real class), D8 half-closed (pptest reg FStat filled with
the standard overall F; AR sign and p interpolation remain
the labelled step-522 interpretation).

Anchors are the official MathWorks examples: GJR forecast
with Y0=1.4, V0=2.1 gives 1.962 exactly and the
no-presample forecast is the unconditional variance 2;
bayeslm defaults A=3, B=1 and lasso shrinkage 0.01/1;
ssm(dssm) conversion sets diffuse variances to 1e7;
pptest StatTbl is 1x8 and vratiotest StatTbl 1x7 with the
documented variable names.

Seeded fuzz (seed 525525) against independent references
written in this file: GJR variance recursion and MMSE
forecast, regARIMA residual recursion and psi-weight YMSE,
Christiano-Fitzgerald asymmetric weights, Engle-Granger
cointegrating OLS plus Phillips-Perron residual statistic,
Johansen trace/max-eigenvalue statistics from the reduced
rank regression, conjugate posterior update.
"""
import math
import unittest

import numpy as np

import mr

NAMES = ("egcitest jcitest ssm dssm bayeslm conjugateblm "
         "cffilter lassoblm estimate infer").split()
REJECTED = ("egciTest jciTest bayesLM cfFilter "
            "stateSpaceModel").split()


def env(src):
    return mr.run_source(src).env


def lit(y):
    return "[" + ";".join(repr(float(v)) for v in y) + "]"


class TestCompat525(unittest.TestCase):
    def test_exist_built_and_rejected(self):
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(NAMES))
        src += "".join(f"b{i}=exist('{n}');"
                       for i, n in enumerate(REJECTED))
        e = env(src)
        self.assertEqual([e[f"a{i}"][0, 0]
                          for i in range(len(NAMES))],
                         [5] * len(NAMES))
        self.assertEqual(
            [e[f"b{i}"][0, 0] for i in range(len(REJECTED))],
            [0] * len(REJECTED))

    def test_d1_class_isa_isobject(self):
        cases = [
            ("gjr(1,1)", "gjr"),
            ("regARIMA(1,0,1)", "regARIMA"),
            ("ssm(0.5,0.2,2,0.01)", "ssm"),
            ("dssm(1,0.2,1,0.1)", "dssm"),
            ("bayeslm(3)", "diffuseblm"),
            ("bayeslm(3,'ModelType','conjugate')",
             "conjugateblm"),
            ("bayeslm(3,'ModelType','semiconjugate')",
             "semiconjugateblm"),
            ("bayeslm(3,'ModelType','lasso')", "lassoblm"),
            ("conjugateblm(3)", "conjugateblm"),
            ("lassoblm(3)", "lassoblm"),
        ]
        for expr, cls in cases:
            e = env(f"x={expr};c=class(x);"
                    f"i=isa(x,'{cls}');o=isobject(x);")
            self.assertEqual(e["c"], cls, expr)
            self.assertTrue(bool(e["i"][0, 0]), expr)
            self.assertTrue(bool(e["o"][0, 0]), expr)
        e = env("x=gjr(1,1);i=isa(x,'regARIMA');"
                "s=struct('a',1);c=class(s);o=isobject(s);")
        self.assertFalse(bool(e["i"][0, 0]))
        self.assertEqual(e["c"], "struct")
        self.assertFalse(bool(e["o"][0, 0]))

    def test_d4_fieldnames_hides_marker(self):
        e = env("f=fieldnames(gjr(1,1));")
        fields = [r[0] for r in e["f"].data]
        self.assertNotIn("Type", fields)
        self.assertEqual(
            fields,
            ["Description", "Distribution", "P", "Q",
             "Constant", "GARCH", "ARCH", "Leverage",
             "Offset"])
        e = env("f=fieldnames(struct('Type',1,'a',2));")
        self.assertEqual([r[0] for r in e["f"].data],
                         ["Type", "a"])

    def test_d2_gjr_documented_forecast_anchor(self):
        e = env("m=gjr(Constant=0.1,GARCH=0.7,ARCH=0.2,"
                "Leverage=0.1);"
                "v=forecast(m,100,'Y0',1.4,'V0',2.1);"
                "v1=forecast(m,100);")
        # official example: 0.1 + 0.7*2.1 + 0.2*1.4^2
        self.assertAlmostEqual(e["v"][0, 0], 1.962, places=12)
        # no presample: unconditional variance
        # 0.1/(1-0.7-0.2-0.05) = 2 exactly
        self.assertTrue(np.allclose(e["v1"], 2.0,
                                    atol=1e-12))

    def test_d2_simulate_shapes_and_reproducibility(self):
        e = env("m=gjr(Constant=0.001,GARCH=0.5,ARCH=0.2,"
                "Leverage=0.2);rng(7);[v,y]=simulate(m,50);"
                "rng(7);[v2,y2]=simulate(m,50);"
                "rng(7);[v3,y3]=simulate(m,50,'NumPaths',4);"
                "r=regARIMA('Intercept',1,'AR',0.5,"
                "'Variance',0.25);rng(3);yr=simulate(r,40);")
        self.assertEqual(e["v"].shape, (50, 1))
        self.assertTrue(np.array_equal(e["y"], e["y2"]))
        self.assertEqual(e["v3"].shape, (50, 4))
        self.assertTrue(np.all(e["v"] > 0))
        self.assertEqual(e["yr"].shape, (40, 1))

    def test_d2_estimate_recovers_and_errors(self):
        # simulate from known GJR, estimate the template:
        # fitted loglikelihood must beat the truth's
        # neighbourhood and parameters stay admissible
        e = env("m0=gjr(Constant=0.02,GARCH=0.6,ARCH=0.25,"
                "Leverage=0.1);rng(11);[v,y]=simulate(m0,800);"
                "[est,cov,ll]=estimate(gjr(1,1),y);"
                "[v0,e0,ll0]=infer(m0,y);")
        d = e["est"].data[0][0]
        self.assertGreater(d["Constant"][0, 0], 0)
        self.assertGreaterEqual(e["ll"][0, 0],
                                e["ll0"][0, 0] - 5.0)
        for src in ("y=simulate(gjr(1,1),10);",
                    "v=infer(gjr(1,1),randn(50,1));",
                    "v=forecast(regARIMA(1,0,1),5);",
                    "est=estimate(ssm(0.5,0.2,2),randn(50,1));"):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_d5_table_inputs(self):
        e = env("rng(5);y=cumsum(randn(120,1));"
                "z=cumsum(randn(120,1));"
                "tbl=table(y,z);"
                "s=pptest(tbl);"
                "s1=pptest(tbl,'DataVariable','y');"
                "[h,p,st,c]=pptest(y);"
                "sv=vratiotest(tbl);"
                "[tt,ct]=hfilter(tbl);"
                "[tt1,ct1]=hfilter(tbl,'DataVariables',1);")
        self.assertEqual(e["s"].shape, (1, 8))
        self.assertEqual(
            e["s"].names,
            ["h", "pValue", "stat", "cValue", "Lags",
             "Alpha", "Model", "Test"])
        # DataVariable='y' matches the numeric call exactly
        self.assertAlmostEqual(e["s1"].cols[2][0, 0],
                               e["st"][0, 0], places=12)
        self.assertEqual(e["sv"].shape, (1, 7))
        self.assertEqual(e["tt"].shape, (120, 2))
        self.assertEqual(e["tt1"].names, ["y"])
        # timetable keeps its row times
        e = env("tt=timetable(seconds((0:119)'),"
                "cumsum(sin((1:120)')/7),"
                "'VariableNames',{'y'});"
                "[tr,cy]=hfilter(tt);c=class(tr);")
        self.assertEqual(e["c"], "timetable")
        self.assertEqual(e["tr"].shape, (120, 1))

    def test_d8_fstat_filled(self):
        e = env("rng(2);y=cumsum(randn(150,1));"
                "[h,p,s,c,reg]=pptest(y,'Model','ARD');")
        reg = e["reg"].data[0][0]
        f = reg["FStat"].data[0][0]["FStat"][0, 0]
        fp = reg["FStat"].data[0][0]["pVal"][0, 0]
        ssr = reg["SSR"][0, 0]
        mse = reg["MSE"][0, 0]
        k = len(reg["coeff"])
        self.assertAlmostEqual(f, (ssr / (k - 1)) / mse,
                               places=10)
        self.assertTrue(0.0 <= fp <= 1.0)

    def test_d3_documented_defaults(self):
        e = env("b=bayeslm(3);bc=bayeslm(3,'ModelType',"
                "'conjugate');bl=bayeslm(3,'ModelType',"
                "'lasso');ds=dssm(1,0.2,1,0.1);ss=ssm(ds);"
                "s0=ssm(0.5,0.2,2);")
        bc = e["bc"].data[0][0]
        self.assertEqual((bc["A"][0, 0], bc["B"][0, 0]),
                         (3.0, 1.0))
        bl = e["bl"].data[0][0]
        self.assertEqual(bl["Lambda"].ravel().tolist(),
                         [0.01, 1.0, 1.0, 1.0])
        ds = e["ds"].data[0][0]
        self.assertTrue(math.isinf(ds["Cov0"][0, 0]))
        self.assertEqual(ds["StateType"][0, 0], 2.0)
        ss = e["ss"].data[0][0]
        self.assertEqual(ss["Cov0"][0, 0], 1e7)
        s0 = e["s0"].data[0][0]
        self.assertEqual(s0["D"].shape, (0, 0))

    def test_d3_explicit_errors_labelled(self):
        for src in (
                # egci critical table: only 2-var constant
                "t=(1:100)';x=cumsum(sin(t));"
                "[h,p]=egcitest([x x+1 x+2]);",
                "[h,p]=egcitest([cumsum(sin((1:100)')) "
                "cumsum(cos((1:100)'))],'Test','t2');",
                # jci forms other than H1
                "t=(1:100)';x=cumsum(sin(t));"
                "h=jcitest([x x+1],'Model','H2');",
                # bayeslm custom prior
                "m=bayeslm(2,'ModelType','custom');",
                # ssm ParamMap handle
                "m=ssm(@(p)p);",
        ):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_d6_bare_constructor_pin(self):
        e = env("r=regARIMA;p=r.P;")
        self.assertEqual(e["p"][0, 0], 0)

    @unittest.expectedFailure
    def test_d7_assignment_revalidation_pin(self):
        with self.assertRaises(Exception):
            env("r=regARIMA(1,0,1);r.Variance=-1;")

    def test_seeded_fuzz(self):
        rng = np.random.default_rng(525525)
        cases = elements = mismatches = 0

        def count(got, want, tol=1e-9):
            nonlocal elements, mismatches
            elements += 1
            mismatches += not np.isclose(
                float(got), float(want), rtol=tol, atol=1e-10)

        # --- gjr infer + forecast, 150 draws ---
        for i in range(150):
            kappa = float(rng.uniform(0.001, 0.1))
            gam = float(rng.uniform(0.3, 0.85))
            alp = float(rng.uniform(0.02, 0.3))
            xi = float(rng.uniform(-0.05, 0.25))
            off = float(rng.uniform(-0.05, 0.05))
            y = rng.standard_normal(60) * 0.2 + off
            e = env(
                f"m=gjr(Constant={kappa!r},GARCH={gam!r},"
                f"ARCH={alp!r},Leverage={xi!r},"
                f"Offset={off!r});y={lit(y)};"
                "[v,ee,ll]=infer(m,y);"
                "vf=forecast(m,10,'Y0',y(end),'V0',v(end));")
            eps = y - off
            unc = kappa / (1 - gam - alp - 0.5 * xi) \
                if 1 - gam - alp - 0.5 * xi > 0 else \
                float(np.var(y))
            v = np.empty(60)
            vprev, eprev = unc, math.sqrt(unc)
            for t in range(60):
                v[t] = kappa + gam * vprev + alp * eprev ** 2 \
                    + (xi * eprev ** 2 if eprev < 0 else 0)
                vprev, eprev = v[t], eps[t]
            cases += 1
            for t in range(0, 60, 7):
                count(e["v"][t, 0], v[t])
            # forecast recursion, MMSE expectations
            vh, eh = [v[-1]], [eps[-1]]
            want = []
            for h in range(10):
                val = kappa + gam * vh[-1]
                val += alp * (eh[-1] ** 2 if h == 0
                              else vh[-1])
                val += (xi * eh[-1] ** 2
                        if h == 0 and eh[-1] < 0
                        else 0.5 * xi * vh[-1] if h > 0
                        else 0.0)
                want.append(val)
                vh.append(val)
                eh.append(0.0)
            for h in range(10):
                count(e["vf"][h, 0], want[h])

        # --- regARIMA infer + forecast, 100 draws ---
        for i in range(100):
            phi = float(rng.uniform(-0.8, 0.8))
            th = float(rng.uniform(-0.8, 0.8))
            var = float(rng.uniform(0.05, 2.0))
            y = np.cumsum(rng.standard_normal(50)) * 0.3
            e = env(
                f"r=regARIMA('Intercept',0,'AR',{phi!r},"
                f"'MA',{th!r},'Variance',{var!r});"
                f"y={lit(y)};[ee,u,vv,ll]=infer(r,y);"
                "[yf,ymse,uf]=forecast(r,8,'Y0',y);")
            eps = np.empty(50)
            uprev, eprev = y[0], 0.0
            for t in range(50):
                eps[t] = y[t] - phi * uprev - th * eprev
                uprev, eprev = y[t], eps[t]
            cases += 1
            for t in range(0, 50, 6):
                count(e["ee"][t, 0], eps[t])
            psi = np.zeros(8)
            psi[0] = 1.0
            for h in range(1, 8):
                psi[h] = (th if h == 1 else 0.0) \
                    + phi * psi[h - 1]
            ymse = var * np.cumsum(psi ** 2)
            for h in range(8):
                count(e["ymse"][h, 0], ymse[h])
            uh, eh = y[-1], eps[-1]
            for h in range(8):
                u_new = phi * uh + (th * eh if h == 0 else 0)
                count(e["yf"][h, 0], u_new)
                uh = u_new

        # --- cffilter asymmetric, 60 draws ---
        for i in range(60):
            T = 80
            y = np.cumsum(rng.standard_normal(T)) \
                + 0.03 * np.arange(T)
            lower, upper = [(6, 32), (2, 8), (18, 96)][i % 3]
            e = env(f"y={lit(y)};[tr,cy]=cffilter(y,"
                    f"'LowerCutoff',{lower},"
                    f"'UpperCutoff',{upper});")
            a = 2 * math.pi / upper
            b = 2 * math.pi / lower
            B = np.array([(b - a) / math.pi] + [
                (math.sin(b * j) - math.sin(a * j))
                / (math.pi * j) for j in range(1, T)])
            cyc = np.empty(T)
            for t in range(T):
                nf, npast = T - 1 - t, t
                val = B[0] * y[t]
                if nf >= 1:
                    if nf > 1:
                        val += B[1:nf] @ y[t + 1:T - 1]
                    val += (-0.5 * B[0] - B[1:nf].sum()) \
                        * y[T - 1]
                if npast >= 1:
                    if npast > 1:
                        val += B[1:npast] @ y[t - 1:0:-1]
                    val += (-0.5 * B[0] - B[1:npast].sum()) \
                        * y[0]
                cyc[t] = val
            cases += 1
            for t in range(0, T, 5):
                count(e["cy"][t, 0], cyc[t])
                count(e["tr"][t, 0] + e["cy"][t, 0], y[t])

        # --- egcitest stat, 60 draws ---
        for i in range(60):
            T = 120
            x = np.cumsum(rng.standard_normal(T))
            yv = 1.5 * x + rng.standard_normal(T) * 0.5
            Y = np.column_stack([yv, x])
            src = "Y=[" + ";".join(
                f"{r[0]!r} {r[1]!r}" for r in Y) + "];"
            e = env(src + "[h,p,s,c,reg1,reg2]=egcitest(Y);")
            X1 = np.column_stack([np.ones(T), x])
            beta, *_ = np.linalg.lstsq(X1, yv, rcond=None)
            resid = yv - X1 @ beta
            dep, lag_e = resid[1:], resid[:-1]
            phi = float(lag_e @ dep / (lag_e @ lag_e))
            res2 = dep - phi * lag_e
            n = len(dep)
            s2 = float(res2 @ res2) / (n - 1)
            se = math.sqrt(s2 / float(lag_e @ lag_e))
            gamma0 = float(res2 @ res2) / n
            stat = math.sqrt(gamma0 / gamma0) \
                * (phi - 1) / se
            cases += 1
            count(e["s"][0, 0], stat)
            count(e["c"][0, 0], -3.34)
            count(e["reg1"].data[0][0]["coeff"][1, 0],
                  beta[1])

        # --- jcitest trace/maxeig, 60 draws ---
        for i in range(60):
            T, k = 150, 3
            base = np.cumsum(rng.standard_normal(T))
            Y = np.column_stack([
                base + rng.standard_normal(T) * 0.3,
                base + rng.standard_normal(T) * 0.3,
                np.cumsum(rng.standard_normal(T))])
            src = "Y=[" + ";".join(
                " ".join(repr(float(v)) for v in r)
                for r in Y) + "];"
            test = "trace" if i % 2 == 0 else "maxeig"
            e = env(src + f"[h,p,s,c,mles]=jcitest(Y,"
                    f"'Test','{test}');")
            dY = np.diff(Y, axis=0)
            dep, level = dY, Y[:-1]
            nobs = len(dep)
            Z = np.ones((nobs, 1))

            def resid_of(M):
                coef, *_ = np.linalg.lstsq(Z, M, rcond=None)
                return M - Z @ coef

            R0, R1 = resid_of(dep), resid_of(level)
            S00 = R0.T @ R0 / nobs
            S11 = R1.T @ R1 / nobs
            S01 = R0.T @ R1 / nobs
            M = np.linalg.solve(
                S11, S01.T @ np.linalg.solve(S00, S01))
            lam = np.sort(np.linalg.eigvals(M).real)[::-1]
            lam = np.clip(lam, 0, 1 - 1e-12)
            if test == "trace":
                want = [-nobs * np.sum(np.log(1 - lam[r:]))
                        for r in range(k)]
            else:
                want = list(-nobs * np.log(1 - lam))
            cases += 1
            for r in range(k):
                count(e["s"][0, r], want[r])
            # last-rank critical value at 5% is 3.8415
            count(e["c"][0, k - 1], 3.8415)

        # --- conjugate posterior, 40 draws ---
        for i in range(40):
            n, p = 60, 3
            X = rng.standard_normal((n, p))
            beta_true = rng.standard_normal(p + 1)
            Z = np.column_stack([np.ones(n), X])
            y = Z @ beta_true + rng.standard_normal(n) * 0.5
            src = "X=[" + ";".join(
                " ".join(repr(float(v)) for v in r)
                for r in X) + "];"
            e = env(src + f"y={lit(y)};"
                    "post=estimate(bayeslm(3,'ModelType',"
                    "'conjugate'),X,y);")
            Vn = np.linalg.inv(np.eye(p + 1) + Z.T @ Z)
            mun = Vn @ (Z.T @ y)
            An = 3 + n / 2
            Bn = 1 + 0.5 * float(
                y @ y - mun @ np.linalg.inv(Vn) @ mun)
            d = e["post"].data[0][0]
            cases += 1
            for j in range(p + 1):
                count(d["Mu"][j, 0], mun[j])
            count(d["A"][0, 0], An)
            count(d["B"][0, 0], Bn)

        print(f"fuzz525 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(cases, 470)
        self.assertEqual(mismatches, 0)


if __name__ == "__main__":
    unittest.main()
