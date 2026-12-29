#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + witness: process capability with
non-normal data (step 881).

CUSUM/EWMA (step 312) and the OC curve /
acceptance sampling (acceptsamp.m) already
have witnesses; non-normal capability did
not.  This file mirrors the step-877 Nelson
layout (bootstrap, headline pins) but is
self-contained per the step-881 brief: the
Taraz .m-style workflow is embedded below
and run through mr.run_source, and every
printed number is recomputed independently
in Python from the textbook formulas
(Montgomery, Introduction to Statistical
Quality Control, ch. 8: percentile/Clements
method, log transformation, Box-Cox) with
scipy.stats lognorm / weibull_min / norm.

Workflow: (A) population sweep -- lognormal
sigma in {0.2,...,1.0} and Weibull k in
{1.2,1.8,2.5,3.5}, spec limits at
{0.45,0.6,0.75} x median and
{1.4,1.8,2.2,2.6} x median; per scenario
23 quantities: mean, sd, P0.135/P50/P99.865,
normal-theory Cp/Cpu/Cpl/Cpk, true ppm
below/above/total, normal-predicted ppm,
percentile Pp/Ppku/Ppkl/Ppk, Z-bench and
equivalent Cpk from true ppm, log-method
mu/sigma/Cpk/predicted ppm.
(B) sample workflow -- deterministic
n = 250 quantile sample from LN(0, 0.6),
LSL = 0.35, USL = 3.2: sample moments,
empirical ppm, normal vs percentile vs log
capability, and a Box-Cox lambda grid
(-1:0.05:1, profile log-likelihood each,
best lambda cross-checked against
scipy.stats.boxcox).

Headline pins from the verified run:
PASS 2551/2551; sample normal-theory
Cpk = 0.363253 against percentile
Ppk = 0.517588 and log Cpk = 0.583567;
normal-predicted ppm 142801 against
log-predicted 66207 and empirical 68000;
best Box-Cox lambda = 0 (the log), matching
scipy.stats.boxcox MLE lambda = 0.000000.
"""
import math
import os
import sys
import unittest

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from mr import run_source  # noqa: E402

TARAZ_SRC = r"""
% Non-normal process capability (Montgomery ch.8):
% percentile (Clements), log and Box-Cox methods
% against the normal-theory indices and true ppm.
gammaE = 0.5772156649015329;
sigmas = [0.2 0.4 0.6 0.8 1.0];
ks = [1.2 1.8 2.5 3.5];
lslf = [0.45 0.6 0.75];
uslf = [1.4 1.8 2.2 2.6];
ps = [0.00135 0.5 0.99865];
for d = 1:9
  if d <= 5
    s = sigmas(d); k = 0;
    med = 1;
    mu = exp(s^2/2);
    sd = sqrt((exp(s^2)-1)*exp(s^2));
    muy = 0; sdy = s;
  else
    k = ks(d-5); s = 0;
    med = (log(2))^(1/k);
    mu = gamma(1+1/k);
    sd = sqrt(gamma(1+2/k)-mu^2);
    muy = -gammaE/k; sdy = pi/(k*sqrt(6));
  end
  q = zeros(1,3);
  for j = 1:3
    if d <= 5
      q(j) = exp(s*norminv(ps(j)));
    else
      q(j) = (-log(1-ps(j)))^(1/k);
    end
  end
  for a = 1:3
    for b = 1:4
      LSL = lslf(a)*med; USL = uslf(b)*med;
      if d <= 5
        pb = normcdf(log(LSL)/s);
        pa = 1-normcdf(log(USL)/s);
      else
        pb = 1-exp(-LSL^k);
        pa = exp(-USL^k);
      end
      cp = (USL-LSL)/(6*sd);
      cpu = (USL-mu)/(3*sd);
      cpl = (mu-LSL)/(3*sd);
      cpk = min(cpu,cpl);
      ppmt = (pb+pa)*1e6;
      ppmp = (normcdf((LSL-mu)/sd) ...
              +1-normcdf((USL-mu)/sd))*1e6;
      pp = (USL-LSL)/(q(3)-q(1));
      ppku = (USL-q(2))/(q(3)-q(2));
      ppkl = (q(2)-LSL)/(q(2)-q(1));
      ppk = min(ppku,ppkl);
      zb = norminv(1-ppmt/1e6);
      cpkeq = zb/3;
      cpkl = min((log(USL)-muy)/(3*sdy), ...
                 (muy-log(LSL))/(3*sdy));
      ppml = (normcdf((log(LSL)-muy)/sdy) ...
              +1-normcdf((log(USL)-muy)/sdy))*1e6;
      vals = [mu sd q(1) q(2) q(3) cp cpu cpl cpk ...
              pb*1e6 pa*1e6 ppmt ppmp pp ppku ppkl ...
              ppk zb cpkeq muy sdy cpkl ppml];
      for j = 1:23
        fprintf('%.10g\n', vals(j));
      end
    end
  end
