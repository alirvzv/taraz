#!/usr/bin/env python3
"""Guard for Plan-2 step 103: int2bit / bit2int conversion.

Both were undefined, so the documented MathWorks symbol-mapping
workflows (int2bit(txSym, log2(M), true) feeding a modulator and
bit2int(rxBits, log2(M), true) recovering symbols) died at the
first call even though pskmod/qammod/apskmod bit input and
de2bi/bi2de existed.

Witnesses are documented or hand-known facts, not the
implementation: int2bit([12 5], 4) is the 4x2 matrix whose
columns are 1100 and 0101 (MSB first, the documented example);
the documented matrix example int8([10 6 14; 11 5 9]) with
n=4 and msbfirst=false gives an 8x3 matrix whose first rows
are the LSB-first bits of 10, 6, 14 (0101, 0110, 0111 read
LSB-first) then of 11, 5, 9.  Output rows are n times the
input rows, other dimensions unchanged, and only the n least
significant bits are kept, so -1 in 4 bits is 1111 and 18 in
4 bits is 0010.  bit2int inverts each group of n column-wise
bits; with IsSigned=true the group is two's complement, so
the documented signed example recovers its values only at
n=9, not n=8 (values needing nine bits).  Round trips are
exact for every value in range, both bit orders, matrices
and 3-D arrays.
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


class TestInt2Bit(unittest.TestCase):
    def test_documented_row_vector(self):
        e = env("y = int2bit([12 5], 4);")
        np.testing.assert_array_equal(
            arr(e, "y"),
            [[1, 0], [1, 1], [0, 0], [0, 1]])

    def test_documented_matrix_lsb_first(self):
        e = env("x = [10 6 14; 11 5 9];"
                "y = int2bit(x, 4, false);")
        # LSB-first: 10 -> 0,1,0,1 ; 6 -> 0,1,1,0 ;
        # 14 -> 0,1,1,1 ; then 11, 5, 9 likewise.  The
        # documented output indeed starts 0 0 0 / 1 1 1.
        np.testing.assert_array_equal(
            arr(e, "y"),
            [[0, 0, 0], [1, 1, 1], [0, 1, 1], [1, 0, 1],
             [1, 1, 1], [1, 0, 0], [0, 1, 0], [1, 0, 1]])

    def test_msbfirst_true_and_numeric_flag(self):
        e = env("a = int2bit(5, 4, true);"
                "b = int2bit(5, 4, 1);"
                "c = int2bit(5, 4, 0);")
        np.testing.assert_array_equal(
            arr(e, "a").ravel(), [0, 1, 0, 1])
        np.testing.assert_array_equal(arr(e, "a"), arr(e, "b"))
        np.testing.assert_array_equal(
            arr(e, "c").ravel(), [1, 0, 1, 0])

    def test_least_significant_bits_only(self):
        e = env("a = int2bit(18, 4); b = int2bit(-1, 4);"
                "c = int2bit(-3, 4);")
        np.testing.assert_array_equal(
            arr(e, "a").ravel(), [0, 0, 1, 0])
        np.testing.assert_array_equal(
            arr(e, "b").ravel(), [1, 1, 1, 1])
        np.testing.assert_array_equal(
            arr(e, "c").ravel(), [1, 1, 0, 1])

    def test_shape_3d(self):
        e = env("x = zeros(2, 3, 2); x(2, 3, 2) = 7;"
                "y = int2bit(x, 3); s = size(y);")
        np.testing.assert_array_equal(
            arr(e, "s").ravel(), [6, 3, 2])
        self.assertEqual(arr(e, "y")[3:, 2, 1].tolist(),
                         [1.0, 1.0, 1.0])


class TestBit2Int(unittest.TestCase):
    def test_documented_inverse(self):
        e = env("y = int2bit([12 5], 4);"
                "x = bit2int(y, 4);")
        np.testing.assert_array_equal(
            arr(e, "x").ravel(), [12, 5])

    def test_lsb_first_inverse(self):
        e = env("x = [10 6 14; 11 5 9];"
                "y = int2bit(x, 4, false);"
                "z = bit2int(y, 4, false);")
        np.testing.assert_array_equal(arr(e, "z"), arr(e, "x"))

    def test_signed_two_complement(self):
        # Documented behaviour: values needing nine bits do
        # not survive an 8-bit signed round trip, but do at 9.
        e = env("x = [200 255 103 128];"
                "y8 = int2bit(x, 8);"
                "a = bit2int(y8, 8, 'IsSigned', true);"
                "y9 = int2bit(x, 9);"
                "b = bit2int(y9, 9, 'IsSigned', true);"
                "c = bit2int(y8, 8);")
        np.testing.assert_array_equal(
            arr(e, "a").ravel(), [-56, -1, 103, -128])
        np.testing.assert_array_equal(
            arr(e, "b").ravel(), [200, 255, 103, 128])
        np.testing.assert_array_equal(
            arr(e, "c").ravel(), [200, 255, 103, 128])

    def test_signed_negative_round_trip(self):
        e = env("x = [-128 -1 0 127];"
                "y = int2bit(x, 8);"
                "z = bit2int(y, 8, true, 'IsSigned', true);")
        np.testing.assert_array_equal(
            arr(e, "z").ravel(), [-128, -1, 0, 127])

    def test_round_trip_all_values_both_orders(self):
        e = env("x = (0:15)';"
                "a = bit2int(int2bit(x, 4), 4);"
                "b = bit2int(int2bit(x, 4, false), 4, false);")
        np.testing.assert_array_equal(
            arr(e, "a").ravel(), np.arange(16))
        np.testing.assert_array_equal(
            arr(e, "b").ravel(), np.arange(16))

    def test_symbol_mapping_workflow(self):
        # Documented pattern: symbols -> bits -> symbols.
        e = env("sym = [0 1 2 3 3 2 1 0]';"
                "bits = int2bit(sym, 2, true);"
                "back = bit2int(bits, 2, true);")
        np.testing.assert_array_equal(
            arr(e, "back").ravel(), arr(e, "sym").ravel())
        self.assertEqual(arr(e, "bits").shape, (16, 1))


class TestIntBitErrors(unittest.TestCase):
    def test_bad_n(self):
        for src in ("y = int2bit(5, 0);",
                    "y = int2bit(5, 2.5);",
                    "y = bit2int([1;0], 0);"):
            with self.assertRaises(EvalError):
                env(src)

    def test_non_integer_and_complex(self):
        for src in ("y = int2bit(5.5, 4);",
                    "y = int2bit(1i, 4);"):
            with self.assertRaises(EvalError):
                env(src)

    def test_bit2int_shape_and_values(self):
        for src in ("y = bit2int([1;0;1], 2);",
                    "y = bit2int([1;2], 2);",
                    "y = bit2int([1;0], 2, 'IsSigned', 2);",
                    "y = bit2int([1;0], 2, 'Nope', true);"):
            with self.assertRaises(EvalError):
                env(src)


if __name__ == "__main__":
    unittest.main()
