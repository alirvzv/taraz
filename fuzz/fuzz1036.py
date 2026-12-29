#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1036 differential fuzzer: descriptive statistics family (Lane 2).

Family: mean / median / std / var / quantile / prctile / mode /
skewness / kurtosis, with dim, vecdim, 'all', omitnan/includenan,
weight vectors (var/std), 'Weights' (mean/median, R2024a), bias
flags (skewness/kurtosis), quantile n-form and 'Method','exact',
mode [M,F,C], complex/logical/Inf/empty edges, documented errors.

Why this family over interp1: the option surface (dim/vecdim/'all' x
nanflag x weights x flags) plus output-shape rules gives wider real
coverage per case than interp1's method/extrapolation grid.

Oracle: documented MATLAB semantics (MathWorks reference pages for
mean/median/std/var/quantile/prctile/mode/skewness/kurtosis, read
2026-12-29; R2024a release notes for mean/median 'Weights') computed
independently in Python/NumPy:
  - default dim = first nonsingleton; vecdim/'all' collapse slices.
  - quantile/prctile: sorted knots at (i-0.5)/n, linear interpolation
    between, min/max outside; NaNs removed; vector input -> Q shape
    follows p; matrix default dim=1, rows of Q = length(p);
    quantile(A,n) integer n>1 -> probabilities k/(n+1).
  - var/std weight vector: normalised weights, population form
    sum(w_i*|x_i-mu_w|^2) (no Bessel-like correction); w scalar 0/1
    -> N-1 / N; single observation -> 0.
  - skewness/kurtosis: NaNs removed; flag 1 (default, also for [])
    biased m3/m2^1.5 resp. m4/m2^2; flag 0 bias-corrected.
  - mode: NaNs ignored, ties -> smallest, F = frequency, C = sorted
    tied values as a column vector per slice.
  - median/mean 'Weights': weighted mean sum(w*x)/sum(w); weighted
    median checked only where every definition agrees (equal weights
    = ordinary median, one-hot weights = the hot element).
