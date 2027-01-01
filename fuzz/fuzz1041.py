#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1041 differential fuzzer: extrema family (Lane 2).

Family: min / max / bounds / mink / maxk.  Not previously fuzzed as a
family (recent lanes: sort+NaN 1002, cumulative 1007, set ops 1011,
strings 1016, polynomial 1021, logical/bitwise 1026, indexing/find
1031, descriptive statistics 1036).

Oracle: documented MATLAB semantics (MathWorks reference pages for
min/max/bounds/mink/maxk) computed independently in Python/NumPy:
  - default dim = first nonsingleton dimension; dim/vecdim/'all'
    collapse the named dimensions; [M,I] index is the subscript along
    dim, but the LINEAR index for vecdim/'all'; ties -> first index;
    dim beyond ndims returns A with I = ones.
  - NaN omitted by default ('omitnan'); 'includenan' propagates NaN.
    All-NaN slice -> NaN (index of an all-NaN slice not asserted).
  - complex values compare by magnitude, ties by phase angle in
    (-pi, pi]: min takes smallest magnitude then smallest phase,
    max largest magnitude then largest phase.
  - min(A,B)/max(A,B) elementwise with scalar/row/column expansion;
    a NaN on one side yields the other side, NaN on both yields NaN.
  - bounds: [lower,upper] along dim (default first nonsingleton) or
    'all'; NaN omitted by default.
  - mink/maxk: k smallest/largest along dim (default first
    nonsingleton), sorted ascending/descending, [B,I] subscripts
    along dim, ties keep the smaller index first; k must be a
    positive integer; k >= the slice length sorts the
    whole slice (MathWorks mink/maxk reference; step 1510
    corrected the earlier oracle, which expected an error).
  - logical input keeps logical class; min([]) is [] (0x0).
