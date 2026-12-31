#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1256 guard: fuzz1250 graph classes D01-D05 adjudicated
against the official MathWorks documentation.

Witness: fuzz/fuzz1250.py, same script and seed 12501250 --
2,054 cases, mismatches 229 before, 96 after.  D01 (distances
vector s/t) 36->0, D03 (centrality Cost/Importance on types
that do not document them) 30->0, D04 (nearest ascending
distance) 31->0, D05 (biconncomp merging cyclic blocks at a
cut vertex) 36->0.  D02 stays 36 by adjudication: the fuzz
oracle was wrong -- the MathWorks centrality table lists
'pagerank' for "Undirected or Directed" graphs, so accepting
it on graph is correct and this guard pins that.  The 60
oracle-uncertain O01-O05 mismatches are untouched.
"""
import unittest

import numpy as np

import mr


def lst(src, var="y"):
    return np.asarray(mr.run_source(src).env[var],
                      dtype=float).tolist()


class TestD01DistancesVector(unittest.TestCase):
    def test_vector_target(self):
        self.assertEqual(
            lst("y=distances(graph([1 2],[2 3]),1,[2 3]);"),
            [[1, 2]])

    def test_vector_source(self):
        self.assertEqual(
            lst("y=distances(graph([1 2],[2 3]),[1 3],2);"),
            [[1], [1]])
        self.assertEqual(
            lst("y=distances(graph([1 2],[2 3]),[1 2]);"),
            [[0, 1, 2], [1, 0, 1]])

    def test_both_vectors_directed(self):
        self.assertEqual(
            lst("y=distances(digraph([1 2],[2 3]),[1 3],[2 3]);"),
            [[1, 2], [np.inf, 0]])

    def test_duplicate_ids_error(self):
        with self.assertRaises(Exception):
            mr.run_source(
                "y=distances(graph([1 2],[2 3]),[1 1],2);")
        with self.assertRaises(Exception):
            mr.run_source(
                "y=distances(graph([1 2],[2 3]),1,[2 2]);")


class TestD02PagerankUndirected(unittest.TestCase):
    def test_pagerank_documented_for_graph(self):
        # MathWorks centrality table: 'pagerank' is
        # "Undirected or Directed"; neighbours are the
        # successors in the undirected case.
        got = lst("y=centrality(graph([1 2],[2 3]),'pagerank');")
        self.assertAlmostEqual(got[0][0], 0.2567567568, places=9)
        self.assertAlmostEqual(got[1][0], 0.4864864865, places=9)
        self.assertAlmostEqual(sum(r[0] for r in got), 1.0,
                               places=12)


class TestD03CentralityOptions(unittest.TestCase):
    def test_undocumented_options_error(self):
        for src in (
                "y=centrality(graph([1 2],[2 3]),'degree',"
                "'Cost',[1 1]);",
                "y=centrality(graph([1 2],[2 3]),'eigenvector',"
                "'Cost',[1 1]);",
                "y=centrality(digraph([1 2],[2 3]),'pagerank',"
                "'Cost',[1 1]);",
                "y=centrality(digraph([1 2],[2 3]),'hubs',"
                "'Cost',[1 1]);",
                "y=centrality(graph([1 2],[2 3]),'closeness',"
                "'Importance',[1 1]);",
                "y=centrality(graph([1 2],[2 3]),'betweenness',"
                "'Importance',[1 1]);",
                "y=centrality(graph([1 2],[2 3]),'eigenvector',"
                "'FollowProbability',0.5);",
                "y=centrality(graph([1 2],[2 3]),'degree',"
                "'Tolerance',1e-6);"):
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)

    def test_documented_options_still_work(self):
        self.assertEqual(
            lst("y=centrality(graph([1 2],[2 3]),'degree',"
                "'Importance',[2 3]);"),
            [[2], [5], [3]])
        self.assertEqual(
            lst("y=centrality(graph([1 2],[2 3]),'betweenness',"
                "'Cost',[2 3]);"),
            [[0], [1], [0]])
        got = lst("y=centrality(graph([1 2],[2 3]),'pagerank',"
                  "'Importance',[1 1],'FollowProbability',0.85,"
                  "'Tolerance',1e-7,'MaxIterations',100);")
        self.assertAlmostEqual(sum(r[0] for r in got), 1.0,
                               places=12)


class TestD04NearestOrder(unittest.TestCase):
    def test_ascending_distance(self):
        self.assertEqual(
            lst("G=graph([1 2 1],[2 3 3],[5 5 1]);"
                "[nn,dd]=nearest(G,1,6);y=[nn dd];"),
            [[3, 1], [2, 5]])

    def test_ties_by_node_index(self):
        self.assertEqual(
            lst("G=graph([1 1],[3 2]);[nn,dd]=nearest(G,1,1);"
                "y=[nn dd];"),
            [[2, 1], [3, 1]])


class TestD05Biconncomp(unittest.TestCase):
    def test_two_triangles_one_cut_vertex(self):
        bins = lst(
            "G=graph([1 2 3 3 4],[2 3 1 4 5]);"
            "G=addedge(G,5,3);y=biconncomp(G);")[0]
        self.assertEqual(len(set(bins)), 2)
        self.assertEqual(bins[0], bins[1])
        self.assertEqual(bins[1], bins[2])
        self.assertEqual(bins[3], bins[4])
        self.assertEqual(bins[4], bins[5])
        self.assertNotEqual(bins[0], bins[3])

    def test_cut_vertices_second_output(self):
        self.assertEqual(
            lst("G=graph([1 2 3 3 4],[2 3 1 4 5]);"
                "G=addedge(G,5,3);[b,iC]=biconncomp(G);y=iC;"),
            [[3]])
        # MathWorks documented example: iC = [4 6 7]
        self.assertEqual(
            lst("s=[1 1 2 2 3 4 4 5 6 6 7 7 8];"
                "t=[2 3 3 4 4 5 7 6 7 10 8 9 9];"
                "[b,iC]=biconncomp(graph(s,t));y=iC;"),
            [[4, 6, 7]])

    def test_bridges_and_self_loop(self):
        self.assertEqual(
            lst("y=biconncomp(graph([1 2 2],[2 3 4]));"),
            [[1, 2, 3]])
        bins = lst("y=biconncomp(graph([1 1 2],[1 2 3]));")[0]
        self.assertEqual(bins[0], 0)  # self-loop bin 0
        self.assertNotEqual(bins[1], bins[2])

    def test_outputform_cell(self):
        self.assertEqual(
            lst("c=biconncomp(graph([1 2 3 3 4],"
                "[2 3 1 4 5]),'OutputForm','cell');"
                "y=[numel(c) numel(c{1})];"),
            [[3, 3]])


if __name__ == "__main__":
    unittest.main()
