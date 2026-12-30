#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1192 guard: unsupervised clustering + dimensionality reduction
(Lane 2).

Last dedicated fuzz pass over this surface was step 346; recent families
(supervised ML 1185, hypothesis tests 1178, distributions 1171, wavelet
1166, control 1159, finance 1153, optimization 1147, image 1140) do not
cover kmeans/kmedoids/dbscan/spectralcluster, linkage/cluster/
silhouette/evalclusters, pca/ppca/factoran/canoncorr, mdscale/cmdscale/
procrustes/tsne or gmdistribution/fitgmdist options and extra outputs.

Witness: fuzz/fuzz1192.py (seed 11921192) -- 1,600 cases, 32,388
compared elements, 528 mismatches in 11 defect classes (D02-D12).
Step 1197 closed D11+D12 (134): re-run gives 33,616 elements,
394 mismatches in 9 classes (D02-D10).
Green with 0 mismatches: D01 kmeans Lloyd core (sqeuclidean/cityblock,
deterministic Start, idx/C/sumd/D, 180 cases); dbscan core partition and
cityblock, spectralcluster core partition, linkage heights for six
methods vs SciPy, cluster cuts, cophenet, inconsistent, clusterdata,
dendrogram, optimalleaforder; silhouette values (euclidean/cityblock/
cosine) and evalclusters linkage/gmdistribution forms; pca core outputs,
NumComponents, Centered, VariableWeights, Rows, pcacov, pcares; ppca
and barttest shapes; mdscale stress/sstress/metricstress, cmdscale
eigenvalues, procrustes; fitgmdist covariance options; fcm/subclust.
Oracle-proven: closed-form Lloyd/dbscan/silhouette/CH/DB/pca/canoncorr/
cmdscale/Gaussian-mixture values and SciPy linkage.
Doc-assumed (no live MATLAB): kmeans Options/OnlinePhase/Display/Start
'uniform'/k=[], kmedoids Start matrix, dbscan corepts logical vector and
'precomputed', spectralcluster Distance/KNNGraphType/
LaplacianNormalization/ClusterMethod and [idx,V,D], linkage savememory,
evalclusters assignment matrix/addK/InspectedK, pca Algorithm 'als' and
Economy, factoran Scores, rotatefactors Maxit/RelTol, canoncorr stats
field names, mdscale Start 'random'/Weights and 'sammon', tsne
Distance/Algorithm/Options, gmdistribution mu/pdf/cdf/posterior/mahal/
random and cluster 4-output form, fitgmdist Options.
Not asserted: error text, tie-breaking, random-start label order,
tsne/mdscale coordinates, plot handles.

TestUnsupGreen1192 pins correct behaviour.
TestUnsupDefects1192 pins the defect classes as expectedFailure:
  D02 kmeans Options/OnlinePhase/Display/Start 'uniform'/k=[] rejected;
      hamming partition wrong on binary data (70).
  D03 kmedoids Start as centroid matrix rejected (20).
  D04 dbscan corepts is a struct, not a logical vector; 'precomputed'
      distance rejected (60).
  D05 spectralcluster documented options rejected, [idx,V,D] missing
      (80).
  D06 linkage 'savememory' name-value rejected (10).
  D07 evalclusters assignment-matrix form, InspectedK property and addK
      missing (60).
  D08 pca Algorithm 'als' and Economy rejected (12).
  D09 factoran Scores, rotatefactors Maxit/RelTol rejected; canoncorr
      stats.Wilks field missing (lowercase wilks) (60).
  D10 mdscale Start 'random'/Weights/'sammon' and tsne
      Distance/Algorithm/Options rejected (22).
  D11 gmdistribution pdf/cdf/posterior/mahal/random dispatch, mu
      property, cluster 4-output form and fitgmdist Options (124)
      -- closed by step 1197, pinned green below.
  D12 random(gm,n) dispatch (10) -- closed by step 1197.
