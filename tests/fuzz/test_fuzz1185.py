#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1185 guard: supervised ML + validation surface (Lane 2).

No fuzz pass had covered the supervised Statistics/ML surface
(fitcknn/fitcnb/fitctree/fitcsvm/fitcdiscr/fitcensemble/fitcgp,
fitr* regression, predict/loss/crossval, cvpartition, confusionmat,
perfcurve); the names date from phase steps 346-357 only.

Witness: fuzz/fuzz1185.py (seed 11851185) -- 1,220 cases, 3,992
compared elements, 870 mismatches in 11 defect classes (D02-D12).
Green with 0 mismatches: D01 KNN label+weighted score for 8 distances
(euclidean, squaredeuclidean, cityblock, chebychev, minkowski,
cosine, correlation, hamming) x equal/inverse/squaredinverse weights
x Standardize against a closed-form oracle (180 cases); classification
tree predict on separable data (60); fitrlinear exact-linear predict
(17); cvpartition KFold/HoldOut/LeaveOut sizes (45); confusionmat
counts and Order plus perfcurve AUC (48).
Oracle-proven: closed-form KNN/NB/LDA/QDA labels and scores,
separable-cluster labels, exact-linear regression, Mann-Whitney AUC.
Doc-assumed (no live MATLAB): predict(mdl,X) for every fitted model,
loss/resubLoss/crossval/kfoldLoss/kfoldPredict, 'CrossVal' fit
option, cvpartition test/training/repartition, Prior-vector/Cost/
ClassNames/Weights/PredictorNames options, seuclidean/mahalanobis
distances, ensemble methods beyond Bag/AdaBoostM1, existence of
fitcnet/fitckernel/fitclinear/fitrensemble/fitrsvm/fitrgp/fitrnet/
rocmetrics/confusionchart, tree NumNodes property.
Not asserted: error text, tie-breaking, SVM/GP/ensemble score
calibration, hyperparameter optimization, plot output.

Root cause of the largest share: predict dispatches only on
fitlm/fitglm (Beta), fitctree (CutPredictor) and fitcknn
(NumNeighbors) in mr.py _predict_builtin; every other fitted model
errors "predict: mdl is a fitlm model" -- about 411 of the 870
mismatches (D03 120, D05 100, D06 100, D07 60, D08 14, D09 17).
Step 1191 closed that dispatch (ext_compat1191): the same fuzz
script now reports 539 mismatches (D03 5 -- the oracle ignoring a
stated Prior -- D05 40, D06 20, D07 45, D08 56, D09 66, the rest
unchanged), so the D03/D05/D06 pins below are no longer
expectedFailure; D07/D08/D09 still pin their non-predict halves.

TestMLGreen1185 pins correct behaviour.
TestMLDefects1185 pins the defect classes as expectedFailure:
  D02 fitcknn documented options/distances rejected (80).
  D03 fitcnb predict errors (120) -- largest single class.
  D04 fitctree NumNodes/Prior/Cost/Weights missing (60).
  D05 fitcsvm predict errors, options untested past fit (100).
  D06 fitcdiscr predict errors for all DiscrimType forms (100).
  D07 fitcensemble predict errors; GentleBoost/LogitBoost/RUSBoost
      methods rejected (90).
  D08 fitcgp predict errors, KernelFunction rejected;
      fitcnet/fitckernel/fitclinear undefined (70).
  D09 fitrtree predict errors; fitrensemble/fitrsvm/fitrgp/fitrnet
      undefined (83).
  D10 loss/resubLoss/crossval/kfoldLoss/kfoldPredict undefined and
      'CrossVal' fit option rejected (90).
  D11 cvpartition test/training/repartition undefined (45).
  D12 rocmetrics/confusionchart undefined (32).
