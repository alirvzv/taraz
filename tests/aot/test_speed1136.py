#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1136 (speed lane): small-fft dispatch.

ext_speed1136 seats an existence-based _find_plain_cached
(os.access on <name>.m in the current folder and each _path
folder, exact path/isfile resolution delegated to _find_file
on any hit) and wraps _exec / eval_call / _call_named with
step 1121's taken logic over that shadow check, with the fft
snap on the ravelled component view. Everything else
delegates whole to the captured predecessor, which is the
pre-1136 behaviour.

Every case is differential: the same source run with the
four methods seated to mr._speed1136_originals against
mr._speed1136_patched, with bit equality of the assigned
value (shape, dtype, raw bytes), identical printed output,
and identical error type and message where the source
errors. The bench is fuzz/bench1136.py.
"""
import os
import tempfile
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1136_originals
PATCHED = mr._speed1136_patched


def seat(methods):
    for name, fn in methods.items():
        setattr(mr.Interpreter, name, fn)


class Speed1136Guard(unittest.TestCase):
    def setUp(self):
        seat(PATCHED)

    def tearDown(self):
        seat(PATCHED)

    def both(self, source, env=None):
        """Run source under both seats on fresh interpreters;
        return [(y-bits-or-error, output), ...]."""
        out = []
        for methods in (ORIGINALS, PATCHED):
            seat(methods)
            it = mr.Interpreter()
            for k, v in (env or {}).items():
                it.env[k] = v.copy() if type(v) is np.ndarray else v
            try:
                it.run(mr.parse_source(source))
                y = it.env.get("y")
                if type(y) is np.ndarray:
                    got = (y.shape, y.dtype, y.tobytes())
                else:
                    got = ("value", repr(y))
            except Exception as e:  # noqa: BLE001 - compared
                got = ("error", type(e).__name__, str(e))
            out.append((got, list(it.output)))
        seat(PATCHED)
        return out

    def assert_same(self, source, env=None):
        pre, post = self.both(source, env)
        self.assertEqual(pre, post, source)
        return post

    def test_statement_taken_forms(self):
        rng = np.random.default_rng(1136)
        for shape in [(1, 64), (64, 1), (8, 8), (3, 5), (1, 1),
                      (1, 1024), (31, 17)]:
            for dt in (np.float64, np.complex128, np.float32,
                       np.complex64):
                x = rng.standard_normal(shape).astype(dt)
                if dt in (np.complex128, np.complex64):
                    x = (x + 1j * rng.standard_normal(shape)) \
                        .astype(dt)
                for src in ("y = fft(x);", "y = ifft(x);",
                            "y = fft(x, 16);", "y = fft(x, 0);",
                            "y = ifft(x, 7, 1);",
                            "y = fft(x, n, d);"):
                    self.assert_same(
                        src, {"x": x, "n": np.array([[16.0]]),
                              "d": np.array([[2.0]])})
        # empty n/dim variables and non-finite / zero inputs
        x = np.sin(np.arange(1, 65, dtype=float)).reshape(1, -1)
        self.assert_same("y = fft(x, e, e);",
                         {"x": x, "e": np.empty((0, 0))})
        for bad in (np.array([[1.0, np.nan, 3.0]]),
                    np.array([[1.0, np.inf, 3.0]]),
                    np.zeros((1, 8)),
                    np.array([[-0.0, -0.0]])):
            self.assert_same("y = fft(x);", {"x": bad})
            self.assert_same("y = ifft(x);", {"x": bad})

    def test_statement_delegated_forms(self):
        x = np.arange(8.0).reshape(1, -1)
        # expression / indexing / string arguments delegate whole
        self.assert_same("y = fft(x + 1);", {"x": x})
        self.assert_same("y = fft(x(1:4));", {"x": x})
        self.assert_same("y = ifft(x, 'symmetric');", {"x": x})
        self.assert_same("y = fft();", {"x": x})
        self.assert_same("y = fft(x, 2.5);", {"x": x})
        self.assert_same("y = fft(x, -1);", {"x": x})
        self.assert_same("y = fft(x, 4, 3);", {"x": x})
        self.assert_same("y = fft(z);", {"x": x})  # undefined
        self.assert_same("y = fft(x) + 1;", {"x": x})
        self.assert_same("[y, z] = fft(x);", {"x": x})
        # non-fft statements pay only the wrapper check
        self.assert_same("y = x;", {"x": x})
        self.assert_same("y = sin(x);", {"x": x})
        self.assert_same("y = 3;", {"x": x})

    def test_shadowing_routes(self):
        x = np.ones((1, 4))
        # user function wins under both seats
        self.assert_same(
            "function y = fft(x); y = x + 100; end\n"
            "y = fft(x);", {"x": x})
        # variable and handle win
        self.assert_same("fft = [10 20 30]; y = fft(2);")
        self.assert_same("fft = @(x) x + 100; y = fft(1);")
        # profiler still counts the call
        for methods in (ORIGINALS, PATCHED):
            seat(methods)
            it = mr.Interpreter()
            it.env["x"] = x
            it.run(mr.parse_source(
                "profile('on'); y = fft(x); profile('off');"))
            self.assertEqual(it._profile_data.get("fft", [0])[0], 1)
        seat(PATCHED)

    def test_plain_file_freshness(self):
        x = np.sin(np.arange(1, 9, dtype=float)).reshape(1, -1)
        with tempfile.TemporaryDirectory() as td:
            old = os.getcwd()
            os.chdir(td)
            try:
                for methods in (ORIGINALS, PATCHED):
                    seat(methods)
                    it = mr.Interpreter()
                    it.env["x"] = x
                    it.run(mr.parse_source("y = fft(x);"))
                    builtin = np.asarray(it.env["y"]).copy()
                    with open(os.path.join(td, "fft.m"), "w") as f:
                        f.write("function y = fft(x)\n"
                                "y = x + 100;\nend\n")
                    it.run(mr.parse_source("y = fft(x);"))
                    self.assertTrue(np.array_equal(
                        np.asarray(it.env["y"]), x + 100))
                    os.remove(os.path.join(td, "fft.m"))
                    it = mr.Interpreter()
                    it.env["x"] = x
                    it.run(mr.parse_source("y = fft(x);"))
                    self.assertEqual(
                        np.asarray(it.env["y"]).tobytes(),
                        builtin.tobytes())
            finally:
                os.chdir(old)
                seat(PATCHED)

    def test_echo_and_overwrite_destruction(self):
        x = np.ones((1, 4))
        # result echo (no ';') prints identically under both
        self.assert_same("echo on; y = fft(x)", {"x": x})
        # overwriting an onCleanup target still destroys it
        for methods in (ORIGINALS, PATCHED):
            seat(methods)
            it = mr.Interpreter()
            it.env["x"] = x
            it.run(mr.parse_source(
                "y = onCleanup(@() disp('gone')); y = fft(x);"))
            self.assertIn("gone", "\n".join(it.output))
        seat(PATCHED)

    def test_nested_shared_and_loop(self):
        # shared nested variable written through the Scope, and
        # the loop-body statement form, under both seats
        self.assert_same(
            "function r = outer(x)\n"
            "  y = zeros(1, 4);\n"
            "  inner();\n"
            "  r = y;\n"
            "  function inner()\n"
            "    y = fft(x);\n"
            "  end\n"
            "end\n"
            "y = outer(x);",
            {"x": np.ones((1, 4))})
        self.assert_same(
            "for i = 1:3; y = fft(x); end",
            {"x": np.sin(np.arange(1, 65, dtype=float))
             .reshape(1, -1)})

    def test_access_shadow_equivalence(self):
        # _find_plain_cached itself, both seats, over the file
        # forms existence must not misread: a directory named
        # fft.m and a broken symlink are not shadows; a real
        # fft.m on a _path folder is, and appears/vanishes on
        # the next call.
        with tempfile.TemporaryDirectory() as td, \
                tempfile.TemporaryDirectory() as pd:
            old = os.getcwd()
            os.chdir(td)
            try:
                os.mkdir(os.path.join(td, "fft.m"))
                os.symlink(os.path.join(td, "gone"),
                           os.path.join(td, "ifft.m"))
                for methods in (ORIGINALS, PATCHED):
                    seat(methods)
                    it = mr.Interpreter()
                    self.assertIsNone(it._find_plain_cached("fft"))
                    self.assertIsNone(it._find_plain_cached("ifft"))
                    self.assertIsNone(
                        it._find_plain_cached("nosuchname_xyz"))
                    it._path.append(pd)
                    self.assertIsNone(it._find_plain_cached("fft"))
                    with open(os.path.join(pd, "fft.m"), "w") as f:
                        f.write("function y = fft(x)\n"
                                "y = x + 100;\nend\n")
                    self.assertEqual(
                        it._find_plain_cached("fft"),
                        os.path.join(pd, "fft.m"))
                    os.remove(os.path.join(pd, "fft.m"))
                    self.assertIsNone(it._find_plain_cached("fft"))
                # statement form still answers the builtin with
                # a directory named fft.m in the current folder
                x = np.ones((1, 4))
                self.assert_same("y = fft(x);", {"x": x})
            finally:
                os.chdir(old)
                seat(PATCHED)


if __name__ == "__main__":
    unittest.main()
