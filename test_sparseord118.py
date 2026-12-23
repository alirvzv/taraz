#!/usr/bin/env python3
"""Guard for Plan-2 step 118: the documented sparse ordering and
structure family -- amd, symamd, colamd, colperm, dmperm, sprank,
etree, spconvert, spones, spalloc, spfun, sprandsym.

Witnesses are independent of the implementation:
- fill in the Cholesky factor of an arrow matrix and a 2-D grid
  Laplacian, counted with numpy on the permuted matrix (the
  documented purpose of amd/symamd: chol(S(p,p)) sparser);
- structural rank and the Dulmage-Mendelsohn block form checked
  against scipy's maximum bipartite matching and by verifying
  the documented coarse/fine zero blocks entry by entry;
- the elimination tree of a tridiagonal and of an arrow matrix
  computed by hand;
- spconvert's documented external format (including the
  four-column complex form and a zero entry fixing the size),
  spones/spfun/spalloc/sprandsym pattern properties.
"""
import unittest

import numpy as np
from scipy.sparse import csc_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from mr import run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def scal(e, name):
    return float(arr(e, name).ravel()[0])


def row(e, name):
    return [int(x) for x in arr(e, name).ravel()]


ARROW = ("n = 40; A = sparse(n, n); A(1, :) = 1; A(:, 1) = 1; "
         "A = A + 40*speye(n); ")
GRID = ("m = 12; e = ones(m, 1); "
        "T = spdiags([-e 2*e -e], -1:1, m, m); "
        "G = kron(speye(m), T) + kron(T, speye(m)) + speye(m*m); ")


def chol_nnz(mat):
    """nnz of the exact Cholesky factor pattern via dense chol
    with a tiny diagonal shift already present in the witness
    matrices; entries below 1e-12 count as structural zeros only
    when the elimination game says so -- use symbolic instead."""
    n = mat.shape[0]
    adj = [set(np.nonzero(mat[i])[0]) - {i} for i in range(n)]
    nnz = 0
    alive = [True] * n
    for i in range(n):
        nbrs = [j for j in adj[i] if alive[j] and j > i]
        nnz += 1 + len(nbrs)
        for x in nbrs:
            adj[x] |= set(nbrs) - {x}
        alive[i] = False
    return nnz


def arrow_np(n=40):
    a = np.eye(n) * 40
    a[0, :] += 1
    a[:, 0] += 1
    a[0, 0] -= 1
    return (a != 0).astype(float)


def grid_np(m=12):
    t = np.diag(2 * np.ones(m)) - np.diag(np.ones(m - 1), 1) \
        - np.diag(np.ones(m - 1), -1)
    g = np.kron(np.eye(m), t) + np.kron(t, np.eye(m)) + np.eye(m * m)
    return (g != 0).astype(float)


class TestOrdering(unittest.TestCase):
    def test_amd_arrow_fill(self):
        e = env(ARROW + "p = amd(A);")
        p = row(e, "p")
        self.assertEqual(sorted(p), list(range(1, 41)))
        a = arrow_np()
        natural = chol_nnz(a)
        permuted = chol_nnz(a[np.ix_([x - 1 for x in p],
                                     [x - 1 for x in p])])
        # natural order fills the whole trailing block; amd puts
        # the hub last and the factor is the arrow itself
        self.assertGreater(natural, 700)
        self.assertLessEqual(permuted, 2 * 40)

    def test_symamd_colamd_grid_fill(self):
        e = env(GRID + "p = symamd(G); q = colamd(G);")
        g = grid_np()
        natural = chol_nnz(g)
        for name in ("p", "q"):
            perm = [x - 1 for x in row(e, name)]
            self.assertEqual(sorted(perm), list(range(144)))
            filled = chol_nnz(g[np.ix_(perm, perm)])
            self.assertLess(filled, natural)

    def test_colperm_counts(self):
        e = env("A = sparse([1 0 1 0; 1 1 0 0; 0 1 0 0]); "
                "p = colperm(A);")
        # column counts 2,2,1,0 -> nondecreasing
        self.assertEqual(row(e, "p"), [4, 3, 1, 2])

    def test_amd_stats_and_opts(self):
        e = env(ARROW + "[p, stats] = amd(A); "
                "p2 = amd(A, struct('dense', 10));")
        self.assertEqual(sorted(row(e, "p2")), list(range(1, 41)))
        self.assertGreaterEqual(arr(e, "stats").size, 4)


