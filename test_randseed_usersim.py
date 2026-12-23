#!/usr/bin/env python3
"""Guard: legacy rand('seed', k) / randn('seed', k) / rand('state', k).

Found by the 2026-12-23 simulated-new-user run (USER-SIM-fa.md):
course code and Octave scripts seed with rand('seed', 42); Taraz
died with the cryptic "not a scalar" error. The legacy form now
reseeds the same stream as rng(k), reproducibly.
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


class RandSeedLegacy(unittest.TestCase):
    def test_seed_reproducible(self):
        e = env("rand('seed', 42); a = rand(1, 3);"
                "rand('seed', 42); b = rand(1, 3);")
        np.testing.assert_array_equal(np.asarray(e["a"], dtype=float),
                                      np.asarray(e["b"], dtype=float))

    def test_seed_matches_rng(self):
        e = env("rand('seed', 7); a = rand(1, 3);"
                "rng(7); b = rand(1, 3);")
        np.testing.assert_array_equal(np.asarray(e["a"], dtype=float),
                                      np.asarray(e["b"], dtype=float))

    def test_randn_state_form(self):
        e = env("randn('state', 3); a = randn(1, 2);"
                "randn('seed', 3); b = randn(1, 2);")
        np.testing.assert_array_equal(np.asarray(e["a"], dtype=float),
                                      np.asarray(e["b"], dtype=float))

    def test_bad_string_names_the_fix(self):
        with self.assertRaises(Exception) as cm:
            env("rand('bogus', 1);")
        self.assertIn("seed", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
