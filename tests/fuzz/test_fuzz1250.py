#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1250 guard: graph theory family, graph/digraph (Lane 2).

Witness: fuzz/fuzz1250.py (seed 12501250) -- 2,054 cases, 20,359
compared elements. Green with 0 mismatches (1,825 cases):
S01 construction (adjacency/'upper'/omitselfloops/multigraph/names/
isa); S02 distances/shortestpath (all methods, edgepath,
shortestpathtree); S03 conncomp strong/weak/cell + biconncomp
single-cycle; S04 minspantree (Root/forest) + maxflow vs SciPy;
S05 centrality degree/closeness/betweenness/eigenvector/indegree/
outdegree/incloseness/outcloseness/pagerank/hubs/authorities with
Cost/Importance/FollowProbability; S06 bfsearch/dfsearch/toposort/
isdag; S07 addedge/rmedge/addnode/rmnode/subgraph/reordernodes/
flipedge/transpose/simplify; S08 adjacency/incidence/laplacian;
S09 nearest set/findedge/neighbors/predecessors/successors/
inedges/outedges; S10 isomorphism/condensation/transclosure/
transreduction; S11 documented errors/edges. Graph theory was last
fuzzed at step 1110 (older than optimization 1147, image 1140).
Defects (documented MATLAB semantics):
  D01 distances(G,s,t) with vector s or t rejected (36/36).
  D02 centrality(G,'pagerank') on undirected graph accepted (36/36);
      other wrong-kind centrality types do error.
  D03 centrality Cost/Importance on types that do not document
      them silently accepted (30/30).
  D04 nearest returns node-index order, not ascending distance
      (31/36; set and paired distances correct).
  D05 biconncomp merges two cyclic biconnected components sharing
      an articulation vertex into one bin (36/36).
Oracle-uncertain, not defects, not pinned here: conncomp Type on
graph (O01, 12/12 accepted), rmedge of nonexistent edge (O02,
12/12 no-op), adjacency 'weighted' on multigraph (O03, 12/12
error), hubs on degenerate directed cycle (O04, 12/12 basis
vector), weighted-vs-unweighted isomorphism (O05, 12/12 empty).
Fixes belong in mr.py owned by other lanes, so the defects are
pinned here as expectedFailure, unfixed.
"""
import unittest

import numpy as np

import mr


def arr(src, var="y"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


class TestGraphGreen1250(unittest.TestCase):
    def test_distances_and_paths(self):
        np.testing.assert_allclose(
            arr("G=graph([1 2 2 3],[2 3 4 4],[1 2 3 4]);y=distances(G);"),
            [[0, 1, 3, 4], [1, 0, 2, 3], [3, 2, 0, 4], [4, 3, 4, 0]])
        np.testing.assert_allclose(
            arr("G=digraph([1 2],[2 3]);y=distances(G);"),
            [[0, 1, 2], [np.inf, 0, 1], [np.inf, np.inf, 0]])
        np.testing.assert_allclose(
            arr("G=graph([1 2],[2 3]);[p,d,ep]=shortestpath(G,1,3);"
                "y=[p d ep];"),
            [[1, 2, 3, 2, 1, 2]])

    def test_components_mst_flow(self):
        np.testing.assert_allclose(
            arr("G=digraph([1 2 3],[2 3 2]);y=conncomp(G);"),
            [[1, 2, 2]])
        np.testing.assert_allclose(
            arr("G=graph([1 2 2 3],[2 3 4 4],[4 1 3 2]);"
                "[T,p]=minspantree(G);y=[sum(T.Edges.Weight) p];"),
            [[7, 0, 1, 2, 3]])
        np.testing.assert_allclose(
            arr("G=digraph([1 1 2],[2 3 3],[3 1 1]);y=maxflow(G,1,3);"),
            [[2]])
        np.testing.assert_allclose(
            arr("G=graph([1 2 3],[2 3 1]);y=biconncomp(G);"),
            [[1, 1, 1]])

    def test_centrality(self):
        np.testing.assert_allclose(
            arr("G=graph([1 2 3],[2 3 4]);"
                "y=centrality(G,'betweenness')';"),
            [[0, 2, 2, 0]])
        np.testing.assert_allclose(
            arr("G=graph([1 2 3],[2 3 4]);y=centrality(G,'closeness')';"),
            [[0.5, 0.75, 0.75, 0.5]])
        np.testing.assert_allclose(
            arr("G=digraph([1 2 3],[2 3 1]);y=centrality(G,'pagerank')';"),
            [[1 / 3, 1 / 3, 1 / 3]], atol=1e-9)

    def test_mutation_and_matrices(self):
        np.testing.assert_allclose(
            arr("G=graph([1 2],[2 3]);H=addedge(G,3,4);"
                "y=[numnodes(H) numedges(H)];"),
            [[4, 3]])
        np.testing.assert_allclose(
            arr("G=graph([1 2],[2 3],[5 6]);y=full(laplacian(G));"),
            [[1, -1, 0], [-1, 2, -1], [0, -1, 1]])
        np.testing.assert_allclose(
            arr("G=digraph([1 2],[2 3]);y=full(incidence(G));"),
            [[-1, 0], [1, -1], [0, 1]])
        np.testing.assert_allclose(
            arr("G=digraph([1 2 1],[2 3 3]);H=transclosure(G);"
                "y=full(adjacency(H));"),
            [[0, 1, 1], [0, 0, 1], [0, 0, 0]])


class TestGraphDefects1250(unittest.TestCase):
    def test_d01_distances_vector(self):
        np.testing.assert_allclose(
            arr("G=graph([1 2],[2 3]);y=distances(G,1,[2 3]);"),
            [[1, 2]])

    # D02 adjudicated step1256: MathWorks documents pagerank as
    # Undirected-or-Directed; Taraz is correct, the fuzz oracle was wrong.
    # Pin stays until lane 2 fixes the oracle.
    @unittest.expectedFailure
    def test_d02_pagerank_on_graph(self):
        with self.assertRaises(Exception):
            mr.run_source("G=graph([1 2],[2 3]);"
                          "y=centrality(G,'pagerank');")

    def test_d03_centrality_option_validation(self):
        with self.assertRaises(Exception):
            mr.run_source("G=graph([1 2],[2 3]);"
                          "y=centrality(G,'degree','Cost',[1 1]);")

    def test_d04_nearest_sorted(self):
        env = mr.run_source(
            "G=graph([1 2 1],[2 3 3],[5 5 1]);[n,d]=nearest(G,1,6);"
            "y=n;").env
        np.testing.assert_allclose(np.asarray(env["y"], dtype=float),
                                   [[3], [2]])

    def test_d05_biconncomp_merge(self):
        y = arr("G=graph([1 2 3 3 4],[2 3 1 4 5]);"
                "G=addedge(G,5,3);y=biconncomp(G);").ravel()
        self.assertEqual(len(set(y.tolist())), 2)


if __name__ == "__main__":
    unittest.main()
