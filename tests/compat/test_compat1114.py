#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1114 guard: graph/digraph defect classes D01-D16 from
fuzz1110, closed in ext_compat1114.

Witness: fuzz/fuzz1110.py, same script and seed 11101110 --
11,547 cases, 158,236 elements, 2,264 mismatches before,
0 after.  Oracles there: SciPy csgraph plus documented
MathWorks semantics.  This guard pins each class directly,
the object surface beyond the fuzz script, and the legacy
plain adjacency-matrix forms (test_compat341) staying intact.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def lst(src, var="y"):
    return np.asarray(val(src, var), dtype=float).tolist()


class TestD01ShortestpathAuto(unittest.TestCase):
    def test_auto_outputs(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=shortestpath(G,1,3);"),
            [[1, 2, 3]])
        self.assertEqual(
            lst("G=graph([1 1 2],[2 3 3],[5 1 2]);"
                " [p,d,e]=shortestpath(G,1,3); y=[d e];"),
            [[1, 2]])
        self.assertEqual(
            lst("G=graph([1 2 4],[2 3 5]);"
                " [p,d]=shortestpath(G,1,5); y=[d numel(p)];"),
            [[np.inf, 0]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3],[-5 1]);"
                " [p,d]=shortestpath(G,1,3,'Method','mixed');"
                " y=d;"), [[-4]])


class TestD02Multigraph(unittest.TestCase):
    def test_parallel_and_antiparallel(self):
        self.assertEqual(
            lst("G=graph([1 1 2],[2 2 3]);"
                " y=[numedges(G) ismultigraph(G) edgecount(G,1,2)];"),
            [[3, 1, 2]])
        self.assertEqual(
            lst("G=graph([1 1 2],[2 2 3]); y=degree(G);"),
            [[2], [3], [1]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 1],[3 4]);"
                " y=[numedges(G) full(adjacency(G,'weighted'))"
                "(1,2)];"), [[2, 3]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 1]); y=full(incidence(G));"),
            [[-1, 1], [1, -1]])
        with self.assertRaises(Exception):
            val("G=graph([1 1],[2 2],[3 4]);"
                " y=adjacency(G,'weighted');")
        self.assertEqual(
            lst("G=graph([1 1],[2 2],[3 4]);"
                " H=simplify(G,'mean');"
                " y=full(adjacency(H,'weighted'));"),
            [[0, 3.5], [3.5, 0]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); G2=addedge(G,1,2,9);"
                " y=distances(G2);"),
            [[0, 1, 2], [1, 0, 1], [2, 1, 0]])


class TestD03ZeroWeight(unittest.TestCase):
    def test_zero_weight_edge_exists(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[0 1]);"
                " y=[numedges(G) degree(G,1)];"), [[2, 1]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[0 1]); y=distances(G);"),
            [[0, 0, 1], [0, 0, 1], [1, 1, 0]])


class TestD04NodeNames(unittest.TestCase):
    def test_names(self):
        self.assertEqual(
            lst("G=graph({'a','b'},{'b','c'}); y=numnodes(G);"),
            [[3]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[1 1],{'a','b','c'});"
                " y=[findnode(G,'b') findnode(G,'zz')];"),
            [[2, 0]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3],[],{'a','b','c'});"
                " y=distances(G,'a','c');"), [[2]])
        self.assertEqual(
            lst("G=graph([0 1;1 0],{'a','b'});"
                " y=neighbors(G,'b');"), [[1]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); G2=addnode(G,{'x','y'});"
                " y=numnodes(G2);"), [[5]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[7 8]);"
                " G.Nodes.Name={'a';'b';'c'}; y=findnode(G,'c');"),
            [[3]])


class TestD05ObjectSurface(unittest.TestCase):
    def test_class_isa_tables(self):
        self.assertEqual(val("G=graph([1 2],[2 3]); y=class(G);"),
                         "graph")
        self.assertEqual(
            val("G=digraph([1 2],[2 3]); y=class(G);"), "digraph")
        self.assertEqual(
            lst("G=graph([1 2],[2 3]);"
                " y=[isa(G,'graph') isa(G,'digraph')];"), [[1, 0]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[7 8]); y=G.Edges.Weight;"),
            [[7], [8]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=G.Edges.EndNodes;"),
            [[1, 2], [2, 3]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]);"
                " y=[height(G.Edges) height(G.Nodes)"
                " width(G.Nodes)];"), [[2, 3, 0]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); G.Edges.Weight=[5;6];"
                " y=distances(G,1,3);"), [[11]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]);"
                " y=[size(G) numel(G) length(G) isempty(G)];"),
            [[1, 1, 1, 1, 0]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=G.degree();"),
            [[1], [2], [1]])
        with self.assertRaises(Exception):
            val("G=graph([1 2],[2 3]); y=G+G;")
        with self.assertRaises(Exception):
            val("G=graph([1 2],[2 3]); y=-G;")
        with self.assertRaises(Exception):
            val("G=graph([1 2],[2 3]); G(1,1)=9;")
        with self.assertRaises(Exception):
            val("G=graph([1 2],[2 3]); y=double(G);")


