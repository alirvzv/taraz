#!/usr/bin/env python3
"""Guard for Plan-2 step 107: odd-characteristic Galois field
arithmetic (gfadd/gfsub/gfconv/gfdeconv/gfmul/gfdiv/gftuple/
gftrunc/gfpretty/gfprimdf/gfminpol).

All eleven were undefined, so the documented MathWorks
workflows died at the first call even though the GF(2^m)
block codes (steps 95/104) existed.  Witnesses are the
documented examples, not the implementation:

- gfadd([2 3 1],[4 2 3],5) sums 2+3x+x^2 and 4+2x+3x^2
  over GF(5): [1 0 4] by hand, first two [1 0] with len=2.
- gfdeconv([0 1 0 1 1],[1 1],3) is the documented
  (x+x^3+x^4)/(1+x) over GF(3): q=[1 0 0 1], r=2, and the
  documented identity gfadd(gfconv(q,a,3),r,3) rebuilds b;
  the char and string spellings give the same q and r.
- gfprimdf(2,5)=[2 1 1], gfprimdf(3..5,3) are
  1+2X+X^3, 2+X+X^4, 1+2X+X^5 (documented gfpretty page).
- gfminpol(1,4,3)=[2 1 0 0 1] (documented GF(3^4) example;
  alpha^1 has the default primitive polynomial itself).
- gftrunc([0 0 1 2 3 0 0 4 5 0 0])=[0 0 1 2 3 0 0 4 5].
- gftuple((-1:5^4-2)',4,5) is the documented 625x4 field
  list whose first rows are 0, alpha^0..alpha^3 tuples and
  whose alpha^4 row is [3 3 4 0] (from x^4 = -(2+x+x^2)
  style reduction under the default primitive polynomial,
  as printed on the reference page).
- gfadd(2,4,field)=1 for the documented GF(3^2) field
  built from primpoly [2 2 1]: alpha^2+alpha^4=alpha.
- Hand checks: gfmul/gfdiv on exponents add/subtract mod
  p^m-1 with -Inf as zero; gfsub is gfadd of the negated
  polynomial; a minimal polynomial really annihilates its
  element (evaluated in the field by hand here).
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


class TestGfPoly(unittest.TestCase):
    def test_documented_gfadd_gf5(self):
        e = env("x = gfadd([2 3 1],[4 2 3],5);"
                "y = gfadd([2 3 1],[4 2 3],5,2);"
                "z = gfsub([2 3 1],[4 2 3],5);")
        self.assertEqual(arr(e, "x").ravel().tolist(), [1, 0, 4])
        self.assertEqual(arr(e, "y").ravel().tolist(), [1, 0])
        # (2-4, 3-2, 1-3) mod 5
        self.assertEqual(arr(e, "z").ravel().tolist(), [3, 1, 3])

    def test_documented_gfdeconv_gf3(self):
        e = env("b = [0 1 0 1 1]; a = [1 1];"
                "[q, r] = gfdeconv(b, a, 3);"
                "bnew = gfadd(gfconv(q, a, 3), r, 3);"
                "[qc, rc] = gfdeconv('x + x^3 + x^4', '1 + x', 3);"
                '[qs, rs] = gfdeconv("x + x^3 + x^4", "1 + x", 3);')
        self.assertEqual(arr(e, "q").ravel().tolist(), [1, 0, 0, 1])
        self.assertEqual(arr(e, "r").ravel().tolist(), [2])
        self.assertEqual(arr(e, "bnew").ravel().tolist(),
                         [0, 1, 0, 1, 1])
        self.assertEqual(arr(e, "qc").ravel().tolist(), [1, 0, 0, 1])
        self.assertEqual(arr(e, "rc").ravel().tolist(), [2])
        self.assertEqual(arr(e, "qs").ravel().tolist(), [1, 0, 0, 1])
        self.assertEqual(arr(e, "rs").ravel().tolist(), [2])

    def test_gfconv_hand(self):
        # (1+2x)(2+x) = 2 + 5x + 2x^2 = 2 + 0x + 2x^2 over GF(5);
        # over GF(2) (1+x+x^3)(1+x) = 1 + x^2 + x^3 + x^4.
        e = env("c = gfconv([1 2],[2 1],5);"
                "d = gfconv([1 1 0 1],[1 1]);")
        self.assertEqual(arr(e, "c").ravel().tolist(), [2, 0, 2])
        self.assertEqual(arr(e, "d").ravel().tolist(),
                         [1, 0, 1, 1, 1])

    def test_gftrunc_documented(self):
        e = env("c = gftrunc([0 0 1 2 3 0 0 4 5 0 0]);"
                "z = gftrunc([0 0 0]);")
        self.assertEqual(arr(e, "c").ravel().tolist(),
                         [0, 0, 1, 2, 3, 0, 0, 4, 5])
        self.assertEqual(arr(e, "z").ravel().tolist(), [0])


class TestGfField(unittest.TestCase):
    def test_documented_gftuple_field_list(self):
        e = env("field = gftuple((-1:5^4-2)', 4, 5);"
                "head = field(1:6,:); n = size(field,1);")
        self.assertEqual(arr(e, "n").item(), 625)
        self.assertEqual(arr(e, "head").tolist(),
                         [[0, 0, 0, 0], [1, 0, 0, 0],
                          [0, 1, 0, 0], [0, 0, 1, 0],
                          [0, 0, 0, 1], [3, 3, 4, 0]])

    def test_documented_gfadd_field(self):
        e = env("field = gftuple((-1:3^2-2)', [2 2 1], 3);"
                "g = gfadd(2, 4, field);"
                "h = gfsub(1, 4, field);"
                "u = gfmul(2, 4, field);"
                "v = gfdiv(6, 4, field);"
                "w = gfmul(-inf, 4, field);")
        self.assertEqual(arr(e, "g").item(), 1)
        self.assertEqual(arr(e, "h").item(), 2)
        self.assertEqual(arr(e, "u").item(), 6)
        self.assertEqual(arr(e, "v").item(), 2)
        self.assertTrue(np.isinf(arr(e, "w").item())
                        and arr(e, "w").item() < 0)

    def test_gftuple_round_trip_and_expform(self):
        # alpha^5 tuple under GF(2^4) default D^4+D+1:
        # alpha^4 = alpha+1, alpha^5 = alpha^2+alpha.
        e = env("[tp, ef] = gftuple([5; -1; 0], 4);"
                "[tp2, ef2] = gftuple([0 1 1 0; 1 0 0 0], 4);")
        self.assertEqual(arr(e, "tp").tolist(),
                         [[0, 1, 1, 0], [0, 0, 0, 0],
                          [1, 0, 0, 0]])
        ef = arr(e, "ef").ravel()
        self.assertEqual(ef[0], 5)
        self.assertTrue(np.isinf(ef[1]) and ef[1] < 0)
        self.assertEqual(ef[2], 0)
        self.assertEqual(arr(e, "ef2").ravel().tolist(), [5, 0])


class TestGfPrimMinpol(unittest.TestCase):
    def test_documented_gfprimdf(self):
        e = env("a = gfprimdf(2,5); b = gfprimdf(3,3);"
                "c = gfprimdf(4,3); d = gfprimdf(5,3);"
                "e2 = gfprimdf(4);")
        self.assertEqual(arr(e, "a").ravel().tolist(), [2, 1, 1])
        self.assertEqual(arr(e, "b").ravel().tolist(), [1, 2, 0, 1])
        self.assertEqual(arr(e, "c").ravel().tolist(),
                         [2, 1, 0, 0, 1])
        self.assertEqual(arr(e, "d").ravel().tolist(),
                         [1, 2, 0, 0, 0, 1])
        # GF(2^4) default D^4+D+1 ascending
        self.assertEqual(arr(e, "e2").ravel().tolist(),
                         [1, 1, 0, 0, 1])

    def test_documented_gfminpol(self):
        e = env("poly = gfminpol(1, 4, 3);"
                "one = gfminpol(0, 4, 3);"
                "rows = gfminpol([1; 0], 4, 3);")
        self.assertEqual(arr(e, "poly").ravel().tolist(),
                         [2, 1, 0, 0, 1])
        self.assertEqual(arr(e, "one").ravel().tolist(), [2, 1])
        self.assertEqual(arr(e, "rows").tolist(),
                         [[2, 1, 0, 0, 1], [2, 1, 0, 0, 0]])

    def test_minpol_annihilates(self):
        # GF(3^4), alpha root of [2 1 0 0 1]; alpha^10 lies in
        # a subfield or not, but its minimal polynomial must
        # vanish at alpha^10 evaluated by tuple arithmetic.
        e = env("poly = gfminpol(10, 4, 3);"
                "field = gftuple((-1:3^4-2)', 4, 3);"
                "acc = -inf;"
                "for i = 1:numel(poly)"
                "  if poly(i) == 1"
                "    acc = gfadd(acc, 10*(i-1), field);"
                "  elseif poly(i) == 2"
                "    acc = gfadd(acc, gfadd(10*(i-1),"
                "                            10*(i-1), field), field);"
                "  end;"
                "end;")
        acc = arr(e, "acc").item()
        self.assertTrue(np.isinf(acc) and acc < 0)


class TestGfPrettyBad(unittest.TestCase):
    def test_gfpretty_runs(self):
        # Display only: the documented call must not error and
        # returns nothing assignable in MATLAB; here it is a
        # statement, so just run the documented loop shape.
        env("gfpretty(gfprimdf(2,5)); gfpretty([1 0 0 1]);")

    def test_bad_inputs(self):
        for src in ("x = gfadd([1 2],[1],4);",      # p not prime
                    "x = gfadd([1 5],[1 1],5);",    # coeff >= p
                    "x = gfconv([1 1],[1],3,9);",
                    "[q,r] = gfdeconv([1 1],[0],3);",
                    "x = gfprimdf(0,3);",
                    "x = gfminpol(1,4,4);",
                    "x = gftuple([0],4,4);",
                    "x = gfdiv(1,-inf,gftuple((-1:6)',3));"):
            with self.assertRaises(EvalError, msg=src):
                env(src)


if __name__ == "__main__":
    unittest.main()