Deliberately not asserted (oracle not certain enough to pin a defect):
index of an all-NaN slice, NaN inside mink/maxk, bounds vecdim and
bounds nanflag syntax, min(A,'includenan') without the [] placeholder,
empty non-[] shapes such as zeros(0,3).
Limitation, stated plainly: Octave is not available to this lane, so
there is no Octave oracle; the reference is the documented MATLAB
semantics above plus independent NumPy computation.  Seed fixed.
Exit code 1 if any mismatch.
"""
import math
import sys

import numpy as np

import mr

rng = np.random.default_rng(10411041)
cases = 0
mismatch = {}
examples = {}


def record(cls, src, exp, got):
    mismatch[cls] = mismatch.get(cls, 0) + 1
    examples.setdefault(cls, [])
    if len(examples[cls]) < 3:
        examples[cls].append((src, exp, got))


def arr_equal(got, exp):
    got = np.asarray(got, dtype=complex)
    exp = np.asarray(exp, dtype=complex)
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
    except Exception as exc:
        record(cls, src, np.asarray(expected), f"ERROR {type(exc).__name__}: {exc}")
        return
    if not arr_equal(got, expected):
        record(cls, src, np.asarray(expected), np.asarray(got))


def check_multi(cls, src, expected):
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
    except Exception:
        return
    record(cls, src, "ERROR", "no error raised")


def fmt_val(v):
    if isinstance(v, complex):
        return f"({v.real:g}{v.imag:+g}i)"
    if math.isnan(v):
        return "NaN"
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    return f"{v:g}"


def fmt_mat(A):
    A = np.asarray(A)
    if A.size == 0:
        return "[]"
    rows = [" ".join(fmt_val(v) for v in row) for row in np.atleast_2d(A)]
    return "[" + "; ".join(rows) + "]"


POOL = [-3.0, -1.5, -1.0, 0.0, 0.5, 1.0, 1.0, 2.0, 2.0, 3.0, 4.5,
        np.nan, np.inf, -np.inf]


def rand_mat(maxr=4, maxc=5, pool=POOL):
    r = int(rng.integers(1, maxr + 1))
    c = int(rng.integers(1, maxc + 1))
    if rng.random() < 0.25:
        r = 1
    if rng.random() < 0.2:
        c = 1
    idx = rng.integers(0, len(pool), size=(r, c))
    return np.array(pool, dtype=float)[idx]


def first_nonsingleton(A):
    for d, s in enumerate(A.shape):
        if s != 1:
            return d
    return 0


def extreme(A, axis, want_min, includenan=False):
    """(values, 1-based index along axis) with MATLAB NaN/complex rules."""
    A = np.asarray(A)
    moved = np.moveaxis(A, axis, 0)
    rest = moved.shape[1:]
    flat = moved.reshape(moved.shape[0], -1)
    vals = np.empty(flat.shape[1], dtype=complex if np.iscomplexobj(A) else float)
    idxs = np.empty(flat.shape[1], dtype=float)
    for j in range(flat.shape[1]):
        col = flat[:, j]
        if includenan and np.any(np.isnan(np.real(col))):
            vals[j] = np.nan
            idxs[j] = int(np.argmax(np.isnan(np.real(col)))) + 1
            continue
        keep = ~np.isnan(np.real(col))
        if not np.any(keep):
            vals[j] = np.nan
            idxs[j] = 1
            continue
        cand = np.where(keep)[0]
        if np.iscomplexobj(A):
            keys = [(abs(col[i]), np.angle(col[i])) for i in cand]
        else:
            keys = [(float(col[i]),) for i in cand]
        best = min(range(len(cand)), key=lambda t: keys[t]) if want_min \
            else max(range(len(cand)), key=lambda t: keys[t])
        # ties in key -> first index: min/max above keep first on ties
        # only for min; rebuild for max to also keep first.
        if not want_min:
            top = max(keys)
            best = keys.index(top)
        vals[j] = col[cand[best]]
        idxs[j] = cand[best] + 1
    out_shape = (1,) + rest
    return (np.moveaxis(vals.reshape(out_shape), 0, axis),
            np.moveaxis(idxs.reshape(out_shape), 0, axis))


# ---- 1. default dim, value + index -------------------------------------
for t in range(220):
    A = rand_mat()
    fn = "min" if t % 2 == 0 else "max"
    axis = first_nonsingleton(A)
    vals, idxs = extreme(A, axis, fn == "min")
    src = f"[y,ii] = {fn}({fmt_mat(A)})"
    # index of an all-NaN slice is not asserted: mask those slices by
    # checking value only when any slice is all-NaN
    moved = np.moveaxis(A, axis, 0)
    if np.any(np.all(np.isnan(moved), axis=0)):
        check("default", f"y = {fn}({fmt_mat(A)})", vals)
    else:
        check_multi("default", src, {"y": vals, "ii": idxs})

# ---- 2. explicit dim 1/2/3/5 -------------------------------------------
for t in range(220):
    A = rand_mat()
    fn = "min" if t % 2 else "max"
    dim = int(rng.choice([1, 2, 3, 5]))
    if dim <= 2:
        vals, idxs = extreme(A, dim - 1, fn == "min")
    else:  # dim beyond ndims: A unchanged, I = ones
        vals, idxs = A.astype(float), np.ones_like(A, dtype=float)
    moved = np.moveaxis(A, dim - 1, 0) if dim <= 2 else None
    if moved is not None and np.any(np.all(np.isnan(moved), axis=0)):
        check("dim", f"y = {fn}({fmt_mat(A)}, [], {dim})", vals)
    else:
        check_multi("dim", f"[y,ii] = {fn}({fmt_mat(A)}, [], {dim})",
                    {"y": vals, "ii": idxs})

# ---- 3. vecdim / 'all' with linear index --------------------------------
for t in range(160):
    A = rand_mat()
    fn = "min" if t % 2 == 0 else "max"
    vals, _ = extreme(A.reshape(-1, 1), 0, fn == "min")
    flat = A.ravel(order="F")
    if np.all(np.isnan(flat)):
        lin = None
    else:
        cand = np.where(~np.isnan(flat))[0]
        pick = cand[np.argmin(flat[cand])] if fn == "min" \
            else cand[np.argmax(flat[cand])]
        lin = float(pick + 1)
    form = rng.choice(["'all'", "[1 2]", "[2 1]"])
    if lin is None:
        check("vecdim-all", f"y = {fn}({fmt_mat(A)}, [], {form})", vals)
    else:
        check_multi("vecdim-all",
                    f"[y,ii] = {fn}({fmt_mat(A)}, [], {form})",
                    {"y": vals, "ii": np.array([[lin]])})

# single-dimension vecdim keeps the other dimension
for t in range(40):
    A = rand_mat()
    fn = "max" if t % 2 else "min"
    dim = int(rng.choice([1, 2]))
    vals, idxs = extreme(A, dim - 1, fn == "min")
    moved = np.moveaxis(A, dim - 1, 0)
    if np.any(np.all(np.isnan(moved), axis=0)):
        check("vecdim1", f"y = {fn}({fmt_mat(A)}, [], [{dim}])", vals)
    else:
        check_multi("vecdim1", f"[y,ii] = {fn}({fmt_mat(A)}, [], [{dim}])",
                    {"y": vals, "ii": idxs})

# ---- 4. nanflag ----------------------------------------------------------
for t in range(140):
    A = rand_mat()
    fn = "min" if t % 2 == 0 else "max"
    flag = rng.choice(["'includenan'", "'omitnan'"])
    dim = int(rng.choice([1, 2]))
    vals, _ = extreme(A, dim - 1, fn == "min",
                      includenan=(flag == "'includenan'"))
    check("nanflag", f"y = {fn}({fmt_mat(A)}, [], {dim}, {flag})", vals)
for t in range(40):
    A = rand_mat()
    fn = "max" if t % 2 else "min"
    flag = rng.choice(["'includenan'", "'omitnan'"])
    vals, _ = extreme(A.reshape(-1, 1), 0, fn == "min",
                      includenan=(flag == "'includenan'"))
    check("nanflag-all", f"y = {fn}({fmt_mat(A)}, [], 'all', {flag})", vals)

# ---- 5. elementwise min(A,B) / max(A,B) ---------------------------------
for t in range(170):
    A = rand_mat(3, 4)
    shape = rng.choice(["same", "scalar", "row", "col"])
    if shape == "same":
        B = rand_mat(3, 4)
        B = np.resize(B, A.shape)
        bsrc = fmt_mat(B)
    elif shape == "scalar":
        B = float(rng.choice(POOL))
        bsrc = fmt_val(B)
    elif shape == "row":
        B = np.array(POOL, dtype=float)[
            rng.integers(0, len(POOL), size=(1, A.shape[1]))]
        bsrc = fmt_mat(B)
    else:
        B = np.array(POOL, dtype=float)[
            rng.integers(0, len(POOL), size=(A.shape[0], 1))]
        bsrc = fmt_mat(B)
    fn = "min" if t % 2 == 0 else "max"
    Ab, Bb = np.broadcast_arrays(A, np.asarray(B, dtype=float))
    exp = np.where(np.isnan(Ab), Bb,
                   np.where(np.isnan(Bb), Ab,
                            np.minimum(Ab, Bb) if fn == "min"
                            else np.maximum(Ab, Bb)))
    check("elementwise", f"y = {fn}({fmt_mat(A)}, {bsrc})", exp)

# complex elementwise: magnitude, then phase
CPOOL = [1 + 0j, -1 + 0j, 0 + 1j, 0 - 1j, 1 + 1j, 1 - 1j, -1 + 1j,
         -1 - 1j, 2 + 0j, 0 + 2j, 3 + 4j, -3 - 4j, 0j]
for t in range(50):
    a = CPOOL[int(rng.integers(0, len(CPOOL)))]
    b = CPOOL[int(rng.integers(0, len(CPOOL)))]
    fn = "min" if t % 2 == 0 else "max"
    ka, kb = (abs(a), np.angle(a)), (abs(b), np.angle(b))
    exp = a if (ka <= kb) == (fn == "min") else b
    if ka == kb:
        exp = a
    check("elementwise-complex",
          f"y = {fn}({fmt_val(a)}, {fmt_val(b)})", np.array([[exp]]))

# ---- 6. complex slices ----------------------------------------------------
for t in range(130):
    r = int(rng.integers(1, 4))
    c = int(rng.integers(1, 5))
    if rng.random() < 0.3:
        r = 1
    A = np.array(CPOOL, dtype=complex)[
        rng.integers(0, len(CPOOL), size=(r, c))]
    fn = "min" if t % 2 == 0 else "max"
    dim = int(rng.choice([1, 2]))
    vals, idxs = extreme(A, dim - 1, fn == "min")
    check_multi("complex", f"[y,ii] = {fn}({fmt_mat(A)}, [], {dim})",
                {"y": vals, "ii": idxs})

# ---- 7. bounds -------------------------------------------------------------
for t in range(110):
    A = rand_mat()
    form = rng.choice(["default", "dim1", "dim2", "all"])
    if form == "default":
        axis = first_nonsingleton(A)
        src = f"[lo,hi] = bounds({fmt_mat(A)})"
    elif form == "all":
        lo, _ = extreme(A.reshape(-1, 1), 0, True)
        hi, _ = extreme(A.reshape(-1, 1), 0, False)
        check_multi("bounds", f"[lo,hi] = bounds({fmt_mat(A)}, 'all')",
                    {"lo": lo, "hi": hi})
        continue
    else:
        axis = int(form[-1]) - 1
        src = f"[lo,hi] = bounds({fmt_mat(A)}, {axis + 1})"
    lo, _ = extreme(A, axis, True)
    hi, _ = extreme(A, axis, False)
    check_multi("bounds", src, {"lo": lo, "hi": hi})

# ---- 8. mink / maxk ---------------------------------------------------------
FINITE = [v for v in POOL if not math.isnan(v)]
for t in range(170):
    A = rand_mat(pool=FINITE)
    fn = "mink" if t % 2 == 0 else "maxk"
    form = rng.choice(["default", "dim1", "dim2"])
    if form == "default":
        axis = first_nonsingleton(A)
        dimsrc = ""
    else:
        axis = int(form[-1]) - 1
        dimsrc = f", {axis + 1}"
    n = A.shape[axis]
    k = int(rng.integers(1, n + 1))
    moved = np.moveaxis(A, axis, 0)
    rest = moved.shape[1:]
    flat = moved.reshape(n, -1)
    bvals = np.empty((k, flat.shape[1]))
    bidx = np.empty((k, flat.shape[1]))
    for j in range(flat.shape[1]):
        col = flat[:, j]
        order = sorted(range(n),
                       key=lambda i: (col[i], i) if fn == "mink"
                       else (-col[i], i))
        # -inf/inf in key: -(-inf)=inf fine; NaN excluded from pool
        pick = order[:k]
        bvals[:, j] = col[pick]
        bidx[:, j] = [p + 1 for p in pick]
    exp_b = np.moveaxis(bvals.reshape((k,) + rest), 0, axis)
    exp_i = np.moveaxis(bidx.reshape((k,) + rest), 0, axis)
    check_multi("mink-maxk", f"[y,ii] = {fn}({fmt_mat(A)}, {k}{dimsrc})",
                {"y": exp_b, "ii": exp_i})

# complex mink/maxk by magnitude then phase
for t in range(40):
    n = int(rng.integers(2, 7))
    A = np.array(CPOOL, dtype=complex)[rng.integers(0, len(CPOOL), size=(1, n))]
    fn = "mink" if t % 2 == 0 else "maxk"
    k = int(rng.integers(1, n + 1))
    col = A.ravel()
    order = sorted(range(n),
                   key=lambda i: ((abs(col[i]), np.angle(col[i]), i)
                                  if fn == "mink" else
                                  (-abs(col[i]), -np.angle(col[i]), i)))
    pick = order[:k]
    check_multi("mink-maxk-complex",
                f"[y,ii] = {fn}({fmt_mat(A)}, {k})",
                {"y": col[pick].reshape(1, -1),
                 "ii": np.array([[p + 1 for p in pick]], dtype=float)})

# ---- 9. logical class, empty, scalar ---------------------------------------
for t in range(40):
    r = int(rng.integers(1, 4))
    c = int(rng.integers(1, 5))
    A = rng.random((r, c)) < 0.5
    fn = "min" if t % 2 == 0 else "max"
    lit = "[" + "; ".join(" ".join("true" if v else "false" for v in row)
                           for row in A) + "]"
    axis = first_nonsingleton(A)
    exp = np.min(A, axis=axis, keepdims=True) if fn == "min" \
        else np.max(A, axis=axis, keepdims=True)
    cases += 1
    try:
        got = mr.run_source(f"y = {fn}({lit})").env["y"]
    except Exception as exc:
        record("logical", f"y = {fn}({lit})", exp,
               f"ERROR {type(exc).__name__}: {exc}")
        continue
    if np.asarray(got).dtype != bool or not arr_equal(got, exp.astype(float)):
        record("logical", f"y = {fn}({lit})", exp,
               f"{np.asarray(got)} dtype={np.asarray(got).dtype}")

check("empty", "y = min([])", np.empty((0, 0)))
check("empty", "y = max([])", np.empty((0, 0)))
check("scalar", "y = min(7)", np.array([[7.0]]))
check_multi("scalar", "[y,ii] = max(-2)", {"y": np.array([[-2.0]]),
                                           "ii": np.array([[1.0]])})

# k past the extent sorts the whole slice (documented, step 1510)
check_multi("mink-maxk", "[y,ii] = maxk([3 1 2], 4)",
            {"y": np.array([[3.0, 2.0, 1.0]]),
             "ii": np.array([[1.0, 3.0, 2.0]])})
check_multi("mink-maxk", "[y,ii] = mink([3 1; 2 4], 3, 1)",
            {"y": np.array([[2.0, 1.0], [3.0, 4.0]]),
             "ii": np.array([[2.0, 1.0], [1.0, 2.0]])})

# ---- 10. documented errors ---------------------------------------------------
for src in [
    "y = min([3 1], [], 0)",
    "y = min([3 1], [], -1)",
    "y = max([3 1], [], 1.5)",
    "y = min([3 1], [], [1 0])",
    "y = min([3 1], [], [1 1.5])",
    "y = min([3 1], [], 1, 'foo')",
    "y = max([3 1], [], 'all', 'foo')",
    "y = mink([3 1 2], 0)",
    "y = mink([3 1 2], -1)",
    "y = mink([3 1 2], 1.5)",
    "y = bounds([3 1], 0)",
    "y = bounds([3 1], 'foo')",
]:
    check_error("errors", src)

print(f"cases={cases} mismatches={sum(mismatch.values())}")
for cls in sorted(mismatch):
    print(f"  {cls}: {mismatch[cls]}")
    for src, exp, got in examples[cls]:
        print(f"    src: {src}")
        print(f"    exp: {exp}")
        print(f"    got: {got}")
sys.exit(1 if mismatch else 0)
