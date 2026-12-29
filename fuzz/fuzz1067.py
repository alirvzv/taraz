#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1067 differential fuzzer: elementary math, second pass (Lane 2).

Family choice: set ops (1011), strings (1016), logical/bitwise
(1026), datetime (1057), rounding (1051) and interpolation (1062)
are recent; elementary math was last fuzzed at step 390 and all
five of its defects (round 3-arg, 'single' constants, raw leaks,
tand(270) sign, eps(0)) probe-verified closed before this run.
This pass targets angles step 390 did not cover: single-class
preservation (unary, binary mixed single/double, real/imag/sign/
complex/pow2, and single-real inputs whose result turns complex),
signed-zero branch cuts, overflow/underflow extremes, exact
degree-multiples table, broadcasting and empty shapes, coordinate
transforms and unwrap dim/tol, plus broad value re-verification.

Oracle: Octave/MATLAB are NOT on this machine.  Reference is
documented MATLAB semantics computed independently in Python/NumPy:
  - trig/hyperbolic/inverse/exp/log/sqrt principal branches as in
    NumPy complex arithmetic (same branch cuts); degree variants
    are radian variants of deg*pi/180, exact (0, +-1, +-Inf) at
    multiples of 90 degrees for sind/cosd/tand/cotd.
  - atan2(+-0,-1) = +-pi, atan2(+-0,1) = +-0; angle/log/sqrt of
    complex(-a,-0) take the negative side of the cut.
  - hypot/abs(complex) do not overflow at 1e308 scale; exp(1000)
    = Inf, exp(-1000) = 0, log(0) = -Inf, sinh/cosh(1000) = Inf,
    atanh(+-1) = +-Inf, asinh(1e308) finite.
  - Class rules (documented): elementary functions preserve
    single; real/imag/abs/angle/conj/sign preserve single;
    atan2/hypot return single if either input is single;
    complex(a,b) is single if either input is single; pow2(f,e)
    preserves single f; a single real input whose result is
    complex (asin(2), log(-1), sqrt(-4), acosh(0.5)) stays single.
    Integer/logical inputs to elementary functions give double.
  - cart2pol/pol2cart/cart2sph/sph2cart by their defining
    formulas; unwrap jumps corrected by multiples of 2*pi beyond
    tol (default pi), along dim (default first nonsingleton).
  - Broadcasting: scalar with array and row with column in the
    binary functions; empty shapes preserved by unary functions.
