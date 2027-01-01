#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1030 (lane 1, competitor gap): logical-mask indexing fast
path. Spark 1029 measured x(x>0) on 100k at ~91.6 ms vs 1.14 ms
for the NumPy equivalent; the root was a Python listcomp over the
mask plus np.unravel_index on a Python list. mr.py now evaluates
index arguments to intp arrays (_index_arrays: flatnonzero for
masks, vectorised validation for numeric indices with the old
loop as the exact-error fallback) and gathers/scatters on the
flat column-major view when it is a view. _index_lists keeps the
list contract for cell/struct/grid/string paths.

This guard pins the semantics, unchanged from before the step
(probed on the pre-1030 code): orientation of row/column/matrix
results, short masks padded with false, trailing false past the
dimension ignored, true past it an error, all-false shape,
mask assignment (scalar, vector values, short mask), mask
deletion, two-subscript masks, and the classes sharing the path
(logical, cell, string, char, sparse). A slow pure-Python
reference below cross-checks random small cases.
"""
import numpy as np

import mr
from mr import EvalError, run_source

PASS = 0


def check(name, cond):
    global PASS
    assert cond, f"FAILED: {name}"
    PASS += 1


def val(src, var="y"):
    return run_source(src).env[var]


def eq(src, expected, var="y"):
    got = val(src, var)
    exp = np.asarray(expected, dtype=float)
    check(src, type(got) is np.ndarray and got.shape == exp.shape
          and np.array_equal(got, exp))


def bad(src):
    try:
        run_source(src)
    except (EvalError, IndexError):
        check(src, True)
        return
    check(src, False)


# --- orientation: row stays row, column stays column, matrix -> column
eq("x=[10 20 30 40]; y=x(x>15);", [[20, 30, 40]])
eq("x=[10;20;30;40]; y=x(x>15);", [[20], [30], [40]])
eq("A=[1 2;3 4]; y=A(A>1);", [[3], [2], [4]])  # column-major
eq("A=[1 2;3 4]; y=A([true false;false true]);", [[1], [4]])
eq("m=[true false true]; y=m([true true false]);",
   [[1, 0]])  # logical stays logical, checked below for dtype
check("logical dtype kept",
      val("m=[true false true]; y=m([true true false]);").dtype == bool)
check("matrix mask dtype kept",
      val("m=[true false;false true]; y=m(m);").dtype == bool
      and val("m=[true false;false true]; y=m(m);").shape == (2, 1))

# --- short mask padded with false; trailing false ignored; true past = error
eq("x=[10 20 30 40]; y=x([true false true]);", [[10, 30]])
eq("x=[10;20;30;40]; y=x([true;false;true]);", [[10], [30]])
eq("A=[1 2;3 4]; y=A([true false true]);", [[1], [2]])
eq("x=[10 20 30]; y=x([true false false false]);", [[10]])
bad("x=[10 20 30]; y=x([true false false true]);")
eq("x=[10 20 30]; y=x(true);", [[10]])
eq("x=5; y=x(true);", [[5]])

# --- all-false: empty result keeps vector orientation
# (step1525: stale pin fixed. The pre-1030 shape pinned
# 0x1 for every case; documented MATLAB logical indexing keeps
# a vector's orientation even when empty -- row -> 1x0, column
# -> 0x1, matrix -> 0x1. Octave oracle agrees on the three
# full-mask cases; scalar false on a row follows the same
# orientation rule. See notes/compat/step1525-redtests-fa.md.)
for src, shape in (("x=[10 20 30]; y=x([false false false]);", (1, 0)),
                   ("x=[10;20;30]; y=x([false;false;false]);", (0, 1)),
                   ("A=[1 2;3 4]; y=A(A>9);", (0, 1)),
                   ("x=[10 20 30]; y=x(false);", (1, 0))):
    got = val(src)
    check(src, got.shape == shape and got.dtype == float)

# --- mask assignment: scalar, vector values, short mask, matrix
eq("x=[10 20 30 40]; x(x>15)=0; y=x;", [[10, 0, 0, 0]])
eq("x=[10 20 30 40]; x([true false true])=[7 8]; y=x;",
   [[7, 20, 8, 40]])
eq("x=[10;20;30;40]; x(x>15)=[7;8;9]; y=x;", [[10], [7], [8], [9]])
eq("A=[1 2;3 4]; A(A>1)=0; y=A;", [[1, 0], [0, 0]])
eq("A=[1 2;3 4]; A([true false;false true])=[7;8]; y=A;",
   [[7, 2], [3, 8]])  # values land column-major: 7 at (1,1), 8 at (2,2)
eq("x=[10 20 30]; x(true)=0; y=x;", [[0, 20, 30]])
bad("x=[10 20 30 40]; x(x>15)=[7 8];")  # 3 selected, 2 values
# value semantics: writing through a mask must not touch the alias
eq("x=[10 20 30 40]; z=x; x(x>15)=0; y=z;", [[10, 20, 30, 40]])
eq("A=[1 2;3 4]; B=A; A(A>1)=0; y=B;", [[1, 2], [3, 4]])

# --- mask deletion
eq("x=[10 20 30 40]; x(x>15)=[]; y=x;", [[10]])
eq("x=[10;20;30]; x(x>15)=[]; y=x;", [[10]])
eq("A=[1 2;3 4]; A(A>1)=[]; y=A;", [[1]])
eq("x=[10 20 30]; x([false false false])=[]; y=x;", [[10, 20, 30]])

# --- two-subscript masks
eq("A=[1 2 3;4 5 6]; y=A([true false],:);", [[1, 2, 3]])
eq("A=[1 2 3;4 5 6]; y=A(:,[true false true]);", [[1, 3], [4, 6]])
eq("A=[1 2 3;4 5 6]; A([true false],:)=0; y=A;",
   [[0, 0, 0], [4, 5, 6]])
eq("A=[1 2 3;4 5 6]; A(:,[false true false])=9; y=A;",
   [[1, 9, 3], [4, 9, 6]])

# --- classes sharing the index path
# step1525: vector orientation applies to every class. String
# now keeps it (stale (2, 1) pin fixed to (1, 2)); cell does
# not yet -- the row-cell check below is RED on purpose (real
# code bug: returns (2, 1), Octave oracle and the documented
# orientation rule give (1, 2)). See
# notes/compat/step1525-redtests-fa.md. Do not weaken.
c = val("C={10 20 30 40}; y=C([true false true false]);")
check("cell mask", c.shape == (1, 2)
      and [c.data[0][0], c.data[0][1]] == [10.0, 30.0])
c = val("C={10;20;30}; y=C([true;false;true]);")
check("cell column mask", c.shape == (2, 1)
      and [c.data[0][0], c.data[1][0]] == [10.0, 30.0])
s = val('s=["a" "b" "c"]; y=s([true false true]);')
check("string mask", s.shape == (1, 2)
      and s.flat_column_major() == ["a", "c"])
check("char mask", val("t='abcd'; y=t([true false true false]);")
      == "ac")
eq("S=sparse([1 0;0 4]); y=full(S(S>0));", [[1], [4]])
eq("S=sparse([1 2;3 4]); S(S>1)=0; y=full(S);", [[1, 0], [0, 0]])
eq("S=sparse([1 2;3 4]); S(S>1)=[]; y=full(S);", [[1]])

# --- numeric indices on the same vectorised path: shape and errors
eq("A=[1 2;3 4]; y=A([2 4;1 3]);", [[3, 4], [1, 2]])
eq("x=[10 20 30 40]; y=x([4 2]);", [[40, 20]])
eq("x=[10 20 30]; y=x(end:-1:1);", [[30, 20, 10]])
bad("x=[10 20 30]; y=x([0 2]);")
bad("x=[10 20 30]; y=x([1.5 2]);")
bad("x=[10 20 30]; y=x([4 2]);")
bad("x=[10 20 30]; y=x([nan 2]);")
eq("x=[10 20 30]; x(5)=9; y=x;", [[10, 20, 30, 0, 9]])  # growth
eq("A=[1 2;3 4]; A(3,3)=9; y=A;",
   [[1, 2, 0], [3, 4, 0], [0, 0, 9]])

# --- slow reference cross-check on random small cases
def slow_mask_read(arr, mask):
    """Documented semantics in pure Python: column-major
    selection, short mask padded false, vector orientation kept
    (step1525: empty row-vector result is 1x0, not the stale
    pre-1030 0x1 pin), matrix -> column."""
    flat_a = arr.ravel(order="F").tolist()
    flat_m = mask.ravel(order="F").tolist()
    picked = [flat_a[i] for i in range(min(len(flat_a), len(flat_m)))
              if flat_m[i]]
    if not picked:
        if arr.shape[0] == 1 and arr.shape[1] > 1:
            return np.empty((1, 0))
        return np.empty((0, 1))
    if arr.ndim == 2 and 1 in arr.shape and arr.size > 1:
        return np.array(picked).reshape(
            (-1, 1) if arr.shape[1] == 1 else (1, -1))
    return np.array(picked).reshape(-1, 1)


rng = np.random.default_rng(1030)
for trial in range(60):
    shape = [(1, 7), (7, 1), (3, 4), (5, 5), (1, 1), (2, 9)][trial % 6]
    arr = rng.standard_normal(shape)
    mlen = int(rng.integers(0, arr.size + 1))  # often short
    mask = rng.random(mlen) < 0.5
    it = mr.Interpreter()
    it.env["x"] = arr.copy()
    it.env["m"] = mask.reshape(1, -1)
    it.run(mr.parse_source("y = x(m);"))
    exp = slow_mask_read(arr, mask.reshape(1, -1))
    got = it.env["y"]
    check(f"random read {trial} shape={shape} mlen={mlen}",
          got.shape == exp.shape and np.array_equal(got, exp))
    # write: same selection zeroed, everything else untouched
    it = mr.Interpreter()
    it.env["x"] = arr.copy()
    it.env["m"] = mask.reshape(1, -1)
    it.run(mr.parse_source("x(m) = 0;"))
    exp_w = arr.copy()
    flat = exp_w.ravel(order="F").copy()
    for i in range(min(arr.size, mlen)):
        if mask[i]:
            flat[i] = 0.0
    exp_w = flat.reshape(arr.shape, order="F")
    check(f"random write {trial} shape={shape} mlen={mlen}",
          np.array_equal(it.env["x"], exp_w))

print(f"test_compat1030: {PASS} checks PASS")
