#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1293 differential fuzzer: polynomial/root family, deep pass (Lane 4).

Last dedicated polynomial pass was step 1218 (1,270 cases, 4 defect
classes).  Spot-checked this run: all four 1218 classes are closed
(polyval at Inf, polyeig single output, mpoles present with Octave
multiplicity semantics, compan of a constant) and are not recounted.
This pass re-fuzzes the family with an independent oracle (manual
Horner / long division / Fraction normal equations / constructed
roots, poles and residues; no numpy polynomial routines) and probes
documented surfaces 1218 left thin or that postdate it.

Documented MATLAB semantics read this run (MathWorks pages):
  polydiv: [q,r]=polydiv(b,a), b=conv(a,q)+r, since R2024a;
    length(a)>length(b) gives q=0, r=b; remainder padded to length(b).
  polyfit: S.rsquared since R2024a (coefficient of determination);
    Normalize=tf name-value since R2026b (true: center/scale by
    mean/std and return centerScale; false: centerScale=[0;1]);
    x/y data types single|double; mu=[mean(x);std(x)].
  conv: if u or v is single the output is single, otherwise inputs
    are converted to double and the output is double (integer and
    logical inputs included); 'same' is the central part, size of u;
    'valid' length max(len(u)-len(v)+1,0).
  polyder: p data types single|double.
Defect classes:
  D01 polydiv undefined (exist 0) although documented since R2024a.
  D02 polyfit S has no rsquared field (documented since R2024a).
  D03 polyfit Normalize name-value rejected (documented since R2026b).
  D04 conv of integer inputs stays integer and saturates/wraps
      (uint8 200*200 -> 64) instead of documented double 40000.
  D05 single class dropped to double by polyder/polyint/polyfit/
      deconv/convn (documented single support; conv/polyval/roots/
      poly/conv2 keep single and are green controls).
  D06 cplxpair of an empty input raises a raw reshape error instead
      of returning an empty result.
Oracle-uncertain (counted separately, NOT defects):
  O01 empty coefficient vectors (polyval/roots/polyder/polyint),
      polyfit degree >= number of points, conv with an empty operand
      under 'same'/'valid' values, deconv column-input orientation,
      polyval class when only p is single, single class of
      compan/cplxpair/residue/tf2zp/polyvalm/polyeig, deconv with a
      leading-zero divisor.
