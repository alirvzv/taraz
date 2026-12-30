#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for the hot-loop auto-compile tier (swarm phase 2, lane 2,
2026-12-29): a long range-for loop whose body is scalar assignment,
scalar indexed assignment, if/else, break/continue and nested range
loops over real scalars and real float64 arrays is translated to
Python and compile()-ed; everything else, and every runtime case
whose MATLAB result the compiled form cannot reproduce (complex
domain, index out of bounds), falls back to the interpreter with
nothing committed.

Every case here is differential: the same source runs with the tier
forced on (threshold lowered so small loops compile) and with it
disabled, and the whole workspace -- values, shapes and dtypes --
must agree exactly. The stats counters prove the compiled path
actually fired where it should and stayed out where it must.
"""
import unittest

import numpy as np

import mr
from mr import run_source


def run_both(src):
    """(env_on, env_off, stats) for one source, tier forced on."""
    old_threshold, old_enabled = mr._JIT_THRESHOLD, mr._JIT_ENABLED
    try:
        mr._JIT_THRESHOLD = 8
        mr._JIT_ENABLED = True
        mr._JIT_STATS.update(compiled=0, executed=0,
                             unsupported=0, fallback=0)
        env_on = run_source(src).env
        stats = dict(mr._JIT_STATS)
        mr._JIT_ENABLED = False
        env_off = run_source(src).env
    finally:
        mr._JIT_THRESHOLD, mr._JIT_ENABLED = old_threshold, old_enabled
    return env_on, env_off, stats


def assert_envs_equal(case, env_on, env_off):
    case.assertEqual(set(env_on), set(env_off))
    for name in env_off:
        on, off = env_on[name], env_off[name]
        if type(off) is np.ndarray:
            case.assertIs(type(on), np.ndarray, name)
            case.assertEqual(on.shape, off.shape, name)
            case.assertEqual(on.dtype, off.dtype, name)
            if off.dtype.kind == "f":
                case.assertTrue(
                    np.array_equal(on, off, equal_nan=True), name)
            else:
                case.assertTrue(np.array_equal(on, off), name)
        else:
            case.assertEqual(type(on), type(off), name)
            case.assertEqual(repr(on), repr(off), name)


class TestHotLoopJit(unittest.TestCase):
    def check(self, src, executed=1):
        env_on, env_off, stats = run_both(src)
        assert_envs_equal(self, env_on, env_off)
        self.assertEqual(stats["executed"], executed, src)
        return env_on, stats

    def test_indexed_accumulation(self):
        env, _ = self.check(
            "a = 1:1000; s = 0; for i = 1:1000; s = s + a(i); end")
        self.assertEqual(float(env["s"].item()), 500500.0)

    def test_counter_and_loop_variable_after(self):
        env, _ = self.check("s = 0; for i = 1:1000; s = s + i; end")
        self.assertEqual(float(env["i"].item()), 1000.0)

    def test_math_call(self):
        self.check("s = 0; for i = 1:1000; s = s + sqrt(i); end")
        self.check("s = 0; for i = 1:1000; "
                   "s = s + sin(i) * exp(-i / 100) + mod(i, 7); end")

    def test_array_write_and_matrix_index(self):
        env, _ = self.check(
            "a = zeros(1, 1000); for i = 1:1000; a(i) = i * 2; end")
        self.assertEqual(float(env["a"][0, 999]), 2000.0)
        self.check("A = zeros(10, 10); s = 0; "
                   "for i = 1:10; for j = 1:10; "
                   "A(i, j) = i * 10 + j; s = s + A(i, j); end; end")
        self.check("A = [1 2 3; 4 5 6]; s = 0; "
                   "for i = 1:100; s = s + A(2, 3) + A(end, end) "
                   "+ A(end - 1); end")

    def test_nested_if_break_continue(self):
        self.check("s = 0; for i = 1:100; for j = 1:100; "
                   "s = s + i * j; end; end")
        self.check("s = 0; for i = 1:1000; "
                   "if i > 500; s = s + 1; elseif i > 250; "
                   "s = s + 2; else; s = s + 3; end; end")
        self.check("s = 0; for i = 1:1000; "
                   "if i == 500; break; end; s = s + i; end")
        self.check("s = 0; for i = 1:1000; "
                   "if mod(i, 2) == 0; continue; end; s = s + i; end")

    def test_ranges(self):
        # Descending, stepped, fractional (symmetric colon values),
        # and a bound/step read from variables.
        self.check("s = 0; for i = 1000:-3:1; s = s + i; end")
        self.check("s = 0; for i = 0.1:0.1:100; s = s + i; end")
        self.check("n = 1000; s = 0; for i = 1:n; s = s + i; end")
        self.check("s = 0; for i = -50:50; s = s + i * i; end")

    def test_operators_and_logical(self):
        self.check("s = 0; for i = 1:1000; "
                   "s = s + i / 3 + 100 \\ i + i ^ 2 / 1e6; end")
        env, _ = self.check(
            "t = true; for i = 1:100; t = i > 50; end")
        self.assertEqual(env["t"].dtype, np.dtype(bool))
        self.check("s = 0; for i = 1:1000; "
                   "s = s + (i > 500 && i < 750); end")
        self.check("b = true; s = 0; for i = 1:100; s = s + b; end")

    def test_branch_assigned_and_absent_names(self):
        # x is created only inside the branch; y only in a branch
        # that never runs, so y must not exist afterwards.
        env, _ = self.check(
            "s = 0; for i = 1:100; if i > 50; x = i; end; "
            "s = s + i; end")
        self.assertEqual(float(env["x"].item()), 100.0)
        env, _ = self.check(
            "s = 0; for i = 1:100; if i > 500; y = i; end; "
            "s = s + i; end")
        self.assertNotIn("y", env)

    def test_aliasing_value_semantics(self):
        # b = a before the loop keeps its value while a is written;
        # t = s likewise.
        self.check("a = ones(1, 100); b = a; "
                   "for i = 1:100; a(i) = i; end; s = b(50);")
        self.check("s = 5; t = s; for i = 1:100; s = s + i; end")

    def test_loop_variable_modified_and_short_circuit(self):
        # Assigning the loop variable in the body must not corrupt
        # the index arithmetic, and && must not evaluate the
        # out-of-bounds subscript on the right.
        self.check("a = 1:200; s = 0; for i = 1:100; "
                   "i = i + 10; s = s + a(i); end")
        self.check("a = 1:10; s = 0; for i = 1:100; "
                   "if i <= 10 && a(i) > 5; s = s + 1; end; end")
        self.check("s = 0; for i = 1:100; s = s + 1 / (i - 50); end")

    def test_inside_function_global_persistent(self):
        self.check("function y = f(n); y = 0; "
                   "for i = 1:n; y = y + i * i; end; end; "
                   "s = f(1000) + f(10);", executed=2)
        self.check("global g; g = 0; function h(); global g; "
                   "for i = 1:100; g = g + i; end; end; h(); s = g;")

    def test_fallback_runtime_cases(self):
        # Index out of bounds on a read: compiled code raises, the
        # interpreter reruns and raises its exact error.
        src = "a = 1:10; s = 0; for i = 1:100; s = s + a(i); end"
        old_threshold = mr._JIT_THRESHOLD
        try:
            mr._JIT_THRESHOLD = 8
            with self.assertRaises(Exception) as on:
                run_source(src)
            mr._JIT_ENABLED = False
            with self.assertRaises(Exception) as off:
                run_source(src)
        finally:
            mr._JIT_THRESHOLD = old_threshold
            mr._JIT_ENABLED = True
        self.assertEqual(type(on.exception), type(off.exception))
        self.assertEqual(str(on.exception), str(off.exception))
        # Growth assignment and a complex-domain sqrt are legal
        # MATLAB the compiled form cannot reproduce: it falls back
        # mid-loop, commits nothing, and the interpreter produces
        # the exact grown array / complex sum.
        for src in ("a = zeros(1, 10); for i = 1:100; a(i) = i; end",):
            env_on, env_off, stats = run_both(src)
            assert_envs_equal(self, env_on, env_off)
            self.assertEqual(stats["executed"], 0, src)
            self.assertGreaterEqual(stats["fallback"], 1, src)
        # Step 1100 widened the subset to complex: sqrt(-i) now
        # compiles (cmath dispatch) instead of falling back, with
        # the same environment as the interpreter.
        src = "s = 0; for i = 1:100; s = s + sqrt(-i); end"
        env_on, env_off, stats = run_both(src)
        assert_envs_equal(self, env_on, env_off)
        self.assertGreaterEqual(stats["executed"], 1, src)

    def test_unsupported_stays_interpreter(self):
        # User function call, string growth, whole-array operation
        # and a struct field: correct results, tier never executes.
        for src in ("s = 0; for i = 1:100; s = s + length('abc'); "
                    "end",
                    "s = ''; for i = 1:100; s = [s 'x']; end",
                    "a = 1:100; s = 0; for i = 1:100; "
                    "s = s + sum(a); end",
                    "t = struct('x', 3); s = 0; "
                    "for i = 1:100; s = s + t.x; end"):
            env_on, env_off, stats = run_both(src)
            assert_envs_equal(self, env_on, env_off)
            self.assertEqual(stats["executed"], 0, src)

    def test_small_loop_not_compiled(self):
        # Below the real threshold the interpreter path is taken.
        mr._JIT_STATS.update(compiled=0, executed=0,
                             unsupported=0, fallback=0)
        run_source("s = 0; for i = 1:100; s = s + i; end")
        self.assertEqual(mr._JIT_STATS["executed"], 0)


if __name__ == "__main__":
    unittest.main()
