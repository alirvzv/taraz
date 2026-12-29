#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1051 differential fuzzer: rounding / remainder family (Lane 2).

Family: round / floor / ceil / fix / mod / rem / sign / gcd / lcm.
Not previously fuzzed as a family (recent lanes: sort+NaN 1002,
cumulative 1007, set ops 1011, strings 1016, polynomial 1021,
logical/bitwise 1026, indexing/find 1031, descriptive statistics
1036, min/max 1041, array manipulation 1046; no notes/fuzz title
covers rounding/remainder).

Oracle: documented MATLAB semantics (MathWorks reference pages)
computed independently in Python:
  - round: nearest integer, ties away from zero; complex rounds
    real and imaginary parts separately; NaN/Inf preserved.
    round(X,N): N digits right of the decimal point (N negative
    rounds left of it), ties away from zero; N must be an integer.
    round(X,N,type): type 'decimals' (default) or 'significant'
    (N significant digits from the leftmost digit, N positive).
    round(...,TieBreaker=direction), direction one of 'fromzero'
    (default), 'tozero', 'even', 'odd', 'plusinf', 'minusinf',
    breaks exact ties as named (MathWorks round page, R2022a+).
  - floor toward -Inf, ceil toward +Inf, fix toward zero, each
    componentwise for complex; NaN/Inf preserved.
  - mod(X,Y) = X - Y.*floor(X./Y): sign of the divisor or zero;
    mod(X,0) = X; mod(Inf,Y) = NaN; mod(X,Inf) = X for X >= 0
    (negative X with infinite divisor deliberately not asserted).
  - rem(X,Y) = X - Y.*fix(X./Y): sign of the dividend or zero;
    rem(X,0) = NaN; rem(Inf,Y) = NaN; rem(X,Inf) = X.
  - mod/rem do not accept complex inputs (documented restriction).
  - Implicit expansion (R2016b+) applies to mod/rem/gcd/lcm binary
    operands; incompatible sizes error.
  - sign: -1/0/1 for real (sign(NaN) = NaN); for complex nonzero z,
    sign(z) = z/abs(z); sign(0) = 0.
  - gcd/lcm: nonnegative integer results; gcd(0,0) = 0,
    gcd(0,n) = abs(n), lcm(0,n) = 0; noninteger inputs error;
    [G,C,D] = gcd(A,B) satisfies A.*C + B.*D = G.
