#!/usr/bin/env python3
"""Guard for Plan-2 step 106: distance spectrum and coded BER.

distspec, iscatastrophic, bercoding and oct2dec were all
undefined, so the documented MathWorks workflow
poly2trellis -> distspec -> bercoding died at distspec even
though poly2trellis/convenc/vitdec (step 94) and
berawgn/qfunc (step 99) existed.

Witnesses are documented or hand-known facts, not the
implementation: the distspec reference example for the
rate-2/3 code poly2trellis([5 4],[23 35 0;0 5 13]) with
four components is dfree 5, weight [1 6 28 142], event
[1 2 8 25].  The rate-1/2 K=3 code (5,7) has dfree 5 and
event spectrum 1,2,4,8,... with bit weights 1,4,12,...
(transfer-function derivative).  Generators (6,5) octal
share the factor 1+D, so that encoder is catastrophic,
while (5,7) is not.  oct2dec(17) is 15 by definition of
octal digits.  For bercoding, a one-term soft convolutional
spectrum of weight 1 at dfree d is the pairwise term
Q(sqrt(2*d*Rc*EbNo)) by hand; the hard-decision pairwise
term at odd d is the binomial tail past d/2 with channel
bit error Q(sqrt(2*Rc*EbNo)); and every coded bound must
fall as EbNo rises and beat the uncoded BPSK rate at high
EbNo for the documented (23,12,7) block example and the
documented (15,11) RS 16-QAM example.
"""
import math
import unittest

import numpy as np
from scipy.special import ndtr

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def q(x):
    return float(ndtr(-x))


class TestDistspec(unittest.TestCase):
    def test_documented_rate_two_thirds(self):
        e = env("t = poly2trellis([5 4],[23 35 0; 0 5 13]);"
                "s = distspec(t, 4);"
                "d = s.dfree; w = s.weight; v = s.event;")
        self.assertEqual(arr(e, "d").item(), 5)
        self.assertEqual(arr(e, "w").ravel().tolist(),
                         [1, 6, 28, 142])
        self.assertEqual(arr(e, "v").ravel().tolist(),
                         [1, 2, 8, 25])

    def test_rate_half_k3_spectrum(self):
        e = env("s = distspec(poly2trellis(3,[5 7]), 4);"
                "d = s.dfree; w = s.weight; v = s.event;")
        self.assertEqual(arr(e, "d").item(), 5)
        self.assertEqual(arr(e, "v").ravel().tolist(),
                         [1, 2, 4, 8])
        self.assertEqual(arr(e, "w").ravel().tolist(),
                         [1, 4, 12, 32])

    def test_k7_free_distance_10(self):
        e = env("s = distspec(poly2trellis(7,[171 133]), 1);"
                "d = s.dfree; v = s.event;")
        self.assertEqual(arr(e, "d").item(), 10)
        self.assertGreaterEqual(arr(e, "v").item(), 1)

    def test_bad_inputs(self):
        for src in ("s = distspec(3, 2);",
                    "s = distspec(poly2trellis(3,[5 7]), 0);",
                    "s = distspec(poly2trellis(3,[5 7]));"):
            with self.assertRaises(EvalError, msg=src):
                env(src)


class TestCatastrophic(unittest.TestCase):
    def test_known_encoders(self):
        e = env("a = iscatastrophic(poly2trellis(3,[5 7]));"
                "b = iscatastrophic(poly2trellis(3,[6 5]));"
                "c = iscatastrophic("
                "poly2trellis(7,[171 133]));")
        self.assertFalse(bool(e["a"].item()))
        self.assertTrue(bool(e["b"].item()))
        self.assertFalse(bool(e["c"].item()))


class TestOct2dec(unittest.TestCase):
    def test_octal_digits(self):
        e = env("a = oct2dec(17); b = oct2dec([10 777]);")
        self.assertEqual(arr(e, "a").item(), 15)
        self.assertEqual(arr(e, "b").ravel().tolist(),
                         [8, 511])

    def test_bad_digit(self):
        with self.assertRaises(EvalError):
            env("a = oct2dec(18);")


class TestBercodingConv(unittest.TestCase):
    def test_soft_single_term_by_hand(self):
        e = env("s = struct('dfree',5,'weight',1);"
                "b = bercoding(4,'conv','soft',1/2,s);")
        want = q(math.sqrt(2 * 5 * 0.5 * 10 ** 0.4))
        self.assertAlmostEqual(arr(e, "b").item(), want,
                               places=12)

    def test_hard_single_term_by_hand(self):
        e = env("s = struct('dfree',5,'weight',1);"
                "b = bercoding(4,'conv','hard',1/2,s);")
        p = q(math.sqrt(2 * 0.5 * 10 ** 0.4))
        want = sum(math.comb(5, j) * p ** j * (1 - p) ** (5 - j)
                   for j in (3, 4, 5))
        self.assertAlmostEqual(arr(e, "b").item(), want,
                               places=12)

    def test_documented_workflow_falls(self):
        e = env("t = poly2trellis([5 4],[23 35 0; 0 5 13]);"
                "s = distspec(t, 4);"
                "b = bercoding(1:10,'conv','hard',2/3,s);")
        b = arr(e, "b").ravel()
        self.assertEqual(len(b), 10)
        self.assertTrue(np.all(np.diff(b) < 0))
        self.assertLess(b[-1], 1e-4)


class TestBercodingBlock(unittest.TestCase):
    def test_documented_block_example(self):
        e = env("b = bercoding(1:10,'block','hard',23,12,7);"
                "u = berawgn(10,'psk',2);")
        b = arr(e, "b").ravel()
        self.assertTrue(np.all(np.diff(b) < 0))
        self.assertLess(b[-1], arr(e, "u").item())

    def test_block_soft_beats_hard_at_high_ebno(self):
        e = env("h = bercoding(8,'block','hard',23,12,7);"
                "s = bercoding(8,'block','soft',23,12,7);")
        self.assertLess(arr(e, "s").item(),
                        arr(e, "h").item())

    def test_hamming_golay_fall_and_beat_uncoded(self):
        e = env("h = bercoding([4 8],'Hamming','hard',7);"
                "g = bercoding([4 8],'Golay','hard',24);"
                "u = berawgn(8,'psk',2);")
        for name in ("h", "g"):
            v = arr(e, name).ravel()
            self.assertLess(v[1], v[0])
            self.assertLess(v[1], arr(e, "u").item())

    def test_documented_rs_qam_example(self):
        e = env("ebno = (2:12)';"
                "u = berawgn(ebno,'qam',16);"
                "c = bercoding(ebno,'RS','hard',15,11,"
                "'qam',16);")
        u = arr(e, "u").ravel()
        c = arr(e, "c").ravel()
        self.assertEqual(c.shape, u.shape)
        self.assertTrue(np.all(np.diff(c) < 0))
        self.assertLess(c[-1], u[-1])

    def test_rs_bpsk_shape_and_bad_forms(self):
        e = env("c = bercoding([0 5 10],'RS','hard',15,11);")
        self.assertEqual(arr(e, "c").shape, (1, 3))
        for src in ("b = bercoding(5,'Golay','hard',23);",
                    "b = bercoding(5,'Hamming','soft',7);",
                    "b = bercoding(5,'block','hard',23,12,13);",
                    "b = bercoding(5,'nope','hard',7);"):
            with self.assertRaises(EvalError, msg=src):
                env(src)


if __name__ == "__main__":
    unittest.main()
