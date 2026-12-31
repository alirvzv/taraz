#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 242 guard: hypothesis-test family.

Witness: fuzz242_hypothesis.py -- 5,537 seeded cases
(seeds 242242/2718/42) vs SciPy + documented MathWorks
contract, 1,612 mismatches, all in mr.py (all 13 names
exist in core; ext_fuzz242.py registers nothing and
catalogues D1-D8).  TestHypothesisGreen pins exact
behaviour; TestCoreDefects242 encodes the documented
behaviour per defect class (red until mr.py is patched):
 1. chi2gof CDF/Ctrs/Frequency/EMin/NParams, pooling,
    Expected as given, Edges-only fitted-normal E.
 2. anova1 displayopt + cellstr group.
 3. lillietest 'Distr' name, 'ev', 'MCTol'.
 4. kstest/kstest2 NaN ignored; kstest 'CDF' cell.
 5. vartest2 'Ratio'.
 6. kstest2 documented asymptotic p.
 7. ranksum/signrank documented default method.
 8. one-sided approximate continuity correction.
"""
import unittest

import numpy as np
from scipy import stats

import mr


def val(src, var="x"):
    return np.asarray(mr.run_source(src).env[var],
                      dtype=float)


class TestHypothesisGreen(unittest.TestCase):
    def test_ttest_family(self):
        r = stats.ttest_1samp([1, 2, 3, 4, 5], 2)
        np.testing.assert_allclose(
            val("[h,p,ci,st]=ttest([1 2 3 4 5],2);"
                "x=[h p st.tstat st.df st.sd];"),
            [[float(r.pvalue <= 0.05), r.pvalue, r.statistic,
              4, np.std([1, 2, 3, 4, 5], ddof=1)]],
            atol=1e-10)
        r = stats.ttest_ind([1, 2, 3, 4, 10], [2, 3, 4],
                            equal_var=False)
        np.testing.assert_allclose(
            val("[h,p,ci,st]=ttest2([1 2 3 4 10],[2 3 4],"
                "'Vartype','unequal');"
                "x=[p st.tstat st.df];"),
            [[r.pvalue, r.statistic, r.df]], atol=1e-10)
        np.testing.assert_allclose(
            val("[h,p,ci,z]=ztest([1 2 3 4 5],3,1.5);"
                "x=[h p z];"), [[0, 1, 0]], atol=1e-12)
        np.testing.assert_allclose(
            val("[h,p,ci,st]=vartest([1 2 3 4 5],2);"
                "x=[p st.chisqstat st.df];"),
            [[min(1, 2 * min(stats.chi2.cdf(5, 4),
                             stats.chi2.sf(5, 4))), 5, 4]],
            atol=1e-10)
        np.testing.assert_allclose(
            val("[h,p,ci,st]=vartest2([1 2 3 4],[1 3 5 7]);"
                "x=[st.fstat st.df1 st.df2];"),
            [[0.25, 3, 3]], atol=1e-12)

    def test_ks_rank_anova_jb_lillie(self):
        r = stats.kstest([0.1, 0.4, 0.9, 1.5], "norm")
        np.testing.assert_allclose(
            val("[h,p,ks,cv]=kstest([0.1 0.4 0.9 1.5]);"
                "x=[p ks];"), [[r.pvalue, r.statistic]],
            atol=1e-10)
        np.testing.assert_allclose(
            val("[p,h,st]=ranksum([1 2 2 3],[2 3 4 5]);"
                "x=[p st.ranksum];"), [[0.2, 12.5]],
            atol=1e-12)
        np.testing.assert_allclose(
            val("[p,h,st]=signrank([1 2 2 -3 0 4]);"
                "x=[p st.signedrank];"), [[0.4375, 11]],
            atol=1e-12)
        r = stats.f_oneway([1, 4, 7], [2, 5, 8], [3, 6, 9])
        np.testing.assert_allclose(
            val("[p,tbl,st]=anova1([1 2 3;4 5 6;7 8 9]);"
                "x=[p st.means st.df st.s];"),
            [[r.pvalue, 4, 5, 6, 6, 3]], atol=1e-10)
        r = stats.jarque_bera([1, 2, 3, 4, 5, 6, 7, 8])
        np.testing.assert_allclose(
            val("[h,p,jb,cv]=jbtest([1 2 3 4 5 6 7 8]);"
                "x=[jb cv];"), [[r.statistic, 5.991464547107979]],
            atol=1e-9)
        np.testing.assert_allclose(
            val("[h,p,ks,cv]=lillietest([1 2 3 4 5 6 7 8]);"
                "x=ks;"), [[0.10485431]], atol=1e-7)


class TestCoreDefects242(unittest.TestCase):
    def test_d1_chi2gof(self):
        np.testing.assert_allclose(
            val("[h,p,st]=chi2gof([1 2 3 4 5 6 7 8 9 10],"
                "'Edges',[-inf 5 inf],'Expected',[10 10]);"
                "x=[st.chi2stat st.E];"),
            [[5, 10, 10]], atol=1e-10)
        mu, sd = 5.5, np.std(np.arange(1, 11), ddof=1)
        e = 10 * stats.norm.cdf(5, mu, sd)
        np.testing.assert_allclose(
            val("[h,p,st]=chi2gof([1 2 3 4 5 6 7 8 9 10],"
                # Gholam step1439: EMin=0 keeps both bins; default EMin=5 pools the E~4.34 tail (documented, step1434)
                "'Edges',[-inf 5 inf],'EMin',0);x=st.E;"),
            [[e, 10 - e]], atol=1e-9)
        # documented options exist
        val("[h,p,st]=chi2gof([1 2 3 4 5 6 7 8],'CDF',"
            "@(z)normcdf(z),'NParams',0,'NBins',4);"
            "x=st.df;")
        val("[h,p,st]=chi2gof([1 2 3],'Ctrs',[1 2 3],"
            "'Frequency',[5 5 5],'Expected',[5 5 5],"
            "'EMin',0);x=st.df;")
        # pooling: n=30, NBins=8, E=3.75 -> 6 bins, df=3
        rng = np.random.default_rng(3)
        x = rng.normal(size=30)
        src = ("[h,p,st]=chi2gof([" +
               " ".join(repr(v) for v in x) +
               "],'NBins',8);x=[st.df length(st.O)];")
        np.testing.assert_allclose(val(src), [[3, 6]])

    def test_d2_anova1_forms(self):
        np.testing.assert_allclose(
            val("[p,tbl,st]=anova1([1 2 3 4 5 6],"
                "[1 1 1 2 2 2],'off');x=st.means;"),
            [[2, 5]], atol=1e-12)
        np.testing.assert_allclose(
            val("p=anova1([1 2;3 4;5 6],[],'off');x=p;"),
            [[stats.f_oneway([1, 3, 5], [2, 4, 6]).pvalue]],
            atol=1e-10)
        np.testing.assert_allclose(
            val("[p,tbl,st]=anova1([1 2 3 4],"
                "{'a','a','b','b'});x=st.means;"),
            [[1.5, 3.5]], atol=1e-12)

    def test_d3_lillietest(self):
        val("[h,p,ks,cv]=lillietest([1 2 3 4 5 6 7 8],"
            "'Distr','exp');x=ks;")
        np.testing.assert_allclose(
            val("[h,p,ks,cv]=lillietest("
                "[1 2 3 4 5 6 7 8 20],'Distr','ev');x=ks;"),
            [[0.1442562316878485]], atol=2e-3)
        val("[h,p]=lillietest([1 2 3 4 5 6 7 8],"
            "'MCTol',0.001);x=p;")

    def test_d4_kstest_nan_cell(self):
        r = stats.kstest([0.1, 0.5], "norm")
        np.testing.assert_allclose(
            val("[h,p,ks]=kstest([0.1 NaN 0.5]);x=[p ks];"),
            [[r.pvalue, r.statistic]], atol=1e-10)
        val("[h,p,ks]=kstest2([1 NaN 3],[4 5 6]);x=ks;")
        r = stats.kstest([0.1, 0.5, 0.9], "norm")
        np.testing.assert_allclose(
            val("[h,p,ks,cv]=kstest([0.1 0.5 0.9],'CDF',"
                "{@normcdf,0,1});x=[p ks];"),
            [[r.pvalue, r.statistic]], atol=1e-10)

    def test_d5_vartest2_ratio(self):
        np.testing.assert_allclose(
            val("[h,p,ci,st]=vartest2([1 2 3 4],[1 3 5 7],"
                "'Ratio',2);x=[p st.fstat];"),
            [[0.12147333690882482, 0.125]], atol=1e-10)

    def test_d6_kstest2_asymptotic(self):
        np.testing.assert_allclose(
            val("[h,p,ks]=kstest2([1 2 3],[4 5 6]);"
                "x=[p ks];"),
            [[0.03262165165202117, 1]], atol=1e-9)

    def test_d7_default_method(self):
        r = mr.run_source(
            "[p,h,st]=ranksum(1:10,2:11);x=st.method;")
        self.assertEqual(r.env["x"], "approximate")
        r = mr.run_source("[p,h,st]=signrank(1:20);"
                          "x=st.method;")
        self.assertEqual(r.env["x"], "approximate")

    def test_d8_onesided_correction(self):
        np.testing.assert_allclose(
            val("[p,h,st]=signrank([-0.79 -0.19 0.95],"
                "'Tail','right','method','approximate');x=p;"),
            [[0.6053659869328594]], atol=1e-9)
        np.testing.assert_allclose(
            val("[p,h,st]=ranksum([1 2 3],[4 5 6 7],"
                "'Tail','right','method','approximate');x=p;"),
            [[0.9892218666199918]], atol=1e-9)


if __name__ == "__main__":
    unittest.main()
