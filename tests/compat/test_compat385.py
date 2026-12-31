#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 385 guard: bitwise/base-conversion defects D1-D5 of
fuzz382-fa.md, closed in ext_compat385.py plus the bare-bitmax
name in mr.py.  The fuzz382 differential went 544/12156 ->
72/12156; the 72 are its precision section, whose reference
expected dec2bin(2^64) = '1' + 64 zeros, bitand(2^64,1) = 0 and
bitcmp(2^64) = 2^64.  MathWorks documents a double dec2bin/
dec2hex input as < 2^64 and a double bitwise input as uint64
with every element in range, so all three are errors and that
sub-claim is rejected.  No new builtin names (3050 before and
after).
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    return env(src)[var]


class TestTyped385(unittest.TestCase):
    def test_d1_catalogue_examples(self):
        v = val("x=bitshift(uint8(1),8);")
        self.assertEqual(v.dtype, np.uint8)
        self.assertEqual(v.tolist(), [[0]])
        v = val("x=bitcmp(uint8(5));")
        self.assertEqual((v.dtype, v.tolist()), (np.uint8, [[250]]))
        v = val("x=bitand(int8(-1),int8(15));")
        self.assertEqual((v.dtype, v.tolist()), (np.int8, [[15]]))
        v = val("x=bitand(uint8(255),uint8(15));")
        self.assertEqual((v.dtype, v.tolist()), (np.uint8, [[15]]))

    def test_d1_width_and_sign_from_class(self):
        # arithmetic right shift for signed, logical otherwise
        self.assertEqual(val("x=bitshift(int8(-8),-2);").tolist(),
                         [[-2]])
        self.assertEqual(val("x=bitshift(uint8(128),-1);").tolist(),
                         [[64]])
        self.assertEqual(val("x=bitcmp(int8(-11));").tolist(),
                         [[10]])
        self.assertEqual(val("x=bitor(int16(-5),int16(6));").dtype,
                         np.int16)
        self.assertEqual(val("x=bitxor(uint32(12),uint32(10));")
                         .tolist(), [[6]])
        # bitget/bitset keep the class of A too
        v = val("x=bitget(int8(-11),8:-1:1);")
        self.assertEqual(v.dtype, np.int8)
        self.assertEqual(v.tolist(), [[1, 1, 1, 1, 0, 1, 0, 1]])
        v = val("x=bitset(uint8(5),8);")
        self.assertEqual((v.dtype, v.tolist()), (np.uint8, [[133]]))
        v = val("x=bitset(int8(5),8,1);")
        self.assertEqual(v.tolist(), [[-123]])

    def test_d1_scalar_double_and_mixed_types(self):
        v = val("x=bitand(uint8(255),15);")
        self.assertEqual((v.dtype, v.tolist()), (np.uint8, [[15]]))
        v = val("x=bitand(15,uint8(255));")
        self.assertEqual((v.dtype, v.tolist()), (np.uint8, [[15]]))
        for src in ("x=bitand(uint8(1),int16(1));",
                    "x=bitand(uint8([1 2]),[1 1]);",
                    "x=bitand(uint8(255),256);",
                    "x=bitshift(uint8(1),1,'uint16');",
                    "x=bitcmp(uint8(5),'int8');",
                    "x=bitget(uint8(5),9);",
                    "x=bitset(uint8(5),9);"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)

    def test_d1_exact_64bit(self):
        v = val("x=uint64(9007199254740991);")
        self.assertEqual(int(v[0, 0]), 9007199254740991)
        v = val("x=int64(-9007199254740991);")
        self.assertEqual(int(v[0, 0]), -9007199254740991)
        v = val("x=cast(9007199254740991,'uint64');")
        self.assertEqual(int(v[0, 0]), 9007199254740991)
        self.assertEqual(
            val("x=dec2bin(uint64(18446744073709551615));"),
            "1" * 64)
        v = val("x=bitcmp(uint64(0));")
        self.assertEqual(int(v[0, 0]), 18446744073709551615)
        # conversion rounding/saturation unchanged
        self.assertEqual(val("x=uint64(2.5);").tolist(), [[3]])
        self.assertEqual(val("x=int64(NaN);").tolist(), [[0]])
        self.assertEqual(int(val("x=uint64(Inf);")[0, 0]),
                         18446744073709551615)


