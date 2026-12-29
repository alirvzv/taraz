#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1058 (speed lane): scalar cell-content reads.

ext/misc/ext_speed1058.py teaches _simple_scalar_value the
``c{i}`` / ``c{i,j}`` node (plain-variable exact CellArray,
simple-scalar integer subscripts in bounds, no ``end``,
1x1 float64/logical content) and fast-paths the same
single-element selection in eval_cell_contents for content
of any type. Everything else delegates to the captured
predecessors, so the general evaluator keeps producing the
real value or the real error. Pinned here: identical
results (value, dtype, error type) with the predecessors
seated vs the wrappers seated, across fast-path and
delegated shapes; plus one loose timing sanity (the bench
numbers live in fuzz/bench1058.py, not here).
"""
import statistics
import time
import unittest

import numpy as np

import mr

PREV = mr._speed1058_originals
POST = mr._speed1058_patched


def seat(methods):
    mr.Interpreter._simple_scalar_value = \
        methods["_simple_scalar_value"]
    mr.Interpreter.eval_cell_contents = \
        methods["eval_cell_contents"]


def run(src):
    it = mr.Interpreter()
    it.run(mr.parse_source(src))
    return it.env


def same_value(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, np.ndarray):
        return a.shape == b.shape and a.dtype == b.dtype \
            and bool(np.array_equal(
                a.view(np.int64) if a.dtype == np.float64
                else a,
                b.view(np.int64) if b.dtype == np.float64
                else b, equal_nan=True))
    if isinstance(a, mr.CellArray):
        return a.shape == b.shape and all(
            same_value(x, y)
            for ra, rb in zip(a.data, b.data)
            for x, y in zip(ra, rb))
    return a == b


class CellReadEquality(unittest.TestCase):
    def tearDown(self):
        seat(POST)

    def check(self, src, names):
        seat(PREV)
        env_pre = run(src)
        seat(POST)
        env_post = run(src)
        for name in names:
            self.assertTrue(
                same_value(env_pre[name], env_post[name]),
                f"{name} in {src!r}: {env_pre[name]!r} vs "
                f"{env_post[name]!r}")

    def check_error(self, src):
        seat(PREV)
        with self.assertRaises(Exception) as pre:
            run(src)
        seat(POST)
        with self.assertRaises(Exception) as post:
            run(src)
        self.assertIs(type(pre.exception),
                      type(post.exception), src)

    def test_row_cell_read_loop(self):
        self.check(
            "c=cell(1,50); for i=1:50; c{i}=i*i; end; "
            "s=0; for i=1:50; s=s+c{i}; end;", ["s", "c"])

    def test_column_and_matrix_cell(self):
        self.check(
            "c=cell(4,1); for i=1:4; c{i}=i; end; "
            "s=0; for i=1:4; s=s+c{i}; end;", ["s"])
        # linear index is column-major; two subscripts too
        self.check(
            "c={1 2 3; 4 5 6}; a=c{2}; b=c{4}; d=c{2,3}; "
            "e=c{1,1}; s=0; for i=1:6; s=s+c{i}; end;",
            ["a", "b", "d", "e", "s"])

    def test_subscript_expressions(self):
        self.check(
            "c={10 20 30 40}; a=[2 4]; s=0; "
            "for i=1:3; s=s+c{i+1}; end; t=c{a(2)}; "
            "u=c{2*2-1};", ["s", "t", "u"])
        # nested cell read as subscript and as content
        self.check(
            "d={2}; c={10 20 30}; s=c{d{1}}; "
            "e={{7}}; t=e{1}{1};", ["s", "t"])

    def test_content_kinds_delegate_or_match(self):
        # logical content takes the fast path as bool
        self.check(
            "c={true false true}; s=0; "
            "for i=1:3; s=s+c{i}; end;", ["s"])
        # string / matrix / nested / empty / complex content
        # in general contexts returns the identical value
        self.check(
            "c={'ab', [1 2; 3 4], {9}, [], 3+4i}; "
            "a=c{1}; b=c{2}; d=c{3}; e=c{4}; f=c{5};",
            ["a", "b", "d", "e", "f"])
        # multi-statement loop body (eval_cell_contents path)
        self.check(
            "c={'a','bb','ccc'}; s=0; for i=1:3; "
            "x=c{i}; s=s+length(x); end;", ["s", "x"])
        # NaN / Inf contents keep bit patterns through s=s+c{i}
        self.check(
            "c={NaN, Inf, -Inf, 1.5}; s=0; "
            "for i=1:4; s=s+c{i}; end;", ["s"])

    def test_delegated_selections(self):
        self.check(
            "c={1 2 3 4}; a=[c{:}]; b=c{end}; d=c{end-1}; "
            "e=[c{2:3}]; v=[1 3]; f=[c{v}]; "
            "g=[c{logical([1 0 1 0])}];",
            ["a", "b", "d", "e", "f", "g"])
        # end nested in a subscript belongs to the inner
        # index context, never to the simple evaluator
        self.check(
            "a=[2 3]; c={10 20 30}; x=c{a(end)};", ["x"])

    def test_errors_stay_the_general_paths(self):
        for src in (
                "c={1 2 3}; a=c{4};",
                "c={1 2 3}; a=c{0};",
                "c={1 2 3}; a=c{-1};",
                "c={1 2 3}; a=c{1.5};",
                "c={1 2 3}; a=c{NaN};",
                "c={1 2 3}; a=c{Inf};",
                "c={1 2; 3 4}; a=c{3,1};",
                "c={1 2; 3 4}; a=c{1,3};",
                "a=nosuchcell{1};",
                "c=[1 2 3]; a=c{1};",
                "c=cell(1,3); s=0; for i=1:5; s=s+c{i}; end;",
        ):
            self.check_error(src)

    def test_read_loop_timing_sanity(self):
        # Loose only: the fast path measured ~9x on the
        # step-1054 workload (fuzz/bench1058.py); asserting
        # post < 0.6 * pre leaves wide load headroom.
        n = 2000
        it = mr.Interpreter()
        it.run(mr.parse_source(
            f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;"))
        ast = mr.parse_source(
            f"s=0; for i=1:{n}; s=s+c{{i}}; end;")
        raw = {"pre": [], "post": []}
        for r in range(5):
            for arm in ("pre", "post") if r % 2 == 0 \
                    else ("post", "pre"):
                seat(PREV if arm == "pre" else POST)
                t0 = time.process_time()
                it.run(ast)
                raw[arm].append(time.process_time() - t0)
                self.assertEqual(float(it.env["s"][0, 0]),
                                 n * (n + 1) / 2)
        seat(POST)
        self.assertLess(statistics.median(raw["post"]),
                        0.6 * statistics.median(raw["pre"]))


if __name__ == "__main__":
    unittest.main()
