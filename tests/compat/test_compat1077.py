#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1077 (Lane 1, compat): single-class preservation in dense
linear algebra -- fuzz1073 defect D1 (20/20 cases dropped single
to double).  Oracle: documented MATLAB semantics, Octave 8.4.0 on
this machine agreeing on every case probed (2026-12-29), including
the kin extras inv/kron-mixed/linsolve-mixed and the negative pins
norm(A, single(p)) and rank(single(A)) staying double.

Class is asserted through class(<expr>) directly, the fuzz1073
form; scalar results are also checked by env dtype, because a
scalar single variable read back through class() widens to double
in the current interpreter (adjacent pre-existing defect, not D1).
Values are checked alongside class so narrowing cannot silently
corrupt a result.  polyeig (D2) and decomposition (D3) are not
this lane and are not asserted here.
"""
import numpy as np

import mr
from mr import run_source

PASS = 0


def cls(expr, want="single"):
    global PASS
    got = run_source(f"y = class({expr});").env["y"]
    assert got == want, f"class({expr}) = {got!r}, want {want!r}"
    PASS += 1


def val(src, name, want, dtype):
    global PASS
    got = run_source(src).env[name]
    assert got.dtype == dtype, \
        f"{src}: {name} dtype {got.dtype}, want {dtype}"
    assert np.allclose(got, want, rtol=1e-5, atol=1e-6), \
        f"{src}: {name} = {got}, want {want}"
    PASS += 1


# --- the 20 fuzz1073 D1 cases, verbatim -------------------------
cls("det(single([2 0;0 3]))")
cls("norm(single([3 4]))")
cls("norm(single([1 2;3 4]))")
cls("trace(single([1 2;3 4]))")
cls("cond(single([1 0;0 2]))")
cls("rcond(single([1 0;0 2]))")
cls("dot(single([1 2]),single([3 4]))")
cls("dot(single([1 2]),[3 4])")
cls("cross(single([1 0 0]),single([0 1 0]))")
cls("logm(single([2.718281828459045 0;0 2.718281828459045]))")
cls("schur(single([2 1;1 2]))")
cls("hess(single([1 2 3;4 5 6;7 8 9]))")
cls("null(single([1 2;2 4]))")
cls("orth(single([1 2;2 4]))")
cls("balance(single([1 100;0.01 1]))")
cls("normest(single([1 2;3 4]))")
cls("condest(single([1 2;3 4]))")
cls(r"single([2 0;0 4])\[2;8]")
cls(r"[2 0;0 4]\single([2;8])")
cls("[2 8]/single([2 0;0 4])")

# --- kin extras, same class, Octave-probed ----------------------
cls("inv(single([2 0;0 4]))")
cls("kron(single([1 2]),[3 4])")
cls("linsolve(single([2 0;0 4]),[2;8])")
cls(r"single(2)\[2;8]")
cls("[2 8]/single(2)")
cls("cross(single([1 0 0]),[0 1 0])")

# --- multi-output: every numeric factor single, flags double ---
val("[U,T] = schur(single([2 1;1 2]));", "U",
    run_source("[U,T] = schur([2 1;1 2]);").env["U"], np.float32)
val("[P,H] = hess(single([1 2 3;4 5 6;7 8 9]));", "H",
    run_source("[P,H] = hess([1 2 3;4 5 6;7 8 9]);").env["H"],
    np.float32)
val("[T,B] = balance(single([1 100;0.01 1]));", "B",
    run_source("[T,B] = balance([1 100;0.01 1]);").env["B"],
    np.float32)
val("[L,e] = logm(single([2.718281828 0;0 2.718281828]));", "L",
    [[1, 0], [0, 1]], np.float32)
val("[L,e] = logm(single([2.718281828 0;0 2.718281828]));", "e",
    [[0]], np.float64)  # exitflag stays double
val("[n,i] = normest(single([1 2;3 4]));", "n",
    [[np.linalg.norm([[1, 2], [3, 4]], 2)]], np.float32)
val("[n,i] = normest(single([1 2;3 4]));", "i",
    run_source("[n,i] = normest([1 2;3 4]);").env["i"],
    np.float64)  # iteration count stays double
val("[c,v] = condest(single([1 2;3 4]));", "c",
    run_source("[c,v] = condest([1 2;3 4]);").env["c"], np.float32)
val("[c,v] = condest(single([1 2;3 4]));", "v",
    run_source("[c,v] = condest([1 2;3 4]);").env["v"], np.float32)

# --- values survive narrowing -----------------------------------
val("y = det(single([2 0;0 3]));", "y", [[6]], np.float32)
val("y = norm(single([3 4]));", "y", [[5]], np.float32)
val("y = trace(single([1 2;3 4]));", "y", [[5]], np.float32)
val(r"y = single([2 0;0 4])\[2;8];", "y", [[1], [2]], np.float32)
val("y = dot(single([1 2]),[3 4]);", "y", [[11]], np.float32)
val("y = inv(single([2 0;0 4]));", "y",
    [[0.5, 0], [0, 0.25]], np.float32)

# --- complex single stays complex64, norm stays real single -----
val("y = det(single([1i 0;0 2]));", "y", [[2j]], np.complex64)
val("y = trace(single([1i 2;3 4]));", "y", [[4 + 1j]],
    np.complex64)
val("y = norm(single([3+4i]));", "y", [[5]], np.float32)
val("y = dot(single([1i 2]),[3 4]);", "y", [[8 - 3j]],
    np.complex64)

# --- negative pins: double in, double out; p/tol single is not --
cls("det([2 0;0 3])", "double")
cls("norm([3 4])", "double")
cls(r"[2 0;0 4]\[2;8]", "double")
cls("norm([3 4],single(2))", "double")
cls("cond([1 0;0 2],single(1))", "double")
cls("rank(single([1 2;2 4]))", "double")  # a count, probed

print(f"test_compat1077: {PASS} checks PASS")
