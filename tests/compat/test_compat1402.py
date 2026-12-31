#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1402 guard: fillmissing on string arrays (fuzz1320 D06).

Documented MathWorks semantics: for a string array the fill
methods are 'constant' (string/char scalar fill value, or a
vector with one value per column), 'previous', 'next' and
'nearest' (equidistant defaults to next); 'EndValues' defaults
to 'extrap', i.e. the method itself, and also accepts 'none',
'previous', 'next' and 'nearest' (a scalar EndValues is
numeric/duration/datetime only).  Interpolation and moving
methods are not string methods and error.  The numeric path is
the ext implementation, delegated unchanged; the second output
keeps the Taraz info-struct extension, as on the numeric path.
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env["y"]


def sdata(src):
    return run(src).data


class TestFillmissingString1402(unittest.TestCase):
    def test_constant_row_col_none(self):
        # the three D06 shapes from fuzz1320
        self.assertEqual(
            sdata('y=fillmissing(["a" string(missing) "b"],'
                  "'constant',\"x\");"),
            [["a", "x", "b"]])
        self.assertEqual(
            sdata('y=fillmissing(["a";string(missing)],'
                  "'constant',\"x\");"),
            [["a"], ["x"]])
        self.assertEqual(
            sdata("y=fillmissing([\"a\" \"b\"],'constant',\"x\");"),
            [["a", "b"]])

    def test_constant_char_and_per_column(self):
        self.assertEqual(
            sdata("y=fillmissing([\"a\" string(missing)],"
                  "'constant','x');"),
            [["a", "x"]])
        self.assertEqual(
            sdata('y=fillmissing([string(missing) string(missing);'
                  '"a" "b"],\'constant\',["x" "y"]);'),
            [["x", "y"], ["a", "b"]])
        self.assertEqual(
            sdata('y=fillmissing(["a" string(missing);'
                  'string(missing) "b"],\'constant\',["x";"y"],2);'),
            [["a", "x"], ["y", "b"]])

    def test_previous_next_nearest(self):
        self.assertEqual(
            sdata("y=fillmissing([\"a\" string(missing)],"
                  "'previous');"),
            [["a", "a"]])
        self.assertEqual(
            sdata("y=fillmissing([string(missing) \"b\"],'next');"),
            [["b", "b"]])
        # equidistant nearest defaults to next
        self.assertEqual(
            sdata('y=fillmissing(["a" string(missing) "b"],'
                  "'nearest');"),
            [["a", "b", "b"]])
        self.assertEqual(
            sdata('y=fillmissing(["a" string(missing) '
                  'string(missing) "b"],\'previous\');'),
            [["a", "a", "a", "b"]])

    def test_end_values(self):
        # default 'extrap' is the method itself: a leading gap
        # has no previous value and stays missing
        self.assertEqual(
            sdata("y=fillmissing([string(missing) \"b\"],"
                  "'previous');"),
            [[None, "b"]])
        self.assertEqual(
            sdata("y=fillmissing([string(missing) \"b\"],"
                  "'previous','EndValues','next');"),
            [["b", "b"]])
        self.assertEqual(
            sdata('y=fillmissing(["a" string(missing)],'
                  "'constant',\"x\",'EndValues','none');"),
            [["a", None]])

    def test_dim_maxgap_missing_locations(self):
        self.assertEqual(
            sdata('y=fillmissing(["a" string(missing);'
                  '"b" string(missing)],\'previous\',2);'),
            [["a", "a"], ["b", "b"]])
        # interior gap distance 2 (sample points 1..3) > MaxGap 1
        self.assertEqual(
            sdata('y=fillmissing(["a" string(missing) "b"],'
                  "'previous','MaxGap',1);"),
            [["a", None, "b"]])
        self.assertEqual(
            sdata('y=fillmissing(["a" "b"],\'constant\',"x",'
                  "'MissingLocations',[false true]);"),
            [["a", "x"]])

    def test_info_and_errors(self):
        got = run('[y,info]=fillmissing(["a" string(missing)],'
                  "'constant',\"x\");y=info.filled;")
        self.assertEqual(np.asarray(got, dtype=float).tolist(),
                         [[1.0]])
        with self.assertRaises(Exception):
            run("y=fillmissing([\"a\" string(missing)],'linear');")
        with self.assertRaises(Exception):
            run("y=fillmissing([\"a\" string(missing)],"
                "'constant',0);")
        with self.assertRaises(Exception):
            run("y=fillmissing([\"a\" string(missing)],"
                "'previous','EndValues',\"x\");")

    def test_numeric_path_unchanged(self):
        # delegation to the ext implementation, before and after
        # a string call (lazy-load re-seat)
        got = run("y=fillmissing([1 NaN 3],'linear');")
        self.assertEqual(np.asarray(got, dtype=float).tolist(),
                         [[1.0, 2.0, 3.0]])
        self.assertEqual(
            sdata("y=fillmissing([\"a\" string(missing)],"
                  "'constant',\"x\");"),
            [["a", "x"]])
        got = run("y=fillmissing([1 NaN 3],'previous');")
        self.assertEqual(np.asarray(got, dtype=float).tolist(),
                         [[1.0, 1.0, 3.0]])


if __name__ == "__main__":
    unittest.main()