Deliberately not asserted: array N in round(X,N) (documented as
scalar integer), logical/char class behaviour, sign of zero
results, values beyond 2^53, mod(negative, Inf).
Limitation, stated plainly: Octave is not available to this lane,
so there is no Octave oracle; the reference is the documented
MATLAB semantics above plus independent Python computation.
Seed fixed.  Exit code 1 if any mismatch.
"""
import math
import sys
from decimal import Decimal, ROUND_HALF_UP, localcontext

import numpy as np

import mr

rng = np.random.default_rng(10511051)
cases = 0
mismatch = {}
examples = {}


def fmt(x):
    if np.isnan(x):
        return "NaN"
    if np.isinf(x):
        return "Inf" if x > 0 else "-Inf"
    return f"{float(x):.17g}"


def lit(A):
    """MATLAB literal for a real or complex 2-D array (or scalar)."""
    A = np.asarray(A)
    if A.ndim == 0:
        A = A.reshape(1, 1)
    if A.size == 0:
        return f"zeros({A.shape[0]},{A.shape[1]})"
    if np.iscomplexobj(A):
        rows = []
        for row in A:
            cells = []
            for v in row:
                cells.append(f"({fmt(v.real)}+{fmt(v.imag)}i)" if v.imag >= 0
                             else f"({fmt(v.real)}-{fmt(-v.imag)}i)")
            rows.append(" ".join(cells))
        return "[" + ";".join(rows) + "]"
    body = ";".join(" ".join(fmt(v) for v in row) for row in A)
    return f"[{body}]"


def record(key, src, detail):
    mismatch[key] = mismatch.get(key, 0) + 1
    examples.setdefault(key, []).append((src, detail))


def check(key, src, expected, tol=0.0):
    """Run src (assigns y), compare against expected array/scalar."""
    global cases
    cases += 1
    exp = np.asarray(expected, dtype=complex if np.iscomplexobj(expected)
                     else float)
    if exp.ndim == 0:
        exp = exp.reshape(1, 1)
    try:
        got = np.asarray(mr.run_source(src).env["y"])
    except Exception as e:  # noqa: BLE001 - catalogue, not crash
        record(key + ":unexpected-error", src, f"{type(e).__name__}: {e}")
        return
    if got.shape != exp.shape:
        record(key + ":shape", src, f"got {got.shape} want {exp.shape}")
        return
    g = got.astype(complex)
    e = exp.astype(complex)
    ok = (np.isnan(g.real) == np.isnan(e.real)) & \
         (np.isnan(g.imag) == np.isnan(e.imag))
    fin = np.isfinite(e.real) & np.isfinite(e.imag)
    if tol == 0.0:
        ok &= ~fin | (g == e)
    else:
        ok &= ~fin | (np.abs(g - e) <= tol * np.maximum(1.0, np.abs(e)))
    ok &= fin | np.isnan(e.real) | (g.real == e.real)
    ok &= fin | np.isnan(e.imag) | (g.imag == e.imag)
    if not bool(np.all(ok)):
        record(key + ":value", src,
               f"got {got.tolist()} want {exp.tolist()}")


def check_error(key, src):
    global cases
    cases += 1
    try:
        got = mr.run_source(src).env["y"]
    except Exception:  # noqa: BLE001 - any error is the documented result
        return
    record(key + ":no-error", src, f"returned {np.asarray(got).tolist()}")


# --- independent oracle -------------------------------------------------
def o_round(x):
    if math.isnan(x) or math.isinf(x):
        return x
    return math.copysign(math.floor(abs(x) + 0.5), x) if x != 0 else 0.0


def o_round_n(x, n):
    if math.isnan(x) or math.isinf(x):
        return x
    q = Decimal(1).scaleb(-n)
    with localcontext() as ctx:
        ctx.prec = 300
        return float(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


def o_floor(x):
    return x if math.isnan(x) or math.isinf(x) else float(math.floor(x))


def o_ceil(x):
    return x if math.isnan(x) or math.isinf(x) else float(math.ceil(x))


def o_fix(x):
    return x if math.isnan(x) or math.isinf(x) else float(math.trunc(x))


def o_mod(x, y):
    if math.isnan(x) or math.isnan(y) or math.isinf(x):
        return math.nan
    if y == 0:
        return x
    if math.isinf(y):
        return x  # only asserted for x >= 0
    return x - y * math.floor(x / y)


def o_rem(x, y):
    if math.isnan(x) or math.isnan(y) or math.isinf(x) or y == 0:
        return math.nan
    if math.isinf(y):
        return x
    return x - y * math.trunc(x / y)


def o_sign_real(x):
    if math.isnan(x):
        return math.nan
    return float(int(x > 0) - int(x < 0))


def vec(fn, A):
    A = np.asarray(A, dtype=float)
    return np.array([fn(v) for v in A.ravel()]).reshape(A.shape)


def cvec(fn, A):
    A = np.asarray(A, dtype=complex)
    return np.array([complex(fn(v.real), fn(v.imag))
                     for v in A.ravel()]).reshape(A.shape)


def rand_shape():
    return [(1, 1), (1, 5), (4, 1), (3, 4), (2, 2)][rng.integers(0, 5)]


def rand_vals(shape, kind):
    n = int(np.prod(shape))
    if kind == "quarters":      # exact binary fractions, incl. ties
        v = rng.integers(-40, 41, n) / 4.0
    elif kind == "halves":
        v = rng.integers(-20, 21, n) + rng.choice([0.0, 0.5], n)
        v = v * rng.choice([-1.0, 1.0], n)
    elif kind == "decimal":     # <= 4 decimal places
        v = np.round(rng.uniform(-100, 100, n), 4)
    else:                       # integers
        v = rng.integers(-50, 51, n).astype(float)
    return v.reshape(shape)


SPECIALS = [math.nan, math.inf, -math.inf, 0.0, -0.5, 0.5, 2.5, -2.5]

# --- unary real: round/floor/ceil/fix/sign ------------------------------
UNARY = [("round", o_round), ("floor", o_floor), ("ceil", o_ceil),
         ("fix", o_fix), ("sign", o_sign_real)]
for name, fn in UNARY:
    for _ in range(90):
        A = rand_vals(rand_shape(), rng.choice(
            ["quarters", "halves", "decimal", "int"]))
        check(name, f"y={name}({lit(A)})", vec(fn, A))
    for s in SPECIALS:
        check(name, f"y={name}({fmt(s)})", fn(s))
    A = np.array([[math.nan, math.inf], [-math.inf, 1.5]])
    check(name, f"y={name}({lit(A)})", vec(fn, A))
    for shape in [(0, 0), (0, 3), (3, 0)]:
        check(name, f"y={name}(zeros({shape[0]},{shape[1]}))",
              np.zeros(shape))

# --- unary complex -------------------------------------------------------
for name, fn in UNARY[:4]:
    for _ in range(50):
        shape = rand_shape()
        A = (rand_vals(shape, "quarters")
             + 1j * rand_vals(shape, "quarters"))
        check(name + "-complex", f"y={name}({lit(A)})", cvec(fn, A))
for _ in range(60):
    shape = rand_shape()
    A = rand_vals(shape, "quarters") + 1j * rand_vals(shape, "quarters")
    exp = np.where(A == 0, 0j, A / np.abs(A))
    check("sign-complex", f"y=sign({lit(A)})", exp, tol=1e-12)
check("sign-complex", "y=sign(0+0i)", 0.0)

# --- round(X,N) ----------------------------------------------------------
for _ in range(260):
    shape = rand_shape()
    A = rand_vals(shape, "decimal")
    n = int(rng.integers(-3, 4))
    exp = np.array([o_round_n(v, n) for v in A.ravel()]).reshape(shape)
    check("round-n", f"y=round({lit(A)},{n})", exp, tol=1e-9)
for x, n in [(2.675, 2), (1.005, 2), (1234.5, -1), (1250.0, -2),
             (-1250.0, -2), (0.125, 2), (-0.125, 2), (999.5, 0)]:
    check("round-n", f"y=round({fmt(x)},{n})", o_round_n(x, n), tol=1e-9)
for n in [50, -50]:
    check("round-n", f"y=round(1.5,{n})", o_round_n(1.5, n), tol=1e-9)
check_error("round-n-noninteger", "y=round([1.5 2.5],1.5)")
check_error("round-n-noninteger", "y=round(1.5,NaN)")

# --- round(X,N,type) and TieBreaker --------------------------------------
def o_round_sig(x, n):
    if x == 0 or math.isnan(x) or math.isinf(x):
        return x
    d = Decimal(repr(x))
    q = Decimal(1).scaleb(d.adjusted() - n + 1)
    with localcontext() as ctx:
        ctx.prec = 300
        return float(d.quantize(q, rounding=ROUND_HALF_UP))


for _ in range(160):
    shape = rand_shape()
    A = rand_vals(shape, "decimal") * float(rng.choice([0.001, 1, 1000]))
    n = int(rng.integers(1, 5))
    exp = np.array([o_round_sig(v, n) for v in A.ravel()]).reshape(shape)
    check("round-significant",
          f"y=round({lit(A)},{n},'significant')", exp, tol=1e-9)
    check("round-decimals-type",
          f"y=round({lit(A)},{n},'decimals')",
          np.array([o_round_n(v, n) for v in A.ravel()]).reshape(shape),
          tol=1e-9)
check("round-significant", "y=round([1253 1.345 120.44],2,'significant')",
      [[1300.0, 1.3, 120.0]], tol=1e-9)
check("round-significant", "y=round(0,2,'significant')", 0.0)
check_error("round-significant-n", "y=round(1.5,0,'significant')")
check_error("round-significant-n", "y=round(1.5,-2,'significant')")
check_error("round-type-invalid", "y=round(1.5,1,'bogus')")


def o_round_tie(x, n, direction):
    """Round x to N decimals breaking exact ties per direction."""
    if math.isnan(x) or math.isinf(x):
        return x
    scaled = Decimal(repr(x)).scaleb(n)
    lo = math.floor(scaled)
    frac = scaled - lo
    if frac < Decimal("0.5"):
        r = lo
    elif frac > Decimal("0.5"):
        r = lo + 1
    elif direction == "fromzero":
        r = lo + 1 if scaled >= 0 else lo
    elif direction == "tozero":
        r = lo if scaled >= 0 else lo + 1
    elif direction == "even":
        r = lo if lo % 2 == 0 else lo + 1
    elif direction == "odd":
        r = lo if lo % 2 != 0 else lo + 1
    elif direction == "plusinf":
        r = lo + 1
    else:  # minusinf
        r = lo
    return float(Decimal(r).scaleb(-n))


for direction in ["fromzero", "tozero", "even", "odd", "plusinf",
                  "minusinf"]:
    for _ in range(30):
        shape = rand_shape()
        A = rand_vals(shape, "halves")
        exp = np.array([o_round_tie(v, 0, direction)
                        for v in A.ravel()]).reshape(shape)
        check("round-tiebreaker",
              f"y=round({lit(A)},TieBreaker=\"{direction}\")", exp)
    for _ in range(15):
        A = np.round(rng.integers(-40, 41, (1, 5)) / 20.0, 10)  # x.x5 ties
        exp = np.array([o_round_tie(v, 1, direction)
                        for v in A.ravel()]).reshape(A.shape)
        check("round-tiebreaker",
              f"y=round({lit(A)},1,TieBreaker=\"{direction}\")",
              exp, tol=1e-9)

# --- mod / rem -----------------------------------------------------------
for name, fn in [("mod", o_mod), ("rem", o_rem)]:
    for _ in range(220):
        shape = rand_shape()
        A = rand_vals(shape, "quarters")
        B = rand_vals(shape, "quarters")
        exp = np.array([fn(a, b) for a, b in zip(A.ravel(), B.ravel())]
                       ).reshape(shape)
        check(name, f"y={name}({lit(A)},{lit(B)})", exp, tol=1e-12)
    for _ in range(80):  # scalar expansion both ways
        A = rand_vals(rand_shape(), "quarters")
        b = float(rng.integers(-8, 9) / 2.0)
        check(name, f"y={name}({lit(A)},{fmt(b)})",
              vec(lambda a: fn(a, b), A), tol=1e-12)
        B = rand_vals(rand_shape(), "quarters")
        a = float(rng.integers(-8, 9) / 2.0)
        check(name, f"y={name}({fmt(a)},{lit(B)})",
              vec(lambda bb: fn(a, bb), B), tol=1e-12)
    for _ in range(60):  # implicit expansion row/col and matrix/vector
        col = rand_vals((3, 1), "quarters")
        row = rand_vals((1, 4), "quarters")
        exp = np.array([[fn(a, b) for b in row.ravel()]
                        for a in col.ravel()])
        check(name + "-expand", f"y={name}({lit(col)},{lit(row)})",
              exp, tol=1e-12)
        M = rand_vals((3, 4), "quarters")
        exp = np.array([[fn(a, b) for a, b in zip(mrow, row.ravel())]
                        for mrow in M])
        check(name + "-expand", f"y={name}({lit(M)},{lit(row)})",
              exp, tol=1e-12)
    for a, b in [(5.0, 0.0), (-5.0, 0.0), (0.0, 3.0), (math.inf, 3.0),
                 (-math.inf, 3.0), (math.nan, 3.0), (3.0, math.nan)]:
        check(name, f"y={name}({fmt(a)},{fmt(b)})", fn(a, b))
    check(name, f"y={name}(3,Inf)", fn(3.0, math.inf))
    if name == "rem":
        check(name, "y=rem(-3,Inf)", -3.0)
    check_error(name + "-complex", f"y={name}(3+4i,2)")
    check_error(name + "-complex", f"y={name}(3,2+1i)")
    check_error(name + "-size", f"y={name}([1 2],[1 2 3])")
    check_error(name + "-size", f"y={name}([1 2;3 4],[1 2 3])")

# --- gcd / lcm -----------------------------------------------------------
for name in ["gcd", "lcm"]:
    for _ in range(160):
        shape = rand_shape()
        A = rng.integers(-60, 61, shape).astype(float)
        B = rng.integers(-60, 61, shape).astype(float)
        if name == "gcd":
            exp = np.array([math.gcd(int(a), int(b))
                            for a, b in zip(A.ravel(), B.ravel())]
                           ).reshape(shape)
        else:
            exp = np.array([math.lcm(int(a), int(b))
                            for a, b in zip(A.ravel(), B.ravel())]
                           ).reshape(shape)
        check(name, f"y={name}({lit(A)},{lit(B)})", exp)
    for a, b in [(0, 0), (0, 5), (5, 0), (0, -5), (-12, -18), (7, 13)]:
        exp = math.gcd(a, b) if name == "gcd" else math.lcm(a, b)
        check(name, f"y={name}({a},{b})", float(exp))
    for _ in range(40):  # scalar expansion
        A = rng.integers(-30, 31, (2, 3)).astype(float)
        b = int(rng.integers(-12, 13))
        f = math.gcd if name == "gcd" else math.lcm
        exp = np.array([f(int(a), b) for a in A.ravel()]).reshape(2, 3)
        check(name, f"y={name}({lit(A)},{b})", exp)
    check_error(name + "-noninteger", f"y={name}(2.5,5)")
    check_error(name + "-noninteger", f"y={name}(5,1.5)")
    check_error(name + "-complex", f"y={name}(3+4i,2)")

# [G,C,D] = gcd(A,B): identity A*C + B*D = G, G = gcd (C,D not unique)
for _ in range(80):
    a, b = int(rng.integers(-200, 201)), int(rng.integers(-200, 201))
    cases += 1
    src = f"[g,c,d]=gcd({a},{b}); y=[g c d]"
    try:
        g, c, d = np.asarray(mr.run_source(src).env["y"],
                             dtype=float).ravel()
    except Exception as e:  # noqa: BLE001
        record("gcd-bezout:unexpected-error", src, str(e))
        continue
    if g != math.gcd(a, b) or a * c + b * d != g:
        record("gcd-bezout:value", src,
               f"g={g} c={c} d={d} want g={math.gcd(a, b)}")

total_mismatch = sum(mismatch.values())
print(f"cases={cases} mismatches={total_mismatch}")
for key in sorted(mismatch):
    print(f"  {key}: {mismatch[key]}")
    for src, detail in examples[key][:3]:
        print(f"    {src}  -- {detail}")
sys.exit(1 if total_mismatch else 0)
