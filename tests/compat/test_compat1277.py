#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1282 guard (Lane 1): fuzz1277 defect classes D01-D05 closed.

Witness: fuzz/fuzz1277.py rerun after the fix -- 7,053 cases,
mismatches 500 -> 0 (D01 any/NaN 109 -> 0, D02 char input
241 -> 0, D03 logical(complex) 31 -> 0, D04 typename/'like'
72 -> 0, D05 surplus args 47 -> 0; green sections S01-S06 and
oracle-uncertain O01-O04 stayed at 0).  Semantics per the
MathWorks pages read in step 1277: any/all ignore NaN elements,
char is in the Data Types of all/any/logical/not/dec2bin/
dec2hex and is read by code point, complex values cannot be
converted to logical, ones/zeros/eye take a typename or
'like', p prototype (true/false only 'like' with a logical
prototype), and surplus inputs are errors.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return mr.run_source(src).env[var]


def num(src):
    v = val(src)
    return np.asarray(getattr(v, "data", v), dtype=float)


def txt(src):
    v = val(src)
    data = getattr(v, "data", v)
    return data.rstrip() if isinstance(data, str) else str(data)


class TestFuzz1277Closed(unittest.TestCase):
    def test_d01_any_ignores_nan(self):
        np.testing.assert_array_equal(num("y=any([0 NaN]);"), [[0]])
        np.testing.assert_array_equal(num("y=any(NaN);"), [[0]])
        np.testing.assert_array_equal(
            num("y=any([0 NaN],'all');"), [[0]])
        np.testing.assert_array_equal(
            num("y=any([0 1 NaN]);"), [[1]])
        np.testing.assert_array_equal(num("y=all([1 NaN]);"), [[1]])
        np.testing.assert_array_equal(
            num("y=any(sparse([0 NaN]));"), [[0]])
        np.testing.assert_array_equal(
            num("y=any(single([0 NaN]));"), [[0]])

    def test_d02_char_input(self):
        np.testing.assert_array_equal(
            num("y=logical(char([97 0 98]));"), [[1, 0, 1]])
        np.testing.assert_array_equal(
            num("y=not(char([0 97]));"), [[1, 0]])
        np.testing.assert_array_equal(num("y=~'a';"), [[0]])
        np.testing.assert_array_equal(
            num("y=~char([0 97]);"), [[1, 0]])
        np.testing.assert_array_equal(num("y=all('ab');"), [[1]])
        np.testing.assert_array_equal(num("y=any(char(0));"), [[0]])
        np.testing.assert_array_equal(
            num("y=all(char([97 0]));"), [[0]])
        self.assertEqual(txt("y=dec2bin(char(5));"), "101")
        self.assertEqual(txt("y=dec2hex(char(255));"), "FF")

    def test_d03_logical_complex_errors(self):
        for src in ("y=logical(complex(1,1));",
                    "y=logical(complex(0,0));",
                    "y=logical([1+1i 0]);",
                    "y=logical(NaN);"):
            with self.assertRaises(Exception, msg=src):
                val(src)
        np.testing.assert_array_equal(
            num("y=logical([0 2 -3 Inf]);"), [[0, 1, 1, 1]])

    def test_d04_typename_and_like(self):
        for cls in ("single", "int8", "int16", "int32", "int64",
                    "uint8", "uint16", "uint32", "uint64"):
            for fn in ("ones", "zeros", "eye"):
                self.assertEqual(
                    txt(f"y=class({fn}(2,3,'{cls}'));"), cls)
                self.assertEqual(
                    txt(f"y=class({fn}('{cls}'));"), cls)
        np.testing.assert_array_equal(
            num("y=size(ones('uint8'));"), [[1, 1]])
        np.testing.assert_array_equal(
            num("y=eye(2,'uint8');"), [[1, 0], [0, 1]])
        self.assertEqual(
            txt("y=class(ones(2,3,'like',uint8(1)));"), "uint8")
        self.assertEqual(
            txt("y=class(zeros(2,3,'like',single(1)));"), "single")
        self.assertEqual(
            txt("y=class(ones(2,3,'like',true));"), "logical")
        self.assertEqual(
            txt("y=class(eye(2,3,'like',uint8(1)));"), "uint8")
        self.assertEqual(
            txt("y=class(true(2,3,'like',sparse(true)));"),
            "logical")
        np.testing.assert_array_equal(
            num("y=issparse(true(2,3,'like',sparse(true)));"), [[1]])
        np.testing.assert_array_equal(
            num("y=issparse(zeros(2,3,'like',sparse(1)));"), [[1]])
        np.testing.assert_array_equal(
            num("y=isreal(zeros(2,'like',complex(1,1)));"), [[0]])
        np.testing.assert_array_equal(
            num("y=size(false(2,3,'like',false));"), [[2, 3]])
        # pre-existing forms stay put
        np.testing.assert_array_equal(
            num("y=ones(2,2,'logical');"), [[1, 1], [1, 1]])
        np.testing.assert_array_equal(num("y=size(ones());"), [[0, 0]])
        np.testing.assert_array_equal(num("y=true(2,3);"),
                                      [[1, 1, 1], [1, 1, 1]])

    def test_d05_surplus_arguments_error(self):
        for src in ("y=all([1 2],2,'all');",
                    "y=any([1 2],'all',2);",
                    "y=all([1 0],1,2);",
                    "y=any([1 0],'all','all');",
                    "y=not(1,2);",
                    "y=nnz([1 0],2);",
                    "y=islogical(true,true);"):
            with self.assertRaises(Exception, msg=src):
                val(src)
        np.testing.assert_array_equal(num("y=nnz([1 0 2]);"), [[2]])
        np.testing.assert_array_equal(
            num("y=islogical(true);"), [[1]])


if __name__ == "__main__":
    unittest.main()
