#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1178 guard: hypothesis tests, uncovered option/output surface (Lane 2).

Individual test functions date from old steps (310-614, kstest 154); no fuzz
pass had asserted Alpha/Tail/Dim forms, ci and stats fields, exact vs
approximate methods, ties/zeros, CDF-matrix forms, table contents,
group-vector/placeholder forms, or multcompare CType variants.  This pass
fuzzes ttest/ttest2/ztest, vartest/vartest2/vartestn, ranksum, signrank,
signtest, kstest/kstest2, lillietest, jbtest, chi2gof, anova1/anova2/anovan,
kruskalwallis, friedman, multcompare, runstest, fishertest, crosstab.

Witness: fuzz/fuzz1178.py (seed 11781178) -- 1,777 cases, 8,182 compared
elements, 136 mismatches in 10 defect classes; everything else 0 mismatches,
including ttest (1-sample/paired/Dim) and ttest2 equal/unequal with ci and
stats against SciPy, exact ranksum/signrank p-values (small-n default and
explicit 'method','exact' at larger n), approximate forms with ties,
signtest, kstest default/CDF-matrix/Tail, kstest2 under the MATLAB
Marsaglia-lambda Kolmogorov algorithm, lillietest statistic and
Distribution/MCTol forms, jbtest, chi2gof NBins/Edges/CDF-cell/Expected+
NParams, anova1/anova2/anovan numeric-group p-values and stats,
kruskalwallis and friedman with meanranks, multcompare
tukey-kramer/bonferroni/dunn-sidak/scheffe/lsd full c matrices, runstest,
fishertest p and sample odds ratio, crosstab.
Oracle-proven: SciPy/closed-form values above.  Doc-assumed (no live
MATLAB): stats-struct field names, [] placeholder and 'Display' forms,
anovan cell-group/options, multcompare on kruskalwallis/friedman stats,
'hsd' CType, vartestn 'robust' positional form and chisqstat/df fields,
kstest CDF-matrix out-of-range handling.
Not asserted: error text, display output, NaN-input semantics, lillietest
exact p.

TestHypGreen1178 pins correct behaviour.
TestHypDefects1178 pins the defect classes as expectedFailure:
  D03 ztest stats is a scalar, not a struct with zval (6).
  D04 vartestn Levene-type stats lack chisqstat/df (4) and the documented
      positional 'robust' form is rejected (6).
  D08 kstest/kstest2 stats scalar, no ksstat/ks2stat (12); kstest CDF
      matrix errors when x leaves the grid range (6).
  D09 lillietest stats scalar, no lstat/critval (6).
  D10 jbtest stats scalar, no jbstat/critval (6).
  D12 anova1 stats has no source field (6).
  D13 anovan rejects cell-array group and all name-value options
      (model/display/varnames) (30). (Closed step 1514; the pin
      below is a plain test now.)
  D14 kruskalwallis(x,[],'off') placeholder form rejected (6).
  D15 multcompare: 'hsd' CType rejected (6), 'Display' option rejected (6),
      stats from kruskalwallis (15) and friedman (15) rejected.
      (Closed step 1184; the pin below is a plain test now.)
  D16 runstest stats field is z, not documented zval (6).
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


class TestHypGreen1178(unittest.TestCase):
    def test_ttest_family(self):
        x = np.array([1.2, 2.1, 2.8, 3.4, 4.0, 4.6, 5.3, 6.1])
        r = stats.ttest_1samp(x, 3.0)
        self.assertTrue(close(val("[h,p,ci,st]=ttest([1.2 2.1 2.8 3.4 4 4.6 5.3 6.1],3);"
                                  " y=[h p st.tstat st.df st.sd];"),
                              [r.pvalue < 0.05, r.pvalue, r.statistic, 7, x.std(ddof=1)]))
        r2 = stats.ttest_ind(x, x + 1.0, equal_var=False, alternative="greater")
        self.assertTrue(close(val("[h,p]=ttest2([1.2 2.1 2.8 3.4 4 4.6 5.3 6.1],"
                                  "[2.2 3.1 3.8 4.4 5 5.6 6.3 7.1],'Vartype','unequal',"
                                  "'Tail','right'); y=[h p];"),
                              [r2.pvalue < 0.05, r2.pvalue], tol=1e-7))

    def test_rank_exact_and_sign(self):
        r = stats.mannwhitneyu([1, 2, 3, 4], [5, 6, 7, 9], method="exact")
        self.assertTrue(close(val("[p,h,st]=ranksum([1 2 3 4],[5 6 7 9]); y=[p h st.ranksum];"),
                              [r.pvalue, 1, 10]))
        r = stats.wilcoxon([1, -2, 3, 4, 5], method="exact")
        self.assertTrue(close(val("[p,h,st]=signrank([1 -2 3 4 5]); y=[p h st.signedrank];"),
                              [r.pvalue, 0, 13]))
        r = stats.binomtest(2, 3, 0.5)
        self.assertTrue(close(val("[p,h,st]=signtest([1 2 3 4],2); y=[p h st.sign st.n];"),
                              [r.pvalue, 0, 2, 3]))

    def test_ks_chi2gof_anova_multcompare(self):
        r = stats.kstest([-1, 0, 1, 2], "norm")
        self.assertTrue(close(val("[h,p,st]=kstest([-1 0 1 2]); y=[h p st];"),
                              [r.pvalue < 0.05, r.pvalue, r.statistic], tol=1e-7))
        self.assertTrue(close(val("[p,tbl,st]=anova1([1 2 3;4 5 6;7 8 9],[],'off');"
                                  " y=[p st.means st.df st.s];"),
                              [0.729, 4, 5, 6, 6, 3], tol=1e-9))
        self.assertTrue(close(val("[p,tbl,st]=kruskalwallis([1 2 3;4 5 6;7 8 9]);"
                                  " y=[p st.meanranks];"),
                              [stats.kruskal([1, 4, 7], [2, 5, 8], [3, 6, 9]).pvalue, 4, 5, 6],
                              tol=1e-7))
        c = val("[pp,tbl,st]=anova1([1 2 3;4 5 6;7 8 9],[],'off'); y=multcompare(st);")
        self.assertTrue(close(np.asarray(c, dtype=float)[:, 3], [-1, -2, -1]))

    def test_fisher_crosstab_runs(self):
        r = stats.fisher_exact([[3, 1], [1, 3]])
        self.assertTrue(close(val("[h,p,st]=fishertest([3 1;1 3]); y=[h p st.OddsRatio];"),
                              [0, r.pvalue, 9]))
        self.assertTrue(close(val("[h,p,st]=runstest([1 5 2 6 3 7]); y=[h st.nruns];"), [0, 6]))


