#!/usr/bin/env python3
"""Guard for Plan-2 step 104: Reed-Solomon and BCH block codes.

rsgenpoly/rsenc/rsdec, bchgenpoly/bchenc/bchdec, bchnumerr
and primpoly were all undefined, so the documented MathWorks
error-correction workflows (rsgenpoly -> rsenc -> rsdec and
bchgenpoly -> bchenc -> bchdec) died at the first call even
though Hamming/cyclic block coding (step 95), convolutional
coding (step 94) and interleaving (step 96) existed.  Taraz
has no gf class, so messages and codewords are plain numeric
rows (one codeword per row, leftmost symbol most
significant) over GF(2^m) with the documented default
primitive polynomials (m=3: D^3+D+1, m=4: D^4+D+1,
m=5: D^5+D^2+1, m=8: D^8+D^4+D^3+D^2+1, ...).

Witnesses are documented or hand-known facts, not the
implementation: rsgenpoly(7,3) is [1 3 1 2 3] and the
documented rsenc example maps [2 7 3; 4 0 6] to
[2 7 3 3 6 7 6; 4 0 6 4 2 2 0]; bchgenpoly(15,5) is
x^10+x^8+x^5+x^4+x^2+x+1 with t=3, bchgenpoly(15,11) is
[1 0 0 1 1] with t=1 and [1 1 0 0 1] under the reciprocal
primitive polynomial 'D^4+D^3+1'; primpoly(5,'all') is the
documented column [37;41;47;55;59;61].  A (7,3) RS code
corrects two symbol errors and reports cnumerr=-1 on three
(the documented rsdec example shape); a (15,5) BCH code
corrects three bit errors.  Shortened codes (n below
2^m-1) and paritypos 'beginning' round-trip exactly.
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


class TestRsGenpoly(unittest.TestCase):
    def test_documented_genpoly_and_t(self):
        e = env("[g, t] = rsgenpoly(7, 3);")
        np.testing.assert_array_equal(
            arr(e, "g"), [[1, 3, 1, 2, 3]])
        self.assertEqual(arr(e, "t").item(), 2)

    def test_b_zero_genpoly(self):
        # Roots alpha^0..alpha^3 instead of alpha^1..alpha^4.
        e = env("g = rsgenpoly(7, 3, [], 0);")
        np.testing.assert_array_equal(
            arr(e, "g"), [[1, 4, 7, 7, 5]])

    def test_odd_parity_count(self):
        e = env("[g, t] = rsgenpoly(7, 4);")
        np.testing.assert_array_equal(
            arr(e, "g"), [[1, 5, 2, 5]])
        self.assertEqual(arr(e, "t").item(), 1)

    def test_prim_poly_forms(self):
        # Integer, text and ascending binary-vector
        # spellings of the reciprocal primitive polynomial
        # D^3+D^2+1 (13), the house polynomial convention.
        e = env("a = rsgenpoly(7, 3, 13);"
                "b = rsgenpoly(7, 3, 'D^3+D^2+1');"
                "c = rsgenpoly(7, 3, [1 0 1 1]);")
        np.testing.assert_array_equal(arr(e, "a"), arr(e, "b"))
        np.testing.assert_array_equal(arr(e, "a"), arr(e, "c"))
        self.assertFalse(np.array_equal(
            arr(e, "a"), [[1, 3, 1, 2, 3]]))


class TestRsEncDec(unittest.TestCase):
    def test_documented_encode(self):
        e = env("code = rsenc([2 7 3; 4 0 6], 7, 3);")
        np.testing.assert_array_equal(
            arr(e, "code"),
            [[2, 7, 3, 3, 6, 7, 6],
             [4, 0, 6, 4, 2, 2, 0]])

    def test_decode_one_and_two_errors(self):
        e = env("code = rsenc([2 7 3], 7, 3);"
                "r1 = code; r1(1) = bitxor(r1(1), 1);"
                "[d1, c1, cc1] = rsdec(r1, 7, 3);"
                "r2 = code; r2(1) = bitxor(r2(1), 1);"
                "r2(3) = bitxor(r2(3), 5);"
                "[d2, c2] = rsdec(r2, 7, 3);")
        np.testing.assert_array_equal(arr(e, "d1"), [[2, 7, 3]])
        self.assertEqual(arr(e, "c1").item(), 1)
        np.testing.assert_array_equal(
            arr(e, "cc1"), [[2, 7, 3, 3, 6, 7, 6]])
        np.testing.assert_array_equal(arr(e, "d2"), [[2, 7, 3]])
        self.assertEqual(arr(e, "c2").item(), 2)

    def test_decode_three_errors_fails(self):
        # Documented shape: more than t=2 errors -> cnumerr
        # -1 and decoded is the received message part.
        e = env("code = rsenc([2 7 3], 7, 3);"
                "r = bitxor(code, [1 0 0 1 0 0 1]);"
                "[d, c] = rsdec(r, 7, 3);")
        self.assertEqual(arr(e, "c").item(), -1)
        np.testing.assert_array_equal(
            arr(e, "d"), [[3, 7, 3]])

    def test_clean_codeword_zero_errors(self):
        e = env("[d, c] = rsdec([2 7 3 3 6 7 6], 7, 3);")
        np.testing.assert_array_equal(arr(e, "d"), [[2, 7, 3]])
        self.assertEqual(arr(e, "c").item(), 0)

    def test_genpoly_argument(self):
        e = env("g = rsgenpoly(7, 3, [], 0);"
                "code = rsenc([2 7 3], 7, 3, g);"
                "r = code; r(2) = bitxor(r(2), 6);"
                "r(6) = bitxor(r(6), 3);"
                "[d, c] = rsdec(r, 7, 3, g);")
        np.testing.assert_array_equal(arr(e, "d"), [[2, 7, 3]])
        self.assertEqual(arr(e, "c").item(), 2)

    def test_paritypos_beginning(self):
        e = env("code = rsenc([2 7 3], 7, 3, [], 'beginning');"
                "r = code; r(5) = bitxor(r(5), 2);"
                "[d, c, cc] = rsdec(r, 7, 3, [], 'beginning');")
        np.testing.assert_array_equal(
            arr(e, "code"), [[3, 6, 7, 6, 2, 7, 3]])
        np.testing.assert_array_equal(arr(e, "d"), [[2, 7, 3]])
        self.assertEqual(arr(e, "c").item(), 1)
        np.testing.assert_array_equal(arr(e, "cc"), arr(e, "code"))

    def test_shortened(self):
        # (5,2) over GF(8): full (7,4) with two leading
        # zero message symbols stripped.
        e = env("code = rsenc([2 7], 5, 2);"
                "r = code; r(4) = bitxor(r(4), 5);"
                "[d, c] = rsdec(r, 5, 2);")
        np.testing.assert_array_equal(
            arr(e, "code"), [[2, 7, 7, 6, 3]])
        np.testing.assert_array_equal(arr(e, "d"), [[2, 7]])
        self.assertEqual(arr(e, "c").item(), 1)

    def test_large_255_223(self):
        msg = [(7 * i + 3) % 256 for i in range(223)]
        src = ("msg = [%s];" % " ".join(map(str, msg))
               + "code = rsenc(msg, 255, 223);"
               + "r = code;"
               + "".join("r(%d) = bitxor(r(%d), %d);"
                         % (p, p, 1 + p % 255)
                         for p in range(1, 256, 16))
               + "[d, c] = rsdec(r, 255, 223);")
        e = env(src)
        self.assertEqual(arr(e, "code").shape, (1, 255))
        np.testing.assert_array_equal(
            arr(e, "d").ravel(), msg)
        self.assertEqual(arr(e, "c").item(), 16)


class TestBch(unittest.TestCase):
    def test_documented_genpoly(self):
        e = env("[g5, t5] = bchgenpoly(15, 5);"
                "[g11, t11] = bchgenpoly(15, 11);"
                "[g1, t1] = bchgenpoly(15, 1);")
        np.testing.assert_array_equal(
            arr(e, "g5"),
            [[1, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1]])
        self.assertEqual(arr(e, "t5").item(), 3)
        np.testing.assert_array_equal(
            arr(e, "g11"), [[1, 0, 0, 1, 1]])
        self.assertEqual(arr(e, "t11").item(), 1)
        np.testing.assert_array_equal(
            arr(e, "g1"), [np.ones(15)])
        self.assertEqual(arr(e, "t1").item(), 7)

    def test_genpoly_other_prim(self):
        e = env("g = bchgenpoly(15, 11, 'D^4+D^3+1');"
                "h = bchgenpoly(15, 11, 25, 'double');")
        np.testing.assert_array_equal(
            arr(e, "g"), [[1, 1, 0, 0, 1]])
        np.testing.assert_array_equal(arr(e, "g"), arr(e, "h"))

    def test_bchnumerr_table(self):
        e = env("a = bchnumerr(15); b = bchnumerr(7);")
        np.testing.assert_array_equal(
            arr(e, "a"),
            [[15, 11, 1], [15, 7, 2], [15, 5, 3],
             [15, 1, 7]])
        np.testing.assert_array_equal(
            arr(e, "b"), [[7, 4, 1], [7, 1, 3]])

    def test_encode_decode_three_errors(self):
        e = env("code = bchenc([1 0 1 0 1], 15, 5);"
                "r = code; r([2 7 14]) = 1 - r([2 7 14]);"
                "[d, c, cc] = bchdec(r, 15, 5);")
        np.testing.assert_array_equal(
            arr(e, "code"),
            [[1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 0, 0, 1, 1, 1]])
        np.testing.assert_array_equal(
            arr(e, "d"), [[1, 0, 1, 0, 1]])
        self.assertEqual(arr(e, "c").item(), 3)
        np.testing.assert_array_equal(arr(e, "cc"), arr(e, "code"))

    def test_decode_four_errors_fails(self):
        e = env("code = bchenc([1 0 1 0 1], 15, 5);"
                "r = code; r(1:4) = 1 - r(1:4);"
                "[d, c] = bchdec(r, 15, 5);")
        self.assertEqual(arr(e, "c").item(), -1)

    def test_shortened_and_beginning(self):
        e = env("code = bchenc([1 0 1 0 1 0 1 0 1], 13, 9);"
                "[d, c] = bchdec(code, 13, 9);"
                "cb = bchenc([1 0 1 0 1], 15, 5, [],"
                " 'beginning');"
                "[db, cb2] = bchdec(cb, 15, 5, [],"
                " 'beginning');")
        np.testing.assert_array_equal(
            arr(e, "code"),
            [[1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0]])
        np.testing.assert_array_equal(
            arr(e, "d"), [[1, 0, 1, 0, 1, 0, 1, 0, 1]])
        self.assertEqual(arr(e, "c").item(), 0)
        np.testing.assert_array_equal(
            arr(e, "cb").ravel()[:10],
            [1, 0, 0, 1, 0, 0, 0, 1, 1, 1])
        np.testing.assert_array_equal(
            arr(e, "db"), [[1, 0, 1, 0, 1]])
        self.assertEqual(arr(e, "cb2").item(), 0)

    def test_31_16_round_trip(self):
        e = env("msg = mod(0:15, 2);"
                "code = bchenc(msg, 31, 16);"
                "r = code; r([3 17 30]) = 1 - r([3 17 30]);"
                "[d, c] = bchdec(r, 31, 16);")
        self.assertEqual(arr(e, "code").shape, (1, 31))
        np.testing.assert_array_equal(
            arr(e, "d").ravel(), [i % 2 for i in range(16)])
        self.assertEqual(arr(e, "c").item(), 3)


class TestPrimpoly(unittest.TestCase):
    def test_default_and_nodisplay(self):
        e = env("a = primpoly(4);"
                "b = primpoly(4, 'nodisplay');"
                "c = primpoly(8);")
        self.assertEqual(arr(e, "a").item(), 19)
        self.assertEqual(arr(e, "b").item(), 19)
        self.assertEqual(arr(e, "c").item(), 285)

    def test_all_min_max_terms(self):
        e = env("a = primpoly(5, 'all');"
                "b = primpoly(5, 3);"
                "c = primpoly(5, 'min');"
                "d = primpoly(5, 'max');")
        np.testing.assert_array_equal(
            arr(e, "a").ravel(),
            [37, 41, 47, 55, 59, 61])
        np.testing.assert_array_equal(
            arr(e, "b").ravel(), [37, 41])
        np.testing.assert_array_equal(
            arr(e, "c").ravel(), [37, 41])
        np.testing.assert_array_equal(
            arr(e, "d").ravel(), [47, 55, 59, 61])


class TestRsBchErrors(unittest.TestCase):
    def test_bad_parameters(self):
        for src in ("g = rsgenpoly(8, 5);",
                    "g = rsgenpoly(7, 7);",
                    "g = bchgenpoly(15, 6);",
                    "g = bchgenpoly(14, 9);",
                    "t = bchnumerr(14);",
                    "p = primpoly(1);",
                    "p = primpoly(17);"):
            with self.assertRaises(EvalError, msg=src):
                env(src)

    def test_bad_data(self):
        for src in ("c = rsenc([2 7 8], 7, 3);",
                    "c = rsenc([2 7 -1], 7, 3);",
                    "c = bchenc([1 0 2 0 1], 15, 5);",
                    "c = rsenc([2 7 3], 7, 3, [1 3 1]);",
                    "c = rsenc([2 7 3], 7, 3, [], 'middle');",
                    "[d, c] = rsdec([1 2 3], 7, 3);"):
            with self.assertRaises(EvalError, msg=src):
                env(src)


if __name__ == "__main__":
    unittest.main()
