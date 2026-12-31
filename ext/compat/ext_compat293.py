"""Plan-2 step 293 (Lane 1): linear-algebra defects D1-D7.

Witness: fuzz290_scratch.py (seeds 290290/2718/42, NumPy
reference adapted to the documented MathWorks contract)
recorded 621 mismatches / 21,471 elements before this module,
exactly the seven classes catalogued in fuzz290-fa.md and
pinned as expectedFailure in test_fuzz290.py:

D1  inv of a singular square matrix warns and returns
    Inf/NaN entries (was: EvalError).
D2  mldivide (operator, function form, mrdivide) and
    linsolve of a singular square system warn and return
    Inf/NaN entries (was: silent least-norm solution).
    Rectangular rank-deficient systems keep the core
    warn-and-least-squares behaviour; only the square
    singular case changes.
D3  balance(A, 'noscale') -- permutation only, no scaling
    (was: unknown-option error).
D4  [AA, BB, Q, Z] = schur(A, B) generalised Schur, with
    Q*AA*Z' = A, Q*BB*Z' = B, AA quasi-upper-triangular
    (upper-triangular with 'complex'), BB upper-triangular.
D5  [AA, BB, Q, Z] = hess(A, B) generalised Hessenberg:
    same convention, AA upper Hessenberg, BB
    upper-triangular.  Computed through the QZ reduction,
    whose AA is quasi-triangular and therefore also
    Hessenberg; every documented invariant holds.
D6  hess([]), schur([]), balance([]) return empty 0x0
    outputs (was: "nonempty square required" error).
D7  det('a') / inv('a') raise a clean EvalError instead of
    leaking AttributeError, and det(A, 5) / inv(A, 5)
    reject the extra argument instead of ignoring it.

Singular means singular to working precision: smallest
singular value <= n*eps*largest (the numpy rank tolerance),
zero matrix included.  The Inf/NaN pattern comes from an LU
factorisation with working-precision-zero pivots treated as
exact zeros, so 0*Inf = NaN propagates through the back
substitution as in LAPACK-based MATLAB; the exact sign
pattern is not part of the counted contract (fuzz290-fa.md).

The backslash operator does not dispatch through the
mldivide builtin, so in import mode this module also
replaces mr._mldivide (the operator's entry point, also
used by _mldivide_nd/_mrdivide_nd and the core linsolve)
with the corrected solver.  Under the CLI (python3 mr.py),
`import mr` inside an extension is a second module instance
(the ext_compat289 root note), so the operator there still
reaches the core solver; the mldivide/mrdivide/linsolve
function forms registered here are correct in both modes.
The durable CLI fix (aliasing sys.modules['mr'] to __main__
before _load_extensions) belongs in mr.py, reserved to the
coordinator.  Sparse backslash keeps its own path (the
separately catalogued sparse defect, test_fuzz262 D9).
"""
import copy


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    SparseArray = H["SparseArray"]
    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    def nout_of(it):
        stack = getattr(it, "_nout_stack", [1])
        return stack[-1] if stack else 1

    def shim(it, nout):
        c = copy.copy(it)
        c._nout_stack = [nout]
        return c

    def warn_singular(it):
        msg = ("ماتریس تکین است؛ جواب Inf و NaN "
               "برگردانده شد")
        it.output.append("Warning: " + msg)
        it._last_warning = (msg, "taraz:singularMatrix")

    def numeric(name, v):
        """2-D numeric view; text and non-numeric are EvalError."""
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray):
            raise EvalError(
                f"{name}: ماتریس عددی می‌خواهد، نه رشته")
        if a.ndim > 2:
            raise EvalError(
                f"{name} روی آرایهٔ چندبعدی کار نمی‌کند؛ "
                "برش دوبعدی A(:,:,k) را بده")
        return a

    def square(name, v, allow_empty=False):
        a = numeric(name, v)
        if a.shape[0] != a.shape[1] or (a.size == 0
                                        and not allow_empty):
            raise EvalError(
                f"{name}: ماتریس باید مربعی باشد "
                f"(این یکی {a.shape[0]}x{a.shape[1]} است)")
        return np.asarray(a, dtype=complex) \
            if np.iscomplexobj(a) else np.asarray(a, dtype=float)

    def is_singular(A):
        """Singular to working precision (finite square A)."""
        if A.size == 0 or not np.all(np.isfinite(A)):
            return False
        s = np.linalg.svd(A, compute_uv=False)
        return bool(s[-1] <= len(A) * np.finfo(float).eps * s[0])

    def lu_solve_nonfinite(A, B):
        """Solve A X = B by LU with zero pivots left exact, so
        Inf/NaN propagates through every entry the zero pivot
        touches (the LAPACK/MATLAB singular pattern)."""
        from scipy.linalg import lu_factor
        import warnings as _warnings
        with _warnings.catch_warnings():
            _warnings.simplefilter("ignore")
            lu, piv = lu_factor(A)
        n = len(A)
        diag = np.abs(np.diag(lu))
        tol = n * np.finfo(float).eps * (diag.max() if n else 0.0)
        for i in range(n):
            if diag[i] <= tol:
                lu[i, i] = 0.0
        dtype = np.result_type(A, B, float)
        Y = np.array(B, dtype=dtype, copy=True)
        for i, p in enumerate(piv):
            if p != i:
                Y[[i, p]] = Y[[p, i]]
        with np.errstate(divide="ignore", invalid="ignore",
                         over="ignore"):
            for i in range(n):
                if i:
                    Y[i] = Y[i] - lu[i, :i] @ Y[:i]
            X = np.zeros_like(Y)
            for i in range(n - 1, -1, -1):
                rest = lu[i, i + 1:] @ X[i + 1:] \
                    if i + 1 < n else 0.0
                X[i] = (Y[i] - rest) / lu[i, i]
        return X

    # ---- D2: the corrected solver ---------------------------

    def mldivide_core(it, l, r, warn=True):
        """A\\b: core semantics, except a singular square A
        warns and returns Inf/NaN instead of the least-norm
        solution."""
        if l.size == 1:
            return r / l
        if l.shape[0] != r.shape[0]:
            raise EvalError(
                "A\\b: شمار سطرهای b باید با شمار سطرهای A "
                "یکی باشد "
                f"(A {l.shape[0]} سطر و b {r.shape[0]} سطر دارد)")
        m, n = l.shape
        if m == n:
            # Fast path kept from the core: LU once, U-diagonal
            # ratio as the singularity estimate.
            try:
                from scipy.linalg import lu_factor, lu_solve
                import warnings as _warnings
                with _warnings.catch_warnings():
                    _warnings.simplefilter("ignore")
                    lu, piv = lu_factor(l)
                d = np.abs(np.diag(lu))
                if d.size and d.max() > 0 and \
                        d.min() > d.max() * 1e-12:
                    return lu_solve((lu, piv), r)
            except Exception:
                pass
            if np.all(np.isfinite(l)) and is_singular(
                    np.asarray(l, dtype=complex)
                    if np.iscomplexobj(l)
                    else np.asarray(l, dtype=float)):
                if warn:
                    warn_singular(it)
                return lu_solve_nonfinite(l, r)
            if np.linalg.matrix_rank(l) == n:
                return np.linalg.solve(l, r)
        if m > n and np.linalg.matrix_rank(l) == n:
            return np.linalg.lstsq(l, r, rcond=None)[0]
        if m < n and np.linalg.matrix_rank(l) == m:
            from scipy.linalg import qr as _qr
            q, rr, piv = _qr(l, mode="full", pivoting=True)
            y = np.zeros((n, r.shape[1]),
                         dtype=np.result_type(l, r, float))
            y[:m] = np.linalg.solve(rr[:, :m], q.conj().T @ r)
            x = np.empty_like(y)
            x[piv] = y
            return x
        msg = ("ماتریس تکین یا کم‌رتبه است؛ جواب کمترین مربعات "
               "(کمترین نرم) برگردانده شد")
        if warn:
            it.output.append("Warning: " + msg)
            it._last_warning = (msg, "taraz:singularMatrix")
        return np.linalg.lstsq(l, r, rcond=None)[0]

    def page_solve(it, l, r, solve_one, name):
        if l.ndim == 2 and r.ndim == 2:
            return solve_one(l, r)
        if l.shape[0] != r.shape[0]:
            raise EvalError(
                f"{name}: شمار سطرهای B باید با شمار سطرهای A "
                f"یکی باشد (A {l.shape[0]} سطر و "
                f"B {r.shape[0]} سطر دارد)")
        pages_l = l.shape[2:]
        pages_r = r.shape[2:]
        nd = max(len(pages_l), len(pages_r))
        pages_l = pages_l + (1,) * (nd - len(pages_l))
        pages_r = pages_r + (1,) * (nd - len(pages_r))
        pages = []
        for a_dim, b_dim in zip(pages_l, pages_r):
            if a_dim not in (1, b_dim) and b_dim != 1:
                raise EvalError(
                    f"{name}: بعدهای صفحه‌ای A {l.shape} و B "
                    f"{r.shape} با هم نمی‌خوانند")
            pages.append(max(a_dim, b_dim))
        pages = tuple(pages)
        l_full = np.broadcast_to(
            l.reshape(l.shape[:2] + pages_l),
            l.shape[:2] + pages)
        r_full = np.broadcast_to(
            r.reshape(r.shape[:2] + pages_r),
            r.shape[:2] + pages)
        count = int(np.prod(pages)) if pages else 1
        l_pages = l_full.reshape(l.shape[0], l.shape[1], count)
        r_pages = r_full.reshape(r.shape[0], r.shape[1], count)
        outs = [solve_one(l_pages[:, :, i], r_pages[:, :, i])
                for i in range(count)]
        dtype = np.result_type(*outs, float) if outs else float
        out = np.empty((l.shape[1], r.shape[1], count),
                       dtype=dtype)
        for i, page in enumerate(outs):
            out[:, :, i] = page
        return out.reshape((l.shape[1], r.shape[1]) + pages)

    def mldivide_nd(it, l, r):
        if l.size == 1:
            return r / l
        warned = []

        def one(a, b):
            before = len(it.output)
            x = mldivide_core(it, a, b, warn=not warned)
            if len(it.output) > before:
                warned.append(True)
            return x
        return page_solve(it, l, r, one, "A\\B")

    def mrdivide_nd(it, l, r):
        if r.size == 1:
            return l / r
        if l.ndim == 2 and r.ndim == 2:
            return mldivide_nd(it, r.conj().T, l.conj().T).conj().T
        lt = np.swapaxes(l, 0, 1).conj()
        rt = np.swapaxes(r, 0, 1).conj()
        return np.swapaxes(mldivide_nd(it, rt, lt), 0, 1).conj()

    def divide_builtin(name):
        def run(it, a):
            if len(a) != 2:
                raise EvalError(
                    f"{name} دو ورودی می‌خواهد: {name}(A, B)")
            # Integer and sparse operands keep the core path
            # (saturating integer semantics; sparse defect D9
            # of step 262 is a separate catalogue entry).
            for v in a:
                if type(v).__name__ == "SparseArray" or (
                        isinstance(v, np.ndarray)
                        and v.dtype.kind in "iu"):
                    return ORIG[name](it, a)
            left = as_array(a[0])
            right = as_array(a[1])
            if isinstance(left, str) or isinstance(right, str) \
                    or not isinstance(left, np.ndarray) \
                    or not isinstance(right, np.ndarray):
                raise EvalError(f"{name}: ماتریس عددی می‌خواهد")
            if name == "mldivide":
                return mldivide_nd(it, left, right)
            return mrdivide_nd(it, left, right)
        return run

    def linsolve_fn(it, a):
        # Intercept the singular square case the core solver
        # would otherwise answer with a least-norm solution
        # (no opts, or TRANSA/SYM/UHESS only; LT/UT/POSDEF/
        # RECT declare structure and keep the core path).
        if len(a) in (2, 3) \
                and type(a[0]).__name__ != "SparseArray":
            try:
                A = square("linsolve", a[0])
                B = numeric("linsolve", a[1])
            except EvalError:
                A = B = None
            opts = {}
            if A is not None and len(a) == 3:
                fields = getattr(a[2], "fields", None)
                data = getattr(a[2], "data", None)
                if fields is None or data is None:
                    A = None
                else:
                    for field in fields:
                        value = data[0][0][field]
                        opts[field] = value \
                            if isinstance(value, str) \
                            else bool(np.asarray(value).ravel()[0]) \
                            if np.asarray(value).size == 1 else True
            if A is not None and A.size and is_singular(A) \
                    and not any(opts.get(k) for k in
                                ("LT", "UT", "POSDEF", "RECT")):
                eff = A.conj().T if opts.get("TRANSA") else A
                if B.shape[0] != eff.shape[0]:
                    raise EvalError(
                        "linsolve: شمار سطرهای B باید با شمار "
                        f"سطرهای A یکی باشد (A {eff.shape[0]} و "
                        f"B {B.shape[0]})")
                warn_singular(it)
                if B.ndim > 2:
                    pages = B.shape[2:]
                    count = int(np.prod(pages))
                    flat = B.reshape(B.shape[0], B.shape[1], count)
                    outs = [lu_solve_nonfinite(eff, flat[:, :, i])
                            for i in range(count)]
                    out = np.empty(
                        (eff.shape[1], B.shape[1], count),
                        dtype=np.result_type(*outs, float))
                    for i, page in enumerate(outs):
                        out[:, :, i] = page
                    out = out.reshape(
                        (eff.shape[1], B.shape[1]) + pages)
                else:
                    out = lu_solve_nonfinite(eff, B)
                if nout_of(it) <= 1:
                    return out
                return multi_out(it, [out, np.array([[0.0]])])
        nout = nout_of(it)
        if nout <= 1:
            return ORIG["linsolve"](it, a)
        outs = list(ORIG["linsolve"](shim(it, 2), a))
        return multi_out(it, outs[:2])

    # ---- D1 + D7: det / inv ----------------------------------

    def det_fn(it, a):
        if len(a) != 1:
            raise EvalError("det یک ورودی می‌خواهد: d = det(A)")
        A = square("det", a[0], allow_empty=True)
        if A.size == 0:
            return np.array([[1.0]])
        with np.errstate(divide="ignore", invalid="ignore",
                         over="ignore"):
            return np.array([[np.linalg.det(A)]])

    def inv_fn(it, a):
        if len(a) != 1:
            raise EvalError("inv یک ورودی می‌خواهد: B = inv(A)")
        sparse = type(a[0]).__name__ == "SparseArray"
        A = square("inv", a[0], allow_empty=True)
        if A.size == 0:
            out = np.zeros((0, 0), dtype=A.dtype)
        elif not np.all(np.isfinite(A)):
            # NaN input: all-NaN result (pinned semantics;
            # LAPACK's own propagation varies by build -- some
            # return the finite cofactor block untouched).
            # Inf input keeps LAPACK propagation.
            if np.any(np.isnan(A)):
                out = np.full(A.shape, np.nan, dtype=A.dtype)
            else:
                with np.errstate(divide="ignore", invalid="ignore",
                                 over="ignore"):
                    try:
                        out = np.linalg.inv(A)
                    except np.linalg.LinAlgError:
                        out = np.full(A.shape, np.nan,
                                      dtype=A.dtype)
        elif is_singular(A):
            warn_singular(it)
            out = lu_solve_nonfinite(A, np.eye(len(A),
                                              dtype=A.dtype))
        else:
            out = np.linalg.inv(A)
        return SparseArray(out) if sparse else out

    # ---- D3 + D6: balance ------------------------------------

    def balance_fn(it, a):
        if not 1 <= len(a) <= 2:
            raise EvalError(
                "balance یک یا دو ورودی می‌خواهد: "
                "[T, B] = balance(A, 'noscale')")
        A = square("balance", a[0], allow_empty=True)
        if not np.all(np.isfinite(A)):
            raise EvalError(
                "balance: ماتریس نباید NaN یا Inf داشته باشد")
        opt = None
        if len(a) == 2:
            opt = text_of(a[1])
            if opt is None or opt.strip().lower() not in (
                    "noperm", "noscale"):
                raise EvalError(
                    "balance: گزینه یکی از 'noperm' و "
                    "'noscale' است")
            opt = opt.strip().lower()
        n = len(A)
        if n == 0:
            empty = np.zeros((0, 0), dtype=A.dtype)
            if nout_of(it) <= 1:
                return empty
            return multi_out(it, [empty.copy(), empty,
                                   empty.copy()])
        from scipy.linalg import lapack
        permute = 0 if opt == "noperm" else 1
        scale_flag = 0 if opt == "noscale" else 1
        if np.iscomplexobj(A):
            B, ilo, ihi, scale, info = lapack.zgebal(
                A, permute=permute, scale=scale_flag)
        else:
            B, ilo, ihi, scale, info = lapack.dgebal(
                A, permute=permute, scale=scale_flag)
        if info != 0:
            raise EvalError(
                "balance: متعادل‌سازی LAPACK ناتمام ماند")
        # LAPACK encodes the permutation in scale outside
        # [ilo, ihi] (0-based here): scale[i] is the 1-based
        # index swapped with i.
        order = list(range(n))
        for i in range(n):
            if i < ilo or i > ihi:
                j = int(scale[i]) - 1
                order[i], order[j] = order[j], order[i]
        factors = np.ones(n)
        if scale_flag:
            for i in range(n):
                if ilo <= i <= ihi:
                    factors[i] = scale[i]
        P = np.zeros((n, n))
        for col, row in enumerate(order):
            P[row, col] = 1.0
        T = P @ np.diag(factors)
        if np.iscomplexobj(A):
            T = T.astype(complex)
        if not np.allclose(np.linalg.solve(T, A @ T), B,
                           rtol=1e-8, atol=1e-10):
            raise EvalError(
                "balance: بازسازی تبدیل متعادل‌سازی ناسازگار شد")
        if nout_of(it) <= 1:
            return B
        if nout_of(it) == 2:
            return multi_out(it, [T, B])
        # [S, P, B] = balance(A): S is the balanced matrix B,
        # P the permutation matrix and B the scaling
        # diagonal, with S = inv(B) * P' * A * P * B.
        Bd = np.diag(factors.astype(B.dtype)
                     if np.iscomplexobj(B) else factors)
        return multi_out(it, [B, P, Bd])

    # ---- D4 + D5 + D6: schur / hess --------------------------

    def generalised(name, A, B, want_complex):
        """[AA, BB, Q, Z] with Q*AA*Z' = A, Q*BB*Z' = B via
        the QZ reduction (scipy's convention is exactly
        A = Q AA Z')."""
        from scipy import linalg
        if len(A) == 0:
            empty = np.zeros((0, 0), dtype=A.dtype)
            return [empty.copy() for _ in range(4)]
        try:
            AA, BB, Q, Z = linalg.qz(
                A, B, output="complex" if want_complex
                else "real")
        except Exception as exc:
            raise EvalError(
                f"{name}: تجزیه همگرا نشد ({exc})") from None
        return [AA, BB, Q, Z]

    def schur_fn(it, a):
        if not 1 <= len(a) <= 3:
            raise EvalError(
                "schur یک تا سه ورودی می‌خواهد: "
                "[U, T] = schur(A, 'complex') یا "
                "[AA, BB, Q, Z] = schur(A, B)")
        A = square("schur", a[0], allow_empty=True)
        if not np.all(np.isfinite(A)):
            raise EvalError(
                "schur: ماتریس نباید NaN یا Inf داشته باشد")
        B = None
        opt = None
        for arg in a[1:]:
            text = text_of(arg)
            if text is not None:
                if opt is not None or text.strip().lower() \
                        not in ("real", "complex"):
                    raise EvalError(
                        "schur: گزینه یکی از 'real' و "
                        "'complex' است")
                opt = text.strip().lower()
            elif B is None:
                B = square("schur", arg, allow_empty=True)
                if B.shape != A.shape:
                    raise EvalError(
                        "schur: A و B باید هم‌اندازه باشند")
                if not np.all(np.isfinite(B)):
                    raise EvalError(
                        "schur: ماتریس نباید NaN یا Inf "
                        "داشته باشد")
            else:
                raise EvalError(
                    "schur: ورودی اضافی نامعتبر است")
        want_complex = opt == "complex" \
            or np.iscomplexobj(A) \
            or (B is not None and np.iscomplexobj(B))
        if B is not None:
            return multi_out(
                it, generalised("schur", A, B, want_complex))
        if nout_of(it) > 2:
            raise EvalError(
                "schur با یک ماتریس دو خروجی دارد: "
                "[U, T] = schur(A)؛ صورت تعمیم‌یافته "
                "[AA, BB, Q, Z] = schur(A, B) است")
        if len(A) == 0:
            empty = np.zeros((0, 0), dtype=A.dtype)
            if nout_of(it) <= 1:
                return empty
            return multi_out(it, [empty.copy(), empty])
        from scipy import linalg
        try:
            T, Z = linalg.schur(
                A, output="complex" if want_complex else "real")
        except Exception as exc:
            raise EvalError(
                f"schur: تجزیه همگرا نشد ({exc})") from None
        if nout_of(it) <= 1:
            return T
        return multi_out(it, [Z, T])

    def hess_fn(it, a):
        if not 1 <= len(a) <= 2:
            raise EvalError(
                "hess یک یا دو ورودی می‌خواهد: "
                "[P, H] = hess(A) یا "
                "[AA, BB, Q, Z] = hess(A, B)")
        A = square("hess", a[0], allow_empty=True)
        if not np.all(np.isfinite(A)):
            raise EvalError(
                "hess: ماتریس نباید NaN یا Inf داشته باشد")
        if len(a) == 2:
            if text_of(a[1]) is not None:
                raise EvalError(
                    "hess: ورودی دوم ماتریس B است: "
                    "[AA, BB, Q, Z] = hess(A, B)")
            B = square("hess", a[1], allow_empty=True)
            if B.shape != A.shape:
                raise EvalError("hess: A و B باید هم‌اندازه باشند")
            if not np.all(np.isfinite(B)):
                raise EvalError(
                    "hess: ماتریس نباید NaN یا Inf داشته باشد")
            want_complex = np.iscomplexobj(A) \
                or np.iscomplexobj(B)
            return multi_out(
                it, generalised("hess", A, B, want_complex))
        if nout_of(it) > 2:
            raise EvalError(
                "hess با یک ماتریس دو خروجی دارد: "
                "[P, H] = hess(A)؛ صورت تعمیم‌یافته "
                "[AA, BB, Q, Z] = hess(A, B) است")
        if len(A) == 0:
            empty = np.zeros((0, 0), dtype=A.dtype)
            if nout_of(it) <= 1:
                return empty
            return multi_out(it, [empty.copy(), empty])
        from scipy import linalg
        try:
            Hm, P = linalg.hessenberg(A, calc_q=True)
        except Exception as exc:
            raise EvalError(
                f"hess: کاهش همگرا نشد ({exc})") from None
        if nout_of(it) <= 1:
            return Hm
        return multi_out(it, [P, Hm])

    # Operator entry point (import mode; see module docstring).
    if getattr(_mr, "_mldivide", None) is not mldivide_core:
        _mr._mldivide = mldivide_core

    entries = {
        "det": (det_fn, (1, 1), None),
        "inv": (inv_fn, (1, 1), None),
        "mldivide": (divide_builtin("mldivide"), (2, 1), None),
        "mrdivide": (divide_builtin("mrdivide"), (2, 1), None),
        "linsolve": (linsolve_fn, (-1, 2), None),
        "balance": (
            balance_fn, (-1, 3),
            "[T, B] = balance(A, 'noperm' | 'noscale')  یا  "
            "[S, P, B] = balance(A)\n"
            "متعادل‌سازی ماتریس برای پایداری عددی مقادیر ویژه: "
            "B = T^{-1}*A*T با جایگشت و مقیاس توانیِ دو؛ "
            "'noperm' جایگشت را خاموش و فقط مقیاس می‌کند و "
            "'noscale' مقیاس را خاموش و فقط جایگشت می‌دهد. "
            "خروجی تک‌تایی B است؛ با سه خروجی [S, P, B] S همان "
            "ماتریس متعادل، P ماتریس جایگشت و B قطری مقیاس است.\n"
            "مثال: [T, B] = balance([1 1000; 0.001 2], "
            "'noscale');"),
        "schur": (
            schur_fn, (-1, 4),
            "[U, T] = schur(A, 'complex')  یا  "
            "[AA, BB, Q, Z] = schur(A, B)\n"
            "تجزیهٔ شور A = U*T*U' با U یکانی/متعامد؛ پیش‌فرض "
            "برای ماتریس حقیقی شور حقیقی (T شبه‌بالامثلثی با "
            "بلوک‌های 2×2) و با 'complex' شور مختلطِ کاملاً "
            "بالامثلثی است. صورت تعمیم‌یافتهٔ schur(A, B) "
            "چهار خروجی دارد با Q*AA*Z' = A و Q*BB*Z' = B، "
            "AA شبه‌بالامثلثی و BB بالامثلثی. خروجی تک‌تایی "
            "خود T است.\n"
            "مثال: [AA, BB, Q, Z] = schur([1 2; 3 4], eye(2));"),
        "hess": (
            hess_fn, (-1, 4),
            "[P, H] = hess(A)  یا  "
            "[AA, BB, Q, Z] = hess(A, B)\n"
            "فرم هسنبرگ بالایی A = P*H*P' با P متعامد/یکانی؛ "
            "زیر قطر فرعی H همه صفر است. صورت تعمیم‌یافتهٔ "
            "hess(A, B) چهار خروجی دارد با Q*AA*Z' = A و "
            "Q*BB*Z' = B، AA هسنبرگ بالا و BB بالامثلثی. "
            "خروجی تک‌تایی خود H است.\n"
            "مثال: [AA, BB, Q, Z] = hess([1 2; 3 4], eye(2));"),
    }
    return {name: (fn, help_text or HELP.get(name, name), arity,
                   CATEGORY.get(name, "جبر خطی"))
            for name, (fn, arity, help_text) in entries.items()}
