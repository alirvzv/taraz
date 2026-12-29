"""rref -- reduced row echelon form (issue #10).

rref was undefined in Taraz while its linear-algebra siblings
(lu/qr/chol/rank/pinv) existed, so a documented MATLAB script
that reduces a matrix failed at the first call.  Semantics
follow the MathWorks rref contract:

- R = rref(A): reduced row echelon form of A, by Gauss-Jordan
  elimination with partial pivoting (the largest-magnitude
  entry in the current column, at or below the current row,
  becomes the pivot).
- [R, p] = rref(A): p is the row vector of pivot column
  indices (1-based); length(p) is the rank estimate.  With no
  pivot (zero or empty A) p is the empty 1x0 row vector.
- R = rref(A, tol) and [R, p] = rref(A, tol): a column whose
  largest candidate pivot has magnitude at most tol is treated
  as zero from the current row down and skipped.  The default
  tolerance is max(size(A)) * eps * norm(A, inf), as in MATLAB.

Rectangular and rank-deficient matrices keep their shape: pivot
rows come first, zero rows last.  Complex and logical inputs
work (logicals widen to double, as elsewhere); a sparse input
returns a sparse R, like lu/qr.  A non-numeric input, an ND
array, or a tol that is not a finite nonnegative scalar is an
error.

Witness: tests/compat/test_compat986.py -- the acceptance cases
rref([1 2; 3 4]) = eye(2) and a rank-deficient textbook matrix
with its pivot indices, plus agreement with an independent
exact rational (fractions.Fraction) Gauss-Jordan reference on
seeded random small integer matrices, rectangular and
rank-deficient ones included.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    multi_out = H["multi_out"]
    SparseArray = H["SparseArray"]

    def err(msg):
        raise EvalError(f"rref: {msg}")

    def rref(it, a):
        if len(a) not in (1, 2):
            err("یک یا دو ورودی می‌خواهد: R = rref(A) یا "
                "[R, p] = rref(A, tol)")
        sparse_in = isinstance(a[0], SparseArray)
        mat = as_array(a[0])
        if isinstance(mat, str):
            err("ماتریس عددی می‌خواهد، نه رشته")
        if mat.ndim > 2:
            err("روی آرایهٔ چندبعدی کار نمی‌کند؛ "
                "برش دوبعدی A(:,:,k) را بده")
        m, n = mat.shape
        if len(a) == 2:
            tol_arr = as_array(a[1])
            if isinstance(tol_arr, str) or tol_arr.size != 1:
                err("tol اسکالر نامنفی می‌خواهد")
            tol_val = tol_arr.ravel()[0]
            if np.iscomplexobj(tol_arr) and tol_val.imag != 0:
                err("tol اسکالر نامنفی می‌خواهد")
            tol = float(tol_val.real)
            if not np.isfinite(tol) or tol < 0:
                err("tol اسکالر نامنفی می‌خواهد")
        elif m == 0 or n == 0:
            tol = 0.0
        else:
            # MATLAB default: max(size(A))*eps*norm(A, inf),
            # with norm(A, inf) the largest absolute row sum.
            norm_inf = float(np.max(np.sum(np.abs(mat), axis=1)))
            tol = max(m, n) * np.finfo(float).eps * norm_inf

        out = np.array(mat, dtype=np.result_type(mat, float),
                       copy=True)
        pivots = []
        i = 0
        j = 0
        while i < m and j < n:
            # Partial pivoting: largest magnitude in this
            # column at or below the current row.
            k = i + int(np.argmax(np.abs(out[i:, j])))
            if abs(out[k, j]) <= tol:
                out[i:, j] = 0
                j += 1
                continue
            pivots.append(j)
            if k != i:
                out[[i, k], j:] = out[[k, i], j:]
            out[i, j:] = out[i, j:] / out[i, j]
            out[i, j] = 1
            for r in range(m):
                if r != i and out[r, j] != 0:
                    out[r, j:] -= out[r, j] * out[i, j:]
                    out[r, j] = 0
            i += 1
            j += 1

        p = np.array([[float(c + 1) for c in pivots]],
                     dtype=float).reshape(1, len(pivots))
        result = SparseArray(out) if sparse_in else out
        return multi_out(it, [result, p])

    return {
        "rref": (rref,
                 "R = rref(A)  یا  [R, p] = rref(A)  یا  "
                 "rref(A, tol)\n"
                 "فرم پلکانی سطری کاهش‌یافتهٔ A را با حذف "
                 "گاوس-جردن و محورگیری جزئی می‌دهد؛ p شاخص "
                 "ستون‌های محوری است و طولش برآورد رتبه. "
                 "tol پیش‌فرض max(size(A))*eps*norm(A,inf) "
                 "است و ستونی که بزرگ‌ترین محور نامزدش از "
                 "tol بزرگ‌تر نباشد صفر شمرده می‌شود.\n"
                 "مثال: [R, p] = rref([1 2; 3 4])",
                 (-1, 2), "جبر خطی"),
    }