"""
import unittest

import numpy as np

import mr

X = "[0 0;0 1;1 0;9 9;9 10;10 9]"


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-8):
    return np.allclose(np.asarray(got, dtype=float).ravel(),
                       np.asarray(want, dtype=float).ravel(),
                       rtol=tol, atol=tol, equal_nan=True)


class TestUnsupGreen1192(unittest.TestCase):
    def test_kmeans_core(self):
        got = val(f"[idx,C,sumd,D]=kmeans({X},2,'Start',[0 0;9 9]);"
                  " y=[idx;C(:);sumd];")
        self.assertTrue(close(got, [1, 1, 1, 2, 2, 2,
                                    1 / 3, 28 / 3, 1 / 3, 28 / 3,
                                    4 / 3, 4 / 3], tol=1e-9))

    def test_dbscan_linkage_silhouette(self):
        self.assertTrue(close(val(f"y=dbscan({X},2,2);"),
                              [1, 1, 1, 2, 2, 2]))
        self.assertTrue(close(val("y=linkage([0;1;3;6]);"),
                              [[1, 2, 1], [3, 5, 2], [4, 6, 3]]))
        self.assertTrue(close(
            val(f"y=cluster(linkage({X}),'maxclust',2);"),
            [1, 1, 1, 2, 2, 2]))
        s = val(f"y=silhouette({X},[1;1;1;2;2;2]);")
        self.assertTrue(np.all(np.asarray(s, dtype=float) > 0.85))

    def test_pca_core(self):
        got = val(f"[c,s,l,t,e,m]=pca({X}); y=[l;e;m(:)];")
        self.assertTrue(close(got, [48.73333333333333, 0.4,
                                    99.1859, 0.8141,
                                    29 / 6, 29 / 6], tol=1e-3))

    def test_spectral_cmdscale_procrustes(self):
        self.assertTrue(close(val(f"y=spectralcluster({X},2);"),
                              [1, 1, 1, 2, 2, 2]))
        got = val(f"[yy,e]=cmdscale(pdist({X})); y=e(1:2);")
        self.assertTrue(close(got, [243.6666667, 2.0], tol=1e-6))
        self.assertTrue(close(
            val(f"[d,Z,tr]=procrustes({X},{X}); y=d;"), [0.0]))


class TestUnsupDefects1192(unittest.TestCase):
    @unittest.expectedFailure
    def test_d02_kmeans_options(self):
        self.assertTrue(close(val(
            f"y=kmeans({X},2,'Options',statset('MaxIter',100),"
            "'Start',[0 0;9 9]);"), [1, 1, 1, 2, 2, 2]))
        self.assertTrue(close(val(
            f"y=kmeans({X},[],'Start',[0 0;9 9]);"), [1, 1, 1, 2, 2, 2]))

    @unittest.expectedFailure
    def test_d03_kmedoids_start_matrix(self):
        self.assertTrue(close(val(
            f"y=kmedoids({X},2,'Start',[0 0;9 9]);"), [1, 1, 1, 2, 2, 2]))

    @unittest.expectedFailure
    def test_d04_dbscan_corepts_precomputed(self):
        self.assertTrue(close(val(
            f"[idx,corepts]=dbscan({X},2,2); y=[idx;corepts(:)];"),
            [1, 1, 1, 2, 2, 2, 1, 1, 1, 1, 1, 1]))
        self.assertTrue(close(val(
            f"D=squareform(pdist({X}));"
            " y=dbscan(D,2,2,'Distance','precomputed');"),
            [1, 1, 1, 2, 2, 2]))

    @unittest.expectedFailure
    def test_d05_spectralcluster_options(self):
        self.assertTrue(close(val(
            f"y=spectralcluster({X},2,'Distance','knn',"
            "'KNNGraphType','mutual','NumNeighbors',3);"),
            [1, 1, 1, 2, 2, 2]))
        self.assertTrue(close(val(
            f"[idx,V,D]=spectralcluster({X},2); y=idx;"),
            [1, 1, 1, 2, 2, 2]))

    @unittest.expectedFailure
    def test_d06_linkage_savememory(self):
        got = val(f"y=linkage({X},'ward','euclidean','savememory','on');"
                  " y=size(y);")
        self.assertTrue(close(got, [5, 3]))

    @unittest.expectedFailure
    def test_d07_evalclusters_forms(self):
        got = val(f"eva=evalclusters({X},[1 1 1 2 2 2;1 1 2 2 2 2]',"
                  "'silhouette'); y=eva.OptimalK;")
        self.assertTrue(close(got, [1]))
        got = val(f"eva=evalclusters({X},'kmeans','silhouette',"
                  "'KList',2:3); eva=addK(eva,4); y=eva.InspectedK;")
        self.assertTrue(close(got, [2, 3, 4]))

    @unittest.expectedFailure
    def test_d08_pca_als_economy(self):
        got = val(f"[c,s,l]=pca({X},'Algorithm','als'); y=l;")
        self.assertTrue(close(got, [48.7333333, 0.4], tol=1e-6))
        got = val(f"[c,s,l]=pca({X},'Economy',false); y=size(c);")
        self.assertTrue(close(got, [2, 2]))

    @unittest.expectedFailure
    def test_d09_factoran_rotate_canoncorr(self):
        got = val("[lam,psi,T,stats,F]=factoran("
                  "[0 0 1;0 1 0;1 0 1;9 9 8;9 10 9;10 9 10;5 5 6;5 6 4],1,"
                  "'Scores','regression'); y=size(F);")
        self.assertTrue(close(got, [8, 1]))
        got = val("y=rotatefactors([1 0;0 1;1 1],'Method','varimax',"
                  "'Maxit',100); y=size(y);")
        self.assertTrue(close(got, [3, 2]))
        got = val(f"[a,b,r,u,v,stats]=canoncorr({X},{X});"
                  " y=stats.Wilks;")
        self.assertTrue(close(got, [0.0], tol=1e-6))

    @unittest.expectedFailure
    def test_d10_mdscale_tsne_options(self):
        got = val(f"D=squareform(pdist({X}));"
                  " [yy,s]=mdscale(D,2,'Criterion','sammon'); y=s<0.05;")
        self.assertTrue(close(got, [1]))
        got = val(f"yy=tsne({X},'Perplexity',2,'Distance','cityblock');"
                  " y=size(yy);")
        self.assertTrue(close(got, [6, 2]))

    def test_d11_gmdistribution_methods(self):
        # closed by step 1197 (was expectedFailure)
        gm = ("gm=gmdistribution([0 0;9 9],"
              "cat(3,[1 0;0 1],[1 0;0 1]),[0.5 0.5]);")
        self.assertTrue(close(val(gm + " y=gm.mu(:);"), [0, 9, 0, 9]))
        self.assertTrue(close(val(gm + " y=pdf(gm,[0 0]);"),
                              [0.5 / (2 * np.pi)], tol=1e-9))
        self.assertTrue(close(val(gm + " y=posterior(gm,[0 0]);"),
                              [1, 0], tol=1e-9))
        got = val(f"gm=fitgmdist({X},2,'Options',statset('MaxIter',100));"
                  " y=gm.NumComponents;")
        self.assertTrue(close(got, [2]))

    def test_d12_gm_random(self):
        # closed by step 1197 (was expectedFailure)
        got = val("y=random(gmdistribution([0;9],cat(3,1,1),"
                  "[0.5 0.5]),5); y=size(y);")
        self.assertTrue(close(got, [5, 1]))


if __name__ == "__main__":
    unittest.main()
