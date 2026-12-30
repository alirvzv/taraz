#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1197 (Lane 1, compat): gmdistribution object method
dispatch -- defect classes D11 (124) and D12 (10) of fuzz1192
(notes/fuzz/fuzz1192-fa.md).  Before this step the mixture object
could be built (ext_fuzz346) and fitted (fitgmdist) but none of
its documented methods worked: pdf/cdf/random raised "distribution
name is a string", posterior was undefined, mahal(gm,X) raised a
struct error, the mu property was capitalised Mu, NumVariables was
missing, the 4-output cluster(gm,X) form was missing and fitgmdist
'Options' was rejected.

Oracle: closed-form Gaussian-mixture math computed here
independently -- scipy.stats.multivariate_normal / norm for pdf
and cdf, manual component densities for posterior, explicit
covariance inverses for mahal, manual logpdf sums for cluster
nlogl; seeded random checked by shape and loose distribution
moments.  MATLAB is not live here, so the method/property names
and output forms are the documented MathWorks contract
(doc-assumed, as fuzz1192 recorded) and every number is checked
against the independent computation above.  Fall-through pins:
generic pdf/cdf/random by name, makedist-object pdf, mahal(Y,X)
and linkage cluster are unchanged; wrong-width X, multivariate
cdf, non-gm posterior, 5-output cluster, random(gm,m,n) and a
non-struct fitgmdist 'Options' still error.

