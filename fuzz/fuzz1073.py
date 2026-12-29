#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1073 differential fuzzer: dense linear algebra (Lane 2).

Family choice: recent fuzz families were strings (1016), polynomial
(1021), logical/bitwise (1026), indexing (1031), descriptive stats
(1036), min/max (1041), array manipulation (1046), rounding (1051),
datetime (1057), interpolation (1062), elementary math pass 2 (1067).
Dense linear algebra (det/inv/rank/norm/cond, lu/qr/chol/eig/svd/
schur/hess/balance, mldivide/mrdivide/linsolve/pinv/lsqminnorm/
null/orth/dot/cross/kron, expm/logm/sqrtm/funm, special matrices,
eigs/svds/normest/condest, polyeig, decomposition) has not had a
dedicated pass in this sequence.

Oracle: documented MATLAB semantics, computed independently with
NumPy/SciPy, plus Octave 8.4.0 (present on this machine) probed for
class/empty/error semantics where MATLAB and Octave agree.  Where
they disagree, MATLAB documented semantics govern and Octave is not
asserted, notably:
  - mldivide/mrdivide underdetermined: MATLAB returns a basic
    solution (at most m nonzeros for m<n); Octave returns the
    minimum-norm solution.  Asserted: A*x=b and nnz(x)<=m.
  - norm(v,p) finite negative p and p=0: MATLAB documents p as any
    positive real, Inf or -Inf; Octave accepts 0/negative.  Only
    the MATLAB error for finite negative p is asserted.
  - norm(A,3) for a matrix: MATLAB allows only 1, 2, Inf, 'fro';
    Octave computes a value.  MATLAB error asserted.
