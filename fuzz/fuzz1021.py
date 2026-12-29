#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1021 differential fuzzer: polynomial family (Lane 2).

Family: polyval / polyvalm / roots / poly / polyder / polyint /
conv / deconv / polyfit / residue (+ inverse residue), shapes and
orientations, leading zeros, complex coefficients, error cases.

Why this family: notes/fuzz/ titles show polynomial last fuzzed at
step 294, date/duration at 354, bitwise at 382; recent steps were
set ops (1011) and string/text (1016).  Polynomial is the stalest.

Oracle: documented MATLAB semantics computed independently in Python
(NumPy for values; MATLAB rules for shapes):
  - coefficients descending; polyval elementwise, shape of x;
    leading zeros in p do not change the value.
  - roots: column vector, leading zeros stripped, constant/zero
    polynomial -> empty column (0x1); compared as a multiset.
  - poly: root vector -> monic coefficients (row); square matrix ->
    characteristic polynomial (row); poly([]) = 1.
  - polyder: length(p)-1, no trimming (polyder([0 0 1 0]) = [0 0 1],
    polyder([5]) = [0]); two inputs one output = derivative of the
    product; two outputs = quotient derivative numerator/denominator
    with denominator conv(b,b); quotient numerator leading zeros
    are trimmed (documented examples).
  - polyint: length(p)+1, constant k appended (default 0), no trim.
  - conv: full length m+n-1; orientation column only when BOTH
    inputs are column, else row (current MATLAB documentation; a
    1x1 scalar counts as column under that rule);
    'same' = central part, same size as u, start offset floor(n/2)
    in the full convolution; 'valid' length max(m-n+1,0).
  - deconv: q, r row vectors; r has the length of u; deg u < deg v
    gives q = 0, r = u; leading zeros of v are stripped.
  - polyfit: least squares (NumPy oracle), row coefficients;
    S.df = n-(deg+1), S.normr = residual norm;
    mu = [mean(x); std(x)] with sample std (N-1).
  - residue: partial fractions, r/p column vectors, direct term k
    row (empty 0x0 when proper); repeated-pole terms ordered by
    decreasing power; inverse residue(r,p,k) -> [b,a] rows.
  - polyvalm: matrix Horner, scalar p gives p*eye(size(X)).
