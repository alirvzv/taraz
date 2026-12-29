#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1046 differential fuzzer: array-manipulation family (Lane 2).

Family: reshape / repmat / flip / fliplr / flipud / rot90 /
permute / ipermute / squeeze / cat / horzcat / vertcat /
transpose (.' and ') / diag / tril / triu / circshift.
Not previously fuzzed as a family (recent lanes: sort+NaN 1002,
cumulative 1007, set ops 1011, strings 1016, polynomial 1021,
logical/bitwise 1026, indexing/find 1031, descriptive statistics
1036, min/max 1041).

Oracle: documented MATLAB semantics (MathWorks reference pages)
computed independently in Python/NumPy, column-major throughout:
  - reshape fills columnwise; one [] dimension is inferred; numel
    must match; two [] or a negative/noninteger size errors.
  - repmat(A,r,c) / repmat(A,[r c]) / repmat(A,r,c,p) tiles A;
    a zero replication count yields an empty array.
  - flip(A) flips along the first nonsingleton dimension;
    flip(A,dim) along dim; fliplr/flipud flip columns/rows.
  - rot90(A,k) rotates counterclockwise k*90 degrees in the plane
    of the first two dimensions; k any integer (mod 4).
  - permute(A,order) rearranges dimensions; ipermute is its
    inverse; order must be a permutation of 1:ndims.
  - squeeze removes singleton dimensions; a lone remaining
    dimension becomes a column vector; a row vector stays a row.
  - cat(dim,...) concatenates along dim (sizes must agree on all
    other dimensions); horzcat/vertcat are dim 2/1; [] is absorbed.
  - A.' is transpose, A' is conjugate transpose.
  - diag(v,k) builds a matrix with v on diagonal k; diag(A,k)
    extracts diagonal k as a column vector.
  - tril/triu(A,k) keep elements on/below (on/above) diagonal k.
  - circshift(A,[r c]) shifts circularly; positive r shifts down;
    circshift(A,k) shifts along the first nonsingleton dimension.
  - logical input keeps logical class through these rearrangements.
