#!/usr/bin/env python3
"""Lane-2 differential fuzz: Taraz distribution pdf/cdf/inv vs SciPy.

Seed fixed (20261223). Independent witness: scipy.stats (SciPy 1.11.4
on this VM at authoring time; version printed at run). MATLAB
signatures per MathWorks Statistics Toolbox docs; parameter mapping
to SciPy is stated per family below.

Tolerances: pdf/cdf rel 1e-9 abs 1e-12; continuous inv rel 1e-7
abs 1e-9 (tail quantiles are ill-conditioned); discrete inv exact.
Exit code 1 if any mismatch.
"""
import json
import math
import sys

import numpy as np
from scipy import stats

import mr

SEED = 20261223
rng = np.random.default_rng(SEED)

CASES = []  # (matlab_call, expected, kind) kind in pdf/cdf/inv/dinv


def add(call, expected, kind):
    CASES.append((call, float(expected), kind))


def fmt(v):
    return repr(float(v))


def logu(lo, hi):
    return float(np.exp(rng.uniform(math.log(lo), math.log(hi))))


def tail_p():
    # p spread into both tails: log-uniform distance from 0/1
    u = rng.uniform(0, 1)
    if u < 0.4:
        return float(10 ** rng.uniform(-6, -0.3))
    if u < 0.8:
        return float(1 - 10 ** rng.uniform(-6, -0.3))
    return float(rng.uniform(0.01, 0.99))


# Each family: (name, draw_params, scipy_dist(params), matlab_args(params))
# matlab_args returns the parameter part of the call, after x/p.
FAMILIES = [
    ("norm", lambda: (rng.normal(0, 5), logu(0.01, 10)),
     lambda mu, s: stats.norm(mu, s), lambda mu, s: f"{fmt(mu)},{fmt(s)}"),
    ("t", lambda: (logu(0.2, 500),),
     lambda nu: stats.t(nu), lambda nu: fmt(nu)),
    ("chi2", lambda: (logu(0.1, 500),),
     lambda nu: stats.chi2(nu), lambda nu: fmt(nu)),
    ("gam", lambda: (logu(0.05, 50), logu(0.01, 20)),
     lambda a, b: stats.gamma(a, scale=b),
     lambda a, b: f"{fmt(a)},{fmt(b)}"),
    ("beta", lambda: (logu(0.05, 50), logu(0.05, 50)),
     lambda a, b: stats.beta(a, b), lambda a, b: f"{fmt(a)},{fmt(b)}"),
    ("wbl", lambda: (logu(0.01, 20), logu(0.1, 10)),  # scale A, shape B
     lambda A, B: stats.weibull_min(B, scale=A),
     lambda A, B: f"{fmt(A)},{fmt(B)}"),
    ("logn", lambda: (rng.normal(0, 2), logu(0.01, 3)),
     lambda mu, s: stats.lognorm(s, scale=math.exp(mu)),
     lambda mu, s: f"{fmt(mu)},{fmt(s)}"),
    ("exp", lambda: (logu(0.01, 50),),
     lambda mu: stats.expon(scale=mu), lambda mu: fmt(mu)),
    ("unif", lambda: (lambda a: (a, a + logu(0.01, 20)))(rng.normal(0, 5)),
     lambda a, b: stats.uniform(a, b - a),
     lambda a, b: f"{fmt(a)},{fmt(b)}"),
    ("rayl", lambda: (logu(0.01, 20),),
     lambda b: stats.rayleigh(scale=b), lambda b: fmt(b)),
    ("f", lambda: (logu(0.2, 200), logu(0.2, 200)),
     lambda d1, d2: stats.f(d1, d2), lambda d1, d2: f"{fmt(d1)},{fmt(d2)}"),
    # MATLAB ev* is the type-I SMALLEST extreme value (Gumbel for
    # minima): evcdf(0,0,1)=1-exp(-1)=0.6321, i.e. scipy gumbel_l,
    # NOT gumbel_r. (First run of this fuzz mapped gumbel_r and
    # produced 46 false mismatches; harness bug, verified against
    # the MATLAB formula 1-exp(-exp((x-mu)/sigma)).)
    ("ev", lambda: (rng.normal(0, 5), logu(0.01, 10)),
     lambda mu, s: stats.gumbel_l(mu, s),
     lambda mu, s: f"{fmt(mu)},{fmt(s)}"),
    ("gp", lambda: (rng.uniform(-0.4, 1.5), logu(0.01, 20),
                    rng.normal(0, 3)),  # k, sigma, theta
     lambda k, s, th: stats.genpareto(k, scale=s, loc=th),
     lambda k, s, th: f"{fmt(k)},{fmt(s)},{fmt(th)}"),
]

