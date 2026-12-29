#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1011 differential fuzzer: set operations (Lane 2).

Family: unique / ismember / intersect / union / setdiff / setxor with
NaN / Inf / -0 / strings / stability and 'stable' / 'sorted' / 'rows'
(plus 'first' / 'last' / 'legacy' / TreatMissingAsDistinct).

Oracles (independent of the implementation):
  1. Documented MATLAB semantics computed in Python below: NaN is
     distinct in unique/union/setdiff/setxor (each NaN kept), never a
     member in ismember/intersect; -0 == 0; Locb is the LOWEST index
     ('legacy' the highest); ia/ic/ib are column vectors of first
     occurrences ('legacy': row vectors, last occurrence; legacy union
     sources common elements from B); C is a row vector iff the input
     (unique/setdiff: A; intersect/union/setxor: both A and B) is a row
     vector, else a column; complex sorts by magnitude then phase;
     'rows' treats a row containing NaN as distinct from every row.
  2. GNU Octave 8.4.0 on this machine, batch oracle for random numeric
     cases, EXCLUDING the known Octave/MATLAB divergences verified in
     this step: ismember Locb (Octave: highest; MATLAB: lowest),
     setdiff/intersect/setxor orientation with an empty operand,
     unique(zeros(1,0)) shape, sign of a representative zero, empty
     index-vector shape, unique(...,'stable') ic (Octave returns []),
     and legacy
     (Octave legacy is used only as the MATLAB-pre-R2012b witness in
     the fixed defect section).

Known defect triggers are excluded from the random sections and counted
exactly in the 'defects' section:
  D1 cellstr result always column (row orientation lost)
  D2 setdiff orientation follows the both-row rule, not the A-row rule
  D3 numeric class not preserved (single/int8/... -> double)
  D4 sparse input rejected
  D5 option names case-insensitive ('Stable' accepted; MATLAB errors)
  D6 legacy union sources common elements from A, not B
