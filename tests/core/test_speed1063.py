#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1063 (speed lane): scalar cell write.

ext/misc/ext_speed1063.py fast-paths ``c{i} = <scalar
expr>`` / ``c{i,j} = <scalar expr>`` in exec_cassign when
the right side is a class-preserving simple scalar, the
existing value is absent or an exact 2-D CellArray, and
the subscripts are simple-scalar integers >= 1 with no
``end`` and no logical mask; the write reuses the general
path's own ownership machinery (_grow_cell_in_place /
_grown_cell, direct slot write only when uniquely owned
with unshared grid and row). Everything else delegates to
the captured predecessor. Pinned here: identical results
(value, dtype, shape, error type) with the predecessor
seated vs the wrapper seated, across fast-path, growth,
aliasing and delegated shapes; plus one loose timing
sanity (the bench numbers live in fuzz/bench1063.py).
"""
import statistics
import time
import unittest

import numpy as np

import mr

PREV = mr._speed1063_originals
POST = mr._speed1063_patched


def seat(methods):
    mr.Interpreter.exec_cassign = methods["exec_cassign"]


def run(src):
    it = mr.Interpreter()
    it.run(mr.parse_source(src))
    return it.env


def same_value(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, np.ndarray):
        if a.shape != b.shape or a.dtype != b.dtype:
            return False
        if a.dtype == np.float64:
            # bit-exact: -0 and Inf signs are values too
            return bool(np.array_equal(a.view(np.int64),
                                       b.view(np.int64)))
        return bool(np.array_equal(a, b, equal_nan=True))
    if isinstance(a, mr.CellArray):
        return a.shape == b.shape and all(
            same_value(x, y)
            for ra, rb in zip(a.data, b.data)
            for x, y in zip(ra, rb))
    if isinstance(a, mr.StructArray):
        return a.fields == b.fields and a.shape == b.shape \
            and all(same_value(x[f], y[f])
                    for ra, rb in zip(a.data, b.data)
                    for x, y in zip(ra, rb)
                    for f in a.fields)
    return a == b


class CellWriteEquality(unittest.TestCase):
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

    def test_build_row_column_matrix(self):
        self.check(
            "c=cell(1,50); for i=1:50; c{i}=i*i; end; "
            "s=sum([c{:}]);", ["c", "s"])
        self.check(
            "c=cell(4,1); for i=1:4; c{i}=i; end; "
            "s=0; for i=1:4; s=s+c{i}; end;", ["c", "s"])
        # linear index is column-major; two subscripts too
        self.check(
            "c=cell(2,3); for i=1:6; c{i}=i; end; "
            "d=cell(2,3); for i=1:2; for j=1:3; "
            "d{i,j}=10*i+j; end; end;", ["c", "d"])
        # multi-statement and while bodies take the same path
        self.check(
            "c=cell(1,5); i=1; while i<=5; c{i}=i/2; "
            "x=c{i}; i=i+1; end;", ["c", "x"])

    def test_subscript_expressions(self):
        self.check(
            "c=cell(1,5); a=[2 4]; for i=1:3; "
            "c{i+1}=i; end; c{a(2)}=9; c{2*2-1}=8; "
            "d={5}; c{d{1}}=7;", ["c"])
        self.check(
            "c=cell(3,3); k=2; c{k,k+1}=9; c{1,1}=1;",
            ["c"])

    def test_rhs_scalar_expressions(self):
        self.check(
            "c=cell(1,8); x=3; c{1}=x; c{2}=x*x+1; "
            "c{3}=-x; c{4}=x<4; c{5}=~0; c{6}=true; "
            "c{7}=pi; c{8}=1/0;", ["c"])
        # -0 keeps its sign bit; NaN is NaN
        self.check("c{1}=-0; d=1/c{1};", ["c", "d"])
        self.check("c{1}=0/0; d=isnan(c{1});", ["c", "d"])
        self.check(
            "a=[5 6]; s.x=7; d={8}; c=cell(1,3); "
            "c{1}=a(2); c{2}=s.x; c{3}=d{1};", ["c"])
        self.check(
            "c={5}; c{1}=c{1}+1; d=c{1};", ["c", "d"])

    def test_rhs_class_changing_leaves_delegate(self):
        # uint8 saturates, single keeps its class alone:
        # the general path's dtype must survive untouched
        self.check(
            "x=uint8(200); c{1}=x; c{2}=x+100; d=c{2};",
            ["c", "d"])
        self.check(
            "x=single(3); c{1}=x; c{2}=x+1; d=c{1};",
            ["c", "d"])
        self.check(
            "s.x=uint8(7); c{1}=s.x; d=c{1};", ["c", "d"])
        self.check(
            "d={uint8(7)}; c{1}=d{1}; e=c{1};", ["c", "e"])
        # matrix reads already return double/logical scalars
        self.check(
            "a=uint8([5 6]); b=single([7 8]); "
            "e=[true false]; c=cell(1,3); c{1}=a(2); "
            "c{2}=b(1); c{3}=e(1);", ["c"])
        # complex, string, matrix, cell and empty right
        # sides are the general path's, unchanged
        self.check(
            "c=cell(1,5); c{1}=(-1)^0.5; c{2}=3+4i; "
            "c{3}='ab'; c{4}=[1 2; 3 4]; c{5}={9};", ["c"])
        self.check("c={1 2}; c{1}=[]; d=c{1};", ["c", "d"])

    def test_aliasing_value_semantics(self):
        # an aliased cell copies on write, in every holder
        self.check(
            "c={1 2}; d=c; c{1}=9; e=d{1}; f=c{1};",
            ["c", "d", "e", "f"])
        self.check(
            "c={1 2}; d={c}; c{1}=9; e=d{1}{1};",
            ["c", "d", "e"])
        self.check(
            "s.c={1 2}; c=s.c; c{1}=9; e=s.c{1};",
            ["c", "s", "e"])
        self.check(
            "c=cell(1,2); d=c; for i=1:2; c{i}=i; end; "
            "e=d{1}; f=c{2};", ["c", "d", "e", "f"])
        # a function argument aliases the caller's cell
        self.check(
            "function y=f(c); c{1}=9; y=c{1}; end; "
            "c={1 2}; y=f(c); e=c{1};", ["c", "y", "e"])
        # global / persistent / nested-shared workspaces
        # write through exactly as the general path does
        self.check(
            "function y=f(); global c; c{1}=9; y=c{1}; "
            "end; global c; c={1 2}; y=f(); e=c{1};",
            ["c", "y", "e"])
        self.check(
            "function y=f(); persistent c; "
            "if isempty(c); c={0}; end; "
            "c{1}=c{1}+1; y=c{1}; end; y=f(); y=f();",
            ["y"])
        self.check(
            "function y=f(); c={1 2}; "
            "function g(); c{1}=9; end; g(); y=c{1}; "
            "end; y=f();", ["y"])
        # the stored scalar does not alias the right-side
        # variable observably, whichever path stored it
        self.check(
            "x=5; c{1}=x; x(1)=9; d=c{1}; e=x;",
            ["c", "d", "e"])
        self.check(
            "x=5; c{1}=x; for k=1:3; x=x+1; end; "
            "d=c{1}; e=x;", ["c", "d", "e"])
        self.check(
            "c=cell(1,3); for i=1:3; c{i}=i; end; "
            "i(1)=99; d=c{3}; e=i;", ["c", "d", "e"])

    def test_growth(self):
        self.check("c{3}=9; s=size(c); e=c{1};",
                   ["c", "s", "e"])
        self.check("c{2,3}=9; s=size(c);", ["c", "s"])
        self.check(
            "for i=1:20; c{i}=i; end; s=size(c); "
            "t=sum([c{:}]);", ["c", "s", "t"])
        self.check(
            "c=cell(2,2); for i=1:6; c{i}=i; end; "
            "s=size(c); d=c{2,3}; e=c{1,3};",
            ["c", "s", "d", "e"])
        self.check(
            "c=cell(0,3); c{2}=9; s=size(c); d=c{2};",
            ["c", "s", "d"])
        self.check(
            "c=cell(3,0); c{2}=9; s=size(c); d=c{2,1};",
            ["c", "s", "d"])
        self.check(
            "c=cell(2,1); c{3,1}=9; s=size(c);",
            ["c", "s"])
        # aliased growth still copies first
        self.check(
            "c={1}; d=c; c{3}=9; s=size(d); e=d{1};",
            ["c", "d", "s", "e"])

    def test_delegated_shapes(self):
        self.check(
            "c={1 2}; c{end}=9; c{end+1}=10; s=size(c);",
            ["c", "s"])
        self.check("c{1,1,1}=9; d=c{1};", ["c", "d"])
        self.check(
            "c={'ab', [1 2]}; c{1}=9; c{2}=8;", ["c"])
        self.check(
            "a=[2 3]; c=cell(1,3); c{a(end)}=9;", ["c"])

    def test_errors_stay_the_general_paths(self):
        for src in (
                "c{0}=9;",
                "c{-1}=9;",
                "c{1.5}=9;",
                "c{NaN}=9;",
                "c{Inf}=9;",
                "c{true}=9;",
                "c{[1 2]}=9;",
                "c{:}=9;",
                "c=[1 2]; c{1}=9;",
                "c{1}=undefinedvar;",
                "c{0}=undefinedvar;",
                "a=[1 2]; c{1}=a(9);",
                "a=[1 2]; c{a(9)}=9;",
                "a=[1 2]; c{a(9)}=undefinedvar;",
                "a=[1 2]; c=[1]; c{a(9)}=9;",
                "c=cell(1,3); for i=1:5; c{i}=undefinedvar; end;",
        ):
            self.check_error(src)

    def test_build_loop_timing_sanity(self):
        # Loose only: the fast path measured ~4x on the
        # step-1054 workload (fuzz/bench1063.py); asserting
        # post < 0.6 * pre leaves wide load headroom.
        n = 2000
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "c=cell(1,10); for i=1:10; c{i}=i; end;"))
        ast = mr.parse_source(
            f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;")
        raw = {"pre": [], "post": []}
        for r in range(5):
            for arm in ("pre", "post") if r % 2 == 0 \
                    else ("post", "pre"):
                seat(PREV if arm == "pre" else POST)
                t0 = time.process_time()
                it.run(ast)
                raw[arm].append(time.process_time() - t0)
                self.assertEqual(
                    float(it.env["c"].data[0][n - 1][0, 0]),
                    float(n))
        seat(POST)
        self.assertLess(statistics.median(raw["post"]),
                        0.6 * statistics.median(raw["pre"]))


if __name__ == "__main__":
    unittest.main()
