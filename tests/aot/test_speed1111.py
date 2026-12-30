#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1111 (speed lane): cell loops in the JIT subset.

Cell construction/read at n=2000 were the largest measured
competitor gap (248.0x/96.8x Julia, re-measure 2026-12-30b):
below the 2048 JIT threshold and outside the subset, both ran
interpreted. Step 1111 compiles scalar cell-content assignment
c{i} = v and read c{i} on an existing exact 2-D CellArray
(read contents must be 1x1 double/complex/logical; a write-only
cell may hold plain arrays/text in untouched slots, which keep
their objects at commit; the pre-loop CellArray is never
written, so aliases keep their value), and a cell loop compiles
from _JIT_CELL_THRESHOLD iterations. Growth, fresh-cell
creation, non-scalar/handle/nested contents and every other
shape fall back to the interpreter whole.

Every case is differential with thresholds lowered: cell JIT
vs pre-1111 (mr._JIT_CELL=False) vs the interpreter (tier
disabled) must agree on the whole workspace -- values
bit-exact, shapes and dtypes, cell contents recursively.
Error cases must raise the same type with the same message.
Stats prove the compiled path fired where it must and stayed
out where it must not.
"""
import unittest

import numpy as np

import mr
from mr import run_source


def run_mode(src, mode):
    """(env, stats) with mode in cell/pre/off, thresholds low."""
    old = (mr._JIT_THRESHOLD, mr._JIT_CELL_THRESHOLD,
           mr._JIT_ENABLED, mr._JIT_CELL)
    try:
        mr._JIT_THRESHOLD = 8
        mr._JIT_CELL_THRESHOLD = 8
        mr._JIT_ENABLED = mode != "off"
        mr._JIT_CELL = mode == "cell"
        mr._JIT_STATS.update(compiled=0, executed=0,
                             unsupported=0, fallback=0)
        env = run_source(src).env
        return env, dict(mr._JIT_STATS)
    finally:
        (mr._JIT_THRESHOLD, mr._JIT_CELL_THRESHOLD,
         mr._JIT_ENABLED, mr._JIT_CELL) = old


def assert_value_equal(case, got, want, path):
    if type(want) is np.ndarray:
        case.assertIs(type(got), np.ndarray, path)
        case.assertEqual(got.shape, want.shape, path)
        case.assertEqual(got.dtype, want.dtype, path)
        case.assertEqual(got.tobytes(), want.tobytes(), path)
    elif type(want) is mr.CellArray:
        case.assertIs(type(got), mr.CellArray, path)
        case.assertEqual(got.shape, want.shape, path)
        for i in range(want.shape[0]):
            for j in range(want.shape[1]):
                assert_value_equal(case, got.data[i][j],
                                   want.data[i][j],
                                   f"{path}{{{i + 1},{j + 1}}}")
    else:
        case.assertEqual(type(got), type(want), path)
        case.assertEqual(repr(got), repr(want), path)


def assert_envs_equal(case, got, want):
    case.assertEqual(set(got), set(want))
    for name in want:
        assert_value_equal(case, got[name], want[name], name)


CASES = [
    # build: row, column, loop variable read as scalar in RHS
    "c=cell(1,50); for i=1:50; c{i}=i*i; end;",
    "c=cell(50,1); for i=1:50; c{i}=i; end;",
    # 2-D write and read, nested loops
    "c=cell(3,4); for i=1:3; for j=1:4; c{i,j}=i*10+j; end; end;"
    "s=0; for i=1:3; for j=1:4; s=s+c{i,j}; end; end;",
    # read: sum, offset subscript, reverse step, end subscript
    "c=num2cell(1:50); s=0; for i=1:50; s=s+c{i}; end;",
    "c=num2cell(1:50); s=0; for i=1:49; s=s+c{i+1}; end;",
    "c=num2cell(1:50); s=0; for i=50:-1:1; s=s+c{i}; end;",
    "c=num2cell(1:50); s=0; for i=1:50; s=s+c{end-i+1}; end;",
    # read+write the same cell; two cells, one read one written
    "c=num2cell(1:50); for i=1:50; c{i}=c{i}*2; end;",
    "a=num2cell(1:50); b=cell(1,50);"
    "for i=1:50; b{i}=a{i}+1; end;",
    # logical write and read; complex write and read
    "c=cell(1,50); for i=1:50; c{i}=i>25; end;"
    "s=0; for i=1:50; s=s+c{i}; end;",
    "c=cell(1,50); for i=1:50; c{i}=i+2i*i; end;"
    "s=0; for i=1:50; s=s+c{i}; end;",
    # alias keeps its value (copy-on-write); read c, write alias
    "c=num2cell(1:50); d=c; for i=1:50; c{i}=0; end;",
    "c=num2cell(1:50); d=c; for i=1:50; d{i}=c{i}+100; end;",
    # untouched slots keep mixed contents; conditional write
    "c={'a', [1 2], 3, 'b'}; for i=1:4; if i==3; c{i}=99; end; end;",
    "c=cell(1,50); for i=1:50; if i>25; c{i}=i; end; end;",
    # break/continue and the final loop-variable value
    "c=cell(1,50); for i=1:50; if i==10; break; end; c{i}=i; end;",
    "c=num2cell(1:50); s=0;"
    "for i=1:50; if i==10; continue; end; s=s+c{i}; end;",
    # growth past the shape: fallback, interpreter grows
    "c=cell(1,3); for i=1:10; c{i}=i; end;",
    # fresh cell created by the loop: unsupported, interpreter
    "for i=1:10; c{i}=i; end;",
    # non-scalar / string / integer-class contents read:
    # unsupported, interpreter decides (char arithmetic included)
    "c=num2cell(1:10); c{5}=[1 2]; s=0; for i=1:10; s=s+c{i}; end;",
    "c={'a','b','c','d','e','f','g','h','i','j'};"
    "s=0; for i=1:10; s=s+c{i}; end;",
    "c=num2cell(int32(1:10)); s=0; for i=1:10; s=s+c{i}; end;",
    # nested-cell content in a written cell: unsupported
    "c=cell(1,10); c{1}={1}; for i=1:10; c{i}=i; end;",
    # cell name also assigned as scalar in the body
    "c=cell(1,10); for i=1:10; c{i}=i; x=i; end; c=5;",
    # scalar accumulator assigned from a cell read (class kept)
    "c={true, false}; for i=1:2; x=c{i}; end;",
    "c={1+2i, 3+4i}; for i=1:2; x=c{i}; end;",
]

ERROR_CASES = [
    # out-of-bounds read
    "c=num2cell(1:5); s=0; for i=1:10; s=s+c{i}; end;",
    # nested-cell content in arithmetic
    "c=num2cell(1:10); c{3}={1}; s=0; for i=1:10; s=s+c{i}; end;",
    # non-integer subscript
    "c=num2cell(1:5); s=0; for i=1:5; s=s+c{i/2}; end;",
]


class TestCellJit(unittest.TestCase):
    def test_cases_differential(self):
        for src in CASES:
            with self.subTest(src=src):
                env_cell, _ = run_mode(src, "cell")
                env_pre, _ = run_mode(src, "pre")
                env_off, _ = run_mode(src, "off")
                assert_envs_equal(self, env_cell, env_off)
                assert_envs_equal(self, env_pre, env_off)

    def test_errors_differential(self):
        for src in ERROR_CASES:
            with self.subTest(src=src):
                seen = []
                for mode in ("cell", "pre", "off"):
                    try:
                        run_mode(src, mode)
                        seen.append(None)
                    except Exception as e:  # noqa: BLE001
                        seen.append((type(e).__name__, str(e)))
                self.assertIsNotNone(seen[0], src)
                self.assertEqual(seen[0], seen[1], src)
                self.assertEqual(seen[0], seen[2], src)

    def test_compiled_path_fires(self):
        for src in (
                "c=cell(1,50); for i=1:50; c{i}=i; end;",
                "c=num2cell(1:50); s=0; for i=1:50; s=s+c{i}; end;",
                "c=num2cell(1:50); for i=1:50; c{i}=c{i}*2; end;"):
            with self.subTest(src=src):
                _env, stats = run_mode(src, "cell")
                self.assertGreaterEqual(stats["executed"], 1)
                _env, stats = run_mode(src, "pre")
                self.assertEqual(stats["executed"], 0)

    def test_unsupported_stays_out(self):
        for src in (
                "c=num2cell(1:10); c{5}=[1 2];"
                "s=0; for i=1:10; s=s+c{i}; end;",
                "c=cell(1,10); c{1}={1}; for i=1:10; c{i}=i; end;",
                "for i=1:10; c{i}=i; end;"):
            with self.subTest(src=src):
                _env, stats = run_mode(src, "cell")
                self.assertEqual(stats["executed"], 0)
                self.assertGreaterEqual(stats["unsupported"], 1)

    def test_growth_falls_back(self):
        _env, stats = run_mode(
            "c=cell(1,3); for i=1:10; c{i}=i; end;", "cell")
        self.assertEqual(stats["executed"], 0)
        self.assertGreaterEqual(stats["fallback"], 1)

    def test_cell_threshold_default(self):
        # n=2000 (the bench shape) compiles under the shipped
        # thresholds; n=100 stays interpreted, same result.
        for n, want_executed in ((2000, 1), (100, 0)):
            src = (f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;"
                   f"s=0; for i=1:{n}; s=s+c{{i}}; end;")
            mr._JIT_STATS.update(compiled=0, executed=0,
                                 unsupported=0, fallback=0)
            env = run_source(src).env
            self.assertEqual(float(env["s"][0, 0]),
                             n * (n + 1) / 2)
            if want_executed:
                self.assertGreaterEqual(
                    mr._JIT_STATS["executed"], 1)
            else:
                self.assertEqual(mr._JIT_STATS["executed"], 0)


if __name__ == "__main__":
    unittest.main()