Not asserted (documentation uncertain offline): sign of integer
input class, secd/cscd sign at singular multiples, 1^Inf and
NaN^0 power conventions, sparse preservation beyond sin/cos/exp
probe, single+double arithmetic class (outside this family).
Seed fixed.  Exit code 1 if any mismatch.
"""
import sys

import numpy as np

import mr

SEED = 10671067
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


def check(sec, src, expected, tol=1e-12):
    global runs
    runs += 1
    exp = np.asarray(expected, dtype=complex)
    st = stats.setdefault(sec, [0, 0])
    st[1] += exp.size
    try:
        got = mr.run_source(src).env["y"]
    except Exception as e:
        st[0] += exp.size
        examples.setdefault(sec, f"{src} -> {type(e).__name__}: {e}")
        return
    got = np.asarray(got, dtype=complex)
    if got.shape != exp.shape:
        st[0] += exp.size
        examples.setdefault(sec, f"{src} -> shape {got.shape}, want {exp.shape}")
        return
    bad = ~((got == exp) | (np.isnan(got) & np.isnan(exp)) |
            np.isclose(got, exp, rtol=tol, atol=tol, equal_nan=False))
    nbad = int(bad.sum())
    if nbad:
        st[0] += nbad
        i = np.argwhere(bad)[0]
        examples.setdefault(
            sec, f"{src} -> got {got[tuple(i)]}, want {exp[tuple(i)]}")


def check_class(sec, expr, want, n=1):
    global runs
    runs += 1
    st = stats.setdefault(sec, [0, 0])
    st[1] += n
    try:
        got = mr.run_source(f"y=class({expr})").env["y"]
    except Exception as e:
        st[0] += n
        examples.setdefault(sec, f"class({expr}) -> {type(e).__name__}: {e}")
        return
    if got != want:
        st[0] += n
        examples.setdefault(sec, f"class({expr}) -> {got!r}, want {want!r}")


def check_err(sec, src):
    global runs
    runs += 1
    st = stats.setdefault(sec, [0, 0])
    st[1] += 1
    try:
        mr.run_source(src)
        st[0] += 1
        examples.setdefault(sec, f"{src} -> no error")
    except mr.EvalError:
        pass
    except Exception as e:
        st[0] += 1
        examples.setdefault(sec, f"{src} -> raw leak {type(e).__name__}: {e}")


def recip(z):
    """1/z with MATLAB real-input convention: real z gives +0 imag
    reciprocal, so asec(-0.5) = acos(-2) = pi - i*acosh(2)."""
    z = np.asarray(z)
    if np.iscomplexobj(z) and np.any(z.imag != 0):
        return 1/z
    return (1/z.real).astype(complex)


# ---- broad values: real and complex, radian family ----
UNARY = {
    "sin": np.sin, "cos": np.cos, "tan": np.tan, "sec": lambda z: 1/np.cos(z),
    "csc": lambda z: 1/np.sin(z), "cot": lambda z: 1/np.tan(z),
    "asin": np.arcsin, "acos": np.arccos, "atan": np.arctan,
    "asec": lambda z: np.arccos(recip(z)), "acsc": lambda z: np.arcsin(recip(z)),
    "acot": lambda z: np.pi/2 - np.arctan(z),
    "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
    "asinh": np.arcsinh, "acosh": np.arccosh, "atanh": np.arctanh,
    "exp": np.exp, "expm1": np.expm1, "log": np.log, "log2": np.log2,
    "log10": np.log10, "log1p": np.log1p, "sqrt": np.sqrt,
    "abs": np.abs, "angle": np.angle, "conj": np.conj,
    "real": np.real, "imag": np.imag,
    "deg2rad": lambda z: z*np.pi/180, "rad2deg": lambda z: z*180/np.pi,
}
for name, fn in UNARY.items():
    for trial in range(6):
        x = rng.normal(size=(4, 6)) * (3 if trial % 2 else 0.7)
        if trial >= 3:
            x = x + 1j*rng.normal(size=(4, 6))
        with np.errstate(all="ignore"):
            exp = fn(x.astype(complex)) if trial >= 3 or name in (
                "asin", "acos", "acosh", "atanh", "log", "log2", "log10",
                "sqrt", "asec", "acsc", "log1p") else fn(x)
        check(f"val-{name}", f"y={name}({fmt(x)})", exp)

# degree variants, values + exact multiples table
DEG = {"sind": np.sin, "cosd": np.cos, "tand": np.tan,
       "secd": lambda z: 1/np.cos(z), "cscd": lambda z: 1/np.sin(z),
       "cotd": lambda z: 1/np.tan(z)}
for name, fn in DEG.items():
    for trial in range(4):
        x = rng.uniform(-720, 720, size=(4, 6))
        with np.errstate(all="ignore"):
            exp = fn(np.deg2rad(x))
        check(f"val-{name}", f"y={name}({fmt(x)})", exp, tol=1e-11)
    for trial in range(2):
        x = rng.normal(size=(3, 5))*40 + 1j*rng.normal(size=(3, 5))*40
        with np.errstate(all="ignore"):
            exp = fn(x*np.pi/180)
        check(f"val-{name}-cx", f"y={name}({fmt(x)})", exp, tol=1e-11)
INVDEG = {"asind": np.arcsin, "acosd": np.arccos, "atand": np.arctan,
          "asecd": lambda z: np.arccos(recip(z)),
          "acscd": lambda z: np.arcsin(recip(z)),
          "acotd": lambda z: np.pi/2 - np.arctan(z)}
for name, fn in INVDEG.items():
    for trial in range(4):
        x = rng.normal(size=(4, 6)) * 1.5
        with np.errstate(all="ignore"):
            exp = fn(x.astype(complex))*180/np.pi
        check(f"val-{name}", f"y={name}({fmt(x)})", exp, tol=1e-11)
mult = np.array([0, 90, 180, 270, 360, -90, -180, -270, 450, 720], float)
exact = {
    "sind": [0, 1, 0, -1, 0, -1, 0, 1, 1, 0],
    "cosd": [1, 0, -1, 0, 1, 0, -1, 0, 0, 1],
    "tand": [0, np.inf, 0, -np.inf, 0, -np.inf, 0, np.inf, np.inf, 0],
    "cotd": [np.inf, 0, -np.inf, 0, np.inf, 0, -np.inf, 0, 0, np.inf],
}
for name, exp in exact.items():
    check(f"exact-{name}", f"y={name}({fmt(mult)})", np.array(exp, float).reshape(1,-1),
          tol=0)

# ---- signed-zero branch cuts and extremes ----
check("cut", "y=atan2(0,-1)", [[np.pi]], tol=0)
check("cut", "y=atan2(-0,-1)", [[-np.pi]], tol=0)
check("cut", "y=atan2(-0,1)", [[0.0]], tol=0)
check("cut", "y=angle(complex(-1,-0))", [[-np.pi]], tol=0)
check("cut", "y=angle(complex(-1,0))", [[np.pi]], tol=0)
check("cut", "y=log(complex(-1,-0))", [[-1j*np.pi]])
check("cut", "y=sqrt(complex(-4,-0))", [[-2j]])
check("cut", "y=sqrt(complex(-4,0))", [[2j]])
check("cut", "y=asin(complex(2,-0))", [[np.pi/2-1.3169578969248166j]])
check("extreme", "y=hypot(1e308,1e308)", [[np.hypot(1e308, 1e308)]])
check("extreme", "y=hypot(1e-308,1e-308)", [[np.hypot(1e-308, 1e-308)]])
check("extreme", "y=abs(1e308+1e308i)", [[np.hypot(1e308, 1e308)]])
check("extreme", "y=exp(1000)", [[np.inf]], tol=0)
check("extreme", "y=exp(-1000)", [[0.0]], tol=0)
check("extreme", "y=log(0)", [[-np.inf]], tol=0)
check("extreme", "y=sinh(1000)", [[np.inf]], tol=0)
check("extreme", "y=cosh(-1000)", [[np.inf]], tol=0)
check("extreme", "y=atanh(1)", [[np.inf]], tol=0)
check("extreme", "y=atanh(-1)", [[-np.inf]], tol=0)
check("extreme", "y=asinh(1e308)", [[np.arcsinh(1e308)]])
check("extreme", "y=acosh(1)", [[0.0]], tol=0)
check("extreme", "y=sin(inf)", [[np.nan]], tol=0)
check("extreme", "y=atan(inf)", [[np.pi/2]])
check("extreme", "y=exp(1i*pi)", [[-1+0j]])
check("extreme", "y=log1p(1e-16)", [[1e-16]], tol=1e-15)
check("extreme", "y=expm1(1e-16)", [[1e-16]], tol=1e-15)
for trial in range(4):
    x = rng.normal(size=(4, 6)) * 300
    check("val-exp-big", f"y=exp({fmt(x)})", np.exp(x), tol=1e-12)
    x = rng.uniform(1e-300, 1e300, size=(4, 6))
    check("val-log-range", f"y=log({fmt(x)})", np.log(x))

# ---- binary functions: values, broadcasting, shapes ----
for trial in range(6):
    a = rng.normal(size=(4, 6)) * 5
    b = rng.normal(size=(4, 6)) * 5
    check("val-atan2", f"y=atan2({fmt(a)},{fmt(b)})", np.arctan2(a, b))
    check("val-hypot", f"y=hypot({fmt(a)},{fmt(b)})", np.hypot(a, b))
    check("val-complex", f"y=complex({fmt(a)},{fmt(b)})", a + 1j*b)
for trial in range(4):
    a = rng.normal(size=(1, 5)) * 5
    b = rng.normal(size=(4, 1)) * 5
    check("bcast-atan2", f"y=atan2({fmt(a)},{fmt(b)})",
          np.arctan2(a, b))
    check("bcast-hypot", f"y=hypot({fmt(a)},{fmt(b)})", np.hypot(a, b))
    check("bcast-complex", f"y=complex({fmt(a)},{fmt(b)})",
          np.broadcast_to(a, (4, 5)) + 1j*np.broadcast_to(b, (4, 5)))
    f = rng.normal(size=(1, 5))
    e = rng.integers(-5, 6, size=(4, 1)).astype(float)
    check("bcast-pow2", f"y=pow2({fmt(f)},{fmt(e)})",
          np.broadcast_to(f, (4, 5)) * 2.0**np.broadcast_to(e, (4, 5)))
    x = rng.uniform(0.1, 50, size=(4, 6))
    check("val-nthroot", f"y=nthroot({fmt(x)},3)", x**(1/3))
    check("val-nthroot-neg", f"y=nthroot({fmt(-x)},3)", -(x**(1/3)))
check("shape-empty", "y=size(sin(zeros(0,3)))", [[0, 3]], tol=0)
check("shape-empty", "y=size(exp(zeros(3,0)))", [[3, 0]], tol=0)
check("shape-empty", "y=size(atan2(zeros(0,2),1))", [[0, 2]], tol=0)
check("shape-scalar", "y=sin(0)", [[0.0]], tol=0)

# ---- coordinate transforms and unwrap ----
for trial in range(5):
    x = rng.normal(size=(4, 6)) * 5
    yv = rng.normal(size=(4, 6)) * 5
    z = rng.normal(size=(4, 6)) * 5
    check("cart2pol", f"[a,b]=cart2pol({fmt(x)},{fmt(yv)}); y=a+1i*b",
          np.arctan2(yv, x) + 1j*np.hypot(x, yv))
    th = rng.uniform(-np.pi, np.pi, size=(4, 6))
    r = rng.uniform(0, 10, size=(4, 6))
    check("pol2cart", f"[a,b]=pol2cart({fmt(th)},{fmt(r)}); y=a+1i*b",
          r*np.cos(th) + 1j*r*np.sin(th))
    check("cart2sph",
          f"[a,b,c]=cart2sph({fmt(x)},{fmt(yv)},{fmt(z)}); y=a+1i*b+c",
          np.arctan2(yv, x) + 1j*np.arctan2(z, np.hypot(x, yv))
          + np.sqrt(x**2 + yv**2 + z**2))
    el = rng.uniform(-1.4, 1.4, size=(4, 6))
    check("sph2cart",
          f"[a,b,c]=sph2cart({fmt(th)},{fmt(el)},{fmt(r)}); y=a+1i*b+c",
          r*np.cos(el)*np.cos(th) + 1j*r*np.cos(el)*np.sin(th)
          + r*np.sin(el))
for trial in range(5):
    p = np.cumsum(rng.normal(size=(3, 8)) * 2, axis=1)
    w = (p + np.pi) % (2*np.pi) - np.pi
    check("unwrap", f"y=unwrap({fmt(w)},[],2)", np.unwrap(w, axis=1))
    check("unwrap-col", f"y=unwrap({fmt(w.T)})", np.unwrap(w.T, axis=0))
    check("unwrap-tol", f"y=unwrap({fmt(w)},1,2)",
          np.unwrap(w, discont=1, axis=1))

# ---- class preservation ----
SINGLE_UNARY = [n for n in UNARY
                if n not in ("real", "imag", "conj", "asec", "acsc",
                             "acosh")] + \
    [n for n in DEG] + ["asind", "acosd", "atand", "acotd", "unwrap"]
for name in SINGLE_UNARY:
    check_class("class-single-unary", f"{name}(single(0.5))", "single")
for name in ("real", "imag", "conj", "abs", "angle"):
    check_class("class-single-parts", f"{name}(single(0.5+0.25i))", "single")
    check_class("class-single-parts", f"{name}(single([1+2i 3+4i]))",
                "single", n=2)
check_class("class-single-sign", "sign(single(-2))", "single")
check_class("class-single-sign", "sign(single(3+4i))", "single")
# single real input, complex result: stays single
for expr in ("asin(single(2))", "acos(single(2))", "log(single(-1))",
             "sqrt(single(-4))", "acosh(single(0.5))", "atanh(single(2))",
             "asec(single(0.5))", "acsc(single(0.5))",
             "asecd(single(0.5))", "acscd(single(0.5))",
             "log2(single(-1))", "log10(single(-1))"):
    check_class("class-single-complex-result", expr, "single")
# binary: both single, and mixed single/double
check_class("class-single-binary", "atan2(single(1),single(1))", "single")
check_class("class-single-binary", "hypot(single(3),single(4))", "single")
check_class("class-complex-always-double", "complex(single(1),single(2))",
            "single")
check_class("class-complex-always-double", "complex(single(1),2)", "single")
check_class("class-complex-always-double", "complex(1,single(2))", "single")
check_class("class-pow2-always-double", "pow2(single(1.5),single(3))",
            "single")
check_class("class-pow2-always-double", "pow2(single(1.5),3)", "single")
check_class("class-single-binary", "nthroot(single(8),single(3))", "single")
check_class("class-single-binary", "cart2pol(single(1),single(1))", "single")
for expr in ("atan2(single(1),1)", "atan2(1,single(1))",
             "hypot(single(3),4)", "hypot(3,single(4))",
             "nthroot(single(8),3)", "cart2pol(single(1),1)"):
    check_class("class-mixed-single", expr, "single")
# integer / logical input gives double
for expr in ("sin(int8(1))", "exp(true)", "sqrt(int8(4))",
             "deg2rad(int8(180))", "abs(int8(-5))"):
    want = "int8" if expr.startswith("abs") else "double"
    check_class("class-int-logical", expr, want)
check_class("class-double", "sin(1)", "double")
check_class("class-double", "real(1+2i)", "double")

# ---- documented errors ----
for src in ("y=sin('a')", "y=exp('a')", "y=atan2('a',1)", "y=hypot('a',1)",
            "y=unwrap('a')", "y=deg2rad('a')", "y=sin(1,2)", "y=exp()",
            "y=atan2(1)", "y=hypot(1)", "y=hypot(3,4,5)",
            "y=complex(1,2,3)", "y=unwrap([0 1],[],0)",
            "y=unwrap([0 1],[],1.5)", "y=cart2pol(1)", "y=pol2cart(1)",
            "y=sph2cart(1,2)", "y=cart2sph(1,2)", "y=nthroot(-16,4)",
            "y=realpow(-2,0.5)", "y=reallog(-1)", "y=realsqrt(-4)",
            "y=unwrap([0 1i])", "y=sign('a')", "y=real('a')"):
    check_err("errors", src)

total_bad = sum(v[0] for v in stats.values())
total = sum(v[1] for v in stats.values())
for sec in sorted(stats):
    bad, n = stats[sec]
    flag = "" if bad == 0 else "  <-- " + examples.get(sec, "")
    print(f"{sec:34s} {bad:5d} / {n:5d}{flag}")
print(f"TOTAL {total_bad} / {total} cases, {runs} runs, seed {SEED}")
sys.exit(1 if total_bad else 0)
