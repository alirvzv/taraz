#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1110 guard: graph / digraph family, first fuzz pass.

Witness: fuzz/fuzz1110.py (seed 11101110) -- 11,547 cases, 158,236
compared elements, 2,264 mismatches in 16 defect classes D01-D16;
everything else 0 mismatches, including random simple graphs vs
SciPy csgraph / hand oracles: distances (weighted/unweighted,
negative digraph weights), degree/indegree/outdegree, adjacency,
neighbors/successors/predecessors, bfsearch/dfsearch order, conncomp
undirected and weak, minspantree weight/forest, maxflow, toposort
validity, incidence (simple graphs), centrality degree/indegree/
outdegree and unweighted closeness/hubs/authorities, nearest,
shortestpath with explicit 'Method', subgraph/rmnode/reordernodes.
Oracle: SciPy sparse csgraph plus documented MATLAB semantics
(MathWorks graph/digraph/shortestpath/distances/adjacency/laplacian/
centrality/conncomp/addedge/simplify/nearest/shortestpathtree/
minspantree pages, read live this run).
Not asserted: plot/highlight, EdgeTable/NodeTable construction,
categorical names, event tables, conncomp bin numbering, toposort
exact order, degenerate hubs/authorities, Inf/NaN weights.

TestGraphGreen1110 pins correct behaviour.
TestGraphDefects1110 pinned D01-D16 as expectedFailure; step
1114 (ext_compat1114) closed all sixteen classes -- the same
fuzz script, same seed, went 2,264 -> 0 mismatches -- so the
pins below now assert the documented behaviour directly:
  D01 shortestpath default 'auto' outputs wrong (explicit Method ok).
  D02 multigraph/antiparallel edges merged (numedges/degree/incidence).
  D03 zero-weight edges vanish.
  D04 node names (cellstr construction, NodeNames, addnode names).
  D05 object surface: class/isa/G.Edges/G.Nodes, G+G accepted.
  D06 adjacency/incidence/laplacian not sparse.
  D07 centrality normalization: betweenness scaled, eigenvector L2.
  D08 wrong-type calls accepted (centrality type, minspantree on
      digraph, maxflow/flipedge/isdag/condensation on graph).
  D09 conncomp digraph returns weak, not strong, components.
  D10 addedge new node, empty graph, [] weights, 'omitselfloops'.
  D11 missing edgecount/biconncomp/transclosure/transreduction,
      flipedge(G), adjacency weights vector, nearest Direction/Method,
      shortestpathtree 'all'/OutputForm.
  D12 inedges/outedges return EndNodes, not edge indices.
  D13 minspantree pred is total weight; shortestpathtree E not logical.
  D14 laplacian uses weights (documented ignored), self-loop accepted.
  D15 directed centrality symmetrized: incloseness/outcloseness/
      pagerank on digraph equal undirected values.
  D16 centrality uses edge weights by default (documented: weights
      assumed 1 unless Cost/Importance given). Heaviest class.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def lst(src, var="y"):
    return np.asarray(val(src, var), dtype=float).tolist()


class TestGraphGreen1110(unittest.TestCase):
    def test_distances_degree_adjacency(self):
        self.assertEqual(
            lst("G=graph([1 1 2],[2 3 3],[5 1 2]); y=distances(G);"),
            [[0, 3, 1], [3, 0, 2], [1, 2, 0]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3],[-5 1]); y=distances(G);"),
            [[0, -5, -4], [np.inf, 0, 1], [np.inf, np.inf, 0]])
        self.assertEqual(
            lst("G=graph([1 1],[1 2]); y=degree(G);"), [[3], [1]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=full(adjacency(G));"),
            [[0, 1, 0], [1, 0, 1], [0, 1, 0]])

    def test_search_conncomp_mst_maxflow(self):
        self.assertEqual(
            lst("G=graph([1 1 2 2 3],[2 3 4 5 6]); y=dfsearch(G,1);"),
            [[1], [2], [4], [5], [3], [6]])
        self.assertEqual(
            lst("G=graph([1 1 2 2 3],[2 3 4 5 6]); y=bfsearch(G,1);"),
            [[1], [2], [3], [4], [5], [6]])
        self.assertEqual(
            lst("G=graph([1 2 4],[2 3 5]); [b,bs]=conncomp(G); y=sort(bs);"),
            [[2, 3]])
        self.assertEqual(
            lst("G=graph([1 1 2],[2 3 3],[5 1 2]); T=minspantree(G);"
                " y=sum(sum(full(adjacency(T,'weighted'))))/2;"), [[3]])
        self.assertEqual(
            lst("G=digraph([1 1 2 3],[2 3 4 4],[10 5 3 8]);"
                " y=maxflow(G,1,4);"), [[8]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[5 1]);"
                " y=shortestpath(G,1,3,'Method','positive');"),
            [[1, 2, 3]])

    def test_centrality_green(self):
        self.assertEqual(
            lst("G=graph([1 2 3],[2 3 4]); y=centrality(G,'closeness');"),
            [[0.5], [0.75], [0.75], [0.5]])
        got = lst("G=digraph([1 1 2],[2 3 3]); y=centrality(G,'hubs');")
        self.assertAlmostEqual(got[0][0], 0.6180339887498949, places=9)
        self.assertAlmostEqual(got[1][0], 0.3819660112501051, places=9)
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=centrality(G,'degree');"),
            [[1], [2], [1]])


