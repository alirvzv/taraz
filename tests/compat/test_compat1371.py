#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1371: backlog PR-followup edges (2026-12-29), oracle
GNU Octave on this machine, re-measured 2026-12-31:
- A(:)=[] is 0x0 (matrix, row, column, cell, struct), while
  A(1:numel)=[] keeps orientation (1x0 row / 0x1 column).
- t([],:)=[] and t(:,[])=[] are no-ops on char.
- rref(2,1.5)=1 (blanket |R|<=tol cleanup zeroed the pivot);
  rref([2 0.001],0.01) keeps 5e-4; single stays single;
  sparse stays sparse. tol=-1 is accepted by Octave too, so
  that backlog claim is dropped, not pinned as an error.
"""
import numpy as np

from mr import run_source

PASS = 0


def env(src):
    global PASS
    PASS += 1
    return run_source(src).env


def shape(src):
    return np.asarray(env(src)["s"]).ravel().tolist()


assert shape("A=[1 2;3 4]; A(:)=[]; s=size(A);") == [0, 0]
assert shape("A=[1 2 3]; A(:)=[]; s=size(A);") == [0, 0]
assert shape("A=[1;2]; A(:)=[]; s=size(A);") == [0, 0]
assert shape("c={1,2}; c(:)=[]; s=size(c);") == [0, 0]
assert shape("s0=struct('a',{1,2}); s0(:)=[]; s=size(s0);") == [0, 0]
# orientation kept for explicit full-range deletion
assert shape("A=[1 2]; A(1:2)=[]; s=size(A);") == [1, 0]
assert shape("A=[1;2]; A(1:2)=[]; s=size(A);") == [0, 1]
assert shape("A=[1 2;3 4]; A(1:4)=[]; s=size(A);") == [1, 0]
# partial deletion unchanged
e = env("A=[1 2;3 4]; A(2)=[];")
assert np.asarray(e["A"]).ravel().tolist() == [1, 2, 4]
# char empty-index deletion is a no-op
assert env("t='abc'; t([],:)=[];")["t"] == "abc"
assert env("t='abc'; t(:,[])=[];")["t"] == "abc"
assert env("t='abc'; t([])=[];")["t"] == "abc"
# rref edges
assert float(np.asarray(env("R=rref(2,1.5);")["R"]).ravel()[0]) == 1.0
r = np.asarray(env("R=rref([2 0.001],0.01);")["R"]).ravel()
assert r[0] == 1.0 and abs(r[1] - 5e-4) < 1e-15
assert env("R=rref(single([1 2;3 4])); c=class(R);")["c"] == "single"
e = env("R=rref(sparse([1 2;3 4])); iss=issparse(R);")
assert bool(np.asarray(e["iss"]).ravel()[0])
assert np.asarray(env("R=rref([1 2;2 4]);")["R"]).tolist() == [[1, 2], [0, 0]]
print(f"PASS {PASS}/{PASS}")
