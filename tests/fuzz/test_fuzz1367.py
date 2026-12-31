#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1367 guard: D08 regexp deep + D10 compose oracle audit (Lane 4).

Witness: fuzz/fuzz1367.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 4,011 elements, 492 mismatches, green 1,180, D08 40
and D10 40 unchanged; corrected pinned 400 before the D10 audit
(D05 oracle error 42 and O01 oracle-uncertain 50 excluded).
Extension 216 cases: E01 adjacent documented surface 48/48 green
(explicit regexp outkeys, single-output start, compose column
forms); X01 D08 two-output no-outkey 48/48 failing (start, end,
once, ignorecase, regexpi, cell and string-array input, no-match,
tilde); X02 D08 3-7 outputs in legacy default order
(start,end,tokenExtents,match,tokens,names,split) 36/36 failing;
E02 documented row-wise compose 36/36 green, proving D10's
elementwise row-vector want is an oracle error (compose is
row-wise: A1 with two columns consumes both operators, A2 adds
an output column); N07 documented 'forceCellOutput' option
24/24 failing, new adjacent defect; O04 oracle-uncertain 24
(compose string-row kinds, char-matrix data, string-array
formatSpec), not pinned.  Corrected pinned after the D10 audit:
400 - 40 = 360, plus N07 24 catalogued separately; X01/X02 deepen
D08 and must not be added to the pinned count.
"""
import unittest

import mr


def run(src):
    return mr.run_source(src).env["y"]


class TestAdjacentGreen1367(unittest.TestCase):
    def test_regexp_explicit_outkeys(self):
        got = run("[st,en]=regexp('a1b22','\\d+','start','end');"
                  "y=en;")
        self.assertEqual(got.tolist(), [[2.0, 5.0]])
        got = run("y=regexp('a1b22','\\d+');")
        self.assertEqual(got.tolist(), [[2.0, 4.0]])

    def test_compose_column_forms(self):
        got = run("y=compose('%d-%s',[1;2],[\"a\";\"b\"]);")
        self.assertEqual(got.data, [["1-a"], ["2-b"]])
        got = run("y=compose(\"%d.^2 = %d\",[1;2;3],[1;4;9]);")
        self.assertEqual(got.data,
                         [["1.^2 = 1"], ["2.^2 = 4"],
                          ["3.^2 = 9"]])

    def test_compose_documented_rowwise_d10_audit(self):
        # D10 want {'1-3','2-4'} was an oracle error: documented
        # compose is row-wise, A1 consumes both operators and A2
        # adds an output column.
        got = run("y=compose('%d-%d',[1 2],[3 4]);")
        self.assertEqual(got.data, [["1-2", "3-4"]])
        got = run("y=compose('%d-%d|%d-%d',[1 2;3 4],[5 6;7 8]);")
        self.assertEqual(got.data,
                         [["1-2|5-6"], ["3-4|7-8"]])
        got = run("y=compose('%d-%d-%d',[1;2],[3;4]);")
        self.assertEqual(got.data, [["1-3-%d"], ["2-4-%d"]])


class TestRegexpDefects1367(unittest.TestCase):
    def test_x01_two_output_no_outkey(self):
        got = run("[st,en]=regexp('a1b22','\\d+');y=en;")
        self.assertEqual(got.tolist(), [[2.0, 5.0]])

    def test_x01_two_output_once_and_regexpi(self):
        got = run("[st,en]=regexp('a1b22','\\d+','once');"
                  "y=[st en];")
        self.assertEqual(got.tolist(), [[2.0, 2.0]])
        got = run("[st,en]=regexpi('A1B22','[a-z]+');y=en;")
        self.assertEqual(got.tolist(), [[1.0, 3.0]])

    def test_x02_three_output_token_extents(self):
        got = run("[st,en,te]=regexp('a1 b22',"
                  "'([a-z]+)(\\d+)');y=te{2};")
        self.assertEqual(got.tolist(), [[4.0, 4.0], [5.0, 6.0]])

    def test_x02_seven_output_split(self):
        got = run("[st,en,te,m,tok,nm,sp]=regexp('a1 b2',"
                  "'([a-z])(\\d)');y=sp;")
        self.assertEqual(got.data, [["", " ", ""]])

    def test_n07_force_cell_output(self):
        got = run("y=regexp('a1b22','\\d+','forceCellOutput');")
        self.assertEqual(got.data[0][0].tolist(), [[2.0, 4.0]])


if __name__ == "__main__":
    unittest.main()