Not asserted: root/pole ordering (multisets compared), S.R entries,
warning text, display formatting.
"""
import random
from collections import Counter
from fractions import Fraction

import numpy as np

import mr

SEED = 12931293
rng = random.Random(SEED)
CASES = 0
ELEMENTS = 0
MISMATCHES = []
BY_CLS = Counter()


def record(cls, label, src, got, want):
    MISMATCHES.append((cls, label, src, str(got)[:100], str(want)[:100]))


def arr(v):
    d = getattr(v, "data", v)
    if isinstance(d, memoryview):
        d = np.asarray(d)
    return d


def run(src):
    return mr.run_source(src).env["y"]


def check(cls, label, src, want, sort_vals=False):
    global CASES, ELEMENTS
    CASES += 1
    BY_CLS[cls] += 1
    w = np.asarray(want, dtype=complex)
    ELEMENTS += int(w.size)
    try:
        g = np.asarray(arr(run(src)), dtype=complex)
    except Exception as e:
        record(cls, label, src, "ERR " + str(e)[:80], w)
        return
    if sort_vals:
        g = np.array(sorted(g.ravel(), key=lambda z: (round(z.real, 6),
                                                      round(z.imag, 6))))
        w = np.array(sorted(w.ravel(), key=lambda z: (round(z.real, 6),
                                                      round(z.imag, 6))))
        ok = g.shape == w.shape and bool(np.all((g == w) | np.isclose(g, w, rtol=1e-6, atol=5e-4)))
    else:
        ok = g.shape == w.shape and np.allclose(g, w, rtol=1e-8, atol=1e-8,
                                                equal_nan=True)
    if not ok:
        record(cls, label, src, g, w)


def check_str(cls, label, src, want):
    global CASES, ELEMENTS
    CASES += 1
    BY_CLS[cls] += 1
    ELEMENTS += 1
    try:
        g = arr(run(src))
        g = g if isinstance(g, str) else str(g)
    except Exception as e:
        record(cls, label, src, "ERR " + str(e)[:80], want)
        return
    if g.rstrip() != want:
        record(cls, label, src, g, want)


def vec(v, col=False):
    s = " ".join(repr(float(x)) if isinstance(x, float) else str(x)
                 for x in v)
    return "[" + (s.replace(" ", ";") if col else s) + "]"


def cvec(v):
    parts = []
    for z in v:
        z = complex(z)
        parts.append(f"({z.real:g}{z.imag:+g}i)")
    return "[" + ";".join(parts) + "]"


def polymul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def poly_from_roots(roots):
    p = [1.0 + 0j]
    for r in roots:
        p = polymul(p, [1.0 + 0j, -complex(r)])
    return p


def horner(p, x):
    y = 0
    for c in p:
        y = y * x + c
    return y


def long_div(b, a):
    """Documented polydiv/deconv: q, r padded to len(b); q=0,r=b if
    len(a)>len(b)."""
    b = [Fraction(x) for x in b]
    a = [Fraction(x) for x in a]
    if len(a) > len(b):
        return [Fraction(0)], b
    r = b[:]
    q = []
    for i in range(len(b) - len(a) + 1):
        coef = r[i] / a[0]
        q.append(coef)
        for j in range(len(a)):
            r[i + j] -= coef * a[j]
    return q, r


def ri(lo=-5, hi=5):
    return rng.randint(lo, hi)


def rpoly(n=None, lo=-5, hi=5):
    n = n or rng.randint(1, 5)
    p = [ri(lo, hi) for _ in range(n)]
    if p[0] == 0:
        p[0] = rng.choice([-3, -2, -1, 1, 2, 3])
    return p


# ---- S01 polyval / roots / poly (constructed) ----
for i in range(240):
    roots = [ri(-4, 4) for _ in range(rng.randint(1, 4))]
    if i % 3 == 0:
        a, b = ri(-3, 3), rng.choice([1, 2, 3])
        roots += [complex(a, b), complex(a, -b)]
    p = poly_from_roots(roots)
    pr = [z.real for z in p]
    check("S01", "roots", f"y=roots({vec(pr)});",
          [[complex(r)] for r in roots], sort_vals=True)
    check("S01", "poly", f"y=poly({cvec(roots)});", [pr])
    x = ri(-3, 3) / 2
    check("S01", "polyval", f"y=polyval({vec(pr)},{x});",
          [[horner(pr, x)]])
for i in range(120):
    p = rpoly()
    xs = [ri(-4, 4) / 2 for _ in range(4)]
    check("S01", "polyval-vec", f"y=polyval({vec(p)},{vec(xs)});",
          [[horner(p, x) for x in xs]])
# polyval at +-Inf done cleanly (1218 class, closed; green control)
for i in range(60):
    p = rpoly()
    sgn = rng.choice([1, -1])
    deg = len(p) - 1
    want = p[0] if deg == 0 else (float('inf') * (1 if p[0] * sgn ** deg > 0
                                                   else -1))
    check("S01", "polyval-inf2",
          f"y=polyval({vec(p)},{'inf' if sgn > 0 else '-inf'});", [[want]])

# ---- S02 conv / deconv, even-length 'same' centering ----
def conv_full(u, v):
    return polymul(u, v)


for i in range(300):
    u = [ri() for _ in range(rng.randint(1, 6))]
    v = [ri() for _ in range(rng.randint(1, 6))]
    full = conv_full(u, v)
    shape = rng.choice(["full", "same", "valid"])
    if shape == "full":
        want = full
    elif shape == "same":
        off = len(v) // 2
        want = full[off:off + len(u)]
    else:
        n = max(len(u) - len(v) + 1, 0)
        want = full[len(v) - 1:len(v) - 1 + n] if n else []
    src = f"y=conv({vec(u)},{vec(v)},'{shape}');"
    check("S02", "conv-" + shape, src, [want] if want else np.zeros((1, 0)))
for i in range(200):
    a = rpoly(rng.randint(1, 3), -3, 3)
    q0 = [ri(-3, 3) for _ in range(rng.randint(1, 3))]
    b = polymul(a, q0)
    # add a remainder of lower degree than a
    if len(a) > 1:
        for j in range(len(a) - 1):
            b[len(b) - 1 - j] += ri(-2, 2)
    q, r = long_div(b, a)
    check("S02", "deconv-q", f"[q,r]=deconv({vec(b)},{vec(a)}); y=q;",
          [[float(x) for x in q]])
    check("S02", "deconv-r", f"[q,r]=deconv({vec(b)},{vec(a)}); y=r;",
          [[float(x) for x in r]])

# ---- S03 polyder / polyint ----
def deriv(p):
    n = len(p) - 1
    if n == 0:
        return [0]
    return [p[i] * (n - i) for i in range(n)]


for i in range(220):
    p = rpoly()
    check("S03", "polyder", f"y=polyder({vec(p)});", [deriv(p)])
    k = ri(-3, 3)
    n = len(p) - 1
    want = [p[j] / (n - j + 1) for j in range(len(p))] + [k]
    check("S03", "polyint", f"y=polyint({vec(p)},{k});", [want])
    a, b = rpoly(rng.randint(1, 3)), rpoly(rng.randint(1, 3))
    check("S03", "polyder-prod", f"y=polyder({vec(a)},{vec(b)});",
          [deriv(polymul(a, b))])
    # quotient: (a'b - ab')/b^2, numerator padded as documented row
    num = polymul(deriv(a) if len(a) > 1 else [0], b)
    sub = polymul(a, deriv(b) if len(b) > 1 else [0])
    L = max(len(num), len(sub))
    num = [0] * (L - len(num)) + num
    sub = [0] * (L - len(sub)) + sub
    qn = [x - y for x, y in zip(num, sub)]
    while len(qn) > 1 and qn[0] == 0:
        qn = qn[1:]
    check("S03", "polyder-quot-q",
          f"[q,d]=polyder({vec(a)},{vec(b)}); y=q;", [qn])
    check("S03", "polyder-quot-d",
          f"[q,d]=polyder({vec(a)},{vec(b)}); y=d;", [polymul(b, b)])

# ---- S04 polyfit (Fraction normal equations) + mu + delta ----
def solve_frac(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit_oracle(xs, ys, deg):
    V = [[Fraction(x) ** (deg - j) for j in range(deg + 1)] for x in xs]
    A = [[sum(V[r][i] * V[r][j] for r in range(len(xs)))
          for j in range(deg + 1)] for i in range(deg + 1)]
    b = [sum(V[r][i] * Fraction(ys[r]) for r in range(len(xs)))
         for i in range(deg + 1)]
    return solve_frac(A, b), V, A


for i in range(160):
    deg = rng.randint(0, 3)
    xs = list(range(rng.randint(deg + 2, deg + 6)))
    rng.shuffle(xs)
    ys = [ri(-9, 9) for _ in xs]
    p, V, A = fit_oracle(xs, ys, deg)
    check("S04", "polyfit",
          f"y=polyfit({vec(xs)},{vec(ys)},{deg});",
          [[float(x) for x in p]])
    if i % 2 == 0:
        mean = sum(xs) / len(xs)
        var = sum((x - mean) ** 2 for x in xs) / (len(xs) - 1)
        # three-output form fits in centered/scaled coordinates
        z = [(x - mean) / var ** 0.5 for x in xs]
        # oracle in float via normal equations on z
        Vz = np.array([[zz ** (deg - j) for j in range(deg + 1)]
                       for zz in z])
        pz = np.linalg.solve(Vz.T @ Vz, Vz.T @ np.array(ys, float))
        check("S04", "polyfit-mu-p",
              f"[p,S,mu]=polyfit({vec(xs)},{vec(ys)},{deg}); y=p;",
              [pz])
        check("S04", "polyfit-mu",
              f"[p,S,mu]=polyfit({vec(xs)},{vec(ys)},{deg}); y=mu;",
              [[mean], [var ** 0.5]])
    if i % 4 == 0 and len(xs) > deg + 1:
        resid = [ys[r] - float(sum(p[j] * Fraction(xs[r]) ** (deg - j)
                                   for j in range(deg + 1)))
                 for r in range(len(xs))]
        normr = float(np.linalg.norm(resid))
        df = len(xs) - deg - 1
        check("S04", "polyfit-S",
              f"[p,S]=polyfit({vec(xs)},{vec(ys)},{deg});"
              f" y=[S.df S.normr];", [[df, normr]])
        x0 = ri(-2, 6)
        v = np.array([x0 ** (deg - j) for j in range(deg + 1)], float)
        Vf = np.array([[float(x) ** (deg - j) for j in range(deg + 1)]
                       for x in xs])
        h = v @ np.linalg.inv(Vf.T @ Vf) @ v
        delta = normr / np.sqrt(df) * np.sqrt(1 + h)
        yhat = float(sum(p[j] * Fraction(x0) ** (deg - j)
                         for j in range(deg + 1)))
        check("S04", "polyval-delta",
              f"[p,S]=polyfit({vec(xs)},{vec(ys)},{deg});"
              f" [yv,dy]=polyval(p,{x0},S); y=[yv dy];",
              [[yhat, delta]])

# ---- S05 residue / residuez / tf2zp / zp2tf / cplxpair / mpoles / compan ----
for i in range(140):
    poles = rng.sample([-4, -3, -2, -1, 1, 2, 3], rng.randint(1, 3))
    res = [ri(-4, 4) or 2 for _ in poles]
    k = [ri(-2, 2)] if i % 2 else []
    # build b/a = sum r_j/(s-p_j) + k
    a = [1.0]
    for p in poles:
        a = polymul(a, [1.0, -p])
    b = [0.0] * len(a)
    for r, p in zip(res, poles):
        term = [1.0]
        for q in poles:
            if q != p:
                term = polymul(term, [1.0, -q])
        term = [r * x for x in term]
        off = len(b) - len(term)
        for j, x in enumerate(term):
            b[off + j] += x
    if k:
        kb = [k[0] * x for x in a]
        b = [x + y for x, y in zip(b, kb)]
    else:
        b = b[1:] if len(b) > 1 and b[0] == 0 else b
        while len(b) > 1 and b[0] == 0:
            b = b[1:]
    check("S05", "residue-r",
          f"[r,p,kk]=residue({vec(b)},{vec(a)}); y=r;",
          [[complex(x)] for x in res], sort_vals=True)
    check("S05", "residue-p",
          f"[r,p,kk]=residue({vec(b)},{vec(a)}); y=p;",
          [[complex(x)] for x in poles], sort_vals=True)
    # shape (leading-zero padding) of the inverse form is not asserted;
    # the rational function value is.
    x0 = 0.7
    want_ratio = horner(b, x0) / horner(a, x0)
    check("S05", "residue-back-ratio",
          f"[bb,aa]=residue({cvec(res)},{cvec(poles)},{vec(k) if k else '[]'});"
          f" y=polyval(bb,{x0})/polyval(aa,{x0});", [[want_ratio]])
    check("S05", "residue-back-a-deg",
          f"[bb,aa]=residue({cvec(res)},{cvec(poles)},{vec(k) if k else '[]'});"
          f" y=polyval(aa,{x0});", [[horner(a, x0)]])
for i in range(80):
    pairs = [(ri(-3, 3), rng.choice([1, 2])) for _ in range(rng.randint(1, 3))]
    vals = []
    for a, b in pairs:
        vals += [complex(a, b), complex(a, -b)]
    shuffled = vals[:]
    rng.shuffle(shuffled)
    want = []
    for a, b in sorted(pairs, key=lambda t: (t[0], -abs(t[1]))):
        want += [[complex(a, -b)], [complex(a, b)]]
    check("S05", "cplxpair", f"y=cplxpair({cvec(shuffled)});", want)
    reals = [ri(-5, 5) for _ in range(4)]
    check("S05", "cplxpair-real", f"y=cplxpair({vec(reals, col=True)});",
          [[x] for x in sorted(reals)])
for i in range(60):
    groups = rng.sample([1, 2, 3, 4, 5], rng.randint(1, 3))
    poles = []
    for g in groups:
        poles += [g] * rng.randint(1, 3)
    shuffled = poles[:]
    rng.shuffle(shuffled)
    want_m = []
    for g in sorted(groups, reverse=True):
        want_m += list(range(1, poles.count(g) + 1))
    check("S05", "mpoles", f"y=mpoles({vec(shuffled)});",
          [[x] for x in want_m])
    p = rpoly(rng.randint(2, 4), -4, 4)
    n = len(p) - 1
    C = [[0.0] * n for _ in range(n)]
    for j in range(n):
        C[0][j] = -p[j + 1] / p[0]
    for r in range(1, n):
        C[r][r - 1] = 1.0
    check("S05", "compan", f"y=compan({vec(p)});", C)
for i in range(60):
    zeros = [ri(-3, 3) for _ in range(rng.randint(0, 2))]
    poles = [ri(-3, 3) for _ in range(rng.randint(1, 3))]
    gain = rng.choice([-2, 1, 2, 3])
    b = [gain * x for x in poly_from_roots(zeros)] if zeros else [float(gain)]
    a = poly_from_roots(poles)
    br = [z.real for z in b] if zeros else b
    ar = [z.real for z in a]
    check("S05", "tf2zp-z", f"[z,p,k]=tf2zp({vec(br)},{vec(ar)}); y=z;",
          [[complex(x)] for x in zeros], sort_vals=True)
    check("S05", "tf2zp-k", f"[z,p,k]=tf2zp({vec(br)},{vec(ar)}); y=k;",
          [[gain]])
    x0 = 0.7
    check("S05", "zp2tf-ratio",
          f"[bb,aa]=zp2tf({cvec(zeros) if zeros else '[]'},"
          f"{cvec(poles)},{gain}); y=polyval(bb,{x0})/polyval(aa,{x0});",
          [[horner(br, x0) / horner(ar, x0)]])
    check("S05", "zp2tf-a-val",
          f"[bb,aa]=zp2tf({cvec(zeros) if zeros else '[]'},"
          f"{cvec(poles)},{gain}); y=polyval(aa,{x0});",
          [[horner(ar, x0)]])

# ---- S06 polyvalm / polyeig / conv2 / convn ----
for i in range(100):
    n = rng.randint(1, 3)
    A = [[ri(-2, 2) for _ in range(n)] for _ in range(n)]
    p = rpoly(rng.randint(1, 4), -3, 3)
    Af = np.array(A, float)
    want = np.zeros((n, n))
    deg = len(p) - 1
    for j, c in enumerate(p):
        want += c * np.linalg.matrix_power(Af, deg - j)
    srcA = "[" + ";".join(" ".join(str(x) for x in row) for row in A) + "]"
    check("S06", "polyvalm", f"y=polyvalm({vec(p)},{srcA});", want)
    d0 = [rng.choice([-2, -1, 1, 2]) for _ in range(n)]
    d1 = [ri(-4, 4) for _ in range(n)]
    if all(x == 0 for x in d1):
        d1[0] = 1
    A0 = "[" + ";".join(" ".join(str(d0[r]) if r == c else "0"
                                 for c in range(n)) for r in range(n)) + "]"
    A1 = "[" + ";".join(" ".join(str(d1[r]) if r == c else "0"
                                 for c in range(n)) for r in range(n)) + "]"
    check("S06", "polyeig", f"y=polyeig({A0},{A1});",
          [[-d0[r] / d1[r]] if d1[r] else [float('inf')]
           for r in range(n)], sort_vals=True)
for i in range(120):
    ma, na = rng.randint(1, 4), rng.randint(1, 4)
    mb, nb = rng.randint(1, 4), rng.randint(1, 4)
    A = [[ri(-3, 3) for _ in range(na)] for _ in range(ma)]
    B = [[ri(-3, 3) for _ in range(nb)] for _ in range(mb)]
    full = np.zeros((ma + mb - 1, na + nb - 1))
    for r in range(ma):
        for c in range(na):
            for s in range(mb):
                for t in range(nb):
                    full[r + s, c + t] += A[r][c] * B[s][t]
    shape = rng.choice(["full", "same", "valid"])
    if shape == "full":
        want = full
    elif shape == "same":
        want = full[mb // 2:mb // 2 + ma, nb // 2:nb // 2 + na]
    else:
        vr, vc = max(ma - mb + 1, 0), max(na - nb + 1, 0)
        want = full[mb - 1:mb - 1 + vr, nb - 1:nb - 1 + vc]
    srcA = "[" + ";".join(" ".join(str(x) for x in row) for row in A) + "]"
    srcB = "[" + ";".join(" ".join(str(x) for x in row) for row in B) + "]"
    check("S06", "conv2-" + shape,
          f"y=conv2({srcA},{srcB},'{shape}');", want)
    u = [ri(-3, 3) for _ in range(rng.randint(1, 5))]
    v = [ri(-3, 3) for _ in range(rng.randint(1, 5))]
    f = conv_full(u, v)
    off = len(v) // 2
    check("S06", "convn-same", f"y=convn({vec(u)},{vec(v)},'same');",
          [f[off:off + len(u)]])

# green class controls (single kept)
for expr in ["polyval([1 2],single(3))", "roots(single([1 -3 2]))",
             "poly(single([1;2]))", "conv(single([1 2]),[1 1])",
             "conv2(single([1 2]),[1 1])"]:
    check_str("S06", "class-single-green", f"y=class({expr});", "single")

# ---- D01 polydiv missing ----
for i in range(120):
    b = rpoly(rng.randint(1, 5), -6, 6)
    a = rpoly(rng.randint(1, 4), -3, 3)
    q, r = long_div(b, a)
    check("D01", "polydiv-q", f"[q,r]=polydiv({vec(b)},{vec(a)}); y=q;",
          [[float(x) for x in q]])
    check("D01", "polydiv-r", f"[q,r]=polydiv({vec(b)},{vec(a)}); y=r;",
          [[float(x) for x in r]])

# ---- D02 S.rsquared missing ----
for i in range(80):
    deg = rng.randint(0, 3)
    xs = list(range(deg + 3, deg + 8))
    ys = [ri(-9, 9) for _ in xs]
    p, V, A = fit_oracle(xs, ys, deg)
    resid = [ys[r] - float(sum(p[j] * Fraction(xs[r]) ** (deg - j)
                               for j in range(deg + 1)))
             for r in range(len(xs))]
    mean = sum(ys) / len(ys)
    sst = sum((y - mean) ** 2 for y in ys)
    r2 = 1 - sum(x * x for x in resid) / sst if sst else float('nan')
    check("D02", "rsquared",
          f"[p,S]=polyfit({vec(xs)},{vec(ys)},{deg}); y=S.rsquared;",
          [[r2]])

# ---- D03 polyfit Normalize rejected ----
for i in range(60):
    deg = rng.randint(0, 2)
    xs = list(range(deg + 3, deg + 7))
    ys = [ri(-9, 9) for _ in xs]
    tf = rng.choice(["true", "false"])
    if tf == "true":
        mean = sum(xs) / len(xs)
        var = sum((x - mean) ** 2 for x in xs) / (len(xs) - 1)
        z = [(x - mean) / var ** 0.5 for x in xs]
        Vz = np.array([[zz ** (deg - j) for j in range(deg + 1)]
                       for zz in z])
        want = np.linalg.solve(Vz.T @ Vz, Vz.T @ np.array(ys, float))
        mu_want = [[mean], [var ** 0.5]]
    else:
        p, V, A = fit_oracle(xs, ys, deg)
        want = np.array([float(x) for x in p])
        mu_want = [[0.0], [1.0]]
    check("D03", "normalize-p",
          f"[p,S,mu]=polyfit({vec(xs)},{vec(ys)},{deg},Normalize={tf}); y=p;",
          [want])
    check("D03", "normalize-mu",
          f"[p,S,mu]=polyfit({vec(xs)},{vec(ys)},{deg},Normalize={tf}); y=mu;",
          mu_want)

# ---- D04 conv integer inputs must convert to double ----
for i in range(120):
    cls = rng.choice(["int8", "uint8", "int16", "uint16", "int32"])
    lim = {"int8": 100, "uint8": 200, "int16": 30000,
           "uint16": 60000, "int32": 2000000000}[cls]
    u = [rng.randint(0 if cls.startswith("u") else -lim, lim)
         for _ in range(rng.randint(1, 3))]
    v = [rng.randint(0 if cls.startswith("u") else -lim, lim)
         for _ in range(rng.randint(1, 3))]
    check("D04", "conv-int-value",
          f"y=conv({cls}({vec(u)}),{cls}({vec(v)}));",
          [[float(x) for x in conv_full(u, v)]])
    check_str("D04", "conv-int-class",
              f"y=class(conv({cls}({vec(u)}),{cls}({vec(v)})));", "double")

# ---- D05 single dropped ----
single_exprs = [
    "polyder(single([1 2 3]))", "polyint(single([1 2]))",
    "polyfit(single([0 1 2]),single([1 3 7]),2)",
    "polyfit([0 1 2],single([1 3 7]),2)",
    "deconv(single([1 2 3]),single([1 1]))",
    "convn(single([1 2]),[1 1])", "convn([1 2],single([1 1]))",
]
for i in range(70):
    e = single_exprs[i % len(single_exprs)]
    check_str("D05", "single-dropped", f"y=class({e});", "single")

# ---- D06 cplxpair empty ----
for i in range(30):
    src = rng.choice(["y=isempty(cplxpair([]));",
                      "y=isempty(cplxpair(zeros(0,1)));",
                      "y=isempty(cplxpair(zeros(1,0)));"])
    check("D06", "cplxpair-empty", src, [[1]])

# ---- O01 oracle-uncertain ----
uncertain = [
    ("y=polyval([],3);", [[0]]), ("y=roots([]);", np.zeros((0, 1))),
    ("y=polyder([]);", np.zeros((1, 0))), ("y=polyint([]);", [[0]]),
    ("y=polyfit([0 1],[1 3],2);", [[0, 2, 1]]),
    ("y=conv([1 2],[],'same');", [[1, 2]]),
    ("y=conv([1 2],[],'valid');", [[1, 2]]),
    ("y=deconv([1;2;3],[1;1]);", [[1], [1]]),
]
for i in range(40):
    src, want = uncertain[i % len(uncertain)]
    check("O01", "uncertain", src, want)
for expr in ["polyval(single([1 2]),3)", "compan(single([1 2 3]))",
             "cplxpair(single([1+1i;1-1i]))",
             "residue(single([1]),single([1 1]))",
             "polyvalm(single([1 2]),single([1 0;0 1]))",
             "polyeig(single([1]),single([-1]))"]:
    for _ in range(4):
        check_str("O01", "uncertain-class", f"y=class({expr});", "single")

if __name__ == "__main__":
    by = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)}")
    for cls in sorted(BY_CLS):
        print(f"{cls}: cases={BY_CLS[cls]} mismatches={by.get(cls, 0)}")
    seen = Counter()
    for cls, label, src, got, want in MISMATCHES:
        if seen[(cls, label)] < 2:
            print(f"  {cls}/{label}: {src} got={got} want={want}")
            seen[(cls, label)] += 1
