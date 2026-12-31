#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1317 guard (Lane 1, corpus/compatibility): defect class
D04 of fuzz1314 (notes/fuzz/fuzz1314-fa.md) -- the documented
polyshape hole count is numholes (lowercase, unlike alphaShape
numHoles) and was undefined.  Witness: fuzz/fuzz1314.py (seed
13141314) exact rerun; D04 40 -> 0.  Semantics from the
documented signature n = numholes(pgon): number of holes in
each polyshape of the array, same size as the input.
"""
import unittest

import numpy as np

import mr


def val(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


class TestNumholes1317(unittest.TestCase):
    def test_d04_one_hole(self):
        got = val("pg=polyshape([0 3 3 0],[0 0 3 3]);"
                  "pg=addboundary(pg,[1 2 2 1],[1 1 2 2]);"
                  "y=numholes(pg);")
        self.assertEqual(got.tolist(), [[1.0]])

    def test_no_hole(self):
        got = val("y=numholes(polyshape([0 1 1 0],[0 0 1 1]));")
        self.assertEqual(got.tolist(), [[0.0]])

    def test_two_holes(self):
        got = val("pg=polyshape([0 6 6 0],[0 0 6 6]);"
                  "pg=addboundary(pg,[1 2 2 1],[1 1 2 2]);"
                  "pg=addboundary(pg,[3 4 4 3],[3 3 4 4]);"
                  "y=numholes(pg);")
        self.assertEqual(got.tolist(), [[2.0]])

    def test_empty_polyshape(self):
        got = val("y=numholes(polyshape());")
        self.assertEqual(got.tolist(), [[0.0]])

    def test_hole_orientation_independent(self):
        # hole boundary given clockwise and counter-clockwise
        got = val("pg=polyshape([0 4 4 0],[0 0 4 4]);"
                  "pg=addboundary(pg,[1 1 2 2],[1 2 2 1]);"
                  "y=numholes(pg);")
        self.assertEqual(got.tolist(), [[1.0]])

    def test_agrees_with_numregions_numboundaries(self):
        got = val("pg=polyshape([0 4 4 0],[0 0 4 4]);"
                  "pg=addboundary(pg,[1 2 2 1],[1 1 2 2]);"
                  "y=[numholes(pg) numregions(pg) numboundaries(pg)];")
        self.assertEqual(got.tolist(), [[1.0, 1.0, 2.0]])

    def test_wrong_input_errors(self):
        with self.assertRaises(Exception):
            mr.run_source("y=numholes([1 2 3]);")

    def test_wrong_arity_errors(self):
        with self.assertRaises(Exception):
            mr.run_source("y=numholes();")
        with self.assertRaises(Exception):
            mr.run_source("pg=polyshape([0 1 1 0],[0 0 1 1]);"
                          "y=numholes(pg,pg);")


if __name__ == "__main__":
    unittest.main()