"""
import unittest

import numpy as np

import mr

X = "[0 0;0 1;1 0;1 1;0.5 0.5;9 9;9 10;10 9;10 10;9.5 9.5]"
Y = "[1;1;1;1;1;2;2;2;2;2]"


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-8):
    return np.allclose(np.asarray(got, dtype=float).ravel(),
                       np.asarray(want, dtype=float).ravel(),
                       rtol=tol, atol=tol, equal_nan=True)


class TestMLGreen1185(unittest.TestCase):
    def test_knn_label_score(self):
        got = val(f"m=fitcknn({X},{Y},'NumNeighbors',3);"
                  " [p,s]=predict(m,[0.2 0.2;9.6 9.6]); y=[p s];")
        self.assertTrue(close(got, [[1, 1, 0], [2, 0, 1]]))

    def test_knn_distance_weight(self):
        got = val("m=fitcknn([0;1;2;10],[1;1;2;2],'NumNeighbors',3,"
                  "'DistanceWeight','inverse'); [p,s]=predict(m,1.4);"
                  " y=[p s];")
        w = np.array([1 / 1.4, 1 / 0.4, 1 / 0.6])
        s1 = (w[0] + w[1]) / w.sum()
        self.assertTrue(close(got, [[1, s1, 1 - s1]], tol=1e-9))

    def test_ctree_and_rlinear_predict(self):
        big_x = "[" + ";".join(
            ["%g %g" % (0.1 * i, 0.1 * (i % 3)) for i in range(15)] +
            ["%g %g" % (9 + 0.1 * i, 9 + 0.1 * (i % 3)) for i in range(15)]) + "]"
        big_y = "[" + ";".join(["1"] * 15 + ["2"] * 15) + "]"
        self.assertTrue(close(
            val(f"m=fitctree({big_x},{big_y}); y=predict(m,[0.2 0.1;9.5 9.1]);"),
            [1, 2]))
        self.assertTrue(close(
            val("m=fitrlinear([0 0;1 0;0 1;1 1;2 1],[1;3;-2;0;2]);"
                " y=predict(m,[3 2]);"), [1.0], tol=0.05))

    def test_cvpartition_confusionmat_perfcurve(self):
        self.assertTrue(close(
            val("c=cvpartition(60,'KFold',5);"
                " y=[c.NumTestSets;sum(c.TestSize);sum(c.TrainSize)];"),
            [5, 60, 240]))
        self.assertTrue(close(
            val("c=cvpartition(60,'HoldOut',0.25); y=[c.TestSize;c.TrainSize];"),
            [15, 45]))
        self.assertTrue(close(
            val("y=confusionmat([1;2;2;3],[1;1;2;3],'Order',[3 1 2]);"),
            [[1, 0, 0], [0, 1, 0], [0, 1, 1]]))
        self.assertTrue(close(
            val("[a,b,c,d]=perfcurve([1;1;2;2],[0.1;0.4;0.35;0.8],2); y=d;"),
            [0.75]))


class TestMLDefects1185(unittest.TestCase):
    @unittest.expectedFailure
    def test_d02_knn_options(self):
        self.assertTrue(close(val(
            f"m=fitcknn({X},{Y},'Distance','seuclidean');"
            " y=predict(m,[0.2 0.2]);"), [1]))
        self.assertTrue(close(val(
            f"m=fitcknn({X},{Y},'Prior',[0.9 0.1],'Cost',[0 5;1 0]);"
            " y=predict(m,[0.2 0.2]);"), [1]))

    def test_d03_cnb_predict(self):
        self.assertTrue(close(val(
            f"m=fitcnb({X},{Y}); y=predict(m,[0.2 0.2;9.6 9.6]);"), [1, 2]))

    @unittest.expectedFailure
    def test_d04_ctree_props_options(self):
        self.assertTrue(close(val(
            f"m=fitctree({X},{Y}); y=m.NumNodes;"), [1]))
        self.assertTrue(close(val(
            f"m=fitctree({X},{Y},'Prior','uniform'); y=predict(m,[0.2 0.2]);"),
            [1]))

    def test_d05_csvm_predict(self):
        self.assertTrue(close(val(
            f"m=fitcsvm({X},{Y}); y=predict(m,[0.2 0.2;9.6 9.6]);"), [1, 2]))

    def test_d06_cdiscr_predict(self):
        self.assertTrue(close(val(
            f"m=fitcdiscr({X},{Y}); y=predict(m,[0.2 0.2;9.6 9.6]);"), [1, 2]))
        self.assertTrue(close(val(
            f"m=fitcdiscr({X},{Y},'DiscrimType','quadratic');"
            " y=predict(m,[0.2 0.2]);"), [1]))

    @unittest.expectedFailure
    def test_d07_censemble_predict_methods(self):
        self.assertTrue(close(val(
            f"m=fitcensemble({X},{Y},'Method','Bag');"
            " y=predict(m,[0.2 0.2]);"), [1]))
        self.assertTrue(close(val(
            f"m=fitcensemble({X},{Y},'Method','GentleBoost');"
            " y=predict(m,[0.2 0.2]);"), [1]))

    @unittest.expectedFailure
    def test_d08_cgp_and_missing_fitc(self):
        self.assertTrue(close(val(
            f"m=fitcgp({X},{Y}); y=predict(m,[0.2 0.2]);"), [1]))
        self.assertTrue(close(val(
            f"m=fitcnet({X},{Y}); y=predict(m,[0.2 0.2]);"), [1]))

    @unittest.expectedFailure
    def test_d09_regression_predict_missing(self):
        self.assertTrue(close(val(
            f"m=fitrtree({X},{Y}); y=predict(m,[0.2 0.2]);"), [1], tol=0.6))
        self.assertTrue(close(val(
            f"m=fitrensemble({X},{Y}); y=predict(m,[0.2 0.2]);"), [1], tol=0.6))

    @unittest.expectedFailure
    def test_d10_loss_crossval(self):
        self.assertTrue(close(val(
            f"m=fitcknn({X},{Y}); y=resubLoss(m);"), [0]))
        self.assertTrue(close(val(
            f"m=fitcknn({X},{Y},'CrossVal','on','KFold',5);"
            " y=kfoldLoss(m);"), [0], tol=0.05))

    @unittest.expectedFailure
    def test_d11_cvpartition_methods(self):
        self.assertTrue(close(val(
            "c=cvpartition(60,'KFold',5);"
            " y=[sum(test(c,1));sum(training(c,1))];"), [12, 48]))

    @unittest.expectedFailure
    def test_d12_rocmetrics_confusionchart(self):
        self.assertTrue(close(val(
            "r=rocmetrics([1;1;2;2],[0.9 0.1;0.6 0.4;0.4 0.6;0.1 0.9],"
            "[1 2]); y=r.AUC;"), [1, 1]))


if __name__ == "__main__":
    unittest.main()