Octave is NOT on this machine (`which octave` empty, checked
2026-12-29), so no Octave oracle this step; documented reference
only.  Unverified (probed, not counted): empty coefficient vector
for polyval/roots/polyder/polyint/polyvalm, polyval at Inf with a
leading zero coefficient, roots with NaN coefficients, polyfit
degree >= number of points (non-unique fit), conv with an empty
input, conv 'valid' orientation for mixed row/column inputs and
empty 'valid' shape, polyval delta magnitude (only sign/shape
probed).
"""
import random

import numpy as np

import mr

SEED = 10211021
rng = random.Random(SEED)
nrng = np.random.default_rng(SEED)
stats = {}
mismatches = []
unverified = []


def rec(section, bad):
    c, b = stats.get(section, (0, 0))
    stats[section] = (c + 1, b + bad)


def lit(v):
    """MATLAB literal for a scalar / vector / matrix (numpy array)."""
    a = np.asarray(v)
    if a.ndim == 0:
        return _num(complex(a))
    if a.ndim == 1:
        a = a.reshape(1, -1)
    rows = [" ".join(_num(complex(x)) for x in row) for row in a]
    return "[" + ";".join(rows) + "]"


def _num(z):
    if z.imag == 0:
        return repr(float(z.real))
    sign = "+" if z.imag >= 0 else "-"
    return "(%r%s%ri)" % (float(z.real), sign, abs(float(z.imag)))


def col(v):
    return np.asarray(v, dtype=complex).reshape(-1, 1)


def row(v):
    return np.asarray(v, dtype=complex).reshape(1, -1)


def close(got, exp, tol=1e-7):
    g = np.asarray(got, dtype=complex)
    e = np.asarray(exp, dtype=complex)
    if g.shape != e.shape:
        return False
    if g.size == 0:
        return True
    scale = np.maximum(1.0, np.abs(e))
    return bool(np.all(np.abs(g - e) <= tol * scale))


def check(section, src, expected, tol=1e-7):
    """expected: dict var->array, or ('error',)."""
    try:
        env = mr.run_source(src).env
        got = {k: env.get(k) for k in (expected if isinstance(expected, dict) else [])}
        err = None
    except Exception as e:  # noqa: BLE001 - any eval error counts
        got, err = {}, type(e).__name__ + ": " + str(e)[:90]
    if expected == ("error",):
        ok = err is not None
        rec(section, 0 if ok else 1)
        if not ok:
            mismatches.append((section, src, "error", got))
        return ok
    if err is not None:
        rec(section, 1)
        mismatches.append((section, src, expected, "ERROR " + err))
        return False
    ok = all(close(got[k], v, tol) for k, v in expected.items())
    rec(section, 0 if ok else 1)
    if not ok:
        mismatches.append((section, src, expected, got))
    return ok


def probe(src, note):
    try:
        env = mr.run_source(src).env
        got = {k: repr(env.get(k))[:70] for k in "abc" if k in env}
    except Exception as e:  # noqa: BLE001
        got = "ERROR " + str(e)[:90]
    unverified.append((src, note, got))


def rand_poly(maxdeg=6, lo=-4, hi=4, lead_nonzero=True):
    deg = rng.randint(0, maxdeg)
    p = [rng.randint(lo, hi) for _ in range(deg + 1)]
    if lead_nonzero and deg > 0:
        while p[0] == 0:
            p[0] = rng.randint(lo, hi)
    return np.array(p, dtype=float)


# ---------------------------------------------------------------- polyval
for _ in range(220):
    p = rand_poly()
    if rng.random() < 0.25:
        p = np.concatenate([[0.0] * rng.randint(1, 2), p])
    kind = rng.random()
    if kind < 0.4:
        x = np.array([[rng.uniform(-3, 3)]])
    elif kind < 0.7:
        x = nrng.uniform(-3, 3, size=(1, rng.randint(1, 5)))
    elif kind < 0.85:
        x = nrng.uniform(-3, 3, size=(rng.randint(2, 3), rng.randint(2, 3)))
    else:
        x = (nrng.uniform(-2, 2, size=(1, 3))
             + 1j * nrng.uniform(-2, 2, size=(1, 3)))
    plit = lit(col(p)) if rng.random() < 0.2 else lit(row(p))
    check("polyval", f"a=polyval({plit},{lit(x)})",
          {"a": np.polyval(p, x)})
# complex coefficients
for _ in range(40):
    ln = rng.randint(1, 5)
    p = (np.array([rng.randint(-4, 4) for _ in range(ln)], float)
         + 1j * np.array([rng.randint(-4, 4) for _ in range(ln)], float))
    x = nrng.uniform(-2, 2, size=(1, 3))
    check("polyval", f"a=polyval({lit(row(p))},{lit(x)})",
          {"a": np.polyval(p, x)})
# mu form: [p,s,mu]=polyfit(...); a=polyval(p,x,s,mu) == true poly at x
for _ in range(30):
    xs = np.sort(nrng.uniform(5, 15, size=6))
    deg = rng.randint(1, 3)
    coef = rand_poly(deg)
    coef = coef if len(coef) == deg + 1 else np.pad(coef, (deg + 1 - len(coef), 0))
    ys = np.polyval(coef, xs)
    xq = rng.uniform(5, 15)
    src = (f"[p,s,mu]=polyfit({lit(row(xs))},{lit(row(ys))},{deg});"
           f"a=polyval(p,{xq!r},s,mu)")
    check("polyval-mu", src, {"a": np.array([[np.polyval(coef, xq)]])}, tol=1e-6)

# ------------------------------------------------------------------ roots
for _ in range(160):
    n = rng.randint(1, 5)
    rts = np.array([rng.randint(-4, 4) for _ in range(n)], dtype=float)
    if rng.random() < 0.4 and n >= 2:  # complex conjugate pair
        rts = rts.astype(complex)
        rts[0] = rng.randint(-3, 3) + 1j * rng.randint(1, 3)
        rts[1] = np.conj(rts[0])
    p = np.poly(rts)
    if np.max(np.abs(p.imag)) < 1e-9:
        p = p.real
    scale = rng.choice([1.0, 2.0, -3.0])
    p = p * scale
    if rng.random() < 0.2:
        p = np.concatenate([[0.0], p])
    # compare as multiset: sort in-source is not available for complex;
    # check via symmetric sums instead: sum and product of roots, count
    src = f"a=roots({lit(row(p))});b=sum(a);c=prod(a);d=numel(a)"
    check("roots", src,
          {"b": np.array([[np.sum(rts)]]), "c": np.array([[np.prod(rts)]]),
           "d": np.array([[float(n)]])}, tol=1e-6)
    # shape: column
    check("roots-shape", f"a=size(roots({lit(row(p))}))",
          {"a": np.array([[float(n), 1.0]])})
for p, exp_n in [([5.0], 0), ([0.0], 0), ([0.0, 0.0], 0), ([0.0, 2.0, -4.0], 1)]:
    check("roots", f"a=size(roots({lit(row(p))}))",
          {"a": np.array([[float(exp_n), 1.0]])})

# ------------------------------------------------------------------- poly
for _ in range(80):
    n = rng.randint(0, 5)
    rts = np.array([rng.randint(-4, 4) for _ in range(n)], dtype=float)
    if n == 0:
        check("poly", "a=poly([])", {"a": np.array([[1.0]])})
        continue
    check("poly", f"a=poly({lit(row(rts))})", {"a": row(np.poly(rts))})
    check("poly", f"a=poly({lit(col(rts))})", {"a": row(np.poly(rts))})
for _ in range(40):
    n = rng.randint(1, 4)
    A = np.array([[rng.randint(-3, 3) for _ in range(n)] for _ in range(n)],
                 dtype=float)
    exp = np.poly(np.linalg.eigvals(A))
    check("poly-matrix", f"a=poly({lit(A)})", {"a": row(exp.real)}, tol=1e-5)
check("poly", "a=poly([1 2 3;4 5 6])", ("error",))
check("poly", "a=poly([1 2;3 4;5 6])", ("error",))

# ---------------------------------------------------------------- polyder
def oder(p):
    p = np.asarray(p, dtype=float)
    if len(p) == 1:
        return np.array([0.0])
    n = len(p) - 1
    return p[:-1] * np.arange(n, 0, -1)


for _ in range(120):
    p = rand_poly()
    if rng.random() < 0.3:
        p = np.concatenate([[0.0] * rng.randint(1, 2), p])
    check("polyder", f"a=polyder({lit(row(p))})", {"a": row(oder(p))})
for _ in range(80):
    a_, b_ = rand_poly(4), rand_poly(4)
    prod = np.convolve(a_, b_)
    check("polyder-prod", f"a=polyder({lit(row(a_))},{lit(row(b_))})",
          {"a": row(oder(prod))})
    # quotient: (a'b - ab') / b^2, numerator aligned to common length
    t1 = np.convolve(oder(a_), b_)
    t2 = np.convolve(a_, oder(b_))
    L = max(len(t1), len(t2))
    num = np.pad(t1, (L - len(t1), 0)) - np.pad(t2, (L - len(t2), 0))
    while len(num) > 1 and num[0] == 0:
        num = num[1:]
    den = np.convolve(b_, b_)
    check("polyder-quot", f"[a,b]=polyder({lit(row(a_))},{lit(row(b_))})",
          {"a": row(num), "b": row(den)})

# ---------------------------------------------------------------- polyint
for _ in range(100):
    p = rand_poly()
    if rng.random() < 0.3:
        p = np.concatenate([[0.0], p])
    k = rng.choice([None, 0.0, 3.0, -2.5])
    n = len(p) - 1
    exp = np.concatenate([p / np.arange(n + 1, 0, -1), [k or 0.0]])
    src = (f"a=polyint({lit(row(p))})" if k is None
           else f"a=polyint({lit(row(p))},{k!r})")
    check("polyint", src, {"a": row(exp)})

# ------------------------------------------------------------------- conv
for _ in range(200):
    u = np.array([rng.randint(-4, 4) for _ in range(rng.randint(1, 6))], float)
    v = np.array([rng.randint(-4, 4) for _ in range(rng.randint(1, 6))], float)
    full = np.convolve(u, v)
    ou, ov = rng.random() < 0.4, rng.random() < 0.4
    ul = lit(col(u)) if ou else lit(row(u))
    vl = lit(col(v)) if ov else lit(row(v))
    shape = rng.choice(["full", "full", "same", "valid"])
    both_col = (ou or len(u) == 1) and (ov or len(v) == 1)
    if shape == "full":
        exp = col(full) if both_col else row(full)
        src = f"a=conv({ul},{vl})"
    elif shape == "same":
        start = len(v) // 2
        seg = full[start:start + len(u)]
        exp = col(seg) if ou else row(seg)
        src = f"a=conv({ul},{vl},'same')"
    else:
        ln = max(len(u) - len(v) + 1, 0)
        seg = full[len(v) - 1:len(v) - 1 + ln] if ln else np.array([])
        exp = (col(seg) if ou else row(seg)) if ln else np.zeros(
            (0, 1) if both_col else (1, 0))
        src = f"a=conv({ul},{vl},'valid')"
    check("conv-" + shape, src, {"a": exp})
check("conv-full", "a=conv([1 2;3 4],[1 1])", ("error",))

# ----------------------------------------------------------------- deconv
def odeconv(u, v):
    u = np.asarray(u, float).copy()
    v = np.asarray(v, float)
    while len(v) > 1 and v[0] == 0:
        v = v[1:]
    if len(u) < len(v):
        return np.array([0.0]), u
    q = np.zeros(len(u) - len(v) + 1)
    r = u.copy()
    for i in range(len(q)):
        q[i] = r[i] / v[0]
        r[i:i + len(v)] -= q[i] * v
    return q, r


for _ in range(160):
    v = rand_poly(4)
    if not np.any(v):
        v = np.array([1.0])
    q = rand_poly(4)
    u = np.convolve(v, q)
    if rng.random() < 0.6 and len(v) > 1:  # add remainder, deg < deg v
        rem = np.array([rng.randint(-3, 3) for _ in range(len(v) - 1)], float)
        u = u + np.pad(rem, (len(u) - len(rem), 0))
    if rng.random() < 0.2:
        v_in = np.concatenate([[0.0], v])
    else:
        v_in = v
    eq, er = odeconv(u, v_in)
    ul = lit(col(u)) if rng.random() < 0.3 else lit(row(u))
    check("deconv", f"[a,b]=deconv({ul},{lit(row(v_in))})",
          {"a": row(eq), "b": row(er)})
for _ in range(30):  # deg u < deg v
    u = rand_poly(2)
    v = rand_poly(5)
    if len(v) <= len(u):
        v = np.concatenate([[1.0], v, [0.0] * (len(u) - len(v) + 1)])
    eq, er = odeconv(u, v)
    check("deconv", f"[a,b]=deconv({lit(row(u))},{lit(row(v))})",
          {"a": row(eq), "b": row(er)})
check("deconv", "a=deconv([1 2],[0])", ("error",))
check("deconv", "a=deconv([1 2],[0 0])", ("error",))

# ---------------------------------------------------------------- polyfit
for _ in range(140):
    n = rng.randint(3, 9)
    deg = rng.randint(0, min(4, n - 1))
    xs = np.sort(nrng.uniform(-3, 3, size=n))
    ys = nrng.uniform(-5, 5, size=n)
    exp = np.polyfit(xs, ys, deg)
    xl = lit(col(xs)) if rng.random() < 0.3 else lit(row(xs))
    yl = lit(col(ys)) if rng.random() < 0.3 else lit(row(ys))
    check("polyfit", f"a=polyfit({xl},{yl},{deg})", {"a": row(exp)}, tol=1e-6)
    resid = ys - np.polyval(exp, xs)
    src = (f"[p,s,mu]=polyfit({lit(row(xs))},{lit(row(ys))},{deg});"
           f"a=s.df;b=s.normr;c=mu")
    mu = np.array([[np.mean(xs)], [np.std(xs, ddof=1)]])
    check("polyfit-S-mu", src,
          {"a": np.array([[float(n - deg - 1)]]),
           "b": np.array([[np.linalg.norm(resid)]]), "c": mu}, tol=1e-6)
check("polyfit", "a=polyfit([0 1 2],[1 2 3],-1)", ("error",))
check("polyfit", "a=polyfit([0 1 2],[1 2],1)", ("error",))
check("polyfit", "a=polyfit([0 1 2],[1 2 3],1.5)", ("error",))

# ---------------------------------------------------------------- residue
for _ in range(90):
    npoles = rng.randint(1, 4)
    poles = np.array(rng.sample(range(-5, 6), npoles), dtype=float)
    res = np.array([rng.randint(-4, 4) or 2 for _ in range(npoles)], float)
    k = np.array([rng.randint(-3, 3)], float) if rng.random() < 0.4 \
        else np.zeros(0)
    # build b/a from partial fractions independently
    a_den = np.poly(poles)
    b_num = np.zeros(len(a_den) - 1)
    for i in range(npoles):
        others = np.delete(poles, i)
        term = np.poly(others) if len(others) else np.array([1.0])
        b_num = b_num + res[i] * np.pad(term, (len(b_num) - len(term), 0))
    if len(k):
        b_num = np.convolve(k, a_den) + np.pad(b_num, (1, 0))
    # compare sorted by pole via in-source sort of real poles
    src = (f"[r,p,kk]=residue({lit(row(b_num))},{lit(row(a_den))});"
           f"[ps,idx]=sort(p);a=r(idx);b=ps;c=kk")
    order = np.argsort(poles)
    check("residue", src,
          {"a": col(res[order]), "b": col(poles[order]),
           "c": row(k) if len(k) else np.zeros((0, 0))}, tol=1e-6)
    # inverse: residue(r,p,k) -> [b,a]
    src = (f"[a,b]=residue({lit(col(res))},{lit(col(poles))},"
           f"{lit(row(k)) if len(k) else '[]'})")
    check("residue-inv", src, {"a": row(b_num), "b": row(a_den)}, tol=1e-6)
# repeated poles: b/a with (s-p)^m, terms r1/(s-p)+r2/(s-p)^2+...
for _ in range(40):
    p0 = float(rng.randint(-3, 3))
    m = rng.randint(2, 3)
    res = np.array([rng.randint(-4, 4) or 1 for _ in range(m)], float)
    a_den = np.poly([p0] * m)
    b_num = np.zeros(m)
    for i in range(m):  # res[i] multiplies 1/(s-p)^(i+1)
        term = np.poly([p0] * (m - 1 - i)) if m - 1 - i > 0 else np.array([1.0])
        b_num = b_num + res[i] * np.pad(term, (len(b_num) - len(term), 0))
    src = f"[a,b,c]=residue({lit(row(b_num))},{lit(row(a_den))})"
    check("residue-repeated", src,
          {"a": col(res), "b": col([p0] * m), "c": np.zeros((0, 0))},
          tol=1e-6)

# --------------------------------------------------------------- polyvalm
for _ in range(70):
    n = rng.randint(1, 3)
    X = np.array([[rng.randint(-2, 2) for _ in range(n)] for _ in range(n)],
                 dtype=float)
    p = rand_poly(4)
    exp = np.zeros((n, n))
    for c in p:
        exp = exp @ X + c * np.eye(n)
    check("polyvalm", f"a=polyvalm({lit(row(p))},{lit(X)})", {"a": exp})
check("polyvalm", "a=polyvalm([1 1],[1 2 3;4 5 6])", ("error",))

# ------------------------------------------------------------------ probes
for src, note in [
    ("a=polyval([],3)", "empty p polyval"),
    ("a=roots([])", "empty p roots"),
    ("a=polyder([])", "empty p polyder"),
    ("a=polyint([])", "empty p polyint"),
    ("a=polyvalm([],[1 0;0 1])", "empty p polyvalm"),
    ("a=polyval([0 1],Inf)", "leading zero at Inf"),
    ("a=polyval([1 0],Inf)", "x at Inf"),
    ("a=roots([1 NaN 1])", "NaN coefficient roots"),
    ("a=polyfit([0 1],[1 2],5)", "degree >= points"),
    ("a=conv([1 2],[])", "conv empty"),
    ("a=conv([],[1 2],'same')", "conv empty same"),
    ("[p,s]=polyfit([0 1 2 3],[1 2 2 4],1);[a,b]=polyval(p,[1 2],s)",
     "delta shape"),
    ("a=deconv([0 1 2],[1 0 1])", "deconv leading-zero shorter u"),
    ("a=residue([1],[0 1])", "residue leading zero den"),
    ("a=conv([1;2;3],[1 1],'valid')", "conv valid u-column v-row orientation"),
    ("a=conv([1 2 3],[1;1],'valid')", "conv valid u-row v-column orientation"),
]:
    probe(src, note)

# ------------------------------------------------------------------ report
total = sum(c for c, _ in stats.values())
bad = sum(b for _, b in stats.values())
print(f"seed={SEED} cases={total} mismatches={bad}")
for section in sorted(stats):
    c, b = stats[section]
    print(f"  {section}: {c} cases, {b} mismatches")
_shown = {}
for section, src, exp, got in mismatches:
    if _shown.get(section, 0) >= 4:
        continue
    _shown[section] = _shown.get(section, 0) + 1
    print("MISMATCH", section, src)
    print("   expected:", exp)
    print("   got:     ", got)
print("probes (unverified, not counted):")
for src, note, got in unverified:
    print("  ", note, "|", src, "=>", got)
