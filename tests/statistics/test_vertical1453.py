#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1453 guard: Statistics vertical depth, bootci completed.

The step-1447 note named fitdist 'Options' as a remaining gap but
bootci 'norm'/'student' as the bigger one in this family; the
'Options' surface is thin (statset tolerances only bite iterative
fits and their exact effect is unverifiable here), so this step
closes bootci instead.  Before it, bootci accepted only Type
'bca'/'per'/'cper', had no second output, and rejected the
documented 'Weights', 'Options' and 'Nbootstd' name-values.
Documented semantics (MathWorks bootci / perfcurve pages): Type
is 'bca' (default), 'norm'/'normal' (normal approximation with
bootstrapped bias and standard error), 'per'/'percentile',
'cper'/'corrected percentile' or 'stud'/'student' (studentized
bootstrap, standard errors estimated by an inner bootstrap of
'Nbootstd' samples, default 100); [ci,bootstat] also returns the
bootstrap statistics; 'Weights' are nonnegative observation
weights used as resampling probabilities; 'Options' is a statset
structure (parallel options; no effect on the interval itself).

Oracles independent of the implementation path: exact recomputation
of the norm/per/cper intervals from the returned bootstat by the
documented formulas, analytic normal/t intervals for a mean
(halfwidth ratios), Monte Carlo coverage of the norm interval
through the implementation and of the studentized formula in
vectorised numpy, and degenerate-weight/constant-data exactness.
Each check() is one case; run directly to print pass/total per
section.  Fixes live in ext/statistics/ext_compat_stats1453.py;
mr.py untouched.
"""
import math
import unittest

import numpy as np
from scipy import stats as st

import mr

CASES = [0, 0]
FAILURES = []
SECTION = ["?"]
SECTION_COUNTS = {}


def run_env(src):
    return mr.run_source(src).env


def run(src):
    v = run_env(src)["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def _tally(ok, name, detail=""):
    CASES[0] += 1
    SECTION_COUNTS.setdefault(SECTION[0], [0, 0])[0] += 1
    if ok:
        CASES[1] += 1
        SECTION_COUNTS[SECTION[0]][1] += 1
    else:
        FAILURES.append(f"{SECTION[0]} {name}: {detail}")


def check(name, src, expected, tol=1e-9):
    exp = np.asarray(expected, dtype=float)
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001 - recorded as a case
        _tally(False, name, f"ERROR {e} :: {src[:110]}")
        return
    if exp.size == got.size:
        exp = exp.reshape(got.shape)
    ok = got.shape == exp.shape and np.allclose(
        got, exp, atol=tol, rtol=max(tol, 1e-9), equal_nan=True)
    _tally(ok, name, f"got {got.tolist()} want {exp.tolist()} "
                     f":: {src[:110]}")


def check_bool(name, fn):
    try:
        ok, detail = fn()
    except Exception as e:  # noqa: BLE001 - recorded as a case
        _tally(False, name, f"ERROR {e}")
        return
    _tally(bool(ok), name, detail)


def check_err(name, src):
    try:
        run(src)
    except Exception:  # noqa: BLE001 - any named error counts
        _tally(True, name)
        return
    _tally(False, name, f"expected error :: {src[:110]}")


def col(x):
    return "[" + "; ".join(repr(float(v)) for v in np.ravel(x)) + "]"


rng = np.random.default_rng(1453)
XN = st.norm.rvs(loc=5.0, scale=2.0, size=40, random_state=rng)
XE = st.expon.rvs(scale=3.0, size=35, random_state=rng)
PRE_N = f"x={col(XN)}; "
PRE_E = f"x={col(XE)}; "
Z95 = float(st.norm.ppf(0.975))


def norm_oracle(theta, bs, alpha=0.05):
    # documented: centre theta - bias, halfwidth z * boot SE
    bias = float(np.mean(bs)) - theta
    se = float(np.std(bs, ddof=1))
    z = float(st.norm.ppf(1 - alpha / 2))
    c = theta - bias
    return np.array([[c - z * se], [c + z * se]])


class TestVertical1453(unittest.TestCase):
    def test_all(self):
        # ---------- S01 norm ----------
        SECTION[0] = "S01-norm"

        def norm_exact():
            e = run_env("rng(11); " + PRE_N +
                        "[ci,bs]=bootci(800,{@mean,x},'type','norm');")
            ci, bs = np.asarray(e["ci"], float), np.asarray(e["bs"], float)
            want = norm_oracle(float(np.mean(XN)), bs.ravel())
            return (bs.shape == (800, 1)
                    and np.allclose(ci, want, atol=1e-12),
                    f"ci={ci.ravel()} want={want.ravel()} bs={bs.shape}")
        check_bool("norm exact from bootstat (mean)", norm_exact)

        def norm_exact_std():
            e = run_env("rng(12); " + PRE_E +
                        "[ci,bs]=bootci(800,{@std,x},'type','norm',"
                        "'alpha',0.1);")
            ci, bs = np.asarray(e["ci"], float), np.asarray(e["bs"], float)
            want = norm_oracle(float(np.std(XE, ddof=1)), bs.ravel(), 0.1)
            return (np.allclose(ci, want, atol=1e-12),
                    f"ci={ci.ravel()} want={want.ravel()}")
        check_bool("norm exact from bootstat (std, alpha .1)",
                   norm_exact_std)

        def norm_vector():
            e = run_env("rng(13); " + PRE_N +
                        "[ci,bs]=bootci(600,{@(v)[mean(v) std(v)],x},"
                        "'type','norm');")
            ci, bs = np.asarray(e["ci"], float), np.asarray(e["bs"], float)
            thetas = [float(np.mean(XN)), float(np.std(XN, ddof=1))]
            want = np.hstack([norm_oracle(thetas[k], bs[:, k])
                              for k in range(2)])
            return (ci.shape == (2, 2) and bs.shape == (600, 2)
                    and np.allclose(ci, want, atol=1e-12),
                    f"ci={ci} want={want}")
        check_bool("norm vector statistic exact", norm_vector)

        check("norm constant data", "rng(1); y=bootci(200,{@mean,"
              "[7;7;7;7]},'type','norm');", [[7.0], [7.0]], tol=1e-12)
        check("norm alias normal same seed", "rng(21); " + PRE_N +
              "a=bootci(400,{@mean,x},'type','norm'); rng(21); "
              "b=bootci(400,{@mean,x},'type','normal'); y=a-b;",
              [[0.0], [0.0]], tol=0)
        check("norm case-insensitive Type", "rng(21); " + PRE_N +
              "a=bootci(400,{@mean,x},'type','norm'); rng(21); "
              "b=bootci(400,{@mean,x},'TYPE','NORM'); y=a-b;",
              [[0.0], [0.0]], tol=0)
        check("norm positional form", "rng(21); " + PRE_N +
              "a=bootci(400,{@mean,x},'type','norm'); rng(21); "
              "b=bootci(400,@mean,x,'type','norm'); y=a-b;",
              [[0.0], [0.0]], tol=0)

        def norm_alpha_nests():
            e = run_env("rng(31); " + PRE_N +
                        "a=bootci(600,{@mean,x},'type','norm'); rng(31); "
                        "b=bootci(600,{@mean,x},'type','norm',"
                        "'alpha',0.2);")
            a, b = np.asarray(e["a"], float), np.asarray(e["b"], float)
            return (b[0, 0] > a[0, 0] and b[1, 0] < a[1, 0]
                    and a[0, 0] < np.mean(XN) < a[1, 0],
                    f"a={a.ravel()} b={b.ravel()}")
        check_bool("norm alpha nests, brackets mean", norm_alpha_nests)

        def norm_analytic():
            # halfwidth vs z*s/sqrt(n): bootstrap SE of the mean is
            # sqrt((n-1)/n)*s/sqrt(n) in expectation
            e = run_env("rng(41); " + PRE_N +
                        "ci=bootci(4000,{@mean,x},'type','norm');")
            ci = np.asarray(e["ci"], float)
            hw = (ci[1, 0] - ci[0, 0]) / 2
            want = Z95 * float(np.std(XN, ddof=1)) / math.sqrt(len(XN))
            return (0.88 < hw / want < 1.05,
                    f"hw={hw} analytic={want} ratio={hw/want}")
        check_bool("norm halfwidth vs analytic z*s/sqrt(n)",
                   norm_analytic)

        def norm_two_datasets():
            e = run_env("rng(51); " + PRE_N + f"z={col(XN * 0.5 + 1)}; "
                        "[ci,bs]=bootci(600,{@(a,b) mean(a-b),x,z},"
                        "'type','norm');")
            ci, bs = np.asarray(e["ci"], float), np.asarray(e["bs"], float)
            want = norm_oracle(float(np.mean(XN - (XN * 0.5 + 1))),
                               bs.ravel())
            return (np.allclose(ci, want, atol=1e-12),
                    f"ci={ci.ravel()} want={want.ravel()}")
        check_bool("norm two datasets exact", norm_two_datasets)

        # ---------- S02 student ----------
        SECTION[0] = "S02-student"
        check("student constant data", "rng(1); y=bootci(100,"
              "{@mean,[7;7;7;7]},'type','student','nbootstd',20);",
              [[7.0], [7.0]], tol=1e-12)
        check("student constant statistic", "rng(1); " + PRE_N +
              "y=bootci(100,{@(v) 3,x},'type','student',"
              "'nbootstd',20);", [[3.0], [3.0]], tol=1e-12)
        check("student alias stud same seed", "rng(61); " + PRE_N +
              "a=bootci(150,{@mean,x},'type','student',"
              "'nbootstd',25); rng(61); "
              "b=bootci(150,{@mean,x},'type','stud','nbootstd',25); "
              "y=a-b;", [[0.0], [0.0]], tol=0)
        check("student default nbootstd runs", "rng(62); " + PRE_N +
              "a=bootci(60,{@mean,x},'type','student'); "
              "y=[a(1)<mean(x); a(2)>mean(x)];", [[1.0], [1.0]], tol=0)

        def student_alpha_nests():
            e = run_env("rng(71); " + PRE_E +
                        "a=bootci(300,{@mean,x},'type','student',"
                        "'nbootstd',40); rng(71); "
                        "b=bootci(300,{@mean,x},'type','student',"
                        "'nbootstd',40,'alpha',0.2);")
            a, b = np.asarray(e["a"], float), np.asarray(e["b"], float)
            return (b[0, 0] > a[0, 0] and b[1, 0] < a[1, 0]
                    and a[0, 0] < np.mean(XE) < a[1, 0],
                    f"a={a.ravel()} b={b.ravel()}")
        check_bool("student alpha nests, brackets mean",
                   student_alpha_nests)

        def student_t_interval():
            # studentized bootstrap for a normal mean tracks the
            # analytic t interval theta +- t(.975,n-1)*s/sqrt(n)
            e = run_env("rng(81); " + PRE_N +
                        "ci=bootci(600,{@mean,x},'type','student',"
                        "'nbootstd',60);")
            ci = np.asarray(e["ci"], float)
            n = len(XN)
            hw_t = float(st.t.ppf(0.975, n - 1)) \
                * float(np.std(XN, ddof=1)) / math.sqrt(n)
            hw = (ci[1, 0] - ci[0, 0]) / 2
            centre = (ci[1, 0] + ci[0, 0]) / 2
            return (0.72 < hw / hw_t < 1.35
                    and abs(centre - np.mean(XN)) < 0.4 * hw_t,
                    f"ci={ci.ravel()} hw={hw} hw_t={hw_t}")
        check_bool("student tracks analytic t interval",
                   student_t_interval)

        def student_skew_wider_up():
            # exponential mean: studentized interval reaches further
            # above the estimate than below (right skew)
            e = run_env("rng(91); " + PRE_E +
                        "ci=bootci(500,{@mean,x},'type','student',"
                        "'nbootstd',50);")
            ci = np.asarray(e["ci"], float)
            m = float(np.mean(XE))
            return (ci[1, 0] - m > m - ci[0, 0] > 0,
                    f"ci={ci.ravel()} mean={m}")
        check_bool("student skew asymmetry (exponential mean)",
                   student_skew_wider_up)

        def student_vector():
            e = run_env("rng(101); " + PRE_N +
                        "[ci,bs]=bootci(200,{@(v)[mean(v) std(v)],x},"
                        "'type','student','nbootstd',30);")
            ci, bs = np.asarray(e["ci"], float), np.asarray(e["bs"], float)
            thetas = np.array([np.mean(XN), np.std(XN, ddof=1)])
            return (ci.shape == (2, 2) and bs.shape == (200, 2)
                    and bool(np.all(ci[0] < thetas))
                    and bool(np.all(ci[1] > thetas)),
                    f"ci={ci} thetas={thetas}")
        check_bool("student vector statistic brackets", student_vector)

        def student_bootstat():
            e = run_env("rng(111); " + PRE_N +
                        "[ci,bs]=bootci(250,{@mean,x},'type','student',"
                        "'nbootstd',20);")
            bs = np.asarray(e["bs"], float)
            return (bs.shape == (250, 1)
                    and abs(float(np.mean(bs)) - np.mean(XN)) < 0.35,
                    f"bs mean={np.mean(bs)} x mean={np.mean(XN)}")
        check_bool("student bootstat shape/centre", student_bootstat)

        # ---------- S03 bootstat + aliases for old types ----------
        SECTION[0] = "S03-bootstat"

        def per_exact():
            e = run_env("rng(121); " + PRE_N +
                        "[ci,bs]=bootci(900,{@mean,x},'type','per');")
            ci, bs = np.asarray(e["ci"], float), np.asarray(e["bs"], float)
            want = np.quantile(bs, [0.025, 0.975]).reshape(2, 1)
            return (np.allclose(ci, want, atol=1e-12),
                    f"ci={ci.ravel()} want={want.ravel()}")
        check_bool("per exact quantile of bootstat", per_exact)

        def cper_exact():
            e = run_env("rng(131); " + PRE_E +
                        "[ci,bs]=bootci(900,{@mean,x},'type','cper');")
            ci, bs = np.asarray(e["ci"], float), np.asarray(e["bs"], float)
            th = float(np.mean(XE))
            q = np.quantile(bs, [0.025, 0.975])
            want = np.array([[2 * th - q[1]], [2 * th - q[0]]])
            return (np.allclose(ci, want, atol=1e-12),
                    f"ci={ci.ravel()} want={want.ravel()}")
        check_bool("cper exact reflection of bootstat", cper_exact)

        def bca_bootstat():
            e = run_env("rng(141); " + PRE_N +
                        "[ci,bs]=bootci(900,{@mean,x});")
            ci, bs = np.asarray(e["ci"], float), np.asarray(e["bs"], float)
            return (bs.shape == (900, 1)
                    and bs.min() <= ci[0, 0] < np.mean(XN) < ci[1, 0]
                    <= bs.max(),
                    f"ci={ci.ravel()} bs range {bs.min()} {bs.max()}")
        check_bool("bca default bootstat + bracket", bca_bootstat)

        check("alias percentile same seed", "rng(151); " + PRE_N +
              "a=bootci(400,{@mean,x},'type','per'); rng(151); "
              "b=bootci(400,{@mean,x},'type','percentile'); y=a-b;",
              [[0.0], [0.0]], tol=0)
        check("alias corrected percentile same seed",
              "rng(151); " + PRE_N +
              "a=bootci(400,{@mean,x},'type','cper'); rng(151); "
              "b=bootci(400,{@mean,x},'type','corrected percentile'); "
              "y=a-b;", [[0.0], [0.0]], tol=0)
        check("seeded reproducibility norm", "rng(161); " + PRE_N +
              "a=bootci(400,{@mean,x},'type','norm'); rng(161); "
              "b=bootci(400,{@mean,x},'type','norm'); y=a-b;",
              [[0.0], [0.0]], tol=0)
        check("string bootfun regression", "rng(171); " + PRE_N +
              "y=bootci(300,'mean',x,'type','per'); "
              "y=[y(1)<mean(x); y(2)>mean(x)];", [[1.0], [1.0]], tol=0)

        # ---------- S04 Monte Carlo coverage ----------
        SECTION[0] = "S04-coverage"

        def norm_coverage_impl():
            r = np.random.default_rng(20261231)
            reps, hits = 120, 0
            for i in range(reps):
                x = r.normal(2.0, 1.5, size=25)
                e = run_env(f"rng({1000 + i}); x={col(x)}; "
                            "ci=bootci(300,{@mean,x},'type','norm');")
                ci = np.asarray(e["ci"], float)
                hits += bool(ci[0, 0] <= 2.0 <= ci[1, 0])
            cov = hits / reps
            return (0.86 <= cov <= 1.0, f"norm coverage {cov:.3f} "
                                        f"({hits}/{reps})")
        check_bool("norm MC coverage (implementation, normal mean)",
                   norm_coverage_impl)

        def student_coverage_formula():
            # vectorised studentized bootstrap for an exponential
            # mean: validates the pivot formula the implementation
            # uses (outer t quantiles, outer bootstrap SE scale)
            r = np.random.default_rng(1453)
            reps, n, nboot, nstd = 400, 20, 300, 40
            hits = 0
            for _ in range(reps):
                x = r.exponential(3.0, size=n)
                theta = x.mean()
                idx = r.integers(0, n, size=(nboot, n))
                outer = x[idx]
                th_b = outer.mean(axis=1)
                se_hat = th_b.std(ddof=1)
                jdx = r.integers(0, n, size=(nboot, nstd, n))
                inner = np.take_along_axis(
                    outer[:, None, :], jdx, axis=2).mean(axis=2)
                se_b = inner.std(axis=1, ddof=1)
                with np.errstate(divide="ignore", invalid="ignore"):
                    t = np.where(se_b > 0, (th_b - theta) / se_b, 0.0)
                qlo, qhi = np.quantile(t, [0.025, 0.975])
                lo, hi = theta - qhi * se_hat, theta - qlo * se_hat
                hits += bool(lo <= 3.0 <= hi)
            cov = hits / reps
            return (0.88 <= cov <= 0.995,
                    f"student formula coverage {cov:.3f} ({hits}/{reps})")
        check_bool("student MC coverage (formula, exponential mean)",
                   student_coverage_formula)

        # ---------- S05 Weights / Options ----------
        SECTION[0] = "S05-weights-options"
        check("weights concentrated per exact",
              "rng(181); x=[1;2;3;4;5]; w=[0;0;1;0;0]; "
              "[ci,bs]=bootci(200,{@mean,x},'type','per',"
              "'weights',w); y=[ci; min(bs); max(bs)];",
              [[3.0], [3.0], [3.0], [3.0]], tol=0)
        # norm centre is bias-corrected: theta=3, every resample
        # mean is 4, so the interval sits at 2*3-4=2 exactly
        check("weights concentrated norm exact",
              "rng(181); x=[1;2;3;4;5]; w=[0;0;0;1;0]; "
              "y=bootci(200,{@mean,x},'type','norm','weights',w);",
              [[2.0], [2.0]], tol=0)
        check("weights with student brackets",
              "rng(181); " + PRE_N +
              "w=linspace(0.5,2,40)'; "
              "a=bootci(200,{@mean,x},'type','student',"
              "'nbootstd',30,'weights',w); "
              "y=[a(1)<mean(x); a(2)>mean(x)];", [[1.0], [1.0]], tol=0)
        check("weights uniform equals unweighted seed",
              "rng(191); " + PRE_N +
              "a=bootci(400,{@mean,x},'type','per'); rng(191); "
              "b=bootci(400,{@mean,x},'type','per','weights',"
              "ones(40,1)); y=a-b;", [[0.0], [0.0]], tol=0)

        def weights_shift():
            # one huge outlier with tiny weight: interval collapses
            # toward the bulk vs the unweighted interval
            src = ("x=[" + ";".join(["1"] * 19 + ["100"]) + "]; "
                   "w=[" + ";".join(["1"] * 19 + ["0.001"]) + "]; ")
            e = run_env("rng(201); " + src +
                        "a=bootci(600,{@mean,x},'type','per'); "
                        "rng(201); b=bootci(600,{@mean,x},'type','per',"
                        "'weights',w);")
            a, b = np.asarray(e["a"], float), np.asarray(e["b"], float)
            return (b[1, 0] < 2.0 < a[1, 0],
                    f"unweighted={a.ravel()} weighted={b.ravel()}")
        check_bool("weights downweight outlier", weights_shift)

        def weights_bca_runs():
            e = run_env("rng(211); " + PRE_N +
                        "w=linspace(0.5,2,40)'; "
                        "ci=bootci(500,{@mean,x},'weights',w);")
            ci = np.asarray(e["ci"], float)
            return (bool(np.all(np.isfinite(ci)))
                    and ci[0, 0] < ci[1, 0], f"ci={ci.ravel()}")
        check_bool("weights with bca finite", weights_bca_runs)

        check("Options statset no effect same seed",
              "rng(221); " + PRE_N +
              "a=bootci(400,{@mean,x},'type','norm'); rng(221); "
              "b=bootci(400,{@mean,x},'type','norm','options',"
              "statset('UseParallel',true)); y=a-b;",
              [[0.0], [0.0]], tol=0)
        check("Options with student runs",
              "rng(231); " + PRE_N +
              "a=bootci(120,{@mean,x},'type','student',"
              "'nbootstd',25,'options',statset('UseSubstreams',"
              "true)); y=[a(1)<mean(x); a(2)>mean(x)];",
              [[1.0], [1.0]], tol=0)

        # ---------- S06 errors + regression ----------
        SECTION[0] = "S06-errors-regression"
        check_err("bogus Type errors", PRE_N +
                  "y=bootci(100,{@mean,x},'type','bogus');")
        check_err("nbootstd zero errors", PRE_N +
                  "y=bootci(100,{@mean,x},'type','student',"
                  "'nbootstd',0);")
        check_err("nbootstd non-integer errors", PRE_N +
                  "y=bootci(100,{@mean,x},'type','student',"
                  "'nbootstd',2.5);")
        check_err("nbootstd negative errors", PRE_N +
                  "y=bootci(100,{@mean,x},'type','student',"
                  "'nbootstd',-3);")
        check_err("weights negative errors", PRE_N +
                  "w=ones(40,1); w(1)=-1; "
                  "y=bootci(100,{@mean,x},'weights',w);")
        check_err("weights wrong length errors", PRE_N +
                  "y=bootci(100,{@mean,x},'weights',ones(5,1));")
        check_err("weights all zero errors", PRE_N +
                  "y=bootci(100,{@mean,x},'weights',zeros(40,1));")
        check_err("weights NaN errors", PRE_N +
                  "w=ones(40,1); w(2)=NaN; "
                  "y=bootci(100,{@mean,x},'weights',w);")
        check_err("Options non-struct errors", PRE_N +
                  "y=bootci(100,{@mean,x},'options',5);")
        check_err("unknown option errors", PRE_N +
                  "y=bootci(100,{@mean,x},'foo',1);")
        check_err("alpha zero errors", PRE_N +
                  "y=bootci(100,{@mean,x},'type','norm','alpha',0);")
        check_err("alpha one errors", PRE_N +
                  "y=bootci(100,{@mean,x},'type','student',"
                  "'alpha',1);")
        check_err("three outputs error", PRE_N +
                  "[a,b,c]=bootci(100,{@mean,x},'type','norm'); y=a;")
        check("bca regression seeded bracket", "rng(3); "
              "y=bootci(500,{@mean,(1:20)'}); "
              "y=[y(1)<10.5; y(2)>10.5; y(1)>=1; y(2)<=20];",
              [[1.0], [1.0], [1.0], [1.0]], tol=0)
        check("jackknife regression", "y=jackknife(@mean,[1 2 3 4]');",
              [[3.0], [8 / 3], [7 / 3], [2.0]], tol=1e-12)
        check("bootstrp regression", "rng(7); "
              "y=bootstrp(200,@mean,[5 5 5 5]'); y=[min(y); max(y)];",
              [[5.0], [5.0]], tol=0)

        for f in FAILURES:
            print("FAIL", f)
        for s in sorted(SECTION_COUNTS):
            tot, ok = SECTION_COUNTS[s]
            print(f"{s}: {ok}/{tot}")
        print(f"TOTAL {CASES[1]}/{CASES[0]}")
        self.assertEqual(CASES[1], CASES[0],
                         f"{len(FAILURES)} failures")


if __name__ == "__main__":
    unittest.main(verbosity=1)
