#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1204 (Lane 1, compat): MATLAB decomposition object.

Before this step decomposition was undefined -- the sole Taraz
failure (adv20) in the step-1201 competitor corpus (advanced
19/20, notes/COMPETITOR-REMEASURE-2026-12-30l-fa.md).  The exact
adv20 script from fuzz/compat1201.py is pinned first below.

Oracle: independent NumPy/SciPy computations in this file --
numpy.linalg.solve for square systems, lstsq for the cod
minimum-norm and singular cases, scipy lu_factor/lu_solve as a
second LU witness, closed-form basic solution for the
underdetermined qr case; seeded random matrices per type with
residual norms asserted, not just solution closeness.  MATLAB is
not live here; the type/property/operator contract is the
MathWorks decomposition page read 2026-12-30 (types qr/cod/lu/
ldl/chol/triangular/permutedTriangular/banded/hessenberg/
diagonal, triangular flag only for ldl/chol/triangular, qr
cannot solve A'\\B or B/A, rank(d) only qr/cod, rcond(d) all but
qr/cod).  Fall-through pins: plain A\\b, mldivide(A,B), rank(A),
struct transpose and tf-struct algebra are unchanged; unknown
type ('crout' is not a documented decomposition type),
non-square lu, non-Hermitian/non-positive-definite chol,
non-triangular 'triangular', qr transpose/mrdivide solves and a
wrong-row right-hand side still error.
"""
import unittest

import numpy as np
from scipy.linalg import lu_factor, lu_solve

import mr
from mr import EvalError

RNG = np.random.default_rng(1204)


def mat(m):
    m = np.asarray(m)
    if np.iscomplexobj(m):
        rows = []
        for row in m:
            rows.append(" ".join(
                "%.17g%+.17gi" % (v.real, v.imag) for v in row))
        return "[" + ";".join(rows) + "]"
    m = np.asarray(m, dtype=float)
    if m.ndim == 1:
        m = m.reshape(-1, 1)
    return "[" + ";".join(" ".join("%.17g" % v for v in row)
                          for row in m) + "]"


def val(src, var="y"):
    return mr.run_source(src).env[var]


def solve_src(A, B, *opts):
    opt = "".join(",%s" % o for o in opts)
    return val("d=decomposition(%s%s); y=d\\%s;"
               % (mat(A), opt, mat(B)))


class TestCompat1204(unittest.TestCase):
    def assertClose(self, got, want, tol=1e-9):
        got = np.asarray(got, dtype=complex)
        want = np.asarray(want, dtype=complex)
        self.assertEqual(got.shape, want.shape)
        self.assertLessEqual(float(np.max(np.abs(got - want))),
                             tol)

    def test_adv20_exact(self):
        # fuzz/compat1201.py adv20, verbatim
        out = val("A=[1 2;3 4]; d=decomposition(A); "
                  "out=[(d\\[5;11])'];", "out")
        self.assertClose(out, [[1.0, 2.0]], 1e-12)

    def test_auto_type_selection(self):
        cases = [
            ("[1 2;3 4]", "lu"),
            ("[4 1;1 4]", "chol"),
            ("[1 2;2 1]", "ldl"),          # symmetric indefinite
            ("[2 0;0 4]", "diagonal"),
            ("[1 2;0 4]", "triangular"),
            ("[1 2 3;4 5 6]", "qr"),
            ("[1 2;3 4;5 6]", "qr"),
        ]
        for src, want in cases:
            got = val("d=decomposition(%s); y=d.Type;" % src)
            self.assertEqual(got, want, src)

    def test_properties(self):
        env = mr.run_source(
            "d=decomposition([1 2 3;4 5 6]);"
            "a=d.MatrixSize; b=d.CheckCondition; c=d.Datatype;"
            "e=d.IsReal; f=d.IsSparse; g=d.ScaleFactor;"
            "h=d.IsConjugateTransposed;").env
        self.assertClose(env["a"], [[2, 3]])
        self.assertTrue(bool(env["b"].ravel()[0]))
        self.assertEqual(env["c"], "double")
        self.assertTrue(bool(env["e"].ravel()[0]))
        self.assertFalse(bool(env["f"].ravel()[0]))
        self.assertClose(env["g"], [[1]])
        self.assertFalse(bool(env["h"].ravel()[0]))

    def test_random_square_types_residual(self):
        # lu / banded / hessenberg / permutedTriangular share the
        # LU factor path; each is checked against numpy solve and
        # the residual A x - B, multiple right-hand sides included
        for trial in range(6):
            n = 3 + trial
            A = RNG.standard_normal((n, n)) + n * np.eye(n)
            B = RNG.standard_normal((n, 3))
            want = np.linalg.solve(A, B)
            for typ in ("'lu'", "'banded'",
                        "'permutedTriangular'"):
                got = solve_src(A, B, typ)
                self.assertClose(got, want, 1e-8)
                self.assertLess(
                    float(np.linalg.norm(A @ got - B)), 1e-8)
            # scipy LU as a second, independent witness
            got = solve_src(A, B, "'lu'")
            self.assertClose(
                got, lu_solve(lu_factor(A), B), 1e-10)
        H = np.triu(RNG.standard_normal((6, 6)), -1) \
            + 6 * np.eye(6)
        B = RNG.standard_normal((6, 2))
        got = solve_src(H, B, "'hessenberg'")
        self.assertClose(got, np.linalg.solve(H, B), 1e-8)

    def test_chol_ldl_triangular_diagonal(self):
        M = RNG.standard_normal((5, 5))
        A = M @ M.T + 5 * np.eye(5)
        B = RNG.standard_normal((5, 2))
        want = np.linalg.solve(A, B)
        for opts in (("'chol'",), ("'chol'", "'upper'"),
                     ("'chol'", "'lower'"), ("'ldl'",), ()):
            self.assertClose(solve_src(A, B, *opts), want, 1e-8)
        # triangular flag reads only the named triangle: garbage
        # in the other triangle must not change the solve
        G = A.copy()
        G[np.tril_indices(5, -1)] = 99.0
        self.assertClose(solve_src(G, B, "'chol'", "'upper'"),
                         want, 1e-8)
        # Hermitian indefinite ldl, incl. a zero leading pivot
        S = np.array([[0.0, 1, 2], [1, 0, 3], [2, 3, 0]])
        self.assertClose(solve_src(S, [[1], [2], [3]], "'ldl'"),
                         np.linalg.solve(S, [[1], [2], [3]]),
                         1e-10)
        T = np.triu(RNG.standard_normal((4, 4))) + 4 * np.eye(4)
        B4 = RNG.standard_normal((4, 1))
        self.assertClose(solve_src(T, B4, "'triangular'"),
                         np.linalg.solve(T, B4), 1e-9)
        D = np.diag([2.0, -3.0, 5.0])
        self.assertClose(solve_src(D, [[2], [6], [10]],
                                   "'diagonal'"),
                         [[1], [-2], [2]], 1e-12)

    def test_qr_cod_rectangular(self):
        A = RNG.standard_normal((7, 4))
        B = RNG.standard_normal((7, 2))
        want = np.linalg.lstsq(A, B, rcond=None)[0]
        for typ in ("'qr'", "'cod'"):
            got = solve_src(A, B, typ)
            self.assertClose(got, want, 1e-8)
            # least-squares residual is orthogonal to range(A)
            self.assertLess(
                float(np.linalg.norm(A.T @ (A @ got - B))), 1e-7)
        # underdetermined: qr gives the basic solution (at most m
        # nonzeros, exact fit), cod the minimum-norm solution
        A = np.array([[1.0, 2, 3], [4, 5, 6]])
        b = np.array([[5.0], [11.0]])
        got_qr = solve_src(A, b, "'qr'")
        self.assertLess(float(np.linalg.norm(A @ got_qr - b)),
                        1e-10)
        self.assertLessEqual(int(np.sum(np.abs(got_qr) > 1e-9)),
                             2)
        got_cod = solve_src(A, b, "'cod'")
        self.assertClose(got_cod,
                         np.linalg.lstsq(A, b, rcond=None)[0],
                         1e-10)
        self.assertLess(float(np.linalg.norm(got_cod)),
                        float(np.linalg.norm(got_qr)))

    def test_operators(self):
        A = np.array([[1.0, 2], [3, 4]])
        # b/d solves xA = b; (d')\b solves A' x = b
        got = val("d=decomposition([1 2;3 4]); y=[5 11]/d;")
        self.assertClose(got, np.linalg.solve(A.T, [[5], [11]]).T,
                         1e-10)
        got = val("d=decomposition([1 2;3 4]); y=(d')\\[5;11];")
        self.assertClose(got, np.linalg.solve(A.T, [[5], [11]]),
                         1e-10)
        self.assertTrue(bool(val(
            "d=decomposition([1 2;3 4]);"
            "y=(d').IsConjugateTransposed;").ravel()[0]))
        # scalar scale / negate / divide, ScaleFactor tracked
        env = mr.run_source(
            "d=decomposition([1 2;3 4]); e=2*d; y=e\\[10;22];"
            "s=e.ScaleFactor; f=-d; z=f\\[-5;-11];"
            "g=d/2; w=g\\[2.5;5.5];").env
        self.assertClose(env["y"], [[1], [2]], 1e-10)
        self.assertClose(env["s"], [[2]])
        self.assertClose(env["z"], [[1], [2]], 1e-10)
        self.assertClose(env["w"], [[1], [2]], 1e-10)
        # mldivide / mrdivide builtin forms
        self.assertClose(
            val("d=decomposition([1 2;3 4]);"
                "y=mldivide(d,[5;11]);"), [[1], [2]], 1e-10)
        self.assertClose(
            val("d=decomposition([1 2;3 4]);"
                "y=mrdivide([5 11],d);"),
            np.linalg.solve(A.T, [[5], [11]]).T, 1e-10)
        # repeated solves in a loop reuse the object
        self.assertClose(
            val("d=decomposition([2 1;1 3]); s=0;"
                "for i=1:5, x=d\\[i;i]; s=s+x(1); end; y=s;"),
            [[6]], 1e-10)

    def test_complex_and_single_and_sparse(self):
        A = np.array([[2 + 1j, 1j], [0, 3 - 1j]])
        b = np.array([[1 + 2j], [2 - 1j]])
        got = solve_src(A, b)
        self.assertClose(got, np.linalg.solve(A, b), 1e-10)
        got = val("d=decomposition(single([1 2;3 4]));"
                  "y=d\\single([5;11]);")
        self.assertEqual(np.asarray(got).dtype, np.float32)
        self.assertClose(got, [[1], [2]], 1e-5)
        env = mr.run_source(
            "d=decomposition(sparse([1 2;3 4]));"
            "y=d\\[5;11]; s=d.IsSparse;").env
        self.assertClose(env["y"], [[1], [2]], 1e-10)
        self.assertTrue(bool(env["s"].ravel()[0]))

    def test_singular_and_condition(self):
        # singular lu: minimum-norm least squares, like A\b here
        got = val("d=decomposition([1 2;2 4]); y=d\\[3;6];")
        self.assertClose(
            got, np.linalg.lstsq([[1, 2], [2, 4]], [[3], [6]],
                                 rcond=None)[0], 1e-10)
        self.assertTrue(bool(val(
            "d=decomposition(hilb(8));"
            "y=isIllConditioned(d);").ravel()[0]))
        self.assertFalse(bool(val(
            "d=decomposition([1 2;3 4]);"
            "y=isIllConditioned(d);").ravel()[0]))
        self.assertClose(
            val("d=decomposition([1 2;3 4]); y=rcond(d);"),
            [[1.0 / np.linalg.cond([[1, 2], [3, 4]], 1)]],
            1e-12)
        self.assertClose(
            val("d=decomposition([1 2;2 4],'qr'); y=rank(d);"),
            [[1]])
        self.assertClose(
            val("d=decomposition([1 2;3 4],'cod'); y=rank(d);"),
            [[2]])
        # CheckCondition / RankTolerance accepted and stored
        env = mr.run_source(
            "d=decomposition([1 2;3 4],'CheckCondition',false);"
            "y=d.CheckCondition;").env
        self.assertFalse(bool(env["y"].ravel()[0]))

    def test_errors(self):
        bad = [
            "d=decomposition([1 2;3 4],'crout');",
            "d=decomposition([1 2 3;4 5 6],'lu');",
            "d=decomposition([1 2;3 4],'chol');",
            "d=decomposition([1 2;2 1],'chol');",   # not pos def
            "d=decomposition([1 2;3 4],'ldl');",
            "d=decomposition([1 2;3 4],'triangular');",
            "d=decomposition([1 2;3 4],'diagonal');",
            "d=decomposition([1 2;3 4],'lu','upper');",
            "d=decomposition([1 2;3 4],'qr'); y=(d')\\[5;11];",
            "d=decomposition([1 2;3 4],'qr'); y=[5 11]/d;",
            "d=decomposition([1 2;3 4]); y=d\\[1;2;3];",
            "d=decomposition([1 2;3 4]); y=d+[1 2;3 4];",
            "d=decomposition([1 2;3 4]); y=rank(d);",
            "d=decomposition([1 2;3 4],'qr'); y=rcond(d);",
            "y=isIllConditioned([1 2;3 4]);",
            "d=decomposition('abc');",
        ]
        for src in bad:
            with self.assertRaises(EvalError, msg=src):
                mr.run_source(src)

    def test_fall_through_unchanged(self):
        self.assertClose(val("y=[1 2;3 4]\\[5;11];"),
                         [[1], [2]], 1e-10)
        self.assertClose(val("y=mldivide([1 2;3 4],[5;11]);"),
                         [[1], [2]], 1e-10)
        self.assertClose(val("y=mrdivide([5 11],[1 2;3 4]);"),
                         np.linalg.solve(
                             np.array([[1.0, 3], [2, 4]]),
                             [[5], [11]]).T, 1e-10)
        self.assertClose(val("y=rank([1 2;2 4]);"), [[1]])
        self.assertClose(val("s.x=3; t=s'; y=t.x;"), [[3]])
        # tf-struct algebra (ext_compat333 hook chain) intact
        val("s=tf(1,[1 1]); t=s+s; y=1;")
        # gmdistribution dispatch (step 1197) intact
        self.assertGreater(
            float(val("gm=gmdistribution([0;9],cat(3,1,1),"
                      "[0.5 0.5]); y=pdf(gm,0);").ravel()[0]), 0)


if __name__ == "__main__":
    unittest.main()