"""
import cmath
import math
import random
import shutil
import subprocess
import tempfile

import numpy as np

import mr

SEED = 10111011
rng = random.Random(SEED)
stats = {}
mismatches = []


def rec(section, cases, elems, bad):
    c, e, b = stats.get(section, (0, 0, 0))
    stats[section] = (c + cases, e + elems, b + bad)


def run(src):
    return mr.run_source(src).env


# ---------- documented-MATLAB oracle (numeric, element mode) ----------

def key(v):
    """Identity key; NaN handled by callers (never equal)."""
    if isinstance(v, str):
        return ("str", v)
    if isinstance(v, complex):
        return (v.real + 0.0, v.imag + 0.0)
    return v + 0.0  # -0.0 -> 0.0


def is_nan(v):
    return isinstance(v, complex) and (math.isnan(v.real) or math.isnan(v.imag)) \
        or isinstance(v, float) and math.isnan(v)


def sort_key(v):
    if isinstance(v, str):
        return (0, v, 0.0)
    if isinstance(v, complex):
        if is_nan(v):
            return (1, 0.0, 0.0)
        return (0, abs(v), cmath.phase(v))
    if math.isnan(v):
        return (1, 0.0, 0.0)
    return (0, v, 0.0)


def groups(vals, merge_nan=False):
    """[(representative_value, [0-based indices])] in first-appearance
    order; each NaN its own group unless merge_nan."""
    out, seen = [], {}
    for i, v in enumerate(vals):
        if is_nan(v) and not merge_nan:
            out.append((v, [i], [v]))
        else:
            k = ("nan",) if is_nan(v) else key(v)
            if k in seen:
                out[seen[k]][1].append(i)
                out[seen[k]][2].append(v)
            else:
                seen[k] = len(out)
                out.append((v, [i], [v]))
    return out


def ordered(gs, order):
    return gs if order == "stable" else sorted(gs, key=lambda g: sort_key(g[0]))


def orient(vals, row):
    """Expected (shape, flat column-major values) for a result vector."""
    n = len(vals)
    if n == 0:
        return ((1, 0) if row else (0, 1)), []
    return ((1, n) if row else (n, 1)), list(vals)


def is_row(shape):
    return shape[0] == 1  # 1x0 and 1x1 are row vectors in MATLAB


def oracle_unique(a, shape, order="sorted", occ="first", legacy=False,
                  merge_nan=False):
    gs = ordered(groups(a, merge_nan), "sorted" if legacy else order)
    pick = -1 if (legacy or occ == "last") else 0
    c = [g[2][pick] for g in gs]
    ia = [g[1][pick] + 1 for g in gs]
    ic = [0] * len(a)
    for j, g in enumerate(gs):
        for i in g[1]:
            ic[i] = j + 1
    cshape, cvals = orient(c, is_row(shape))
    if len(a) == 0 and shape == (0, 0):
        cshape = (0, 0)
    vec = (lambda v: ((1, len(v)), v)) if legacy else \
        (lambda v: (((len(v), 1) if v else (0, 1)), v))
    return {"x": (cshape, cvals), "ia": vec(ia), "ic": vec(ic)}


def _member_groups(a, b):
    """Groups of a split by membership in b (NaN never a member)."""
    bkeys = {key(v) for v in b if not is_nan(v)}
    return [(g, (not is_nan(g[0])) and key(g[0]) in bkeys)
            for g in groups(a)]


def oracle_binary(op, a, ashape, b, bshape, order="sorted", legacy=False):
    if legacy:
        order = "sorted"
    ga = _member_groups(a, b)
    gb = _member_groups(b, a)
    pick = -1 if legacy else 0
    if op == "intersect":
        brow = {key(g[0]): g for g, m in gb if m}
        gs = ordered([g for g, m in ga if m], order)
        ia = [g[1][pick] + 1 for g in gs]
        ib = [brow[key(g[0])][1][pick] + 1 for g in gs]
        c = [g[2][pick] for g in gs]
        row = is_row(ashape) and is_row(bshape)
        out = {"x": orient(c, row)}
        if ashape == (0, 0) and bshape == (0, 0):
            out["x"] = ((0, 0), [])
        vec = (lambda v: ((1, len(v)), v)) if legacy else \
            (lambda v: (((len(v), 1) if v else (0, 1)), v))
        out["ia"], out["ib"] = vec(ia), vec(ib)
        return out
    if op == "setdiff":
        gs = ordered([g for g, m in ga if not m], order)
        c = [g[2][pick] for g in gs]
        ia = [g[1][pick] + 1 for g in gs]
        vec = (lambda v: ((1, len(v)), v)) if legacy else \
            (lambda v: (((len(v), 1) if v else (0, 1)), v))
        x = ((0, 0), []) if ashape == (0, 0) and bshape == (0, 0) \
            else orient(c, is_row(ashape))
        return {"x": x, "ia": vec(ia)}
    if op == "union":
        if legacy:
            # Pre-R2012b: common elements sourced from B, A-only from A.
            a_only = [g for g, m in ga if not m]
            b_all = [g for g, m in gb]
            ia = [g[1][-1] + 1 for g in ordered(a_only, "sorted")]
            ib = [g[1][-1] + 1 for g in ordered(b_all, "sorted")]
            c = [g[2][-1] for g in ordered(a_only + b_all, "sorted")]
            row = is_row(ashape) and is_row(bshape)
            return {"x": orient(c, row), "ia": ((1, len(ia)), ia),
                    "ib": ((1, len(ib)), ib)}
        a_part = [g for g, m in ga]
        b_part = [g for g, m in gb if not m]
        if order == "stable":
            gs = [(g, "a") for g in a_part] + [(g, "b") for g in b_part]
        else:
            gs = sorted([(g, "a") for g in a_part] +
                        [(g, "b") for g in b_part],
                        key=lambda s: sort_key(s[0][0]))
        c = [g[2][0] for g, _ in gs]
        ia = [g[1][0] + 1 for g, s in gs if s == "a"]
        ib = [g[1][0] + 1 for g, s in gs if s == "b"]
        row = is_row(ashape) and is_row(bshape)
        vec = lambda v: (((len(v), 1) if v else (0, 1)), v)  # noqa: E731
        out = {"x": orient(c, row), "ia": vec(ia), "ib": vec(ib)}
        if ashape == (0, 0) and bshape == (0, 0):
            out["x"] = ((0, 0), [])
        return out
    if op == "setxor":
        a_part = [g for g, m in ga if not m]
        b_part = [g for g, m in gb if not m]
        if order == "stable":
            gs = [(g, "a") for g in a_part] + [(g, "b") for g in b_part]
        else:
            gs = sorted([(g, "a") for g in a_part] +
                        [(g, "b") for g in b_part],
                        key=lambda s: sort_key(s[0][0]))
        c = [g[2][pick] for g, _ in gs]
        ia = [g[1][pick] + 1 for g, s in gs if s == "a"]
        ib = [g[1][pick] + 1 for g, s in gs if s == "b"]
        row = is_row(ashape) and is_row(bshape)
        vec = (lambda v: ((1, len(v)), v)) if legacy else \
            (lambda v: (((len(v), 1) if v else (0, 1)), v))
        out = {"x": orient(c, row), "ia": vec(ia), "ib": vec(ib)}
        if ashape == (0, 0) and bshape == (0, 0):
            out["x"] = ((0, 0), [])
        return out
    raise ValueError(op)


def oracle_ismember(a, ashape, b, legacy=False):
    lia, loc = [], []
    for v in a:
        hits = [j + 1 for j, w in enumerate(b)
                if not is_nan(v) and not is_nan(w) and key(v) == key(w)]
        lia.append(bool(hits))
        loc.append((hits[-1] if legacy else hits[0]) if hits else 0)
    return {"x": (ashape, lia), "loc": (ashape, loc)}


# ---------- rows oracle ----------

def row_key(row):
    return tuple(key(v) for v in row)


def row_has_nan(row):
    return any(is_nan(v) for v in row)


def row_sort_key(row):
    return tuple(sort_key(v) for v in row)


def row_groups(rows):
    out, seen = [], {}
    for i, r in enumerate(rows):
        if row_has_nan(r):
            out.append((r, [i]))
        elif row_key(r) in seen:
            out[seen[row_key(r)]][1].append(i)
        else:
            seen[row_key(r)] = len(out)
            out.append((r, [i]))
    return out


def oracle_rows(op, arows, brows=None, order="sorted"):
    def ord_gs(gs):
        return gs if order == "stable" else \
            sorted(gs, key=lambda g: row_sort_key(g[0]))

    def flat(rows):
        if not rows:
            return []
        return [rows[i][j] for j in range(len(rows[0]))
                for i in range(len(rows))]  # column-major

    def mat(rows, ncols):
        return ((len(rows), ncols), flat(rows))

    ncols = len(arows[0]) if arows else (len(brows[0]) if brows else 0)
    vec = lambda v: (((len(v), 1) if v else (0, 1)), v)  # noqa: E731
    if op == "unique":
        gs = ord_gs(row_groups(arows))
        ic = [0] * len(arows)
        for j, g in enumerate(gs):
            for i in g[1]:
                ic[i] = j + 1
        return {"x": mat([g[0] for g in gs], ncols),
                "ia": vec([g[1][0] + 1 for g in gs]), "ic": vec(ic)}
    bkeys = {row_key(r) for r in brows if not row_has_nan(r)}
    akeys = {row_key(r) for r in arows if not row_has_nan(r)}

    def in_b(g):
        return not row_has_nan(g[0]) and row_key(g[0]) in bkeys

    def in_a(g):
        return not row_has_nan(g[0]) and row_key(g[0]) in akeys

    if op == "ismember":
        lia, loc = [], []
        for r in arows:
            hits = [j + 1 for j, w in enumerate(brows)
                    if not row_has_nan(r) and not row_has_nan(w)
                    and row_key(r) == row_key(w)]
            lia.append(bool(hits))
            loc.append(hits[0] if hits else 0)
        return {"x": ((len(arows), 1), lia), "loc": ((len(arows), 1), loc)}
    if op == "intersect":
        gs = ord_gs([g for g in row_groups(arows) if in_b(g)])
        brow = {row_key(g[0]): g for g in row_groups(brows) if in_a(g)}
        return {"x": mat([g[0] for g in gs], ncols),
                "ia": vec([g[1][0] + 1 for g in gs]),
                "ib": vec([brow[row_key(g[0])][1][0] + 1 for g in gs])}
    if op == "setdiff":
        gs = ord_gs([g for g in row_groups(arows) if not in_b(g)])
        return {"x": mat([g[0] for g in gs], ncols),
                "ia": vec([g[1][0] + 1 for g in gs])}
    if op == "union":
        a_part = row_groups(arows)
        b_part = [g for g in row_groups(brows) if not in_a(g)]
        gs = ([(g, "a") for g in a_part] + [(g, "b") for g in b_part]
              if order == "stable" else
              sorted([(g, "a") for g in a_part] +
                     [(g, "b") for g in b_part],
                     key=lambda s: row_sort_key(s[0][0])))
        return {"x": mat([g[0] for g, _ in gs], ncols),
                "ia": vec([g[1][0] + 1 for g, s in gs if s == "a"]),
                "ib": vec([g[1][0] + 1 for g, s in gs if s == "b"])}
    if op == "setxor":
        a_part = [g for g in row_groups(arows) if not in_b(g)]
        b_part = [g for g in row_groups(brows) if not in_a(g)]
        gs = ([(g, "a") for g in a_part] + [(g, "b") for g in b_part]
              if order == "stable" else
              sorted([(g, "a") for g in a_part] +
                     [(g, "b") for g in b_part],
                     key=lambda s: row_sort_key(s[0][0])))
        return {"x": mat([g[0] for g, _ in gs], ncols),
                "ia": vec([g[1][0] + 1 for g, s in gs if s == "a"]),
                "ib": vec([g[1][0] + 1 for g, s in gs if s == "b"])}
    raise ValueError(op)


# ---------- comparison ----------

def flat_of(v):
    """(shape, column-major flat list) for ndarray / cell / str results."""
    if isinstance(v, np.ndarray):
        return v.shape, list(v.flatten(order="F"))
    if isinstance(v, str):
        return (1, len(v)), list(v)
    # cell array object: repr-driven fallback handled by caller via size()
    return None, None


def vals_equal(got, exp, sign_strict=True):
    if len(got) != len(exp):
        return False
    for g, e in zip(got, exp):
        if isinstance(e, bool):
            if bool(g) != e:
                return False
        elif isinstance(e, str):
            if g != e:
                return False
        elif isinstance(e, complex) or isinstance(g, complex):
            g, e = complex(g), complex(e)
            if is_nan(e) or is_nan(g):
                if not (is_nan(e) and is_nan(g)):
                    return False
            elif g != e:
                return False
        elif isinstance(e, float) and math.isnan(e):
            if not (isinstance(g, float) and math.isnan(g)):
                return False
        elif float(g) != float(e):
            return False
        # sign of zero must match the representative occurrence
        if sign_strict and isinstance(e, float) and e == 0.0 and \
                math.copysign(1.0, float(g)) != math.copysign(1.0, e):
            return False
    return True


def check(section, src, expected, octave=False):
    """expected: {name: (shape, flat column-major values)}"""
    elems = sum(len(v[1]) for v in expected.values())
    try:
        env = run(src)
    except Exception as exc:  # noqa: BLE001
        rec(section, 1, elems, 1)
        mismatches.append((section, src, f"raised {exc}"))
        return False
    bad = []
    for name, (shape, vals) in expected.items():
        got = env.get(name)
        gshape, gvals = flat_of(got)
        # Octave divergences excluded here: sign of a representative
        # zero, and the shape of an empty index vector (MATLAB: 0x1).
        shape_ok = gshape == shape or (octave and not vals
                                        and name in ("ia", "ib", "ic", "loc")
                                        and gvals == [])
        if not shape_ok or gvals is None or \
                not vals_equal(gvals, vals, sign_strict=not octave):
            bad.append(f"{name}: got {gshape} {gvals} want {shape} {vals}")
    rec(section, 1, elems, 1 if bad else 0)
    if bad:
        mismatches.append((section, src, "; ".join(bad)))
    return not bad


def lit(vals, shape):
    """MATLAB literal for a flat column-major value list with shape."""
    def tok(v):
        if isinstance(v, complex):
            return f"({tok(v.real)}+{tok(v.imag)}i)" if v.imag >= 0 else \
                f"({tok(v.real)}-{tok(-v.imag)}i)"
        if math.isnan(v):
            return "NaN"
        if math.isinf(v):
            return "Inf" if v > 0 else "-Inf"
        if v == 0.0 and math.copysign(1.0, v) < 0:
            return "-0"
        return repr(float(v)) if v != int(v) else str(int(v))
    rows, cols = shape
    if rows == 0 and cols == 0:
        return "[]"
    if rows == 0:
        return f"zeros(0,{cols})"
    if cols == 0:
        return f"zeros({rows},0)"
    mat = [[vals[j * rows + i] for j in range(cols)] for i in range(rows)]
    return "[" + ";".join(" ".join(tok(v) for v in r) for r in mat) + "]"


POOL = [-2.0, -1.0, -0.0, 0.0, 1.0, 2.0, 3.0,
        float("inf"), float("-inf"), float("nan")]


def rand_vec(maxn=7):
    n = rng.randint(0, maxn)
    vals = [rng.choice(POOL) for _ in range(n)]
    shape = rng.choice([(1, n), (n, 1), (1, n), (n, 1),
                        (2, (n + 1) // 2) if n >= 2 else (1, n)])
    if shape[0] * shape[1] != n:
        shape = (1, n)
    if n == 0:
        shape = rng.choice([(0, 0), (1, 0), (0, 1)])
    return vals, shape


# ---- section 1: documented oracle, numeric element mode ----
for _ in range(90):
    a, ashape = rand_vec()
    order = rng.choice(["sorted", "stable"])
    occ = rng.choice(["first", "last"])
    opts = ",".join(f"'{o}'" for o in [order, occ] if rng.random() < 0.8)
    src = f"[x,ia,ic]=unique({lit(a, ashape)}" + (f",{opts}" if opts else "") + ")"
    # oracle must match the options actually passed
    passed = [o.strip("'") for o in opts.split(",")] if opts else []
    check("doc_unique", src, oracle_unique(
        a, ashape,
        order="stable" if "stable" in passed else "sorted",
        occ="last" if "last" in passed else "first"))

for _ in range(40):
    a, ashape = rand_vec()
    merge = rng.random() < 0.5
    src = (f"[x,ia,ic]=unique({lit(a, ashape)},"
           f"'TreatMissingAsDistinct',{'true' if not merge else 'false'})")
    check("doc_unique_missing", src,
          oracle_unique(a, ashape, merge_nan=merge))

for op in ("intersect", "union", "setdiff", "setxor"):
    for _ in range(70):
        a, ashape = rand_vec()
        b, bshape = rand_vec()
        if op == "setdiff" and is_row(ashape) and not is_row(bshape):
            bshape = (1, len(b)) if b else (1, 0)  # D2 counted separately
            if not b:
                continue
        order = rng.choice(["sorted", "stable"])
        outs = "[x,ia]" if op == "setdiff" else "[x,ia,ib]"
        src = f"{outs}={op}({lit(a, ashape)},{lit(b, bshape)},'{order}')"
        check(f"doc_{op}", src, oracle_binary(op, a, ashape, b, bshape, order))

for _ in range(70):
    a, ashape = rand_vec()
    b, bshape = rand_vec()
    legacy = rng.random() < 0.3
    src = (f"[x,loc]=ismember({lit(a, ashape)},{lit(b, bshape)}"
           + (",'legacy'" if legacy else "") + ")")
    check("doc_ismember", src, oracle_ismember(a, ashape, b, legacy))

# complex element mode (magnitude/phase order, NaN complex distinct)
CPOOL = [1 + 10j, 2 + 0j, 0 - 5j, 1 - 2j, 1 + 2j, -3 + 0j, 0 + 0j,
         complex(float("nan"), 1.0)]
for _ in range(40):
    n = rng.randint(1, 6)
    a = [rng.choice(CPOOL) for _ in range(n)]
    shape = (1, n) if rng.random() < 0.5 else (n, 1)
    order = rng.choice(["sorted", "stable"])
    check("doc_complex", f"[x,ia,ic]=unique({lit(a, shape)},'{order}')",
          oracle_unique(a, shape, order=order))
    m = rng.randint(1, 5)
    b = [rng.choice(CPOOL) for _ in range(m)]
    check("doc_complex", f"[x,loc]=ismember({lit(a, shape)},{lit(b, (1, m))})",
          oracle_ismember(a, shape, b))

# ---- section 2: documented oracle, 'rows' mode ----
def rand_rows(ncols=None):
    ncols = ncols or rng.randint(1, 3)
    n = rng.randint(1, 5)
    rows = [[rng.choice(POOL) for _ in range(ncols)] for _ in range(n)]
    flat = [rows[i][j] for j in range(ncols) for i in range(n)]
    return rows, lit(flat, (n, ncols))


for _ in range(50):
    rows, src_a = rand_rows()
    order = rng.choice(["sorted", "stable"])
    check("doc_rows_unique", f"[x,ia,ic]=unique({src_a},'rows','{order}')",
          oracle_rows("unique", rows, order=order))

for op in ("intersect", "union", "setdiff", "setxor", "ismember"):
    for _ in range(45):
        ncols = rng.randint(1, 3)
        arows, src_a = rand_rows(ncols)
        brows, src_b = rand_rows(ncols)
        order = rng.choice(["sorted", "stable"])
        if op == "ismember":
            src = f"[x,loc]=ismember({src_a},{src_b},'rows')"
        elif op == "setdiff":
            src = f"[x,ia]=setdiff({src_a},{src_b},'rows','{order}')"
        else:
            src = f"[x,ia,ib]={op}({src_a},{src_b},'rows','{order}')"
        check(f"doc_rows_{op}", src, oracle_rows(op, arows, brows, order))

# ---- section 3: cellstr (column/matrix inputs; row inputs are D1) ----
WORDS = ["a", "b", "c", "A", "aa", "10", "2", "", "banana"]


def cell_lit(words, shape):
    rows, cols = shape
    mat = [[words[j * rows + i] for j in range(cols)] for i in range(rows)]
    return "{" + ";".join(",".join(f"'{w}'" for w in r) for r in mat) + "}"


def cell_check(section, src, expected_words, expected_shape, extra=None):
    """Cell result compared via size() + flattened contents in .m."""
    elems = len(expected_words) + sum(len(v[1]) for v in (extra or {}).values())
    probe = src + "; sz=size(x); xc=x(:);"
    try:
        env = run(probe)
    except Exception as exc:  # noqa: BLE001
        rec(section, 1, elems, 1)
        mismatches.append((section, src, f"raised {exc}"))
        return
    if not expected_words:
        expected_shape = (0, 0)
    sz = [int(v) for v in np.asarray(env["sz"]).flatten()]
    bad = []
    if tuple(sz) != expected_shape:
        bad.append(f"size {sz} want {expected_shape}")
    # contents: read back elementwise through isequal against a column
    col = "{" + ";".join(f"'{w}'" for w in expected_words) + "}" \
        if expected_words else "{}"
    try:
        eq = run(src + f"; x=isequal(x(:),{col});")["x"]
        if not bool(np.asarray(eq).flatten()[0]):
            bad.append(f"contents != {expected_words}")
    except Exception as exc:  # noqa: BLE001
        bad.append(f"isequal raised {exc}")
    for name, (shape, vals) in (extra or {}).items():
        gshape, gvals = flat_of(env.get(name))
        if gshape != shape or not vals_equal(gvals, vals):
            bad.append(f"{name}: got {gshape} {gvals} want {shape} {vals}")
    rec(section, 1, elems, 1 if bad else 0)
    if bad:
        mismatches.append((section, src, "; ".join(bad)))


for _ in range(40):
    n = rng.randint(1, 6)
    a = [rng.choice(WORDS) for _ in range(n)]
    shape = rng.choice([(n, 1), (n, 1), (2, (n + 1) // 2) if n >= 2 else (n, 1)])
    if shape[0] * shape[1] != n:
        shape = (n, 1)
    order = rng.choice(["sorted", "stable"])
    exp = oracle_unique(a, shape, order=order)
    cell_check("doc_cellstr_unique",
               f"[x,ia,ic]=unique({cell_lit(a, shape)},'{order}')",
               exp["x"][1], exp["x"][0], {"ia": exp["ia"], "ic": exp["ic"]})

for op in ("intersect", "union", "setdiff", "setxor"):
    for _ in range(30):
        n, m = rng.randint(2, 5), rng.randint(2, 5)
        a = [rng.choice(WORDS) for _ in range(n)]
        b = [rng.choice(WORDS) for _ in range(m)]
        order = rng.choice(["sorted", "stable"])
        outs = "[x,ia]" if op == "setdiff" else "[x,ia,ib]"
        exp = oracle_binary(op, a, (n, 1), b, (m, 1), order)
        extra = {k: v for k, v in exp.items() if k != "x"}
        cell_check(f"doc_cellstr_{op}",
                   f"{outs}={op}({cell_lit(a, (n, 1))},{cell_lit(b, (m, 1))},'{order}')",
                   exp["x"][1], exp["x"][0], extra)

for _ in range(30):
    n, m = rng.randint(1, 5), rng.randint(1, 5)
    a = [rng.choice(WORDS) for _ in range(n)]
    b = [rng.choice(WORDS) for _ in range(m)]
    check("doc_cellstr_ismember",
          f"[x,loc]=ismember({cell_lit(a, (n, 1))},{cell_lit(b, (m, 1))})",
          oracle_ismember(a, (n, 1), b))

# ---- section 4: Octave batch oracle (random numeric, divergences out) ----
octave_cases = []  # (src, outnames)
for _ in range(160):
    op = rng.choice(["unique", "intersect", "union", "setdiff", "setxor",
                     "ismember"])
    a, ashape = rand_vec()
    if not a:
        continue
    order = rng.choice(["sorted", "stable"])
    if op == "unique":
        # Octave 8.4 returns an empty ic for unique(...,'stable');
        # ic is covered by the documented oracle instead.
        names = ["x", "ia"] if order == "stable" else ["x", "ia", "ic"]
        octave_cases.append((f"[x,ia,ic]=unique({lit(a, ashape)},'{order}')",
                             names))
    elif op == "ismember":
        b, bshape = rand_vec()
        if not b:
            continue
        # Locb compared only when B has no duplicate non-NaN values
        keys = [key(v) for v in b if not is_nan(v)]
        names = ["x", "loc"] if len(keys) == len(set(keys)) else ["x"]
        octave_cases.append(
            (f"[x,loc]=ismember({lit(a, ashape)},{lit(b, bshape)})", names))
    else:
        b, bshape = rand_vec()
        if not b:
            continue
        if op == "setdiff" and is_row(ashape) and not is_row(bshape):
            continue  # D2
        outs = "[x,ia]" if op == "setdiff" else "[x,ia,ib]"
        names = ["x", "ia"] if op == "setdiff" else ["x", "ia", "ib"]
        octave_cases.append(
            (f"{outs}={op}({lit(a, ashape)},{lit(b, bshape)},'{order}')",
             names))
for _ in range(60):  # rows mode vs Octave
    op = rng.choice(["unique", "intersect", "union", "setdiff", "setxor",
                     "ismember"])
    ncols = rng.randint(1, 3)
    _, src_a = rand_rows(ncols)
    order = rng.choice(["sorted", "stable"])
    if op == "unique":
        names = ["x", "ia"] if order == "stable" else ["x", "ia", "ic"]
        octave_cases.append((f"[x,ia,ic]=unique({src_a},'rows','{order}')",
                             names))
    else:
        _, src_b = rand_rows(ncols)
        if op == "ismember":
            octave_cases.append(
                (f"[x,loc]=ismember({src_a},{src_b},'rows')", ["x"]))
        elif op == "setdiff":
            octave_cases.append(
                (f"[x,ia]=setdiff({src_a},{src_b},'rows','{order}')",
                 ["x", "ia"]))
        else:
            octave_cases.append(
                (f"[x,ia,ib]={op}({src_a},{src_b},'rows','{order}')",
                 ["x", "ia", "ib"]))

if shutil.which("octave"):
    lines = []
    for i, (src, names) in enumerate(octave_cases):
        lines.append(src + ";")
        lines.append(f"fprintf('CASE {i}\\n');")
        for nm in names:
            lines.append(
                f"fprintf('{nm} %d %d', size({nm},1), size({nm},2)); "
                f"fprintf(' %.17g', double({nm}(:))); fprintf('\\n');")
    with tempfile.TemporaryDirectory() as td:
        mfile = _os.path.join(td, "batch.m")
        with open(mfile, "w") as fh:
            fh.write("\n".join(lines))
        proc = subprocess.run(["octave", "--no-gui", "--quiet", mfile],
                              capture_output=True, text=True, timeout=300)
    parsed = {}
    cur = None
    for line in proc.stdout.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "CASE":
            cur = int(parts[1])
            parsed[cur] = {}
        elif cur is not None and len(parts) >= 3:
            vals = []
            for tok in parts[3:]:
                vals.append(float(tok.replace("NaN", "nan")
                                  .replace("Inf", "inf")))
            parsed[cur][parts[0]] = ((int(parts[1]), int(parts[2])), vals)
    for i, (src, names) in enumerate(octave_cases):
        if i not in parsed:
            rec("octave", 1, 0, 1)
            mismatches.append(("octave", src, "no Octave output"))
            continue
        check("octave", src, {nm: parsed[i][nm] for nm in names
                              if nm in parsed[i]}, octave=True)
else:
    print("octave: not on this machine -- سنجیده نشد")

# ---- section 5: fixed documented cases (char/string/datetime/etc.) ----
FIXED = [
    ("x=unique('banana')", {"x": ((1, 3), list("abn"))}),
    ("x=intersect('abc','bc')", {"x": ((1, 2), list("bc"))}),
    ("x=union('ba','c')", {"x": ((1, 3), list("abc"))}),
    ("x=setdiff('abc','b')", {"x": ((1, 2), list("ac"))}),
    ("x=setxor('ab','bc')", {"x": ((1, 2), list("ac"))}),
    ("x=ismember('abc','b')", {"x": ((1, 3), [False, True, False])}),
    ("x=unique('')", {"x": ((1, 0), [])}),
    ("x=isequal(unique([\"b\",\"a\",\"b\"]),[\"a\",\"b\"])",
     {"x": ((1, 1), [True])}),
    ("x=size(unique([\"b\";\"a\";\"b\"]))", {"x": ((1, 2), [2.0, 1.0])}),
    ("x=size(union([\"b\",\"a\"],[\"c\"]))", {"x": ((1, 2), [1.0, 3.0])}),
    ("x=isequal(unique([\"b\",missing,\"a\",missing]),"
     "[\"a\",\"b\",missing,missing])", {"x": ((1, 1), [True])}),
    ("x=ismember(missing,[\"a\",missing])", {"x": ((1, 1), [False])}),
    ("x=isequal(unique(datetime(2024,1,[3 1 3])),datetime(2024,1,[1 3]))",
     {"x": ((1, 1), [True])}),
    ("x=class(unique(categorical({'b','a','b'})))", None),  # class only
    ("x=1./unique([-0 0])", {"x": ((1, 1), [float("-inf")])}),
    ("x=1./unique([0 -0])", {"x": ((1, 1), [float("inf")])}),
    ("x=1./union([-0],[0])", {"x": ((1, 1), [float("-inf")])}),
    ("x=1./intersect([0],[-0])", {"x": ((1, 1), [float("inf")])}),
    ("[x,ia,ic]=unique([3 1 3 1],'legacy')",
     {"x": ((1, 2), [1.0, 3.0]), "ia": ((1, 2), [4.0, 3.0]),
      "ic": ((1, 4), [2.0, 1.0, 2.0, 1.0])}),
    ("[x,ia,ib]=intersect([3 1 3],[3 3 1],'legacy')",
     {"x": ((1, 2), [1.0, 3.0]), "ia": ((1, 2), [2.0, 3.0]),
      "ib": ((1, 2), [3.0, 2.0])}),
    ("[x,ia]=setdiff([3 1 3 2],[1],'legacy')",
     {"x": ((1, 2), [2.0, 3.0]), "ia": ((1, 2), [4.0, 3.0])}),
    ("[x,loc]=ismember([2 2],[2 2 2],'legacy')",
     {"x": ((1, 2), [True, True]), "loc": ((1, 2), [3.0, 3.0])}),
    ("x=unique([1 NaN;1 NaN],'rows','TreatMissingAsDistinct',false)",
     {"x": ((1, 2), [1.0, float("nan")])}),
    ("x=size(unique(zeros(1,0)))", {"x": ((1, 2), [1.0, 0.0])}),
    ("x=size(union([],[]))", {"x": ((1, 2), [0.0, 0.0])}),
    ("x=size(setdiff([],[]))", {"x": ((1, 2), [0.0, 0.0])}),
    ("x=size(intersect([1 2],[]))", {"x": ((1, 2), [0.0, 1.0])}),
    ("x=size(setxor([1 2],[]))", {"x": ((1, 2), [2.0, 1.0])}),
]
for src, exp in FIXED:
    if exp is None:
        try:
            ok = run(src)["x"] == "categorical"
        except Exception:  # noqa: BLE001
            ok = False
        rec("fixed", 1, 1, 0 if ok else 1)
        if not ok:
            mismatches.append(("fixed", src, "class != categorical"))
    else:
        check("fixed", src, exp)

# ---- section 6: errors that must raise ----
ERRORS = [
    "x=unique([2 1],'bogus')",
    "x=unique([2 1],'stable','sorted')",
    "x=unique([2 1],'first','last')",
    "x=unique([1 2;1 2],'rows','rows')",
    "x=ismember({'a'},{'a'},'rows')",
    "x=intersect({'a'},{'a'},'rows')",
    "x=intersect([1 2],[2],'rows')",
    "x=ismember([1 2],[2],'rows')",
    "x=ismember(1,{'a'})",
    "x=unique(cat(3,[1 2],[3 4]),'rows')",
    "x=intersect([3 1 2],'stable',[2 3])",
    "x=union([1],[2],'bogus')",
]
for src in ERRORS:
    try:
        run(src)
        rec("errors", 1, 0, 1)
        mismatches.append(("errors", src, "did not raise"))
    except Exception:  # noqa: BLE001
        rec("errors", 1, 0, 0)

# ---- section 7: catalogued defects (expected mismatches) ----
def defect(src, expected):
    """expected in check() format; a mismatch here is the defect."""
    before = stats.get("defects", (0, 0, 0))[2]
    check("defects", src, expected)
    return stats["defects"][2] > before


def defect_cell(src, words, shape):
    before = stats.get("defects", (0, 0, 0))[2]
    cell_check("defects", src, words, shape)
    return stats["defects"][2] > before


def defect_bool(src, want=True):
    """src computes x; defect iff x != want (or raises)."""
    try:
        got = bool(np.asarray(run(src)["x"]).flatten()[0])
    except Exception:  # noqa: BLE001
        got = not want
    rec("defects", 1, 1, 1 if got != want else 0)
    if got != want:
        mismatches.append(("defects", src, f"x={got} want {want}"))
    return got != want


# D1: cellstr row orientation lost in every set op
defect_cell("x=unique({'b','a','b'})", ["a", "b"], (1, 2))
defect_cell("x=union({'b','a'},{'c','a'})", ["a", "b", "c"], (1, 3))
defect_cell("x=intersect({'b','a','c'},{'a','c'})", ["a", "c"], (1, 2))
defect_cell("x=setdiff({'b','a','c'},{'a'})", ["b", "c"], (1, 2))
defect_cell("x=setxor({'b','a'},{'a','c'})", ["b", "c"], (1, 2))
defect_cell("x=unique({'b','a'},'stable')", ["b", "a"], (1, 2))
# D2: setdiff orientation (A row, B not row -> row in MATLAB)
defect("x=setdiff([3 1 2],[2;9])", {"x": ((1, 2), [1.0, 3.0])})
defect("x=setdiff([1 2],[])", {"x": ((1, 2), [1.0, 2.0])})
defect("x=setdiff([3 1 2],[2 9;8 7],'stable')",
       {"x": ((1, 2), [3.0, 1.0])})
# D3: numeric class preservation
defect_bool("x=strcmp(class(unique(int8([2 1 2]))),'int8')")
defect_bool("x=strcmp(class(unique(single([2 1]))),'single')")
defect_bool("x=strcmp(class(union(single([1]),single([2]))),'single')")
defect_bool("x=strcmp(class(intersect(uint8([1 2]),uint8([2]))),'uint8')")
defect_bool("x=strcmp(class(setdiff(int16([1 2]),int16([2]))),'int16')")
defect_bool("x=strcmp(class(setxor(single([1]),single([2]))),'single')")
# D4: sparse input rejected (MATLAB/Octave accept)
defect_bool("x=isequal(unique(sparse([2 1 2])),[1 2])")
defect_bool("x=isequal(intersect(sparse([1 2]),sparse([2])),2)")
defect_bool("x=isequal(ismember(sparse([1 2]),[2]),[false true])")
# D5: option-name case leniency (MATLAB/Octave raise)
for src in ("x=unique([2 1],'Stable')", "x=ismember([1],[1],'Rows')"):
    try:
        run(src)
        rec("defects", 1, 0, 1)  # accepted: the defect
        mismatches.append(("defects", src, "accepted, MATLAB raises"))
    except Exception:  # noqa: BLE001
        rec("defects", 1, 0, 0)
# D6: legacy union sourcing (common elements from B pre-R2012b)
defect("[x,ia,ib]=union([3 1 3],[2 1],'legacy')",
       {"x": ((1, 3), [1.0, 2.0, 3.0]), "ia": ((1, 1), [3.0]),
        "ib": ((1, 2), [2.0, 1.0])})
defect("[x,ia,ib]=union([3;1;3],[2;1],'legacy')",
       {"x": ((3, 1), [1.0, 2.0, 3.0]), "ia": ((1, 1), [3.0]),
        "ib": ((2, 1), [2.0, 1.0])})

# ---------- report ----------
total = [0, 0, 0]
for section in sorted(stats):
    c, e, b = stats[section]
    print(f"{section:24s} cases={c:4d} elems={e:5d} mismatches={b}")
    total = [total[i] + v for i, v in enumerate((c, e, b))]
print(f"{'TOTAL':24s} cases={total[0]:4d} elems={total[1]:5d} "
      f"mismatches={total[2]}")
non_defect = [m for m in mismatches if m[0] != "defects"]
print(f"non-defect mismatches: {len(non_defect)}")
for section, src, why in mismatches:
    print(f"  [{section}] {src} :: {why}")
