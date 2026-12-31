#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1026 guard: logical/bitwise + base-conversion family (Lane 2).

Witness: fuzz/fuzz1026.py (seed 10261026) -- 1,560 cases, 60
mismatches, all in the five defect classes D1-D5 below; the bitwise
core itself (typed/assumedtype/logical bitand/bitor/bitxor/bitcmp/
bitget/bitset/bitshift, shapes, swapbytes, scalar base conversion,
documented errors) had 0 mismatches.  Oracle: documented MATLAB
semantics from the MathWorks reference pages (read 2026-12-29)
computed independently with Python integers.  Octave is not on this
machine (`which octave` empty, 2026-12-29), so no Octave oracle.

TestBitwiseGreen pins correct behaviour.  TestBitwiseDefects1026 pins
D1-D5 as expectedFailure; lane 2 may not patch product code:
  D1 dec2bin/dec2hex/dec2base of an array returns a cell array
     instead of the documented 2-D char array (one padded row per
     element): class(dec2bin([1023 122 14])) is 'cell', size [3 1];
     MATLAB documents a 3x10 char array.  30/30 array checks.
  D2 dec2bin edge semantics missing: negative values error instead
     of two's complement (documented dec2bin(-1)='11111111',
     dec2bin(-16)='11110000'; typed int8/int16 likewise), fractional
     input errors instead of truncation (dec2bin(12.5)='1100'),
     minDigits=0 errors instead of dec2bin(0,0)='0'; dec2hex(12.5)
     and dec2hex(-1) likewise.  10/10 edge checks.
  D3 bitset V must be exactly 0/1: bitset(8,2,2) errors; documented
     "if V is nonzero, the bit is set to 1", so 10.  10/10 checks.
  D4 single inputs to bit* are accepted (returning double) although
     the documented Data Types exclude single.  7/7 checks.
  D5 bin2dec/hex2dec/base2dec of a multi-row char array error
     (char-matrix literal itself unsupported) instead of returning
     the documented numeric column vector; the cell form works.
     3/3 checks.
"""
import unittest

import numpy as np

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected, dtype=None):
    got = np.asarray(val(src))
    exp = np.asarray(expected)
    case.assertEqual(got.shape, exp.shape, src)
    case.assertTrue(np.array_equal(got.astype(object), exp.astype(object)),
                    f"{src}: {got} != {exp}")
    if dtype is not None:
        case.assertEqual(got.dtype.name, dtype, src)


class TestBitwiseGreen(unittest.TestCase):
    def test_binary_ops(self):
        assert_arr(self, "x=bitand(13,11)", [[9.0]], "float64")
        assert_arr(self, "x=bitor(13,11)", [[15.0]], "float64")
        assert_arr(self, "x=bitxor(-5,3,'int8')", [[-8.0]], "float64")
        assert_arr(self, "x=bitand(int8(-1),int8(15))", [[15]], "int8")
        assert_arr(self, "x=bitand(uint8(200),13)", [[8]], "uint8")
        assert_arr(self, "x=bitand(true,false)", [[False]], "bool")
        assert_arr(self, "x=bitand([13 11],[1;2])",
                   [[1.0, 1.0], [0.0, 2.0]], "float64")

    def test_cmp_get_set_shift(self):
        assert_arr(self, "x=bitcmp(uint8(13))", [[242]], "uint8")
        assert_arr(self, "x=bitcmp(13,'int8')", [[-14.0]], "float64")
        assert_arr(self, "x=bitget(13,[4 3 2 1])", [[1.0, 1.0, 0.0, 1.0]])
        assert_arr(self, "x=bitset(13,2,0)", [[13.0]])
        assert_arr(self, "x=bitshift(int8(100),1)", [[-56]], "int8")
        assert_arr(self, "x=bitshift(int8(-100),-1)", [[-50]], "int8")
        assert_arr(self, "x=bitshift(200,1,'uint8')", [[144.0]])
        assert_arr(self, "x=swapbytes(uint16(258))", [[513]], "uint16")

    def test_base_conversion_scalar(self):
        self.assertEqual(val("x=dec2bin(23,8)"), "00010111")
        self.assertEqual(val("x=dec2bin(23,1)"), "10111")
        self.assertEqual(val("x=dec2hex(255)"), "FF")
        self.assertEqual(val("x=dec2base(35,36)"), "Z")
        assert_arr(self, "x=bin2dec('10111')", [[23.0]])
        assert_arr(self, "x=hex2dec('ff')", [[255.0]])
        assert_arr(self, "x=base2dec('Z',36)", [[35.0]])
        assert_arr(self, "x=bin2dec({'101';'010'})", [[5.0], [2.0]])

    def test_documented_errors(self):
        for src in ["x=bitand(-1,255)", "x=bitand(13.5,11)",
                    "x=bitget(uint8(13),9)",
                    "x=bitand(uint8(13),uint8(11),'uint16')",
                    "x=bitset(300,5,'int8')", "x=bin2dec('102')",
                    "x=bitget(true,1)"]:
            with self.assertRaises(Exception, msg=src):
                val(src)


class TestBitwiseDefects1026(unittest.TestCase):
    @unittest.expectedFailure
    def test_d1_array_char_matrix(self):
        # MATLAB: 3x10 char array, rows padded to equal width.
        self.assertEqual(val("x=class(dec2bin([1023 122 14]))"), "char")
        assert_arr(self, "x=size(dec2bin([1023 122 14]))", [[3.0, 10.0]])

    @unittest.expectedFailure
    def test_d2_dec2bin_negative(self):
        self.assertEqual(val("x=dec2bin(-1)"), "11111111")
        self.assertEqual(val("x=dec2bin(-16)"), "11110000")
        self.assertEqual(val("x=dec2bin(int16(-1))"), "1111111111111111")

    @unittest.expectedFailure
    def test_d2_dec2bin_fractional_and_zero_digits(self):
        self.assertEqual(val("x=dec2bin(12.5)"), "1100")
        self.assertEqual(val("x=dec2bin(0,0)"), "0")
        self.assertEqual(val("x=dec2hex(-1)"), "FF")

    @unittest.expectedFailure
    def test_d3_bitset_nonzero_v(self):
        # Documented: V nonzero -> bit set to 1.
        assert_arr(self, "x=bitset(8,2,2)", [[10.0]])
        assert_arr(self, "x=bitset(uint8(8),2,-1)", [[10]], "uint8")

    @unittest.expectedFailure
    def test_d4_single_rejected(self):
        with self.assertRaises(Exception):
            val("x=bitand(single(13),single(11))")

    # Gholam: closed step1426, pin removed
    def test_d5_char_matrix_rows(self):
        assert_arr(self, "x=bin2dec(['101';'010'])", [[5.0], [2.0]])


if __name__ == "__main__":
    unittest.main()