Sign/order conventions that MATLAB leaves unspecified (eigenvector
and singular-vector signs, eigenvalue order, Schur order) are never
asserted directly; decompositions are checked by invariants
(reconstruction, orthonormality, triangularity, shapes) and
eigen/singular values as sorted sets.  rcond is a documented
estimate, so random cases use a loose tolerance and diagonal cases
are exact.  condest is a documented lower-bound estimate of the
1-norm condition number: asserted within [cond1/10, cond1*(1+eps)]
on random matrices (exactness not required).
Single-class contract asserted (MATLAB documented, Octave 8.4.0
agreeing on every one probed): det, norm, trace, cond, rcond, dot,
cross, logm, schur, hess, null, orth, balance, normest, condest and
mixed single/double mldivide return single; eig, chol, svd, pinv,
expm, sqrtm, funm, lu, qr, kron, eigs, svds, lsqminnorm and
single\\single already preserve single (probe-verified, kept as
regression sections).  ordeig(single) is double in Octave and is
not asserted.  compan(single) is double in Octave, not asserted.
Not asserted (documentation uncertain offline): trace of a
rectangular matrix, pascal(0), vander(v,n) two-argument form,
compan of a scalar, rcond([]), inv/cond of exactly singular
matrices beyond cond>1e15, qz/gsvd output conventions.
Seed fixed.  Exit code 1 if any mismatch.
"""
import sys

import numpy as np
import scipy.linalg as sla

import mr

SEED = 10731073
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


def record(sec, nbad, ntot, example=None):
    st = stats.setdefault(sec, [0, 0])
    st[0] += nbad
    st[1] += ntot
    if nbad and example:
        examples.setdefault(sec, example)


def check(sec, src, expected, tol=1e-9):
    global runs
    runs += 1
    exp = np.asarray(expected, dtype=complex)
    if exp.ndim == 0:
        exp = exp.reshape(1, 1)
    try:
        got = mr.run_source(src).env["y"]
    except Exception as e:
        record(sec, exp.size, exp.size,
               f"{src} -> {type(e).__name__}: {e}")
        return
    got = np.asarray(got, dtype=complex)
    if got.shape != exp.shape:
        record(sec, exp.size, exp.size,
               f"{src} -> shape {got.shape}, want {exp.shape}")
        return
    bad = ~((got == exp) | (np.isnan(got) & np.isnan(exp)) |
            np.isclose(got, exp, rtol=tol, atol=tol, equal_nan=False))
    nbad = int(bad.sum())
    ex = None
    if nbad:
        i = np.argwhere(bad)[0]
        ex = f"{src} -> got {got[tuple(i)]}, want {exp[tuple(i)]}"
    record(sec, nbad, exp.size, ex)


def check_prop(sec, src, fn, n=1):
    """fn(env) -> (ok, detail).  Counts n cases."""
    global runs
    runs += 1
    try:
        env = mr.run_source(src).env
        ok, detail = fn(env)
    except Exception as e:
        record(sec, n, n, f"{src} -> {type(e).__name__}: {e}")
        return
    record(sec, 0 if ok else n, n, None if ok else f"{src} -> {detail}")


def check_class(sec, expr, want, n=1):
    global runs
    runs += 1
    try:
        got = mr.run_source(f"y=class({expr})").env["y"]
    except Exception as e:
        record(sec, n, n, f"class({expr}) -> {type(e).__name__}: {e}")
        return
    record(sec, 0 if got == want else n, n,
           f"class({expr}) -> {got!r}, want {want!r}")


def check_err(sec, src):
    global runs
    runs += 1
    try:
        mr.run_source(src)
        record(sec, 1, 1, f"{src} -> no error")
    except mr.EvalError:
        record(sec, 0, 1)
    except Exception as e:
        record(sec, 1, 1, f"{src} -> raw leak {type(e).__name__}: {e}")


def arr(env, name):
    return np.asarray(env[name], dtype=complex)


def resid_ok(M, scale=1.0, tol=1e-8):
    return np.max(np.abs(M)) <= tol * max(1.0, scale) if M.size else True


def rand_mat(m, n, complex_=False, scale=2.0):
    A = rng.normal(size=(m, n)) * scale
    if complex_:
        A = A + 1j * rng.normal(size=(m, n)) * scale
    return A


def spd(n, complex_=False):
    X = rand_mat(n, n, complex_)
    return X @ X.conj().T + n * np.eye(n)


# ---- scalar summaries: det/inv/trace/rank/cond/rcond/norm ----
for trial in range(14):
    n = int(rng.integers(1, 7))
    cx = trial % 3 == 2
    A = rand_mat(n, n, cx) + n * np.eye(n)
    fa = fmt(A)
    check("val-det", f"y=det({fa});", [[np.linalg.det(A)]], tol=1e-8)
    check("val-inv", f"y=inv({fa});", np.linalg.inv(A), tol=1e-8)
    check("val-trace", f"y=trace({fa});", [[np.trace(A)]])
    check("val-rank", f"y=rank({fa});", [[np.linalg.matrix_rank(A)]])
    s = np.linalg.svd(A, compute_uv=False)
    check("val-cond", f"y=cond({fa});", [[s[0] / s[-1]]], tol=1e-8)
    check("val-cond1", f"y=cond({fa},1);",
          [[np.linalg.cond(A, 1)]], tol=1e-8)
    check("val-condinf", f"y=cond({fa},Inf);",
          [[np.linalg.cond(A, np.inf)]], tol=1e-8)
    check("val-condfro", f"y=cond({fa},'fro');",
          [[np.linalg.norm(A, 'fro') *
            np.linalg.norm(np.linalg.inv(A), 'fro')]], tol=1e-8)
    check("val-rcond", f"y=rcond({fa});",
          [[1.0 / np.linalg.cond(A, 1)]], tol=0.35)
    check("val-norm2", f"y=norm({fa});", [[s[0]]], tol=1e-8)
    check("val-norm1", f"y=norm({fa},1);", [[np.linalg.norm(A, 1)]])
    check("val-norminf", f"y=norm({fa},Inf);",
          [[np.linalg.norm(A, np.inf)]])
    check("val-normfro", f"y=norm({fa},'fro');",
          [[np.linalg.norm(A, 'fro')]])
    v = rand_mat(1, n + 2, cx).ravel()
    for p in (1, 2, 3, 0.5, np.inf, -np.inf):
        ps = "Inf" if p == np.inf else "-Inf" if p == -np.inf else repr(p)
        exp = (np.max(np.abs(v)) if p == np.inf else
               np.min(np.abs(v)) if p == -np.inf else
               np.sum(np.abs(v) ** p) ** (1.0 / p))
        check("val-normvec", f"y=norm({fmt(v)},{ps});", [[exp]])
        check("val-normvec", f"y=norm({fmt(v.reshape(-1, 1))},{ps});",
              [[exp]])

# rank-deficient and tolerance-boundary cases
for trial in range(8):
    m, n, r = 5, 4, int(rng.integers(1, 4))
    A = rand_mat(m, r) @ rand_mat(r, n)
    check("val-rank-deficient", f"y=rank({fmt(A)});", [[r]])
    check("val-pinv-deficient", f"y=pinv({fmt(A)});",
          np.linalg.pinv(A), tol=1e-7)
check("val-rank-tol", "y=rank(diag([1 1e-6]),1e-6);", [[1]])
check("val-rank-tol", "y=rank(diag([1 2e-6]),1e-6);", [[2]])
check("val-pinv-tol", "y=pinv(diag([1 1e-6]),1e-6);",
      np.diag([1.0, 1e6]))
check("val-pinv-tol", "y=pinv(diag([1 5e-7]),1e-6);", np.diag([1.0, 0.0]))
check("val-rcond-diag", "y=rcond(diag([1 0.01]));", [[0.01]])
check("val-cond-diag", "y=cond(diag([1 0.01]));", [[100.0]])
check_prop("val-cond-singular", "y=cond([1 2;2 4]);",
           lambda e: (float(np.real(arr(e, "y")[0, 0])) > 1e15,
                      f"cond={arr(e, 'y')}"))

# ---- decompositions by invariant ----
for trial in range(10):
    m = int(rng.integers(1, 7)); n = int(rng.integers(1, 7))
    cx = trial % 4 == 3
    A = rand_mat(m, n, cx)
    fa = fmt(A)

    def lu_ok(e, A=A, m=m, n=n):
        L, U, P = arr(e, "L"), arr(e, "U"), arr(e, "P")
        k = min(m, n)
        ok = (L.shape == (m, k) and U.shape == (k, n)
              and P.shape == (m, m)
              and resid_ok(P @ A - L @ U, np.max(np.abs(A)))
              and resid_ok(np.triu(L, 1)) and resid_ok(np.tril(U, -1))
              and np.allclose(np.diag(L)[:k], 1.0))
        return ok, f"L{L.shape} U{U.shape} P{P.shape} resid"
    check_prop("decomp-lu", f"[L,U,P]=lu({fa});", lu_ok, n=3)

    def lu_vec_ok(e, A=A):
        L, U, p = arr(e, "L"), arr(e, "U"), arr(e, "p").ravel()
        idx = np.real(p).astype(int) - 1
        ok = (sorted(idx.tolist()) == list(range(A.shape[0]))
              and resid_ok(A[idx] - L @ U, np.max(np.abs(A))))
        return ok, f"p={p}"
    check_prop("decomp-lu-vector", f"[L,U,p]=lu({fa},'vector');",
               lu_vec_ok, n=3)

    def lu2_ok(e, A=A):
        L, U = arr(e, "L"), arr(e, "U")
        return (resid_ok(L @ U - A, np.max(np.abs(A))),
                "two-output lu reconstruction")
    check_prop("decomp-lu-2out", f"[L,U]=lu({fa});", lu2_ok, n=2)

    def qr_ok(e, A=A, m=m, n=n):
        Q, R = arr(e, "Q"), arr(e, "R")
        ok = (Q.shape == (m, m) and R.shape == (m, n)
              and resid_ok(Q.conj().T @ Q - np.eye(m))
              and resid_ok(Q @ R - A, np.max(np.abs(A)))
              and resid_ok(np.tril(R, -1)))
        return ok, f"Q{Q.shape} R{R.shape}"
    check_prop("decomp-qr", f"[Q,R]=qr({fa});", qr_ok, n=2)

    def qr_econ_ok(e, A=A, m=m, n=n):
        Q, R = arr(e, "Q"), arr(e, "R")
        k = min(m, n) if m > n else m
        ok = (Q.shape == (m, k) and R.shape == (k, n)
              and resid_ok(Q.conj().T @ Q - np.eye(k))
              and resid_ok(Q @ R - A, np.max(np.abs(A))))
        return ok, f"econ Q{Q.shape} R{R.shape} want k={k}"
    check_prop("decomp-qr-econ", f"[Q,R]=qr({fa},0);", qr_econ_ok, n=2)
    check_prop("decomp-qr-econ", f"[Q,R]=qr({fa},'econ');",
               qr_econ_ok, n=2)

    def qr_pivot_ok(e, A=A, n=n):
        Q, R, E = arr(e, "Q"), arr(e, "R"), arr(e, "E")
        ok = (E.shape == (n, n)
              and resid_ok(A @ E - Q @ R, np.max(np.abs(A)))
              and set(np.round(E.sum(axis=0)).tolist()) == {1.0})
        return ok, f"E{E.shape}"
    check_prop("decomp-qr-pivot", f"[Q,R,E]=qr({fa});", qr_pivot_ok, n=3)

    def qr_pivot_vec_ok(e, A=A, n=n):
        Q, R, E = arr(e, "Q"), arr(e, "R"), arr(e, "E").ravel()
        idx = np.real(E).astype(int) - 1
        ok = (sorted(idx.tolist()) == list(range(n))
              and resid_ok(A[:, idx] - Q @ R, np.max(np.abs(A))))
        return ok, f"E={E}"
    check_prop("decomp-qr-pivot-vector",
               f"[Q,R,E]=qr({fa},'vector');", qr_pivot_vec_ok, n=3)

    def svd_ok(e, A=A, m=m, n=n):
        U, S, V = arr(e, "U"), arr(e, "S"), arr(e, "V")
        ok = (U.shape == (m, m) and S.shape == (m, n) and V.shape == (n, n)
              and resid_ok(U @ S @ V.conj().T - A, np.max(np.abs(A)))
              and resid_ok(U.conj().T @ U - np.eye(m))
              and resid_ok(V.conj().T @ V - np.eye(n)))
        return ok, f"U{U.shape} S{S.shape} V{V.shape}"
    check_prop("decomp-svd", f"[U,S,V]=svd({fa});", svd_ok, n=3)

    def svd_econ_ok(e, A=A, m=m, n=n):
        U, S, V = arr(e, "U"), arr(e, "S"), arr(e, "V")
        k = min(m, n)
        ok = (U.shape == (m, k) and S.shape == (k, k) and V.shape == (n, k)
              and resid_ok(U @ S @ V.conj().T - A, np.max(np.abs(A))))
        return ok, f"econ U{U.shape} S{S.shape} V{V.shape}"
    check_prop("decomp-svd-econ", f"[U,S,V]=svd({fa},'econ');",
               svd_econ_ok, n=3)
    check("decomp-svd-values", f"y=svd({fa});",
          np.linalg.svd(A, compute_uv=False).reshape(-1, 1), tol=1e-8)
    check("decomp-svd-values", f"y=svd({fa},'vector');",
          np.linalg.svd(A, compute_uv=False).reshape(-1, 1), tol=1e-8)

for trial in range(8):
    n = int(rng.integers(2, 7))
    cx = trial % 3 == 2
    A = spd(n, cx)
    fa = fmt(A)

    def chol_ok(e, A=A):
        R = arr(e, "R")
        return (resid_ok(R.conj().T @ R - A, np.max(np.abs(A)))
                and resid_ok(np.tril(R, -1))
                and np.all(np.real(np.diag(R)) > 0), "chol upper")
    check_prop("decomp-chol", f"R=chol({fa});", chol_ok, n=2)

    def chol_lower_ok(e, A=A):
        L = arr(e, "L")
        return (resid_ok(L @ L.conj().T - A, np.max(np.abs(A)))
                and resid_ok(np.triu(L, 1)), "chol lower")
    check_prop("decomp-chol-lower", f"L=chol({fa},'lower');",
               chol_lower_ok, n=2)
    check_prop("decomp-chol-p0", f"[R,p]=chol({fa});",
               lambda e: (float(np.real(arr(e, "p")[0, 0])) == 0.0,
                          f"p={arr(e, 'p')}"), n=1)

# chol failure: p and partial factor
check_prop("decomp-chol-fail", "[R,p]=chol([1 2;2 1]);",
           lambda e: (float(np.real(arr(e, "p")[0, 0])) == 2.0
                      and arr(e, "R").shape == (1, 1)
                      and abs(arr(e, "R")[0, 0] ** 2 - 1.0) < 1e-12,
                      f"p={arr(e,'p')} R={arr(e,'R')}"), n=2)
check_prop("decomp-chol-fail",
           "[R,p]=chol([4 2 0;2 3 0;0 0 -1]);",
           lambda e: (float(np.real(arr(e, "p")[0, 0])) == 3.0
                      and arr(e, "R").shape == (2, 2)
                      and resid_ok(arr(e, "R").T @ arr(e, "R")
                                   - np.array([[4., 2.], [2., 3.]])),
                      f"p={arr(e,'p')} R={arr(e,'R')}"), n=2)

for trial in range(10):
    n = int(rng.integers(2, 7))
    cx = trial % 4 == 3
    A = rand_mat(n, n, cx)
    fa = fmt(A)
    w = np.linalg.eigvals(A)
    w_sorted = w[np.lexsort((w.imag, w.real))].reshape(-1, 1)

    def eig_sorted(e, w_sorted=w_sorted):
        got = arr(e, "y").ravel()
        if got.size != w_sorted.size:
            return False, f"size {got.shape}"
        gs = got[np.lexsort((got.imag, got.real))].reshape(-1, 1)
        return (np.allclose(gs, w_sorted, rtol=1e-7, atol=1e-7),
                f"got {gs.ravel()} want {w_sorted.ravel()}")
    check_prop("decomp-eig-values", f"y=eig({fa});", eig_sorted, n=n)
    check_prop("decomp-eig-values", f"y=eig({fa},'vector');",
               eig_sorted, n=n)
    check_prop("decomp-eig-values", f"y=eig({fa},'nobalance');",
               eig_sorted, n=n)

    def eig_vec_ok(e, A=A):
        V, D = arr(e, "V"), arr(e, "D")
        ok = (resid_ok(A @ V - V @ D, np.max(np.abs(A)) * 10, tol=1e-7)
              and resid_ok(D - np.diag(np.diag(D))))
        return ok, "A*V=V*D"
    check_prop("decomp-eig-vectors", f"[V,D]=eig({fa});", eig_vec_ok, n=2)

    def eig_left_ok(e, A=A):
        V, D, W = arr(e, "V"), arr(e, "D"), arr(e, "W")
        ok = resid_ok(W.conj().T @ A - D @ W.conj().T,
                      np.max(np.abs(A)) * 10, tol=1e-7)
        return ok, "W'*A=D*W'"
    check_prop("decomp-eig-left", f"[V,D,W]=eig({fa});", eig_left_ok, n=2)

    B = spd(n)
    wg = sla.eigvals(A, B)
    wg_sorted = wg[np.lexsort((wg.imag, wg.real))].reshape(-1, 1)

    def eig_gen_ok(e, wg_sorted=wg_sorted):
        got = arr(e, "y").ravel()
        gs = got[np.lexsort((got.imag, got.real))].reshape(-1, 1)
        return (np.allclose(gs, wg_sorted, rtol=1e-7, atol=1e-7),
                f"got {gs.ravel()} want {wg_sorted.ravel()}")
    check_prop("decomp-eig-generalized", f"y=eig({fa},{fmt(B)});",
               eig_gen_ok, n=n)

    S = spd(n)

    def schur_ok(e, A=A, n=n):
        U, T = arr(e, "U"), arr(e, "T")
        ok = (resid_ok(U @ T @ U.conj().T - A, np.max(np.abs(A)) * 10,
                       tol=1e-7)
              and resid_ok(U.conj().T @ U - np.eye(n), tol=1e-7)
              and resid_ok(np.tril(T, -2)))
        return ok, "schur real quasi-triangular"
    check_prop("decomp-schur", f"[U,T]=schur({fa});", schur_ok, n=2)

    def schur_c_ok(e, A=A):
        U, T = arr(e, "U"), arr(e, "T")
        ok = (resid_ok(U @ T @ U.conj().T - A, np.max(np.abs(A)) * 10,
                       tol=1e-7)
              and resid_ok(np.tril(T, -1)))
        return ok, "schur complex triangular"
    check_prop("decomp-schur-complex",
               f"[U,T]=schur({fa},'complex');", schur_c_ok, n=2)
    check_prop("decomp-ordeig", f"y=sort(ordeig(schur({fa})));",
               lambda e, ws=w_sorted: (
                   np.allclose(np.sort_complex(arr(e, "y").ravel()),
                               np.sort_complex(ws.ravel()),
                               rtol=1e-6, atol=1e-6), "ordeig set"), n=n)

    def hess_ok(e, A=A, n=n):
        P, H = arr(e, "P"), arr(e, "H")
        ok = (resid_ok(P @ H @ P.conj().T - A, np.max(np.abs(A)) * 10,
                       tol=1e-7)
              and resid_ok(P.conj().T @ P - np.eye(n), tol=1e-7)
              and resid_ok(np.tril(H, -2)))
        return ok, "hess similarity/Hessenberg"
    check_prop("decomp-hess", f"[P,H]=hess({fa});", hess_ok, n=2)

    def balance_ok(e, A=A):
        T, Bm = arr(e, "T"), arr(e, "B")
        ok = resid_ok(np.linalg.inv(T) @ A @ T - Bm,
                      np.max(np.abs(A)) * 10, tol=1e-7)
        return ok, "B=T\\A*T"
    check_prop("decomp-balance", f"[T,B]=balance({fa});", balance_ok, n=2)
    check_prop("decomp-balance-noperm",
               f"[T,B]=balance({fa},'noperm');", balance_ok, n=2)

# eig 'chol' algorithm flag: symmetric A, SPD B
for trial in range(4):
    n = 4
    X = rand_mat(n, n); A = X + X.T
    B = spd(n)
    wg = sla.eigvalsh(A, B)
    check("decomp-eig-chol", f"y=sort(eig({fmt(A)},{fmt(B)},'chol'));",
          np.sort(wg).reshape(-1, 1), tol=1e-8)

# ---- solvers ----
for trial in range(12):
    n = int(rng.integers(2, 7))
    A = rand_mat(n, n) + n * np.eye(n)
    b = rand_mat(n, 2)
    check("solve-mldivide", f"y={fmt(A)}\\{fmt(b)};",
          np.linalg.solve(A, b), tol=1e-8)
    check("solve-linsolve", f"y=linsolve({fmt(A)},{fmt(b)});",
          np.linalg.solve(A, b), tol=1e-8)
    C = rand_mat(2, n)
    check("solve-mrdivide", f"y={fmt(C)}/{fmt(A)};",
          np.linalg.solve(A.T, C.T).T, tol=1e-8)
    # overdetermined least squares
    m = n + 3
    A2 = rand_mat(m, n); b2 = rand_mat(m, 1)
    check("solve-mldivide-over", f"y={fmt(A2)}\\{fmt(b2)};",
          np.linalg.lstsq(A2, b2, rcond=None)[0], tol=1e-8)
    C2 = rand_mat(1, m)
    check("solve-mrdivide-over", f"y={fmt(C2)}/{fmt(A2.T)};",
          np.linalg.lstsq(A2, C2.T, rcond=None)[0].T, tol=1e-8)
    # underdetermined: MATLAB basic solution
    A3 = rand_mat(n, n + 3); b3 = rand_mat(n, 1)

    def basic_ok(e, A3=A3, b3=b3, n=n):
        x = arr(e, "y")
        ok = (x.shape == (n + 3, 1)
              and resid_ok(A3 @ x - b3, np.max(np.abs(b3)), tol=1e-7)
              and int(np.sum(np.abs(x) > 1e-9)) <= n)
        return ok, f"x={x.ravel()} nnz={int(np.sum(np.abs(x)>1e-9))}"
    check_prop("solve-mldivide-under", f"y={fmt(A3)}\\{fmt(b3)};",
               basic_ok, n=2)
    check("solve-lsqminnorm", f"y=lsqminnorm({fmt(A3)},{fmt(b3)});",
          np.linalg.pinv(A3) @ b3, tol=1e-8)
    check("solve-pinv", f"y=pinv({fmt(A2)});", np.linalg.pinv(A2),
          tol=1e-8)

for trial in range(8):
    m, n, r = 5, 6, int(rng.integers(2, 5))
    A = rand_mat(m, r) @ rand_mat(r, n)
    fa = fmt(A)

    def null_ok(e, A=A, n=n, r=r):
        Z = arr(e, "y")
        ok = (Z.shape == (n, n - r)
              and resid_ok(A @ Z, tol=1e-7)
              and resid_ok(Z.conj().T @ Z - np.eye(n - r), tol=1e-7))
        return ok, f"Z{Z.shape}"
    check_prop("solve-null", f"y=null({fa});", null_ok, n=2)

    def orth_ok(e, A=A, m=m, r=r):
        Q = arr(e, "y")
        ok = (Q.shape == (m, r)
              and resid_ok(Q.conj().T @ Q - np.eye(r), tol=1e-7)
              and resid_ok(A - Q @ Q.conj().T @ A,
                           np.max(np.abs(A)), tol=1e-7))
        return ok, f"Q{Q.shape}"
    check_prop("solve-orth", f"y=orth({fa});", orth_ok, n=2)

check_prop("solve-null-rational", "y=null([1 2 3;4 5 6],'r');",
           lambda e: (arr(e, "y").shape == (3, 1)
                      and resid_ok(np.array([[1., 2, 3], [4, 5, 6]])
                                   @ arr(e, "y"), tol=1e-12),
                      f"Z={arr(e,'y').ravel()}"), n=2)
check("solve-orth-tol", "y=abs(orth(diag([1 1e-9]),1e-6));",
      [[1.0], [0.0]])
check("solve-lsqminnorm-tol",
      "y=lsqminnorm(diag([1 1e-9]),[1;1],1e-6);", [[1.0], [0.0]])

# dot / cross / kron
for trial in range(8):
    n = int(rng.integers(2, 8))
    a = rand_mat(1, n, trial % 2 == 1).ravel()
    b = rand_mat(1, n, trial % 2 == 1).ravel()
    check("solve-dot", f"y=dot({fmt(a)},{fmt(b)});",
          [[np.vdot(a, b)]], tol=1e-10)
    A = rand_mat(3, n); B = rand_mat(3, n)
    check("solve-dot-dim", f"y=dot({fmt(A)},{fmt(B)},1);",
          np.sum(A * B, axis=0, keepdims=True), tol=1e-10)
    check("solve-dot-dim", f"y=dot({fmt(A)},{fmt(B)},2);",
          np.sum(A * B, axis=1, keepdims=True), tol=1e-10)
    u = rand_mat(1, 3).ravel(); v = rand_mat(1, 3).ravel()
    check("solve-cross", f"y=cross({fmt(u)},{fmt(v)});",
          np.cross(u, v).reshape(1, -1), tol=1e-10)
    U = rand_mat(3, 4); V = rand_mat(3, 4)
    check("solve-cross-dim", f"y=cross({fmt(U)},{fmt(V)},1);",
          np.cross(U, V, axis=0), tol=1e-10)
    X = rand_mat(2, 3); Y = rand_mat(3, 2)
    check("solve-kron", f"y=kron({fmt(X)},{fmt(Y)});", np.kron(X, Y),
          tol=1e-10)
check_prop("solve-kron-sparse",
           "y=issparse(kron(sparse([1 0]),sparse([2 3])));",
           lambda e: (bool(np.asarray(e["y"]).ravel()[0]),
                      "kron sparse not sparse"), n=1)

# ---- matrix functions ----
for trial in range(8):
    n = int(rng.integers(2, 6))
    A = rand_mat(n, n) * 0.7
    fa = fmt(A)
    check("matfun-expm", f"y=expm({fa});", sla.expm(A), tol=1e-8)
    S = spd(n)
    check("matfun-logm", f"y=logm({fmt(S)});", sla.logm(S), tol=1e-8)
    check("matfun-sqrtm", f"y=sqrtm({fmt(S)});", sla.sqrtm(S), tol=1e-8)
    check("matfun-funm-exp", f"y=funm({fa},@exp);", sla.expm(A),
          tol=1e-8)
    check("matfun-funm-sin", f"y=funm({fa},@sin);",
          sla.funm(A, np.sin), tol=1e-8)

# ---- special matrices ----
for n in (1, 3, 4, 5, 6, 7, 8):
    def magic_ok(e, n=n):
        M = np.real(arr(e, "y"))
        if n == 1:
            return M.shape == (1, 1) and M[0, 0] == 1, f"M={M}"
        target = n * (n * n + 1) / 2
        ok = (M.shape == (n, n)
              and sorted(M.ravel().tolist())
              == [float(i) for i in range(1, n * n + 1)]
              and np.allclose(M.sum(axis=0), target)
              and np.allclose(M.sum(axis=1), target)
              and abs(np.trace(M) - target) < 1e-9
              and abs(np.trace(np.fliplr(M)) - target) < 1e-9)
        return ok, f"magic({n}) sums"
    check_prop("special-magic", f"y=magic({n});", magic_ok, n=2)
check("special-magic", "y=magic(3);",
      [[8, 1, 6], [3, 5, 7], [4, 9, 2]])
check("special-gallery-magic", "y=gallery('magic',3);",
      [[8, 1, 6], [3, 5, 7], [4, 9, 2]])
for n in (1, 2, 3, 5, 8):
    from math import comb
    P = np.array([[comb(i + j, i) for j in range(n)] for i in range(n)],
                 dtype=float)
    check("special-pascal", f"y=pascal({n});", P, tol=1e-12)
    H = np.array([[1.0 / (i + j + 1) for j in range(n)]
                  for i in range(n)])
    check("special-hilb", f"y=hilb({n});", H, tol=1e-12)
check("special-invhilb", "y=invhilb(3);",
      [[9, -36, 30], [-36, 192, -180], [30, -180, 180]], tol=1e-9)
for n in (2, 4, 8, 12, 20):
    def had_ok(e, n=n):
        H = np.real(arr(e, "y"))
        ok = (H.shape == (n, n)
              and set(np.unique(H).tolist()) <= {-1.0, 1.0}
              and np.allclose(H @ H.T, n * np.eye(n)))
        return ok, f"hadamard({n})"
    check_prop("special-hadamard", f"y=hadamard({n});", had_ok, n=2)
v = np.array([1.0, 2.0, 3.0, 5.0])
check("special-vander", f"y=vander({fmt(v)});", np.vander(v), tol=1e-12)
check("special-vander", f"y=vander({fmt(v.reshape(-1, 1))});",
      np.vander(v), tol=1e-12)
check("special-compan", "y=compan([1 -3 2]);", [[3, -2], [1, 0]])
check("special-compan", "y=sort(eig(compan([1 -6 11 -6])));",
      [[1.0], [2.0], [3.0]], tol=1e-9)
check("special-hankel", "y=hankel([1 2 3]);",
      [[1, 2, 3], [2, 3, 0], [3, 0, 0]])
check("special-hankel", "y=hankel([1 2 3],[3 4 5]);",
      [[1, 2, 3], [2, 3, 4], [3, 4, 5]])
check("special-toeplitz", "y=toeplitz([1 2 3]);",
      [[1, 2, 3], [2, 1, 2], [3, 2, 1]])
check("special-toeplitz", "y=toeplitz([1 2 3],[1 4 5]);",
      [[1, 4, 5], [2, 1, 4], [3, 2, 1]])
check("special-wilkinson", "y=wilkinson(3);",
      [[1, 1, 0], [1, 0, 1], [0, 1, 1]])
check_prop("special-rosser", "y=rosser();",
           lambda e: (arr(e, "y").shape == (8, 8)
                      and resid_ok(arr(e, "y") - arr(e, "y").T),
                      "rosser symmetric 8x8"), n=2)

# ---- iterative / estimates ----
for trial in range(6):
    n = 8
    X = rand_mat(n, n); A = X + X.T + n * np.eye(n)
    w = np.linalg.eigvalsh(A)
    check("iter-eigs", f"y=sort(eigs({fmt(A)},3));",
          np.sort(w[-3:]).reshape(-1, 1), tol=1e-7)
    s = np.linalg.svd(A, compute_uv=False)
    check("iter-svds", f"y=svds({fmt(A)},3);", s[:3].reshape(-1, 1),
          tol=1e-7)
    check("iter-normest", f"y=normest({fmt(A)});", [[s[0]]], tol=0.02)

    def condest_ok(e, A=A):
        est = float(np.real(arr(e, "y")[0, 0]))
        c1 = np.linalg.cond(A, 1)
        return (c1 / 10 <= est <= c1 * (1 + 1e-9),
                f"condest={est} cond1={c1}")
    check_prop("iter-condest", f"y=condest({fmt(A)});", condest_ok, n=1)

# ---- single-class preservation ----
SINGLE_CASES = [
    ("det", "det(single([2 0;0 3]))"),
    ("norm", "norm(single([3 4]))"),
    ("norm-mat", "norm(single([1 2;3 4]))"),
    ("trace", "trace(single([1 2;3 4]))"),
    ("cond", "cond(single([1 0;0 2]))"),
    ("rcond", "rcond(single([1 0;0 2]))"),
    ("dot", "dot(single([1 2]),single([3 4]))"),
    ("dot-mixed", "dot(single([1 2]),[3 4])"),
    ("cross", "cross(single([1 0 0]),single([0 1 0]))"),
    ("logm", "logm(single([2.718281828459045 0;0 2.718281828459045]))"),
    ("schur", "schur(single([2 1;1 2]))"),
    ("hess", "hess(single([1 2 3;4 5 6;7 8 9]))"),
    ("null", "null(single([1 2;2 4]))"),
    ("orth", "orth(single([1 2;2 4]))"),
    ("balance", "balance(single([1 100;0.01 1]))"),
    ("normest", "normest(single([1 2;3 4]))"),
    ("condest", "condest(single([1 2;3 4]))"),
    ("mldivide-mixed", "single([2 0;0 4])\\[2;8]"),
    ("mldivide-mixed2", "[2 0;0 4]\\single([2;8])"),
    ("mrdivide-mixed", "[2 8]/single([2 0;0 4])"),
    # regression: already single before this run (probe-verified)
    ("eig", "eig(single([2 1;1 2]))"),
    ("chol", "chol(single([4 2;2 3]))"),
    ("svd", "svd(single([1 2;3 4]))"),
    ("pinv", "pinv(single([2 0;0 4]))"),
    ("expm", "expm(single([0 1;0 0]))"),
    ("sqrtm", "sqrtm(single([4 0;0 9]))"),
    ("funm", "funm(single([2 0;0 3]),@exp)"),
    ("kron", "kron(single([1 2]),single([3 4]))"),
    ("eigs", "eigs(single([2 1;1 2]),1)"),
    ("svds", "svds(single([1 2;3 4]),1)"),
    ("lsqminnorm", "lsqminnorm(single([1 1]),single(2))"),
    ("mldivide", "single([2 0;0 4])\\single([2;8])"),
    ("linsolve", "linsolve(single([2 0;0 4]),single([2;8]))"),
]
for name, expr in SINGLE_CASES:
    check_class(f"single-{name}", expr, "single")
# multi-output single factors
for name, src in [
        ("lu", "[L,U,P]=lu(single([2 1;4 3])); y=class(L);"),
        ("qr", "[Q,R]=qr(single([1 2;3 4])); y=class(Q);"),
        ("eigV", "[V,D]=eig(single([2 1;1 2])); y=class(V);"),
        ("svdU", "[U,S,V]=svd(single([1 2;3 4])); y=class(U);")]:
    runs += 1
    try:
        got = mr.run_source(src).env["y"]
    except Exception as e:
        record(f"single-{name}", 1, 1, f"{src} -> {e}")
        continue
    record(f"single-{name}", 0 if got == "single" else 1, 1,
           f"{src} -> {got!r}")

# ---- empty / edge shapes ----
check("empty-det", "y=det(zeros(0,0));", [[1.0]])
check("empty-norm", "y=norm([]);", [[0.0]])
check("empty-norm", "y=norm(zeros(0,3));", [[0.0]])
check("empty-rank", "y=rank([]);", [[0.0]])
check("empty-cond", "y=cond([]);", [[0.0]])
check_prop("empty-inv", "y=size(inv(zeros(0,0)));",
           lambda e: (np.array_equal(np.real(arr(e, "y")), [[0, 0]]),
                      f"{arr(e,'y')}"), n=1)
check_prop("empty-eig", "y=size(eig(zeros(0,0)));",
           lambda e: (np.array_equal(np.real(arr(e, "y")), [[0, 1]]),
                      f"{arr(e,'y')}"), n=1)
check_prop("empty-svd", "y=size(svd(zeros(0,3)));",
           lambda e: (np.array_equal(np.real(arr(e, "y")), [[0, 1]]),
                      f"{arr(e,'y')}"), n=1)
check_prop("empty-pinv", "y=size(pinv(zeros(0,3)));",
           lambda e: (np.array_equal(np.real(arr(e, "y")), [[3, 0]]),
                      f"{arr(e,'y')}"), n=1)
check_prop("empty-null", "y=size(null(eye(2)));",
           lambda e: (np.array_equal(np.real(arr(e, "y")), [[2, 0]]),
                      f"{arr(e,'y')}"), n=1)
check_prop("empty-orth", "y=size(orth(zeros(2)));",
           lambda e: (np.array_equal(np.real(arr(e, "y")), [[2, 0]]),
                      f"{arr(e,'y')}"), n=1)
check_prop("empty-kron", "y=size(kron([],[1 2]));",
           lambda e: (np.array_equal(np.real(arr(e, "y")), [[0, 0]]),
                      f"{arr(e,'y')}"), n=1)

# ---- polyeig: one output must be eigenvalues (documented) ----
check("polyeig-values", "y=polyeig([-2],[1]);", [[2.0]])
check("polyeig-values", "y=sort(polyeig([2],[-3],[1]));",
      [[1.0], [2.0]], tol=1e-9)
check_prop("polyeig-values", "y=polyeig([0 -2;1 0],eye(2));",
           lambda e: (arr(e, "y").shape == (2, 1)
                      and np.allclose(
                          np.sort_complex(arr(e, "y").ravel()),
                          np.sort_complex([1.4142135623730951j,
                                           -1.4142135623730951j]),
                          rtol=1e-9, atol=1e-9),
                      f"y={arr(e,'y')}"), n=2)
check_prop("polyeig-two-out", "[X,e]=polyeig([0 -2;1 0],eye(2));",
           lambda e: (arr(e, "X").shape == (2, 2)
                      and np.allclose(
                          np.sort_complex(arr(e, "e").ravel()),
                          np.sort_complex([1.4142135623730951j,
                                           -1.4142135623730951j]),
                          rtol=1e-9, atol=1e-9),
                      f"e={arr(e,'e')}"), n=2)

# ---- decomposition object (MATLAB R2017b+) ----
check("decomposition-object",
      "d=decomposition([2 0;0 4]); y=d\\[2;8];", [[1.0], [2.0]])
check("decomposition-object",
      "d=decomposition([4 2;2 3],'chol'); y=d\\[6;5];",
      np.linalg.solve(np.array([[4., 2.], [2., 3.]]),
                      np.array([[6.], [5.]])))

# ---- documented errors ----
for src in ("y=det([1 2 3;4 5 6]);", "y=eig([1 2 3;4 5 6]);",
            "y=inv([1 2 3;4 5 6]);", "y=chol([1 2 3;4 5 6]);",
            "y=chol([1 2;2 1]);", "y=norm([1 2;3 4],3);",
            "y=norm([1 -2],-1);", "y=cross([1 0],[0 1]);",
            "y=hadamard(3);", "y=pinv([1 0;0 1],-1);",
            "y=rank([1 0;0 1],-1);", "y=svd([1 2;3 4],'bogus');",
            "y=eig([2 1;1 2],'bogus');", "[Q,R]=qr([1 2;3 4],'bogus');",
            "[L,U,P]=lu([2 1;4 3],'bogus');",
            "y=schur([1 2 3;4 5 6]);", "y=hess([1 2 3;4 5 6]);",
            "y=expm([1 2 3;4 5 6]);", "y=balance([1 2 3;4 5 6]);",
            "y=dot([1 2],[1 2 3]);", "y=linsolve([1 2;3 4],[1;2;3]);"):
    check_err("err-documented", src)

# ---- summary ----
total_bad = sum(v[0] for v in stats.values())
total = sum(v[1] for v in stats.values())
print(f"fuzz1073 linear algebra: {runs} runs, {total} cases, "
      f"{total_bad} mismatches")
for sec in sorted(stats):
    bad, tot = stats[sec]
    flag = "  <-- MISMATCH" if bad else ""
    print(f"  {sec:28s} {bad:5d}/{tot:<5d}{flag}")
    if bad and sec in examples:
        print(f"      e.g. {examples[sec][:200]}")
sys.exit(1 if total_bad else 0)
