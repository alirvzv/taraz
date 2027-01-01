#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 996 (Lane 1, competitor-gap): missing basics from the
second layer of the 2026-12-29 real-script probe
(notes/COMPETITOR-COMPAT-2026-12-29-fa.md): rref, semilogx,
semilogy, loglog, imshow -- all absent from mr.BUILTINS before
this step, so every script below died as undefined-variable.

Oracles: rref numbers are GNU Octave 8.4.0 output on this
machine (2026-12-29), cross-checked by an exact-rational
Gauss-Jordan below; semilog/imshow assert axes state readback
(XScale/YScale, axis limits) and the ASCII render surface.
Negative pins: bad input is EvalError, never a crash; missing
demo data beyond the bundled synthetic substitutes
(cameraman.tif / coins.png / pout.tif / rice.png, issue #8)
errors honestly, nothing fabricated.
"""
from fractions import Fraction

import numpy as np

import mr
from mr import EvalError, run_source

PASS = 0


def ok(src):
    global PASS
    res = run_source(src)
    PASS += 1
    return res


def bad(src):
    global PASS
    try:
        run_source(src)
    except EvalError:
        PASS += 1
        return
    raise AssertionError(f"expected EvalError: {src!r}")


for name in ("rref", "semilogx", "semilogy", "loglog", "imshow"):
    assert name in mr.BUILTINS and name in mr.BUILTIN_HELP, name
PASS += 1

# --- rref vs Octave 8.4.0 ---------------------------------------
env = ok("[R,p] = rref([1 2 3; 4 5 6; 7 8 10]);").env
assert np.allclose(env["R"], np.eye(3))
assert np.array_equal(env["p"], [[1, 2, 3]])
env = ok("[R,p] = rref([1 2; 2 4; 3 6]);").env
assert np.allclose(env["R"], [[1, 2], [0, 0], [0, 0]])
assert np.array_equal(env["p"], [[1]])
env = ok("R = rref([0 2 1; 0 0 3]);").env
assert np.allclose(env["R"], [[0, 1, 0], [0, 0, 1]])
env = ok("R = rref([2 4 6; 1 3 5]);").env
assert np.allclose(env["R"], [[1, 0, -1], [0, 1, 2]])
env = ok("R = rref([1 0; 0 1e-12]);").env
assert np.allclose(env["R"], np.eye(2))
env = ok("R = rref([1 0; 0 1e-12], 1e-10);").env
assert np.allclose(env["R"], [[1, 0], [0, 0]])
env = ok("R = rref([1+1i 2; 0 1]);").env
assert np.allclose(env["R"], np.eye(2))
env = ok("[R,p] = rref(zeros(2)); s = size(p);").env
assert np.allclose(env["R"], np.zeros((2, 2)))
assert np.array_equal(env["s"], [[1, 0]])
env = ok("R = rref([]); s = size(R);").env
assert np.array_equal(env["s"], [[0, 0]])

# exact-rational oracle on an integer system (independent code)
A = [[2, 1, -1, 8], [-3, -1, 2, -11], [-2, 1, 2, -3]]
M = [[Fraction(x) for x in row] for row in A]
r = 0
for c in range(4):
    piv = next((i for i in range(r, 3) if M[i][c]), None)
    if piv is None:
        continue
    M[r], M[piv] = M[piv], M[r]
    M[r] = [x / M[r][c] for x in M[r]]
    for i in range(3):
        if i != r and M[i][c]:
            M[i] = [x - M[i][c] * y for x, y in zip(M[i], M[r])]
    r += 1
exact = np.array([[float(x) for x in row] for row in M])
env = ok("R = rref([2 1 -1 8; -3 -1 2 -11; -2 1 2 -3]);").env
assert np.allclose(env["R"], exact, atol=1e-12), env["R"]

bad("R = rref('abc');")
bad("R = rref([1 2], [1 2]);")
bad("R = rref();")

# --- semilogx / semilogy / loglog state -------------------------
res = ok("semilogx([1 10 100 1000], [1 2 3 4]);"
         "ax = gca; xs = ax.XScale; ys = ax.YScale;"
         "lim = axis();")
assert res.env["xs"] == "log" and res.env["ys"] == "linear"
assert np.array_equal(res.env["lim"], [[1, 1000, 1, 4]])
assert any("*" in line for line in res.output)
res = ok("semilogy([1 2 3], [1 10 100]);"
         "ax = gca; xs = ax.XScale; ys = ax.YScale;"
         "lim = axis();")
assert res.env["xs"] == "linear" and res.env["ys"] == "log"
assert np.array_equal(res.env["lim"], [[1, 3, 1, 100]])
res = ok("loglog([1 10 100], [1 100 10000], '-o');"
         "ax = gca; xs = ax.XScale; ys = ax.YScale;")
assert res.env["xs"] == "log" and res.env["ys"] == "log"
# MATLAB idiom: multiple pairs + style, nonpositive = gap
ok("x = logspace(0, 3, 50); semilogx(x, sin(x), x, cos(x), '--');"
   "title('freq'); xlabel('Hz');")
ok("semilogx([-1 0 1 10 100], [5 4 3 2 1]);")
ok("semilogy([1 2 3]);")            # single-argument form
bad("semilogx([-1 0], [1 2]);")     # no positive x at all
bad("semilogy([1 2], [-1 0]);")
bad("semilogx();")
bad("loglog([1 2], [1 2 3]);")      # length mismatch

# --- imshow ------------------------------------------------------
res = ok("I = uint8([0 255; 255 0]); h = imshow(I);"
         "lim = axis(); dr = h.DisplayRange; cd = h.CData;")
assert np.array_equal(res.env["lim"], [[0.5, 2.5, 0.5, 2.5]])
assert np.array_equal(res.env["dr"], [[0, 255]])
assert np.array_equal(res.env["cd"],
                      np.array([[0, 255], [255, 0]], dtype=np.uint8))
assert any("@" in line for line in res.output)
res = ok("h = imshow([0 0.5; 0.5 1]); dr = h.DisplayRange;")
assert np.array_equal(res.env["dr"], [[0, 1]])
ok("imshow([0.2 0.4; 0.6 0.8], []);")          # autoscale
ok("imshow([0.2 0.4; 0.6 0.8], [0 0.5]);")     # display range
ok("RGB = zeros(4, 4, 3); RGB(:, :, 1) = 1; imshow(RGB);")
ok("imshow([1 2; 2 1], [0 0 0; 1 1 1]);")       # indexed + map
ok("imshow(logical([1 0; 0 1]));")
ok("imshow([0 1; 1 0], 'InitialMagnification', 'fit',"
   " 'Border', 'tight');")
ok("ax = gca; imshow([0 1; 1 0], 'Parent', ax);")
# filename round-trip through the existing imread/imwrite
ok("imwrite(uint8([0 128; 255 64]), '/tmp/taraz996.png');"
   "h = imshow('/tmp/taraz996.png'); lim = axis();")
ok("h = imshow('cameraman.tif');")  # synthetic substitute (issue #8)
# غلام (گام ۱۵۲۷، سویپ پین): rice.png حالا جایگزین مصنوعی همراه تراز است
# (ext/data، ۲۵۶×۲۵۶)؛ پین «نبود صادقانه» کهنه بود و به peppers.png رفت.
res = ok("h = imshow('rice.png'); lim = axis();")
assert np.array_equal(res.env["lim"], [[0.5, 256.5, 0.5, 256.5]])
bad("imshow('peppers.png');")       # not bundled: honest absence
bad("imshow([]);")
bad("imshow([0 1], [1 0]);")        # low >= high
bad("imshow([0 1], 'NoSuchKey', 1);")
bad("imshow();")

print(f"test_compat996: {PASS} checks PASS")
