#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1185 differential fuzzer: supervised ML + validation (Lane 2).

Family choice, with coverage evidence: no fuzz pass has covered the
Statistics and Machine Learning Toolbox supervised surface -- fitcknn,
fitcnb, fitctree, fitcsvm, fitcdiscr, fitcensemble, fitcgp, the fitr*
regression family, predict/loss/resubLoss/crossval/kfoldLoss,
cvpartition, confusionmat and perfcurve.  Recent fuzz families
(hypothesis tests 1178, distributions 1171, wavelet 1166, control 1159,
finance 1153, optimization 1147, image 1140, geometry 1135,
categorical 1130, table 1126, signal 1115, graph 1110, datetime 1105)
do not cover it; the names exist only as phase-step additions
(346-357) with no differential fuzz pass.  This pass fuzzes KNN
(distances, weights, standardize, prior, score), Gaussian NB, trees,
SVM, discriminant analysis, ensembles, GP classification, regression
trees/linear, loss/cross-validation forms, cvpartition forms,
confusionmat and perfcurve.

Oracle-proven (closed form in this script): KNN label and weighted
score for euclidean/squaredeuclidean/cityblock/chebychev/minkowski/
cosine/correlation/hamming with equal/inverse/squaredinverse weights
and Standardize; Gaussian NB, LDA/QDA/diag labels; separable-cluster
labels for tree/SVM/ensemble/GP; exact-linear regression predictions;
cvpartition sizes and stratified fold counts; confusionmat counts and
Order; perfcurve AUC by Mann-Whitney.
Doc-assumed (documented MathWorks forms from memory, no live MATLAB
here; labelled in the note): predict(mdl,X) for every fitted model,
loss/resubLoss/crossval/kfoldLoss/kfoldPredict and the 'CrossVal'
fit option, cvpartition test/training/repartition methods, common
name-value options (Prior vector, Cost, ClassNames, Weights,
PredictorNames), documented extra distances (seuclidean, mahalanobis),
ensemble methods beyond Bag/AdaBoostM1, fitcnet/fitckernel/
fitclinear/fitrensemble/fitrsvm/fitrgp/fitrnet existence,
rocmetrics/confusionchart/classperf existence, tree NumNodes property.
Not asserted: exact error text, tie-breaking, score calibration of
SVM/GP/ensemble, hyperparameter-optimization results, plot output.
"""
from collections import Counter

import numpy as np

import mr

SEED = 11851185
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)


def fmt(x):
    return "%.17g" % float(x)


def mat(m):
    m = np.asarray(m, dtype=float)
    if m.ndim == 1:
        m = m.reshape(-1, 1)
    return "[" + ";".join(" ".join(fmt(x) for x in row) for row in m) + "]"


def check(cls, label, got, want, tol=1e-8):
    global ELEMENTS
    g = np.asarray(got, dtype=float).ravel()
    w = np.asarray(want, dtype=float).ravel()
    ELEMENTS += max(g.size, w.size)
    if g.shape != w.shape or not np.allclose(g, w, rtol=tol, atol=tol, equal_nan=True):
        MISMATCHES.append((cls, label, g.tolist(), w.tolist()))


def case(cls, label, src, wants, tol=1e-8):
    global CASES
    CASES += 1
    try:
        env = mr.run_source(src).env
    except Exception as e:
        MISMATCHES.append((cls, label + " [error]", str(e)[:110], "no error"))
        return None
    for name, want in wants.items():
        if name not in env:
            MISMATCHES.append((cls, label + " [missing " + name + "]", None,
                               np.asarray(want, dtype=float).tolist()))
            continue
        v = env[name]
        check(cls, label + ":" + name,
              v if isinstance(v, np.ndarray) else v.data, want, tol)
    return env


def clusters(n1=20, n2=20, d=2, sep=4.0, sd=1.0):
    X = np.vstack([rng.normal(0, sd, (n1, d)),
                   rng.normal(sep, sd, (n2, d))])
    Y = np.array([1.0] * n1 + [2.0] * n2)
    return X, Y


def near_queries(d=2, sep=4.0, k=2):
    q1 = rng.normal(0, 0.3, (k, d))
    q2 = rng.normal(sep, 0.3, (k, d))
    return np.vstack([q1, q2]), np.array([1.0] * k + [2.0] * k)


# ---- D01 KNN core: label + weighted score vs closed-form oracle ----
def knn_oracle(X, Y, Q, k, dist, p, weight, standardize):
    Xw, Qw = X.copy(), Q.copy()
    if standardize:
        mu, sd = X.mean(0), X.std(0, ddof=1)
        Xw, Qw = (X - mu) / sd, (Q - mu) / sd
    labels, scores = [], []
    for q in Qw:
        if dist == "euclidean":
            dd = np.sqrt(((Xw - q) ** 2).sum(1))
        elif dist == "squaredeuclidean":
            dd = ((Xw - q) ** 2).sum(1)
        elif dist == "cityblock":
            dd = np.abs(Xw - q).sum(1)
        elif dist == "chebychev":
            dd = np.abs(Xw - q).max(1)
        elif dist == "minkowski":
            dd = (np.abs(Xw - q) ** p).sum(1) ** (1.0 / p)
        elif dist == "cosine":
            dd = 1 - Xw @ q / (np.linalg.norm(Xw, axis=1) * np.linalg.norm(q))
        elif dist == "correlation":
            Xc, qc = Xw - Xw.mean(1, keepdims=True), q - q.mean()
            dd = 1 - Xc @ qc / (np.linalg.norm(Xc, axis=1) * np.linalg.norm(qc))
        elif dist == "hamming":
            dd = (Xw != q).mean(1)
        idx = np.argsort(dd, kind="stable")[:k]
        if weight == "equal":
            w = np.ones(k)
        elif weight == "inverse":
            w = 1.0 / dd[idx]
        else:
            w = 1.0 / dd[idx] ** 2
        s = np.array([w[Y[idx] == c].sum() for c in (1.0, 2.0)])
        s = s / s.sum()
        scores.append(s)
        labels.append(1.0 if s[0] >= s[1] else 2.0)
    return np.array(labels), np.array(scores)


DISTS = ["euclidean", "squaredeuclidean", "cityblock", "chebychev",
         "minkowski", "cosine", "correlation", "hamming"]
for i in range(180):
    dist = DISTS[i % 8]
    d = 3 if dist == "correlation" else 2 + i % 2  # d=2 correlation is degenerate
    X, Y = clusters(18, 18, d=d, sep=3.5)
    if dist == "hamming":
        X = (X > 1.75).astype(float)
    Q, _ = near_queries(d=d, sep=3.5, k=2)
    Q = np.vstack([Q, rng.normal(1.75, 0.8, (2, d))])
    if dist == "hamming":
        Q = (Q > 1.75).astype(float)
    k = [1, 3, 5, 7][i % 4]
    p = [1.5, 2.5, 3.0][i % 3]
    weight = ["equal", "inverse", "squaredinverse"][i % 3]
    if dist == "hamming":
        weight = "equal"  # zero-distance inverse weights are undefined
    std = i % 5 == 4 and dist not in ("hamming",)
    lab, sco = knn_oracle(X, Y, Q, k, dist, p, weight, std)
    popt = f",'P',{fmt(p)}" if dist == "minkowski" else ""
    opt = (f",'NumNeighbors',{k},'Distance','{dist}'{popt},"
           f"'DistanceWeight','{weight}','Standardize',{1 if std else 0}")
    src = f"m=fitcknn({mat(X)},{mat(Y)}{opt}); [p,s]=predict(m,{mat(Q)}); y=[p s];"
    case("D01", f"knn-{dist}-{weight}-{i}", src,
         {"y": np.column_stack([lab, sco])}, tol=1e-7)

# ---- D02 KNN documented options/distances ----
for i in range(80):
    X, Y = clusters(15, 15)
    Q, qlab = near_queries(k=1)
    kind = i % 8
    if kind == 0:
        opt = ",'Distance','seuclidean'"
    elif kind == 1:
        opt = ",'Distance','mahalanobis'"
    elif kind == 2:
        opt = f",'Weights',{mat(np.ones(30))}"
    elif kind == 3:
        opt = ",'Cost',[0 5;1 0]"
    elif kind == 4:
        opt = ",'ClassNames',[10 20]"
        qlab = np.where(qlab == 1, 10.0, 20.0)
    elif kind == 5:
        opt = ",'Prior',[0.9 0.1]"
    elif kind == 6:
        opt = ",'NSMethod','kdtree'"
    else:
        opt = ",'PredictorNames',{'a','b'}"
    src = f"m=fitcknn({mat(X)},{mat(Y)}{opt}); y=predict(m,{mat(Q)});"
    case("D02", f"knn-opt{kind}-{i}", src, {"y": qlab})

# ---- D03 Gaussian NB predict vs closed-form oracle ----
for i in range(120):
    X, Y = clusters(20, 20, sep=3.0)
    Q = np.vstack([rng.normal(0, 0.4, (2, 2)), rng.normal(3, 0.4, (2, 2)),
                   rng.normal(1.5, 0.6, (2, 2))])
    mu = np.array([X[Y == c].mean(0) for c in (1.0, 2.0)])
    var = np.array([X[Y == c].var(0) for c in (1.0, 2.0)])
    ll = np.array([(-0.5 * (np.log(2 * np.pi * var[c]) +
                             (Q - mu[c]) ** 2 / var[c]).sum(1))
                   for c in range(2)]).T
    lab = np.where(ll[:, 0] >= ll[:, 1], 1.0, 2.0)
    opt = ["", ",'DistributionNames','normal'", ",'Prior','uniform'",
           ",'Prior',[0.7 0.3]"][i % 4]
    src = f"m=fitcnb({mat(X)},{mat(Y)}{opt}); y=predict(m,{mat(Q)});"
    case("D03", f"cnb-{i % 4}-{i}", src, {"y": lab})

# ---- D04 classification tree predict + properties/options ----
for i in range(120):
    X, Y = clusters(25, 25, sep=4.0)
    Q, qlab = near_queries(k=2)
    kind = i % 6
    if kind == 0:
        src = f"m=fitctree({mat(X)},{mat(Y)}); y=predict(m,{mat(Q)});"
        want = qlab
    elif kind == 1:
        crit = ["gdi", "deviance", "twoing"][i % 3]
        src = (f"m=fitctree({mat(X)},{mat(Y)},'SplitCriterion','{crit}',"
               f"'MaxNumSplits',3,'MinLeafSize',2); y=predict(m,{mat(Q)});")
        want = qlab
    elif kind == 2:
        src = f"m=fitctree({mat(X)},{mat(Y)}); y=m.NumNodes;"
        want = np.array([3.0])
    elif kind == 3:
        src = (f"m=fitctree({mat(X)},{mat(Y)},'Prior','uniform',"
               f"'Cost',[0 5;1 0]); y=predict(m,{mat(Q)});")
        want = qlab
    elif kind == 4:
        src = (f"m=fitctree({mat(X)},{mat(Y)},'Weights',"
               f"{mat(np.ones(50))}); y=predict(m,{mat(Q)});")
        want = qlab
    else:
        src = (f"m=fitctree({mat(X)},{mat(Y)}); "
               f"y=predict(m,{mat(Q)}); s=sum(m.NodeProbability,2); "
               f"ok=all(abs(s-1)<1e-9); y=[y;ok];")
        want = np.append(qlab, 1.0)
    case("D04", f"ctree-{kind}-{i}", src, {"y": want})

# ---- D05 SVM predict + options ----
for i in range(100):
    X, Y = clusters(20, 20, sep=4.0)
    Q, qlab = near_queries(k=2)
    kind = i % 5
    if kind == 0:
        opt = ""
    elif kind == 1:
        opt = ",'KernelFunction','rbf','KernelScale','auto','BoxConstraint',10"
    elif kind == 2:
        opt = ",'KernelFunction','polynomial','PolynomialOrder',2,'Standardize',1"
    elif kind == 3:
        opt = ",'Prior','uniform','Cost',[0 5;1 0],'ClassNames',[10 20]"
        qlab = np.where(qlab == 1, 10.0, 20.0)
    else:
        opt = f",'Weights',{mat(np.ones(40))}"
    src = f"m=fitcsvm({mat(X)},{mat(Y)}{opt}); y=predict(m,{mat(Q)});"
    case("D05", f"csvm-{kind}-{i}", src, {"y": qlab})

# ---- D06 discriminant predict vs LDA/QDA/diag oracle + options ----
for i in range(100):
    X, Y = clusters(25, 25, sep=3.0)
    Q = np.vstack([rng.normal(0, 0.4, (2, 2)), rng.normal(3, 0.4, (2, 2)),
                   rng.normal(1.5, 0.6, (2, 2))])
    kind = i % 5
    dtype = ["linear", "quadratic", "diaglinear", "diagquadratic",
             "linear"][kind]
    mu = np.array([X[Y == c].mean(0) for c in (1.0, 2.0)])
    if dtype == "linear":
        S = sum((X[Y == c] - mu[j]).T @ (X[Y == c] - mu[j])
                for j, c in enumerate((1.0, 2.0))) / (len(Y) - 2)
        ll = np.array([-0.5 * np.sum((Q - mu[j]) @ np.linalg.inv(S) *
                                      (Q - mu[j]), 1) for j in range(2)]).T
    elif dtype == "quadratic":
        ll = []
        for j, c in enumerate((1.0, 2.0)):
            S = np.cov(X[Y == c].T)
            ll.append(-0.5 * (np.log(np.linalg.det(S)) +
                              np.sum((Q - mu[j]) @ np.linalg.inv(S) *
                                     (Q - mu[j]), 1)))
        ll = np.array(ll).T
    else:
        if dtype == "diaglinear":
            var = np.array([np.var(X - mu[np.where(Y == 2, 1, 0)], 0)] * 2)
        else:
            var = np.array([X[Y == c].var(0) for c in (1.0, 2.0)])
        ll = np.array([(-0.5 * (np.log(var[j]) +
                                 (Q - mu[j]) ** 2 / var[j]).sum(1))
                       for j in range(2)]).T
    lab = np.where(ll[:, 0] >= ll[:, 1], 1.0, 2.0)
    opt = f",'DiscrimType','{dtype}'"
    if kind == 4:
        opt += ",'Gamma',0.1,'Delta',0.01,'Cost',[0 5;1 0],'ClassNames',[10 20]"
        lab = np.where(lab == 1, 10.0, 20.0)
    src = f"m=fitcdiscr({mat(X)},{mat(Y)}{opt}); y=predict(m,{mat(Q)});"
    case("D06", f"cdiscr-{dtype}-{i}", src, {"y": lab})

# ---- D07 ensemble predict + methods ----
for i in range(90):
    X, Y = clusters(25, 25, sep=4.0)
    Q, qlab = near_queries(k=2)
    kind = i % 6
    if kind == 0:
        opt = ",'Method','Bag','NumLearningCycles',10"
    elif kind == 1:
        opt = ",'Method','AdaBoostM1','NumLearningCycles',20,'LearnRate',0.5"
    elif kind == 2:
        opt = ",'Method','GentleBoost','NumLearningCycles',20"
    elif kind == 3:
        opt = ",'Method','LogitBoost','NumLearningCycles',20"
    elif kind == 4:
        opt = ",'Method','RUSBoost','NumLearningCycles',20"
    else:
        opt = ",'Method','Bag','NumLearningCycles',10"
    src = f"m=fitcensemble({mat(X)},{mat(Y)}{opt}); y=predict(m,{mat(Q)});"
    case("D07", f"cens-{kind}-{i}", src, {"y": qlab})

# ---- D08 GP classification predict + missing fitc* functions ----
for i in range(70):
    X, Y = clusters(15, 15, sep=4.0)
    Q, qlab = near_queries(k=1)
    kind = i % 5
    if kind == 0:
        src = f"m=fitcgp({mat(X)},{mat(Y)}); y=predict(m,{mat(Q)});"
    elif kind == 1:
        src = (f"m=fitcgp({mat(X)},{mat(Y)},'KernelFunction',"
               f"'squaredexponential','Standardize',1); y=predict(m,{mat(Q)});")
    elif kind == 2:
        src = f"m=fitcnet({mat(X)},{mat(Y)}); y=predict(m,{mat(Q)});"
    elif kind == 3:
        src = f"m=fitckernel({mat(X)},{mat(Y)}); y=predict(m,{mat(Q)});"
    else:
        src = f"m=fitclinear({mat(X)},{mat(Y)}); y=predict(m,{mat(Q)});"
    case("D08", f"cgp-missing{kind}-{i}", src, {"y": qlab})

# ---- D09 regression predict: rtree/rlinear + missing fitr* ----
for i in range(100):
    X, Y = clusters(20, 20, sep=4.0)
    kind = i % 6
    if kind == 0:
        Q, _ = near_queries(k=2)
        want = np.array([1.0, 1.0, 2.0, 2.0])
        src = (f"m=fitrtree({mat(X)},{mat(Y)},'MaxNumSplits',3); "
               f"y=predict(m,{mat(Q)});")
        case("D09", f"rtree-{i}", src, {"y": want}, tol=0.6)
    elif kind == 1:
        Xr = rng.normal(0, 1, (40, 2))
        yr = 2 * Xr[:, 0] - 3 * Xr[:, 1] + 1
        Q = rng.normal(0, 1, (4, 2))
        want = 2 * Q[:, 0] - 3 * Q[:, 1] + 1
        src = f"m=fitrlinear({mat(Xr)},{mat(yr)}); y=predict(m,{mat(Q)});"
        case("D09", f"rlinear-{i}", src, {"y": want}, tol=0.05)
    else:
        name = ["fitrensemble", "fitrsvm", "fitrgp", "fitrnet"][kind - 2]
        Q, _ = near_queries(k=1)
        want = np.array([1.0, 2.0])
        src = f"m={name}({mat(X)},{mat(Y)}); y=predict(m,{mat(Q)});"
        case("D09", f"{name}-{i}", src, {"y": want}, tol=0.6)

# ---- D10 loss / resubLoss / crossval / kfold forms ----
for i in range(90):
    X, Y = clusters(25, 25, sep=4.0)
    kind = i % 6
    if kind == 0:
        src = f"m=fitcknn({mat(X)},{mat(Y)}); y=resubLoss(m);"
        want = np.array([0.0])
    elif kind == 1:
        src = f"m=fitcknn({mat(X)},{mat(Y)}); y=loss(m,{mat(X)},{mat(Y)});"
        want = np.array([0.0])
    elif kind == 2:
        src = (f"m=fitcknn({mat(X)},{mat(Y)},'CrossVal','on','KFold',5); "
               f"y=kfoldLoss(m);")
        want = np.array([0.0])
    elif kind == 3:
        src = (f"m=fitcknn({mat(X)},{mat(Y)}); cv=crossval(m,'KFold',5); "
               f"y=kfoldLoss(cv);")
        want = np.array([0.0])
    elif kind == 4:
        src = (f"m=fitctree({mat(X)},{mat(Y)},'CrossVal','on','KFold',5); "
               f"y=kfoldLoss(m);")
        want = np.array([0.0])
    else:
        src = (f"m=fitcknn({mat(X)},{mat(Y)},'CrossVal','on','KFold',5); "
               f"y=kfoldPredict(m); ok=mean(y=={mat(Y)}); y=ok;")
        want = np.array([1.0])
    case("D10", f"loss-{kind}-{i}", src, {"y": want}, tol=0.05)

# ---- D11 cvpartition properties, methods, stratification ----
for i in range(90):
    kind = i % 6
    if kind == 0:
        n, k = 60, [3, 5, 10][i % 3]
        src = (f"c=cvpartition({n},'KFold',{k}); "
               f"y=[c.NumTestSets;sum(c.TestSize);sum(c.TrainSize)];")
        want = np.array([k, n, (k - 1) * n], dtype=float)
    elif kind == 1:
        src = ("c=cvpartition(60,'HoldOut',0.25); "
               "y=[c.NumTestSets;c.TestSize;c.TrainSize];")
        want = np.array([1.0, 15.0, 45.0])
    elif kind == 2:
        src = "c=cvpartition(20,'LeaveOut'); y=[c.NumTestSets;sum(c.TestSize)];"
        want = np.array([20.0, 20.0])
    elif kind == 3:
        src = ("c=cvpartition(60,'KFold',5); "
               "y=[sum(test(c,1));sum(training(c,1));"
               "sum(test(c,1)&training(c,1))];")
        want = np.array([12.0, 48.0, 0.0])
    elif kind == 4:
        src = "c=cvpartition(60,'KFold',5); c=repartition(c); y=c.NumTestSets;"
        want = np.array([5.0])
    else:
        grp = np.array([1.0] * 30 + [2.0] * 30)
        src = (f"g={mat(grp)}; c=cvpartition(g,'KFold',5); "
               f"y=[c.TestSize;sum(g(test(c,1))==1);"
               f"sum(g(test(c,1))==2)];")
        want = np.array([12.0] * 5 + [6.0, 6.0])
    case("D11", f"cvpart-{kind}-{i}", src, {"y": want})

# ---- D12 confusionmat / perfcurve + missing evaluation functions ----
for i in range(80):
    kind = i % 5
    if kind in (0, 1):
        n = int(rng.integers(30, 90))
        a = rng.integers(1, 4, n).astype(float)
        b = np.where(rng.random(n) < 0.7, a, rng.integers(1, 4, n))
        order = [1, 2, 3] if kind == 0 else [3, 1, 2]
        tbl = np.array([[np.sum((a == va) & (b == vb)) for vb in order]
                        for va in order], dtype=float)
        src = (f"y=confusionmat({mat(a)},{mat(b)},'Order',"
               f"[{order[0]} {order[1]} {order[2]}]);")
        case("D12", f"confusionmat-{kind}-{i}", src, {"y": tbl})
    elif kind == 2:
        n = 40
        lab = np.array([1.0] * 20 + [2.0] * 20)
        score = np.concatenate([rng.normal(0.3, 0.2, 20),
                                rng.normal(0.7, 0.2, 20)])
        pos, neg = score[lab == 2], score[lab == 1]
        auc = np.mean([(p > q) + 0.5 * (p == q) for p in pos for q in neg])
        src = (f"[xx,yy,tt,aa]=perfcurve({mat(lab)},{mat(score)},2); y=aa;")
        case("D12", f"perfcurve-{i}", src, {"y": np.array([auc])}, tol=1e-9)
    elif kind == 3:
        src = ("r=rocmetrics([1;1;2;2],[0.9 0.1;0.6 0.4;0.4 0.6;0.1 0.9],"
               "[1 2]); y=r.AUC;")
        case("D12", f"rocmetrics-{i}", src, {"y": np.array([1.0, 1.0])})
    else:
        src = ("cm=confusionchart([1;2;2],[1;1;2]); "
               "y=cm.NormalizedValues;")
        case("D12", f"confusionchart-{i}", src,
             {"y": np.array([[1.0, 0.0], [1.0, 1.0]])})

if __name__ == "__main__":
    by = Counter(c for c, *_ in MISMATCHES)
    print(f"cases={CASES} elements={ELEMENTS} mismatches={len(MISMATCHES)}")
    pref = Counter((c, "-".join(l.split("-")[:2]).split(":")[0].rstrip("0123456789"))
                   for c, l, *_ in MISMATCHES)
    for (cls, pf), cnt in sorted(pref.items()):
        print(cls, pf, cnt)
    for cls in sorted(by):
        print(cls, by[cls])
        ex = [m for m in MISMATCHES if m[0] == cls][:3]
        for _, label, got, want in ex:
            print("   ", label, "got", str(got)[:130], "want", str(want)[:130])
