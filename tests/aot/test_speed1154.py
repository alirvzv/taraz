#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1154 (speed lane): exact-integer reduction
loops vectorised under a proof.

ext_speed1154 wraps _exec_for above ext_speed1131 and takes
only s = s +/- x(i) / x(i) + s and s = s +/- i / i + s over
an integer range when every summed value is integer-valued
and |s0| + n*max|value| <= 2^53, where the sequential and
pairwise sums are the same exact integer bit for bit.
Everything else delegates whole to the captured predecessor.

Every case is differential: the same source and seed
environment run with _exec_for seated to
mr._speed1154_originals (behaviour before this step, core
JIT included) against mr._speed1154_patched, comparing the
whole environment bit for bit (shape, dtype, raw bytes),
printed output, and error type and message. One test runs
the production chain as loaded. The bench is
fuzz/bench1154.py.
"""
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1154_originals
PATCHED = mr._speed1154_patched
PRODUCTION = mr.Interpreter._exec_for
SEEDS = {"true", "false", "pi", "inf", "Inf", "nan", "NaN",
         "i", "j", "eps", "ans"}


def snap(v):
    if type(v) is np.ndarray:
        return ("nd", v.shape, str(v.dtype), v.tobytes())
    if isinstance(v, mr.CellArray):
        return ("cell", v.shape,
                tuple(snap(x) for row in v.data for x in row))
    if isinstance(v, mr.StructArray):
        return ("struct", v.shape, tuple(v.fields),
                tuple(tuple(snap(d[f]) for f in v.fields)
                      for row in v.data for d in row))
    return (type(v).__name__, repr(v))


def run_case(src, seed, seat):
    it = mr.Interpreter()
    for name, value in seed.items():
        it.env[name] = value.copy() if type(value) is np.ndarray \
            else value
    mr.Interpreter._exec_for = seat
    try:
        it.run(mr.parse_source(src))
        err = None
    except Exception as e:  # differential: type + message
        err = (type(e).__name__, str(e))
    finally:
        mr.Interpreter._exec_for = PRODUCTION
    env = {k: snap(v) for k, v in it.env.items()
           if k not in SEEDS}
    return env, list(it.output), err


class Speed1154Guard(unittest.TestCase):
    def check(self, src, seed=None):
        seed = seed or {}
        pre = run_case(src, seed, ORIGINALS["_exec_for"])
        post = run_case(src, seed, PATCHED["_exec_for"])
        self.assertEqual(pre, post, src)
        return post

    def test_indexed_forms(self):
        rng = np.random.default_rng(7)
        a = np.floor(rng.random((1, 5000)) * 2000) - 1000
        for src in (
                "s=0; for i=1:5000; s=s+a(i); end;",
                "s=3; for i=1:5000; s=a(i)+s; end;",
                "s=0; for i=1:5000; s=s-a(i); end;",
                "s=0; for i=5000:-1:1; s=s+a(i); end;",
                "s=0; for i=2:3:5000; s=s+a(i); end;",
                "n=5000; s=0; for i=1:n; s=s+a(i); end;",
                "s=0; for i=1:4999.5; s=s+a(i); end;",
                "s=0; for i=1:5000; s=s+a(i); end; t=s;"):
            self.check(src, {"a": a})

    def test_counter_forms(self):
        for src in (
                "s=0; for i=1:100000; s=s+i; end;",
                "s=0; for i=1:100000; s=i+s; end;",
                "s=10; for i=100000:-2:2; s=s-i; end;",
                "s=-5; for i=-50000:50000; s=s+i; end;"):
            self.check(src)

    def test_shapes_and_classes(self):
        col = (np.arange(3000, dtype=float) % 97).reshape(-1, 1)
        mat = (np.arange(3600, dtype=float) % 89).reshape(60, 60)
        logical = (np.arange(3000) % 3 == 0).reshape(1, -1)
        self.check("s=0; for i=1:3000; s=s+a(i); end;",
                   {"a": col})
        # Column-major linear indexing over a matrix.
        self.check("s=0; for i=1:3600; s=s+a(i); end;",
                   {"a": mat})
        self.check("s=1; for i=1:3000; s=s+a(i); end;",
                   {"a": logical})

    def test_signed_zero_and_alias(self):
        neg_zero = np.full((1, 1000), -0.0)
        self.check("s=0; for i=1:1000; s=s+a(i); end;",
                   {"a": neg_zero})
        self.check("s=-0; for i=1:1000; s=s+a(i); end;",
                   {"a": neg_zero})
        self.check("s=-0; for i=1:1000; s=s-a(i); end;",
                   {"a": neg_zero})
        a = np.ones((1, 1000))
        # An alias of the accumulator keeps its old value; the
        # base array is read, never written.
        self.check(
            "s=7; keep=s; for i=1:1000; s=s+a(i); end;",
            {"a": a})

    def test_delegations(self):
        frac = np.full((1, 5000), 0.1)
        with_nan = np.ones((1, 5000)); with_nan[0, 2500] = np.nan
        with_inf = np.ones((1, 5000)); with_inf[0, 2500] = np.inf
        huge = np.full((1, 5000), 2.0 ** 45)  # n*max > 2^53
        ints = np.ones((1, 5000))
        for src, seed in (
                # Non-integer data: pairwise != sequential.
                ("s=0; for i=1:5000; s=s+a(i); end;",
                 {"a": frac}),
                ("s=0; for i=1:5000; s=s+a(i); end;",
                 {"a": with_nan}),
                ("s=0; for i=1:5000; s=s+a(i); end;",
                 {"a": with_inf}),
                ("s=0; for i=1:5000; s=s+a(i); end;",
                 {"a": huge}),
                # Non-integer accumulator.
                ("s=0.5; for i=1:5000; s=s+a(i); end;",
                 {"a": ints}),
                # Below the taken threshold.
                ("s=0; for i=1:100; s=s+a(i); end;",
                 {"a": ints}),
                # Empty range leaves the loop variable alone.
                ("i=42; s=0; for i=5:1; s=s+a(i); end;",
                 {"a": ints}),
                # Echo form (no semicolon) delegates.
                ("s=0; for i=1:5000; s=s+a(i) end;",
                 {"a": ints}),
                # Two-statement body and other shapes.
                ("s=0; for i=1:5000; s=s+a(i); t=i; end;",
                 {"a": ints}),
                ("s=0; for i=1:5000; s=s*a(i); end;",
                 {"a": ints}),
                ("s=0; for i=1:5000; s=s+a(i)+1; end;",
                 {"a": ints})):
            self.check(src, seed)

    def test_errors_delegate(self):
        ints = np.ones((1, 1000))
        for src, seed in (
                # Index past the end.
                ("s=0; for i=1:5000; s=s+a(i); end;",
                 {"a": ints}),
                ("s=0; for i=0:999; s=s+a(i); end;",
                 {"a": ints}),
                # Undefined accumulator / base / bound.
                ("for i=1:5000; s=s+a(i); end;", {"a": ints}),
                ("s=0; for i=1:5000; s=s+b(i); end;", {}),
                ("s=0; for i=1:m; s=s+a(i); end;",
                 {"a": ints})):
            self.check(src, seed)

    def test_production_chain(self):
        rng = np.random.default_rng(20261229)
        a = np.floor(rng.random((1, 100000)) * 1000)
        src = "s=0; for i=1:100000; s=s+a(i); end;"
        pre = run_case(src, {"a": a}, ORIGINALS["_exec_for"])
        prod = run_case(src, {"a": a}, PRODUCTION)
        self.assertEqual(pre, prod)


if __name__ == "__main__":
    unittest.main()
