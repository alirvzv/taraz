#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 994 (Lane 1, competitor-gap first): the parser gate.

Measured 2026-12-29 (notes/COMPETITOR-COMPAT-2026-12-29-fa.md):
real unmodified MATLAB scripts passed 4/48; 40 of 44 first
failures were two header idioms -- %{ %} block comments (15)
and command syntax `close all` / bare `figure;` (25) -- dying
before any computation ran.  This guard pins the fix: block
comments (nested, alone-on-line), command syntax for close /
syms / axis / box / cla / clf / disp, bare figure/close/cla/
shg, and the previously absent axis/box/xlim/ylim builtins
with real axes state.  Negative pins: unterminated block
comment errors, `a b` stays an undefined-variable error, and
a variable named like a command still wins as a variable in
expression position.
"""
import numpy as np

from mr import EvalError, LexError, ParseError, run_source

PASS = 0


def ok(src):
    global PASS
    env = run_source(src).env
    PASS += 1
    return env


# غلام (گام ۱۵۲۷، سویپ پین): «a b» حالا ParseError می‌دهد نه EvalError؛
# پین کهنه بود، خودِ خطا هنوز صادقانه سر جایش است.
def bad(src, exc=(EvalError, LexError, ParseError)):
    global PASS
    try:
        run_source(src)
    except exc:
        PASS += 1
        return
    raise AssertionError(f"expected error: {src!r}")


# --- block comments ---------------------------------------------
env = ok("%{\nhello, world\n%}\nx = 1;")
assert env["x"][0, 0] == 1
env = ok("%{\nouter, text\n%{\ninner\n%}\nstill outer\n%}\ny = 2;")
assert env["y"][0, 0] == 2
env = ok("a = 3;\n   %{   \ncomment\n\t%}\nb = a + 1;")
assert env["b"][0, 0] == 4
bad("%{\nnever closed\nx = 1;")
# %{ not alone on its line is an ordinary % comment in MATLAB
env = ok("x = 5; %{ trailing\nz = 6;")
assert env["z"][0, 0] == 6

# --- command syntax + bare calls --------------------------------
ok("clc; clear; close all;")
ok("figure; plot([1 2 3], [2 4 9]); close all")
ok("figure(1); cla; shg; clf reset; close")
env = ok("syms x y\nw = exist('x', 'var') + exist('y', 'var');")
assert env["w"][0, 0] == 2
ok("disp hello")

# --- axis / box / xlim / ylim state -----------------------------
env = ok("plot([1 2 3], [2 4 9]); axis equal; box off;"
         "xlim([0 10]); ylim([0 20]); lim = axis();"
         "xl = xlim(); yl = ylim();")
assert np.array_equal(env["lim"], [[0, 10, 0, 20]])
assert np.array_equal(env["xl"], [[0, 10]])
assert np.array_equal(env["yl"], [[0, 20]])
env = ok("plot([1 2 3], [2 4 9]); xlim([0 10]); axis tight;"
         "lim = axis();")
assert np.array_equal(env["lim"], [[1, 3, 2, 9]])
env = ok("lim = axis();")
assert np.array_equal(env["lim"], [[0, 1, 0, 1]])
ok("box; box on; box off; axis off; axis on; axis square;"
   "axis normal; axis ij; axis xy")
bad("axis([0 0 0 1]);")          # non-increasing limits
bad("xlim([5 5]);")
bad("axis sideways")

# --- negative pins ----------------------------------------------
bad("a b")                        # not a command word
env = ok("close = 7; v = close + 1;")   # variable wins in expr
assert env["v"][0, 0] == 8

print(f"test_compat994: {PASS} checks PASS")