end
% --- sample workflow: n=250 quantile sample LN(0,0.6)
n = 250; LSL = 0.35; USL = 3.2;
x = zeros(1,n);
for i = 1:n
  x(i) = exp(0.6*norminv((i-0.5)/n));
end
xs = sort(x);
mx = mean(x); sx = std(x);
m2 = sum((x-mx).^2)/n;
m3 = sum((x-mx).^3)/n;
sk = m3/m2^1.5;
nb = 0; na = 0;
for i = 1:n
  if x(i) < LSL, nb = nb+1; end
  if x(i) > USL, na = na+1; end
end
q = zeros(1,3);
for j = 1:3
  r = ps(j)*(n-1)+1;
  lo = floor(r); fr = r-lo;
  q(j) = xs(lo)+fr*(xs(lo+1)-xs(lo));
end
y = log(x); my = mean(y); sy = std(y);
slx = sum(y);
bestll = -1e300; bestlam = 0;
lls = zeros(1,41);
for j = 1:41
  lam = -1+0.05*(j-1);
  if lam == 0
    t = y;
  else
    t = (x.^lam-1)/lam;
  end
  mt = mean(t);
  vt = sum((t-mt).^2)/n;
  ll = -(n/2)*log(vt)+(lam-1)*slx;
  lls(j) = ll;
  if ll > bestll, bestll = ll; bestlam = lam; end
end
if bestlam == 0
  t = y; lt = log(LSL); ut = log(USL);
else
  t = (x.^bestlam-1)/bestlam;
  lt = (LSL^bestlam-1)/bestlam;
  ut = (USL^bestlam-1)/bestlam;
end
mt = mean(t); st = std(t);
vals = [mx sx xs(125) sk xs(1) xs(n) nb*1e6/n na*1e6/n ...
        (USL-LSL)/(6*sx) min((USL-mx)/(3*sx),(mx-LSL)/(3*sx)) ...
        (normcdf((LSL-mx)/sx)+1-normcdf((USL-mx)/sx))*1e6 ...
        q(1) q(2) q(3) (USL-LSL)/(q(3)-q(1)) ...
        min((USL-q(2))/(q(3)-q(2)),(q(2)-LSL)/(q(2)-q(1))) ...
        my sy min((log(USL)-my)/(3*sy),(my-log(LSL))/(3*sy)) ...
        (normcdf((log(LSL)-my)/sy)+1-normcdf((log(USL)-my)/sy))*1e6 ...
        bestlam bestll mt st ...
        min((ut-mt)/(3*st),(mt-lt)/(3*st)) ...
        (normcdf((lt-mt)/st)+1-normcdf((ut-mt)/st))*1e6];
for j = 1:26
  fprintf('%.10g\n', vals(j));
end
for j = 1:41
  fprintf('%.10g\n', lls(j));
