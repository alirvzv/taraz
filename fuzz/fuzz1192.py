#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1192 differential fuzzer: unsupervised clustering + dimensionality
reduction (Lane 2).

Family choice, with coverage evidence: the last dedicated fuzz pass over
this surface was step 346 (kmeans/linkage/pca basics), ~846 steps ago;
recent families (supervised ML 1185, hypothesis tests 1178, distributions
1171, wavelet 1166, control 1159, finance 1153, optimization 1147, image
1140, geometry 1135, categorical 1130, table 1126, signal 1115, graph
1110, datetime 1105) do not cover it.  Supervised ML (1185) is the
neighbour, not this surface: here kmeans/kmedoids/dbscan/spectralcluster,
linkage/cluster/clusterdata/cophenet/inconsistent/optimalleaforder/
dendrogram, silhouette/evalclusters, pca/pcacov/pcares, ppca/factoran/
rotatefactors/canoncorr/barttest, mdscale/cmdscale/procrustes/tsne and
gmdistribution/fitgmdist, with their documented options and extra outputs.

Oracle-proven (closed form / SciPy in this script): Lloyd kmeans with
deterministic Start (sqeuclidean mean update, cityblock median update,
idx/C/sumd/D), separable-cluster partitions, dbscan core/border/noise
labelling, SciPy linkage heights and cluster cuts, cophenet correlation,
silhouette values, Calinski-Harabasz / Davies-Bouldin / mean-silhouette
criterion values for a given assignment, pca latent/explained/tsquared/mu
and |coeff|/|score| from the covariance eigendecomposition, pcares
residuals, canoncorr canonical correlations by whitening SVD, cmdscale
eigenvalues, procrustes d=0 on identical data, Gaussian-mixture pdf /
1-D cdf / posterior by closed form, mahal by covariance inverse.
Doc-assumed (documented MathWorks forms from memory, no live MATLAB here;
labelled in the note): kmeans 'Options'/'OnlinePhase'/'Display', Start
strings and k=[] with a Start matrix, kmedoids Algorithm/Start/Options
and the 6-output form, dbscan second output corepts, spectralcluster
'Distance'/'KNNGraphType'/'NumNeighbors'/'KernelScale'/
'LaplacianNormalization'/'ClusterMethod' and [idx,V,D], linkage
'savememory', evalclusters assignment-matrix form, addK and object
properties, pca 'Algorithm'/'Rows'/'VariableWeights'/'Economy' forms,
rotatefactors 'Maxit', canoncorr stats field names (Wilks etc.),
mdscale 'Start','random'/'Options'/'Weights', tsne options and loss
output, gmdistribution mu property and pdf/cdf/posterior/random/mahal/
cluster methods, fitgmdist 'Options'/'Start', fcm/subclust existence.
Not asserted: exact error text, tie-breaking, random-start label order
(partitions compared canonically), tsne/mdscale coordinates themselves
(only separation/stress invariants), plot handles.
"""
from collections import Counter

import numpy as np
from scipy.cluster.hierarchy import linkage as sp_linkage
from scipy.spatial.distance import pdist as sp_pdist, squareform
from scipy.stats import multivariate_normal, norm

import mr

SEED = 11921192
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


def run(cls, label, src):
    global CASES
    CASES += 1
    try:
        return mr.run_source(src).env
    except Exception as e:
        MISMATCHES.append((cls, label + " [error]", str(e)[:110], "no error"))
        return None


def case(cls, label, src, wants, tol=1e-8):
    env = run(cls, label, src)
    if env is None:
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


def canon(labels):
    labels = np.asarray(labels, dtype=float).ravel()
    out = np.empty_like(labels)
    seen = {}
    nxt = 1.0
    for i, v in enumerate(labels):
        if v == -1:
            out[i] = -1
            continue
        if v not in seen:
            seen[v] = nxt
            nxt += 1
        out[i] = seen[v]
    return out


def case_part(cls, label, src, want_labels, var="y"):
    env = run(cls, label, src)
    if env is None:
        return None
    v = env[var]
    got = np.asarray(v if isinstance(v, np.ndarray) else v.data, dtype=float)
    check(cls, label + ":partition", canon(got), canon(want_labels))
    return env


def blobs(k=2, n=12, d=2, sep=9.0, sd=0.7):
    centers = np.zeros((k, d))
    for j in range(k):
        centers[j, 0] = sep * j
        if d > 1:
            centers[j, 1] = sep * (j % 2)
    X = np.vstack([rng.normal(c, sd, (n, d)) for c in centers])
    Y = np.repeat(np.arange(1, k + 1, dtype=float), n)
    return X, Y, centers


# ---- D01 kmeans core vs Lloyd oracle (deterministic Start) ----
def lloyd(X, C0, dist):
    C = C0.copy()
    for _ in range(200):
        if dist == "sqeuclidean":
            D = ((X[:, None, :] - C[None, :, :]) ** 2).sum(2)
        else:
            D = np.abs(X[:, None, :] - C[None, :, :]).sum(2)
        idx = D.argmin(1)
        Cn = C.copy()
        for j in range(len(C)):
            pts = X[idx == j]
            if len(pts):
                Cn[j] = pts.mean(0) if dist == "sqeuclidean" else np.median(pts, 0)
        if np.allclose(Cn, C):
            C = Cn
            break
        C = Cn
    if dist == "sqeuclidean":
        D = ((X[:, None, :] - C[None, :, :]) ** 2).sum(2)
    else:
        D = np.abs(X[:, None, :] - C[None, :, :]).sum(2)
    idx = D.argmin(1)
    sumd = np.array([D[idx == j, j].sum() for j in range(len(C))])
    return idx + 1.0, C, sumd, D


for i in range(180):
    k = 2 + (i % 2)
    dist = "sqeuclidean" if i % 3 else "cityblock"
    X, Y, centers = blobs(k=k, n=10, d=2 + (i % 2))
    C0 = centers + rng.normal(0, 0.3, centers.shape)
    idx, C, sumd, D = lloyd(X, C0, dist)
    src = (f"[idx,C,sumd,D]=kmeans({mat(X)},{k},'Distance','{dist}',"
           f"'Start',{mat(C0)}); y=[idx;C(:);sumd;D(:)];")
    want = np.concatenate([idx, C.ravel(order="F"), sumd, D.ravel(order="F")])
    case("D01", f"kmeans-core-{dist}-{i}", src, {"y": want}, tol=1e-7)

# ---- D02 kmeans documented forms ----
for i in range(160):
    kind = i % 8
    X, Y, centers = blobs(k=2, n=12, d=2)
    # directional clusters: cosine/correlation separate by direction
    Xd = np.vstack([rng.normal([20, 1], 0.7, (12, 2)),
                    rng.normal([1, 20], 0.7, (12, 2))])
    Cd = np.array([[20.0, 1.0], [1.0, 20.0]])
    if kind == 0:
        src = (f"y=kmeans({mat(Xd)},2,'Distance','cosine',"
               f"'Start',{mat(Cd)});")
        case_part("D02", f"kmeans-cosine-{i}", src, Y)
    elif kind == 1:
        src = (f"y=kmeans({mat(Xd)},2,'Distance','correlation',"
               f"'Start',{mat(Cd)});")
        case_part("D02", f"kmeans-correlation-{i}", src, Y)
    elif kind == 2:
        # hamming is for binary data: two codewords with rare flips
        Xb = np.vstack([(rng.random((12, 6)) < 0.1).astype(float),
                        (rng.random((12, 6)) < 0.9).astype(float)])
        src = (f"y=kmeans({mat(Xb)},2,'Distance','hamming',"
               f"'Start',[0 0 0 0 0 0;1 1 1 1 1 1]);")
        case_part("D02", f"kmeans-hamming-{i}", src, Y)
    elif kind == 3:
        src = (f"y=kmeans({mat(X)},2,'Options',statset('MaxIter',100),"
               f"'Start',{mat(centers)});")
        case_part("D02", f"kmeans-Options-{i}", src, Y)
    elif kind == 4:
        opt = "'OnlinePhase','off'" if (i // 8) % 2 else "'Display','off'"
        src = f"y=kmeans({mat(X)},2,{opt},'Start',{mat(centers)});"
        case_part("D02", f"kmeans-{opt.split(chr(39))[1]}-{i}", src, Y)
    elif kind == 5:
        s = ["plus", "sample", "uniform", "cluster"][(i // 8) % 4]
        src = f"y=kmeans({mat(X)},2,'Start','{s}');"
        case_part("D02", f"kmeans-Start-{s}-{i}", src, Y)
    elif kind == 6:
        src = f"y=kmeans({mat(X)},[],'Start',{mat(centers)});"
        case_part("D02", f"kmeans-emptyk-{i}", src, Y)
    else:
        src = (f"y=kmeans({mat(X)},2,'EmptyAction','singleton',"
               f"'Start',{mat(np.vstack([centers[0], centers[0]]))});")
        case_part("D02", f"kmeans-EmptyAction-{i}", src, Y)

# ---- D03 kmedoids ----
for i in range(120):
    kind = i % 6
    X, Y, centers = blobs(k=2, n=12, d=2)
    if kind == 0:
        src = f"[idx,C,sumd,D,midx,info]=kmedoids({mat(X)},2); y=[idx;midx(:)];"
        env = run("D03", f"kmedoids-6out-{i}", src)
        if env is not None:
            v = env["y"]
            got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                             dtype=float).ravel()
            check("D03", f"kmedoids-6out-{i}:partition",
                  canon(got[:len(Y)]), canon(Y))
            check("D03", f"kmedoids-6out-{i}:midx-in-range",
                  np.all((got[len(Y):] >= 1) & (got[len(Y):] <= len(X))),
                  np.array([1.0]))
    elif kind == 1:
        alg = ["pam", "clara", "small", "large"][(i // 6) % 4]
        src = f"y=kmedoids({mat(X)},2,'Algorithm','{alg}');"
        case_part("D03", f"kmedoids-Algorithm-{alg}-{i}", src, Y)
    elif kind == 2:
        src = f"y=kmedoids({mat(X)},2,'Start',[1;{len(X)}]);"
        case_part("D03", f"kmedoids-StartIdx-{i}", src, Y)
    elif kind == 3:
        src = f"y=kmedoids({mat(X)},2,'Start',{mat(centers)});"
        case_part("D03", f"kmedoids-StartMat-{i}", src, Y)
    elif kind == 4:
        src = (f"y=kmedoids({mat(X)},2,'Options',statset('MaxIter',100),"
               f"'Replicates',2);")
        case_part("D03", f"kmedoids-Options-{i}", src, Y)
    else:
        dist = ["cityblock", "cosine", "correlation"][(i // 6) % 3]
        Xd = np.vstack([rng.normal([20, 1], 0.7, (12, 2)),
                        rng.normal([1, 20], 0.7, (12, 2))])
        src = f"y=kmedoids({mat(Xd)},2,'Distance','{dist}');"
        case_part("D03", f"kmedoids-Distance-{dist}-{i}", src, Y)

# ---- D04 dbscan ----
def dbscan_oracle(X, eps, minpts, metric="euclidean"):
    n = len(X)
    if metric == "cityblock":
        Dm = np.abs(X[:, None, :] - X[None, :, :]).sum(2)
    else:
        Dm = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(2))
    neigh = [np.where(Dm[i] <= eps)[0] for i in range(n)]
    core = np.array([len(neigh[i]) >= minpts for i in range(n)])
    idx = np.full(n, -1.0)
    cur = 0
    for i in range(n):
        if idx[i] != -1 or not core[i]:
            continue
        cur += 1
        stack = [i]
        idx[i] = cur
        while stack:
            j = stack.pop()
            for m in neigh[j]:
                if idx[m] == -1:
                    idx[m] = cur
                    if core[m]:
                        stack.append(m)
    return idx, core.astype(float)


for i in range(120):
    kind = i % 4
    X, Y, centers = blobs(k=2, n=12, d=2, sd=0.5)
    X = np.vstack([X, [[40.0, 40.0], [-30.0, 25.0]]])  # noise points
    want, core = dbscan_oracle(X, 2.0, 3)
    if kind == 0:
        case_part("D04", f"dbscan-core-{i}",
                  f"y=dbscan({mat(X)},2,3);", want)
    elif kind == 1:
        want_c, core_c = dbscan_oracle(X, 2.5, 3, "cityblock")
        case_part("D04", f"dbscan-cityblock-{i}",
                  f"y=dbscan({mat(X)},2.5,3,'Distance','cityblock');", want_c)
    elif kind == 2:
        src = f"[idx,corepts]=dbscan({mat(X)},2,3); y=[idx;corepts(:)];"
        env = run("D04", f"dbscan-corepts-{i}", src)
        if env is not None:
            v = env["y"]
            got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                             dtype=float).ravel()
            check("D04", f"dbscan-corepts-{i}:partition",
                  canon(got[:len(want)]), canon(want))
            check("D04", f"dbscan-corepts-{i}:core",
                  got[len(want):], core)
    else:
        Dm = squareform(sp_pdist(X))
        src = f"y=dbscan({mat(Dm)},2,3,'Distance','precomputed');"
        case_part("D04", f"dbscan-precomputed-{i}", src, want)

# ---- D05 spectralcluster documented forms ----
for i in range(100):
    kind = i % 5
    X, Y, centers = blobs(k=2, n=12, d=2)
    if kind == 0:
        src = f"y=spectralcluster({mat(X)},2);"
        case_part("D05", f"spectral-core-{i}", src, Y)
    elif kind == 1:
        src = (f"y=spectralcluster({mat(X)},2,'Distance','knn',"
               f"'KNNGraphType','mutual','NumNeighbors',4);")
        case_part("D05", f"spectral-knn-{i}", src, Y)
    elif kind == 2:
        src = (f"y=spectralcluster({mat(X)},2,'Distance','epsilon',"
               f"'KernelScale',2);")
        case_part("D05", f"spectral-epsilon-{i}", src, Y)
    elif kind == 3:
        src = (f"y=spectralcluster({mat(X)},2,"
               f"'LaplacianNormalization','randomwalk',"
               f"'ClusterMethod','kmedoids');")
        case_part("D05", f"spectral-laplacian-{i}", src, Y)
    else:
        src = f"[idx,V,D]=spectralcluster({mat(X)},2); y=[idx;D(:)];"
        env = run("D05", f"spectral-3out-{i}", src)
        if env is not None:
            v = env["y"]
            got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                             dtype=float).ravel()
            check("D05", f"spectral-3out-{i}:partition",
                  canon(got[:len(Y)]), canon(Y))

# ---- D06 linkage family vs SciPy ----
for i in range(180):
    kind = i % 6
    n = 9
    X = rng.normal(0, 3, (n, 2))
    if kind == 0:
        meth = ["single", "complete", "average", "weighted",
                "centroid", "median"][(i // 6) % 6]
        Z = sp_linkage(X, method=meth)
        Z = Z[:, :3].copy(); Z[:, 0] += 1; Z[:, 1] += 1  # MATLAB: 1-based, no count column
        src = f"y=linkage({mat(X)},'{meth}');"
        case("D06", f"linkage-{meth}-{i}", src, {"y": Z}, tol=1e-7)
    elif kind == 1:
        Z = sp_linkage(X, method="average")
        from scipy.cluster.hierarchy import fcluster
        want = fcluster(Z, t=3, criterion="maxclust").astype(float)
        src = f"y=cluster(linkage({mat(X)},'average'),'maxclust',3);"
        case_part("D06", f"cluster-maxclust-{i}", src, want)
    elif kind == 2:
        Z = sp_linkage(X, method="complete")
        from scipy.cluster.hierarchy import fcluster
        cut = float(np.median(Z[:, 2]))
        want = fcluster(Z, t=cut, criterion="distance").astype(float)
        src = (f"y=cluster(linkage({mat(X)},'complete'),'Cutoff',{fmt(cut)},"
               f"'Criterion','distance');")
        case_part("D06", f"cluster-cutoff-{i}", src, want)
    elif kind == 3:
        Z = sp_linkage(X, method="average")
        from scipy.cluster.hierarchy import cophenet as sp_coph
        coph, _ = sp_coph(Z, sp_pdist(X))
        src = f"y=cophenet(linkage({mat(X)},'average'),pdist({mat(X)}));"
        case("D06", f"cophenet-{i}", src, {"y": np.array([coph])}, tol=1e-8)
    elif kind == 4:
        sub = (i // 6) % 3
        if sub == 0:
            src = (f"y=clusterdata({mat(X)},'Linkage','ward',"
                   f"'MaxClust',3);")
            Z = sp_linkage(X, method="ward")
            from scipy.cluster.hierarchy import fcluster
            want = fcluster(Z, t=3, criterion="maxclust").astype(float)
            case_part("D06", f"clusterdata-ward-{i}", src, want)
        elif sub == 1:
            src = f"y=linkage({mat(X)},'ward','euclidean','savememory','on');"
            env = run("D06", f"linkage-savememory-{i}", src)
            if env is not None:
                v = env["y"]
                got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                                 dtype=float)
                check("D06", f"linkage-savememory-{i}:shape",
                      np.array(got.shape, dtype=float),
                      np.array([n - 1, 3], dtype=float))
        else:
            src = (f"[H,T,outperm]=dendrogram(linkage({mat(X)},'average'));"
                   f" y=[numel(T);sort(outperm(:))];")
            case("D06", f"dendrogram-{i}", src,
                 {"y": np.concatenate([[n], np.arange(1, n + 1.0)])})
    else:
        sub = (i // 6) % 2
        if sub == 0:
            from scipy.cluster.hierarchy import inconsistent as sp_inc
            Z = sp_linkage(X, method="average")
            want = sp_inc(Z, d=2)
            src = f"y=inconsistent(linkage({mat(X)},'average'),2);"
            case("D06", f"inconsistent-{i}", src, {"y": want}, tol=1e-7)
        else:
            src = (f"y=optimalleaforder(linkage({mat(X)},'average'),"
                   f"pdist({mat(X)}));")
            env = run("D06", f"optimalleaforder-{i}", src)
            if env is not None:
                v = env["y"]
                got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                                 dtype=float).ravel()
                check("D06", f"optimalleaforder-{i}:perm",
                      np.sort(got), np.arange(1, n + 1.0))

# ---- D07 silhouette / evalclusters ----
def silhouette_oracle(X, labels, metric="euclidean"):
    if metric == "cityblock":
        Dm = np.abs(X[:, None, :] - X[None, :, :]).sum(2)
    elif metric == "cosine":
        Xn = X / np.linalg.norm(X, axis=1, keepdims=True)
        Dm = 1 - Xn @ Xn.T
    else:
        Dm = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(2))
    s = np.zeros(len(X))
    for i in range(len(X)):
        same = labels == labels[i]
        same[i] = False
        a = Dm[i, same].mean() if same.any() else 0.0
        b = min(Dm[i, labels == c].mean()
                for c in np.unique(labels) if c != labels[i])
        s[i] = (b - a) / max(a, b)
    return s


def ch_oracle(X, labels):
    n, k = len(X), len(np.unique(labels))
    mu = X.mean(0)
    between = sum((labels == c).sum() * np.sum((X[labels == c].mean(0) - mu) ** 2)
                  for c in np.unique(labels))
    within = sum(np.sum((X[labels == c] - X[labels == c].mean(0)) ** 2)
                 for c in np.unique(labels))
    return (between / (k - 1)) / (within / (n - k))


def db_oracle(X, labels):
    cents = {c: X[labels == c].mean(0) for c in np.unique(labels)}
    scat = {c: np.linalg.norm(X[labels == c] - cents[c], axis=1).mean()
            for c in cents}
    vals = []
    for c in cents:
        vals.append(max((scat[c] + scat[d]) /
                        np.linalg.norm(cents[c] - cents[d])
                        for d in cents if d != c))
    return float(np.mean(vals))


for i in range(140):
    kind = i % 7
    X, Y, centers = blobs(k=2, n=12, d=2)
    if kind == 0:
        src = f"y=silhouette({mat(X)},{mat(Y)});"
        case("D07", f"silhouette-{i}", src,
             {"y": silhouette_oracle(X, Y)}, tol=1e-8)
    elif kind == 1:
        dist = "cityblock" if (i // 7) % 2 else "cosine"
        Xp = X + 20.0
        src = f"y=silhouette({mat(Xp)},{mat(Y)},'{dist}');"
        case("D07", f"silhouette-{dist}-{i}", src,
             {"y": silhouette_oracle(Xp, Y, dist)}, tol=1e-8)
    elif kind == 2:
        # assignment-matrix form: two candidate clusterings
        bad = Y.copy()
        bad[:6] = 2
        crit = ["silhouette", "CalinskiHarabasz",
                "DaviesBouldin"][(i // 7) % 3]
        if crit == "silhouette":
            want = [silhouette_oracle(X, Y).mean(),
                    silhouette_oracle(X, bad).mean()]
        elif crit == "CalinskiHarabasz":
            want = [ch_oracle(X, Y), ch_oracle(X, bad)]
        else:
            want = [db_oracle(X, Y), db_oracle(X, bad)]
        src = (f"eva=evalclusters({mat(X)},[{mat(Y.T)};{mat(bad.T)}]',"
               f"'{crit}'); y=eva.CriterionValues;")
        case("D07", f"evalclusters-matrix-{crit}-{i}", src,
             {"y": np.array(want)}, tol=1e-6)
    elif kind == 3:
        crit = ["silhouette", "CalinskiHarabasz", "DaviesBouldin",
                "gap"][(i // 7) % 4]
        src = (f"eva=evalclusters({mat(X)},'kmeans','{crit}',"
               f"'KList',2:4); y=[eva.OptimalK;eva.InspectedK(:)];")
        case("D07", f"evalclusters-kmeans-{crit}-{i}", src,
             {"y": np.array([2.0, 2, 3, 4])})
    elif kind == 4:
        crit = ["silhouette", "DaviesBouldin"][(i // 7) % 2]
        src = (f"eva=evalclusters({mat(X)},'linkage','{crit}',"
               f"'KList',2:4); y=eva.CriterionValues;")
        env = run("D07", f"evalclusters-linkage-{crit}-{i}", src)
        if env is not None:
            v = env["y"]
            got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                             dtype=float).ravel()
            # criterion must actually vary with k on this data
            check("D07", f"evalclusters-linkage-{crit}-{i}:varies",
                  np.array([float(np.ptp(got) > 1e-9)]), np.array([1.0]))
    elif kind == 5:
        src = (f"eva=evalclusters({mat(X)},'kmeans','silhouette',"
               f"'KList',2:3); eva=addK(eva,4);"
               f" y=[eva.InspectedK(:);eva.NumObservations];")
        case("D07", f"evalclusters-addK-{i}", src,
             {"y": np.array([2.0, 3, 4, len(X)])})
    else:
        src = (f"eva=evalclusters({mat(X)},'gmdistribution',"
               f"'CalinskiHarabasz','KList',2:3);"
               f" y=[eva.OptimalK;numel(eva.OptimalY)];")
        case("D07", f"evalclusters-gm-{i}", src,
             {"y": np.array([2.0, len(X)])})

# ---- D08 pca family ----
for i in range(160):
    kind = i % 8
    n, d = 30, 3
    A = rng.normal(0, 1, (d, d))
    X = rng.normal(0, 1, (n, d)) @ A + rng.normal(0, 2, d)
    mu = X.mean(0)
    Xc = X - mu
    covm = np.cov(X, rowvar=False)
    evals, evecs = np.linalg.eigh(covm)
    order = np.argsort(evals)[::-1]
    latent, coeff = evals[order], evecs[:, order]
    score = Xc @ coeff
    explained = 100 * latent / latent.sum()
    tsq = np.sum(score ** 2 / latent, axis=1)
    if kind == 0:
        src = (f"[c,s,l,t,e,m]=pca({mat(X)});"
               f" y=[l;t;e;m(:)];")
        case("D08", f"pca-core-{i}", src,
             {"y": np.concatenate([latent, tsq, explained, mu])}, tol=1e-7)
    elif kind == 1:
        src = f"[c,s,l]=pca({mat(X)}); y=[abs(c(:));abs(s(:))];"
        case("D08", f"pca-coeff-score-{i}", src,
             {"y": np.concatenate([np.abs(coeff).ravel(order="F"),
                                   np.abs(score).ravel(order="F")])}, tol=1e-7)
    elif kind == 2:
        src = (f"[c,s,l,t,e,m]=pca({mat(X)},'NumComponents',2);"
               f" y=[size(c,2);size(s,2);numel(l);numel(e);l];")
        case("D08", f"pca-NumComponents-{i}", src,
             {"y": np.concatenate([[2, 2, 2, 2], latent[:2]])}, tol=1e-7)
    elif kind == 3:
        cov0 = X.T @ X / (n - 1)
        ev0 = np.sort(np.linalg.eigvalsh(cov0))[::-1]
        src = f"[c,s,l]=pca({mat(X)},'Centered',false); y=l;"
        case("D08", f"pca-Centered-{i}", src, {"y": ev0}, tol=1e-7)
    elif kind == 4:
        alg = ["eig", "svd", "als"][(i // 8) % 3]
        src = f"[c,s,l]=pca({mat(X)},'Algorithm','{alg}'); y=l;"
        case("D08", f"pca-Algorithm-{alg}-{i}", src,
             {"y": latent}, tol=1e-6)
    elif kind == 5:
        w = np.array([1.0, 2.0, 0.5])
        Xw = Xc * np.sqrt(w)
        evw = np.sort(np.linalg.eigvalsh(np.cov(Xw, rowvar=False)))[::-1]
        src = (f"[c,s,l]=pca({mat(X)},'VariableWeights',"
               f"{mat(w.T)}); y=l;")
        case("D08", f"pca-VariableWeights-{i}", src, {"y": evw}, tol=1e-6)
    elif kind == 6:
        Xn = X.copy()
        Xn[0, 0] = np.nan
        Xn[1, 1] = np.nan
        rows = "complete" if (i // 8) % 2 else "pairwise"
        if rows == "complete":
            keep = ~np.isnan(Xn).any(1)
            evr = np.sort(np.linalg.eigvalsh(
                np.cov(Xn[keep], rowvar=False)))[::-1]
        else:
            # pairwise covariance oracle
            C = np.zeros((d, d))
            for a in range(d):
                for b in range(d):
                    ok = ~np.isnan(Xn[:, a]) & ~np.isnan(Xn[:, b])
                    C[a, b] = np.cov(Xn[ok, a], Xn[ok, b])[0, 1]
            if np.linalg.eigvalsh(C).min() < 0:
                # pairwise covariance not PSD: MATLAB also refuses;
                # fall back to the complete-rows form for this case
                rows = "complete"
                keep = ~np.isnan(Xn).any(1)
                evr = np.sort(np.linalg.eigvalsh(
                    np.cov(Xn[keep], rowvar=False)))[::-1]
            else:
                evr = np.sort(np.linalg.eigvalsh(C))[::-1]
        src = (f"X={mat(X)}; X(1,1)=NaN; X(2,2)=NaN;"
               f" [c,s,l]=pca(X,'Rows','{rows}'); y=l;")
        case("D08", f"pca-Rows-{rows}-{i}", src, {"y": evr}, tol=1e-6)
    else:
        sub = (i // 8) % 3
        if sub == 0:
            src = f"[c,l,e]=pcacov(cov({mat(X)})); y=[l;e];"
            case("D08", f"pcacov-{i}", src,
                 {"y": np.concatenate([latent, explained])}, tol=1e-7)
        elif sub == 1:
            resid = Xc - np.outer(score[:, 0], coeff[:, 0])
            src = f"y=pcares({mat(X)},1);"
            case("D08", f"pcares-{i}", src, {"y": resid}, tol=1e-7)
        else:
            src = (f"[c,s,l]=pca({mat(X)},'Economy',false);"
                   f" y=[size(c);l];")
            case("D08", f"pca-Economy-{i}", src,
                 {"y": np.concatenate([[d, d], latent])}, tol=1e-7)

# ---- D09 ppca / factoran / rotatefactors / canoncorr / barttest ----
for i in range(120):
    kind = i % 6
    n, d = 40, 3
    X = rng.normal(0, 1, (n, d)) @ rng.normal(0, 1, (d, d)) + 3
    if kind == 0:
        src = (f"[c,s,pcv,mu,v,S]=ppca({mat(X)},2);"
               f" y=[numel(pcv);mu(:)];")
        case("D09", f"ppca-outs-{i}", src,
             {"y": np.concatenate([[2.0], X.mean(0)])}, tol=1e-6)
    elif kind == 1:
        Xn = X.copy()
        Xn[0, 0] = np.nan
        src = (f"X={mat(X)}; X(1,1)=NaN;"
               f" [c,s,pcv,mu]=ppca(X,2); y=[numel(pcv);mu(:)];")
        case("D09", f"ppca-NaN-{i}", src,
             {"y": np.concatenate([[2.0], np.nanmean(Xn, 0)])}, tol=1e-4)
    elif kind == 2:
        rot = ["varimax", "promax", "none"][(i // 6) % 3]
        src = (f"[lam,psi,T,stats,F]=factoran({mat(X)},1,'Rotate','{rot}',"
               f"'Scores','regression'); y=[size(lam);size(F)];")
        case("D09", f"factoran-{rot}-{i}", src,
             {"y": np.array([d, 1, n, 1], dtype=float)})
    elif kind == 3:
        meth = ["varimax", "quartimax", "equamax", "promax"][(i // 6) % 4]
        L = rng.normal(0, 1, (6, 2))
        src = (f"y=rotatefactors({mat(L)},'Method','{meth}',"
               f"'Maxit',100,'RelTol',1e-8);")
        env = run("D09", f"rotatefactors-{meth}-{i}", src)
        if env is not None:
            v = env["y"]
            got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                             dtype=float)
            # orthogonal rotation preserves row communalities (not promax)
            if meth != "promax":
                check("D09", f"rotatefactors-{meth}-{i}:communality",
                      np.sum(got ** 2, 1), np.sum(L ** 2, 1), tol=1e-6)
    elif kind == 4:
        Y2 = X @ rng.normal(0, 1, (d, 2)) + rng.normal(0, 0.3, (n, 2))
        # canonical correlations by whitening
        def white(M):
            Mc = M - M.mean(0)
            ev, evec = np.linalg.eigh(np.cov(M, rowvar=False))
            return Mc @ (evec @ np.diag(ev ** -0.5) @ evec.T) / np.sqrt(n - 1)
        r = np.linalg.svd(white(X).T @ white(Y2), compute_uv=False)
        src = (f"[a,b,rr,u,v,stats]=canoncorr({mat(X)},{mat(Y2)});"
               f" y=[rr(:);stats.Wilks(:)];")
        case("D09", f"canoncorr-{i}", src,
             {"y": np.concatenate([r, [np.prod(1 - r ** 2)]])}, tol=1e-6)
    else:
        src = (f"[ndim,prob,chisq]=barttest({mat(X)},0.05);"
               f" y=[numel(prob);numel(chisq);ndim>=0];")
        case("D09", f"barttest-{i}", src,
             {"y": np.array([d, d, 1], dtype=float)})

# ---- D10 mdscale / cmdscale / procrustes / tsne ----
for i in range(120):
    kind = i % 6
    X, Y, centers = blobs(k=2, n=10, d=2, sd=0.8)
    Dm = squareform(sp_pdist(X))
    if kind == 0:
        crit = ["stress", "sstress", "metricstress",
                "sammon"][(i // 6) % 4]
        src = (f"[yy,stress]=mdscale({mat(Dm)},2,'Criterion','{crit}');"
               f" y=stress;")
        env = run("D10", f"mdscale-{crit}-{i}", src)
        if env is not None:
            v = env["y"]
            got = float(np.asarray(v if isinstance(v, np.ndarray)
                                   else v.data).ravel()[0])
            check("D10", f"mdscale-{crit}-{i}:stress-small",
                  np.array([float(got < 0.05)]), np.array([1.0]))
    elif kind == 1:
        sub = (i // 6) % 3
        if sub == 0:
            src = f"y=mdscale({mat(Dm)},2,'Start','random'); y=size(y);"
        elif sub == 1:
            src = (f"y=mdscale({mat(Dm)},2,'Options',"
                   f"statset('MaxIter',50)); y=size(y);")
        else:
            src = (f"[yy,stress,disp]=mdscale({mat(Dm)},2,'Weights',"
                   f"ones({len(X)}));"
                   f" y=[size(yy,1);size(yy,2);stress<0.05];")
        case("D10", f"mdscale-forms-{sub}-{i}", src,
             {"y": np.array([len(X), 2.0] if sub < 2 else
                            [len(X), 2.0, 1.0])})
    elif kind == 2:
        # cmdscale eigenvalues of double-centred -D^2/2
        n = len(X)
        H = np.eye(n) - np.ones((n, n)) / n
        B = -0.5 * H @ (Dm ** 2) @ H
        ev = np.sort(np.linalg.eigvalsh(B))[::-1]
        src = f"[yy,e]=cmdscale({mat(Dm)}); y=e;"
        case("D10", f"cmdscale-{i}", src, {"y": ev}, tol=1e-6)
    elif kind == 3:
        theta = rng.uniform(0, 2 * np.pi)
        R = np.array([[np.cos(theta), -np.sin(theta)],
                      [np.sin(theta), np.cos(theta)]])
        Y2 = 2.5 * (X @ R) + np.array([7.0, -3.0])
        src = (f"[dd,Z,tr]=procrustes({mat(X)},{mat(Y2)});"
               f" y=[dd;tr.b;max(max(abs(Z-{mat(X)})))];")
        case("D10", f"procrustes-{i}", src,
             {"y": np.array([0.0, 0.4, 0.0])}, tol=1e-6)
    elif kind == 4:
        src = (f"[yy,loss]=tsne({mat(X)},'Perplexity',5,"
               f"'NumDimensions',2);"
               f" y=[size(yy,1);size(yy,2);loss>=0];")
        case("D10", f"tsne-loss-{i}", src,
             {"y": np.array([len(X), 2.0, 1.0])})
    else:
        opt = ["'Distance','cityblock'", "'Standardize',true",
               "'Algorithm','exact'", "'LearnRate',100",
               "'Exaggeration',4",
               "'Options',statset('MaxIter',100)"][(i // 6) % 6]
        src = f"yy=tsne({mat(X)},'Perplexity',5,{opt}); y=size(yy);"
        case("D10", f"tsne-opt-{(i // 6) % 6}-{i}", src,
             {"y": np.array([len(X), 2.0])})

# ---- D11 gmdistribution / fitgmdist ----
for i in range(140):
    kind = i % 7
    X, Y, centers = blobs(k=2, n=15, d=2)
    mu = np.array([[0.0, 0.0], [9.0, 9.0]])
    sig = np.array([[[1.0, 0.2], [0.2, 1.5]], [[2.0, 0.0], [0.0, 1.0]]])
    p = np.array([0.4, 0.6])
    gm_src = (f"gm=gmdistribution({mat(mu)},cat(3,{mat(sig[0])},"
              f"{mat(sig[1])}),{mat(p.T)});")
    Q = rng.normal(4, 3, (4, 2))
    if kind == 0:
        want = sum(p[j] * multivariate_normal.pdf(Q, mu[j], sig[j])
                   for j in range(2))
        src = gm_src + f" y=pdf(gm,{mat(Q)});"
        case("D11", f"gm-pdf-{i}", src, {"y": want}, tol=1e-9)
    elif kind == 1:
        comp = np.column_stack([p[j] * multivariate_normal.pdf(Q, mu[j], sig[j])
                                for j in range(2)])
        want = comp / comp.sum(1, keepdims=True)
        src = gm_src + f" y=posterior(gm,{mat(Q)});"
        case("D11", f"gm-posterior-{i}", src, {"y": want}, tol=1e-9)
    elif kind == 2:
        # 1-D cdf + cluster outputs
        src = ("gm=gmdistribution([0;9],cat(3,1,4),[0.4 0.6]);"
               f" y=[cdf(gm,{fmt(Q[0, 0])});cluster(gm,[0;9])];")
        want = np.array([0.4 * norm.cdf(Q[0, 0], 0, 1) +
                         0.6 * norm.cdf(Q[0, 0], 9, 2), 1, 2])
        case("D11", f"gm-cdf-cluster-{i}", src, {"y": want}, tol=1e-9)
    elif kind == 3:
        src = gm_src + " y=[gm.mu(:);gm.NumComponents;gm.NumVariables];"
        case("D11", f"gm-props-{i}", src,
             {"y": np.concatenate([mu.ravel(order="F"), [2, 2]])}, tol=1e-9)
    elif kind == 4:
        # mahal: squared Mahalanobis to each component
        want = np.column_stack([
            np.sum((Q - mu[j]) @ np.linalg.inv(sig[j]) * (Q - mu[j]), 1)
            for j in range(2)])
        src = gm_src + f" y=mahal(gm,{mat(Q)});"
        case("D11", f"gm-mahal-{i}", src, {"y": want}, tol=1e-8)
    elif kind == 5:
        opt = ["'CovarianceType','diagonal'",
               "'SharedCovariance',true",
               "'RegularizationValue',0.1",
               "'Options',statset('MaxIter',100)",
               "'Replicates',2"][(i // 7) % 5]
        src = (f"gm=fitgmdist({mat(X)},2,{opt});"
               f" y=sort(gm.ComponentProportion);")
        case("D11", f"fitgmdist-opt-{(i // 7) % 5}-{i}", src,
             {"y": np.array([0.5, 0.5])}, tol=0.05)
    else:
        src = (f"gm=fitgmdist({mat(X)},2);"
               f" [idx,nlogl,P,logpdf]=cluster(gm,{mat(X)});"
               f" y=[idx;nlogl-gm.NegativeLogLikelihood];")
        env = run("D11", f"fitgmdist-cluster4-{i}", src)
        if env is not None:
            v = env["y"]
            got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                             dtype=float).ravel()
            check("D11", f"fitgmdist-cluster4-{i}:partition",
                  canon(got[:len(Y)]), canon(Y))
            check("D11", f"fitgmdist-cluster4-{i}:nlogl",
                  got[len(Y):], np.array([0.0]), tol=1e-6)

# ---- D12 documented names / object surface ----
for i in range(60):
    kind = i % 6
    X, Y, centers = blobs(k=2, n=12, d=2)
    if kind == 0:
        src = f"[centers,U]=fcm({mat(X)},2); y=size(centers);"
        case("D12", f"fcm-{i}", src, {"y": np.array([2.0, 2.0])})
    elif kind == 1:
        src = f"y=subclust({mat(X)},0.5); y=size(y,2);"
        case("D12", f"subclust-{i}", src, {"y": np.array([2.0])})
    elif kind == 2:
        src = (f"gm=fitgmdist({mat(X)},2);"
               f" y=[gm.Converged;gm.NumIterations>0;gm.AIC;gm.BIC];")
        env = run("D12", f"gm-fitprops-{i}", src)
        if env is not None:
            v = env["y"]
            got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                             dtype=float).ravel()
            check("D12", f"gm-fitprops-{i}:converged",
                  got[:2], np.array([1.0, 1.0]))
            check("D12", f"gm-fitprops-{i}:bic-gt-aic",
                  np.array([float(got[3] > got[2])]), np.array([1.0]))
    elif kind == 3:
        src = (f"eva=evalclusters({mat(X)},'kmeans','silhouette',"
               f"'KList',2:3); y=[eva.NumObservations;"
               f"numel(eva.OptimalY);eva.OptimalK];")
        case("D12", f"evalclusters-props-{i}", src,
             {"y": np.array([len(X), len(X), 2.0], dtype=float)})
    elif kind == 4:
        src = f"y=random(gmdistribution([0;9],cat(3,1,1),[0.5 0.5]),5); y=size(y);"
        case("D12", f"gm-random-{i}", src, {"y": np.array([5.0, 1.0])})
    else:
        src = (f"[idx,C,sumd,D]=kmeans({mat(X)},2,'Start',{mat(centers)});"
               f" y=[sum(sumd);sum(D(:))];")
        env = run("D12", f"kmeans-sumd-consistency-{i}", src)
        if env is not None:
            v = env["y"]
            got = np.asarray(v if isinstance(v, np.ndarray) else v.data,
                             dtype=float).ravel()
            check("D12", f"kmeans-sumd-consistency-{i}:positive",
                  np.array([float(got[0] > 0 and got[1] > got[0])]),
                  np.array([1.0]))

if __name__ == "__main__":
    by = Counter(c for c, *_ in MISMATCHES)
    print(f"cases={CASES} elements={ELEMENTS} mismatches={len(MISMATCHES)}")
    pref = Counter((c, "-".join(l.split("-")[:2]).split(":")[0].rstrip("0123456789"))
                   for c, l, *_ in MISMATCHES)
    for (cls, pf), cnt in sorted(pref.items()):
        print(cls, pf, cnt)
    for cls in sorted(by):
        print(cls, by[cls])
        ex = [m for m in MISMATCHES if m[0] == cls][:10]
        for _, label, got, want in ex:
            print("   ", label, "got", str(got)[:130], "want", str(want)[:130])
