"""Plan-2 step 119: ldl, condest, normest, cdf2rdf, ordqz and
spaugment -- the documented factorisation/estimate family that
was missing beside chol/lu/qr/schur/qz/rsf2csf, so the documented
indefinite-factorisation, condition-estimate, real-Schur,
generalized-Schur-reordering and augmented least-squares
workflows died at the first call.

Semantics follow the MathWorks contracts:
- ldl: [L, D, P] with P'*A*P = L*D*L', L unit lower triangular,
  D block diagonal with 1x1 and 2x2 blocks (own symmetric-
  pivoting factorisation; scipy's packed ldl output does
  not unpack cleanly); [L, D, p] = ldl(A, 'vector') gives
  A(p, p) = L*D*L'; a sparse input keeps L, D, P sparse and the
  optional thresh in [0, 0.5] is accepted and validated (the
  factorisation itself is exact); a fourth output is the
  scaling matrix S = I.
- condest: Hager-Higham 1-norm condition estimate (a lower
  bound for cond(A, 1)); [c, v] also returns the approximate
  null vector with ||v||_1 = 1 and ||A*v||_1 ~ ||A||_1 / c.
  An exactly singular A gives c = Inf and v from the smallest
  singular vector.
- normest: power iteration on A'*A for the 2-norm estimate,
  [nrm, count] = normest(A, tol), tol default 1e-6.
- cdf2rdf: complex Schur form (U, T) of a real matrix to the
  real block form; conjugate pairs become 2x2 real blocks via an
  orthonormal basis of span{u, conj(u)}, singles are phase
  rotated to real, order preserved.
- ordqz: reorder a generalized Schur form so selected
  eigenvalues come first; select is a logical vector or one of
  'lhp', 'rhp', 'udi', 'udo'.  Implemented by reconstructing
  (A, B) and calling scipy's ordqz with the matching criterion,
  so Q*A*Z = AA and Q*B*Z = BB hold exactly as in qz.
- spaugment: [S, rhs] = spaugment(A, b, c) with
  S = [c*I, A; A', 0] sparse and rhs = [b; 0]; solving the
  augmented system gives [r; x] of the least-squares problem.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    SparseArray = H.get("SparseArray")

    def dense(name, v):
        arr = H["as_array"](v)  # SparseArray densifies here
        if isinstance(arr, str) or not isinstance(arr, np.ndarray) \
                or arr.ndim != 2:
            raise EvalError(f"{name}: ماتریس عددی دوبعدی می‌خواهد")
        if arr.dtype == bool:
            arr = arr.astype(float)
        return arr

    def square(name, v, what="A"):
        arr = dense(name, v)
        if arr.shape[0] != arr.shape[1] or arr.shape[0] == 0:
            raise EvalError(
                f"{name}: {what} باید مربعی و ناتهی باشد "
                f"(داده‌شده {arr.shape[0]}x{arr.shape[1]})")
        if not np.all(np.isfinite(arr)):
            raise EvalError(f"{name}: {what} مقدار NaN یا Inf دارد")
        return arr

    def is_sparse(v):
        return type(v).__name__ == "SparseArray"

    def wrap_sparse(mat):
        from scipy import sparse as _sp
        return SparseArray(_sp.csc_matrix(mat))


    def _ldl_factor(sym):
        """LDL with symmetric pivoting on the largest trailing
        entry (own Bunch-Kaufman style factorisation: scipy's
        packed ldl output interleaves the pivots taken during
        elimination and does not unpack to a clean L, D, P
        triple).  Returns L, D, perm with
        sym[perm][:, perm] == L @ D @ L' (up to rounding)."""
        n = sym.shape[0]
        dtype = sym.dtype
        W = sym.copy()
        L = np.eye(n, dtype=dtype)
        D = np.zeros((n, n), dtype=dtype)
        perm = list(range(n))

        def swap(i, j, k):
            if i == j:
                return
            perm[i], perm[j] = perm[j], perm[i]
            W[[i, j], :] = W[[j, i], :]
            W[:, [i, j]] = W[:, [j, i]]
            if k > 0:
                L[[i, j], :k] = L[[j, i], :k]

        k = 0
        while k < n:
            sub = W[k:, k:]
            if sub.size == 0 or float(np.max(np.abs(sub))) == 0.0:
                break
            flat = int(np.argmax(np.abs(sub)))
            ii, jj = divmod(flat, sub.shape[1])
            i, j = k + int(ii), k + int(jj)
            if i > j:
                i, j = j, i
            if i != j:
                # candidate 2x2 pivot; fall back to the largest
                # diagonal pivot if that block is singular
                det = W[i, i] * W[j, j] - W[i, j] * W[j, i]
                bscale = float(np.max(np.abs(W[k:, k:])))
                if abs(det) <= 1e-14 * bscale * bscale:
                    i = j = k + int(np.argmax(
                        np.abs(np.diag(W[k:, k:]))))
            if i == j:
                swap(k, i, k)
                d = W[k, k]
                D[k, k] = d
                if k + 1 < n and d != 0:
                    u = W[k + 1:, k] / d
                    L[k + 1:, k] = u
                    W[k + 1:, k + 1:] -= d * np.outer(u, u.conj())
                    W[k + 1:, k] = 0
                    W[k, k + 1:] = 0
                    W[k + 1:, k + 1:] = 0.5 * (
                        W[k + 1:, k + 1:]
                        + W[k + 1:, k + 1:].conj().T)
                k += 1
            else:
                swap(k, i, k)
                swap(k + 1, j, k)
                B = W[k:k + 2, k:k + 2].copy()
                D[k:k + 2, k:k + 2] = B
                if k + 2 < n:
                    below = W[k + 2:, k:k + 2]
                    # multipliers X with X @ B = below
                    X = np.linalg.solve(B.T, below.T).T
                    L[k + 2:, k:k + 2] = X
                    W[k + 2:, k + 2:] -= X @ B @ X.conj().T
                    W[k + 2:, k:k + 2] = 0
                    W[k:k + 2, k + 2:] = 0
                    W[k + 2:, k + 2:] = 0.5 * (
                        W[k + 2:, k + 2:]
                        + W[k + 2:, k + 2:].conj().T)
                k += 2
        return L, D, np.array(perm)

    # ---------------- ldl ----------------
    def ldl_fn(it, a):
        if not 1 <= len(a) <= 3:
            raise EvalError(
                "ldl یک تا سه ورودی می‌خواهد: "
                "[L, D, P] = ldl(A) یا [L, D, p] = ldl(A, 'vector')")
        from scipy import linalg
        sparse_in = is_sparse(a[0])
        A = square("ldl", a[0])
        vector = upper = False
        for extra in a[1:]:
            text = H["text_of"](extra)
            if text is not None:
                word = text.strip().lower()
                if word == "vector":
                    vector = True
                elif word == "upper":
                    upper = True
                else:
                    raise EvalError(
                        "ldl: گزینهٔ رشته‌ای فقط 'vector' یا "
                        "'upper' است")
            else:
                thresh = float(H["scalar"](extra))
                if not 0.0 <= thresh <= 0.5:
                    raise EvalError(
                        "ldl: thresh باید میان 0 و 0.5 باشد")
        # MATLAB assumes Hermitian A; tolerate rounding-level
        # asymmetry, refuse a genuinely nonsymmetric matrix
        scale = max(1.0, float(np.max(np.abs(A))))
        if float(np.max(np.abs(A - A.conj().T))) > 1e-8 * scale:
            raise EvalError(
                "ldl: A باید متقارن (هرمیتی) باشد")
        sym = 0.5 * (A + A.conj().T)
        L, d, perm = _ldl_factor(sym)
        if upper:
            L = L.conj().T
        n = A.shape[0]
        # scipy: A[perm, perm] = L D L'; MATLAB: P'*A*P = L*D*L'
        # with P = I(:, p), p = perm + 1
        if vector:
            p_out = np.array([perm + 1], dtype=float)
        else:
            p_out = np.eye(n)[:, perm]
            if sparse_in:
                p_out = wrap_sparse(p_out)
        if sparse_in:
            L, d = wrap_sparse(L), wrap_sparse(d)
        s_out = wrap_sparse(np.eye(n)) if sparse_in else np.eye(n)
        return H["multi_out"](it, [L, d, p_out, s_out])

    # ---------------- condest ----------------
    def condest_fn(it, a):
        if not 1 <= len(a) <= 2:
            raise EvalError(
                "condest یک یا دو ورودی می‌خواهد: "
                "[c, v] = condest(A) یا condest(A, t)")
        maxiter = 10
        if len(a) == 2:
            # documented iteration cap t; it caps the
            # Hager-Higham iterations (converged estimates
            # are unchanged)
            t = float(H["scalar"](a[1]))
            if not t >= 1 or t != int(t):
                raise EvalError("condest: t شمار تکرار مثبت است")
            maxiter = int(t)
        A = square("condest", a[0])
        n = A.shape[0]
        norm_a = float(np.max(np.sum(np.abs(A), axis=0)))
        # Hager-Higham estimate of ||A^{-1}||_1 through solves
        from scipy import linalg

        def solve(b, trans=False):
            mat = A.conj().T if trans else A
            return linalg.solve(mat, b, assume_a="gen")

        x = np.ones(n, dtype=A.dtype) / n
        est = 0.0
        y = None
        seen = set()
        for _ in range(maxiter):
            try:
                y = solve(x)
            except Exception:
                y = None
                break
            if not np.all(np.isfinite(y)):
                y = None
                break
            est = float(np.sum(np.abs(y)))
            xi = np.sign(y)
            xi[xi == 0] = 1
            try:
                z = solve(xi, trans=True)
            except Exception:
                break
            if float(np.max(np.abs(z))) <= float(
                    np.real(np.vdot(z, x))) * (1 + 1e-12):
                break
            j = int(np.argmax(np.abs(z)))
            if j in seen:
                break
            seen.add(j)
            x = np.zeros(n, dtype=A.dtype)
            x[j] = 1.0
        if y is None or est == 0.0 or not np.isfinite(est):
            # exactly singular (or numerically so): c = Inf and v
            # the smallest right singular vector, ||v||_1 = 1
            _, _, vt = np.linalg.svd(A)
            v = vt.conj().T[:, -1]
            nv = float(np.sum(np.abs(v)))
            v = (v / nv).reshape(-1, 1) if nv else v.reshape(-1, 1)
            return H["multi_out"](
                it, [np.array([[np.inf]]), v])
        c = norm_a * est
        v = (y / est).reshape(-1, 1)
        return H["multi_out"](it, [np.array([[c]]), v])

    # ---------------- normest ----------------
    def normest_fn(it, a):
        if not 1 <= len(a) <= 2:
            raise EvalError(
                "normest یک یا دو ورودی می‌خواهد: "
                "[nrm, count] = normest(A, tol)")
        A = dense("normest", a[0])
        if not np.all(np.isfinite(A)):
            raise EvalError("normest: A مقدار NaN یا Inf دارد")
        tol = 1e-6
        if len(a) == 2:
            tol = float(H["scalar"](a[1]))
            if tol <= 0:
                raise EvalError("normest: tol باید مثبت باشد")
        if A.size == 0 or not np.any(A):
            return H["multi_out"](
                it, [np.array([[0.0]]), np.array([[0.0]])])
        n = A.shape[1]
        x = np.ones(n, dtype=A.dtype) / np.sqrt(n)
        if not np.any(A @ x):
            x = np.zeros(n, dtype=A.dtype)
            x[int(np.argmax(np.sum(np.abs(A), axis=0)))] = 1.0
        nrm = 0.0
        count = 0
        for count in range(1, 10001):
            y = A @ x
            new = float(np.linalg.norm(y))
            z = A.conj().T @ y
            nz = float(np.linalg.norm(z))
            if nz == 0:
                nrm = new
                break
            x = z / nz
            if abs(new - nrm) <= tol * new:
                nrm = new
                break
            nrm = new
        return H["multi_out"](
            it, [np.array([[nrm]]), np.array([[float(count)]])])

    # ---------------- cdf2rdf ----------------
    def cdf2rdf_fn(it, a):
        if len(a) != 2:
            raise EvalError(
                "cdf2rdf دو ورودی می‌خواهد: [Ur, Tr] = cdf2rdf(U, T)")
        U = square("cdf2rdf", a[0], "U").astype(complex)
        T = square("cdf2rdf", a[1], "T").astype(complex)
        if U.shape != T.shape:
            raise EvalError("cdf2rdf: U و T باید هم‌اندازه باشند")
        n = U.shape[0]
        amat = U @ T @ U.conj().T
        scale = max(1.0, float(np.max(np.abs(amat))))
        if float(np.max(np.abs(amat.imag))) > 1e-8 * scale:
            raise EvalError(
                "cdf2rdf: حاصل U*T*U' حقیقی نیست؛ cdf2rdf برای "
                "شور مختلط ماتریس حقیقی است")
        amat = amat.real
        cols = []
        i = 0
        while i < n:
            lam = T[i, i]
            if abs(lam.imag) > 1e-10 * max(1.0, abs(lam)):
                if i + 1 >= n or abs(T[i + 1, i + 1]
                                     - np.conj(lam)) > 1e-8 * scale:
                    raise EvalError(
                        "cdf2rdf: مقدارهای ویژهٔ مزدوج باید "
                        "جفت‌جفت و کنار هم روی قطر T باشند")
                u = U[:, i]
                basis = np.column_stack([u.real, u.imag])
                q, _ = np.linalg.qr(basis)
                if q.shape[1] < 2:
                    raise EvalError(
                        "cdf2rdf: ستون شور جفت مزدوج تباهیده است")
                cols.append(q[:, 0])
                cols.append(q[:, 1])
                i += 2
            else:
                u = U[:, i]
                k = int(np.argmax(np.abs(u)))
                if abs(u[k]) > 0:
                    u = u * np.conj(u[k] / abs(u[k]))
                cols.append(u.real)
                i += 1
        ur = np.column_stack(cols)
        tr = ur.T @ amat @ ur
        return H["multi_out"](it, [ur, tr])

    # ---------------- ordqz ----------------
    def ordqz_fn(it, a):
        if len(a) not in (3, 5):
            raise EvalError(
                "ordqz سه یا پنج ورودی می‌خواهد: "
                "[AAs, BBs] = ordqz(AA, BB, select) یا "
                "[AAs, BBs, Qs, Zs] = ordqz(AA, BB, Q, Z, select)")
        from scipy import linalg
        AA = square("ordqz", a[0], "AA")
        BB = square("ordqz", a[1], "BB")
        if AA.shape != BB.shape:
            raise EvalError("ordqz: AA و BB باید هم‌اندازه باشند")
        n = AA.shape[0]
        if len(a) == 5:
            Q = square("ordqz", a[2], "Q")
            Z = square("ordqz", a[3], "Z")
            select = a[4]
            # MATLAB qz convention: Q*A*Z = AA, Q*B*Z = BB
            amat = Q.conj().T @ AA @ Z.conj().T
            bmat = Q.conj().T @ BB @ Z.conj().T
        else:
            select = a[2]
            amat, bmat = AA, BB
        text = H["text_of"](select)
        # scipy's ordqz sort callable receives (alpha, beta) as
        # arrays, so every criterion here is vectorised
        criteria = {
            "lhp": lambda al, be: np.real(
                np.asarray(al) / np.asarray(be)) < 0,
            "rhp": lambda al, be: np.real(
                np.asarray(al) / np.asarray(be)) > 0,
            "udi": lambda al, be: np.abs(al) < np.abs(be),
            "udo": lambda al, be: np.abs(al) > np.abs(be),
        }
        if text is not None:
            key = text.strip().lower()
            if key not in criteria:
                raise EvalError(
                    "ordqz: select بردار منطقی یا یکی از 'lhp' و "
                    "'rhp' و 'udi' و 'udo' است")
            sort = criteria[key]
        else:
            sel = dense("ordqz", select).ravel()
            if sel.size != n:
                raise EvalError(
                    f"ordqz: select باید {n} عضو داشته باشد")
            sel = sel != 0
            # generalized eigenvalues of the given form, 2x2 blocks
            # contributing their conjugate pair
            lam = np.empty(n, dtype=complex)
            i = 0
            while i < n:
                if i + 1 < n and abs(AA[i + 1, i]) > 0:
                    ba = AA[i:i + 2, i:i + 2].astype(complex)
                    bb = BB[i:i + 2, i:i + 2].astype(complex)
                    c2 = np.linalg.det(bb)
                    c0 = np.linalg.det(ba)
                    c1 = -(ba[0, 0] * bb[1, 1] + ba[1, 1] * bb[0, 0]
                           - ba[0, 1] * bb[1, 0]
                           - ba[1, 0] * bb[0, 1])
                    disc = np.sqrt(c1 * c1 - 4 * c2 * c0)
                    lam[i] = (-c1 + disc) / (2 * c2) if c2 else np.inf
                    lam[i + 1] = (-c1 - disc) / (2 * c2) \
                        if c2 else np.inf
                    i += 2
                else:
                    lam[i] = AA[i, i] / BB[i, i] if BB[i, i] else np.inf
                    i += 1
            chosen = lam[sel]

            def sort(al, be):
                al = np.asarray(al, dtype=complex)
                be = np.asarray(be, dtype=complex)
                with np.errstate(divide="ignore", invalid="ignore"):
                    val = np.where(be != 0, al / np.where(
                        be != 0, be, 1), np.inf)
                if chosen.size == 0:
                    return np.zeros(val.shape, dtype=bool)
                dist = np.abs(val[..., None] - chosen) \
                    / (1.0 + np.abs(val[..., None]))
                return np.min(dist, axis=-1) < 1e-8
        want_complex = np.iscomplexobj(amat) or np.iscomplexobj(bmat)
        try:
            aas, bbs, _al, _be, qs, zs = linalg.ordqz(
                amat, bmat, sort=sort,
                output="complex" if want_complex else "real")
        except Exception as exc:
            raise EvalError(f"ordqz: مرتب‌سازی همگرا نشد ({exc})") \
                from None
        # scipy: A = qs AA zs'; MATLAB: Q A Z = AA, so Q = qs'
        return H["multi_out"](it, [aas, bbs, qs.conj().T, zs])

    # ---------------- spaugment ----------------
    def spaugment_fn(it, a):
        if not 2 <= len(a) <= 3:
            raise EvalError(
                "spaugment دو یا سه ورودی می‌خواهد: "
                "[S, rhs] = spaugment(A, b, c)")
        A = dense("spaugment", a[0])
        b = dense("spaugment", a[1])
        if b.shape[0] != A.shape[0]:
            raise EvalError(
                f"spaugment: b باید {A.shape[0]} سطر داشته باشد")
        c = 1.0
        if len(a) == 3:
            c = float(H["scalar"](a[2]))
        m, n = A.shape
        from scipy import sparse as _sp
        S = _sp.bmat([[c * _sp.eye(m, format="csc"),
                       _sp.csc_matrix(A)],
                      [_sp.csc_matrix(A.conj().T), None]],
                     format="csc")
        rhs = np.vstack([b, np.zeros((n, b.shape[1]),
                                      dtype=b.dtype)])
        return H["multi_out"](it, [wrap_sparse(S), rhs])

    cat = "جبر خطی"
    return {
        "ldl": (ldl_fn,
                "[L, D, P] = ldl(A)  یا  [L, D, p] = ldl(A, 'vector')  یا  "
                "[U, D, P] = ldl(A, 'upper')\n"
                "تجزیهٔ LDL ماتریس متقارن (هرمیتی)، حتی نامعین که chol "
                "بر آن می‌شکند: P'*A*P = L*D*L' با L مثلثی پایینِ قطر "
                "یک و D بلوک‌قطری با بلوک‌های 1×1 و 2×2؛ صورت 'vector' "
                "A(p,p) = L*D*L' می‌دهد؛ صورت 'upper' عامل بالایی U = L' "
                "است. ورودی sparse خروجی sparse "
                "می‌دهد و thresh میان 0 و 0.5 پذیرفته می‌شود؛ خروجی "
                "چهارم ماتریس مقیاس S = I است.\n"
                "مثال: [L, D, P] = ldl([0 1; 1 0]);",
                (-1, 4), cat),
        "condest": (condest_fn,
                    "c = condest(A)  یا  [c, v] = condest(A)  یا  "
                    "c = condest(A, t)\n"
                    "برآورد عدد وضعیت 1-نرم با روش Hager-Higham (کران "
                    "پایین cond(A,1))، بی‌ساختن وارون؛ v بردار پوچ "
                    "تقریبی با ||v||_1 = 1 و ||A*v||_1 نزدیک "
                    "||A||_1/c است. A تکین c = Inf می‌دهد.\n"
                    "مثال: c = condest(hilb(6));",
                    (1, 2), cat),
        "normest": (normest_fn,
                    "nrm = normest(A)  یا  [nrm, count] = normest(A, tol)\n"
                    "برآورد نرم 2 ماتریس با تکرار توانی روی A'*A؛ tol "
                    "پیش‌فرض 1e-6 و count شمار تکرارهاست.\n"
                    "مثال: nrm = normest([1 2; 3 4]);",
                    (-1, 2), cat),
        "cdf2rdf": (cdf2rdf_fn,
                    "[Ur, Tr] = cdf2rdf(U, T)\n"
                    "شور مختلط ماتریس حقیقی را به فرم بلوکی حقیقی "
                    "می‌برد: جفت‌های مزدوج روی قطر T بلوک 2×2 حقیقی "
                    "می‌شوند، Ur متعامد حقیقی و Ur*Tr*Ur' همان ماتریس "
                    "نخست است و ترتیب مقدارهای ویژه می‌ماند. وارون "
                    "rsf2csf است.\n"
                    "مثال: [U, T] = schur([0 -1; 1 0], 'complex'); "
                    "[Ur, Tr] = cdf2rdf(U, T);",
                    (2, 2), cat),
        "ordqz": (ordqz_fn,
                  "[AAs, BBs] = ordqz(AA, BB, select)  یا  "
                  "[AAs, BBs, Qs, Zs] = ordqz(AA, BB, Q, Z, select)\n"
                  "شور تعمیم‌یافته را چنان بازمی‌چیند که مقدارهای "
                  "ویژهٔ تعمیم‌یافتهٔ برگزیده نخست آیند؛ select بردار "
                  "منطقی یا 'lhp' (نیم‌صفحهٔ چپ) یا 'rhp' یا 'udi' "
                  "(درون دایرهٔ یکه) یا 'udo' است و Qs*A*Zs = AAs و "
                  "Qs*B*Zs = BBs می‌ماند.\n"
                  "مثال: [AA, BB, Q, Z] = qz(diag([-2 3]), eye(2)); "
                  "[AAs, BBs, Qs, Zs] = ordqz(AA, BB, Q, Z, 'lhp');",
                  (-1, 4), cat),
        "spaugment": (spaugment_fn,
                      "[S, rhs] = spaugment(A, b)  یا  "
                      "[S, rhs] = spaugment(A, b, c)\n"
                      "دستگاه افزودهٔ کمینه‌مربعات: S = [c*I, A; A', 0] "
                      "sparse و rhs = [b; 0]؛ حل S*sol = rhs بردار "
                      "[r; x] را می‌دهد که x جواب کمینه‌مربعات و "
                      "r = b - A*x است (گردش‌کار lsqr). c پیش‌فرض 1 "
                      "است.\n"
                      "مثال: [S, rhs] = spaugment([1 1; 1 2; 1 3], "
                      "[1; 2; 2]);",
                      (-1, 2), cat),
    }
