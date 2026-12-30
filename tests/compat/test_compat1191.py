#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1191 (Lane 1, compat): predict dispatch for fitcnb,
fitcsvm, fitcdiscr, fitcensemble, fitcgp and fitrtree models --
defect classes D03/D05/D06/D07/D08/D09 of fuzz1185
(notes/fuzz/fuzz1185-fa.md).  Before this step every one of these
fitted models died in predict with "predict: mdl is a fitlm
model", although each phase module (346-356) already carried a
specialised predictNB/predictSVM/predictDiscr/predictEnsemble/
predictGP/predictRTree.

Oracle: closed-form Gaussian naive Bayes and LDA/QDA posteriors
computed here from the raw data (class means, ddof=1 variances,
pooled covariance over n-k, empirical or stated prior); separable
-cluster labels for SVM (three kernels), ensemble (Bag and
AdaBoostM1) and GP with score/probability rows summing to one;
exact leaf means for the regression tree.  sklearn is not on
this machine and MATLAB is not live here, so the predict(mdl, X)
form and the label/score outputs are the documented MathWorks
contract (doc-assumed, as fuzz1185 recorded) and every number is
checked against the independent computation above.  The five
remaining D03 fuzz mismatches are the fuzz oracle ignoring a
stated 'Prior',[0.7 0.3]; test_cnb_prior_vector pins the correct
prior-weighted posterior.  Fall-through pins: fitcknn, fitctree,
fitlm and fitrlinear predict are unchanged, and a non-model or
wrong-width Xnew still errors.
"""
import unittest

import numpy as np

import mr
from mr import EvalError

rng = np.random.default_rng(1191)
X1 = rng.normal(0.0, 1.0, (30, 2))
X2 = rng.normal(3.0, 1.0, (30, 2))
X = np.vstack([X1, X2])
Y = np.array([1.0] * 30 + [2.0] * 30)
Q = np.vstack([rng.normal(0.0, 0.4, (3, 2)),
               rng.normal(3.0, 0.4, (3, 2)),
               rng.normal(1.5, 0.5, (3, 2))])


def mat(m):
    m = np.asarray(m, dtype=float)
    if m.ndim == 1:
        m = m.reshape(-1, 1)
    return "[" + ";".join(" ".join("%.17g" % v for v in row)
                          for row in m) + "]"


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-8):
    g = np.asarray(got, dtype=float)
    w = np.asarray(want, dtype=float)
    if g.shape != w.shape:
        g, w = g.ravel(), w.ravel()
    return g.shape == w.shape and np.allclose(
        g, w, rtol=tol, atol=tol, equal_nan=True)


def softmax_rows(logp):
    e = np.exp(logp - logp.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


class TestPredictDispatch1191(unittest.TestCase):
    def test_cnb_label_posterior_oracle(self):
        mu = np.array([X[Y == c].mean(0) for c in (1.0, 2.0)])
        var = np.array([X[Y == c].var(0, ddof=1) for c in (1.0, 2.0)])
        logp = np.array(
            [(-0.5 * (np.log(2 * np.pi * var[c])
                      + (Q - mu[c]) ** 2 / var[c]).sum(1)
              + np.log(0.5)) for c in range(2)]).T
        post = softmax_rows(logp)
        got = val(f"m=fitcnb({mat(X)},{mat(Y)});"
                  f" [p,s]=predict(m,{mat(Q)}); y=[p s];")
        want = np.column_stack(
            [np.where(post[:, 0] >= post[:, 1], 1.0, 2.0), post])
        self.assertTrue(close(got, want, tol=1e-6))

    def test_cnb_prior_vector(self):
        # The fuzz1185 oracle ignored this prior (5 mismatches);
        # the model must weight by it.
        mu = np.array([X[Y == c].mean(0) for c in (1.0, 2.0)])
        var = np.array([X[Y == c].var(0, ddof=1) for c in (1.0, 2.0)])
        prior = np.array([0.7, 0.3])
        logp = np.array(
            [(-0.5 * (np.log(2 * np.pi * var[c])
                      + (Q - mu[c]) ** 2 / var[c]).sum(1)
              + np.log(prior[c])) for c in range(2)]).T
        post = softmax_rows(logp)
        got = val(f"m=fitcnb({mat(X)},{mat(Y)},'Prior',[0.7 0.3]);"
                  f" [p,s]=predict(m,{mat(Q)}); y=[p s];")
        want = np.column_stack(
            [np.where(post[:, 0] >= post[:, 1], 1.0, 2.0), post])
        self.assertTrue(close(got, want, tol=1e-6))

    def test_cnb_string_labels(self):
        got = val("m=fitcnb([0 0;0 1;9 9;9 10],{'a';'a';'b';'b'});"
                  " y=predict(m,[0.2 0.2;9.6 9.6]);")
        self.assertEqual([row[0] for row in got], ["a", "b"])

    def test_discr_linear_posterior_oracle(self):
        mu = np.array([X[Y == c].mean(0) for c in (1.0, 2.0)])
        pooled = sum((X[Y == c] - mu[j]).T @ (X[Y == c] - mu[j])
                     for j, c in enumerate((1.0, 2.0))) / (len(Y) - 2)
        inv = np.linalg.inv(pooled)
        logp = np.array(
            [-0.5 * np.sum((Q - mu[j]) @ inv * (Q - mu[j]), 1)
             + np.log(0.5) for j in range(2)]).T
        post = softmax_rows(logp)
        got = val(f"m=fitcdiscr({mat(X)},{mat(Y)});"
                  f" [p,s]=predict(m,{mat(Q)}); y=[p s];")
        want = np.column_stack(
            [np.where(post[:, 0] >= post[:, 1], 1.0, 2.0), post])
        self.assertTrue(close(got, want, tol=1e-8))

    def test_discr_quadratic_and_diag_labels(self):
        mu = np.array([X[Y == c].mean(0) for c in (1.0, 2.0)])
        for dtype in ("quadratic", "diaglinear", "diagquadratic"):
            if dtype == "quadratic":
                covs = [np.cov(X[Y == c].T) for c in (1.0, 2.0)]
            elif dtype == "diagquadratic":
                covs = [np.diag(X[Y == c].var(0, ddof=1))
                        for c in (1.0, 2.0)]
            else:
                pooled = sum(
                    (X[Y == c] - mu[j]).T @ (X[Y == c] - mu[j])
                    for j, c in enumerate((1.0, 2.0))) / (len(Y) - 2)
                covs = [np.diag(np.diag(pooled))] * 2
            logp = np.array(
                [-0.5 * (np.log(np.linalg.det(covs[j]))
                         + np.sum((Q - mu[j])
                                  @ np.linalg.inv(covs[j])
                                  * (Q - mu[j]), 1))
                 for j in range(2)]).T
            want = np.where(logp[:, 0] >= logp[:, 1], 1.0, 2.0)
            got = val(f"m=fitcdiscr({mat(X)},{mat(Y)},"
                      f"'DiscrimType','{dtype}');"
                      f" y=predict(m,{mat(Q)});")
            self.assertTrue(close(got, want), dtype)

    def test_svm_kernels_labels_and_score_sign(self):
        xs = np.vstack([rng.normal(0, 0.5, (20, 2)),
                        rng.normal(4, 0.5, (20, 2))])
        ys = np.array([1.0] * 20 + [2.0] * 20)
        q = np.array([[0.0, 0.0], [4.0, 4.0]])
        for opt in ("", ",'KernelFunction','rbf','KernelScale','auto',"
                    "'BoxConstraint',10",
                    ",'KernelFunction','polynomial',"
                    "'PolynomialOrder',2,'Standardize',1"):
            got = val(f"m=fitcsvm({mat(xs)},{mat(ys)}{opt});"
                      f" [p,s]=predict(m,{mat(q)}); y=[p s];")
            self.assertTrue(close(got[:, 0], [1, 2]), opt)
            # score column of the predicted class is the larger
            self.assertGreater(got[0, 1], got[0, 2])
            self.assertGreater(got[1, 2], got[1, 1])

    def test_ensemble_bag_and_adaboost(self):
        xs = np.vstack([rng.normal(0, 0.5, (25, 2)),
                        rng.normal(4, 0.5, (25, 2))])
        ys = np.array([1.0] * 25 + [2.0] * 25)
        q = np.array([[0.0, 0.0], [4.0, 4.0]])
        for opt in ("'Method','Bag','NumLearningCycles',10",
                    "'Method','AdaBoostM1','NumLearningCycles',20,"
                    "'LearnRate',0.5"):
            got = val(f"m=fitcensemble({mat(xs)},{mat(ys)},{opt});"
                      f" [p,s]=predict(m,{mat(q)}); y=[p s];")
            self.assertTrue(close(got[:, 0], [1, 2]), opt)
            self.assertTrue(close(got[:, 1:].sum(1), [1, 1],
                                  tol=1e-9), opt)

    def test_gp_labels_and_probability(self):
        xs = np.vstack([rng.normal(0, 0.5, (15, 2)),
                        rng.normal(4, 0.5, (15, 2))])
        ys = np.array([1.0] * 15 + [2.0] * 15)
        q = np.array([[0.0, 0.0], [4.0, 4.0]])
        got = val(f"m=fitcgp({mat(xs)},{mat(ys)});"
                  f" [p,s]=predict(m,{mat(q)}); y=[p s];")
        self.assertTrue(close(got[:, 0], [1, 2]))
        self.assertTrue(close(got[:, 1:].sum(1), [1, 1], tol=1e-9))
        self.assertGreater(got[0, 1], 0.5)
        self.assertGreater(got[1, 2], 0.5)

    def test_rtree_leaf_means(self):
        got = val("m=fitrtree((1:10)',[0;0;0;0;0;10;10;10;10;10]);"
                  " y=predict(m,[3;8]);")
        self.assertTrue(close(got, [0, 10], tol=1e-9))
        xs = np.vstack([rng.normal(0, 0.5, (20, 2)),
                        rng.normal(4, 0.5, (20, 2))])
        ys = np.array([1.0] * 20 + [2.0] * 20)
        got = val(f"m=fitrtree({mat(xs)},{mat(ys)},'MaxNumSplits',3);"
                  " y=predict(m,[0 0;4 4]);")
        self.assertTrue(close(got, [1, 2], tol=0.6))

    def test_fallthrough_unchanged(self):
        xs = "[0 0;0 1;1 0;1 1;0.5 0.5;9 9;9 10;10 9;10 10;9.5 9.5]"
        ys = "[1;1;1;1;1;2;2;2;2;2]"
        self.assertTrue(close(val(
            f"m=fitcknn({xs},{ys}); y=predict(m,[0.2 0.2;9.6 9.6]);"),
            [1, 2]))
        self.assertTrue(close(val(
            f"m=fitctree({xs},{ys}); y=predict(m,[0.2 0.2;9.6 9.6]);"),
            [1, 2]))
        self.assertTrue(close(val(
            "m=fitlm([0;1;2;3],[1;3;5;7]); y=predict(m,[4;5]);"),
            [9, 11], tol=1e-9))
        self.assertTrue(close(val(
            "m=fitrlinear([0 0;1 0;0 1;1 1;2 1],[1;3;-2;0;2]);"
            " y=predict(m,[3 2]);"), [1.0], tol=0.05))

    def test_errors_still_errors(self):
        xs = "[0 0;0 1;1 0;9 9;9 10;10 9]"
        ys = "[1;1;1;2;2;2]"
        for src in (f"m=fitcnb({xs},{ys}); y=predict(m,[0.2 0.2 0.2]);",
                    f"m=fitcsvm({xs},{ys}); y=predict(m,[0.2 0.2 0.2]);",
                    "y=predict(42,[0.2 0.2]);",
                    "s=struct('ModelType','nosuchmodel');"
                    " y=predict(s,[0.2 0.2]);",
                    f"m=fitcnb({xs},{ys}); y=predict(m);"):
            with self.assertRaises(EvalError, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