class TestDmperm(unittest.TestCase):
    # underdetermined block (2 rows, 3 cols), well-determined
    # reducible pair, overdetermined block (3 rows, 2 cols)
    SRC = ("A = sparse([1 1 0 0 0 0 0; 0 1 1 0 0 0 0; "
           "0 0 0 1 1 0 0; 0 0 0 0 1 0 0; "
           "0 0 0 0 0 1 0; 0 0 0 0 0 1 1; 0 0 0 0 0 0 1]); ")

    def test_sprank_vs_scipy(self):
        e = env(self.SRC + "r = sprank(A); p = dmperm(A);")
        a = np.array([[1, 1, 0, 0, 0, 0, 0],
                      [0, 1, 1, 0, 0, 0, 0],
                      [0, 0, 0, 1, 1, 0, 0],
                      [0, 0, 0, 0, 1, 0, 0],
                      [0, 0, 0, 0, 0, 1, 0],
                      [0, 0, 0, 0, 0, 1, 1],
                      [0, 0, 0, 0, 0, 0, 1]], dtype=float)
        match = maximum_bipartite_matching(csc_matrix(a),
                                           perm_type="column")
        self.assertEqual(scal(e, "r"), int(np.sum(match >= 0)))
        p = row(e, "p")
        self.assertEqual(len(p), 7)
        for j, i in enumerate(p):
            if i:
                self.assertNotEqual(a[i - 1, j], 0)
        self.assertEqual(sum(1 for i in p if i), scal(e, "r"))

    def test_coarse_and_fine_blocks(self):
        e = env(self.SRC + "[p, q, r, s, cc, rr] = dmperm(A);")
        a = np.zeros((7, 7))
        for i, j in [(0, 0), (0, 1), (1, 1), (1, 2), (2, 3),
                     (2, 4), (3, 4), (4, 5), (5, 5), (5, 6),
                     (6, 6)]:
            a[i, j] = 1
        p = [x - 1 for x in row(e, "p")]
        q = [x - 1 for x in row(e, "q")]
        self.assertEqual(sorted(p), list(range(7)))
        self.assertEqual(sorted(q), list(range(7)))
        c = a[np.ix_(p, q)]
        rr = row(e, "rr")
        cc = row(e, "cc")
        self.assertEqual(len(rr), 5)
        self.assertEqual(len(cc), 5)
        # documented coarse zero blocks
        for bi in range(4):
            for bj in range(4):
                if (bi, bj) in [(1, 0), (1, 1), (2, 0), (2, 1),
                                (2, 2), (3, 0), (3, 1), (3, 2)]:
                    block = c[rr[bi] - 1:rr[bi + 1] - 1,
                              cc[bj] - 1:cc[bj + 1] - 1]
                    self.assertEqual(np.count_nonzero(block), 0,
                                     (bi, bj))
        # A12, A23, A34 square with zero-free diagonal
        for bi, bj in [(0, 1), (1, 2), (2, 3)]:
            block = c[rr[bi] - 1:rr[bi + 1] - 1,
                      cc[bj] - 1:cc[bj + 1] - 1]
            self.assertEqual(block.shape[0], block.shape[1])
            if block.size:
                self.assertTrue(np.all(np.diag(block) != 0))
        self.assertEqual(rr[3] - 1, 6)  # sprank
        # fine decomposition: block upper triangular
        r = row(e, "r")
        s = row(e, "s")
        self.assertEqual(len(r), len(s))
        for bi in range(len(r) - 1):
            for bj in range(len(s) - 1):
                if bi > bj:
                    block = c[r[bi] - 1:r[bi + 1] - 1,
                              s[bj] - 1:s[bj + 1] - 1]
                    self.assertEqual(np.count_nonzero(block), 0)

    def test_square_full_rank_zero_free_diagonal(self):
        e = env("A = sparse([0 1 0; 0 0 1; 1 0 0]); p = dmperm(A);")
        self.assertEqual(row(e, "p"), [3, 1, 2])


