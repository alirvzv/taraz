#!/usr/bin/env python3
"""Guard: magic singly-even construction (external campaign).

Taraz built a valid LUX magic square for n=6,10,... but not
MATLAB's Strachey square, so the documented svd(magic(6))
example disagreed. Witnesses: MATLAB magic(6) entry for entry,
its documented singular values, and magic sums/diagonals for
n=10,14 (permutation of 1..n^2, every line n(n^2+1)/2).
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


class TestMagic(unittest.TestCase):
    def test_magic6_exact(self):
        e = env("M = magic(6);")
        want = np.array(
            [[35, 1, 6, 26, 19, 24], [3, 32, 7, 21, 23, 25],
             [31, 9, 2, 22, 27, 20], [8, 28, 33, 17, 10, 15],
             [30, 5, 34, 12, 14, 16], [4, 36, 29, 13, 18, 11]],
            dtype=float)
        np.testing.assert_array_equal(
            np.asarray(e["M"], dtype=float), want)

    def test_magic6_svd_documented(self):
        e = env("s = svd(magic(6));")
        want = [111.0, 50.68021158106516, 34.38392428115805,
                10.144874673132882, 5.59851971439649, 0.0]
        np.testing.assert_allclose(
            np.asarray(e["s"], dtype=float).ravel(), want,
            rtol=1e-9, atol=1e-9)

    def test_singly_even_magic_lines(self):
        for n in (10, 14):
            e = env(f"M = magic({n});")
            m = np.asarray(e["M"], dtype=float)
            s = n * (n * n + 1) / 2
            np.testing.assert_array_equal(
                np.sort(m.ravel()), np.arange(1, n * n + 1))
            np.testing.assert_array_equal(m.sum(0), np.full(n, s))
            np.testing.assert_array_equal(m.sum(1), np.full(n, s))
            self.assertEqual(np.trace(m), s)
            self.assertEqual(np.trace(np.fliplr(m)), s)


if __name__ == "__main__":
    unittest.main()