end
"""


def reference():
    """Independent recomputation (scipy)."""
    out = []
    sigmas = [0.2, 0.4, 0.6, 0.8, 1.0]
    ks = [1.2, 1.8, 2.5, 3.5]
    dists = [(stats.lognorm(s), 0.0, s) for s in sigmas]
    dists += [(stats.weibull_min(k),
               -np.euler_gamma / k,
               math.pi / (k * math.sqrt(6))) for k in ks]
    for dist, muy, sdy in dists:
        mu, sd = dist.mean(), dist.std()
        q = dist.ppf([0.00135, 0.5, 0.99865])
        med = q[1]
        for lf in (0.45, 0.6, 0.75):
            for uf in (1.4, 1.8, 2.2, 2.6):
                LSL, USL = lf * med, uf * med
                pb, pa = dist.cdf(LSL), dist.sf(USL)
                cpu = (USL - mu) / (3 * sd)
                cpl = (mu - LSL) / (3 * sd)
                ppmt = (pb + pa) * 1e6
                ppmp = (stats.norm.cdf((LSL - mu) / sd)
                        + stats.norm.sf((USL - mu) / sd)) * 1e6
                ppku = (USL - q[1]) / (q[2] - q[1])
                ppkl = (q[1] - LSL) / (q[1] - q[0])
                zb = stats.norm.ppf(1 - ppmt / 1e6)
                cpkl = min((math.log(USL) - muy) / (3 * sdy),
                           (muy - math.log(LSL)) / (3 * sdy))
                ppml = (stats.norm.cdf((math.log(LSL) - muy) / sdy)
                        + stats.norm.sf((math.log(USL) - muy) / sdy)) * 1e6
                out += [mu, sd, q[0], q[1], q[2],
                        (USL - LSL) / (6 * sd), cpu, cpl,
                        min(cpu, cpl), pb * 1e6, pa * 1e6,
                        ppmt, ppmp, (USL - LSL) / (q[2] - q[0]),
                        ppku, ppkl, min(ppku, ppkl), zb, zb / 3,
                        muy, sdy, cpkl, ppml]
    # sample workflow
    n, LSL, USL = 250, 0.35, 3.2
    x = np.exp(0.6 * stats.norm.ppf((np.arange(1, n + 1) - 0.5) / n))
    xs = np.sort(x)
    mx, sx = x.mean(), x.std(ddof=1)
    m2 = ((x - mx) ** 2).mean()
    sk = ((x - mx) ** 3).mean() / m2 ** 1.5
    q = np.quantile(x, [0.00135, 0.5, 0.99865], method="linear")
    y = np.log(x)
    my, sy = y.mean(), y.std(ddof=1)
    lls, best = [], (-np.inf, None)
    for j in range(41):
        lam = -1 + 0.05 * j
        t = y if lam == 0 else (x ** lam - 1) / lam
        ll = -(n / 2) * math.log(t.var()) + (lam - 1) * y.sum()
        lls.append(ll)
        if ll > best[0]:
            best = (ll, lam)
    bestll, bestlam = best
    if bestlam == 0:
        t, lt, ut = y, math.log(LSL), math.log(USL)
    else:
        t = (x ** bestlam - 1) / bestlam
        lt = (LSL ** bestlam - 1) / bestlam
        ut = (USL ** bestlam - 1) / bestlam
    mt, st = t.mean(), t.std(ddof=1)
    out += [mx, sx, xs[124], sk, xs[0], xs[-1],
            (x < LSL).mean() * 1e6, (x > USL).mean() * 1e6,
            (USL - LSL) / (6 * sx),
            min((USL - mx) / (3 * sx), (mx - LSL) / (3 * sx)),
            (stats.norm.cdf((LSL - mx) / sx)
             + stats.norm.sf((USL - mx) / sx)) * 1e6,
            q[0], q[1], q[2], (USL - LSL) / (q[2] - q[0]),
            min((USL - q[1]) / (q[2] - q[1]),
                (q[1] - LSL) / (q[1] - q[0])),
            my, sy,
            min((math.log(USL) - my) / (3 * sy),
                (my - math.log(LSL)) / (3 * sy)),
            (stats.norm.cdf((math.log(LSL) - my) / sy)
             + stats.norm.sf((math.log(USL) - my) / sy)) * 1e6,
            bestlam, bestll, mt, st,
            min((ut - mt) / (3 * st), (mt - lt) / (3 * st)),
            (stats.norm.cdf((lt - mt) / st)
             + stats.norm.sf((ut - mt) / st)) * 1e6]
    out += lls
    # cross-check: scipy's own Box-Cox MLE lambda
    _, lam_scipy = stats.boxcox(x)
    return out, bestlam, lam_scipy


class TestNoncap881(unittest.TestCase):
    def test_witness_passes(self):
        printed = [float(v) for v in
                   run_source(TARAZ_SRC).output]
        ref, bestlam, lam_scipy = reference()
        self.assertEqual(len(printed), len(ref))
        ok = 0
        for got, want in zip(printed, ref):
            if math.isclose(got, want, rel_tol=1e-6,
                            abs_tol=1e-9):
                ok += 1
            else:
                self.fail(f"mismatch got={got} want={want}")
        print(f"PASS {ok}/{len(ref)} bestlam={bestlam} "
              f"scipy_boxcox_lam={lam_scipy:.6f}")
        self.assertEqual(ok, len(ref))
        self.assertEqual(len(ref), 2551)
        s = printed[9 * 12 * 23:]
        self.assertAlmostEqual(s[9], 0.363253, places=6)
        self.assertAlmostEqual(s[15], 0.517588, places=6)
        self.assertAlmostEqual(s[18], 0.583567, places=6)
        self.assertAlmostEqual(s[20], 0.0, places=9)
        # grid optimum within one grid step of scipy MLE
        self.assertLessEqual(abs(bestlam - lam_scipy), 0.05)


if __name__ == "__main__":
    unittest.main()