class TestHypDefects1178(unittest.TestCase):
    @unittest.expectedFailure
    def test_d03_ztest_stats_struct(self):
        self.assertTrue(close(val("[h,p,ci,st]=ztest([1 2 3 4],0,1); y=st.zval;"), [5.0]))

    @unittest.expectedFailure
    def test_d04_vartestn_fields_and_robust(self):
        self.assertTrue(close(val("[p,st]=vartestn([1 2 3 4 5 6],[1 1 1 2 2 2],"
                                  "'TestType','LeveneAbsolute','Display','off');"
                                  " y=[st.chisqstat st.df];"), [0, 1]))
        self.assertTrue(close(val("[p,st]=vartestn([1 2 3 4 5 6],[1 1 1 2 2 2],'robust'); y=p;"),
                              [1.0]))

    @unittest.expectedFailure
    def test_d08_ks_stats_struct(self):
        self.assertTrue(close(val("[h,p,st]=kstest([-1 0 1 2]); y=st.ksstat;"), [0.3413], tol=1e-3))
        self.assertTrue(close(val("[h,p,st]=kstest2([1 2 3],[4 5 6]); y=st.ks2stat;"), [1.0]))

    @unittest.expectedFailure
    def test_d09_d10_lillie_jb_stats_struct(self):
        self.assertTrue(close(val("[h,p,st]=lillietest([1 2 3 4 5 6 7 8]); y=[st.lstat st.critval];"),
                              [0.1049, 0.285], tol=1e-2))
        self.assertTrue(close(val("[h,p,st]=jbtest([1 2 3 4 5 6 7 8 9 10]); y=[st.jbstat st.critval];"),
                              [0.6245, stats.chi2.ppf(0.95, 2)], tol=1e-3))

    @unittest.expectedFailure
    def test_d12_anova1_source(self):
        self.assertTrue(close(val("[p,tbl,st]=anova1([1 2 3;4 5 6;7 8 9],[],'off');"
                                  " y=strcmp(st.source,'anova1');"), [1.0]))

    def test_d13_anovan_options(self):  # closed step 1514
        # Gholam: cell group + options work now; p is a column.
        self.assertTrue(close(val("y=[1 2 3 4 5 6 7 8]; g1=[1 1 1 1 2 2 2 2];"
                                  " g2=[1 1 2 2 1 1 2 2];"
                                  " [p,tbl,st]=anovan(y,{g1 g2},'model','interaction',"
                                  "'display','off','varnames',{'A','B'}); y=p;"),
                              [[0.00132], [0.01613], [1.0]], tol=1e-4))

    def test_d14_kruskal_placeholder(self):  # closed step 1312
        self.assertTrue(close(val("[p,tbl,st]=kruskalwallis([1 2 3;4 5 6;7 8 9],[],'off'); y=p;"),
                              [0.6703], tol=1e-3))

    def test_d15_multcompare_forms(self):  # closed step 1184
        self.assertTrue(close(val("[pp,tbl,st]=anova1([1 2 3;4 5 6;7 8 9],[],'off');"
                                  " c=multcompare(st,'CType','hsd','Display','off'); y=c(:,4)';"),
                              [-1, -2, -1]))
        self.assertTrue(close(val("[pp,tbl,st]=kruskalwallis([1 2 3;4 5 6;7 8 9]);"
                                  " c=multcompare(st); y=c(:,4)';"), [-1, -2, -1]))
        self.assertTrue(close(val("[pp,tbl,st]=friedman([1 2 3;4 5 6;7 8 10],1,'off');"
                                  " c=multcompare(st); y=c(:,4)';"), [-1, -2, -1]))

    @unittest.expectedFailure
    def test_d16_runstest_zval(self):
        self.assertTrue(close(val("[h,p,st]=runstest([1 5 2 6 3 7]); y=st.zval;"), [1.8257], tol=1e-3))


if __name__ == "__main__":
    unittest.main()
