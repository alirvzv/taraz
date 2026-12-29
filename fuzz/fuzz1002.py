#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1002 differential fuzzer: sort family with NaN (Lane 2).

Oracle: documented MATLAB semantics computed independently in
pure Python (GNU Octave is not installed on this machine --
checked 2026-12-29, `which octave` empty, /usr/bin/octave absent;
fuzz997's Octave oracle is therefore unavailable this run).

Documented rules encoded here (MathWorks sort / sortrows /
issorted reference pages):
  * sort ascending places NaN last, descending places NaN first
    (MissingPlacement 'auto', the default); 'first'/'last'
    override in either direction.
  * sort is stable: equal elements (incl. -0 vs 0, Inf vs Inf,
    NaN vs NaN) keep their original relative order, in both
    directions; the index output pins this.
  * Complex sort ('abs', the default for complex): by magnitude,
    ties by phase angle in (-pi, pi]; a NaN magnitude is a
    missing value.  'real': by real part, ties by imaginary part.
  * sortrows: lexicographic over the listed columns (default:
    all, left to right); a negative column sorts that column
    descending; NaN compares greater than every number, so it
    lands last in an ascending column and first in a descending
    one (MissingPlacement 'auto'); stable for equal rows.
  * issorted / issortedrows: same comparison as sort/sortrows
    ascending (NaN greatest), so [1 NaN] is sorted, [NaN 1] not.
  * sort preserves shape, including empty shapes; default dim is
    the first non-singleton dimension.
  * Cellstr sort is by character code (case-sensitive).

Seeded random cases; exact shape + value + index comparison
(NaN == NaN, sign of zero checked).  Mismatches are printed
with their source so each can be minimised by hand.
"""
import math
import random
from functools import cmp_to_key

import numpy as np

import mr

SEED = 1002002
rng = random.Random(SEED)
stats = {}
mismatches = []


def rec(section, bad):
    c, b = stats.get(section, (0, 0))
    stats[section] = (c + 1, b + bad)


# ---------- oracle ----------
def is_missing(v):
    return isinstance(v, float) and math.isnan(v)


def cmp_real(a, b):
    """Ascending comparison, NaN greatest, -0 == 0."""
    am, bm = is_missing(a), is_missing(b)
    if am or bm:
        return (am > bm) - (am < bm)
    return (a > b) - (a < b)


def sort_real(vals, direction="ascend", missing="auto"):
    """Return (sorted values, 1-based index) per MATLAB sort."""
    idx = list(range(len(vals)))

    def cmp(i, j):
        a, b = vals[i], vals[j]
        am, bm = is_missing(a), is_missing(b)
        if am or bm:
            if am and bm:
                return 0
            # missing placement: auto -> last asc / first desc
            place = missing
            if place == "auto":
                place = "last" if direction == "ascend" else "first"
            if place == "last":
                return 1 if am else -1
            return -1 if am else 1
        c = (a > b) - (a < b)
        return c if direction == "ascend" else -c

    idx.sort(key=cmp_to_key(cmp))  # Python sort is stable
    return [vals[i] for i in idx], [i + 1 for i in idx]


def cmp_complex_abs(a, b):
    ma, mb = abs(a), abs(b)  # NaN if either part is NaN
    am, bm = math.isnan(ma), math.isnan(mb)
    if am or bm:
        return (am > bm) - (am < bm)
    if ma != mb:
        return (ma > mb) - (ma < mb)
    pa, pb = math.atan2(a.imag, a.real), math.atan2(b.imag, b.real)
    return (pa > pb) - (pa < pb)


def cmp_complex_real(a, b):
    c = cmp_real(a.real, b.real)
    if c:
        return c
    return cmp_real(a.imag, b.imag)


def sort_complex(vals, direction="ascend", method="abs"):
    base = cmp_complex_abs if method == "abs" else cmp_complex_real
    idx = list(range(len(vals)))

    def cmp(i, j):
        c = base(vals[i], vals[j])
        return c if direction == "ascend" else -c

    idx.sort(key=cmp_to_key(cmp))
    return [vals[i] for i in idx], [i + 1 for i in idx]


def sort_rows(rows, cols=None, missing="auto"):
    """cols: list of signed 1-based columns; None = all ascending."""
    if cols is None:
        cols = list(range(1, len(rows[0]) + 1)) if rows else []
    idx = list(range(len(rows)))

    def cmp(i, j):
        for c in cols:
            a, b = rows[i][abs(c) - 1], rows[j][abs(c) - 1]
            am, bm = is_missing(a), is_missing(b)
            if am or bm:
                if am and bm:
                    continue
                place = missing
                if place == "auto":
                    place = "last" if c > 0 else "first"
                if place == "last":
                    return 1 if am else -1
                return -1 if am else 1
            if a != b:
                r = (a > b) - (a < b)
                return r if c > 0 else -r
        return 0

    idx.sort(key=cmp_to_key(cmp))
    return [rows[i] for i in idx], [i + 1 for i in idx]


# ---------- literal formatting ----------
def num(v):
    if isinstance(v, float):
        if math.isnan(v):
            return "NaN"
        if math.isinf(v):
            return "Inf" if v > 0 else "-Inf"
        if v == 0.0 and math.copysign(1.0, v) < 0:
            return "-0"
    return repr(v)


def vec_lit(vals):
    return "[" + " ".join(num(v) for v in vals) + "]"


def mat_lit(rows):
    return "[" + "; ".join(" ".join(num(v) for v in r) for r in rows) + "]"


def cplx_lit(vals):
    return "[" + " ".join(f"complex({num(v.real)},{num(v.imag)})"
                           for v in vals) + "]"


# ---------- comparison ----------
def val_eq(a, b):
    if isinstance(b, complex) or isinstance(a, complex):
        a, b = complex(a), complex(b)
        return val_eq(a.real, b.real) and val_eq(a.imag, b.imag)
    a, b = float(a), float(b)
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    if a != b:
        return False
    if a == 0.0:
        return math.copysign(1.0, a) == math.copysign(1.0, b)
    return True


def mat_eq(got, expected_rows):
    """got: ndarray; expected_rows: list of lists (may be empty)."""
    if not isinstance(got, np.ndarray):
        return False
    exp = np.asarray(expected_rows, dtype=object)
    if exp.size == 0:
        return got.size == 0
    if got.shape != exp.shape:
        return False
    return all(val_eq(got[i, j], expected_rows[i][j])
               for i in range(exp.shape[0]) for j in range(exp.shape[1]))


def check(section, src, expected_rows, expected_idx=None):
    try:
        env = mr.run_source(src).env
        got = env["x"]
    except Exception as exc:  # noqa: BLE001 - counted, reported
        rec(section, 1)
        mismatches.append((section, src, expected_rows, f"raised {exc}"))
        return
    ok = mat_eq(got, expected_rows)
    if ok and expected_idx is not None:
        gi = env.get("idx")
        ok = (isinstance(gi, np.ndarray)
              and [float(v) for v in np.ravel(gi, order="F")]
              == [float(v) for v in expected_idx])
    rec(section, 0 if ok else 1)
    if not ok:
        got_desc = (got.tolist() if isinstance(got, np.ndarray)
                    else repr(got))
        if expected_idx is not None and isinstance(env.get("idx"), np.ndarray):
            got_desc = (got_desc, env["idx"].tolist())
        mismatches.append((section, src, (expected_rows, expected_idx),
                           got_desc))


POOL = [0.0, -0.0, 1.0, -1.0, 2.0, 2.0, 3.0, -3.0, 0.5, -0.5,
        10.0, float("inf"), float("-inf"), float("nan"),
        float("nan"), 7.0, -7.0]


def rand_vals(n):
    return [rng.choice(POOL) for _ in range(n)]


# ---------- 1. real vectors: direction x MissingPlacement x index ----------
for _ in range(800):
    n = rng.randint(1, 12)
    vals = rand_vals(n)
    direction = rng.choice(["ascend", "descend"])
    missing = rng.choice(["auto", "first", "last"])
    col = rng.random() < 0.3
    lit = mat_lit([[v] for v in vals]) if col else vec_lit(vals)
    args = f"'{direction}'"
    if missing != "auto":
        args += f", 'MissingPlacement', '{missing}'"
    exp, eidx = sort_real(vals, direction, missing)
    exp_rows = [[v] for v in exp] if col else [exp]
    check("vec_real", f"[x, idx] = sort({lit}, {args});", exp_rows, eidx)

# ---------- 2. matrices along dim ----------
for _ in range(500):
    nr, nc = rng.randint(1, 5), rng.randint(1, 5)
    rows = [rand_vals(nc) for _ in range(nr)]
    direction = rng.choice(["ascend", "descend"])
    dim = rng.choice([None, 1, 2])
    eff_dim = dim if dim else (1 if nr > 1 else 2)
    if eff_dim == 1:
        cols = [sort_real([rows[i][j] for i in range(nr)], direction)
                for j in range(nc)]
        exp = [[cols[j][0][i] for j in range(nc)] for i in range(nr)]
        eidx = [cols[j][1][i] for j in range(nc) for i in range(nr)]
    else:
        rs = [sort_real(r, direction) for r in rows]
        exp = [r[0] for r in rs]
        eidx = [rs[i][1][j] for j in range(nc) for i in range(nr)]
    dim_arg = f", {dim}" if dim else ""
    check("mat_dim",
          f"[x, idx] = sort({mat_lit(rows)}{dim_arg}, '{direction}');",
          exp, eidx)

# ---------- 3. sortrows ----------
for _ in range(500):
    nr, nc = rng.randint(1, 6), rng.randint(1, 4)
    rows = [rand_vals(nc) for _ in range(nr)]
    kind = rng.choice(["default", "spec", "spec", "missing"])
    if kind == "default":
        exp, eidx = sort_rows(rows)
        src = f"[x, idx] = sortrows({mat_lit(rows)});"
    elif kind == "missing":
        missing = rng.choice(["first", "last"])
        exp, eidx = sort_rows(rows, missing=missing)
        src = (f"[x, idx] = sortrows({mat_lit(rows)}, "
               f"'MissingPlacement', '{missing}');")
    else:
        k = rng.randint(1, nc)
        cols = rng.sample(range(1, nc + 1), k)
        cols = [c if rng.random() < 0.7 else -c for c in cols]
        exp, eidx = sort_rows(rows, cols)
        src = f"[x, idx] = sortrows({mat_lit(rows)}, {vec_lit(cols)});"
    check("sortrows", src, exp, eidx)

# ---------- 4. complex vectors ----------
CPOOL = [complex(a, b) for a in (0.0, 1.0, -1.0, 2.0, -2.0, 3.0)
         for b in (0.0, 1.0, -1.0, 2.0, -2.0)]
CPOOL += [complex(float("nan"), 1.0), complex(1.0, float("nan")),
          complex(float("inf"), 0.0), complex(0.0, float("-inf")),
          complex(1.0, 2.0), complex(2.0, 1.0), complex(-1.0, 2.0)]
for _ in range(500):
    n = rng.randint(1, 10)
    vals = [rng.choice(CPOOL) for _ in range(n)]
    direction = rng.choice(["ascend", "descend"])
    exp, eidx = sort_complex(vals, direction, "abs")
    check("complex_abs",
          f"[x, idx] = sort({cplx_lit(vals)}, '{direction}');",
          [exp], eidx)

# ---------- 5. ComparisonMethod 'real'/'abs' (no NaN: doc silent) ----------
for _ in range(200):
    n = rng.randint(1, 10)
    vals = [rng.choice(CPOOL[:30]) for _ in range(n)]
    method = rng.choice(["real", "abs"])
    direction = rng.choice(["ascend", "descend"])
    exp, eidx = sort_complex(vals, direction, method)
    check("comparison_method",
          f"[x, idx] = sort({cplx_lit(vals)}, '{direction}', "
          f"'ComparisonMethod', '{method}');", [exp], eidx)

# ---------- 6. issorted / issortedrows ----------
for _ in range(400):
    if rng.random() < 0.5:
        n = rng.randint(0, 8)
        vals = rand_vals(n)
        if rng.random() < 0.5 and n:
            vals, _ = sort_real(vals)  # half the cases truly sorted
        exp = all(cmp_real(vals[i], vals[i + 1]) <= 0
                  for i in range(len(vals) - 1))
        lit = vec_lit(vals) if n else "[]"
        check("issorted", f"x = issorted({lit});", [[1.0 if exp else 0.0]])
    else:
        nr, nc = rng.randint(0, 5), rng.randint(1, 3)
        rows = [rand_vals(nc) for _ in range(nr)]
        if rng.random() < 0.5 and nr:
            rows, _ = sort_rows(rows)
        srt, _ = sort_rows(rows)
        exp = all(all(val_eq(srt[i][j], rows[i][j]) for j in range(nc))
                  for i in range(nr))
        lit = mat_lit(rows) if nr else f"zeros(0,{nc})"
        check("issortedrows", f"x = issortedrows({lit});",
              [[1.0 if exp else 0.0]])

# ---------- 7. cellstr / char / logical ----------
WORDS = ["apple", "Apple", "banana", "Banana", "cherry", "a", "A",
         "aa", "aA", "z", "10", "2", "", "apple"]
for _ in range(150):
    n = rng.randint(1, 8)
    words = [rng.choice(WORDS) for _ in range(n)]
    direction = rng.choice(["ascend", "descend"])
    order = sorted(range(n), key=lambda i: words[i],
                   reverse=(direction == "descend"))
    # MATLAB descend keeps equal elements in original order;
    # Python reverse=True also preserves original order of equals.
    exp = [words[i] for i in order]
    eidx = [i + 1 for i in order]
    lit = "{" + ", ".join(f"'{w}'" for w in words) + "}"
    try:
        env = mr.run_source(
            f"[x, idx] = sort({lit}, '{direction}');").env
        got = env["x"]
        got_words = ([str(v) for v in got.flat_column_major()]
                     if isinstance(got, mr.CellArray) else None)
        gi = env.get("idx")
        ok = (got_words == exp and isinstance(gi, np.ndarray)
              and [float(v) for v in np.ravel(gi, order="F")]
              == [float(v) for v in eidx])
        rec("cellstr", 0 if ok else 1)
        if not ok:
            mismatches.append(("cellstr", lit, (exp, eidx),
                               (got_words,
                                gi.tolist() if isinstance(gi, np.ndarray)
                                else gi)))
    except Exception as exc:  # noqa: BLE001
        rec("cellstr", 1)
        mismatches.append(("cellstr", lit, (exp, eidx), f"raised {exc}"))

for _ in range(50):
    n = rng.randint(1, 10)
    chars = "".join(rng.choice("abcXYZ019 ") for _ in range(n))
    direction = rng.choice(["ascend", "descend"])
    exp = "".join(sorted(chars, reverse=(direction == "descend")))
    try:
        got = mr.run_source(f"x = sort('{chars}', '{direction}');").env["x"]
        ok = got == exp
        rec("char", 0 if ok else 1)
        if not ok:
            mismatches.append(("char", chars, exp, repr(got)))
    except Exception as exc:  # noqa: BLE001
        rec("char", 1)
        mismatches.append(("char", chars, exp, f"raised {exc}"))

for _ in range(50):
    n = rng.randint(1, 10)
    vals = [rng.random() < 0.5 for _ in range(n)]
    direction = rng.choice(["ascend", "descend"])
    exp, eidx = sort_real([1.0 if v else 0.0 for v in vals], direction)
    lit = "[" + " ".join("true" if v else "false" for v in vals) + "]"
    check("logical", f"[x, idx] = sort({lit}, '{direction}');",
          [exp], eidx)

# ---------- 8. empty shapes + correct errors ----------
EMPTY_CASES = [
    ("x = size(sort([]));", [[0.0, 0.0]]),
    ("x = size(sort(zeros(0,3)));", [[0.0, 3.0]]),
    ("x = size(sort(zeros(3,0)));", [[3.0, 0.0]]),
    ("x = size(sort(zeros(1,0)));", [[1.0, 0.0]]),
    ("x = size(sort(zeros(0,1)));", [[0.0, 1.0]]),
    ("x = size(sort(zeros(0,3), 2));", [[0.0, 3.0]]),
    ("x = size(sort(zeros(3,0), 1));", [[3.0, 0.0]]),
    ("x = size(sortrows(zeros(0,3)));", [[0.0, 3.0]]),
    ("x = size(sortrows(zeros(3,0)));", [[3.0, 0.0]]),
    ("x = issorted([]);", [[1.0]]),
    ("x = issorted(zeros(0,3));", [[1.0]]),
    ("x = issortedrows(zeros(0,3));", [[1.0]]),
    ("x = sort(5);", [[5.0]]),
    ("[x, idx] = sort(NaN);", [[float("nan")]]),
]
for src, exp in EMPTY_CASES:
    check("empty", src, exp)

ERROR_CASES = [
    "x = sort([2 1], 'bogus');",
    "x = sort([2 1], 'MissingPlacement', 'middle');",
    "x = sortrows([1 2; 3 4], 3);",
    "x = sortrows([1 2; 3 4], 0);",
    "x = sort([2 1], 1.5);",
]
for src in ERROR_CASES:
    try:
        mr.run_source(src)
        rec("errors", 1)
        mismatches.append(("errors", src, "error", "no error raised"))
    except Exception:  # noqa: BLE001 - any error is the correct outcome
        rec("errors", 0)

# ---------- 9. mink / maxk (NaN last in both, stable index) ----------
for _ in range(300):
    n = rng.randint(1, 10)
    vals = rand_vals(n)
    k = rng.randint(1, n)
    col = rng.random() < 0.3
    lit = mat_lit([[v] for v in vals]) if col else vec_lit(vals)
    if rng.random() < 0.5:
        exp, eidx = sort_real(vals, "ascend", "last")
        fn = "mink"
    else:
        exp, eidx = sort_real(vals, "descend", "last")
        fn = "maxk"
    exp, eidx = exp[:k], eidx[:k]
    exp_rows = [[v] for v in exp] if col else [exp]
    check("mink_maxk", f"[x, idx] = {fn}({lit}, {k});", exp_rows, eidx)

# ---------- 10. 3-D sort along each dim ----------
for _ in range(120):
    dims = (rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 3))
    vals = rand_vals(dims[0] * dims[1] * dims[2])
    # MATLAB column-major fill
    A = np.empty(dims, dtype=object)
    it = iter(vals)
    for k3 in range(dims[2]):
        for j in range(dims[1]):
            for i in range(dims[0]):
                A[i, j, k3] = next(it)
    dim = rng.choice([1, 2, 3])
    direction = rng.choice(["ascend", "descend"])
    exp = np.empty(dims, dtype=object)
    for a in range(dims[(dim) % 3]):
        for b in range(dims[(dim + 1) % 3]):
            line = []
            for t in range(dims[dim - 1]):
                pos = [0, 0, 0]
                pos[dim - 1] = t
                pos[dim % 3] = a
                pos[(dim + 1) % 3] = b
                line.append(A[tuple(pos)])
            srt, _ = sort_real(line, direction)
            for t in range(dims[dim - 1]):
                pos = [0, 0, 0]
                pos[dim - 1] = t
                pos[dim % 3] = a
                pos[(dim + 1) % 3] = b
                exp[tuple(pos)] = srt[t]
    lit = ("reshape(" + vec_lit(vals) + f", {dims[0]}, {dims[1]}, "
           f"{dims[2]})")
    try:
        got = mr.run_source(
            f"x = sort({lit}, {dim}, '{direction}');").env["x"]
        # MATLAB does not report trailing singleton dims (size of a
        # 3x3x1 array is [3 3]), so a squeezed trailing 1 is the
        # same observable shape; compare values on the full grid.
        shape_ok = (isinstance(got, np.ndarray)
                    and got.size == int(np.prod(dims))
                    and got.shape == dims[:len(got.shape)]
                    and all(d == 1 for d in dims[len(got.shape):]))
        got3 = got.reshape(dims) if shape_ok else None
        ok = shape_ok and all(
            val_eq(got3[i, j, k3], exp[i, j, k3])
            for i in range(dims[0]) for j in range(dims[1])
            for k3 in range(dims[2]))
        rec("sort3d", 0 if ok else 1)
        if not ok:
            mismatches.append(("sort3d", f"sort({lit},{dim},'{direction}')",
                               exp.tolist(),
                               got.tolist() if isinstance(got, np.ndarray)
                               else repr(got)))
    except Exception as exc:  # noqa: BLE001
        rec("sort3d", 1)
        mismatches.append(("sort3d", lit, exp.tolist(), f"raised {exc}"))

# ---------- 11. sortrows direction-string + 2-D cellstr ----------
for _ in range(100):
    nr, nc = rng.randint(1, 6), rng.randint(1, 4)
    rows = [rand_vals(nc) for _ in range(nr)]
    col = rng.randint(1, nc)
    direction = rng.choice(["ascend", "descend"])
    signed = col if direction == "ascend" else -col
    exp, eidx = sort_rows(rows, [signed])
    check("sortrows_dir",
          f"[x, idx] = sortrows({mat_lit(rows)}, {col}, '{direction}');",
          exp, eidx)

for _ in range(50):
    nr = rng.randint(1, 6)
    rows = [[rng.choice(WORDS), rng.choice(WORDS)] for _ in range(nr)]
    order = sorted(range(nr), key=lambda i: (rows[i][0], rows[i][1]))
    exp = [rows[i] for i in order]
    eidx = [i + 1 for i in order]
    lit = "{" + "; ".join(f"'{r[0]}', '{r[1]}'" for r in rows) + "}"
    try:
        env = mr.run_source(f"[x, idx] = sortrows({lit});").env
        got = env["x"]
        flat = (got.flat_column_major()
                if isinstance(got, mr.CellArray) else [])
        got_rows = [[str(flat[j * nr + i]) for j in range(2)]
                    for i in range(nr)] if len(flat) == 2 * nr else None
        gi = env.get("idx")
        ok = (got_rows == exp and isinstance(gi, np.ndarray)
              and [float(v) for v in np.ravel(gi, order="F")]
              == [float(v) for v in eidx])
        rec("sortrows_cellstr", 0 if ok else 1)
        if not ok:
            mismatches.append(("sortrows_cellstr", lit, (exp, eidx),
                               (got_rows,
                                gi.tolist() if isinstance(gi, np.ndarray)
                                else gi)))
    except Exception as exc:  # noqa: BLE001
        rec("sortrows_cellstr", 1)
        mismatches.append(("sortrows_cellstr", lit, (exp, eidx),
                           f"raised {exc}"))

# ---------- report ----------
total = sum(c for c, _ in stats.values())
bad_total = sum(b for _, b in stats.values())
print(f"seed={SEED} cases={total} mismatches={bad_total}")
for section in sorted(stats):
    c, b = stats[section]
    print(f"  {section:18s} cases={c:5d} mismatches={b}")
shown = {}
for section, src, exp, got in mismatches:
    if shown.get(section, 0) >= 6:
        continue
    shown[section] = shown.get(section, 0) + 1
    print(f"\n[{section}] {src}\n  expected {exp}\n  got      {got}")