Load-order note (checked in the loader): ext_compat1197 sorts
before ext_compat349, the final owner of cluster and fitgmdist,
which errors on cluster(gm,X) and on 'Options' before delegating,
so those two names are reached through a narrow
Interpreter.call_named intercept in the ext module (the
ext_compat1165 mechanism); the rest are plain overrides.
"""
import unittest

import numpy as np
from scipy.stats import multivariate_normal, norm

import mr
from mr import EvalError

MU = np.array([[0.0, 0.0], [9.0, 9.0]])
SIG = np.array([[[1.0, 0.2], [0.2, 1.5]], [[2.0, 0.0], [0.0, 1.0]]])
PROP = np.array([0.4, 0.6])
Q = np.array([[0.0, 0.0], [4.5, 4.5], [9.0, 8.0], [2.0, 7.0]])
GM = ("gm=gmdistribution([0 0;9 9],"
      "cat(3,[1 0.2;0.2 1.5],[2 0;0 1]),[0.4 0.6]);")
X6 = "[0 0;0 1;1 0;9 9;9 10;10 9]"


def mat(m):
    m = np.asarray(m, dtype=float)
    if m.ndim == 1:
        m = m.reshape(-1, 1)
    return "[" + ";".join(" ".join("%.17g" % v for v in row)
                          for row in m) + "]"


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-9):
    g = np.asarray(got, dtype=float)
    w = np.asarray(want, dtype=float)
    if g.shape != w.shape:
        g, w = g.ravel(), w.ravel()
    return g.shape == w.shape and np.allclose(
        g, w, rtol=tol, atol=tol, equal_nan=True)


def comp_density(X):
    return np.column_stack(
        [PROP[j] * multivariate_normal.pdf(X, MU[j], SIG[j])
         for j in range(2)])


class TestGmDispatch1197(unittest.TestCase):
    def test_pdf_oracle(self):
        want = comp_density(Q).sum(axis=1)
        got = val(GM + f" y=pdf(gm,{mat(Q)});")
        self.assertTrue(close(got, want, tol=1e-10))
        self.assertEqual(np.asarray(got).shape, (4, 1))

    def test_posterior_oracle(self):
        comp = comp_density(Q)
        want = comp / comp.sum(axis=1, keepdims=True)
        got = val(GM + f" y=posterior(gm,{mat(Q)});")
        self.assertTrue(close(got, want, tol=1e-10))
        self.assertTrue(close(np.asarray(got).sum(axis=1),
                              np.ones(4), tol=1e-12))

    def test_mahal_oracle(self):
        want = np.column_stack([
            np.sum((Q - MU[j]) @ np.linalg.inv(SIG[j])
                   * (Q - MU[j]), axis=1) for j in range(2)])
        got = val(GM + f" y=mahal(gm,{mat(Q)});")
        self.assertTrue(close(got, want, tol=1e-9))

    def test_cdf_univariate_oracle(self):
        x = np.array([-1.0, 0.0, 4.5, 9.0, 12.0])
        want = 0.4 * norm.cdf(x, 0, 1) + 0.6 * norm.cdf(x, 9, 2)
        got = val("gm=gmdistribution([0;9],cat(3,1,4),[0.4 0.6]);"
                  f" y=cdf(gm,{mat(x)});")
        self.assertTrue(close(got, want, tol=1e-10))
        got_row = val("gm=gmdistribution([0;9],cat(3,1,4),"
                      "[0.4 0.6]); y=cdf(gm,[-1 0 4.5 9 12]);")
        self.assertEqual(np.asarray(got_row).shape, (1, 5))
        self.assertTrue(close(got_row, want, tol=1e-10))

    def test_properties(self):
        got = val(GM + " y=[gm.mu(:);gm.NumComponents;"
                       "gm.NumVariables;gm.ComponentProportion(:)];")
        self.assertTrue(close(
            got, np.concatenate([MU.ravel(order="F"), [2, 2], PROP]),
            tol=1e-12))
        # pre-existing capitalised fields stay
        self.assertTrue(close(val(GM + " y=gm.Mu(:);"),
                              MU.ravel(order="F"), tol=1e-12))

    def test_cluster_four_outputs_oracle(self):
        comp = comp_density(Q)
        post = comp / comp.sum(axis=1, keepdims=True)
        logpdf = np.log(comp.sum(axis=1))
        got = val(GM + f" [idx,nlogl,P,lp]=cluster(gm,{mat(Q)});"
                       " y=[idx;nlogl;P(:);lp];")
        want = np.concatenate([
            np.argmax(post, axis=1) + 1, [-logpdf.sum()],
            post.ravel(order="F"), logpdf])
        self.assertTrue(close(got, want, tol=1e-9))
        self.assertTrue(close(val(GM + f" y=cluster(gm,{mat(Q)});"),
                              np.argmax(post, axis=1) + 1,
                              tol=1e-12))

    def test_fitgmdist_options_and_fitted_methods(self):
        got = val(f"gm=fitgmdist({X6},2,'Options',"
                  "statset('MaxIter',100,'TolFun',1e-4,"
                  "'Display','off')); "
                  "y=[gm.NumComponents;gm.NumVariables;"
                  "sort(gm.mu(:,1))];")
        self.assertTrue(close(got, [2, 2, 1 / 3, 28 / 3], tol=1e-6))
        # nlogl on the training data is the fitted
        # NegativeLogLikelihood, partition is the two blobs
        got = val(f"gm=fitgmdist({X6},2);"
                  f" [idx,nlogl,P,lp]=cluster(gm,{X6});"
                  " y=[nlogl-gm.NegativeLogLikelihood;"
                  "sum(P,2);idx(1)==idx(2);idx(1)==idx(4)];")
        self.assertTrue(close(got, np.concatenate(
            [[0.0], np.ones(6), [1.0, 0.0]]), tol=1e-6))
        # pdf/posterior/mahal also dispatch on the fitted object
        got = val(f"gm=fitgmdist({X6},2);"
                  " y=[pdf(gm,[0 0])>0;sum(posterior(gm,[0 0]),2);"
                  "size(mahal(gm,[0 0]),2)];")
        self.assertTrue(close(got, [1, 1, 2], tol=1e-9))

    def test_random_seeded_shape_and_moments(self):
        got = val("rng(1197); gm=gmdistribution([0;9],cat(3,1,1),"
                  "[0.5 0.5]); y=random(gm,4000);"
                  " y=[size(y)';mean(y);var(y)];")
        # E = 4.5, Var = 1 + 20.25 = 21.25; loose moment band
        self.assertTrue(close(got[:2], [4000, 1], tol=1e-12))
        self.assertLess(abs(float(np.asarray(got).ravel()[2]) - 4.5),
                        0.35)
        self.assertLess(abs(float(np.asarray(got).ravel()[3])
                            - 21.25), 3.0)
        got = val("rng(3); " + GM + " y=size(random(gm));")
        self.assertTrue(close(got, [1, 2], tol=1e-12))
        got = val("rng(3); " + GM + " y=size(random(gm,7));")
        self.assertTrue(close(got, [7, 2], tol=1e-12))

    def test_fallthrough_unchanged(self):
        self.assertTrue(close(val("y=pdf('Normal',0,0,1);"),
                              [norm.pdf(0)], tol=1e-10))
        self.assertTrue(close(val("y=cdf('Normal',1,0,1);"),
                              [norm.cdf(1)], tol=1e-10))
        self.assertTrue(close(
            val("pd=makedist('Normal','mu',0.5,'sigma',1.4);"
                " y=pdf(pd,0);"),
            [norm.pdf(0, 0.5, 1.4)], tol=1e-10))
        self.assertTrue(close(
            val("y=size(random('Normal',0,1,2,3));"), [2, 3],
            tol=1e-12))
        # mahal(Y,X): cov of X is (4/3)I, mean [1 1]
        self.assertTrue(close(
            val("y=mahal([0 0;1 1],[0 0;2 0;0 2;2 2]);"),
            [1.5, 0.0], tol=1e-10))
        self.assertTrue(close(
            val("y=cluster(linkage([0;1;4;9]),'maxclust',2);"),
            [1, 1, 1, 2], tol=1e-12))

    def test_errors_still_errors(self):
        for src in (GM + " y=pdf(gm,[0 0 0]);",
                    GM + " y=cdf(gm,0);",
                    GM + " y=posterior(gm,[0 0 0]);",
                    "y=posterior(42,[0 0]);",
                    GM + " [a,b,c,d,e]=cluster(gm,[0 0]);",
                    GM + " y=random(gm,2,3);",
                    GM + " y=random(gm,-1);",
                    f"gm=fitgmdist({X6},2,'Options',100);"
                    " y=gm.NumComponents;",
                    GM + " y=cluster(gm);"):
            with self.assertRaises(EvalError, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