Deliberately not asserted (oracle not certain enough): reshape of
empty non-[] shapes, cat dimension beyond ndims+1 padding shape,
shiftdim, flip of a dimension beyond ndims.
Limitation, stated plainly: Octave is not available to this lane,
so there is no Octave oracle; the reference is the documented
MATLAB semantics above plus independent NumPy computation.
Seed fixed.  Exit code 1 if any mismatch.
"""
import sys

import numpy as np

import mr

rng = np.random.default_rng(10461046)
cases = 0
mismatch = {}
examples = {}


def fmt(x):
    if np.iscomplexobj(x) or isinstance(x, complex):
        return f"({x.real:.17g}{x.imag:+.17g}i)"
    if np.isnan(x):
        return "NaN"
    if np.isinf(x):
        return "Inf" if x > 0 else "-Inf"
    return f"{float(x):.17g}"


def lit(A):
    """MATLAB literal / construction statements for a 2-D or 3-D array."""
    A = np.asarray(A)
    if A.dtype == bool:
        body = ";".join(" ".join("1" if v else "0" for v in row) for row in A)
        return f"logical([{body}])"
    if A.ndim == 2:
        if A.size == 0:
            return f"zeros({A.shape[0]},{A.shape[1]})"
        body = ";".join(" ".join(fmt(v) for v in row) for row in A)
        return f"[{body}]"
    pages = []
    for p in range(A.shape[2]):
        body = ";".join(" ".join(fmt(v) for v in row) for row in A[:, :, p])
        pages.append(f"A(:,:,{p + 1})=[{body}];")
    return f"A=zeros({A.shape[0]},{A.shape[1]},{A.shape[2]});" + "".join(pages)


def run(expr, A=None):
    src = ""
    if A is not None:
        s = lit(A)
        src = (s + "y=" + expr + ";") if s.startswith("A=") else f"A={s};y={expr};"
    else:
        src = f"y={expr};"
    return mr.run_source(src).env["y"]


def same(got, exp):
    got = np.asarray(got)
    exp = np.asarray(exp)
    # MATLAB arrays are at least 2-D; a trailing singleton 3rd dim in
    # either side is the same array.
    g, e = got.shape, exp.shape
    while len(g) > 2 and g[-1] == 1:
        g = g[:-1]
    while len(e) > 2 and e[-1] == 1:
        e = e[:-1]
    if g != e:
        return False
    if exp.dtype == bool and got.dtype != bool:
        return False
    gv, ev = got.ravel(), exp.ravel()
    if np.iscomplexobj(ev) or np.iscomplexobj(gv):
        gv, ev = gv.astype(complex), ev.astype(complex)
        return bool(np.all((gv == ev) | (np.isnan(gv.real) & np.isnan(ev.real))))
    gv, ev = gv.astype(float), ev.astype(float)
    return bool(np.all((gv == ev) | (np.isnan(gv) & np.isnan(ev))))


def check(cls, expr, exp, A=None, expect_error=False):
    global cases
    cases += 1
    try:
        got = run(expr, A)
    except Exception as e:  # noqa: BLE001
        if expect_error:
            return
        mismatch[cls] = mismatch.get(cls, 0) + 1
        examples.setdefault(cls, f"{expr} -> ERROR {type(e).__name__}: {e}")
        return
    if expect_error:
        mismatch[cls] = mismatch.get(cls, 0) + 1
        examples.setdefault(cls, f"{expr} -> no error, got shape {np.asarray(got).shape}")
        return
    if not same(got, exp):
        mismatch[cls] = mismatch.get(cls, 0) + 1
        examples.setdefault(
            cls,
            f"{expr} -> got shape {np.asarray(got).shape} "
            f"{np.asarray(got).ravel()[:8]} exp shape {np.asarray(exp).shape} "
            f"{np.asarray(exp).ravel()[:8]}",
        )


def rand_mat(r, c, kind="real"):
    if kind == "complex":
        return (rng.integers(-5, 6, (r, c)) + 1j * rng.integers(-5, 6, (r, c))).astype(complex)
    if kind == "logical":
        return rng.random((r, c)) < 0.5
    A = rng.integers(-9, 10, (r, c)).astype(float)
    if rng.random() < 0.25 and A.size:
        A.flat[rng.integers(0, A.size)] = np.nan
    if rng.random() < 0.15 and A.size:
        A.flat[rng.integers(0, A.size)] = np.inf * rng.choice([-1, 1])
    return A


# ---- reshape -------------------------------------------------------------
for _ in range(220):
    n = int(rng.integers(1, 37))
    divs = [d for d in range(1, n + 1) if n % d == 0]
    r = int(rng.choice(divs)); c = n // r
    A = rand_mat(r, c, rng.choice(["real", "real", "complex", "logical"]))
    form = rng.random()
    if form < 0.4:
        r2 = int(rng.choice(divs)); c2 = n // r2
        check("reshape", f"reshape(A,{r2},{c2})", A.reshape((r2, c2), order="F"), A)
    elif form < 0.6:
        r2 = int(rng.choice(divs))
        check("reshape-infer", f"reshape(A,{r2},[])", A.reshape((r2, n // r2), order="F"), A)
    elif form < 0.75:
        check("reshape-vec", "reshape(A,[],1)", A.reshape((n, 1), order="F"), A)
    elif form < 0.9:
        p = int(rng.choice(divs)); rest = n // p
        d2 = [d for d in range(1, rest + 1) if rest % d == 0]
        r2 = int(rng.choice(d2)); c2 = rest // r2
        check("reshape-3d", f"reshape(A,{r2},{c2},{p})",
              A.reshape((r2, c2, p), order="F"), A)
    else:
        check("reshape-szvec", f"reshape(A,[{c} {r}])", A.reshape((c, r), order="F"), A)
for expr in ["reshape([1 2 3],2,2)", "reshape([1 2 3 4],[],[])",
             "reshape([1 2 3 4],-2,2)", "reshape([1 2 3 4],1.5,2)"]:
    check("reshape-error", expr, None, expect_error=True)

# ---- repmat --------------------------------------------------------------
for _ in range(140):
    r, c = int(rng.integers(1, 5)), int(rng.integers(1, 5))
    A = rand_mat(r, c, rng.choice(["real", "complex", "logical"]))
    rr, cc = int(rng.integers(0, 4)), int(rng.integers(0, 4))
    form = rng.random()
    if form < 0.5:
        exp = np.tile(A, (rr, cc)) if rr and cc else np.zeros((r * rr, c * cc))
        check("repmat", f"repmat(A,{rr},{cc})", exp, A)
    elif form < 0.75:
        exp = np.tile(A, (rr, cc)) if rr and cc else np.zeros((r * rr, c * cc))
        check("repmat-vec", f"repmat(A,[{rr} {cc}])", exp, A)
    else:
        pp = int(rng.integers(1, 4))
        exp = np.tile(A[:, :, None], (max(rr, 1), max(cc, 1), pp)) if rr and cc \
            else np.zeros((r * rr, c * cc, pp))
        check("repmat-3d", f"repmat(A,{rr},{cc},{pp})", exp, A)
check("repmat-scalar", "repmat(7,2,3)", np.full((2, 3), 7.0))

# ---- flip / fliplr / flipud ----------------------------------------------
for _ in range(180):
    if rng.random() < 0.3:
        A = rand_mat(int(rng.integers(1, 5)), int(rng.integers(1, 5)))
        A = np.stack([A, rand_mat(A.shape[0], A.shape[1])], axis=2)
    else:
        A = rand_mat(int(rng.integers(1, 6)), int(rng.integers(1, 6)),
                     rng.choice(["real", "complex", "logical"]))
    form = rng.random()
    if form < 0.35:
        dim = int(rng.integers(1, A.ndim + 1))
        check("flip-dim", f"flip(A,{dim})", np.flip(A, axis=dim - 1), A)
    elif form < 0.55:
        ax = next((i for i, s in enumerate(A.shape) if s > 1), 0)
        check("flip-default", "flip(A)", np.flip(A, axis=ax), A)
    elif form < 0.75 and A.ndim == 2:
        check("fliplr", "fliplr(A)", np.fliplr(A), A)
    elif A.ndim == 2:
        check("flipud", "flipud(A)", np.flipud(A), A)
for expr in ["flip([1 2;3 4],0)", "flip([1 2;3 4],-1)", "flip([1 2;3 4],1.5)"]:
    check("flip-error", expr, None, expect_error=True)

# ---- rot90 ---------------------------------------------------------------
for _ in range(120):
    r, c = int(rng.integers(1, 6)), int(rng.integers(1, 6))
    A = rand_mat(r, c, rng.choice(["real", "complex", "logical"]))
    k = int(rng.integers(-6, 7))
    check("rot90", f"rot90(A,{k})", np.rot90(A, k), A)
    check("rot90-default", "rot90(A)", np.rot90(A, 1), A)

# ---- permute / ipermute --------------------------------------------------
for _ in range(140):
    shape = tuple(int(rng.integers(1, 5)) for _ in range(3))
    A = rng.integers(-9, 10, shape).astype(float)
    order = list(rng.permutation([1, 2, 3]))
    exp = np.transpose(A, [o - 1 for o in order])
    ostr = "[" + " ".join(map(str, order)) + "]"
    check("permute", f"permute(A,{ostr})", exp, A)
    check("ipermute-roundtrip", f"ipermute(permute(A,{ostr}),{ostr})", A, A)
for expr in ["permute(ones(2,3,2),[1 1 2])", "permute(ones(2,3,2),[1 2])",
             "permute(ones(2,3),[2 3])"]:
    check("permute-error", expr, None, expect_error=True)

# ---- squeeze -------------------------------------------------------------
for shape in [(1, 3, 1), (3, 1, 1), (1, 1, 3), (2, 1, 3), (1, 4, 2),
              (2, 3, 1), (1, 1, 1), (4, 1, 2)]:
    for _ in range(6):
        A = rng.integers(-9, 10, shape).astype(float)
        kept = [s for s in shape if s > 1]
        if len(kept) == 0:
            exp = A.reshape(1, 1)
        elif len(kept) == 1:
            exp = A.reshape(kept[0], 1)  # lone dimension -> column
        else:
            exp = A.reshape(kept)
        # build via reshape of a vector literal (values in column order)
        vec = "[" + " ".join(fmt(v) for v in A.ravel(order="F")) + "]"
        check("squeeze", f"squeeze(reshape({vec},{shape[0]},{shape[1]},{shape[2]}))", exp)
check("squeeze-rowvec", "squeeze([1 2 3])", np.array([[1.0, 2, 3]]))
check("squeeze-colvec", "squeeze([1;2;3])", np.array([[1.0], [2], [3]]))
check("squeeze-scalar", "squeeze(5)", np.array([[5.0]]))

# ---- cat / horzcat / vertcat ---------------------------------------------
for _ in range(160):
    form = rng.random()
    if form < 0.35:
        r = int(rng.integers(1, 5))
        A = rand_mat(r, int(rng.integers(1, 5))); B = rand_mat(r, int(rng.integers(1, 5)))
        check("horzcat", f"[A {lit(B)}]", np.hstack([A, B]), A)
        check("cat2", f"cat(2,A,{lit(B)})", np.hstack([A, B]), A)
    elif form < 0.6:
        c = int(rng.integers(1, 5))
        A = rand_mat(int(rng.integers(1, 5)), c); B = rand_mat(int(rng.integers(1, 5)), c)
        check("vertcat", f"[A;{lit(B)}]", np.vstack([A, B]), A)
        check("cat1", f"cat(1,A,{lit(B)})", np.vstack([A, B]), A)
    elif form < 0.8:
        A = rand_mat(2, 3); B = rand_mat(2, 3)
        check("cat3", f"cat(3,A,{lit(B)})", np.stack([A, B], axis=2), A)
    else:
        A = rand_mat(2, 3)
        check("cat-empty", "cat(2,A,[])", A, A)
        check("horzcat-empty", "[[] A]", A, A)
for expr in ["cat(1,[1 2],[1 2 3])", "cat(2,[1;2],[1;2;3])", "[1 2;1 2 3]"]:
    check("cat-error", expr, None, expect_error=True)

# ---- transpose -----------------------------------------------------------
for _ in range(80):
    A = rand_mat(int(rng.integers(1, 6)), int(rng.integers(1, 6)),
                 rng.choice(["real", "complex", "logical"]))
    check("transpose", "A.'", A.T, A)
    check("ctranspose", "A'", np.conj(A).T if np.iscomplexobj(A) else A.T, A)

# ---- diag ----------------------------------------------------------------
for _ in range(160):
    if rng.random() < 0.5:
        n = int(rng.integers(1, 7))
        v = rand_mat(1, n, rng.choice(["real", "complex"]))[0]
        k = int(rng.integers(-3, 4))
        exp = np.diag(v, k)
        check("diag-build", f"diag({lit(v[None, :])},{k})", exp)
        check("diag-build-col", f"diag({lit(v[:, None])},{k})", exp)
    else:
        A = rand_mat(int(rng.integers(1, 7)), int(rng.integers(1, 7)),
                     rng.choice(["real", "complex"]))
        k = int(rng.integers(-4, 5))
        if min(A.shape) == 1:
            # diag of a vector/scalar builds a matrix, even with k
            check("diag-build-vec", f"diag(A,{k})", np.diag(A.ravel(), k), A)
        else:
            d = np.diag(A, k)
            check("diag-extract", f"diag(A,{k})", d.reshape(-1, 1) if d.size else np.zeros((0, 1)), A)

# ---- tril / triu ---------------------------------------------------------
for _ in range(120):
    A = rand_mat(int(rng.integers(1, 7)), int(rng.integers(1, 7)),
                 rng.choice(["real", "complex"]))
    k = int(rng.integers(-4, 5))
    check("tril", f"tril(A,{k})", np.tril(A, k), A)
    check("triu", f"triu(A,{k})", np.triu(A, k), A)

# ---- circshift -----------------------------------------------------------
for _ in range(120):
    A = rand_mat(int(rng.integers(1, 6)), int(rng.integers(1, 6)),
                 rng.choice(["real", "complex", "logical"]))
    sr, sc = int(rng.integers(-7, 8)), int(rng.integers(-7, 8))
    check("circshift", f"circshift(A,[{sr} {sc}])",
          np.roll(A, (sr, sc), axis=(0, 1)), A)
    ax = next((i for i, s in enumerate(A.shape) if s > 1), 0)
    check("circshift-scalar", f"circshift(A,{sr})", np.roll(A, sr, axis=ax), A)

print(f"cases={cases} mismatches={sum(mismatch.values())}")
for cls in sorted(mismatch):
    print(f"  {cls}: {mismatch[cls]}  e.g. {examples[cls]}")
sys.exit(1 if mismatch else 0)
