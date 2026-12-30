#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1206 (speed lane): small-fft dispatch,
seventh cut.

ext_speed1206 seats a lean _exec layer above step
1136's taking exactly a top-level assign y=fft(var) --
one plain variable, exact 2-D float64/complex128,
non-empty, under 2048 elements, fft unshadowed (env,
functions, classes, imports, fft.m existence re-tested
per call). Everything else delegates whole to the
captured predecessor.

Every case is differential: the same source run with
_exec seated to mr._speed1206_originals (behaviour
before this step) against mr._speed1206_patched,
comparing the whole environment bit for bit, printed
output, and error type and message. One test runs the
production chain as loaded, one checks the taken
result against np.fft, and one proves an fft.m created
mid-session shadows on the next call. The bench is
fuzz/bench1206.py.
"""
import contextlib
import io
import os
import tempfile
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1206_originals
PATCHED = mr._speed1206_patched
PRODUCTION = mr.Interpreter._exec


def snap(v):
    if type(v) is np.ndarray:
        return ("nd", v.shape, str(v.dtype), v.tobytes())
    return ("other", type(v).__name__, repr(v))


def run_case(arm, setup, src, seed=None):
    mr.Interpreter._exec = arm
    it = mr.Interpreter()
    if seed:
        seed(it)
    out = io.StringIO()
    err = None
    try:
        with contextlib.redirect_stdout(out):
            if setup:
                it.run(mr.parse_source(setup))
            it.run(mr.parse_source(src))
    except Exception as e:  # compared, not swallowed
        err = (type(e).__name__, str(e))
    env = {k: snap(v) for k, v in sorted(it.env.items())}
    return env, out.getvalue(), err


class TestSpeed1206(unittest.TestCase):
    def check(self, setup, src, seed=None):
        pre = run_case(ORIGINALS["_exec"], setup, src, seed)
        post = run_case(PATCHED["_exec"], setup, src, seed)
        self.assertEqual(pre, post, src)

    def tearDown(self):
        mr.Interpreter._exec = PRODUCTION

    def test_taken_forms(self):
        # fresh rng per seed call: pre and post arms must
        # see identical inputs
        rng = np.random.default_rng(1206)

        def seed_row(it):
            rng = np.random.default_rng(1206)
            it.env["x"] = rng.standard_normal((1, 64))

        def seed_col(it):
            rng = np.random.default_rng(1206)
            it.env["x"] = rng.standard_normal((64, 1))

        def seed_cplx(it):
            rng = np.random.default_rng(1206)
            it.env["x"] = (rng.standard_normal((1, 256))
                           + 1j * rng.standard_normal((1, 256)))

        def seed_matrix(it):
            rng = np.random.default_rng(1206)
            it.env["x"] = rng.standard_normal((32, 32))

        def seed_scalar(it):
            it.env["x"] = np.array([[3.5]])

        def seed_slice(it):
            rng = np.random.default_rng(1206)
            big = rng.standard_normal((1, 128))
            it.env["x"] = big[:, ::2]

        for seed in (seed_row, seed_col, seed_cplx, seed_matrix,
                     seed_scalar, seed_slice):
            self.check(None, "y = fft(x);", seed)
        # snap zeros, target reuse, self-assignment
        self.check(None, "y = fft(x);",
                   lambda it: it.env.__setitem__(
                       "x", np.cos(2 * np.pi * np.arange(64) / 64)
                       .reshape(1, -1)))
        self.check("y = [9 9];", "y = fft(x);", seed_row)
        self.check(None, "x = fft(x);", seed_row)
        self.check("y = 'text';", "y = fft(x);", seed_row)

    def test_taken_edge_values(self):
        def seed_nan(it):
            it.env["x"] = np.array([[1.0, np.nan, -0.0, 1e-15]])

        def seed_inf(it):
            it.env["x"] = np.array([[np.inf, -0.0, 2.0, 0.0]])

        def seed_zero(it):
            it.env["x"] = np.zeros((1, 16))

        def seed_big(it):
            it.env["x"] = np.random.default_rng(1) \
                .standard_normal((1, 2047))

        for seed in (seed_nan, seed_inf, seed_zero, seed_big):
            self.check(None, "y = fft(x);", seed)

    def test_delegations(self):
        row = lambda it: it.env.__setitem__(  # noqa: E731
            "x", np.random.default_rng(1206)
            .standard_normal((1, 64)))
        # wider forms delegate to step 1136 / core
        self.check(None, "y = fft(x, 64);", row)
        self.check(None, "y = fft(x, [], 2);", row)
        self.check(None, "y = ifft(x);", row)
        self.check(None, "y = fft(fft(x));", row)
        self.check(None, "y = sum(fft(x));", row)
        self.check(None, "fft(x);", row)
        self.check(None, "y = fft(x') ;", row)
        # single / logical / empty / boundary size delegate
        self.check(None, "y = fft(x);", lambda it: it.env
                   .__setitem__("x", np.ones((1, 8), np.float32)))
        self.check(None, "y = fft(x);", lambda it: it.env
                   .__setitem__("x", np.ones((1, 1), np.float32)))
        self.check(None, "y = fft(x);", lambda it: it.env
                   .__setitem__("x", np.ones((1, 8), bool)))
        self.check(None, "y = fft(x);", lambda it: it.env
                   .__setitem__("x", np.empty((1, 0))))
        self.check(None, "y = fft(x);", lambda it: it.env
                   .__setitem__("x", np.random.default_rng(1206)
                                .standard_normal((1, 2048))))
        # shadowed fft delegates: variable and user function
        self.check("fft = [1 2 3];", "y = fft(x);", row)
        self.check("function r = fft(v); r = v + 100; end",
                   "y = fft(x);", row)
        # undefined variable keeps the core error
        self.check(None, "y = fft(nope);")
        # inside a function frame delegates to step 1136
        self.check("function r = g(v); r = fft(v); end",
                   "y = g(x);", row)

    def test_fft_m_shadows_next_call(self):
        # an fft.m appearing mid-session takes effect on the
        # next call, in both arms
        for arm in (ORIGINALS["_exec"], PATCHED["_exec"]):
            mr.Interpreter._exec = arm
            it = mr.Interpreter()
            it.env["x"] = np.ones((1, 4))
            it.run(mr.parse_source("y = fft(x);"))
            self.assertEqual(it.env["y"][0, 0], 4.0)
            with tempfile.TemporaryDirectory() as d:
                with open(os.path.join(d, "fft.m"), "w") as fh:
                    fh.write("function r = fft(v)\n"
                             "r = v + 100;\nend\n")
                cwd = os.getcwd()
                os.chdir(d)
                try:
                    it.run(mr.parse_source("y = fft(x);"))
                finally:
                    os.chdir(cwd)
            self.assertEqual(it.env["y"][0, 0], 101.0)

    def test_against_numpy(self):
        rng = np.random.default_rng(1206)
        mr.Interpreter._exec = PATCHED["_exec"]
        it = mr.Interpreter()
        for n in (16, 64, 256, 1024):
            for x in (rng.standard_normal((1, n)),
                      rng.standard_normal((1, n))
                      + 1j * rng.standard_normal((1, n))):
                it.env["x"] = x
                it.run(mr.parse_source("y = fft(x);"))
                diff = np.max(np.abs(it.env["y"]
                                     - np.fft.fft(x, axis=1)))
                self.assertLess(diff, 1e-12 * n)

    def test_production_chain(self):
        mr.Interpreter._exec = PRODUCTION
        it = mr.Interpreter()
        it.env["x"] = np.cos(2 * np.pi * np.arange(16) / 16) \
            .reshape(1, -1)
        it.run(mr.parse_source("y = fft(x);"))
        self.assertAlmostEqual(it.env["y"][0, 1], 8.0)
        self.assertEqual(it.env["y"][0, 0], 0.0)


if __name__ == "__main__":
    unittest.main()
