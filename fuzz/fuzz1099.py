#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1099 differential fuzzer: sparse matrices, second pass (Lane 2).

First pass was step 362 (values vs scipy.sparse); its D1/D2/D4 claims
were rejected at step 365 against the MathWorks pages.  This pass
re-fuzzes values against scipy/NumPy AND the documented storage-class
propagation rules, which step 362 barely touched.

Oracle: scipy.sparse / NumPy for values where semantics coincide;
documented MATLAB semantics for storage class (MathWorks "Sparse
Matrix Operations": binary mixed operands are full unless the
operation preserves sparsity -- S+F, S*F, F\\S full, S.*F and S&F
sparse; concatenation of mixed operands is sparse; unary and
columnwise functions such as sum/max preserve storage; submatrix
indexing preserves storage unless the result is a scalar), the
sparse/spdiags pages (logical sparse supported, duplicate triplets
aggregate by sum for double and any for logical, zero values in v
ignored, spdiags B-column alignment: m<n superdiagonals from the
upper part and subdiagonals from the lower part, m>=n the reverse),
and comparison-with-scalar returning sparse logical (R~=0 sparse
logical; ~S and S>=T are the documented "big sparse" cases).
Densifying elementwise ops (2./S, S.^-2, S.^S, S./S) are full.

Not asserted (oracle uncertain / version-dependent): storage of
S==T and S==F (matrix-vs-matrix comparison), sortrows/unique/mean/
prod/any/all/var/std/median/mode/trapz storage, expm storage,
single-precision sparse (new in R2025a: sparse(single), single(S),
speye(n,'single') -- Taraz accepts the first, rejects the others),
integer triplet indices (docs now list them), sprandsym eigenvalue
vector form, erf(sparse) support, exact amd/colamd/dmperm orderings
(permutation validity only), nzmax after arithmetic.
"""
import math
import random
from collections import Counter

import numpy as np
from scipy import sparse as sp

import mr

SEED = 10991099
CASES = 0
ELEMENTS = 0
MISMATCHES = []  # (class, repro, got, want)


def run(src):
    return mr.run_source(src).env


def asarr(v):
    if isinstance(v, str):
        return v
    a = np.asarray(v)
    return a


def arr_eq(got, want):
    g, w = asarr(got), np.asarray(want)
    if isinstance(g, str) or isinstance(w, str):
        return g == w
    if g.shape != w.shape:
        # MATLAB scalars/vectors: allow 1x1 vs scalar only
        if g.size == 1 and w.size == 1:
            g, w = g.ravel(), w.ravel()
        else:
            return False
    if g.dtype.kind == "b" or w.dtype.kind == "b":
        return bool(np.array_equal(g.astype(bool), w.astype(bool)))
    g = g.astype(complex)
    w = w.astype(complex)
    both_nan = np.isnan(g) & np.isnan(w)
    close = np.isclose(g, w, rtol=1e-9, atol=1e-9, equal_nan=False)
    inf_eq = (g == w) & np.isinf(np.abs(g))
    return bool(np.all(close | both_nan | inf_eq))


def check(cls, src, want, var="y"):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    try:
        got = run(src)[var]
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:80], repr(want)[:80]))
        return
    if not arr_eq(got, want):
        MISMATCHES.append((cls, src, repr(asarr(got))[:100],
                           repr(np.asarray(want))[:100]))


def check_err(cls, src):
    global CASES
    CASES += 1
    try:
        run(src)
    except Exception:  # noqa: BLE001
        return
    MISMATCHES.append((cls, src, "no error", "error"))


def lit(A):
    """MATLAB matrix literal from a 2-D list/array of reals."""
    rows = []
    for row in np.atleast_2d(np.asarray(A, dtype=float)):
        rows.append(" ".join(repr(float(x)) for x in row))
    return "[" + ";".join(rows) + "]"


def vec(v):
    return "[" + " ".join(repr(float(x)) for x in v) + "]"


rng = random.Random(SEED)
np_rng = np.random.default_rng(SEED)


def rand_dense(m, n, density=0.45, complex_=False):
    A = np.zeros((m, n))
    for i in range(m):
        for j in range(n):
            if rng.random() < density:
                A[i, j] = rng.choice([-3, -2, -1, -0.5, 0.5, 1, 2, 3, 4])
    if complex_:
        B = np.zeros((m, n))
        for i in range(m):
            for j in range(n):
                if rng.random() < density:
                    B[i, j] = rng.choice([-2, -1, 1, 2])
        return A + 1j * B
    return A


def clit(A):
    rows = []
    for row in np.atleast_2d(A):
        cells = []
        for z in row:
            cells.append(f"({float(z.real)!r}{float(z.imag):+g}i)")
        rows.append(" ".join(cells))
    return "[" + ";".join(rows) + "]"


# ------------------------------------------------------------------
# 1. Triplet construction vs scipy (duplicates, zeros, scalar v/i/j)
# ------------------------------------------------------------------
for t in range(300):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    k = rng.randint(0, 12)
    ii = [rng.randint(1, m) for _ in range(k)]
    jj = [rng.randint(1, n) for _ in range(k)]
    vv = [rng.choice([-2, -1, 0, 0.5, 1, 3]) for _ in range(k)]
    want = sp.coo_matrix((vv, ([i - 1 for i in ii], [j - 1 for j in jj])),
                         shape=(m, n)).toarray()
    src = (f"S=sparse({vec(ii)},{vec(jj)},{vec(vv)},{m},{n});"
           f"y=[full(S)];")
    check("OK", src, want)
    check("OK", src.replace("y=[full(S)];", "y=nnz(S);"),
          float(np.count_nonzero(want)))
    # find: column-major order of nonzeros
    nz = [(i, j) for j in range(n) for i in range(m) if want[i, j] != 0]
    srcf = (f"S=sparse({vec(ii)},{vec(jj)},{vec(vv)},{m},{n});"
            f"[a,b,c]=find(S);y=[a b c];")
    farr = np.array([[i + 1, j + 1, want[i, j]] for i, j in nz],
                    dtype=float).reshape(-1, 3)
    if m == 1 and n > 1:  # find preserves row-vector orientation
        farr = np.hstack([farr[:, 0], farr[:, 1], farr[:, 2]]).reshape(1, -1) \
            if len(nz) else np.zeros((1, 0))
    check("OK", srcf, farr)
    check("OK", src.replace("y=[full(S)];", "y=nonzeros(S);"),
          np.array([want[i, j] for i, j in nz], dtype=float).reshape(-1, 1))

# scalar expansion in triplets (documented)
check("OK", "y=full(sparse([1 2],2,5));", [[0, 5], [0, 5]])
check("OK", "y=full(sparse(1,[1 2],[5 6]));", [[5, 6]])
check("OK", "y=full(sparse([1 2],[1 2],7));", [[7, 0], [0, 7]])
check("OK", "S=sparse([1 1],[1 1],[3 -3]);y=nnz(S);", 0.0)
check("OK", "S=sparse([1],[1],[0],2,3);y=[nnz(S) size(S)];", [[0, 2, 3]])
check("OK", "S=sparse(2,3);y=[nnz(S) size(S) issparse(S)];", [[0, 2, 3, 1]])
check("OK", "y=full(speye(2,4));", [[1, 0, 0, 0], [0, 1, 0, 0]])
check("OK", "y=full(speye(4,2));", [[1, 0], [0, 1], [0, 0], [0, 0]])
check("OK", "S=spalloc(3,4,7);y=[size(S) nzmax(S) nnz(S)];", [[3, 4, 7, 0]])
check("OK", "S=sparse([1],[1],[5],3,3,10);y=nzmax(S);", 10.0)
check("OK", "y=full(spconvert([1 2 5;2 1 6;3 4 0]));",
      [[0, 5, 0, 0], [6, 0, 0, 0], [0, 0, 0, 0]])
check("OK", "y=exist('sparse');", 5.0)

# ------------------------------------------------------------------
# 2. Arithmetic / indexing values vs NumPy
# ------------------------------------------------------------------
for t in range(160):
    m, n = rng.randint(2, 5), rng.randint(2, 5)
    A, B = rand_dense(m, n), rand_dense(m, n)
    F = rand_dense(m, n, density=0.9)
    base = f"S=sparse({lit(A)});T=sparse({lit(B)});F={lit(F)};"
    check("OK", base + "y=full(S+T);", A + B)
    check("OK", base + "y=full(S-T);", A - B)
    check("OK", base + "y=full(S.*T);", A * B)
    check("OK", base + "y=full(S.*F);", A * F)
    check("OK", base + "y=full(S+F);", A + F)
    check("OK", base + "y=full(S');", A.T)
    check("OK", base + "y=full(S*T');", A @ B.T)
    check("OK", base + "y=full(F*S');", F @ A.T)
    check("OK", base + "y=full([S T]);", np.hstack([A, B]))
    check("OK", base + "y=full([S;T]);", np.vstack([A, B]))
    check("OK", base + "y=full([S F]);", np.hstack([A, F]))
    check("OK", base + "y=full(kron(S,T));", np.kron(A, B))
    check("OK", base + "y=full(sum(S));", A.sum(axis=0, keepdims=True))
    check("OK", base + "y=full(sum(S,2));", A.sum(axis=1, keepdims=True))
    check("OK", base + "y=full(max(S));", A.max(axis=0, keepdims=True))
    check("OK", base + "y=full(min(S,[],2));", A.min(axis=1, keepdims=True))
    check("OK", base + "y=full(mean(S));", A.mean(axis=0, keepdims=True))
    check("OK", base + "y=full(prod(S));", A.prod(axis=0, keepdims=True))
    check("OK", base + "y=full(cumsum(S));", np.cumsum(A, axis=0))
    check("OK", base + "y=full(diag(S));",
          np.diag(A).reshape(-1, 1) if m >= 1 else A)
    check("OK", base + "y=full(tril(S));", np.tril(A))
    check("OK", base + "y=full(triu(S));", np.triu(A))
    check("OK", base + "y=full(S(1,:));", A[:1, :])
    check("OK", base + "y=full(S(:,end));", A[:, -1:])
    check("OK", base + "y=full(S(:));", A.reshape(-1, 1, order="F"))
    check("OK", base + "y=full(reshape(S,1,[]));",
          A.reshape(1, -1, order="F"))
    check("OK", base + "y=full(repmat(S,2,1));", np.vstack([A, A]))
    check("OK", base + "y=full(flipud(S));", A[::-1, :])
    check("OK", base + "y=full(fliplr(S));", A[:, ::-1])
    check("OK", base + "y=full(rot90(S));", np.rot90(A))
    check("OK", base + "y=full(circshift(S,1));", np.roll(A, 1, axis=0))
    check("OK", base + "y=full(spones(S));", (A != 0).astype(float))
    check("OK", base + "y=full(spfun(@(x) x.^2,S));", A * A)
    check("OK", base + "y=[nnz(S) numel(S)];",
          [[float(np.count_nonzero(A)), float(m * n)]])

# solves / factorizations on diagonally dominant systems
for t in range(60):
    n = rng.randint(2, 6)
    A = rand_dense(n, n, density=0.5)
    A[np.diag_indices(n)] += np.abs(A).sum(axis=1) + 2
    b = np_rng.integers(-3, 4, size=(n, 1)).astype(float)
    base = f"S=sparse({lit(A)});b={lit(b)};"
    check("OK", base + "y=full(S\\b);", np.linalg.solve(A, b))
    check("OK", base + "y=full(S\\sparse(b));", np.linalg.solve(A, b))
    check("OK", base + "y=full(inv(S));", np.linalg.inv(A))
    check("OK", base + "[L,U]=lu(S);y=full(L*U-S);", np.zeros((n, n)))
    check("OK", base + "y=det(S);", np.linalg.det(A))
    check("OK", base + "y=rank(S);", float(np.linalg.matrix_rank(A)))
    check("OK", base + "y=trace(S);", float(np.trace(A)))

for t in range(40):
    n = rng.randint(2, 5)
    A = rand_dense(n, n, density=0.6)
    A = A @ A.T + n * np.eye(n)  # SPD
    base = f"S=sparse({lit(A)});"
    check("OK", base + "[L,p]=chol(S);y=[p max(max(abs(full(L'*L)-full(S))))];",
          [[0, 0]])
    check("OK", base + "y=issparse(chol(S));", True)

# complex values
for t in range(60):
    m, n = rng.randint(2, 4), rng.randint(2, 4)
    A = rand_dense(m, n, complex_=True)
    base = f"S=sparse({clit(A)});"
    check("OK", base + "y=full(S);", A)
    check("OK", base + "y=full(S');", A.conj().T)
    check("OK", base + "y=full(S.');", A.T)
    check("OK", base + "y=full(real(S));", A.real)
    check("OK", base + "y=full(imag(S));", A.imag)
    check("OK", base + "y=full(conj(S));", A.conj())
    check("OK", base + "y=full(abs(S));", np.abs(A))
    check("OK", base + "y=nnz(S);", float(np.count_nonzero(A)))

# assignment / growth / deletion
for t in range(80):
    m, n = rng.randint(2, 4), rng.randint(2, 4)
    A = rand_dense(m, n)
    i, j = rng.randint(1, m + 2), rng.randint(1, n + 2)
    v = rng.choice([-2, 0, 3])
    W = np.zeros((max(m, i), max(n, j)))
    W[:m, :n] = A
    W[i - 1, j - 1] = v
    check("OK", f"S=sparse({lit(A)});S({i},{j})={v};y=full(S);", W)
    check("OK", f"S=sparse({lit(A)});S({i},{j})={v};y=nnz(S);",
          float(np.count_nonzero(W)))
check("OK", "S=sparse([1 0;0 2]);S(:,1)=[];y=full(S);", [[0], [2]])
check("OK", "S=sparse([1 0 2]);S(2)=[];y=full(S);", [[1, 2]])
check("OK", "S=sparse([1 0;0 2]);S(1,:)=[5 6];y=full(S);", [[5, 6], [0, 2]])
check("OK", "S=sparse([1 0;0 2]);S(:,3)=1;y=full(S);", [[1, 0, 1], [0, 2, 1]])
check("OK", "A=[1 2;3 4];A(1,1)=sparse(9);y=A;", [[9, 2], [3, 4]])
check("OK", "S=sparse([1 0;0 2]);S(S>0)=9;y=full(S);", [[9, 0], [0, 9]])
check("OK", "S=sparse([1 0;0 2]);S(S==0)=9;y=full(S);", [[1, 9], [9, 2]])

# ------------------------------------------------------------------
# 3. Documented storage-class propagation (values checked above)
# ------------------------------------------------------------------
S2 = "S=sparse([1 0;0 2]);F=[1 1;1 1];"
storage_true = [
    "S+T", "S.*T", "S.*F", "S&F", "S+0", "S*2", "2*S", "S/2", "-S",
    "S.^2", "abs(S)", "sin(S)", "sqrt(S)", "sum(S)", "sum(S,2)",
    "max(S)", "min(S)", "cumsum(S)", "diag(S)", "tril(S)", "triu(S)",
    "flipud(S)", "fliplr(S)", "rot90(S)", "circshift(S,1)",
    "kron(S,[1 1])", "blkdiag(S,[1])", "repmat(S,2,2)",
    "reshape(S,1,4)", "S(:)", "S(1,:)", "S([1 4])", "[S F]", "[S;F]",
    "cat(1,S,F)", "cat(2,S,F)", "transpose(S)", "S'", "inv(S)",
    "S\\sparse([1;1])", "spfun(@sin,S)", "spones(S)", "sort(S)",
    "diff(S)", "1i*S", "S+1i*S", "logical(S)", "accumarray([1;2],[3;4],[2 1],[],0,true)",
]
storage_false = [
    "S+F", "F+S", "S-F", "S*F", "F*S", "F\\S", "S\\[1;1]", "S/[1 0;0 1]",
    "S+1", "exp(S)", "log(S)", "eig(S)", "full(S)", "size(S)",
]
for expr in storage_true:
    check("OK", S2 + f"T=sparse([0 3;4 0]);y=issparse({expr});", True)
for expr in storage_false:
    check("OK", S2 + f"T=sparse([0 3;4 0]);y=issparse({expr});", False)
check("OK", S2 + "y=issparse(S(1,1));", False)  # scalar index -> full
check("OK", "y=issparse([0]*sparse([0 1 0]));", True)  # scalar operand

# ------------------------------------------------------------------
# 4. spdiags documented alignment, random rectangular
# ------------------------------------------------------------------
def spdiags_extract(A, d):
    m, n = A.shape
    B = np.zeros((min(m, n), len(d)))
    for k, dd in enumerate(d):
        for i in range(m):
            j = i + dd
            if 0 <= j < n:
                B[i if m < n else j, k] = A[i, j]
    return B


def spdiags_build(B, d, m, n):
    A = np.zeros((m, n))
    for k, dd in enumerate(d):
        for i in range(m):
            j = i + dd
            if 0 <= j < n:
                A[i, j] = B[i if m < n else j, k]
    return A


for t in range(200):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    A = rand_dense(m, n, density=0.7)
    d = sorted(rng.sample(range(-(m - 1), n), k=min(m + n - 1,
                                                     rng.randint(1, 3))))
    check("OK", f"y=full(spdiags(sparse({lit(A)}),{vec(d)}));",
          spdiags_extract(A, d))
    B = rand_dense(min(m, n), len(d), density=0.9)
    check("OK", f"y=full(spdiags({lit(B)},{vec(d)},{m},{n}));",
          spdiags_build(B, d, m, n))
    check("OK", f"y=issparse(spdiags({lit(B)},{vec(d)},{m},{n}));", True)

# ------------------------------------------------------------------
# 5. Logical sparse
# ------------------------------------------------------------------
for t in range(80):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    k = rng.randint(0, 10)
    ii = [rng.randint(1, m) for _ in range(k)]
    jj = [rng.randint(1, n) for _ in range(k)]
    vv = [rng.choice([0, 1]) for _ in range(k)]
    W = np.zeros((m, n), dtype=bool)
    for i, j, v in zip(ii, jj, vv):
        W[i - 1, j - 1] |= bool(v)  # logical aggregation is any
    vs = "[" + " ".join("true" if v else "false" for v in vv) + "]"
    src = f"S=sparse({vec(ii)},{vec(jj)},{vs},{m},{n});"
    check("OK", src + "y=full(S);", W)
    check("OK", src + "y=[nnz(S) issparse(S)];",
          [[float(W.sum()), 1]])
    if k:  # empty triplet lists carry no logical type
        check("OK", src + "y=class(S);", "logical")
check("OK", "S=sparse(logical([1 0;0 1]));y=[nnz(S) issparse(S)];",
      [[2, 1]])
check("OK", "S=sparse(logical([1 0;0 1]));y=class(S);", "logical")
check("OK", "T=sparse([1 2],[1 2],[true true]);y=full(double(T));",
      [[1, 0], [0, 1]])
check("OK", "T=sparse([1 2],[1 2],[true true]);y=issparse(double(T));", True)
check("OK", "S=sparse([1 0;0 2]);y=full(logical(S));",
      [[True, False], [False, True]])

# ------------------------------------------------------------------
# 6. Random generators: shape/density/symmetry contracts only
# ------------------------------------------------------------------
for t in range(40):
    m, n = rng.randint(2, 8), rng.randint(2, 8)
    check("OK", f"S=sprand({m},{n},0);y=[size(S) nnz(S) issparse(S)];",
          [[m, n, 0, 1]])
    check("OK", f"S=sprand({m},{n},1);y=nnz(S);", float(m * n))
    check("OK", f"S=sprandn({m},{n},1);y=nnz(S);", float(m * n))
    check("OK", f"S=sprandsym({m},1);y=max(max(abs(full(S)-full(S)')));", 0.0)
    check("OK", f"S=sprand({m},{n},0.5,0.1);y=size(S);", [[m, n]])

# ordering functions: permutation validity only
for fn in ["amd", "colamd", "symamd"]:
    check("OK", f"S=sparse([1 2 0;2 1 3;0 3 1]);p={fn}(S);y=sort(p);",
          [[1, 2, 3]])
check("OK", "S=sparse([1 0;0 2]);y=etree(S);", [[0, 0]])
check("OK", "S=sparse([1 0;0 2]);y=sprank(S);", 2.0)
check("OK", "S=sparse([1 2;0 0]);y=sprank(S);", 1.0)
check("OK", "S=sparse([1 0;0 2]);y=condest(S);", 2.0)
check("OK", "S=sparse([3 0;0 1]);y=eigs(S,1);", 3.0)
check("OK", "S=sparse([3 0;0 1]);y=svds(S,1);", 3.0)
check("OK", "S=sparse([1 0;0 2]);y=round(normest(S)*1e6)/1e6;", 2.0)

# ------------------------------------------------------------------
# 7. Error contract
# ------------------------------------------------------------------
for src in [
    "S=sparse([0 1],[1 1],[5 6]);",
    "S=sparse([1.5],[1],[5]);",
    "S=sparse([1],[1],[5],0,3);",
    "S=sparse([1 2],[3 4],[5 6],2,2);",
    "y=accumarray([1;2],[3;4],[2 1],[],1,true);",
    "S=sparse([1 0;0 2]);y=cat(3,S,S);",
    "S=sparse('ab');",
    "S=sparse([1 0;0 2]);y=S(3,1);",
]:
    check_err("OK", src)

# ------------------------------------------------------------------
# 8. Defect probes D01-D10 (documented contract; see note)
# ------------------------------------------------------------------
# D01 complex assignment into a real sparse matrix drops imag part
for t in range(30):
    m, n = rng.randint(2, 4), rng.randint(2, 4)
    A = rand_dense(m, n)
    i, j = rng.randint(1, m), rng.randint(1, n)
    a, b = rng.choice([-3, -1, 2]), rng.choice([-4, -1, 1, 3])
    W = A.astype(complex)
    W[i - 1, j - 1] = a + 1j * b
    check("D01", f"S=sparse({lit(A)});S({i},{j})={a}+{b}i;y=full(S);", W)
check("D01", "S=sparse([1 0;0 2]);S(1,2)=3+4i;y=full(S);",
      [[1, 3 + 4j], [0, 2]])

# D02 double(complex sparse) drops imag part (double returns input)
for t in range(20):
    A = rand_dense(3, 3, complex_=True)
    if not np.any(A.imag):
        A[0, 1] = 1 + 2j
    check("D02", f"S=sparse({clit(A)});y=full(double(S));", A)
check("D02", "y=full(double(sparse([1+2i 0;0 3])));", [[1 + 2j, 0], [0, 3]])

# D03 complex(S,S) loses sparsity
for expr in ["complex(S,S)", "complex(S,0*S)", "complex(0*S,S)"]:
    check("D03", S2 + f"y=issparse({expr});", True)
check("D03", S2 + "y=full(complex(S,S));", [[1 + 1j, 0], [0, 2 + 2j]])

# D04 scalar comparisons and ~ lose sparsity (sparse logical in MATLAB)
for expr in ["S==0", "S<1", "S<=0", "S~=1", "S<0.5", "~S", "S>=0",
             "S==1", "S>0", "S~=0"]:
    check("D04", S2 + f"y=issparse({expr});", True)
check("D04", S2 + "y=full(S==0);", [[False, True], [True, False]])
check("D04", S2 + "y=class(S==0);", "logical")

# D05 unary floor/round/ceil/fix/sign/isfinite/isinf lose sparsity
for fn in ["floor", "round", "ceil", "fix", "sign", "isfinite", "isinf"]:
    check("D05", f"S=sparse([-1.5 0;0 2.5]);y=issparse({fn}(S));", True)
check("D05", "S=sparse([-2 0;0 3]);y=full(sign(S));", [[-1, 0], [0, 1]])

# D06 mod/rem with scalar lose sparsity
for expr in ["mod(S,2)", "rem(S,2)", "mod(S,3)", "rem(S,-2)"]:
    check("D06", S2 + f"y=issparse({expr});", True)
check("D06", S2 + "y=full(mod(S,2));", [[1, 0], [0, 0]])

# D07 densifying elementwise ops stay sparse (MATLAB: full)
for expr in ["F./S", "2./S", "S|F", "S.^0", "2.^S", "S.^-1", "S.^S",
             "S./S", "F.^S"]:
    check("D07", S2 + f"y=issparse({expr});", False)
check("D07", S2 + "y=full(S.^0);", [[1, 1], [1, 1]])
check("D07", S2 + "y=full(F./S);", [[1, np.inf], [np.inf, 0.5]])

# D08 onenormest undefined
check("D08", "y=exist('onenormest');", 5.0)
check("D08", "y=onenormest(sparse([1 0;0 2]));", 2.0)
check("D08", "y=onenormest(sparse([1 2;0 1]));", 3.0)

# D09 integer sparse accepted (MATLAB: sparse only double/logical/single)
for ty in ["int32", "uint8", "int16", "uint64"]:
    check_err("D09", f"S=sparse({ty}([1 0;0 2]));")
check("D09", "S=sparse(int32([1 0;0 2]));y=class(S);", "double")

# D10 sprandsym rc/kind forms rejected
check("D10", "S=sprandsym(6,0.5,0.1);y=size(S);", [[6, 6]])
check("D10", "S=sprandsym(6,0.5,0.1,1);y=size(S);", [[6, 6]])
check("D10", "S=sprandsym(6,0.5,0.1,2);y=size(S);", [[6, 6]])
check("D10", "S=sprandsym(6,0.5,0.1);y=max(max(abs(full(S)-full(S)')));", 0.0)

if __name__ == "__main__":
    counts = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)}")
    for cls in sorted(counts):
        print(f"  {cls}: {counts[cls]}")
    seen = set()
    for cls, src, got, want in MISMATCHES:
        if cls in seen:
            continue
        seen.add(cls)
        print(f"[{cls}] {src}\n  got  {got}\n  want {want}")
