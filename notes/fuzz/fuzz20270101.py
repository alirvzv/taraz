#!/usr/bin/env python3
# غلام: فازینگ نمونه‌ای روزانهٔ ۲۰۲۷-۰۱-۰۱ — خانوادهٔ تازهٔ حلقه (آمار)
# در برابر SciPy: pdf/cdf/icdf توزیع‌ها با پارامتر تصادفی بذردار.
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, ".")
import mr  # noqa: E402

rng = np.random.default_rng(20270101)
cases = []  # (taraz_expr, scipy_value, label)
for _ in range(40):
    mu, sd = rng.normal(0, 3), rng.uniform(0.3, 3)
    x = rng.normal(mu, sd)
    cases.append((f"normpdf({x:.12g},{mu:.12g},{sd:.12g})", stats.norm.pdf(x, mu, sd), "normpdf"))
    cases.append((f"normcdf({x:.12g},{mu:.12g},{sd:.12g})", stats.norm.cdf(x, mu, sd), "normcdf"))
    p = rng.uniform(0.01, 0.99)
    cases.append((f"norminv({p:.12g},{mu:.12g},{sd:.12g})", stats.norm.ppf(p, mu, sd), "norminv"))
for _ in range(30):
    df = rng.uniform(1.5, 40)
    x = rng.normal(0, 2)
    cases.append((f"tpdf({x:.12g},{df:.12g})", stats.t.pdf(x, df), "tpdf"))
    cases.append((f"tcdf({x:.12g},{df:.12g})", stats.t.cdf(x, df), "tcdf"))
    p = rng.uniform(0.01, 0.99)
    cases.append((f"tinv({p:.12g},{df:.12g})", stats.t.ppf(p, df), "tinv"))
for _ in range(30):
    df = rng.uniform(1, 30)
    x = rng.uniform(0.01, 40)
    cases.append((f"chi2pdf({x:.12g},{df:.12g})", stats.chi2.pdf(x, df), "chi2pdf"))
    cases.append((f"chi2cdf({x:.12g},{df:.12g})", stats.chi2.cdf(x, df), "chi2cdf"))
for _ in range(30):
    a, b = rng.uniform(0.5, 8, 2)
    x = rng.uniform(0.01, 0.99)
    cases.append((f"betapdf({x:.12g},{a:.12g},{b:.12g})", stats.beta.pdf(x, a, b), "betapdf"))
    cases.append((f"betacdf({x:.12g},{a:.12g},{b:.12g})", stats.beta.cdf(x, a, b), "betacdf"))
    lam = rng.uniform(0.2, 20)
    k = int(rng.integers(0, 40))
    cases.append((f"poisspdf({k},{lam:.12g})", stats.poisson.pmf(k, lam), "poisspdf"))
    cases.append((f"poisscdf({k},{lam:.12g})", stats.poisson.cdf(k, lam), "poisscdf"))
    n, pp = int(rng.integers(1, 60)), rng.uniform(0.05, 0.95)
    kk = int(rng.integers(0, n + 1))
    cases.append((f"binopdf({kk},{n},{pp:.12g})", stats.binom.pmf(kk, n, pp), "binopdf"))
    cases.append((f"binocdf({kk},{n},{pp:.12g})", stats.binom.cdf(kk, n, pp), "binocdf"))
for _ in range(20):
    mu = rng.uniform(0.2, 5)
    x = rng.uniform(0.01, 15)
    cases.append((f"exppdf({x:.12g},{mu:.12g})", stats.expon.pdf(x, scale=mu), "exppdf"))
    cases.append((f"expcdf({x:.12g},{mu:.12g})", stats.expon.cdf(x, scale=mu), "expcdf"))
    k, th = rng.uniform(0.5, 6), rng.uniform(0.5, 4)
    cases.append((f"gampdf({x:.12g},{k:.12g},{th:.12g})", stats.gamma.pdf(x, k, scale=th), "gampdf"))
    cases.append((f"gamcdf({x:.12g},{k:.12g},{th:.12g})", stats.gamma.cdf(x, k, scale=th), "gamcdf"))

src = "\n".join(f"__v({i+1}) = {expr};" for i, (expr, _, _) in enumerate(cases))
interp = mr.run_source(src, lambda s: None)
vals = np.asarray(interp.env["__v"], dtype=float).ravel()
bad = []
for (expr, expected, label), got in zip(cases, vals):
    tol = 1e-9 + 1e-7 * abs(expected)
    if not np.isfinite(got) or abs(got - expected) > tol:
        bad.append((label, expr, expected, float(got)))
print(f"cases {len(cases)} mismatches {len(bad)}")
for row in bad[:20]:
    print(row)