class TestLogical385(unittest.TestCase):
    def test_d2_logical_class_kept(self):
        self.assertEqual(val("x=class(bitand(true,true));"),
                         "logical")
        v = val("x=bitor([true false],[false false]);")
        self.assertEqual(v.dtype, bool)
        self.assertEqual(v.tolist(), [[True, False]])
        v = val("x=bitxor(true,false);")
        self.assertEqual((v.dtype, v.tolist()), (bool, [[True]]))
        v = val("x=bitand(true,1);")
        self.assertEqual((v.dtype, v.tolist()), (bool, [[True]]))

    def test_d2_logical_not_a_bitwise_a(self):
        for src in ("x=bitshift(true,1);", "x=bitcmp(true);",
                    "x=bitget(true,1);", "x=bitset(true,2);",
                    "x=bitand(true,uint8(1));",
                    "x=bitand(true,true,'uint8');"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)


class TestBareBitmax385(unittest.TestCase):
    def test_d3_bare_bitmax(self):
        self.assertEqual(val("x=bitmax;")[0, 0], float(2 ** 53))
        self.assertEqual(val("x=bitmax();")[0, 0], float(2 ** 53))
        self.assertEqual(val("x=bitmax('uint8');").dtype, np.uint8)
        # a variable of the same name still wins
        self.assertEqual(val("bitmax=7; x=bitmax;")[0, 0], 7)


class TestWrap385(unittest.TestCase):
    def test_d4_2_64_is_an_error_not_a_wrap(self):
        for src in ("x=dec2bin(2^64);", "x=dec2hex(2^64);",
                    "x=dec2base(2^64,2);", "x=bitand(2^64,1);",
                    "x=bitor(2^64,1);", "x=bitcmp(2^64);",
                    "x=bitshift(2^64,0);", "x=bitget(2^64,1);",
                    "x=bitset(2^64,1);"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)

    def test_d4_below_the_bound_still_works(self):
        self.assertEqual(val("x=dec2bin(2^64-2048);"),
                         "1" * 53 + "0" * 11)
        self.assertEqual(val("x=bitand(2^53,2^53);")[0, 0],
                         float(2 ** 53))
        self.assertEqual(val("x=bitcmp(0);")[0, 0],
                         float(2 ** 64))


class TestInvalid385(unittest.TestCase):
    def test_d5_catalogue_cases(self):
        for src in ("x=bitcmp(5,2.5);", "x=bitcmp(5,16,'uint8');",
                    "x=bitcmp(5,4,8);", "x=bitcmp(5,'uint8',4);",
                    "x=dec2bin(5,2.5);", "x=dec2base(10,2.5);"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)

    def test_d5_same_class_of_argument(self):
        for src in ("x=dec2hex(5,2.5);", "x=dec2base(10,2,2.5);",
                    "x=base2dec('10',2.5);", "x=bitcmp(5,[4 4]);",
                    "x=bitcmp(uint8(5),16);", "x=bitcmp(5,NaN);",
                    "x=dec2bin(5,[8 8]);", "x=dec2base(10,'2');"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)

    def test_legacy_bitcmp_n_kept(self):
        self.assertEqual(val("x=bitcmp(5,4);")[0, 0], 10)
        self.assertEqual(val("x=bitcmp(5,8,'uint8');")[0, 0], 250)
        v = val("x=bitcmp(uint8(5),4);")
        self.assertEqual((v.dtype, v.tolist()), (np.uint8, [[10]]))
        self.assertEqual(val("x=bitcmp(5,'uint8');")[0, 0], 250)

    def test_double_paths_unchanged(self):
        self.assertEqual(val("x=bitand(12,10);").tolist(), [[8.0]])
        self.assertEqual(val("x=bitshift(-8,-2,'int8');")[0, 0],
                         -2)
        self.assertEqual(val("x=bitget(13,[1 2 3 4]);").tolist(),
                         [[1.0, 0.0, 1.0, 1.0]])
        self.assertEqual(val("x=dec2bin(13,6);"), "001101")
        self.assertEqual(val("x=dec2base(35,36);"), "Z")
        self.assertEqual(val("x=base2dec('Z',36);")[0, 0], 35)
        # The hard-coded 3052 of step 385 went stale as the registry
        # grew (7,426+ since); what this module must still guarantee
        # is overrides only -- help covers exactly the builtin set,
        # which test_mr pins for the whole registry.
        self.assertGreaterEqual(len(mr.BUILTINS), 3052)
        self.assertEqual(len(mr.BUILTIN_HELP), len(mr.BUILTINS))


if __name__ == "__main__":
    unittest.main()
