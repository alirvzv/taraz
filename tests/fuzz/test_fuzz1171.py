#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1171 guard: advanced statistical distributions (Lane 2).

Family history: distributions fuzzed at steps 274/342 (named pdf/cdf/inv,
stat/like, rice/nakagami/logistic/tlocationscale added then), descriptive
statistics at 1036.  This pass fuzzes the object surface added since and
never asserted: makedist for every documented distribution, distribution
object methods, fitdist names and options, generic Triangular/
Loglogistic/Stable, multivariate t/Wishart/corr-cov forms, the
two-argument mvncdf, gmdistribution methods, distribution plot names,
and Truncation/InputData properties.

Witness: fuzz/fuzz1171.py (seed 11711171) -- 1,710 cases, 8,210 compared
elements, 2,508 mismatches in 13 defect classes D01-D13; everything else
0 mismatches, including generic pdf/cdf/icdf/'upper' for 26 distributions
against SciPy, named upper-tail cdf, inverse boundaries, invalid-parameter
NaN, *stat mean/variance for 22 families, fitdist's eight supported names
against closed-form MLE, makedist Normal/tLocationScale fields and
defaults, copula pdf/stat, ksdensity cdf/icdf, ecdf and survivor forms,
mvnpdf/mvncdf, random size forms and reproducibility, and mle.
Oracle-proven: SciPy/closed-form values, Triangular values via
scipy.stats.triang, Loglogistic closed form.  Doc-assumed (no live
MATLAB): makedist/fitdist distribution lists and parameter names, object
method/property names, fitdist options, Stable forms (finite/in-range
only), mvtpdf/mvtrnd/wishrnd/iwishrnd/corr2cov/cov2corr, two-argument
mvncdf, gmdistribution methods, plot names.
Not asserted: error text, Stable exact values, Kernel/PiecewiseLinear
exact values, random values, paramci/negloglik exact values.

TestDistGreen1171 pins correct behaviour.
TestDistDefects1171 pins D01-D13 as expectedFailure:
  D01 makedist builds only Normal/tLocationScale; 28 documented
      distributions rejected (342).
  D02 object pdf/cdf/icdf/random rejected on makedist/fitdist objects (370).
  D03 mean/var/std/median/iqr/truncate/negloglik/paramci/prob on objects (140).
  D04 fitdist accepts only 8 of 29 documented names (252).
  D05 fitdist Censoring/Frequency/By options rejected (50).
  D06 Triangular parameter order swapped: (a,b=peak,c) gives NaN (310).
  D07 Loglogistic generic pdf/cdf/icdf/random unknown (310).
  D08 Stable generic pdf/cdf/icdf/random unknown (170).
  D09 mvtpdf/mvtrnd/wishrnd/iwishrnd/corr2cov/cov2corr missing (260).
  D10 two-argument mvncdf(X,Sigma) rejected (20).
  D11 gmdistribution pdf/cdf/random/posterior/cluster/mahal missing (144).
  D12 histfit/probplot/cdfplot/normplot/weibplot missing (20).
  D13 Truncation/InputData properties missing (120).
