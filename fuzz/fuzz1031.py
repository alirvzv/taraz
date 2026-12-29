#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1031 differential fuzzer: indexing family (Lane 2).

Why this family: no notes/fuzz/ title covers indexing.  Array
manipulation (step 370) mentions sub2ind only in passing, deletion
with [] (step 997) is the neighbouring but distinct family, and the
recent revisit cycle ran set ops (1011), strings (1016), polynomials
(1021), bitwise (1026).  find/ind2sub/sub2ind, linear/subscript/
logical indexing, `end`, colon-in-index and indexed assignment with
growth have no dedicated fuzz pass.

Oracle: documented MATLAB semantics (MathWorks Array Indexing and
find/ind2sub/sub2ind reference pages, read 2026-12-29) computed
independently in Python/NumPy, column-major (Fortran order):
  - find: linear indices of nonzeros in column-major order; vector
    input keeps its orientation (empty row vector -> 1x0), matrix
    input -> column; [row,col,v] same orientation rule, col folds
    all remaining dimensions; k/'first'/'last' slice that order.
  - ind2sub/sub2ind: exact inverses, output shape = index shape,
    extra ind2sub outputs are 1 (trailing singleton dimensions).
  - A(idx): result shape = idx shape, except both-vector case takes
    A's orientation; A(:) is a column; A(mask) column in general,
    A's orientation for a vector; short logical masks pad with
    false, a true beyond the bounds is an error.
  - A(i,j,...): numel per subscript; fewer subscripts than dims
    folds the remaining dims into the last subscript; extra trailing
    subscripts equal to 1 are legal (trailing singleton dims).
  - Indexed assignment grows with zeros, scalar RHS fills, duplicate
    indices resolve last-wins, A(:)=B fills column-major.
  - nonzeros always returns a column vector.
  - Index 0/negative/fractional/NaN/Inf and out-of-range reads are
    errors; a raw Python exception instead of EvalError is a defect.