class TestD06SparseReturn(unittest.TestCase):
    def test_sparse(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]);"
                " y=[issparse(adjacency(G))"
                " issparse(incidence(G))"
                " issparse(laplacian(G))];"), [[1, 1, 1]])


class TestD07CentralityNorm(unittest.TestCase):
    def test_betweenness_eigenvector(self):
        self.assertEqual(
            lst("G=graph([1 2 3],[2 3 4]);"
                " y=centrality(G,'betweenness');"),
            [[0], [2], [2], [0]])
        got = lst("G=graph([1 2],[2 3]);"
                  " y=centrality(G,'eigenvector');")
        self.assertAlmostEqual(got[0][0], 0.2928932188134525,
                               places=9)
        self.assertAlmostEqual(got[1][0], 0.41421356237309503,
                               places=9)
        # isolated node scores 1/N, component scaled by share
        got = lst("G=graph([1],[2],[],4);"
                  " y=centrality(G,'eigenvector');")
        self.assertEqual(got, [[0.25], [0.25], [0.25], [0.25]])


class TestD08WrongType(unittest.TestCase):
    def test_wrong_type_errors(self):
        for src in (
                "G=graph([1 2],[2 3]); y=centrality(G,'hubs');",
                "G=graph([1 2],[2 3]); y=centrality(G,'indegree');",
                "G=digraph([1 2],[2 3]); y=centrality(G,'degree');",
                "G=digraph([1 2],[2 3]); y=minspantree(G);",
                "G=graph([1 2],[2 3]); y=maxflow(G,1,3);",
                "G=graph([1 2],[2 3]); y=flipedge(G,1,2);",
                "G=graph([1 2],[2 3]); y=isdag(G);",
                "G=graph([1 2],[2 3]); y=condensation(G);",
                "G=graph([1 2],[2 3]); y=toposort(G);",
                "G=digraph([1 2],[2 3]); y=laplacian(G);",
                "G=digraph([1 2],[2 3]); y=degree(G);",
                "G=graph([1 2],[2 3]); y=indegree(G);"):
            with self.assertRaises(Exception, msg=src):
                val(src)


class TestD09ConncompStrong(unittest.TestCase):
    def test_strong_default(self):
        self.assertEqual(
            lst("G=digraph([1 2 3],[2 3 2]); [b,bs]=conncomp(G);"
                " y=sort(bs);"), [[1, 2]])
        self.assertEqual(
            lst("G=digraph([1 2 3],[2 3 2]);"
                " [b,bs]=conncomp(G,'Type','weak'); y=bs;"),
            [[3]])


class TestD10Construction(unittest.TestCase):
    def test_forms(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); G2=addedge(G,3,4);"
                " y=[numnodes(G2) numedges(G2)];"), [[4, 3]])
        self.assertEqual(lst("G=graph; y=numnodes(G);"), [[0]])
        self.assertEqual(lst("G=digraph; y=numedges(G);"), [[0]])
        self.assertEqual(
            lst("G=graph([],[],[],5); y=numnodes(G);"), [[5]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[],5); y=numnodes(G);"),
            [[5]])
        self.assertEqual(
            lst("G=graph([1 1],[1 2],'omitselfloops');"
                " y=numedges(G);"), [[1]])
        self.assertEqual(
            lst("G=graph([1 1],[1 2]);"
                " H=simplify(G,'keepselfloops'); y=numedges(H);"),
            [[2]])
        self.assertEqual(
            lst("G=graph([1 1],[1 2]); H=simplify(G);"
                " y=numedges(H);"), [[1]])