class TestEtree(unittest.TestCase):
    def test_tridiagonal(self):
        e = env("e = ones(5, 1); "
                "A = spdiags([e e e], -1:1, 5, 5); "
                "[p, q] = etree(A);")
        self.assertEqual(row(e, "p"), [2, 3, 4, 5, 0])
        self.assertEqual(row(e, "q"), [1, 2, 3, 4, 5])

    def test_arrow_and_col(self):
        e = env("A = sparse(4, 4); A(1, :) = 1; A(:, 1) = 1; "
                "A = A + speye(4); p = etree(A); "
                "B = sparse([1 0; 1 1; 0 1]); pc = etree(B, 'col');")
        # hub is node 1: every leaf's parent chain ends at 1?
        # elimination order is the given order: leaf 2 fills
        # against 3,4 through hub, so parents are 3,4,0 and the
        # hub's parent is 2 (first fill neighbour)
        self.assertEqual(row(e, "p"), [2, 3, 4, 0])
        # B'*B pattern is 2x2 full: parent of 1 is 2
        self.assertEqual(row(e, "pc"), [2, 0])


class TestStructureUtilities(unittest.TestCase):
    def test_spconvert(self):
        e = env("A = spconvert([1 2 3; 2 1 4; 3 3 0]); "
                "B = spconvert([1 1 3 4; 2 2 0 -1]); "
                "sa = size(A); va = full(A); vb = full(B);")
        self.assertEqual(row(e, "sa"), [3, 3])
        np.testing.assert_allclose(
            arr(e, "va"), [[0, 3, 0], [4, 0, 0], [0, 0, 0]])
        self.assertAlmostEqual(arr(e, "vb")[0, 0], 3)
        e2 = env("B = spconvert([1 1 3 4]); w = imag(full(B));")
        self.assertEqual(scal(e2, "w"), 4)

    def test_spones_spfun_spalloc(self):
        e = env("S = sparse([2 0 -3; 0 5 0]); O = full(spones(S)); "
                "F = full(spfun(@(x) x.^2 + 1, S)); "
                "Z = spalloc(3, 4, 10); sz = size(Z); nz = nnz(Z); "
                "sp = issparse(Z);")
        np.testing.assert_allclose(arr(e, "O"),
                                   [[1, 0, 1], [0, 1, 0]])
        np.testing.assert_allclose(arr(e, "F"),
                                   [[5, 0, 10], [0, 26, 0]])
        self.assertEqual(row(e, "sz"), [3, 4])
        self.assertEqual(scal(e, "nz"), 0)
        self.assertEqual(scal(e, "sp"), 1)

    def test_sprandsym(self):
        e = env("rng(7); R = sprandsym(30, 0.2); "
                "d = norm(full(R - R'), inf); sp = issparse(R); "
                "S = sparse([0 1 0; 1 0 1; 0 1 0]); "
                "rng(7); R2 = sprandsym(S); "
                "pat = full(spones(R2));")
        self.assertEqual(scal(e, "d"), 0)
        self.assertEqual(scal(e, "sp"), 1)
        np.testing.assert_allclose(
            arr(e, "pat"), [[0, 1, 0], [1, 0, 1], [0, 1, 0]])


if __name__ == "__main__":
    unittest.main()
