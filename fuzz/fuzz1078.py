#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1078 differential fuzzer: Fourier transforms + convolution (Lane 2).

Family choice: recent fuzz families were set ops (1011), strings
(1016), polynomial (1021), logical/bitwise (1026), indexing (1031),
descriptive stats (1036), min/max (1041), array manipulation (1046),
rounding (1051), datetime (1057), interpolation (1062), elementary
math pass 2 (1067), dense linear algebra (1073).  The Fourier /
convolution family (fft/ifft/fft2/ifft2/fftn/ifftn/fftshift/
ifftshift/nextpow2/dct/idct/dct2/idct2/conv/conv2/deconv) has not
had a dedicated pass in this sequence.

Oracle: documented MATLAB semantics computed independently with
NumPy (np.fft, np.convolve, np.polydiv) and SciPy (scipy.fft dct/
idct/dctn/idctn with norm='ortho', which is MATLAB's documented
dct normalisation; scipy.signal.convolve2d), plus Octave 8.4.0 on
this machine probed for class/empty/error semantics where MATLAB
and Octave agree:
  - class(fft(single)) = class(ifft/fft2/fftn/nextpow2/conv single)
    = 'single' in Octave; MATLAB documents single support for the
    fft family and conv.  dct/idct/dct2/idct2 are Signal Processing
    Toolbox in MATLAB (single in, single out, documented); Octave
    core has no dct (signal package absent), so dct class rests on
    MATLAB documentation alone.
  - fft(zeros(0,3)) is 0x3, fft(zeros(3,0)) is 3x0, fft2/fftn of
    0x3 is 0x3 in Octave; asserted.
  - fft(x,0) is 1x0 in Octave (no error); asserted as shape only.
  - nextpow2(-3)=2, nextpow2(0)=0, nextpow2(0.5)=-1,
    nextpow2(Inf)=Inf, nextpow2(NaN)=NaN in Octave, matching
    MATLAB's documented |n| definition; asserted.
  - ifft(X,'symmetric') is MATLAB-documented; Octave 8.4.0 rejects
    the flag, so symmetric sections rest on MATLAB documentation.
