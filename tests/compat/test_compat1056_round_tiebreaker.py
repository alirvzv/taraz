#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1056 guard (Lane 1): round TieBreaker, closing defect
D1 of fuzz1051 (270/3161 mismatches, all TieBreaker calls
erroring).  Witness: same fuzz/fuzz1051.py before/after --
cases=3161 mismatches=270 -> mismatches=0.  Oracle: documented
MATLAB semantics (MathWorks round page, TieBreaker R2022a):
directions fromzero (default) / tozero / even / odd / plusinf
/ minusinf break exact halfway ties; forms round(X,TieBreaker=),
round(X,N,TieBreaker=), round(X,N,type,TieBreaker=) and the
char pair 'TieBreaker',direction.  floor/ceil/fix have no
TieBreaker in MATLAB and are unchanged."""
import unittest

import numpy as np

import mr

TIES = "[-2.5 -1.5 -0.5 0.5 1.5 2.5]"


def val(src, name="y"):
    return np.asarray(mr.run_source(src).env[name], dtype=float)


class TestRoundTieBreaker1056(unittest.TestCase):
    def test_six_directions(self):
        expected = {
            "fromzero": [-3, -2, -1, 1, 2, 3],
            "tozero": [-2, -1, 0, 0, 1, 2],
            "even": [-2, -2, 0, 0, 2, 2],
            "odd": [-3, -1, -1, 1, 1, 3],
            "plusinf": [-2, -1, 0, 1, 2, 3],
            "minusinf": [-3, -2, -1, 0, 1, 2],
        }
        for direction, exp in expected.items():
            got = val(f'y=round({TIES},TieBreaker="{direction}")')
            self.assertTrue(np.array_equal(got, [exp]), direction)

    def test_default_is_fromzero(self):
        self.assertTrue(np.array_equal(
            val(f"y=round({TIES})"),
            val(f'y=round({TIES},TieBreaker="fromzero")')))

    def test_non_ties_unaffected(self):
        for direction in ("even", "odd", "tozero", "plusinf",
                          "minusinf"):
            got = val("y=round([2.4 2.6 -2.4 -2.6],"
                      f'TieBreaker="{direction}")')
            self.assertTrue(
                np.array_equal(got, [[2, 3, -2, -3]]), direction)

    def test_with_n_decimals(self):
        self.assertEqual(val('y=round(1.25,1,TieBreaker="even")'),
                         [[1.2]])
        self.assertEqual(val('y=round(1.35,1,TieBreaker="even")'),
                         [[1.4]])
        self.assertEqual(val('y=round(2.015,2,TieBreaker="even")'),
                         [[2.02]])
        self.assertEqual(
            val('y=round(-1.25,1,TieBreaker="plusinf")'), [[-1.2]])
        self.assertEqual(
            val('y=round(1250,-2,TieBreaker="even")'), [[1200]])
        self.assertEqual(
            val("y=round(1250,-2,'decimals',TieBreaker=\"odd\")"),
            [[1300]])

    def test_with_significant(self):
        self.assertEqual(
            val("y=round(125,2,'significant',TieBreaker='even')"),
            [[120]])
        self.assertEqual(
            val("y=round(135,2,'significant',TieBreaker='even')"),
            [[140]])
        self.assertEqual(
            val("y=round(-125,2,'significant',"
                "TieBreaker='plusinf')"),
            [[-120]])

    def test_char_pair_and_case(self):
        self.assertTrue(np.array_equal(
            val("y=round([2.5 -2.5],'TieBreaker','tozero')"),
            [[2, -2]]))
        self.assertTrue(np.array_equal(
            val('y=round([2.5 3.5],tiebreaker="EVEN")'),
            [[2, 4]]))

    def test_complex_and_special(self):
        got = mr.run_source(
            'y=round(2.5-3.5i,TieBreaker="even")').env["y"]
        self.assertEqual(np.asarray(got, dtype=complex),
                         [[2 - 4j]])
        got = val('y=round([NaN Inf -Inf],TieBreaker="even")')
        self.assertTrue(np.isnan(got[0, 0]))
        self.assertTrue(np.array_equal(got[0, 1:],
                                       [np.inf, -np.inf]))
        self.assertEqual(
            np.asarray(mr.run_source(
                'y=round(zeros(0,3),TieBreaker="odd")'
            ).env["y"]).shape, (0, 3))

    def test_errors(self):
        for src in ['y=round(2.5,TieBreaker="bogus")',
                    "y=round(2.5,TieBreaker=3)",
                    "y=round(2.5,'TieBreaker')",
                    "y=round(1.5,0,'significant',"
                    "TieBreaker='even')",
                    "y=round(1.5,1,'bogus',TieBreaker='even')",
                    "y=round(1.5,1.5,TieBreaker='even')"]:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