Octave is not on this machine (`which octave` empty, 2026-12-29), so
no Octave oracle this step; no numbers were invented for it.
"""
import random

import numpy as np

import mr

SEED = 10311031
rng = random.Random(SEED)

cases = 0
mismatch = {}
examples = {}


def record(cls, src, expected, got):
    mismatch[cls] = mismatch.get(cls, 0) + 1
    examples.setdefault(cls, [])
    if len(examples[cls]) < 4:
        examples[cls].append((src, expected, got))


def run(src):
    return mr.run_source(src).env


def _eq(got, expected):
    g = np.asarray(got, dtype=float)
    e = np.asarray(expected, dtype=float)
    return g.shape == e.shape and np.array_equal(g, e)


def check(cls, src, expected):
    """src must set x; expected is a 2-D list (shape matters)."""
    global cases
    cases += 1
    try:
        got = run(src)["x"]
    except Exception as e:
        record(cls, src, expected, f"ERROR {type(e).__name__}: {str(e)[:70]}")
        return
    if not _eq(got, expected):
        g = np.asarray(got, dtype=float)
        record(cls, src, f"shape{np.asarray(expected,dtype=float).shape} {expected}",
               f"shape{g.shape} {g.tolist()}")


def check_xy(cls, src, exp_x, exp_y):
    """src sets x (sizes) and y (values); one case, both must match."""
    global cases
    cases += 1
    try:
        env = run(src)
        gx, gy = env["x"], env["y"]
    except Exception as e:
        record(cls, src, (exp_x, exp_y), f"ERROR {type(e).__name__}: {str(e)[:70]}")
        return
    if not (_eq(gx, exp_x) and _eq(gy, exp_y)):
        record(cls, src, (exp_x, exp_y),
               (np.asarray(gx, dtype=float).tolist(),
                np.asarray(gy, dtype=float).tolist()))


def check_error(cls, src):
    global cases
    cases += 1
    try:
        run(src)
    except mr.EvalError:
        return
    except Exception as e:  # raw Python leak
        record("D4-raw-leak", src, "EvalError", f"{type(e).__name__}: {str(e)[:70]}")
        return
    record(cls, src, "error", "no error")


def lit(A):
    """2-D int array -> MATLAB literal."""
    return "[" + ";".join(" ".join(str(int(v)) for v in row) for row in A) + "]"


def rand_mat(m=None, n=None, lo=-3, hi=5):
    m = m or rng.randint(1, 4)
    n = n or rng.randint(1, 4)
    return np.array([[rng.randint(lo, hi) for _ in range(n)]
                     for _ in range(m)], dtype=float)


def orient(A, vals):
    """find/logical orientation: row vector -> row, else column."""
    vals = list(vals)
    if A.shape[0] == 1 and A.shape[1] > 1:
        return [vals] if vals else [[]]
    return [[v] for v in vals] if vals else np.zeros((0, 1))


# ---------------------------------------------------------------- find
for _ in range(160):
    kind = rng.randint(0, 2)
    if kind == 0:
        A = rand_mat(1, rng.randint(1, 6))
    elif kind == 1:
        A = rand_mat(rng.randint(1, 6), 1)
    else:
        A = rand_mat()
    flat = A.flatten(order="F")
    idx = [i + 1 for i, v in enumerate(flat) if v != 0]
    mode = rng.randint(0, 2)
    if mode == 0:
        check("find", f"x=find({lit(A)})", orient(A, idx))
    else:
        k = rng.randint(1, 6)
        direction = rng.choice(["first", "last"])
        sel = idx[:k] if direction == "first" else idx[-k:]
        check("find-k", f"x=find({lit(A)},{k},'{direction}')",
              orient(A, sel))
# find [row,col,v], sizes + values in one case
for _ in range(120):
    kind = rng.randint(0, 2)
    if kind == 0:
        A = rand_mat(1, rng.randint(1, 6))
    elif kind == 1:
        A = rand_mat(rng.randint(1, 6), 1)
    else:
        A = rand_mat()
    m = A.shape[0]
    flat = A.flatten(order="F")
    idx = [i + 1 for i, v in enumerate(flat) if v != 0]
    rows = [(i - 1) % m + 1 for i in idx]
    cols = [(i - 1) // m + 1 for i in idx]
    vals = [flat[i - 1] for i in idx]
    rowvec = A.shape[0] == 1 and A.shape[1] > 1
    sz = [1, len(idx)] if rowvec else [len(idx), 1]
    exp_x = [sz + sz + sz]
    exp_y = [[r, c, v] for r, c, v in zip(rows, cols, vals)] or np.zeros((0, 3))
    cls = "D3-find-rcv-orient" if rowvec else "find-rcv"
    check_xy(cls, f"[r,c,v]=find({lit(A)}); x=[size(r) size(c) size(v)];"
                  f" y=[r(:) c(:) v(:)]", exp_x, exp_y)
# find on 3-D (col folds remaining dims) via reshape literal
for _ in range(30):
    m, n, p = rng.randint(2, 3), rng.randint(2, 3), rng.randint(2, 3)
    A = np.arange(1, m * n * p + 1, dtype=float).reshape((m, n, p), order="F")
    A[rng.randrange(m), rng.randrange(n), rng.randrange(p)] = 0
    flat = A.flatten(order="F")
    idx = [i + 1 for i, v in enumerate(flat) if v != 0]
    src = (f"A=reshape({lit(flat.reshape(1, -1))},{m},{n},{p});"
           f" [r,c,v]=find(A); x=[size(r) size(c) size(v)];"
           f" y=[r(:) c(:) v(:)]")
    exp_y = [[(i - 1) % m + 1, (i - 1) // m + 1, flat[i - 1]] for i in idx]
    check_xy("find-3d", src, [[len(idx), 1] * 3], exp_y)
# nonzeros: always a column
for _ in range(40):
    A = rand_mat() if rng.random() < .5 else rand_mat(1, rng.randint(1, 6))
    vals = [v for v in A.flatten(order="F") if v != 0]
    check("nonzeros", f"x=nonzeros({lit(A)})",
          [[v] for v in vals] if vals else np.zeros((0, 1)))

# ------------------------------------------------------- ind2sub/sub2ind
for _ in range(140):
    dims = [rng.randint(1, 4) for _ in range(rng.choice([2, 2, 3]))]
    total = int(np.prod(dims))
    cnt = rng.randint(1, 5)
    idx = [rng.randint(1, total) for _ in range(cnt)]
    subs = np.unravel_index([i - 1 for i in idx], dims, order="F")
    names = ["i", "j", "k"][:len(dims)]
    col = rng.random() < .5
    idx_lit = "[" + (";".join(map(str, idx)) if col else " ".join(map(str, idx))) + "]"
    sz = [cnt, 1] if col else [1, cnt]
    src = (f"[{','.join(names)}]=ind2sub([{ ' '.join(map(str,dims))}],{idx_lit});"
           f" x=[{' '.join('size(%s)' % s for s in names)}];"
           f" y=[{' '.join(s + '(:)' for s in names)}]")
    exp_y = [[float(subs[d][t]) + 1 for d in range(len(dims))]
             for t in range(cnt)]
    check_xy("ind2sub", src, [sz * len(dims)], exp_y)
    # sub2ind inverse, same shape
    sub_lits = []
    for d in range(len(dims)):
        vals = [str(int(subs[d][t]) + 1) for t in range(cnt)]
        sub_lits.append("[" + (";".join(vals) if col else " ".join(vals)) + "]")
    exp = [[float(v)] for v in idx] if col else [[float(v) for v in idx]]
    check("sub2ind", f"x=sub2ind([{' '.join(map(str,dims))}],"
                     f"{','.join(sub_lits)})", exp)
# extra ind2sub outputs are 1; scalar subscript broadcast in sub2ind
for _ in range(20):
    m, n = rng.randint(2, 4), rng.randint(2, 4)
    i = rng.randint(1, m * n)
    r, c = (i - 1) % m + 1, (i - 1) // m + 1
    check("ind2sub-extra", f"[a,b,d]=ind2sub([{m} {n}],{i}); x=[a b d]",
          [[r, c, 1]])
    check("sub2ind-scalar", f"x=sub2ind([{m} {n}],[1 {m}],{c})",
          [[1 + (c - 1) * m, m + (c - 1) * m]])

# ------------------------------------------------------- linear indexing
for _ in range(180):
    kind = rng.randint(0, 2)
    if kind == 0:
        A = rand_mat(1, rng.randint(2, 6))
    elif kind == 1:
        A = rand_mat(rng.randint(2, 6), 1)
    else:
        A = rand_mat(rng.randint(2, 4), rng.randint(2, 4))
    flat = A.flatten(order="F")
    cnt = rng.randint(1, 5)
    idx = [rng.randint(1, len(flat)) for _ in range(cnt)]
    vals = [flat[i - 1] for i in idx]
    shape = rng.randint(0, 2)
    exp = None
    if shape == 0:
        idx_lit, exp = "[" + " ".join(map(str, idx)) + "]", None
    elif shape == 1:
        idx_lit, exp = "[" + ";".join(map(str, idx)) + "]", None
    else:
        idx_lit = "[" + ";".join(" ".join(map(str, idx[t:t + 2]))
                                 for t in range(0, cnt - cnt % 2, 2)) + "]"
        if cnt % 2 or cnt == 2:
            idx_lit = "[" + " ".join(map(str, idx)) + "]"
            shape = 0
        else:
            exp = [[vals[t], vals[t + 1]] for t in range(0, cnt, 2)]
    if exp is None:
        if A.shape[0] == 1:      # row vector keeps orientation
            exp = [vals]
        elif A.shape[1] == 1:    # column vector keeps orientation
            exp = [[v] for v in vals]
        elif shape == 0:
            exp = [vals]
        else:
            exp = [[v] for v in vals]
    check("linear", f"A={lit(A)}; x=A({idx_lit})", exp)
for _ in range(40):  # A(:) column, empty index shapes, typed index
    A = rand_mat(rng.randint(2, 4), rng.randint(2, 4))
    flat = A.flatten(order="F")
    check("colon-all", f"A={lit(A)}; x=A(:)", [[v] for v in flat])
    check("empty-idx", f"A={lit(A)}; x=size(A(zeros(0,1)))", [[0, 1]])
    check("empty-idx", f"A={lit(A)}; x=size(A(zeros(1,0)))", [[1, 0]])
    i = rng.randint(1, len(flat))
    check("typed-idx", f"A={lit(A)}; x=A(uint8({i}))", [[flat[i - 1]]])
    check("typed-idx", f"A={lit(A)}; x=A(int32({i}))", [[flat[i - 1]]])

# ---------------------------------------------------- subscript indexing
for _ in range(160):
    A = rand_mat(rng.randint(2, 4), rng.randint(2, 4))
    m, n = A.shape
    rows = [rng.randint(1, m) for _ in range(rng.randint(1, 3))]
    cols = [rng.randint(1, n) for _ in range(rng.randint(1, 3))]
    exp = [[A[r - 1, c - 1] for c in cols] for r in rows]
    check("subscript", f"A={lit(A)}; x=A([{ ' '.join(map(str,rows))}],"
                       f"[{ ' '.join(map(str,cols))}])", exp)
    # colon / end forms
    form = rng.randint(0, 4)
    if form == 0:
        c = rng.randint(1, n)
        check("colon-end", f"A={lit(A)}; x=A(:,{c})",
              [[A[r, c - 1]] for r in range(m)])
    elif form == 1:
        r = rng.randint(1, m)
        check("colon-end", f"A={lit(A)}; x=A({r},:)",
              [[A[r - 1, c] for c in range(n)]])
    elif form == 2:
        check("colon-end", f"A={lit(A)}; x=A(end,end)", [[A[-1, -1]]])
    elif form == 3:
        check("colon-end", f"A={lit(A)}; x=A(end:-1:1,end:-1:1)",
              A[::-1, ::-1].tolist())
    else:
        check("colon-end", f"A={lit(A)}; x=A(1:end-1,:)",
              A[:-1, :].tolist() if m > 1 else [[]])
for _ in range(50):  # 3-D slices and subscript folding
    m, n, p = 2, 3, rng.randint(2, 3)
    A = np.arange(1, m * n * p + 1, dtype=float).reshape((m, n, p), order="F")
    base = f"A=reshape(1:{m*n*p},{m},{n},{p}); "
    page = rng.randint(1, p)
    check("slice-3d", base + f"x=A(:,:,{page})", A[:, :, page - 1].tolist())
    r = rng.randint(1, m)
    check("slice-3d", base + f"x=A({r},:,end)",
          [[A[r - 1, c, -1] for c in range(n)]])
    folded = A.reshape(m, -1, order="F")
    j = rng.randint(1, n * p)
    check("fold", base + f"x=A(:,{j})", [[folded[0, j - 1]], [folded[1, j - 1]]])
    check("fold", base + f"x=A({r},:)", [folded[r - 1].tolist()])
# trailing singleton subscripts: slice forms green, scalar forms D1
for _ in range(30):
    A = rand_mat(rng.randint(2, 3), rng.randint(2, 3))
    check("trailing-slice", f"A={lit(A)}; x=A(:,:,1)", A.tolist())
    r, c = rng.randint(1, A.shape[0]), rng.randint(1, A.shape[1])
    check("D1-trailing-scalar", f"A={lit(A)}; x=A({r},{c},1)",
          [[A[r - 1, c - 1]]])
    check("D1-trailing-scalar", f"A={lit(A)}; x=A({r},{c},1,1)",
          [[A[r - 1, c - 1]]])
    check("D1-trailing-scalar", f"A={lit(A)}; A({r},{c},1)=99; x=A({r},{c})",
          [[99]])

# ------------------------------------------------------ logical indexing
for _ in range(160):
    kind = rng.randint(0, 2)
    if kind == 0:
        A = rand_mat(1, rng.randint(2, 6))
    elif kind == 1:
        A = rand_mat(rng.randint(2, 6), 1)
    else:
        A = rand_mat(rng.randint(2, 4), rng.randint(2, 4))
    mask = np.array([[rng.random() < .5 for _ in range(A.shape[1])]
                     for _ in range(A.shape[0])])
    if rng.random() < .25:
        mask[:] = False
    flat_a, flat_m = A.flatten(order="F"), mask.flatten(order="F")
    vals = [flat_a[i] for i in range(len(flat_a)) if flat_m[i]]
    mask_lit = "[" + ";".join(" ".join("true" if v else "false" for v in row)
                               for row in mask) + "]"
    cls = "logical"
    if A.shape[0] == 1 and not vals:
        cls = "D2-logical-empty-orient"
    check(cls, f"A={lit(A)}; x=A({mask_lit})", orient(A, vals))
for _ in range(60):  # short mask pads false; row/col masks
    A = rand_mat(rng.randint(2, 4), rng.randint(2, 4))
    m, n = A.shape
    short = [rng.random() < .5 for _ in range(rng.randint(1, m * n - 1))]
    flat = A.flatten(order="F")
    vals = [flat[i] for i, b in enumerate(short) if b]
    lit_s = "[" + " ".join("true" if b else "false" for b in short) + "]"
    check("logical-short", f"A={lit(A)}; x=A({lit_s})",
          [[v] for v in vals] if vals else np.zeros((0, 1)))
    rmask = [rng.random() < .5 for _ in range(m)]
    exp = A[[i for i, b in enumerate(rmask) if b], :]
    check("logical-rows",
          f"A={lit(A)}; x=A([{';'.join('true' if b else 'false' for b in rmask)}],:)",
          exp)
    cmask = [rng.random() < .5 for _ in range(n)]
    exp = A[:, [i for i, b in enumerate(cmask) if b]]
    check("logical-cols",
          f"A={lit(A)}; x=A(:,[{' '.join('true' if b else 'false' for b in cmask)}])",
          exp)

# ------------------------------------------------- assignment and growth
for _ in range(160):
    A = rand_mat(rng.randint(1, 3), rng.randint(1, 3))
    m, n = A.shape
    form = rng.randint(0, 5)
    if form == 0:  # linear assign, duplicates last-wins
        cnt = rng.randint(1, 4)
        idx = [rng.randint(1, m * n) for _ in range(cnt)]
        rhs = [rng.randint(10, 99) for _ in range(cnt)]
        B = A.copy()
        flat = B.flatten(order="F")
        for i, v in zip(idx, rhs):
            flat[i - 1] = v
        B = flat.reshape((m, n), order="F")
        check("assign-linear",
              f"A={lit(A)}; A([{ ' '.join(map(str,idx))}])="
              f"[{ ' '.join(map(str,rhs))}]; x=A", B.tolist())
    elif form == 1:  # scalar fill via mask
        mask = A > 0
        B = np.where(mask, 9, A)
        check("assign-mask", f"A={lit(A)}; A(A>0)=9; x=A", B.tolist())
    elif form == 2:  # A(:)=vector fills column-major
        rhs = [rng.randint(10, 99) for _ in range(m * n)]
        B = np.array(rhs, dtype=float).reshape((m, n), order="F")
        check("assign-colon",
              f"A={lit(A)}; A(:)=[{ ' '.join(map(str,rhs))}]; x=A", B.tolist())
    elif form == 3:  # subscript growth with zero fill
        r, c = m + rng.randint(1, 2), n + rng.randint(1, 2)
        B = np.zeros((r, c)); B[:m, :n] = A; B[r - 1, c - 1] = 9
        check("growth-subscript", f"A={lit(A)}; A({r},{c})=9; x=A", B.tolist())
    elif form == 4:  # linear growth on a matrix: rows fixed, cols grow
        i = m * n + rng.randint(1, 2 * m)
        if m == 1:
            B = np.zeros((1, i)); B[0, :n] = A[0]; B[0, i - 1] = 9
        elif n == 1:
            B = np.zeros((i, 1)); B[:m, 0] = A[:, 0]; B[i - 1, 0] = 9
        else:
            cols = (i + m - 1) // m
            B = np.zeros((m, cols)); B[:m, :n] = A
            B[(i - 1) % m, (i - 1) // m] = 9
        check("growth-linear", f"A={lit(A)}; A({i})=9; x=A", B.tolist())
    else:  # append via end+1 on a row vector
        v = rand_mat(1, rng.randint(1, 4))
        B = np.hstack([v, [[9]]])
        check("growth-end", f"A={lit(v)}; A(end+1)=9; x=A", B.tolist())
for _ in range(30):  # cell/char indexed assignment + growth
    check("assign-cell", "C={10 20}; C{4}=9; x=[C{1} isempty(C{3}) C{4}]",
          [[10, 1, 9]])
    check("assign-char", "t='abc'; t(2)='x'; x=double(t)", [[97, 120, 99]])
    check("assign-char", "t='abc'; t(end+1)='!'; x=double(t)",
          [[97, 98, 99, 33]])

# ---------------------------------------------------------------- errors
for src in [
    "A=[1 2;3 4]; x=A(0)", "A=[1 2;3 4]; x=A(-1)",
    "A=[1 2;3 4]; x=A(1.5)", "A=[1 2;3 4]; x=A(5)",
    "A=[1 2;3 4]; x=A(3,1)", "A=[1 2;3 4]; x=A(1,3)",
    "A=[1 2 3]; x=A(NaN)", "A=[1 2 3]; x=A(Inf)",
    "A=[1 2 3]; x=A([true false false true])",
    "A=[1 2;3 4]; x=A([true;false;true],:)",
    "x=find([1 2],-1)", "x=find([1 2],1.5)",
    "x=find([1 2],1,'middle')",
    "[i,j]=ind2sub([3 4],0)", "[i,j]=ind2sub([3 4],13)",
    "x=sub2ind([3 4],4,1)", "x=sub2ind([3 4],1,5)",
    "x=sub2ind([3 4],0,1)",
    "A=[1 2;3 4]; A(2,:)=[7 8 9]; x=A",
    "A=[1 2;3 4]; A([1 2],:)=[7 8]; x=A",
    "A=[1 2;3 4]; x=A(1,1,2)",
    "A=[]; x=A(end)",
]:
    check_error("errors", src)

print(f"cases={cases} mismatches={sum(mismatch.values())} "
      f"classes={len(mismatch)}")
for cls in sorted(mismatch):
    print(f"{cls}: {mismatch[cls]}")
    for src, exp, got in examples[cls]:
        print(f"  {src}\n    expected {exp}\n    got      {got}")