Not asserted (MATLAB/Octave divergence or documentation uncertain
offline): fft/fftshift with dim > ndims (Octave errors on fft dim 3
of a 2-D array; MATLAB behaviour not verifiable offline),
class(fft(true)) (Octave 'logical', MATLAB double), NaN/Inf
elementwise patterns in fft output, fftw/goertzel/czt/hilbert
(not in this pass).  conv/conv2 'same' oracle is the MATLAB/Octave
central part (size of first argument, offset floor(len(v)/2) per
dimension, probed on Octave 8.4.0); NumPy/SciPy 'same' centres
differently and is not used.  deconv remainder oracle is
right-aligned to length(b) per Octave probe.
Seed fixed.  Exit code 1 if any mismatch.
"""
import sys

import numpy as np
import scipy.fft as sfft
import scipy.signal as ssig

import mr

SEED = 10781078
rng = np.random.default_rng(SEED)
stats = {}
examples = {}
runs = 0


def fmt(a):
    a = np.asarray(a)
    if a.ndim == 0:
        a = a.reshape(1, 1)
    if a.ndim == 1:
        a = a.reshape(1, -1)
    rows = []
    for row in a:
        cells = []
        for z in row:
            if np.iscomplexobj(a) or isinstance(z, complex):
                cells.append(f"({z.real:.17g})+({z.imag:.17g})*1i")
            else:
                cells.append(f"{float(z):.17g}")
        rows.append(" ".join(cells))
    return "[" + ";".join(rows) + "]"


def record(sec, nbad, ntot, example=None):
    st = stats.setdefault(sec, [0, 0])
    st[0] += nbad
    st[1] += ntot
    if nbad and example:
        examples.setdefault(sec, example)


def check(sec, src, expected, tol=1e-9):
    global runs
    runs += 1
    exp = np.asarray(expected, dtype=complex)
    if exp.ndim == 0:
        exp = exp.reshape(1, 1)
    if exp.ndim == 1:
        exp = exp.reshape(1, -1)
    try:
        got = mr.run_source(src).env["y"]
    except Exception as e:
        record(sec, max(exp.size, 1), max(exp.size, 1),
               f"{src} -> {type(e).__name__}: {e}")
        return
    got = np.asarray(got, dtype=complex)
    if got.shape != exp.shape:
        record(sec, max(exp.size, 1), max(exp.size, 1),
               f"{src} -> shape {got.shape}, want {exp.shape}")
        return
    bad = ~((got == exp) | (np.isnan(got) & np.isnan(exp)) |
            np.isclose(got, exp, rtol=tol, atol=tol, equal_nan=False))
    nbad = int(bad.sum())
    ex = None
    if nbad:
        i = np.argwhere(bad)[0]
        ex = f"{src} -> got {got[tuple(i)]}, want {exp[tuple(i)]}"
    record(sec, nbad, max(exp.size, 1), ex)


def check_class(sec, expr, want):
    global runs
    runs += 1
    try:
        got = mr.run_source(f"y=class({expr})").env["y"]
    except Exception as e:
        record(sec, 1, 1, f"class({expr}) -> {type(e).__name__}: {e}")
        return
    record(sec, 0 if got == want else 1, 1,
           f"class({expr}) -> {got!r}, want {want!r}")


def check_err(sec, src):
    global runs
    runs += 1
    try:
        mr.run_source(src)
        record(sec, 1, 1, f"{src} -> no error")
    except mr.EvalError:
        record(sec, 0, 1)
    except Exception as e:
        record(sec, 1, 1, f"{src} -> raw leak {type(e).__name__}: {e}")


def rand(shape, cx=False):
    a = rng.standard_normal(shape) * rng.choice([0.01, 1.0, 100.0])
    if cx:
        a = a + 1j * rng.standard_normal(shape)
    return a


# --- fft / ifft vectors: row, column, real, complex, n pad/truncate
for _ in range(160):
    n = int(rng.integers(1, 41))
    x = rand(n, cx=bool(rng.integers(0, 2)))
    col = bool(rng.integers(0, 2))
    xs = fmt(x.reshape(-1, 1) if col else x)
    check("fft-vec", f"y=fft({xs})",
          np.fft.fft(x).reshape(-1, 1) if col else np.fft.fft(x))
    check("ifft-vec", f"y=ifft({xs})",
          np.fft.ifft(x).reshape(-1, 1) if col else np.fft.ifft(x))
    m = int(rng.integers(1, 51))
    # scalar input with n: Octave fft(5,4) is 4x1 (column), mr agrees
    coln = col or n == 1
    check("fft-n", f"y=fft({xs},{m})",
          np.fft.fft(x, m).reshape(-1, 1) if coln else np.fft.fft(x, m))
    check("ifft-n", f"y=ifft({xs},{m})",
          np.fft.ifft(x, m).reshape(-1, 1) if coln else np.fft.ifft(x, m))

# --- fft / ifft matrices along dims, with and without n
for _ in range(120):
    shape = (int(rng.integers(1, 9)), int(rng.integers(1, 9)))
    A = rand(shape, cx=bool(rng.integers(0, 2)))
    dim = int(rng.integers(1, 3))
    check("fft-dim", f"y=fft({fmt(A)},[],{dim})",
          np.fft.fft(A, axis=dim - 1))
    check("ifft-dim", f"y=ifft({fmt(A)},[],{dim})",
          np.fft.ifft(A, axis=dim - 1))
    m = int(rng.integers(1, 13))
    check("fft-dim-n", f"y=fft({fmt(A)},{m},{dim})",
          np.fft.fft(A, m, axis=dim - 1))

# --- ifft 'symmetric': conjugate-symmetric spectrum -> real signal
for _ in range(60):
    n = int(rng.integers(2, 33))
    x = rand(n)
    X = np.fft.fft(x)
    check("ifft-symmetric", f"y=ifft({fmt(X)},'symmetric')", x)
    check("ifft-nonsymmetric", f"y=ifft({fmt(X)},'nonsymmetric')", x)

# --- fft2 / ifft2 / fftn / ifftn, plain and size pad/truncate
for _ in range(110):
    shape = (int(rng.integers(1, 9)), int(rng.integers(1, 9)))
    A = rand(shape, cx=bool(rng.integers(0, 2)))
    check("fft2", f"y=fft2({fmt(A)})", np.fft.fft2(A))
    check("ifft2", f"y=ifft2({fmt(A)})", np.fft.ifft2(A))
    check("fftn", f"y=fftn({fmt(A)})", np.fft.fftn(A))
    check("ifftn", f"y=ifftn({fmt(A)})", np.fft.ifftn(A))
    m1, m2 = int(rng.integers(1, 13)), int(rng.integers(1, 13))
    check("fft2-size", f"y=fft2({fmt(A)},{m1},{m2})",
          np.fft.fft2(A, (m1, m2)))
    check("fftn-size", f"y=fftn({fmt(A)},[{m1} {m2}])",
          np.fft.fftn(A, (m1, m2)))

# --- fftshift / ifftshift, whole array and per-dim
for _ in range(110):
    shape = (int(rng.integers(1, 10)), int(rng.integers(1, 10)))
    A = rand(shape, cx=bool(rng.integers(0, 2)))
    check("fftshift", f"y=fftshift({fmt(A)})", np.fft.fftshift(A))
    check("ifftshift", f"y=ifftshift({fmt(A)})", np.fft.ifftshift(A))
    dim = int(rng.integers(1, 3))
    check("fftshift-dim", f"y=fftshift({fmt(A)},{dim})",
          np.fft.fftshift(A, axes=dim - 1))
    check("ifftshift-dim", f"y=ifftshift({fmt(A)},{dim})",
          np.fft.ifftshift(A, axes=dim - 1))

# --- nextpow2: scalars, vectors, fractions, exact powers, negatives
for _ in range(140):
    kind = int(rng.integers(0, 4))
    if kind == 0:
        v = float(rng.standard_normal() * 10.0 ** int(rng.integers(-6, 7)))
    elif kind == 1:
        v = float(2.0 ** int(rng.integers(-20, 31)))
    elif kind == 2:
        v = float(rng.integers(-100000, 100001))
    else:
        v = float(rng.uniform(-1, 1))
    exp = 0.0 if v == 0 else float(np.ceil(np.log2(abs(v))))
    check("nextpow2", f"y=nextpow2({v:.17g})", exp)
vals = rng.standard_normal((3, 7)) * 1000
exp = np.where(vals == 0, 0.0, np.ceil(np.log2(np.abs(vals))))
check("nextpow2-matrix", f"y=nextpow2({fmt(vals)})", exp)
check("nextpow2-special", "y=[nextpow2(0) nextpow2(-3) nextpow2(0.5) "
      "nextpow2(1) nextpow2(2) nextpow2(Inf) nextpow2(NaN)]",
      [0, 2, -1, 0, 1, np.inf, np.nan])

# --- dct / idct vectors, n pad/truncate, matrix columnwise; dct2/idct2
for _ in range(110):
    n = int(rng.integers(1, 33))
    x = rand(n)
    col = bool(rng.integers(0, 2))
    xs = fmt(x.reshape(-1, 1) if col else x)
    check("dct-vec", f"y=dct({xs})",
          sfft.dct(x, norm="ortho").reshape(-1, 1) if col
          else sfft.dct(x, norm="ortho"))
    check("idct-vec", f"y=idct({xs})",
          sfft.idct(x, norm="ortho").reshape(-1, 1) if col
          else sfft.idct(x, norm="ortho"))
    m = int(rng.integers(1, 41))
    xp = np.zeros(m)
    xp[:min(n, m)] = x[:min(n, m)]
    check("dct-n", f"y=dct({xs},{m})",
          sfft.dct(xp, norm="ortho").reshape(-1, 1) if (col or n == 1)
          else sfft.dct(xp, norm="ortho"))
for _ in range(60):
    shape = (int(rng.integers(1, 9)), int(rng.integers(1, 9)))
    A = rand(shape)
    # MATLAB dct: columns of a matrix, but a row vector stays a vector
    check("dct-matrix", f"y=dct({fmt(A)})",
          sfft.dct(A, axis=1 if shape[0] == 1 else 0, norm="ortho"))
    check("dct2", f"y=dct2({fmt(A)})", sfft.dctn(A, norm="ortho"))
    check("idct2", f"y=idct2({fmt(A)})", sfft.idctn(A, norm="ortho"))

# --- conv full/same/valid, conv2, deconv
for _ in range(130):
    n, m = int(rng.integers(1, 21)), int(rng.integers(1, 21))
    u, v = rand(n, cx=bool(rng.integers(0, 2))), rand(m)
    check("conv-full", f"y=conv({fmt(u)},{fmt(v)})", np.convolve(u, v))
    # MATLAB/Octave 'same': central part of full conv, size of u,
    # starting at floor(len(v)/2); NumPy 'same' centres differently
    full = np.convolve(u, v)
    st = len(v) // 2
    check("conv-same", f"y=conv({fmt(u)},{fmt(v)},'same')",
          full[st:st + len(u)])
    if n >= m:
        check("conv-valid", f"y=conv({fmt(u)},{fmt(v)},'valid')",
              np.convolve(u, v, "valid"))
for _ in range(70):
    A = rand((int(rng.integers(1, 8)), int(rng.integers(1, 8))))
    B = rand((int(rng.integers(1, 6)), int(rng.integers(1, 6))))
    for mode in ("full", "same", "valid"):
        if mode == "valid" and (B.shape[0] > A.shape[0]
                                or B.shape[1] > A.shape[1]):
            continue
        if mode == "same":
            full = ssig.convolve2d(A, B, mode="full")
            r0, c0 = B.shape[0] // 2, B.shape[1] // 2
            exp = full[r0:r0 + A.shape[0], c0:c0 + A.shape[1]]
        else:
            exp = ssig.convolve2d(A, B, mode=mode)
        check(f"conv2-{mode}", f"y=conv2({fmt(A)},{fmt(B)},'{mode}')", exp)
for _ in range(80):
    n, m = int(rng.integers(2, 16)), int(rng.integers(1, 10))
    b = rand(n)
    a = rand(m)
    a[0] = abs(a[0]) + 0.5
    q, r = np.polydiv(b, a)
    # tolerance scaled to coefficient magnitude: with |a| ~ 1e2 the
    # exact remainder carries ~1e-7 absolute rounding (observed
    # 1.19e-07 = 2^-23 against mr's 0); that is not a defect.
    dtol = 1e-9 * max(1.0, np.max(np.abs(b)), np.max(np.abs(a)))
    check("deconv-q", f"y=deconv({fmt(b)},{fmt(a)})", q, tol=dtol)
    # MATLAB/Octave remainder: same length as b, right-aligned
    rfull = np.zeros(n)
    rfull[n - len(r):] = r
    check("deconv-r", f"[q,rr]=deconv({fmt(b)},{fmt(a)}); y=rr", rfull,
          tol=dtol)

# --- single class preservation (Octave 8.4.0 + MATLAB documented)
for expr in ("fft(single([1 2 3]))", "ifft(single([1 2 3]))",
             "fft2(single([1 2;3 4]))", "ifft2(single([1 2;3 4]))",
             "fftn(single([1 2;3 4]))", "ifftn(single([1 2;3 4]))",
             "conv(single([1 2]),[3 4])", "conv([1 2],single([3 4]))",
             "conv2(single([1 2]),[3 4])", "nextpow2(single(100))",
             "dct(single([1 2 3]))", "idct(single([1 2 3]))",
             "dct2(single([1 2;3 4]))", "idct2(single([1 2;3 4]))",
             "fftshift(single([1 2 3]))", "ifftshift(single([1 2 3]))"):
    check_class("single-class", expr, "single")

# --- empty shapes and documented errors
check("empty", "y=size(fft(zeros(0,3)))", [0, 3])
check("empty", "y=size(fft(zeros(3,0)))", [3, 0])
check("empty", "y=size(fft2(zeros(0,3)))", [0, 3])
check("empty", "y=size(fftn(zeros(0,3)))", [0, 3])
check("empty", "y=size(fft([1 2 3],0))", [1, 0])
check_err("errors", "y=fft([1 2 3],-1)")
check_err("errors", "y=fft([1 2 3],2.5)")
check_err("errors", "y=fft([1 2 3],[],0)")
check_err("errors", "y=fft('abc')")
check_err("errors", "y=fft2([1 2;3 4],0,2)")
check_err("errors", "y=conv([1 2],[3 4],'bogus')")
check_err("errors", "y=fftshift([1 2 3],0)")

tot_bad = sum(s[0] for s in stats.values())
tot = sum(s[1] for s in stats.values())
print(f"seed={SEED} runs={runs} cases={tot} mismatches={tot_bad}")
for sec in sorted(stats):
    bad, n = stats[sec]
    print(f"  {sec}: {bad}/{n}")
    if bad and sec in examples:
        print(f"    e.g. {examples[sec][:2000]}")
sys.exit(1 if tot_bad else 0)
