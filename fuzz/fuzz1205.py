#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1205 differential fuzzer: sparse linear algebra (Lane 2).

Surface: sparse/sprand/sprandn/sprandsym construction, nnz/nzmax/find/
nonzeros/spones/spfun/spdiags/speye/spalloc/spconvert, sparse
arithmetic (A*B, A+B pattern union, A\\b, kron, tril/triu), iterative
solvers pcg/bicgstab/cgs/gmres (+minres/symmlq/lsqr/qmr/tfqmr/bicg
spot forms), eigs/svds, ichol/ilu, symrcm/colamd/amd/symamd/colperm
permutation validity, spy (no-output form).  fuzz1198 covered
integration/ODE/BVP/DDE/PDE, a disjoint domain.

Oracle-proven (SciPy sparse / NumPy in this script): triplet
construction with duplicate summation and explicit-zero dropping,
column-major find/nonzeros order, spdiags extract/construct mapping,
arithmetic and least-squares residuals, solver solutions vs
numpy.linalg.solve with flag/relres/resvec-shape checks, eigs/svds
vs dense NumPy spectra (compared as sets under each selection
criterion), ichol/ilu pattern-restricted factorisation identities,
michol row-sum identity, permutation validity, sprand exact nnz
round(density*m*n) with values in (0,1), sprandsym symmetry and
eigenvalues in [rc,1].
Doc-assumed (documented MathWorks forms from memory, no live MATLAB
here; labelled in the note): column reductions sum/max/min/mean/prod/any/all
of a sparse matrix return full (not sparse) results, and
sprandsym(n,density,[],kind) accepts [] for rc to specify kind.
Not asserted: rectangular spdiags padding convention,
exact error text, iteration counts beyond resvec
shape, spy graphics, nzmax growth policy beyond nzmax>=nnz,
eigs k>=n behaviour, bicgstab breakdown flags.
"""
from collections import Counter

import numpy as np
from scipy import sparse as sp

import mr

SEED = 12051205
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)


def fmt(x):
    return "%.17g" % float(x)


def mat(A):
    A = np.asarray(A, dtype=float)
    return "[" + ";".join(" ".join(fmt(v) for v in row) for row in A) + "]"


def vec(v):
    return "[" + ";".join(fmt(x) for x in np.asarray(v, dtype=float).ravel()) + "]"


def check(cls, label, got, want, tol=1e-8):
    global ELEMENTS
    g = np.asarray(got, dtype=complex).ravel()
    w = np.asarray(want, dtype=complex).ravel()
    ELEMENTS += max(g.size, w.size)
    if g.shape != w.shape or not np.allclose(g, w, rtol=tol, atol=tol,
                                             equal_nan=True):
        MISMATCHES.append((cls, label, g.tolist(), w.tolist()))


def run(cls, label, src):
    global CASES
    CASES += 1
    try:
        return mr.run_source(src).env
    except Exception as e:
        MISMATCHES.append((cls, label + " [error]", str(e)[:110], "no error"))
        return None


def case(cls, label, src, want, tol=1e-8, var="y"):
    env = run(cls, label, src)
    if env is None:
        return None
    if var not in env or env[var] is None:
        MISMATCHES.append((cls, label + " [missing " + var + "]", None,
                           np.asarray(want, dtype=float).tolist()))
        return env
    v = env[var]
    check(cls, label, v if isinstance(v, np.ndarray) else v.data, want, tol)
    return env


def rand_sparse(m, n, density=0.35, scale=3.0):
    A = rng.normal(0, scale, (m, n)) * (rng.random((m, n)) < density)
    return A


def spd(n, density=0.4):
    A = rand_sparse(n, n, density, 1.0)
    return A @ A.T + n * np.eye(n)


# ---- D01 construction / introspection vs SciPy sparse ----
for i in range(220):
    kind = i % 11
    m = int(rng.integers(2, 9)); n = int(rng.integers(2, 9))
    A = rand_sparse(m, n)
    S = sp.csc_matrix(A)
    if kind == 0:  # triplet construction with duplicates + explicit zero
        ii = rng.integers(1, m + 1, 12); jj = rng.integers(1, n + 1, 12)
        vv = rng.normal(0, 2, 12); vv[0] = 0.0
        want = sp.coo_matrix((vv, (ii - 1, jj - 1)), shape=(m, n)).toarray()
        case("D01", f"sparse-triplet-{i}",
             f"A=sparse({mat(ii[None, :])},{mat(jj[None, :])},"
             f"{mat(vv[None, :])},{m},{n}); y=full(A);", want.ravel())
    elif kind == 1:  # find / nonzeros column-major
        ci, cj = S.nonzero()
        o = np.lexsort((ci, cj)); ci, cj = ci[o], cj[o]
        case("D01", f"find-{i}",
             f"A=sparse({mat(A)}); [ii,jj,vv]=find(A); y=[ii;jj;vv];",
             np.concatenate([ci + 1, cj + 1, A[ci, cj]]))
    elif kind == 2:
        case("D01", f"nnz-nonzeros-{i}",
             f"A=sparse({mat(A)}); y=[nnz(A);nonzeros(A);"
             f"double(nzmax(A)>=nnz(A))];",
             np.concatenate([[S.nnz], S.data, [1.0]]))
    elif kind == 3:  # spdiags extraction, all diagonals (square:
        # rectangular padding convention not asserted, see note)
        A = rand_sparse(m, m); n = m
        # [B,d]=spdiags(A) extracts nonzero diagonals only
        ds = [d for d in range(-(m - 1), n)
              if np.any(np.diag(A, d) != 0)]
        B = np.zeros((min(m, n), len(ds)))
        for k, d in enumerate(ds):
            for r in range(m):
                c = r + d
                if 0 <= c < n and 0 <= r + d < min(m, n):
                    B[r + d, k] = A[r, c]
        case("D01", f"spdiags-extract-{i}",
             f"A=sparse({mat(A)}); [B,d]=spdiags(A); y=[B(:);d];",
             np.concatenate([B.ravel(order="F"), ds]))
    elif kind == 4:  # spdiags construction (square, inverse mapping)
        n = m
        ds = sorted(rng.choice(range(-(m - 1), n),
                                size=min(3, m + n - 1), replace=False).tolist())
        B = rng.normal(0, 2, (min(m, n), len(ds)))
        want = np.zeros((m, n))
        for k, d in enumerate(ds):
            for r in range(m):
                c = r + d
                if 0 <= c < n and 0 <= r + d < min(m, n):
                    want[r, c] = B[r + d, k]
        case("D01", f"spdiags-build-{i}",
             f"B={mat(B)}; A=spdiags(B,{mat(np.array(ds)[None, :])},{m},{n});"
             " y=full(A);", want.ravel())
    elif kind == 5:
        case("D01", f"spones-spfun-{i}",
             f"A=sparse({mat(A)}); y=[full(spones(A))(:);"
             "full(spfun(@(x)x.^2,A))(:)];",
             np.concatenate([(A != 0).astype(float).ravel(order="F"),
                             (A ** 2).ravel(order="F")]))
    elif kind == 6:
        k = int(rng.integers(1, 8))
        case("D01", f"speye-spalloc-{i}",
             f"A=speye({k},{n}); B=spalloc({m},{n},7);"
             " y=[full(A)(:);nnz(B);size(B,1);size(B,2)];",
             np.concatenate([np.eye(k, n).ravel(order="F"), [0, m, n]]))
    elif kind == 7:  # spconvert round trip
        ci, cj = S.nonzero()
        trip = np.column_stack([ci + 1, cj + 1, S.data]) if S.nnz else \
            np.array([[m, n, 0.0]])
        want = sp.coo_matrix((trip[:, 2], (trip[:, 0] - 1, trip[:, 1] - 1)),
                             shape=(int(trip[:, 0].max()),
                                    int(trip[:, 1].max()))).toarray()
        case("D01", f"spconvert-{i}",
             f"A=spconvert({mat(trip)}); y=full(A);", want.ravel())
    elif kind == 8:  # find k / last
        lin = np.flatnonzero(A.ravel(order="F")) + 1
        k = int(rng.integers(1, 4))
        case("D01", f"find-k-{i}",
             f"A=sparse({mat(A)}); y=[find(A,{k});find(A,{k},'last')];",
             np.concatenate([lin[:k], lin[-k:]]))
    elif kind == 9:  # full/sparse round trip + issparse
        case("D01", f"roundtrip-{i}",
             f"A=sparse({mat(A)}); y=[full(sparse(full(A)))(:);"
             "double(issparse(A));double(issparse(full(A)))];",
             np.concatenate([A.ravel(order="F"), [1, 0]]))
    else:  # spy no-output form + nzmax with allocation hint
        case("D01", f"spy-nzmax-{i}",
             f"A=sparse({mat(A)}); spy(A);"
             f"B=sparse({mat(A)}); y=[nnz(A);double(nzmax(B)>=nnz(B))];",
             [S.nnz, 1.0])

# ---- D02 sparse arithmetic vs NumPy/SciPy ----
for i in range(220):
    kind = i % 11
    n = int(rng.integers(2, 8)); m = int(rng.integers(2, 8))
    A = rand_sparse(m, n); B = rand_sparse(m, n); C = rand_sparse(n, m)
    if kind == 0:
        case("D02", f"matmul-{i}",
             f"A=sparse({mat(A)}); C=sparse({mat(C)}); y=full(A*C);",
             (A @ C).ravel())
    elif kind == 1:  # pattern union on add/sub
        case("D02", f"addsub-{i}",
             f"A=sparse({mat(A)}); B=sparse({mat(B)});"
             " y=[full(A+B)(:);full(A-B)(:);nnz(A+B)];",
             np.concatenate([(A + B).ravel(order="F"),
                             (A - B).ravel(order="F"),
                             [np.count_nonzero(A + B)]]))
    elif kind == 2:
        S = spd(n); b = rng.normal(0, 2, n)
        case("D02", f"backslash-{i}",
             f"A=sparse({mat(S)}); b={vec(b)}; y=A\\b;",
             np.linalg.solve(S, b), tol=1e-9)
    elif kind == 3:  # overdetermined least squares residual optimality
        A2 = rand_sparse(n + 3, n, 0.6); b = rng.normal(0, 2, n + 3)
        x, *_ = np.linalg.lstsq(A2, b, rcond=None)
        case("D02", f"backslash-ls-{i}",
             f"A=sparse({mat(A2)}); b={vec(b)}; y=A\\b;", x, tol=1e-7)
    elif kind == 4:  # conjugate transpose, complex entries
        case("D02", f"ctranspose-{i}",
             f"A=sparse({mat(A)}+1i*sparse({mat(B)})); y=full(A');",
             (A + 1j * B).conj().T.ravel())
    elif kind == 5:
        case("D02", f"elemwise-{i}",
             f"A=sparse({mat(A)}); B=sparse({mat(B)});"
             " y=[full(A.*B)(:);full(A.^2)(:);double(issparse(A.*B))];",
             np.concatenate([(A * B).ravel(order="F"),
                             (A ** 2).ravel(order="F"), [1]]))
    elif kind == 6:
        case("D02", f"kron-{i}",
             f"A=sparse({mat(A[:3, :3])}); B=sparse({mat(B[:2, :2])});"
             " y=full(kron(A,B));", np.kron(A[:3, :3], B[:2, :2]).ravel())
    elif kind == 7:
        S = rand_sparse(n, n)
        case("D02", f"tril-triu-{i}",
             f"A=sparse({mat(S)}); y=[full(tril(A,-1))(:);"
             "full(triu(A,1))(:);full(diag(A))];",
             np.concatenate([np.tril(S, -1).ravel(order="F"),
                             np.triu(S, 1).ravel(order="F"), np.diag(S)]))
    elif kind == 8:  # indexing, assignment, growth, deletion
        W = np.zeros((m + 1, n + 1)); W[:m, :n] = A
        W[0, 0] = 7; W[m - 1, n - 1] = 0; W[m, n] = 5
        case("D02", f"index-assign-{i}",
             f"A=sparse({mat(A)}); A(1,1)=7; A({m},{n})=0;"
             f" A({m + 1},{n + 1})=5; y=[full(A)(:);size(A,1);size(A,2)];",
             np.concatenate([W.ravel(order="F"), [m + 1, n + 1]]))
    elif kind == 9:  # concat / reshape / repmat values
        case("D02", f"concat-{i}",
             f"A=sparse({mat(A)}); y=[full([A A])(:);full(reshape(A,"
             f"{m * n},1))];",
             np.concatenate([np.hstack([A, A]).ravel(order="F"),
                             A.ravel(order="F")]))
    else:  # reductions values (class asserted separately in D09)
        case("D02", f"reduce-values-{i}",
             f"A=sparse({mat(A)}); y=[full(sum(A))';full(sum(A,2));"
             "full(max(A))';full(mean(A))'];",
             np.concatenate([A.sum(0), A.sum(1), A.max(0), A.mean(0)]))



# ---- D03 iterative solvers vs numpy.linalg.solve ----
for i in range(200):
    kind = i % 10
    n = int(rng.integers(3, 10))
    S = spd(n); b = rng.normal(0, 2, n)
    G = rand_sparse(n, n, 0.5, 1.0) + n * np.eye(n)  # diagonally dominant
    xs, xg = np.linalg.solve(S, b), np.linalg.solve(G, b)
    if kind == 0:
        case("D03", f"pcg-{i}",
             f"A=sparse({mat(S)}); b={vec(b)};"
             " [x,f,r,it,rv]=pcg(A,b,1e-11,200);"
             " y=[x;f;double(r<=1e-9);double(numel(rv)==it+1)];",
             np.concatenate([xs, [0, 1, 1]]), tol=1e-7)
    elif kind == 1:
        case("D03", f"bicgstab-{i}",
             f"A=sparse({mat(G)}); b={vec(b)};"
             " [x,f,r,it,rv]=bicgstab(A,b,1e-11,200);"
             " y=[x;f;double(numel(rv)==it+1)];",
             np.concatenate([xg, [0, 1]]), tol=1e-7)
    elif kind == 2:
        case("D03", f"cgs-{i}",
             f"A=sparse({mat(G)}); b={vec(b)};"
             " [x,f]=cgs(A,b,1e-11,200); y=[x;f];",
             np.concatenate([xg, [0]]), tol=1e-7)
    elif kind == 3:
        case("D03", f"gmres-{i}",
             f"A=sparse({mat(G)}); b={vec(b)};"
             " [x,f,r,it,rv]=gmres(A,b,3,1e-11,50); y=[x;f;it(1)>=1];",
             np.concatenate([xg, [0, 1]]), tol=1e-7)
    elif kind == 4:  # ichol-preconditioned pcg
        case("D03", f"pcg-ichol-{i}",
             f"A=sparse({mat(S)}); b={vec(b)}; L=ichol(A);"
             " [x,f]=pcg(A,b,1e-11,200,L,L'); y=[x;f];",
             np.concatenate([xs, [0]]), tol=1e-7)
    elif kind == 5:  # x0 forms + empty placeholders
        case("D03", f"solvers-x0-{i}",
             f"A=sparse({mat(G)}); b={vec(b)};"
             " [x1,f1]=bicgstab(A,b,1e-11,200,[],[],zeros(size(b)));"
             " [x2,f2]=gmres(A,b,[],1e-11,200,[],[],zeros(size(b)));"
             " y=[x1;f1;x2;f2];",
             np.concatenate([xg, [0], xg, [0]]), tol=1e-7)
    elif kind == 6:  # function-handle operator (pcg)
        rows = ";".join(
            "+".join(f"{fmt(S[r, c])}*x({c + 1})" for c in range(n))
            for r in range(n))
        case("D03", f"pcg-handle-{i}",
             f"A=@(x)[{rows}]; b={vec(b)};"
             " [x,f]=pcg(A,b,1e-11,200); y=[x;f];",
             np.concatenate([xs, [0]]), tol=1e-7)
    elif kind == 7:  # maxit exhaustion flag=1, zero rhs flag=0
        case("D03", f"solver-flags-{i}",
             f"A=sparse({mat(S)}); b={vec(b)};"
             " [x1,f1]=pcg(A,b,1e-13,1); [x2,f2,r2,it2]=pcg(A,zeros(size(b)));"
             " y=[f1;x2;f2;r2;it2];",
             np.concatenate([[1], np.zeros(n), [0, 0, 0]]), tol=1e-9)
    elif kind == 8:  # minres/symmlq/lsqr on SPD
        case("D03", f"minres-symmlq-lsqr-{i}",
             f"A=sparse({mat(S)}); b={vec(b)};"
             " [x1,f1]=minres(A,b,1e-11,200);"
             " [x2,f2]=symmlq(A,b,1e-11,200);"
             " [x3,f3]=lsqr(A,b,1e-11,200); y=[x1;f1;x2;f2;x3;f3];",
             np.concatenate([xs, [0], xs, [0], xs, [0]]), tol=1e-7)
    else:  # qmr/tfqmr/bicg on diagonally dominant
        case("D03", f"qmr-tfqmr-bicg-{i}",
             f"A=sparse({mat(G)}); b={vec(b)};"
             " [x1,f1]=qmr(A,b,1e-11,200);"
             " [x2,f2]=tfqmr(A,b,1e-11,200);"
             " [x3,f3]=bicg(A,b,1e-11,200); y=[x1;f1;x2;f2;x3;f3];",
             np.concatenate([xg, [0], xg, [0], xg, [0]]), tol=1e-7)

# ---- D04 eigs / svds vs dense NumPy spectra ----
for i in range(160):
    kind = i % 8
    n = int(rng.integers(4, 9)); k = int(rng.integers(1, 4))
    S = spd(n); ev = np.linalg.eigvalsh(S)  # ascending, all positive
    if kind == 0:
        case("D04", f"eigs-largest-{i}",
             f"A=sparse({mat(S)}); y=sort(eigs(A,{k},'largestabs'));",
             np.sort(ev[-k:]), tol=1e-7)
    elif kind == 1:
        case("D04", f"eigs-smallest-{i}",
             f"A=sparse({mat(S)}); y=sort(eigs(A,{k},'smallestabs'));",
             np.sort(ev[:k]), tol=1e-7)
    elif kind == 2:  # sigma shift: k nearest to sigma
        sigma = float(rng.uniform(ev[0], ev[-1]))
        near = ev[np.argsort(np.abs(ev - sigma))[:k]]
        case("D04", f"eigs-sigma-{i}",
             f"A=sparse({mat(S)}); y=sort(eigs(A,{k},{fmt(sigma)}));",
             np.sort(near), tol=1e-7)
    elif kind == 3:  # eigenvectors residual
        case("D04", f"eigs-vec-{i}",
             f"A=sparse({mat(S)}); [V,D]=eigs(A,{k});"
             " y=[sort(diag(D));norm(full(A)*V-V*D)];",
             np.concatenate([np.sort(ev[-k:]), [0]]), tol=1e-7)
    elif kind == 4:  # generalised eigs A,B with B SPD diagonal
        d = rng.uniform(0.5, 2.0, n)
        gev = np.sort(np.linalg.eigvals(
            np.diag(1 / np.sqrt(d)) @ S @ np.diag(1 / np.sqrt(d))).real)
        case("D04", f"eigs-general-{i}",
             f"A=sparse({mat(S)}); B=sparse(diag({vec(d)}));"
             f" y=sort(eigs(A,B,{k},'largestabs'));",
             np.sort(gev[-k:]), tol=1e-7)
    elif kind == 5:  # nonsymmetric eigs, complex pair matrix blocks
        A = rand_sparse(n, n, 0.5, 1.0) + 2 * np.eye(n)
        w = np.linalg.eigvals(A)
        sel = w[np.argsort(-np.abs(w))[:k]]
        env = run("D04", f"eigs-nonsym-{i}",
                  f"A=sparse({mat(A)}); y=eigs(A,{k},'largestabs');")
        if env is not None:
            got = np.asarray(env["y"], dtype=complex).ravel()
            # conjugate tie at the k boundary: either member is valid
            want = sel if not (k == 1 and abs(got[0] - np.conj(sel[0]))
                               < abs(got[0] - sel[0])) else np.conj(sel)
            check("D04", f"eigs-nonsym-{i}", np.sort_complex(got),
                  np.sort_complex(want), tol=1e-6)
    elif kind == 6:  # svds largest / smallest, rectangular
        A = rand_sparse(n, n + 2, 0.5)
        sv = np.linalg.svd(A, compute_uv=False)
        case("D04", f"svds-{i}",
             f"A=sparse({mat(A)}); y=[sort(svds(A,{k}));"
             f"sort(svds(A,{k},'smallest'))];",
             np.concatenate([np.sort(sv[:k]), np.sort(sv[-k:])]), tol=1e-7)
    else:  # svds vectors residual + opts struct
        A = rand_sparse(n, n, 0.5)
        sv = np.linalg.svd(A, compute_uv=False)
        case("D04", f"svds-vec-{i}",
             f"A=sparse({mat(A)}); [U,Sv,V]=svds(A,{k},'largest',"
             "struct('tol',1e-12));"
             " y=[sort(diag(Sv));norm(full(A)*V-U*Sv)];",
             np.concatenate([np.sort(sv[:k]), [0]]), tol=1e-7)

# ---- D05 ichol / ilu factorisation identities ----
for i in range(110):
    kind = i % 5
    n = int(rng.integers(3, 9))
    S = spd(n, 0.35)
    if kind == 0:  # IC(0): LL' matches A on lower pattern
        case("D05", f"ichol-nofill-{i}",
             f"A=sparse({mat(S)}); L=ichol(A); M=full(L*L');"
             " P=full(tril(spones(A))); y=max(max(abs((M-full(A)).*P)));",
             [0.0], tol=1e-9)
    elif kind == 1:  # ict with tiny droptol ~ exact Cholesky
        case("D05", f"ichol-ict-{i}",
             f"A=sparse({mat(S)});"
             " L=ichol(A,struct('type','ict','droptol',1e-10));"
             " y=norm(full(L*L')-full(A));", [0.0], tol=1e-6)
    elif kind == 2:  # michol row-sum identity
        case("D05", f"ichol-michol-{i}",
             f"A=sparse({mat(S)}); L=ichol(A,struct('michol','on'));"
             " y=sum(full(L*L'),2)-sum(full(A),2);",
             np.zeros(n), tol=1e-9)
    elif kind == 3:  # ILU(0) pattern identity + unit diagonal L
        G = rand_sparse(n, n, 0.4, 1.0) + n * np.eye(n)
        case("D05", f"ilu-nofill-{i}",
             f"A=sparse({mat(G)}); [L,U]=ilu(A,struct('type','nofill'));"
             " M=full(L*U); P=full(spones(A));"
             " y=[max(max(abs((M-full(A)).*P)));diag(full(L))];",
             np.concatenate([[0.0], np.ones(n)]), tol=1e-9)
    else:  # ilutp with tiny droptol: LU ~ P*A ; diagcomp shift
        G = rand_sparse(n, n, 0.4, 1.0) + n * np.eye(n)
        case("D05", f"ilu-ilutp-diagcomp-{i}",
             f"A=sparse({mat(G)});"
             " [L,U,P]=ilu(A,struct('type','ilutp','droptol',1e-10));"
             f" B=sparse({mat(S)});"
             " Lb=ichol(B,struct('diagcomp',0.1));"
             " Db=full(Lb*Lb')-full(B)-0.1*diag(diag(full(B)));"
             " y=[norm(full(L*U)-full(P*A));"
             "max(max(abs(Db.*full(tril(spones(B))))))];",
             [0.0, 0.0], tol=1e-6)

# ---- D06 permutation validity (symrcm/colamd/amd/symamd/colperm/etree) ----
for i in range(110):
    kind = i % 5
    n = int(rng.integers(3, 11)); m = int(rng.integers(3, 11))
    A = rand_sparse(n, n, 0.35)
    if kind == 0:
        case("D06", f"symrcm-{i}",
             f"A=sparse({mat(A)}); p=symrcm(A);"
             " y=[sort(p)';nnz(A(p,p))-nnz(A)];",
             np.concatenate([np.arange(1, n + 1), [0]]))
    elif kind == 1:
        R = rand_sparse(m, n, 0.35)
        case("D06", f"colamd-rect-{i}",
             f"A=sparse({mat(R)}); p=colamd(A); y=sort(p)';",
             np.arange(1, n + 1))
    elif kind == 2:
        case("D06", f"amd-symamd-{i}",
             f"A=sparse({mat(A)}); y=[sort(amd(A))';sort(symamd(A))'];",
             np.concatenate([np.arange(1, n + 1)] * 2))
    elif kind == 3:
        case("D06", f"colperm-{i}",
             f"A=sparse({mat(A)}); p=colperm(A); y=sort(p)';",
             np.arange(1, n + 1))
    else:  # etree: parent indices in range, root(s) 0
        case("D06", f"etree-{i}",
             f"A=sparse({mat(spd(n, 0.4))}); p=etree(A);"
             " y=[double(all(p>=0));double(all(p<=numel(p)));"
             "double(any(p==0))];", [1, 1, 1])

# ---- D07 sprand / sprandn / sprandsym properties ----
for i in range(80):
    kind = i % 4
    n = int(rng.integers(5, 13)); dens = float(rng.uniform(0.15, 0.7))
    if kind == 0:
        case("D07", f"sprand-{i}",
             f"A=sprand({n},{n + 2},{fmt(dens)}); v=nonzeros(A);"
             " y=[nnz(A);double(all(v>0));double(all(v<1))];",
             [round(dens * n * (n + 2)), 1, 1])
    elif kind == 1:
        case("D07", f"sprandn-pattern-{i}",
             f"S=sparse({mat(rand_sparse(n, n, dens))}); A=sprand(S);"
             " B=sprandn({0},{0},{1});"
             " y=[nnz(A)-nnz(S);nnz(B)];".format(n, fmt(dens)),
             [0, round(dens * n * n)])
    elif kind == 2:
        rc = float(rng.uniform(0.05, 0.8))
        case("D07", f"sprandsym-rc-{i}",
             f"A=sprandsym({n},{fmt(dens)},{fmt(rc)});"
             " y=[max(max(abs(full(A-A'))));min(eig(full(A)));"
             "max(eig(full(A)))];",
             [0.0, rc, 1.0], tol=1e-6)
    else:
        ev = np.sort(rng.uniform(0.2, 3.0, n))
        case("D07", f"sprandsym-eigvec-{i}",
             f"A=sprandsym({n},{fmt(dens)},{mat(ev[None, :])});"
             " y=sort(eig(full(A)));", ev, tol=1e-6)

# ---- D08 (doc-assumed) sparse(logical matrix) ----
for i in range(30):
    m = int(rng.integers(2, 7)); n = int(rng.integers(2, 7))
    L = (rng.random((m, n)) < 0.4).astype(float)
    case("D08", f"sparse-logical-{i}",
         f"A=sparse(logical({mat(L)})); y=[full(A)(:);nnz(A)];",
         np.concatenate([L.ravel(order="F"), [L.sum()]]))

# ---- D09 (doc-assumed) sparse column reductions return full ----
for i in range(35):
    fn = ["sum", "max", "min", "mean", "prod", "any", "all"][i % 7]
    n = int(rng.integers(2, 8)); m = int(rng.integers(2, 8))
    A = rand_sparse(m, n, 0.6)
    case("D09", f"reduce-class-{fn}-{i}",
         f"A=sparse({mat(A)}); y=double(issparse({fn}(A)));", [0.0])

# ---- D10 (doc-assumed) sprandsym(n,density,[],kind) ----
for i in range(30):
    n = int(rng.integers(4, 10)); kind = 1 + (i % 2)
    dens = float(rng.uniform(0.2, 0.6))
    case("D10", f"sprandsym-empty-rc-{i}",
         f"A=sprandsym({n},{fmt(dens)},[],{kind});"
         " y=[max(max(abs(full(A-A'))));double(nnz(A)>0)];", [0.0, 1.0])

if __name__ == "__main__":
    by = Counter(c for c, *_ in MISMATCHES)
    print(f"cases={CASES} elements={ELEMENTS} mismatches={len(MISMATCHES)}")
    pref = Counter((c, "-".join(l.split("-")[:2]).split(":")[0]
                    .rstrip("0123456789"))
                   for c, l, *_ in MISMATCHES)
    for (cls, pf), cnt in sorted(pref.items()):
        print(cls, pf, cnt)
    for cls in sorted(by):
        print(cls, by[cls])
        ex = [m for m in MISMATCHES if m[0] == cls][:8]
        for _, label, got, want in ex:
            print("   ", label, "got", str(got)[:130], "want", str(want)[:130])