class TestGraphDefects1110(unittest.TestCase):
    def test_d01_shortestpath_auto(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=shortestpath(G,1,3);"),
            [[1, 2, 3]])
        self.assertEqual(
            lst("G=graph([1 1 2],[2 3 3],[5 1 2]);"
                " [p,d]=shortestpath(G,1,3); y=d;"), [[1]])

    def test_d02_multigraph(self):
        self.assertEqual(
            lst("G=graph([1 1 2],[2 2 3]); y=numedges(G);"), [[3]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 1]); y=numedges(G);"), [[2]])
        self.assertEqual(
            lst("G=graph([1 1 2],[2 2 3]); y=degree(G);"),
            [[2], [3], [1]])

    def test_d03_zero_weight(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[0 1]); y=distances(G);"),
            [[0, 0, 1], [0, 0, 1], [1, 1, 0]])

    def test_d04_node_names(self):
        self.assertEqual(
            lst("G=graph({'a','b'},{'b','c'}); y=numnodes(G);"), [[3]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[1 1],{'a','b','c'});"
                " y=findnode(G,'b');"), [[2]])

    def test_d05_object_surface(self):
        self.assertEqual(val("G=graph([1 2],[2 3]); y=class(G);"), "graph")
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[7 8]); y=G.Edges.Weight;"),
            [[7], [8]])

    def test_d06_sparse_return(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=issparse(adjacency(G));"), [[1]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=issparse(laplacian(G));"), [[1]])

    def test_d07_centrality_norm(self):
        self.assertEqual(
            lst("G=graph([1 2 3],[2 3 4]);"
                " y=centrality(G,'betweenness');"),
            [[0], [2], [2], [0]])
        got = lst("G=graph([1 2],[2 3]); y=centrality(G,'eigenvector');")
        self.assertAlmostEqual(got[0][0], 0.2928932188134525, places=9)
        self.assertAlmostEqual(got[1][0], 0.41421356237309503, places=9)

    def test_d08_wrong_type(self):
        with self.assertRaises(Exception):
            val("G=graph([1 2],[2 3]); y=centrality(G,'hubs');")
        with self.assertRaises(Exception):
            val("G=digraph([1 2],[2 3]); y=minspantree(G);")
        with self.assertRaises(Exception):
            val("G=graph([1 2],[2 3]); y=maxflow(G,1,3);")

    def test_d09_conncomp_strong(self):
        self.assertEqual(
            lst("G=digraph([1 2 3],[2 3 2]); [b,bs]=conncomp(G);"
                " y=sort(bs);"), [[1, 2]])

    def test_d10_construction(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); G2=addedge(G,3,4);"
                " y=numnodes(G2);"), [[4]])
        self.assertEqual(lst("G=graph; y=numnodes(G);"), [[0]])
        self.assertEqual(
            lst("G=graph([1 1],[1 2],'omitselfloops'); y=numedges(G);"),
            [[1]])

    def test_d11_missing(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=edgecount(G,1,2);"), [[1]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3]); H=flipedge(G);"
                " y=distances(H);"),
            [[0, np.inf, np.inf], [1, 0, np.inf], [2, 1, 0]])

    def test_d12_inedges_outedges(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=inedges(G,2);"), [[1], [2]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3]); y=outedges(G,2);"), [[2]])

    def test_d13_secondary_outputs(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[5 1]); [T,pred]=minspantree(G);"
                " y=pred;"), [[0, 1, 2]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); [T,D,E]=shortestpathtree(G,1);"
                " y=E;"), [[1], [1]])

    def test_d14_laplacian(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[5 6]); y=full(laplacian(G));"),
            [[1, -1, 0], [-1, 2, -1], [0, -1, 1]])
        with self.assertRaises(Exception):
            val("G=graph([1 1],[1 2]); y=laplacian(G);")

    def test_d15_centrality_directed(self):
        self.assertEqual(
            lst("G=digraph([1 1 2],[2 3 3]);"
                " y=centrality(G,'incloseness');"),
            [[0], [0.5], [1]])
        got = lst("G=digraph([1 2],[2 3]); y=centrality(G,'pagerank');")
        self.assertAlmostEqual(got[0][0], 0.18441678, places=6)
        self.assertAlmostEqual(got[2][0], 0.47441217, places=6)

    def test_d16_centrality_weights(self):
        self.assertEqual(
            lst("G=graph([1 1 2],[2 3 3],[10 1 1]);"
                " y=centrality(G,'closeness');"), [[1], [1], [1]])
        got = lst("G=graph([1 1 2],[2 3 3],[10 1 1]);"
                  " y=centrality(G,'pagerank');")
        for row in got:
            self.assertAlmostEqual(row[0], 1.0 / 3.0, places=9)


if __name__ == "__main__":
    unittest.main()