class TestD11Missing(unittest.TestCase):
    def test_new_functions_and_options(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=edgecount(G,1,2);"),
            [[1]])
        self.assertEqual(
            lst("G=graph([1 2 2],[2 3 4]); y=biconncomp(G);"),
            [[1, 2, 3]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3]); H=transclosure(G);"
                " y=distances(H);"),
            [[0, 1, 1], [np.inf, 0, 1], [np.inf, np.inf, 0]])
        self.assertEqual(
            lst("G=digraph([1 1 2],[2 3 3]);"
                " H=transreduction(G); y=numedges(H);"), [[2]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3]); H=flipedge(G);"
                " y=distances(H);"),
            [[0, np.inf, np.inf], [1, 0, np.inf], [2, 1, 0]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]);"
                " y=full(adjacency(G,[7 8]));"),
            [[0, 7, 0], [7, 0, 8], [0, 8, 0]])
        # Step 1256 (fuzz1250 D04): nearest is sorted nearest
        # to furthest, so node 3 (distance 1) precedes node 2
        # (distance 2); the old [[2], [3]] pinned node order.
        self.assertEqual(
            lst("G=digraph([1 2 3],[2 3 4]);"
                " y=nearest(G,4,2,'Direction','incoming');"),
            [[3], [2]])
        self.assertEqual(
            lst("G=graph([1 2 3],[2 3 4],[5 1 1]);"
                " y=nearest(G,1,2,'Method','unweighted');"),
            [[2], [3]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]);"
                " [T,D]=shortestpathtree(G,1,'all'); y=D;"),
            [[0], [1], [2]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]);"
                " y=shortestpathtree(G,1,'OutputForm','vector');"),
            [[0, 1, 2]])
        self.assertEqual(
            lst("y=[exist('edgecount') exist('biconncomp')"
                " exist('transclosure') exist('transreduction')];"),
            [[5, 5, 5, 5]])


class TestD12InedgesOutedges(unittest.TestCase):
    def test_indices(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); y=inedges(G,2);"),
            [[1], [2]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3]); y=outedges(G,2);"),
            [[2]])
        self.assertEqual(
            lst("G=digraph([1 2],[2 3]); y=inedges(G,2);"),
            [[1]])


class TestD13SecondaryOutputs(unittest.TestCase):
    def test_pred_and_edge_vector(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[5 1]); [T,pred]=minspantree(G);"
                " y=pred;"), [[0, 1, 2]])
        self.assertEqual(
            lst("G=graph([1 2 4],[2 3 5],[1 1 1]);"
                " [T,pred]=minspantree(G); y=pred;"),
            [[0, 1, 2, 0, 4]])
        self.assertEqual(
            lst("G=graph([1 2],[2 3]); [T,D,E]=shortestpathtree(G,1);"
                " y=E;"), [[1], [1]])


class TestD14Laplacian(unittest.TestCase):
    def test_weights_ignored(self):
        self.assertEqual(
            lst("G=graph([1 2],[2 3],[5 6]);"
                " y=full(laplacian(G));"),
            [[1, -1, 0], [-1, 2, -1], [0, -1, 1]])
        with self.assertRaises(Exception):
            val("G=graph([1 1],[1 2]); y=laplacian(G);")
        with self.assertRaises(Exception):
            val("G=graph([1 1],[2 2]); y=laplacian(G);")


class TestD15CentralityDirected(unittest.TestCase):
    def test_directed_not_symmetrized(self):
        self.assertEqual(
            lst("G=digraph([1 1 2],[2 3 3]);"
                " y=centrality(G,'incloseness');"),
            [[0], [0.5], [1]])
        self.assertEqual(
            lst("G=digraph([1 1 2],[2 3 3]);"
                " y=centrality(G,'outcloseness');"),
            [[1], [0.5], [0]])
        got = lst("G=digraph([1 2],[2 3]);"
                  " y=centrality(G,'pagerank');")
        self.assertAlmostEqual(got[0][0], 0.18441678, places=6)
        self.assertAlmostEqual(got[2][0], 0.47441217, places=6)


class TestD16CentralityWeights(unittest.TestCase):
    def test_weights_ignored_by_default(self):
        self.assertEqual(
            lst("G=graph([1 1 2],[2 3 3],[10 1 1]);"
                " y=centrality(G,'closeness');"), [[1], [1], [1]])
        got = lst("G=graph([1 1 2],[2 3 3],[10 1 1]);"
                  " y=centrality(G,'pagerank');")
        for row_ in got:
            self.assertAlmostEqual(row_[0], 1.0 / 3.0, places=9)
        # Cost and Importance are the documented way back in
        self.assertEqual(
            lst("G=graph([1 2],[2 3]);"
                " y=centrality(G,'degree','Importance',[2 3]);"),
            [[2], [5], [3]])
        got = lst("G=graph([1 2],[2 3]);"
                  " y=centrality(G,'betweenness','Cost',[2 3]);")
        self.assertEqual(got, [[0], [1], [0]])


class TestLegacyMatrixForms(unittest.TestCase):
    def test_plain_matrix_still_legacy(self):
        self.assertEqual(
            lst("y=centrality([1 1 0;1 0 1;0 1 0],'degree');"),
            [[3], [2], [1]])
        self.assertEqual(
            lst("y=graph([0 1 2;9 0 3;9 9 0],'upper');"),
            [[0, 1, 2], [1, 0, 3], [2, 3, 0]])
        self.assertEqual(
            lst("A=graph([1 2],[2 3],[5 7]); y=A;"),
            [[0, 5, 0], [5, 0, 7], [0, 7, 0]])


if __name__ == "__main__":
    unittest.main()
