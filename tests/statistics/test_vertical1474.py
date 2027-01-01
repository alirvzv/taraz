#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1474 guard: generic pdf/cdf/icdf/random for the three
noncentral families (NoncentralChiSquare, NoncentralF,
NoncentralT).

Oracles independent of the implementation path (which wraps
scipy ncx2/ncf/nct): the Poisson-mixture series for ncx2 written
out here from chi-square densities, delta=0 reductions to the
central chi2/F/t families already in the tree, the identity
T^2 ~ NoncentralF(1,nu,delta^2) for T ~ NoncentralT(nu,delta)
checked through cdf values from two different generic calls,
icdf/cdf round trips, and Monte Carlo moments for random
against the analytic ncfstat/nctstat/ncx2stat formulas.
"""
import math
import unittest

import numpy as np
from scipy import stats

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


class Test1474(unittest.TestCase):
    def close(self, src, expected, atol=1e-10):
        got = run(src).ravel()
        exp = np.asarray(expected, dtype=float).ravel()
        self.assertTrue(np.allclose(got, exp, atol=atol,
                                    equal_nan=True),
                        f"{src}: got {got.tolist()} "
                        f"want {exp.tolist()}")

    def test_ncx2_poisson_mixture(self):
        # ncx2(nu,delta) = sum_k Poisson(delta/2) chi2(nu+2k)
        nu, delta = 3.0, 2.0
        xs = [0.5, 1.0, 4.0, 9.0]
        pdfs, cdfs = [], []
        for x in xs:
            p = c = 0.0
            for k in range(60):
                w = stats.poisson.pmf(k, delta / 2)
                p += w * stats.chi2.pdf(x, nu + 2 * k)
                c += w * stats.chi2.cdf(x, nu + 2 * k)
            pdfs.append(p)
            cdfs.append(c)
        self.close("y=pdf('NoncentralChiSquare',[0.5 1 4 9],3,2)",
                   pdfs, atol=1e-12)
        self.close("y=cdf('ncx2',[0.5 1 4 9],3,2)", cdfs,
                   atol=1e-12)
        self.close("y=cdf('Noncentral Chi-square',"
                   "[0.5 1 4 9],3,2,'upper')",
                   [1 - c for c in cdfs], atol=1e-12)

    def test_delta_zero_reductions(self):
        self.close("y=[pdf('NoncentralChiSquare',2,5,0) "
                   "pdf('ChiSquare',2,5)]",
                   [stats.chi2.pdf(2, 5)] * 2, atol=1e-12)
        self.close("y=[pdf('NoncentralF',1.5,3,10,0) "
                   "pdf('F',1.5,3,10)]",
                   [stats.f.pdf(1.5, 3, 10)] * 2, atol=1e-12)
        self.close("y=[cdf('NoncentralT',0.7,10,0) "
                   "cdf('T',0.7,10)]",
                   [stats.t.cdf(0.7, 10)] * 2, atol=1e-12)

    def test_nct_squared_is_ncf(self):
        # P(|T| <= a) = P(T^2 <= a^2), T~nct(nu,delta),
        # T^2 ~ ncf(1,nu,delta^2): two generic calls must agree
        for a, nu, delta in [(1.0, 10, 2.0), (2.5, 5, -1.0),
                             (0.3, 20, 0.5)]:
            got = run(
                f"y=[cdf('NoncentralT',{a},{nu},{delta})"
                f"-cdf('NoncentralT',{-a},{nu},{delta}) "
                f"cdf('ncf',{a*a},1,{nu},{delta*delta})]").ravel()
            self.assertAlmostEqual(got[0], got[1], places=10)

    def test_icdf_round_trip_and_edges(self):
        for name, params in [("NoncentralChiSquare", "3,2"),
                             ("NoncentralF", "3,10,2"),
                             ("NoncentralT", "10,2")]:
            got = run(f"y=cdf('{name}',"
                      f"icdf('{name}',[0.1 0.5 0.9],{params}),"
                      f"{params})").ravel()
            self.assertTrue(np.allclose(got, [0.1, 0.5, 0.9],
                                        atol=1e-9), (name, got))
        self.close("y=icdf('ncf',[0 1],3,10,2)", [0, np.inf])
        self.close("y=icdf('nct',[0 1],10,2)", [-np.inf, np.inf])
        self.close("y=icdf('ncx2',[-0.1 1.1],3,2)",
                   [np.nan, np.nan])

    def test_invalid_params_nan_and_broadcast(self):
        self.close("y=pdf('ncf',1,-3,10,2)", [np.nan])
        self.close("y=pdf('ncf',1,3,10,-2)", [np.nan])
        self.close("y=pdf('nct',1,-10,2)", [np.nan])
        self.close("y=pdf('ncx2',1,3,-2)", [np.nan])
        # nct delta may be negative; symmetry pdf(x;delta) =
        # pdf(-x;-delta)
        got = run("y=[pdf('nct',1,10,-2) pdf('nct',-1,10,2)]")
        self.assertAlmostEqual(got.ravel()[0], got.ravel()[1],
                               places=12)
        # broadcasting x against parameters, one invalid cell
        got = run("y=pdf('nct',[0 1],10,[2 -2])").ravel()
        exp = [stats.nct.pdf(0, 10, 2), stats.nct.pdf(1, 10, -2)]
        self.assertTrue(np.allclose(got, exp, atol=1e-12), got)

    def test_wrong_arity_and_random_errors(self):
        for src in ["y=pdf('NoncentralF',1,3,10)",
                    "y=pdf('NoncentralT',1,10,2,3)",
                    "y=cdf('ncx2',1,3)",
                    "rng(1); y=random('ncf',3,10,-2,2,2)",
                    "rng(1); y=random('nct',-10,2,2,2)"]:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)

    def test_random_moments_and_shapes(self):
        # analytic moments: ncx2 mean nu+delta, var 2(nu+2delta);
        # nct mean delta*sqrt(nu/2)*Gamma((nu-1)/2)/Gamma(nu/2)
        got = run("rng(7); x=random('NoncentralChiSquare',3,2,"
                  "20000,1); y=[mean(x) var(x)]").ravel()
        self.assertTrue(np.allclose(got, [5.0, 14.0], atol=0.35),
                        got)
        mu = 2.0 * math.sqrt(5.0) * math.gamma(4.5) \
            / math.gamma(5.0)
        got = run("rng(7); x=random('nct',10,2,20000,1); "
                  "y=mean(x)").ravel()
        self.assertAlmostEqual(got[0], mu, delta=0.05)
        got = run("rng(7); x=random('ncf',3,10,2,20000,1); "
                  "y=mean(x)").ravel()
        # ncf mean nu2*(nu1+delta)/(nu1*(nu2-2))
        self.assertAlmostEqual(got[0], 10 * 5 / (3 * 8),
                               delta=0.08)
        self.assertEqual(run("rng(1); y=random('nct',10,2,2,3)")
                         .shape, (2, 3))
        self.assertEqual(run("rng(1); y=random('nct',10,2,[2 3])")
                         .shape, (2, 3))
        self.assertEqual(run("rng(1); y=random('nct',10,2)")
                         .shape, (1, 1))


if __name__ == "__main__":
    unittest.main()
