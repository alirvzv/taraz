#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1045 (Lane 1, competitor-gap): cell-array construction was
quadratic -- every c{i}=... rebuilt the whole grid element by
element in Python (_grown_cell), 18,758x a Python list at n=2000
and growing with n (notes/COMPETITOR-REMEASURE-2026-12-29e-fa.md).

Fix in mr.py: a uniquely owned cell (proved by refcount at the
write site; any alias raises the count) is written in place, and
the copy path is row-level copy-on-write mirroring the step-995
struct fix -- untouched rows are shared, touched rows are copied,
and a shared row is copied before any later in-place write.

These guards pin MATLAB value semantics under every alias shape
that could leak through an in-place write, plus growth, deletion
and nested cells. The timing witness (same script before/after)
is in notes/compat/compat1045-fa.md; one generous CPU bound below
keeps the quadratic from returning unnoticed.
"""
import time

import numpy as np

import mr
from mr import run_source

PASS = 0


def ok(src):
    global PASS
    res = run_source(src)
    PASS += 1
    return res.env


def num(env, name):
    return float(np.asarray(env[name]).ravel()[0])


def size(env, name="sz"):
    return [int(v) for v in np.asarray(env[name]).ravel()]


# --- plain alias: d = c; writes through either never leak -------
env = ok("c = {1,2,3}; d = c; d{1} = 9; a = c{1}; b = d{1};")
assert num(env, "a") == 1 and num(env, "b") == 9
# second write after the copy-on-write: rows are now shared
# between c and d, so this in-place write must copy its row first
env = ok("c = {1,2,3}; d = c; c{1} = 9; c{2} = 8; c{3} = 7;"
         " a = d{1}; b = d{2}; e = d{3};")
assert (num(env, "a"), num(env, "b"), num(env, "e")) == (1, 2, 3)
env = ok("c = cell(3,3); c{2,2} = 5; d = c; c{2,2} = 9;"
         " c{1,1} = 7; c{3,3} = 6; a = d{2,2};"
         " e1 = isempty(d{1,1}); e2 = isempty(d{3,3});")
assert num(env, "a") == 5
assert bool(np.asarray(env["e1"]).ravel()[0])
assert bool(np.asarray(env["e2"]).ravel()[0])
# alias cleared: writes still land, value intact
env = ok("c = {1,2,3}; d = c; clear d; c{1} = 9; a = c{1};")
assert num(env, "a") == 9

# --- alias hidden in a struct field / a cell slot ---------------
env = ok("c = {1,2}; s.x = c; c{1} = 9; a = s.x{1}; b = c{1};")
assert num(env, "a") == 1 and num(env, "b") == 9
env = ok("c = {1,2}; e = {c}; c{1} = 9; inner = e{1}; a = inner{1};")
assert num(env, "a") == 1
# nested write s.c{1} with the struct itself aliased
env = ok("s.c = {1,2}; t = s; s.c{1} = 9; a = t.c{1}; b = s.c{1};")
assert num(env, "a") == 1 and num(env, "b") == 9
env = ok("s.c = {1,2}; t = s; s.c(1) = {9}; a = t.c{1}; b = s.c{1};")
assert num(env, "a") == 1 and num(env, "b") == 9
# field write into a cell slot, aliased
env = ok("c = cell(1,1); c{1}.x = 1; d = c; c{1}.x = 9;"
         " a = d{1}.x; b = c{1}.x;")
assert num(env, "a") == 1 and num(env, "b") == 9
# inner array taken out of an aliased cell, written, put back
# (d{1}(1) = 9 chained assignment is a pre-existing parse limit)
env = ok("c = {[1 2]}; d = c; e = d{1}; e(1) = 9; d{1} = e;"
         " a = c{1}(1); b = d{1}(1);")
assert num(env, "a") == 1 and num(env, "b") == 9
# nested cell: inner taken out, written, outer snapshot intact
env = ok("c = cell(1,1); c{1} = {1,2}; e = c{1}; e{1} = 9;"
         " inner = c{1}; a = inner{1}; b = e{1};")
assert num(env, "a") == 1 and num(env, "b") == 9
# self-containment: c{1} = c snapshots the old c
env = ok("c = {1,2}; c{1} = c; c{2} = 9; inner = c{1};"
         " a = inner{1}; b = inner{2}; e = c{2};")
assert (num(env, "a"), num(env, "b"), num(env, "e")) == (1, 2, 9)
env = ok("c = {1,2}; c(1) = {c}; c{2} = 9; inner = c{1};"
         " a = inner{2}; b = c{2};")
assert num(env, "a") == 2 and num(env, "b") == 9

# --- growth ------------------------------------------------------
env = ok("c = {1,2}; c{4} = 4; sz = size(c); e = isempty(c{3});")
assert size(env) == [1, 4] and bool(np.asarray(env["e"]).ravel()[0])
env = ok("c = {1;2}; c{4,1} = 4; sz = size(c); e = isempty(c{3,1});")
assert size(env) == [4, 1] and bool(np.asarray(env["e"]).ravel()[0])
env = ok("c{2,3} = 6; sz = size(c); a = c{2,3}; e = isempty(c{1,1});")
assert size(env) == [2, 3] and num(env, "a") == 6
assert bool(np.asarray(env["e"]).ravel()[0])
env = ok("c = cell(0,3); c{1,2} = 5; sz = size(c); a = c{1,2};")
assert size(env) == [1, 3] and num(env, "a") == 5
env = ok("c = cell(2,0); c{2,1} = 5; sz = size(c); a = c{2,1};")
assert size(env) == [2, 1] and num(env, "a") == 5
# growth through an alias: snapshot keeps its shape
env = ok("c = {1,2}; d = c; c{1,5} = 5; c{3,1} = 3;"
         " szd = size(d); szc = size(c); a = d{2};")
assert size(env, "szd") == [1, 2] and size(env, "szc") == [3, 5]
assert num(env, "a") == 2
# unpreallocated construction loop (growth every step)
env = ok("for i = 1:50; c{i} = i; end; s = sum([c{:}]);")
assert num(env, "s") == 50 * 51 / 2
env = ok("for i = 1:50; c{i,1} = i; end; s = sum([c{:}]); sz = size(c);")
assert num(env, "s") == 50 * 51 / 2 and size(env) == [50, 1]

# --- () assignment: broadcast, growth, self-assign, alias -------
env = ok("c = cell(1,3); c(1:3) = {7}; s = sum([c{:}]);")
assert num(env, "s") == 21
env = ok("c = {1,2}; c(5) = {5}; sz = size(c); a = c{5};"
         " e = isempty(c{3});")
assert size(env) == [1, 5] and num(env, "a") == 5
assert bool(np.asarray(env["e"]).ravel()[0])
env = ok("c = {1,2,3}; c(1:2) = c(2:3); a = c{1}; b = c{2}; e = c{3};")
assert (num(env, "a"), num(env, "b"), num(env, "e")) == (2, 3, 3)
env = ok("c = {1,2,3}; d = c; d(1) = {9}; d(2) = {8};"
         " a = c{1}; b = c{2};")
assert num(env, "a") == 1 and num(env, "b") == 2
env = ok("c = cell(2,2); d = c; c(1,:) = {7,8}; c(2,:) = {9,10};"
         " e = isempty(d{1,1}); s = sum([c{:}]);")
assert bool(np.asarray(env["e"]).ravel()[0]) and num(env, "s") == 34

# --- deletion ----------------------------------------------------
env = ok("c = {1,2,3}; c(2) = []; n = numel(c); a = c{2};")
assert num(env, "n") == 2 and num(env, "a") == 3
env = ok("c = {1,2;3,4}; c(:,2) = []; sz = size(c); a = c{2,1};")
assert size(env) == [2, 1] and num(env, "a") == 3
env = ok("c = {1,2;3,4}; c(1,:) = []; sz = size(c); a = c{1,2};")
assert size(env) == [1, 2] and num(env, "a") == 4
env = ok("c = {1,2,3}; d = c; d(1) = []; n = numel(c); a = c{1};")
assert num(env, "n") == 3 and num(env, "a") == 1
env = ok("c = {1,2}; c(1:2) = []; n = numel(c);")
assert num(env, "n") == 0

# --- transpose / copy independence -------------------------------
env = ok("c = {1,2,3}; d = c'; d{1} = 9; a = c{1}; sz = size(d);")
assert num(env, "a") == 1 and size(env) == [3, 1]

# --- ND cell still writes through its own branch -----------------
env = ok("c = cell(2,2,2); c{1,1,2} = 5; a = c{1,1,2};"
         " e = isempty(c{1,1,1});")
assert num(env, "a") == 5 and bool(np.asarray(env["e"]).ravel()[0])

# --- construction checksum + quadratic regression bound ----------
# Before the fix this build measured ~8.2 s CPU at n=5000
# (competitor note probe); after, ~0.11 s. Bound is generous.
it = mr.Interpreter()
it.run(mr.parse_source("c = cell(1,10); for i = 1:10; c{i} = i; end;"))
ast = mr.parse_source(
    "c = cell(1,5000); for i = 1:5000; c{i} = i; end;"
    " s = sum([c{:}]);")
c0 = time.process_time()
it.run(ast)
cpu = time.process_time() - c0
assert num(it.env, "s") == 5000 * 5001 / 2
assert cpu < 2.0, f"cell construction regressed: {cpu:.3f}s CPU"
PASS += 1

print(f"test_compat1045: {PASS} checks PASS (build5000 {cpu:.3f}s CPU)")