Limitation, stated plainly: Octave is not available to this lane, so
there is no Octave oracle; the reference is the documented MATLAB
semantics above plus independent NumPy computation.  Seed fixed.
Exit code 1 if any mismatch.
"""
import math
import sys

import numpy as np

import mr

rng = np.random.default_rng(10361036)
cases = 0
mismatch = {}
examples = {}


def record(cls, src, exp, got):
    mismatch[cls] = mismatch.get(cls, 0) + 1
    examples.setdefault(cls, [])
    if len(examples[cls]) < 3:
        examples[cls].append((src, exp, got))


def norm_shape(shape):
    shape = list(shape)
    while len(shape) > 2 and shape[-1] == 1:
        shape.pop()
    while len(shape) < 2:
        shape.append(1)
    return tuple(shape)


def arr_equal(got, exp):
    got = np.asarray(got, dtype=complex)
    exp = np.asarray(exp, dtype=complex)
    # sqrt(complex NaN) in the oracle yields nan+nanj; that is plain NaN
    for a in (got, exp):
        a[np.isnan(a.real)] = np.nan + 0j
    nd = max(got.ndim, exp.ndim, 2)
    g = got.reshape(got.shape + (1,) * (nd - got.ndim))
    e = exp.reshape(exp.shape + (1,) * (nd - exp.ndim))
    if g.shape != e.shape:
        return False
    for a, b in zip(g.ravel(), e.ravel()):
        for x, y in ((a.real, b.real), (a.imag, b.imag)):
            if math.isnan(x) or math.isnan(y):
                if not (math.isnan(x) and math.isnan(y)):
                    return False
            elif math.isinf(x) or math.isinf(y):
                if x != y:
                    return False
            elif abs(x - y) > 1e-9 * max(1.0, abs(y)):
                return False
    return True


def check(cls, src, expected, name="y"):
    global cases
    cases += 1
    try:
        got = mr.run_source(src).env[name]
    except Exception as exc:  # EvalError or a leaked raw exception
        record(cls, src, np.asarray(expected), f"ERROR {type(exc).__name__}: {exc}")
        return
    if not arr_equal(got, expected):
        record(cls, src, np.asarray(expected), np.asarray(got))


def check_multi(cls, src, expected):
    """expected: dict name -> array; one case, all outputs must match."""
    global cases
    cases += 1
    try:
        env = mr.run_source(src).env
    except Exception as exc:
        record(cls, src, expected, f"ERROR {type(exc).__name__}: {exc}")
        return
    for name, exp in expected.items():
        if name not in env or not arr_equal(env[name], exp):
            record(cls, src, {name: np.asarray(exp)},
                   {name: np.asarray(env[name]) if name in env else None})
            return


def check_error(cls, src):
    global cases
    cases += 1
    try:
        mr.run_source(src)
    except mr.EvalError:
        return
    except Exception as exc:
        record(cls, src, "EvalError", f"raw {type(exc).__name__}: {exc}")
        return
    record(cls, src, "EvalError", "no error")


# ---------- literal formatting ----------
def fmt(v):
    v = complex(v)
    if v.imag == 0:
        x = v.real
        if math.isnan(x):
            return "NaN"
        if math.isinf(x):
            return "Inf" if x > 0 else "-Inf"
        return repr(float(x))
    return f"({v.real!r}{v.imag:+.17g}i)"


def lit(A):
    A = np.asarray(A)
    if A.ndim == 3:
        flat = " ".join(fmt(v) for v in A.ravel(order="F"))
        return f"reshape([{flat}],[{A.shape[0]} {A.shape[1]} {A.shape[2]}])"
    rows = [" ".join(fmt(v) for v in row) for row in np.atleast_2d(A)]
    return "[" + ";".join(rows) + "]"


def lit_vec(w, col=False):
    sep = ";" if col else " "
    return "[" + sep.join(fmt(v) for v in w) + "]"


# ---------- oracle slice functions ----------
def drop_nan(x):
    return x[~np.isnan(x)]


def s_mean(x, nanflag):
    if nanflag == "omitnan":
        x = drop_nan(x)
    if x.size == 0:
        return np.nan
    return np.mean(x)


def s_median(x, nanflag):
    if nanflag == "omitnan":
        x = drop_nan(x)
    elif np.any(np.isnan(x)):
        return np.nan
    if x.size == 0:
        return np.nan
    if np.all(np.imag(x) == 0):
        xs = sorted(x, key=lambda z: z.real)
    else:  # complex: sort by magnitude, then phase angle (MATLAB sort)
        xs = sorted(x, key=lambda z: (abs(z), math.atan2(z.imag, z.real)))
    n = len(xs)
    if n % 2:
        return xs[n // 2]
    return (xs[n // 2 - 1] + xs[n // 2]) / 2


def s_var(x, w, nanflag):
    """w: 0, 1, or weight vector aligned with x."""
    if nanflag == "omitnan":
        keep = ~np.isnan(x)
        x = x[keep]
        if isinstance(w, np.ndarray):
            w = w[keep]
    elif np.any(np.isnan(x)):
        return np.nan
    if x.size == 0:
        return np.nan
    if isinstance(w, np.ndarray):
        if np.sum(w) == 0:
            return np.nan
        wn = w / np.sum(w)
        mu = np.sum(wn * x)
        return float(np.sum(wn * np.abs(x - mu) ** 2))
    if x.size == 1:
        return 0.0
    mu = np.mean(x)
    denom = x.size - 1 if w == 0 else x.size
    return float(np.sum(np.abs(x - mu) ** 2) / denom)


def s_mode(x):
    x = drop_nan(np.asarray(x, dtype=float))
    if x.size == 0:
        return np.nan, 0.0, np.array([[np.nan]])
    vals, counts = np.unique(x, return_counts=True)
    f = counts.max()
    tied = vals[counts == f]
    return float(tied[0]), float(f), tied.reshape(-1, 1)


def s_skewkurt(x, flag, kind):
    x = drop_nan(np.asarray(x, dtype=float))
    n = x.size
    if n == 0:
        return np.nan
    d = x - np.mean(x)
    m2 = np.mean(d ** 2)
    if m2 == 0:
        return np.nan
    if kind == "skewness":
        g = np.mean(d ** 3) / m2 ** 1.5
        if flag == 1:
            return g
        if n < 3:
            return np.nan
        return math.sqrt(n * (n - 1)) / (n - 2) * g
    k = np.mean(d ** 4) / m2 ** 2
    if flag == 1:
        return k
    if n < 4:
        return np.nan
    return 3 + (n - 1) / ((n - 2) * (n - 3)) * ((n + 1) * k - 3 * (n - 1))


def q_slice(x, ps):
    x = np.sort(drop_nan(np.asarray(x, dtype=float)))
    n = x.size
    if n == 0:
        return np.full(len(ps), np.nan)
    knots = (np.arange(1, n + 1) - 0.5) / n
    out = []
    for p in ps:
        if p <= knots[0]:
            out.append(x[0])
        elif p >= knots[-1]:
            out.append(x[-1])
        else:
            i = int(np.searchsorted(knots, p)) - 1
            t = (p - knots[i]) / (knots[i + 1] - knots[i])
            out.append(x[i] + t * (x[i + 1] - x[i]))
    return np.array(out, dtype=float)


# ---------- generic reduction / quantile shapes ----------
def pad(A, nd):
    A = np.asarray(A)
    if A.ndim < nd:
        A = A.reshape(A.shape + (1,) * (nd - A.ndim))
    return A


def reduce_op(A, opdims, fn):
    """fn(1-D slice) -> scalar. Output: A.shape with opdims -> 1."""
    nd = max(A.ndim, max(opdims) + 1, 2)
    A = pad(A, nd)
    shape = tuple(1 if d in opdims else A.shape[d] for d in range(nd))
    out = np.empty(shape, dtype=complex)
    for idx in np.ndindex(*shape):
        key = tuple(slice(None) if d in opdims else idx[d] for d in range(nd))
        out[idx] = fn(np.asarray(A[key]).ravel())
    return out


def quantile_op(A, ps, opdims):
    """Output: min(opdims) -> len(ps), other opdims -> 1, rest as A."""
    nd = max(A.ndim, max(opdims) + 1, 2)
    A = pad(A, nd)
    shape = tuple(len(ps) if d == min(opdims)
                  else 1 if d in opdims else A.shape[d] for d in range(nd))
    out = np.empty(shape, dtype=float)
    for idx in np.ndindex(*shape):
        key = tuple(slice(None) if d in opdims else idx[d] for d in range(nd))
        out[idx] = q_slice(np.asarray(A[key]).ravel(), ps)[idx[min(opdims)]]
    return out


def default_dim(A):
    for d, s in enumerate(A.shape):
        if s > 1:
            return d
    return 0


# ---------- random data ----------
def rand_array(nan_p=0.12, ints=False, shapes=None):
    if shapes is None:
        shapes = [(1, 5), (6, 1), (3, 4), (4, 3), (2, 2), (1, 1),
                  (5, 5), (2, 3, 2), (7, 1), (1, 8)]
    shape = shapes[rng.integers(len(shapes))]
    if ints:
        A = rng.integers(-3, 5, size=shape).astype(float)
    else:
        A = np.round(rng.normal(0, 3, size=shape), 3)
    if nan_p:
        mask = rng.random(shape) < nan_p
        A = A.copy()
        A[mask] = np.nan
    return A


def dim_arg(A, allow_vecdim=True):
    """Return (source_suffix, opdims or None for default)."""
    r = rng.random()
    if r < 0.3:
        return "", None
    if r < 0.55:
        d = int(rng.integers(1, 4))  # 1..3, may exceed ndims
        return f",{d}", (d - 1,)
    if r < 0.75 or not allow_vecdim:
        return ",'all'", tuple(range(max(A.ndim, 2)))
    vd = [1, 2] if rng.random() < 0.7 else [2, 3]
    return f",[{vd[0]} {vd[1]}]", tuple(d - 1 for d in vd)


def nan_arg():
    r = rng.random()
    if r < 0.45:
        return "", "includenan"
    if r < 0.85:
        return ",'omitnan'", "omitnan"
    return ",'includenan'", "includenan"


# ---------- S1: mean / median ----------
for _ in range(240):
    fn = "mean" if rng.random() < 0.5 else "median"
    A = rand_array()
    dsuf, opdims = dim_arg(A)
    nsuf, nanflag = nan_arg()
    if opdims is None:
        opdims = (default_dim(A),)
    slice_fn = s_mean if fn == "mean" else s_median
    exp = reduce_op(A, opdims, lambda x: slice_fn(x, nanflag))
    check("mean-median", f"y={fn}({lit(A)}{dsuf}{nsuf});", exp)

# ---------- S2: std / var, scalar w ----------
for _ in range(200):
    fn = "std" if rng.random() < 0.5 else "var"
    A = rand_array()
    w = [None, 0, 1, "[]"][rng.integers(4)]
    dsuf, opdims = dim_arg(A)
    nsuf, nanflag = nan_arg()
    if w is None and dsuf:
        w = 0  # documented forms need w before dim/vecdim/'all'
    wsuf = "" if w is None else f",{w}"
    if opdims is None:
        opdims = (default_dim(A),)
    wval = 0 if w in (None, "[]") else w
    exp = reduce_op(A, opdims, lambda x: s_var(x, wval, nanflag))
    if fn == "std":
        exp = np.sqrt(exp)
    check("std-var", f"y={fn}({lit(A)}{wsuf}{dsuf}{nsuf});", exp)

# [S,M] / [V,M] second output (weighted mean for vector w)
for _ in range(20):
    fn = "std" if rng.random() < 0.5 else "var"
    A = rand_array(nan_p=0.0, shapes=[(4, 3), (1, 6), (5, 1)])
    d = default_dim(A)
    w = np.round(rng.random(A.shape[d]) * 2, 3)
    exp_v = reduce_op(A, (d,), lambda x: s_var(x, w, "includenan"))
    if fn == "std":
        exp_v = np.sqrt(exp_v)
    wn = w / w.sum()
    exp_m = reduce_op(A, (d,), lambda x: np.sum(wn * x))
    check_multi("D-std-second-output" if fn == "std" else "std-var",
                f"[y,m]={fn}({lit(A)},{lit_vec(w)});",
                {"y": exp_v, "m": exp_m})

# ---------- S3: weighted var / std ----------
for _ in range(130):
    fn = "std" if rng.random() < 0.5 else "var"
    A = rand_array(nan_p=0.1, shapes=[(1, 6), (6, 1), (4, 3), (3, 4), (5, 5)])
    if rng.random() < 0.5:
        d = default_dim(A)
        dsuf = ""
    else:
        d = int(rng.integers(0, 2))
        dsuf = f",{d + 1}"
    n = A.shape[d]
    w = np.round(rng.random(n) * 3, 3)
    if rng.random() < 0.25:
        w[rng.random(n) < 0.4] = 0
    if rng.random() < 0.1:  # one-hot: population form gives exactly 0
        w = np.zeros(n)
        w[rng.integers(n)] = 2.0
    if w.sum() == 0:
        w[0] = 1.0
    nsuf, nanflag = nan_arg()
    exp = reduce_op(A, (d,), lambda x: s_var(x, w, nanflag))
    if fn == "std":
        exp = np.sqrt(exp)
    check("weighted-varstd",
          f"y={fn}({lit(A)},{lit_vec(w, col=rng.random() < 0.5)}{dsuf}{nsuf});",
          exp)

# ---------- S4: mean / median 'Weights' (R2024a) ----------
for _ in range(60):
    A = rand_array(nan_p=0.0, shapes=[(1, 6), (6, 1), (4, 3), (3, 4)])
    if rng.random() < 0.5:
        d = default_dim(A)
        dsuf = ""
    else:
        d = int(rng.integers(0, 2))
        dsuf = f",{d + 1}"
    w = np.round(rng.random(A.shape[d]) * 3, 3)
    if w.sum() == 0:
        w[0] = 1.0
    wn = w / w.sum()
    exp = reduce_op(A, (d,), lambda x: np.sum(wn * x))
    check("D-weights-mean-median",
          f"y=mean({lit(A)}{dsuf},'Weights',{lit_vec(w)});", exp)

for _ in range(40):
    A = rand_array(nan_p=0.1, shapes=[(1, 6), (6, 1), (4, 3), (3, 4)])
    if rng.random() < 0.5:
        d = default_dim(A)
        dsuf = ""
    else:
        d = int(rng.integers(0, 2))
        dsuf = f",{d + 1}"
    n = A.shape[d]
    if rng.random() < 0.5:
        w = np.full(n, 1.7)  # equal weights = ordinary median
        exp = reduce_op(A, (d,), lambda x: s_median(x, "includenan"))
        if np.isnan(A).any():
            # NaN policy with Weights is not pinned; keep data clean
            A = np.nan_to_num(A, nan=0.5)
            exp = reduce_op(A, (d,), lambda x: s_median(x, "includenan"))
    else:
        A = np.nan_to_num(A, nan=0.5)
        hot = int(rng.integers(n))
        w = np.zeros(n)
        w[hot] = 5.0
        exp = reduce_op(A, (d,), lambda x: x[hot])
    check("D-weights-mean-median",
          f"y=median({lit(A)}{dsuf},'Weights',{lit_vec(w)});", exp)

# ---------- S5: quantile / prctile ----------
for _ in range(260):
    fn = "quantile" if rng.random() < 0.55 else "prctile"
    A = rand_array(nan_p=0.1)
    is_vec = min(A.shape[:2]) == 1 and A.ndim == 2
    r = rng.random()
    if fn == "quantile" and r < 0.15:
        nq = int(rng.integers(2, 6))
        ps = np.arange(1, nq + 1) / (nq + 1)
        parg = str(nq)
        pshape = (1, nq)
    else:
        k = int(rng.integers(1, 5))
        ps = np.round(rng.random(k), 3)
        if rng.random() < 0.2:
            ps[0] = 0.0
        if rng.random() < 0.2:
            ps[-1] = 1.0
        vals = ps if fn == "quantile" else np.round(ps * 100, 3)
        ps = vals / 100 if fn == "prctile" else ps
        if k == 1:
            parg = fmt(vals[0])
            pshape = (1, 1)
        elif rng.random() < 0.5:
            parg = lit_vec(vals)
            pshape = (1, k)
        else:
            parg = lit_vec(vals, col=True)
            pshape = (k, 1)
    dsuf, opdims = dim_arg(A)
    msuf = ",'Method','exact'" if rng.random() < 0.15 else ""
    if opdims is None:
        if is_vec:
            exp = q_slice(A.ravel(), ps).reshape(pshape)
        else:
            exp = quantile_op(A, ps, (default_dim(A),))
    else:
        exp = quantile_op(A, ps, opdims)
    check("quantile-prctile", f"y={fn}({lit(A)},{parg}{dsuf}{msuf});", exp)

# ---------- S6: mode [M,F] and C ----------
for _ in range(130):
    A = rand_array(nan_p=0.12, ints=True)
    dsuf, opdims = dim_arg(A)
    if opdims is None:
        opdims = (default_dim(A),)
    exp_m = reduce_op(A, opdims, lambda x: s_mode(x)[0])
    exp_f = reduce_op(A, opdims, lambda x: s_mode(x)[1])
    check_multi("mode", f"[y,f]=mode({lit(A)}{dsuf});",
                {"y": exp_m, "f": exp_f})

for src, exp_c in [
    ("[y,f,c]=mode([1 1 2 2 3]);c1=c{1};", [[1], [2]]),
    ("[y,f,c]=mode([3 3 1]);c1=c{1};", [[3]]),
    ("[y,f,c]=mode([1 2;1 3]);c1=c{1};c2=c{2};", None),  # handled below
    ("[y,f,c]=mode([2 2 1;4 5 5],2);c1=c{1};c2=c{2};", None),
    ("[y,f,c]=mode([NaN NaN 7 7]);c1=c{1};", [[7]]),
]:
    if exp_c is not None:
        check("mode", src, np.array(exp_c, dtype=float), name="c1")
check_multi("mode", "[y,f,c]=mode([1 2;1 3]);c1=c{1};c2=c{2};",
            {"c1": [[1]], "c2": [[2], [3]]})
check_multi("mode", "[y,f,c]=mode([2 2 1;4 5 5],2);c1=c{1};c2=c{2};",
            {"c1": [[2]], "c2": [[5]]})

# ---------- S7: skewness / kurtosis ----------
for _ in range(170):
    fn = "skewness" if rng.random() < 0.5 else "kurtosis"
    A = rand_array(nan_p=0.1, ints=rng.random() < 0.3)
    flag = [None, 0, 1, "[]"][rng.integers(4)]
    dsuf, opdims = dim_arg(A)
    if flag is None and dsuf:
        flag = 1  # documented forms need flag before dim/vecdim/'all'
    fsuf = "" if flag is None else f",{flag}"
    cls = "D-flag-empty" if flag == "[]" else "skew-kurt"
    flagval = 1 if flag in (None, "[]") else flag
    if opdims is None:
        opdims = (default_dim(A),)
    if fn == "skewness" and cls == "skew-kurt":
        nd = max(A.ndim, max(opdims) + 1, 2)
        Ap = pad(A, nd)
        shape = tuple(1 if d in opdims else Ap.shape[d] for d in range(nd))
        for idx in np.ndindex(*shape):
            key = tuple(slice(None) if d in opdims else idx[d]
                        for d in range(nd))
            if np.count_nonzero(~np.isnan(Ap[key])) == 1:
                cls = "D-skewness-single"
                break
    exp = reduce_op(A, opdims, lambda x: s_skewkurt(x, flagval, fn))
    check(cls, f"y={fn}({lit(A)}{fsuf}{dsuf});", exp)

# ---------- S8: fixed edges ----------
fixed = [
    # empty / all-NaN shapes
    ("edges", "y=mean([]);", [[np.nan]]),
    ("edges", "y=mean(zeros(0,3));", [[np.nan] * 3]),
    ("edges", "y=mean(zeros(3,0));", np.empty((1, 0))),
    ("edges", "y=median([]);", [[np.nan]]),
    ("edges", "y=std([]);", [[np.nan]]),
    ("edges", "y=var(zeros(0,3));", [[np.nan] * 3]),
    ("edges", "y=mode([]);", [[np.nan]]),
    ("edges", "[y,f]=mode([NaN NaN]);", None),
    ("edges", "y=skewness([]);", [[np.nan]]),
    ("edges", "y=kurtosis([NaN NaN]);", [[np.nan]]),
    ("edges", "y=mean([NaN NaN],'omitnan');", [[np.nan]]),
    ("edges", "y=std([NaN 5],'omitnan');", [[0.0]]),
    ("edges", "y=var([NaN NaN],'omitnan');", [[np.nan]]),
    ("D-quantile-empty-shape", "y=quantile([],[0.25 0.75]);",
     [[np.nan, np.nan]]),
    ("D-quantile-empty-shape", "y=quantile([],[0.25;0.75]);",
     [[np.nan], [np.nan]]),
    ("D-quantile-empty-shape", "y=prctile([],[25 75]);",
     [[np.nan, np.nan]]),
    ("edges", "y=quantile(zeros(0,3),0.5);", [[np.nan] * 3]),
    ("edges", "y=quantile(zeros(3,0),0.5);", np.empty((1, 0))),
    # Inf
    ("edges", "y=mean([1 Inf]);", [[np.inf]]),
    ("edges", "y=mean([Inf -Inf]);", [[np.nan]]),
    ("edges", "y=median([1 Inf 3]);", [[3.0]]),
    ("edges", "y=std([1 Inf]);", [[np.nan]]),
    ("edges", "y=quantile([1 3 Inf],0.75);", [[np.inf]]),
    ("edges", "y=quantile([-Inf 1 3],0.25);", [[-np.inf]]),
    ("edges", "y=mode([Inf Inf 1]);", [[np.inf]]),
    # complex
    ("edges", "y=mean([1+2i 3+4i]);", [[2 + 3j]]),
    ("edges", "y=median([1+10i 2 3]);", [[3.0]]),
    ("edges", "y=median([4 1+1i 2 3]);", [[2.5]]),
    ("edges", "y=var([1+1i 2+2i]);", [[1.0]]),
    ("edges", "y=std([1+1i 2+2i],1);", [[math.sqrt(0.5)]]),
    ("edges", "y=mode([3 1+1i 1+1i]);", [[1 + 1j]]),
    ("edges", "y=mode([2 1+1i -1-1i]);", [[-1 - 1j]]),
    # logical
    ("edges", "y=mean([true true false]);", [[2 / 3]]),
    ("edges", "y=median([true false true]);", [[1.0]]),
    ("edges", "y=mode([true false true]);", [[1.0]]),
    ("edges", "y=quantile([true false true true],0.5);", [[1.0]]),
    ("edges", "y=var([true false]);", [[0.5]]),
    # mean outtype (documented: mean(___,outtype))
    ("D-mean-outtype", "y=mean([1 2 3],'double');", [[2.0]]),
    ("D-mean-outtype", "y=mean([1 2;3 4],1,'double');", [[2.0, 3.0]]),
    ("D-mean-outtype", "y=mean([1 2;3 4],'all','native');", [[2.5]]),
    ("D-mean-outtype", "y=mean([1 NaN 3],'omitnan','double');", [[2.0]]),
    # singleton / dim beyond ndims
    ("edges", "y=std([1 2;3 4],0,3);", [[0, 0], [0, 0]]),
    ("edges", "y=median([1 2;3 4],3);", [[1, 2], [3, 4]]),
    ("edges", "y=skewness([1 2;3 4],1,3);",
     [[np.nan, np.nan], [np.nan, np.nan]]),
    ("edges", "y=quantile([1 2;3 4],[0.25 0.75],3);",
     np.array([[[1.0, 1.0], [2.0, 2.0]], [[3.0, 3.0], [4.0, 4.0]]])),
]
for cls, src, exp in fixed:
    if exp is None:
        check_multi(cls, src, {"y": [[np.nan]], "f": [[0.0]]})
    else:
        check(cls, src, np.asarray(exp, dtype=complex))

# ---------- S9: documented errors ----------
for src in [
    "y=quantile([1 2 3],1.5);",
    "y=quantile([1 2 3],-0.1);",
    "y=quantile([1 2 3],[0.5 1.2]);",
    "y=prctile([1 2 3],150);",
    "y=prctile([1 2 3],-5);",
    "y=mean([1 2;3 4],0);",
    "y=mean([1 2;3 4],1.5);",
    "y=median([1 2;3 4],-1);",
    "y=mode([1 2;3 4],0);",
    "y=var([1 2 3],[-1 1 1]);",
    "y=var([1 2 3],[1 1]);",
    "y=var([1 2 3],2);",
    "y=std([1 2;3 4],[1 1 1],2);",
    "y=std([1 2 3],[1 1 2],'all');",       # w vector: dim only, not 'all'
    "y=var([1 2;3 4],[1 3],[1 2]);",       # w vector: not vecdim either
    "y=skewness([1 2 3 4],2);",
    "y=kurtosis([1 2 3 4],-1);",
    "y=mean([1 2 3],'omit');",
    "y=quantile([1 2 3],0.5,'Method','bogus');",
    "y=quantile([1+1i 2 3],0.5);",
    "y=median([1 2;3 4],[1 0]);",
]:
    check_error("errors", src)
for src in [
    "y=mean([1 2;3 4],[1 0]);",
    "y=mean([1 2;3 4],[0 2]);",
    "y=mean([1 2;3 4],[1 -1]);",
    "y=mean([1 2;3 4],[1 1.5]);",
]:
    check_error("D-mean-vecdim-invalid", src)

print(f"cases={cases} mismatches={sum(mismatch.values())} "
      f"classes={len(mismatch)}")
for cls in sorted(mismatch):
    print(f"{cls}: {mismatch[cls]}")
    for src, exp, got in examples[cls]:
        print(f"  {src}\n    expected {exp}\n    got      {got}")
sys.exit(1 if mismatch else 0)
