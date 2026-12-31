#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1277 guard: logical / bitwise, deep pass (Lane 2).

Witness: fuzz/fuzz1277.py (seed 12771277) -- 7,053 cases, 12,780
compared elements.  Green with 0 mismatches (6,492 cases): S01
element-wise & | ~ xor and or not incl. NaN/Inf truth, broadcasting
and typed operands; S02 all/any dim/vecdim/'all'/empty/3-D/sparse/
complex and all() ignoring NaN; S03 logical()/true/false/nnz;
S04 bitwise typed/assumedtype/array-k/swapbytes vs Python integers;
S05 base conversion scalar/cellstr; S06 short-circuit &&/||.
Last dedicated pass was step 1026 (bit ops + base conversion only;
its five defect classes are still open and not recounted here).
Defects (documented MATLAB semantics, MathWorks pages read this
run): D01 any() treats NaN as nonzero instead of ignoring it
(109/123); D02 char input to all/any/logical/not/dec2bin/dec2hex
rejected or mangled although Data Types list char (241/241);
D03 logical(complex) accepted instead of conversion error (31/31);
D04 ones/zeros/eye typename (integer/single) and ones/zeros/
true/false 'like',p prototype forms rejected (72/72); D05 surplus
arguments to all/any/not/nnz/islogical silently accepted (47/47).
Oracle-uncertain, not defects, not pinned here: complex operands
to &/~/xor (O01), vecdim duplicates/'ALL'/logical dim (O02),
bitmax('uint8') (O03), dec2base negative/fractional (O04).
Lane 1 closed all five classes (step 1282): the same script
reruns at 0 mismatches, so the defect tests below are plain
green tests now; tests/compat/test_compat1277.py is the
closure guard.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return mr.run_source(src).env[var]


def num(src):
    return np.asarray(getattr(val(src), "data", val(src)), dtype=float)


def txt(src):
    v = val(src)
    data = getattr(v, "data", v)
    return data.rstrip() if isinstance(data, str) else str(data)


class TestLogicalBitwiseGreen1277(unittest.TestCase):
    def test_elementwise_ops(self):
        np.testing.assert_array_equal(
            num("y=[1 0 2 NaN] & [1 1 0 1];"), [[1, 0, 0, 1]])
        np.testing.assert_array_equal(
            num("y=xor([1 0 NaN],[0 0 0]);"), [[1, 0, 1]])
        np.testing.assert_array_equal(num("y=~[0 2 NaN];"), [[1, 0, 0]])
        np.testing.assert_array_equal(
            num("y=[1;0] | [0 1 0];"), [[1, 1, 1], [0, 1, 0]])
        self.assertEqual(txt("y=class(uint8([1 0]) & uint8([1 1]));"),
                         "logical")

    def test_all_any_core(self):
        np.testing.assert_array_equal(
            num("y=all([1 2;3 0]);"), [[1, 0]])
        np.testing.assert_array_equal(
            num("y=any([0 2;0 0],2);"), [[1], [0]])
        np.testing.assert_array_equal(
            num("y=all([1 2;3 4],[1 2]);"), [[1]])
        np.testing.assert_array_equal(
            num("y=any([0 0;0 1],'all');"), [[1]])
        np.testing.assert_array_equal(num("y=all([1 NaN]);"), [[1]])
        np.testing.assert_array_equal(num("y=all([]);"), [[1]])
        np.testing.assert_array_equal(num("y=any([]);"), [[0]])
        np.testing.assert_array_equal(
            num("y=all(sparse([1 0;1 1]));"), [[1, 0]])

    def test_logical_true_false_nnz(self):
        np.testing.assert_array_equal(
            num("y=logical([0 2 -3 Inf]);"), [[0, 1, 1, 1]])
        np.testing.assert_array_equal(num("y=size(true(2,3));"), [[2, 3]])
        np.testing.assert_array_equal(num("y=nnz([1 0 2;0 3 0]);"), [[3]])
        with self.assertRaises(Exception):
            val("y=logical(NaN);")

    def test_bitwise_core(self):
        np.testing.assert_array_equal(
            num("y=double(bitand(int16(-1),int16(255)));"), [[255]])
        np.testing.assert_array_equal(
            num("y=bitshift(6,5:7,'uint8');"), [[192, 128, 0]])
        np.testing.assert_array_equal(
            num("y=bitget(13,4:-1:1);"), [[1, 1, 0, 1]])
        np.testing.assert_array_equal(
            num("y=double(swapbytes(uint16(258)));"), [[513]])
        self.assertEqual(txt("y=class(bitcmp(uint8(0)));"), "uint8")

    def test_base_conversion_and_short_circuit(self):
        self.assertEqual(txt("y=dec2base(35,36);"), "Z")
        np.testing.assert_array_equal(
            num("y=bin2dec({'101';'010'});"), [[5], [2]])
        np.testing.assert_array_equal(
            num("y=0 && undefinedvar1277;"), [[0]])
        np.testing.assert_array_equal(
            num("y=1 || undefinedvar1277;"), [[1]])


class TestLogicalBitwiseDefects1277(unittest.TestCase):
    def test_d01_any_ignores_nan(self):
        np.testing.assert_array_equal(num("y=any([0 NaN]);"), [[0]])
        np.testing.assert_array_equal(num("y=any(NaN);"), [[0]])

    def test_d02_char_input(self):
        np.testing.assert_array_equal(
            num("y=logical(char([97 0 98]));"), [[1, 0, 1]])
        np.testing.assert_array_equal(
            num("y=not(char([0 97]));"), [[1, 0]])
        np.testing.assert_array_equal(num("y=all('ab');"), [[1]])
        np.testing.assert_array_equal(num("y=any(char(0));"), [[0]])
        self.assertEqual(txt("y=dec2bin(char(5));"), "101")
        self.assertEqual(txt("y=dec2hex(char(255));"), "FF")

    def test_d03_logical_complex_errors(self):
        with self.assertRaises(Exception):
            val("y=logical(complex(1,1));")

    def test_d04_typename_and_like(self):
        self.assertEqual(txt("y=class(ones(2,3,'uint8'));"), "uint8")
        self.assertEqual(txt("y=class(zeros(2,'single'));"), "single")
        self.assertEqual(
            txt("y=class(ones(2,3,'like',uint8(1)));"), "uint8")
        self.assertEqual(
            txt("y=class(true(2,3,'like',sparse(true)));"), "logical")
        np.testing.assert_array_equal(
            num("y=issparse(zeros(2,3,'like',sparse(1)));"), [[1]])

    def test_d05_surplus_arguments_error(self):
        with self.assertRaises(Exception):
            val("y=all([1 2],2,'all');")
        with self.assertRaises(Exception):
            val("y=not(1,2);")
        with self.assertRaises(Exception):
            val("y=nnz([1 0],2);")


if __name__ == "__main__":
    unittest.main()
