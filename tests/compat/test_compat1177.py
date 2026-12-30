#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1177 (Lane 1, compat): distribution-object methods
pdf/cdf/icdf/random -- defect class D02 of fuzz1171
(notes/fuzz/fuzz1171-fa.md), the heaviest class at 370 of 2,508
mismatches. Before this step pdf(pd,x) on a makedist/fitdist
object died with "distribution name is a string".

Oracle: SciPy values computed here from the object's own
ParameterValues read back through the interpreter, so a wrong
parameter order in the delegation fails; method names are the
documented MathWorks ProbabilityDistribution forms (doc-assumed,
no live MATLAB on this machine, as fuzz1171 recorded).
Negative pins: extra arguments and a bad cdf option are
EvalError, the generic string form is unchanged, and the
gmdistribution object (D11, not this step) still errors.
"""
import numpy as np
from scipy import stats

import mr
from mr import EvalError, run_source

PASS = 0


def ok(src):
    global PASS
    res = run_source(src)
    PASS += 1
    return res


def bad(src):
    global PASS
    try:
        run_source(src)
    except EvalError:
        PASS += 1
        return
    raise AssertionError(f"expected EvalError: {src!r}")


for name in ("pdf", "cdf", "icdf", "random"):
    assert name in mr.BUILTINS and name in mr.BUILTIN_HELP, name
PASS += 1

XS = "[-2 -1 0 0.5 1 2 3]"
xs = np.array([-2, -1, 0, 0.5, 1, 2, 3], float)
PS = "[0.01 0.1 0.25 0.5 0.75 0.9 0.99]"
ps = np.array([0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99])

# --- makedist Normal vs SciPy -----------------------------------
base = "pd=makedist('Normal','mu',0.5,'sigma',1.4); "
env = ok(base + f"y=pdf(pd,{XS}); c=cdf(pd,{XS}); "
                f"u=cdf(pd,{XS},'upper'); q=icdf(pd,{PS});").env
assert np.allclose(env["y"].ravel(), stats.norm.pdf(xs, 0.5, 1.4),
                   atol=1e-12), env["y"]
assert np.allclose(env["c"].ravel(), stats.norm.cdf(xs, 0.5, 1.4),
                   atol=1e-12), env["c"]
assert np.allclose(env["u"].ravel(), stats.norm.sf(xs, 0.5, 1.4),
                   atol=1e-12), env["u"]
assert np.allclose(env["q"].ravel(), stats.norm.ppf(ps, 0.5, 1.4),
                   atol=1e-10), env["q"]

# defaults and matrix shape preservation
env = ok("pd=makedist('Normal'); y=pdf(pd,[0 1;2 3]);").env
assert np.allclose(env["y"], stats.norm.pdf(
    np.array([[0, 1], [2, 3]], float)), atol=1e-12)

# --- makedist tLocationScale vs SciPy (mu, sigma, nu order) -----
base = "pd=makedist('tLocationScale','mu',1,'sigma',2,'nu',5); "
env = ok(base + f"y=pdf(pd,{XS}); c=cdf(pd,{XS}); "
                f"q=icdf(pd,{PS});").env
assert np.allclose(env["y"].ravel(),
                   stats.t.pdf(xs, 5, loc=1, scale=2), atol=1e-12)
assert np.allclose(env["c"].ravel(),
                   stats.t.cdf(xs, 5, loc=1, scale=2), atol=1e-12)
assert np.allclose(env["q"].ravel(),
                   stats.t.ppf(ps, 5, loc=1, scale=2), atol=1e-10)

# --- fitdist objects: all eight names, parameter order pinned ---
# (distribution, data, scipy maker from ParameterValues, support xs)
DATA = "[0.4 0.9 1.3 1.8 2.2 2.9 3.6 4.5]"
FIT = [
    ("Normal", DATA, lambda p: stats.norm(p[0], p[1])),
    ("Exponential", DATA, lambda p: stats.expon(scale=p[0])),
    ("Weibull", DATA, lambda p: stats.weibull_min(p[1], scale=p[0])),
    ("Gamma", DATA, lambda p: stats.gamma(p[0], scale=p[1])),
    ("Lognormal", DATA,
     lambda p: stats.lognorm(p[1], scale=np.exp(p[0]))),
    ("Beta", "[0.1 0.25 0.4 0.55 0.7 0.85]",
     lambda p: stats.beta(p[0], p[1])),
    ("Poisson", "[0 1 2 2 3 3 4 5 6]",
     lambda p: stats.poisson(p[0])),
    ("Uniform", DATA, lambda p: stats.uniform(p[0], p[1] - p[0])),
]
for dist, data, make in FIT:
    env = ok(f"pd=fitdist({data}','{dist}'); pv=pd.ParameterValues; "
             f"y=pdf(pd,{XS}); c=cdf(pd,{XS}); q=icdf(pd,{PS});").env
    d = make([float(t) for t in env["pv"].ravel()])
    want_pdf = d.pmf(xs) if dist == "Poisson" else d.pdf(xs)
    assert np.allclose(env["y"].ravel(), want_pdf, atol=1e-10), \
        (dist, env["y"], want_pdf)
    assert np.allclose(env["c"].ravel(), d.cdf(xs), atol=1e-10), dist
    assert np.allclose(env["q"].ravel(), d.ppf(ps), atol=1e-8), dist

# --- random: shape, support, reproducibility, generic equality --
env = ok(base + "rng(3); r=random(pd,2,3); rng(3); "
                "g=random('tLocationScale',1,2,5,2,3); "
                "s=random(pd); v=random(pd,[4 1]);").env
assert env["r"].shape == (2, 3) and np.all(np.isfinite(env["r"]))
assert np.array_equal(env["r"], env["g"]), (env["r"], env["g"])
assert env["s"].shape == (1, 1) and env["v"].shape == (4, 1)
env = ok("pd=fitdist([0 1 2 2 3 3 4 5 6]','Poisson'); "
         "rng(7); r=random(pd,1,50);").env
assert np.all(env["r"] >= 0) and np.all(env["r"] == np.floor(env["r"]))

# --- generic string form unchanged ------------------------------
env = ok(f"y=pdf('Normal',{XS},0.5,1.4); "
         f"c=cdf('Normal',{XS},0.5,1.4,'upper');").env
assert np.allclose(env["y"].ravel(), stats.norm.pdf(xs, 0.5, 1.4),
                   atol=1e-12)
assert np.allclose(env["c"].ravel(), stats.norm.sf(xs, 0.5, 1.4),
                   atol=1e-12)

# --- negative pins ----------------------------------------------
bad("pd=makedist('Normal'); y=pdf(pd);")
bad("pd=makedist('Normal'); y=pdf(pd,0,1);")
bad("pd=makedist('Normal'); y=icdf(pd,0.5,1);")
bad("pd=makedist('Normal'); y=cdf(pd,0,'lower');")
bad("pd=makedist('Normal'); y=cdf(pd,0,'upper',1);")
bad("y=pdf();")
bad("y=pdf('NoSuchDist',0,1);")
# D11 closed at step1197: gmdistribution object pdf now works
ok("gm=fitgmdist([0.1;0.2;5;5.1],2); y=pdf(gm,[0 5]');")

print(f"test_compat1177: {PASS} checks passed")