DISCRETE = [
    # name, draw_params, scipy, matlab_args, shift (scipy k = matlab k+shift)
    ("poiss", lambda: (logu(0.01, 200),),
     lambda lam: stats.poisson(lam), lambda lam: fmt(lam), 0),
    ("bino", lambda: (int(rng.integers(1, 500)), rng.uniform(0.001, 0.999)),
     lambda n, p: stats.binom(n, p), lambda n, p: f"{n},{fmt(p)}", 0),
    ("geo", lambda: (rng.uniform(0.001, 0.999),),  # failures before success
     lambda p: stats.geom(p), lambda p: fmt(p), 1),
    ("nbin", lambda: (logu(0.1, 50), rng.uniform(0.001, 0.999)),
     lambda r, p: stats.nbinom(r, p), lambda r, p: f"{fmt(r)},{fmt(p)}", 0),
    ("hyge", lambda: (lambda M: (M, int(rng.integers(0, M + 1)),
                                  int(rng.integers(0, M + 1))))(
                      int(rng.integers(5, 500))),
     lambda M, K, N: stats.hypergeom(M, K, N),
     lambda M, K, N: f"{M},{K},{N}", 0),
]

N_PER_FAMILY = 14  # x 18 families x 3 kinds = 756 scalar cases


def build_cases():
    for name, draw, mk, args in FAMILIES:
        for _ in range(N_PER_FAMILY):
            par = draw()
            dist = mk(*par)
            a = args(*par)
            p = tail_p()
            x = float(dist.ppf(rng.uniform(0.0001, 0.9999)))
            if not math.isfinite(x):
                continue
            add(f"{name}pdf({fmt(x)},{a})", dist.pdf(x), "pdf")
            add(f"{name}cdf({fmt(x)},{a})", dist.cdf(x), "cdf")
            add(f"{name}inv({fmt(p)},{a})", dist.ppf(p), "inv")
        # out-of-support / boundary x for pdf/cdf
        par = draw()
        dist = mk(*par)
        a = args(*par)
        for x in (-1.0, 0.0):
            add(f"{name}pdf({fmt(x)},{a})", dist.pdf(x), "pdf")
            add(f"{name}cdf({fmt(x)},{a})", dist.cdf(x), "cdf")
    for name, draw, mk, args, shift in DISCRETE:
        for _ in range(N_PER_FAMILY):
            par = draw()
            dist = mk(*par)
            a = args(*par)
            p = tail_p()
            k = int(dist.ppf(rng.uniform(0.0001, 0.9999)))
            add(f"{name}pdf({k - shift},{a})", dist.pmf(k), "pdf")
            add(f"{name}cdf({k - shift},{a})", dist.cdf(k), "cdf")
            add(f"{name}inv({fmt(p)},{a})", dist.ppf(p) - shift, "dinv")
        # non-integer and negative k: MATLAB pdf=0, cdf=floor step
        par = draw()
        dist = mk(*par)
        a = args(*par)
        add(f"{name}pdf(2.5,{a})", 0.0, "pdf")
        add(f"{name}pdf(-1,{a})", 0.0, "pdf")
        add(f"{name}cdf(2.5,{a})", dist.cdf(2 + shift), "cdf")
        add(f"{name}cdf(-1,{a})", dist.cdf(-1 + shift), "cdf")


def close(got, exp, kind):
    if math.isnan(exp):
        return math.isnan(got)
    if math.isinf(exp):
        return got == exp
    if kind == "dinv":
        return got == exp
    if kind == "inv":
        return abs(got - exp) <= 1e-9 + 1e-7 * abs(exp)
    return abs(got - exp) <= 1e-12 + 1e-9 * abs(exp)


def build_edge_cases():
    # Deterministic regressions shrunk from fuzz mismatches.
    # finv upper tail with small d2: mr.py _fdist_builtin computes
    # z=betaincinv(d1/2,d2/2,p) then d2*z/(d1*(1-z)); as z->1 the
    # (1-z) term saturates. Complement form verified exact vs
    # scipy: w=betaincinv(d2/2,d1/2,1-p), x=d2*(1-w)/(d1*w).
    for p, d1, d2 in [(0.999, 5, 0.3), (0.99, 5, 0.3),
                      (0.999953951865647, 31.275420518153656,
                       0.2824804307979599)]:
        add(f"finv({fmt(p)},{fmt(d1)},{fmt(d2)})",
            stats.f.ppf(p, d1, d2), "inv")


def main():
    build_cases()
    build_edge_cases()
    mismatches = []
    errors = []
    for call, exp, kind in CASES:
        try:
            got = float(np.asarray(
                mr.run_source(f"y={call};").env["y"]).ravel()[0])
        except Exception as e:  # noqa: BLE001 - record, don't crash
            errors.append({"call": call, "expected": exp,
                           "error": str(e)[:160]})
            continue
        if not close(got, exp, kind):
            mismatches.append({"call": call, "kind": kind,
                               "taraz": got, "scipy": exp,
                               "abs_err": abs(got - exp)})
    funcs = sorted({c.split("(")[0] for c, _, _ in CASES})
    print(json.dumps({
        "seed": SEED, "scipy_cases": len(CASES),
        "functions": len(funcs), "function_names": funcs,
        "mismatches": len(mismatches), "errors": len(errors)}))
    for m in mismatches:
        print("MISMATCH", json.dumps(m))
    for e in errors:
        print("ERROR", json.dumps(e))
    return 1 if (mismatches or errors) else 0


if __name__ == "__main__":
    sys.exit(main())