"""
import unittest

import numpy as np
from scipy import stats

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-8):
    return np.allclose(np.asarray(got, dtype=float), np.asarray(want, dtype=float),
                       rtol=tol, atol=tol, equal_nan=True)


class TestDistGreen1171(unittest.TestCase):
    def test_generic_pdf_cdf_icdf(self):
        xs = np.linspace(-2, 3, 6)
        self.assertTrue(close(val("y=pdf('Normal',[-2 -1 0 1 2 3],0.5,1.4);"),
                              stats.norm.pdf(xs, 0.5, 1.4)))
        self.assertTrue(close(val("y=cdf('Beta',[0.1 0.5 0.9],2,3);"),
                              stats.beta.cdf([0.1, 0.5, 0.9], 2, 3)))
        self.assertTrue(close(val("y=icdf('Gamma',[0.25 0.5 0.75],2,3);"),
                              stats.gamma.ppf([0.25, 0.5, 0.75], 2, scale=3), tol=1e-7))
        self.assertTrue(close(val("y=cdf('Normal',[0 1],0,1,'upper');"),
                              stats.norm.sf([0, 1])))

    def test_named_upper_and_boundaries(self):
        self.assertTrue(close(val("y=normcdf([0 1],0,1,'upper');"), stats.norm.sf([0, 1])))
        got = np.asarray(val("y=norminv([0 0.5 1],1,2);"), dtype=float).ravel()
        self.assertTrue(np.isinf(got[0]) and got[1] == 1.0 and np.isinf(got[2]))
        self.assertTrue(np.isnan(np.asarray(val("y=normpdf(0,0,-1);"), dtype=float).ravel()[0]))

    def test_stat_and_fitdist_supported(self):
        self.assertTrue(close(val("[m,v]=betastat(2,3); y=[m v];"), [0.4, 0.04]))
        data = np.array([1.2, 2.1, 2.8, 3.4, 4.0, 4.6, 5.3, 6.1])
        self.assertTrue(close(
            val("pd=fitdist([1.2 2.1 2.8 3.4 4 4.6 5.3 6.1]','Normal'); y=pd.ParameterValues;"),
            [data.mean(), data.std(ddof=0)]))
        self.assertTrue(close(val("pd=makedist('Normal'); y=[pd.mu pd.sigma];"), [0.0, 1.0]))

    def test_copula_ksdensity_ecdf_mvn(self):
        self.assertTrue(close(val("y=copulastat('Clayton',2);"), [0.5]))
        self.assertTrue(close(val("y=ksdensity([1 2 3 4 5],3,'Function','cdf');"), [0.5], tol=1e-6))
        self.assertTrue(close(val("[f,x]=ecdf([3 1 2]); y=f;"), [[0], [1 / 3], [2 / 3], [1.0]]))
        self.assertTrue(close(val("y=mvncdf([0 0],[0 0],[1 0;0 1]);"), [0.25], tol=1e-7))


class TestDistDefects1171(unittest.TestCase):
    @unittest.expectedFailure
    def test_d01_makedist_distributions(self):
        self.assertTrue(close(val("pd=makedist('Beta','a',2,'b',3); y=pd.ParameterValues;"),
                              [2.0, 3.0]))

    def test_d02_object_methods(self):  # closed step 1177
        self.assertTrue(close(
            val("pd=makedist('Normal','mu',0.5,'sigma',1.4); y=pdf(pd,[0 1]);"),
            stats.norm.pdf([0, 1], 0.5, 1.4)))

    @unittest.expectedFailure
    def test_d03_object_summary_methods(self):
        self.assertTrue(close(val("pd=makedist('Normal','mu',0.5,'sigma',1.4); y=mean(pd);"),
                              [0.5]))

    @unittest.expectedFailure
    def test_d04_fitdist_names(self):
        got = np.asarray(val("pd=fitdist([1.2 2.1 2.8 3.4 4 4.6 5.3 6.1]','Logistic');"
                             " y=pd.ParameterValues;"), dtype=float)
        self.assertTrue(got.size == 2 and np.all(np.isfinite(got)))

    @unittest.expectedFailure
    def test_d05_fitdist_options(self):
        got = np.asarray(val("pd=fitdist([1 2 3]','Normal','Frequency',[2 1 1]');"
                             " y=pd.ParameterValues;"), dtype=float)
        self.assertTrue(close(got, [1.75, np.sqrt(0.6875)]))

    @unittest.expectedFailure
    def test_d06_triangular_order(self):
        dist = stats.triang(0.2, loc=0, scale=2)
        self.assertTrue(close(val("y=pdf('Triangular',[0.2 1 1.8],0,0.4,2);"),
                              dist.pdf([0.2, 1, 1.8])))

    @unittest.expectedFailure
    def test_d07_loglogistic(self):
        mu, sig, xs = 1.2, 2.0, np.array([0.5, 1.2, 3.0])
        want = (sig / mu) * (xs / mu) ** (sig - 1) / (1 + (xs / mu) ** sig) ** 2
        self.assertTrue(close(val("y=pdf('Loglogistic',[0.5 1.2 3],1.2,2);"), want))

    @unittest.expectedFailure
    def test_d08_stable(self):
        got = np.asarray(val("y=cdf('Stable',[-1 0 1],1.5,0,1,0);"), dtype=float)
        self.assertTrue(got.size == 3 and np.all((got >= 0) & (got <= 1)))

    @unittest.expectedFailure
    def test_d09_multivariate_names(self):
        self.assertTrue(close(val("y=corr2cov([1 2],[1 0.5;0.5 1]);"),
                              [[1.0, 1.0], [1.0, 4.0]]))

    @unittest.expectedFailure
    def test_d10_mvncdf_two_arg(self):
        self.assertTrue(close(val("y=mvncdf([0 0],eye(2));"), [0.25], tol=1e-7))

    @unittest.expectedFailure
    def test_d11_gmdistribution_methods(self):
        got = np.asarray(val("gm=fitgmdist([0.1;0.2;0.3;5;5.1;5.2],2); y=pdf(gm,[0 5]');"),
                         dtype=float)
        self.assertTrue(got.size == 2 and np.all(got > 0))

    @unittest.expectedFailure
    def test_d12_plot_names(self):
        self.assertTrue(close(val("y=exist('histfit');"), [5.0]))

    @unittest.expectedFailure
    def test_d13_properties(self):
        got = np.asarray(val("pd=fitdist([1.2 2.1 2.8 3.4]','Normal'); y=pd.InputData;"),
                         dtype=float)
        self.assertTrue(close(got.ravel(), [1.2, 2.1, 2.8, 3.4]))


if __name__ == "__main__":
    unittest.main()
