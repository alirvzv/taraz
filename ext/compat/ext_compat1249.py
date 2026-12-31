# -*- coding: utf-8 -*-
"""گام ۱۲۴۹ — بستن رده‌های جبر خطی فازینگ ۱۲۴۴ (لاین ۱ سازگاری).

شاهد پیش از اصلاح، همان اسکریپت fuzz/fuzz1244.py با بذر
12441244 روی همین ماشین: ۱٬۸۹۸ مورد، ۲۱٬۶۴۹ عنصر، ۱۶۵
ناهمخوانی که ۱۲۶ مورد آن در هفت ردهٔ نقص D01 تا D07 و ۳۹
مورد آن اوراکل‌نامطمئن O01 تا O04 است. mr.py دست نخورد؛ هر
تابع موجود در صورت‌های سالم پیشین به پیاده‌سازی قبلی خود
تفویض می‌شود و فقط نقطهٔ نقص این‌جا اصلاح می‌گردد.

- D01: vecnorm و sylvester افزوده شدند. بخش onenormest
  خطای اوراکل است: داوری گام ۱۱۰۴ با سند MathWorks نشان داد
  onenormest تابع متلب نیست (نام Octave و SciPy است؛ متلب
  normest و condest دارد) و افزوده نشد؛ برآوردگر بلوکی
  Higham–Tisseur فقط درونی برای condest و condx به کار
  می‌رود، با آغاز قطعی تا نتیجه تکرارپذیر بماند.
- D02: خروجی‌های افزودهٔ مستند: [X,residual] و
  [X,alpha,condx] در sqrtm (residual =
  norm(A-X^2,1)/norm(A,1)؛ alpha عامل پایداری مؤلفه‌ای
  || |inv(X)| |X| ||_1 و condx برآورد عدد وضعیت نسبی ۱-نرم
  ریشهٔ ماتریسی از نرم عملگر مشتق فرشه با همان برآوردگر
  بلوکی)، [S,P,B] در balance با B = diag(1./S)*A(P,P)*diag(S)،
  و [R1,info] در cholupdate (info=1 و R1=R وقتی downdate
  معین‌مثبت‌بودن را می‌شکند). داوری funm: سند رسمی کنونی
  MathWorks خروجی دوم و سوم funm را exitflag و ساختار output
  می‌داند، نه alpha و condest صورت‌های کهنه؛ پس همان صورت
  مستند پیاده شد و چهار مورد funm-alpha فازر خطای اوراکل
  است، نه نقص.
- D03: صورت‌های اسپارس [C,R]=qr(S,B) و [C,R,P] با گزینه‌های
  'econ' و 'vector' و 0، صورت پنج‌خروجی [L,U,P,Q,D]=lu(S) با
  P*(D\\S)*Q = L*U و D قطر مقیاس سطری (بیشینهٔ قدرمطلق هر
  سطر) و آرگومان thresh، و [R,p,s]=chol(S,'vector') و
  'lower','vector' و 'matrix'.
- D04: condest(A,t) با برآوردگر بلوکی روی عملگر وارون؛
  t بزرگ‌تر از n پذیرفته و درونی بریده می‌شود.
- D05: funm با Schur–Parlett بلوکی بازنویسی شد: مقدارهای
  ویژهٔ نزدیک (TolBlk) بلوک می‌شوند و بلوک قطری با سری
  تیلور حول میانگین قطر ارزیابی می‌شود، پس جملهٔ مشتق روی
  ماتریس معیوب (ژوردان) حاضر است. مشتق‌ها از قرارداد مستند
  fun(x,k) برای دستگیرهٔ دوآرگومانی، از فرمول دقیق برای
  sin/cos/sinh/cosh/exp/log/sqrt، و برای دستگیرهٔ تک‌آرگومانی
  از انتگرال کوشی روی دایره (FFT) می‌آیند؛ صورت تک‌آرگومانی
  و @tan فراتر از سند متلب است ولی ریاضی‌اش درست است.
  options با میدان‌های Display و TolBlk و TolTay و MaxTerms
  و MaxSqrt و Ord و پارامترهای افزودهٔ p1,p2,... پذیرفته
  می‌شود؛ MaxSqrt فقط اعتبارسنجی می‌شود چون log به logm
  تفویض می‌گردد.
- D06: ldl با Bunch–Kaufman خودمان بازنویسی شد؛ علت نقص
  قرارداد scipy بود (L درست lu[perm,:] است نه مثلث پایین
  lu، و صورت upper آن بازسازی نمی‌شد). صورت‌های 'upper' و
  'lower' و 'vector' و 'matrix' و thresh و خروجی‌های یک تا
  چهارتایی مستندند؛ فقط مثلث نام‌برده خوانده می‌شود.
- D07: بردار وزن lscov(A,b,w) اکنون کمینهٔ r'*diag(w)*r را
  می‌دهد (وزن نامنفی، صفر یعنی سطر نادیده) و stdx و mse و S
  با V=diag(1./w) سازگارند؛ صورت کوواریانس ماتریسی تفویض
  می‌شود.

وابستگی تازه‌ای نیست؛ فقط numpy و scipy.
"""
import math

import mr as _mr


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    SparseArray = H["SparseArray"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def requested(it):
        stack = getattr(it, "_nout_stack", None)
        return stack[-1] if stack else 1

    # Gholam (PR #50 merge): ORIG now honours the requested
    # output count itself (mr.py grew multi-output sqrtm /
    # cholupdate), so delegating for the single-output value
    # must seat nout=1 or ORIG returns a MultiOut and this
    # layer wraps it a second time.
    def orig_single(name, it, a):
        stack = getattr(it, "_nout_stack", None)
        if not stack:
            return ORIG[name](it, list(a))
        top = stack[-1]
        stack[-1] = 1
        try:
            return ORIG[name](it, list(a))
        finally:
            stack[-1] = top

    def is_sparse(v):
        return isinstance(v, SparseArray)

    def dense(name, v, square=False):
        if text_of(v) is not None:
            err(name, "ماتریس عددی می‌خواهد، نه رشته")
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.ndim > 2:
            err(name, "ماتریس عددی دوبعدی می‌خواهد")
        if a.dtype == bool:
            a = a.astype(float)
        if a.dtype.kind not in "fiuc":
            err(name, "ماتریس عددی می‌خواهد")
        if square and a.shape[0] != a.shape[1]:
            err(name, f"ماتریس باید مربعی باشد "
                      f"(این یکی {a.shape[0]}x{a.shape[1]} است)")
        return a

    def scalar_of(name, v, what):
        a = as_array(v)
        if not isinstance(a, np.ndarray) or a.size != 1 \
                or a.dtype.kind not in "fiub":
            err(name, f"{what} اسکالر عددی است")
        return float(a.ravel()[0])

    def scal(x):
        return np.array([[x]], dtype=float)

    def maybe_real(a):
        a = np.asarray(a)
        if np.iscomplexobj(a) and a.size:
            scale = max(1.0, float(np.max(np.abs(a))))
            if float(np.max(np.abs(a.imag))) <= 1e-12 * scale:
                return a.real.copy()
        return a

    def help_plus(name, note):
        return ORIG_HELP.get(name, name) + "\n" + note

    # ------------------------------------------ block 1-norm est
    def block_onenormest(apply_op, apply_adj, n, t, itmax=10):
        """Higham-Tisseur block 1-norm estimator: a lower bound
        est = ||w||_1 with ||v||_1 = 1 and w = A v, for the
        operator given by apply_op / apply_adj (adjoint)."""
        if n == 0:
            return 0.0, np.zeros((0, 1)), np.zeros((0, 1)), 0
        t = max(1, min(int(t), n))
        rng = np.random.default_rng(1249)
        X = np.empty((n, t), dtype=complex)
        X[:, 0] = 1.0 / n
        if t > 1:
            X[:, 1:] = rng.standard_normal((n, t - 1)) \
                + 1j * rng.standard_normal((n, t - 1))
            X[:, 1:] /= np.sum(np.abs(X[:, 1:]), axis=0)
        est = 0.0
        v = X[:, :1].copy()
        w = apply_op(v)
        visited = set()
        iters = 0
        for iters in range(1, itmax + 1):
            Y = apply_op(X)
            col_norms = np.sum(np.abs(Y), axis=0)
            j = int(np.argmax(col_norms))
            if col_norms[j] > est:
                est = float(col_norms[j])
                v = X[:, j:j + 1].copy()
                w = Y[:, j:j + 1].copy()
            # sign matrix (complex sign, 0 -> 1)
            S = np.where(Y == 0, 1.0 + 0j,
                         Y / np.where(Y == 0, 1.0, np.abs(Y)))
            Z = apply_adj(S)
            h = np.max(np.abs(Z), axis=1)
            order = np.argsort(-h, kind="stable")
            picked = []
            for idx in order:
                if int(idx) not in visited:
                    picked.append(int(idx))
                if len(picked) == t:
                    break
            if not picked:
                break
            visited.update(picked)
            X = np.zeros((n, len(picked)), dtype=complex)
            X[picked, np.arange(len(picked))] = 1.0
            if len(visited) >= n:
                # one last sweep with the final unit columns
                Y = apply_op(X)
                col_norms = np.sum(np.abs(Y), axis=0)
                j = int(np.argmax(col_norms))
                if col_norms[j] > est:
                    est = float(col_norms[j])
                    v = X[:, j:j + 1].copy()
                    w = Y[:, j:j + 1].copy()
                break
        return est, maybe_real(v), maybe_real(w), iters

    # ---------------------------------------------------- D01
    def vecnorm_fn(it, a):
        if not 1 <= len(a) <= 3:
            err("vecnorm", "یک تا سه ورودی می‌خواهد: "
                           "vecnorm(A, p, dim)")
        if text_of(a[0]) is not None:
            err("vecnorm", "آرایهٔ عددی می‌خواهد، نه رشته")
        A = as_array(a[0])
        if isinstance(A, str) or not isinstance(A, np.ndarray):
            err("vecnorm", "آرایهٔ عددی می‌خواهد")
        if A.dtype == bool:
            A = A.astype(float)
        if A.dtype.kind not in "fiuc":
            err("vecnorm", "آرایهٔ عددی می‌خواهد")
        p = 2.0
        if len(a) >= 2:
            p = scalar_of("vecnorm", a[1], "p")
            if not (p > 0 or p == np.inf):
                err("vecnorm", "p اسکالر مثبت یا inf است")
        nd = max(A.ndim, 2)
        shape = list(A.shape) + [1] * (nd - A.ndim)
        A = A.reshape(shape)
        if len(a) == 3:
            dv = scalar_of("vecnorm", a[2], "dim")
            if dv != int(dv) or dv < 1:
                err("vecnorm", "dim عدد صحیح مثبت است")
            dim = int(dv)
        else:
            dim = next((i + 1 for i, s in enumerate(shape)
                        if s != 1), 1)
        if dim > nd:
            return np.abs(A).astype(float)
        axis = dim - 1
        mag = np.abs(A).astype(float)
        if p == np.inf:
            out = np.max(mag, axis=axis, keepdims=True) \
                if mag.shape[axis] else np.zeros(
                    [1 if i == axis else s
                     for i, s in enumerate(shape)])
            return out
        scale = np.max(mag, axis=axis, keepdims=True) \
            if mag.shape[axis] else np.zeros(
                [1 if i == axis else s
                 for i, s in enumerate(shape)])
        safe = np.where(scale == 0, 1.0, scale)
        unit = mag / safe
        if p == 2.0:
            total = np.sum(unit * unit, axis=axis, keepdims=True)
        elif p == 1.0:
            total = np.sum(unit, axis=axis, keepdims=True)
        else:
            total = np.sum(unit ** p, axis=axis, keepdims=True)
        return scale * total ** (1.0 / p)

    def sylvester_fn(it, a):
        if len(a) != 3:
            err("sylvester", "سه ورودی می‌خواهد: "
                             "X = sylvester(A, B, C)")
        A = dense("sylvester", a[0], square=True)
        B = dense("sylvester", a[1], square=True)
        C = dense("sylvester", a[2])
        m, n = A.shape[0], B.shape[0]
        if C.shape != (m, n):
            err("sylvester", f"C باید {m}x{n} باشد تا با A و B "
                             f"بخواند (داده‌شده "
                             f"{C.shape[0]}x{C.shape[1]})")
        if m == 0 or n == 0:
            return np.zeros((m, n),
                            dtype=np.result_type(A, B, C, float))
        if not (np.all(np.isfinite(A)) and np.all(np.isfinite(B))
                and np.all(np.isfinite(C))):
            err("sylvester", "ورودی‌ها مقدار NaN یا Inf دارند")
        # singular exactly when A and -B share an eigenvalue
        ea = np.linalg.eigvals(A)
        eb = np.linalg.eigvals(B)
        scale_e = max(1.0, float(np.max(np.abs(ea))),
                      float(np.max(np.abs(eb))))
        if float(np.min(np.abs(ea[:, None] + eb[None, :]))) \
                <= 10 * max(m, n) * np.finfo(float).eps * scale_e:
            err("sylvester", "معادلهٔ سیلوستر جواب یکتا ندارد؛ "
                             "A و ‎-B مقدار ویژهٔ مشترک دارند")
        from scipy import linalg as sla
        try:
            X = sla.solve_sylvester(A, B, C)
        except Exception:
            err("sylvester", "معادله حل نشد؛ A و ‎-B مقدار ویژهٔ "
                             "مشترک دارند و جواب یکتا نیست")
        resid = A @ X + X @ B - C
        scale = max(1.0, float(np.max(np.abs(C))),
                    float(np.max(np.abs(A))) *
                    float(np.max(np.abs(X))) if X.size else 1.0)
        if not np.all(np.isfinite(X)) or \
                float(np.max(np.abs(resid))) > 1e-8 * scale:
            err("sylvester", "معادلهٔ سیلوستر جواب یکتا ندارد؛ "
                             "A و ‎-B مقدار ویژهٔ مشترک دارند")
        return maybe_real(X)

    # ---------------------------------------------------- D04
    def condest_fn(it, a):
        if len(a) == 1:
            # Gholam (PR #50 merge): MATLAB's default is t=2;
            # delegating to the step-119 Hager estimator gave
            # condest([2 1;1 2]) = 1 against the true 3, so
            # the one-argument form takes this layer's block
            # estimator with t=2 like the explicit form.
            a = [a[0], scal(2.0)]
        if len(a) != 2:
            err("condest", "یک یا دو ورودی می‌خواهد: "
                           "[c, v] = condest(A, t)")
        tv = scalar_of("condest", a[1], "t")
        if tv != int(tv) or tv < 1:
            err("condest", "t عدد صحیح مثبت است")
        A = dense("condest", a[0], square=True)
        n = A.shape[0]
        if n == 0:
            err("condest", "A ناتهی است")
        if not np.all(np.isfinite(A)):
            err("condest", "A مقدار NaN یا Inf دارد")
        norm_a = float(np.max(np.sum(np.abs(A), axis=0)))
        sv = np.linalg.svd(A, compute_uv=False)
        if sv[-1] <= n * np.finfo(float).eps * max(sv[0], 1.0) \
                or norm_a == 0:
            _, _, vt = np.linalg.svd(A)
            v = vt.conj().T[:, -1]
            nv = float(np.sum(np.abs(v)))
            v = (v / nv).reshape(-1, 1) if nv else v.reshape(-1, 1)
            return multi_out(it, [scal(np.inf), maybe_real(v)])
        from scipy import linalg as sla

        def solve_op(X):
            return sla.solve(A, X, assume_a="gen")

        def solve_adj(X):
            return sla.solve(A.conj().T, X, assume_a="gen")

        est_inv, _vin, w, _it = block_onenormest(
            solve_op, solve_adj, n, int(tv))
        if not np.isfinite(est_inv) or est_inv == 0:
            err("condest", "برآورد همگرا نشد")
        c = norm_a * est_inv
        v = w / est_inv  # ||v||_1 = 1, ||A v||_1 = 1/est_inv
        return multi_out(it, [scal(c), v])

    # ---------------------------------------------------- D02
    def sqrtm_fn(it, a):
        if requested(it) <= 1:
            return ORIG["sqrtm"](it, list(a))
        if len(a) != 1:
            err("sqrtm", "یک ورودی می‌خواهد: sqrtm(A)")
        A = dense("sqrtm", a[0], square=True)
        if A.size == 0:
            return multi_out(it, [np.zeros((0, 0)), scal(0.0),
                                  scal(1.0)])
        # Gholam (PR #50 merge): seat nout=1, see orig_single
        X = np.asarray(orig_single("sqrtm", it, a))
        if requested(it) == 2:
            norm_a = float(np.max(np.sum(np.abs(A), axis=0)))
            resid = float(np.max(np.sum(
                np.abs(A - X @ X), axis=0))) / norm_a \
                if norm_a else 0.0
            return multi_out(it, [X, scal(resid)])
        # [X, alpha, condx]
        n = A.shape[0]
        norm_a = float(np.max(np.sum(np.abs(A), axis=0)))
        norm_x = float(np.max(np.sum(np.abs(X), axis=0)))
        try:
            inv_x = np.linalg.inv(X)
        except np.linalg.LinAlgError:
            return multi_out(it, [X, scal(np.inf), scal(np.inf)])
        if not np.all(np.isfinite(inv_x)) or norm_x == 0:
            return multi_out(it, [X, scal(np.inf), scal(np.inf)])
        alpha = float(np.max(np.sum(
            np.abs(inv_x) @ np.abs(X), axis=0)))
        # condx: ||A||_1 * ||L^{-1}|| / ||X||_1 where the
        # Frechet derivative L of sqrtm satisfies
        # X L + L X = E; estimate the operator 1-norm of
        # L^{-1} with the block estimator (adjoint solves
        # X' M + M X' = G).
        from scipy import linalg as sla

        def apply_inv(E):
            return sla.solve_sylvester(X, X, E)

        def apply_inv_adj(G):
            return sla.solve_sylvester(X.conj().T, X.conj().T, G)

        # Hager iteration for the operator norm induced by
        # the matrix 1-norm (max column sum); its dual norm
        # is sum_j max_i |S_ij|, which gives both steps.
        def sign_c(Y):
            return np.where(Y == 0, 1.0 + 0j,
                            Y / np.where(Y == 0, 1.0, np.abs(Y)))

        rng = np.random.default_rng(1249)
        starts = [np.ones((n, n), dtype=complex) / n]
        for _ in range(min(4, n)):
            E = rng.standard_normal((n, n)) \
                + 1j * rng.standard_normal((n, n))
            starts.append(E / np.max(np.sum(np.abs(E), axis=0)))
        est_op = 0.0
        for E in starts:
            seen = set()
            for _step in range(10):
                Y = apply_inv(E)
                col_sums = np.sum(np.abs(Y), axis=0)
                j = int(np.argmax(col_sums))
                est_op = max(est_op, float(col_sums[j]))
                S = np.zeros((n, n), dtype=complex)
                S[:, j] = sign_c(Y[:, j])
                Z = apply_inv_adj(S)
                rows = np.argmax(np.abs(Z), axis=0)
                key = tuple(rows.tolist())
                if key in seen:
                    break
                seen.add(key)
                E = np.zeros((n, n), dtype=complex)
                E[rows, np.arange(n)] = sign_c(
                    Z[rows, np.arange(n)])
        condx = norm_a * est_op / norm_x
        return multi_out(it, [X, scal(alpha), scal(condx)])

    def balance_fn(it, a):
        if requested(it) <= 2:
            return ORIG["balance"](it, list(a))
        if not 1 <= len(a) <= 2:
            err("balance", "یک یا دو ورودی می‌خواهد: "
                           "[S, P, B] = balance(A, 'noperm')")
        from scipy.linalg import lapack
        A = dense("balance", a[0], square=True)
        permute = 1
        scale_flag = 1
        if len(a) == 2:
            text = text_of(a[1])
            word = text.strip().lower() if text is not None \
                else None
            if word == "noperm":
                permute = 0
            elif word == "noscale":
                scale_flag = 0
            else:
                err("balance", "گزینه 'noperm' یا 'noscale' است")
        n = A.shape[0]
        if np.iscomplexobj(A):
            B, ilo, ihi, scale, info = lapack.zgebal(
                A, permute=permute, scale=scale_flag)
        else:
            B, ilo, ihi, scale, info = lapack.dgebal(
                A, permute=permute, scale=scale_flag)
        if info != 0:
            err("balance", "متعادل‌سازی LAPACK ناتمام ماند")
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
        # B = diag(1./S) * A(P, P) * diag(S), P = order + 1
        S = factors.reshape(-1, 1)
        P = (np.asarray(order, dtype=float) + 1).reshape(-1, 1)
        return multi_out(it, [S, P, B])

    def cholupdate_fn(it, a):
        if requested(it) <= 1:
            return ORIG["cholupdate"](it, list(a))
        try:
            # Gholam (PR #50 merge): seat nout=1, see
            # orig_single; wrapping ORIG's own MultiOut left
            # R1 itself a MultiOut in the caller's env
            R1 = orig_single("cholupdate", it, a)
        except EvalError:
            # documented: a failed downdate returns info = 1
            # and R1 = R; every other failure stays an error
            if len(a) == 3 and text_of(a[2]) is not None \
                    and text_of(a[2]).strip() == "-":
                R = dense("cholupdate", a[0], square=True)
                x = dense("cholupdate", a[1])
                n = R.shape[0]
                if x.size == n and np.all(np.diag(R) > 0) \
                        and not np.any(np.abs(np.tril(R, -1)) >
                                       1e-10 * max(
                                           1.0, np.linalg.norm(R))):
                    return multi_out(it, [R.copy(), scal(1.0)])
            raise
        return multi_out(it, [R1, scal(0.0)])

    # ---------------------------------------------------- D03
    def qr_fn(it, a):
        # [C, R] = qr(S, B) is the only form core rejects: a
        # numeric second input with a sparse first input
        if len(a) >= 2 and is_sparse(a[0]) \
                and text_of(a[1]) is None \
                and not (isinstance(a[1], np.ndarray)
                         and a[1].size == 1
                         and float(a[1].ravel()[0]) == 0):
            return qr_sparse_rhs(it, a)
        return ORIG["qr"](it, list(a))

    def qr_sparse_rhs(it, a):
        if len(a) > 4:
            err("qr", "صورت qr(S, B, 'econ', 'vector') است")
        S = dense("qr", a[0])
        B_sparse = is_sparse(a[1])
        B = dense("qr", a[1])
        m, n = S.shape
        if B.shape[0] != m:
            err("qr", f"B باید {m} سطر داشته باشد تا با S بخواند "
                      f"(داده‌شده {B.shape[0]})")
        econ = vector = False
        for opt in a[2:]:
            text = text_of(opt)
            word = text.strip().lower() if text is not None else None
            if word == "econ":
                econ = True
            elif word == "vector":
                vector = True
            elif word == "matrix":
                vector = False
            elif isinstance(opt, np.ndarray) and opt.size == 1 \
                    and float(opt.ravel()[0]) == 0:
                econ = vector = True
            else:
                err("qr", "گزینه‌ها فقط 'econ'، 'vector' و "
                          "'matrix' اند")
        req = requested(it)
        if vector and req < 3:
            err("qr", "گزینهٔ 'vector' سه خروجی می‌خواهد: "
                      "[C, R, p] = qr(S, B, 'vector')")
        from scipy.linalg import qr as _qr
        if req >= 3:
            Q, R, piv = _qr(S, mode="full", pivoting=True,
                            check_finite=False)
        else:
            Q, R = _qr(S, mode="full", check_finite=False)
            piv = np.arange(n)
        C = Q.conj().T @ B
        if econ and m > n:
            C, R = C[:n], R[:n]
        if B_sparse:
            C = SparseArray(C)
        R = SparseArray(R)
        if req <= 1:
            return C
        if req == 2:
            return multi_out(it, [C, R])
        if vector:
            perm = (piv + 1).astype(float).reshape(1, -1)
        else:
            perm = np.zeros((n, n))
            perm[piv, np.arange(n)] = 1.0
            perm = SparseArray(perm)
        return multi_out(it, [C, R, perm])

    def lu_fn(it, a):
        # core handles every form except five outputs and the
        # sparse thresh input
        thresh = None
        rest = list(a[1:])
        if rest and text_of(rest[0]) is None:
            thresh = rest[0]
            rest = rest[1:]
        if requested(it) < 5 and thresh is None:
            return ORIG["lu"](it, list(a))
        if not a or not is_sparse(a[0]):
            err("lu", "پنج خروجی [L, U, P, Q, D] و thresh فقط "
                      "برای ماتریس sparse است")
        if thresh is not None:
            tv = as_array(thresh)
            if not isinstance(tv, np.ndarray) \
                    or tv.size not in (1, 2) \
                    or tv.dtype.kind not in "fiub" \
                    or np.any(tv.ravel() < 0) \
                    or np.any(tv.ravel() > 1):
                err("lu", "thresh اسکالر یا بردار دو عضوی در "
                          "[0, 1] است")
        vector = False
        for opt in rest:
            text = text_of(opt)
            word = text.strip().lower() if text is not None else None
            if word == "vector":
                vector = True
            elif word == "matrix":
                vector = False
            else:
                err("lu", "گزینه فقط 'vector' یا 'matrix' است")
        A = dense("lu", a[0])
        m, n = A.shape
        req = requested(it)
        if req < 5:
            # thresh accepted; partial pivoting of core is
            # the thresh = 1 end of the documented range
            return ORIG["lu"](it, [a[0]] + rest)
        # row equilibration D, then P*(D\A)*Q = L*U with Q = I
        row_scale = np.max(np.abs(A), axis=1) if n else np.ones(m)
        row_scale = np.where(row_scale == 0, 1.0, row_scale)
        scaled = A / row_scale[:, None]
        from scipy.linalg import lu as _lu
        p_scipy, L, U = _lu(scaled, check_finite=False)
        P = p_scipy.T  # P * scaled = L * U
        D = np.diag(row_scale)
        if vector:
            rows = np.argmax(P, axis=1)
            p_out = (rows + 1).astype(float).reshape(1, -1)
            q_out = np.arange(1, n + 1, dtype=float).reshape(1, -1)
        else:
            p_out = SparseArray(P)
            q_out = SparseArray(np.eye(n))
        return multi_out(it, [SparseArray(L), SparseArray(U),
                              p_out, q_out, SparseArray(D)])

    def chol_fn(it, a):
        # core rejects the documented 'vector' / 'matrix'
        # output-form options; everything else delegates
        words = [text_of(v) for v in a[1:]]
        if not any(w is not None and w.strip().lower()
                   in ("vector", "matrix") for w in words):
            return ORIG["chol"](it, list(a))
        if not a or len(a) > 3:
            err("chol", "صورت [R, p, s] = chol(S, 'lower', "
                        "'vector') است")
        if not is_sparse(a[0]):
            err("chol", "گزینهٔ 'vector' و سه خروجی فقط برای "
                        "ماتریس sparse است")
        lower = False
        vector = False
        for w in words:
            word = w.strip().lower() if w is not None else None
            if word == "lower":
                lower = True
            elif word == "upper":
                lower = False
            elif word == "vector":
                vector = True
            elif word == "matrix":
                vector = False
            else:
                err("chol", "گزینه‌ها 'lower'، 'upper'، 'vector' "
                            "و 'matrix' اند")
        if requested(it) < 3:
            err("chol", "گزینهٔ 'vector' سه خروجی می‌خواهد: "
                        "[R, p, s] = chol(S, 'vector')")
        # no fill-reducing permutation in this factorisation:
        # s is the identity permutation, as in core
        out = ORIG["chol"](it, [a[0],
                                "lower" if lower else "upper"])
        # ORIG with 3 requested outputs returns MultiOut
        R, p, S = out[0], out[1], out[2]
        n = R.shape[0] if hasattr(R, "shape") else 0
        # R may be truncated on failure; s still spans A
        n_full = a[0].shape[0]
        if vector:
            s = np.arange(1, n_full + 1, dtype=float).reshape(1, -1)
        else:
            s = S
        return multi_out(it, [R, p, s])

    # ---------------------------------------------------- D06
    def _bk_lower(A):
        """Bunch-Kaufman: A[perm][:, perm] = L D L' with L unit
        lower triangular and D block diagonal (1x1 / 2x2)."""
        n = A.shape[0]
        W = A.astype(complex).copy() if np.iscomplexobj(A) \
            else A.astype(float).copy()
        L = np.eye(n, dtype=W.dtype)
        D = np.zeros((n, n), dtype=W.dtype)
        perm = list(range(n))
        alpha = (1.0 + math.sqrt(17.0)) / 8.0

        def swap(i, j):
            if i == j:
                return
            W[[i, j], :] = W[[j, i], :]
            W[:, [i, j]] = W[:, [j, i]]
            if i > 0 or j > 0:
                L[[i, j], :min(i, j)] = L[[j, i], :min(i, j)]
            perm[i], perm[j] = perm[j], perm[i]

        k = 0
        while k < n:
            if k == n - 1:
                D[k, k] = W[k, k]
                break
            col = np.abs(W[k + 1:, k])
            r = k + 1 + int(np.argmax(col))
            lam = float(col[r - k - 1])
            akk = abs(W[k, k])
            if akk >= alpha * lam:
                pivot = 1
            else:
                row_r = np.abs(W[k:, r]).copy()
                row_r[r - k] = 0.0
                sigma = float(np.max(row_r)) if row_r.size else 0.0
                if akk * sigma >= alpha * lam * lam:
                    pivot = 1
                elif abs(W[r, r]) >= alpha * sigma:
                    swap(k, r)
                    pivot = 1
                else:
                    swap(k + 1, r)
                    pivot = 2
            if pivot == 1:
                d = W[k, k]
                D[k, k] = d
                if d != 0 and k + 1 < n:
                    mult = W[k + 1:, k] / d
                    L[k + 1:, k] = mult
                    W[k + 1:, k + 1:] -= np.outer(
                        mult, np.conj(W[k + 1:, k]))
                    W[k + 1:, k] = 0.0
                    W[k, k + 1:] = 0.0
                k += 1
            else:
                E = W[k:k + 2, k:k + 2].copy()
                D[k:k + 2, k:k + 2] = E
                if k + 2 < n:
                    B = W[k + 2:, k:k + 2]
                    # multipliers M with B = M E
                    M = np.linalg.solve(E.T, B.T).T \
                        if not np.iscomplexobj(W) else \
                        np.linalg.solve(E.conj().T, B.conj().T) \
                        .conj().T
                    # B = M E  <=>  B' = E' M' (real) and
                    # B^H = E^H M^H (complex, E Hermitian)
                    L[k + 2:, k:k + 2] = M
                    W[k + 2:, k + 2:] -= M @ B.conj().T
                    W[k + 2:, k:k + 2] = 0.0
                    W[k:k + 2, k + 2:] = 0.0
                k += 2
        return L, D, perm

    def ldl_fn(it, a):
        if not 1 <= len(a) <= 4:
            err("ldl", "یک تا چهار ورودی می‌خواهد: "
                       "[L, D, P] = ldl(A, 'upper', 'vector')")
        sparse_in = is_sparse(a[0])
        A = dense("ldl", a[0], square=True)
        if A.shape[0] == 0:
            err("ldl", "A ناتهی است")
        if not np.all(np.isfinite(A)):
            err("ldl", "A مقدار NaN یا Inf دارد")
        upper = False
        vector = False
        for extra in a[1:]:
            text = text_of(extra)
            if text is not None:
                word = text.strip().lower()
                if word == "upper":
                    upper = True
                elif word == "lower":
                    upper = False
                elif word == "vector":
                    vector = True
                elif word == "matrix":
                    vector = False
                else:
                    err("ldl", "گزینه‌ها 'upper'، 'lower'، "
                               "'vector' و 'matrix' اند")
            else:
                thresh = scalar_of("ldl", extra, "thresh")
                if not 0.0 <= thresh <= 0.5:
                    err("ldl", "thresh باید میان 0 و 0.5 باشد")
        n = A.shape[0]
        # only the named triangle is referenced
        if upper:
            # U' D U with U unit upper is the transpose of
            # the lower factorisation L D L' (U = L'); only
            # the referenced triangle differs
            sym = np.triu(A) + np.triu(A, 1).conj().T
            L, D, perm = _bk_lower(sym)
            factor = L.conj().T
        else:
            sym = np.tril(A) + np.tril(A, -1).conj().T
            L, D, perm = _bk_lower(sym)
            factor = L
        D = maybe_real(D)
        factor = maybe_real(factor)
        P = np.eye(n)[:, perm]
        req = requested(it)
        if req <= 2:
            # permuted factor: A = L D L' (lower) or
            # A = U' D U (upper) with the permutation folded in
            folded = factor @ P.T if upper else P @ factor
            if sparse_in:
                folded, D = SparseArray(folded), SparseArray(D)
            if req <= 1:
                return folded
            return multi_out(it, [folded, D])
        if vector:
            p_out = (np.asarray(perm, dtype=float) + 1) \
                .reshape(1, -1)
        else:
            p_out = SparseArray(P) if sparse_in else P
        if sparse_in:
            factor, D = SparseArray(factor), SparseArray(D)
        s_out = SparseArray(np.eye(n)) if sparse_in else np.eye(n)
        return multi_out(it, [factor, D, p_out, s_out])

    # ---------------------------------------------------- D07
    def lscov_fn(it, a):
        # only the weight-vector form is wrong in core; the
        # covariance-matrix and no-V forms delegate unchanged
        rest = list(a[2:])
        alg = None
        if rest and text_of(rest[-1]) is not None:
            alg = text_of(rest.pop()).strip().lower()
        if len(rest) != 1 or text_of(rest[0]) is not None:
            return ORIG["lscov"](it, list(a))
        A = dense("lscov", a[0])
        n, p = A.shape
        V = dense("lscov", rest[0])
        if V.shape not in ((n, 1), (1, n)):
            return ORIG["lscov"](it, list(a))
        if alg is not None and alg not in ("chol", "orth"):
            err("lscov", "الگوریتم 'chol' یا 'orth' است")
        b = dense("lscov", a[1])
        if n == 0 or p == 0:
            err("lscov", "A ناتهی است")
        if b.shape != (n, 1):
            err("lscov", f"b بردار ستونی {n} در 1 است تا با "
                         f"سطرهای A بخواند")
        for name_, M in (("A", A), ("b", b), ("w", V)):
            if np.iscomplexobj(M) and np.any(M.imag != 0):
                err("lscov", f"{name_} باید حقیقی باشد")
            if not np.all(np.isfinite(M)):
                err("lscov", f"{name_} باید متناهی باشد "
                             f"(NaN و Inf نه)")
        A, b, w = A.real.astype(float), b.real.astype(float), \
            V.real.astype(float).ravel()
        if np.any(w < 0):
            err("lscov", "وزن‌های w باید نامنفی باشند")
        if not np.any(w):
            return multi_out(it, [np.zeros((p, 1)),
                                  np.zeros((p, 1)), scal(0.0),
                                  np.zeros((p, p))])
        # documented: minimise r' * diag(w) * r, i.e. the
        # covariance form with V = diag(1./w)
        sw = np.sqrt(w)
        Aw = A * sw[:, None]
        bw = b.ravel() * sw
        U, s, Vt = np.linalg.svd(Aw, full_matrices=False)
        tol = max(Aw.shape) * np.finfo(float).eps * \
            (s[0] if len(s) else 0.0)
        rank = int(np.sum(s > tol))
        sinv = np.where(s > tol,
                        1.0 / np.where(s > tol, s, 1), 0.0)
        x = Vt.T @ (sinv * (U.T @ bw))
        resid = b.ravel() - A @ x
        dof = n - rank
        quad = float(np.sum(w * resid ** 2))
        mse = quad / dof if dof > 0 else quad / n
        cov_unscaled = (Vt.T * (sinv ** 2)) @ Vt
        S = mse * cov_unscaled
        S = (S + S.T) / 2
        stdx = np.sqrt(np.maximum(np.diag(S), 0.0))
        return multi_out(it, [x.reshape(-1, 1),
                              stdx.reshape(-1, 1),
                              scal(mse), S])

    # --------------------------------------------- D05 + D02 funm
    def _call1(it, fn, args):
        it._nout_stack.append(1)
        try:
            return fn(it, list(args))
        finally:
            it._nout_stack.pop()

    _KNOWN_DERIVS = {
        # name: f^{(k)}(z) / k! as a function of (z, k)
        "sin": lambda z, k: (np.sin(z) if k % 4 == 0 else
                             np.cos(z) if k % 4 == 1 else
                             -np.sin(z) if k % 4 == 2 else
                             -np.cos(z)) / math.factorial(k),
        "cos": lambda z, k: (np.cos(z) if k % 4 == 0 else
                             -np.sin(z) if k % 4 == 1 else
                             -np.cos(z) if k % 4 == 2 else
                             np.sin(z)) / math.factorial(k),
        "sinh": lambda z, k: (np.sinh(z) if k % 2 == 0
                              else np.cosh(z)) / math.factorial(k),
        "cosh": lambda z, k: (np.cosh(z) if k % 2 == 0
                              else np.sinh(z)) / math.factorial(k),
        "exp": lambda z, k: np.exp(z) / math.factorial(k),
    }

    def funm_fn(it, a):
        if len(a) < 2:
            err("funm", "دو ورودی می‌خواهد: funm(A, @sin)")
        A = dense("funm", a[0], square=True)
        target = a[1]
        opts = {"Display": "off", "TolBlk": 0.1,
                "TolTay": np.finfo(float).eps, "MaxTerms": 250,
                "MaxSqrt": 100, "Ord": None}
        extra = []
        if len(a) >= 3:
            if isinstance(a[2], StructArray):
                if len(a[2].data) != 1 or len(a[2].data[0]) != 1:
                    err("funm", "options ساختار اسکالر است")
                given = a[2].data[0][0]
                for field, value in given.items():
                    if field not in opts:
                        err("funm", f"میدان options ناشناخته است: "
                                    f"{field}")
                    opts[field] = value
                extra = list(a[3:])
            elif isinstance(a[2], np.ndarray) and a[2].size == 0:
                extra = list(a[3:])
            else:
                err("funm", "ورودی سوم options ساختار است: "
                            "funm(A, @sin, struct('TolBlk', 0.1))")
        display = text_of(opts["Display"]) \
            if not isinstance(opts["Display"], str) \
            else opts["Display"]
        if display is None or display.strip().lower() \
                not in ("off", "on", "verbose"):
            err("funm", "options.Display یکی از 'off' و 'on' و "
                        "'verbose' است")
        tol_blk = scalar_of("funm", opts["TolBlk"], "TolBlk") \
            if not isinstance(opts["TolBlk"], (int, float)) \
            else float(opts["TolBlk"])
        tol_tay = scalar_of("funm", opts["TolTay"], "TolTay") \
            if not isinstance(opts["TolTay"], (int, float)) \
            else float(opts["TolTay"])
        max_terms = scalar_of("funm", opts["MaxTerms"],
                              "MaxTerms") \
            if not isinstance(opts["MaxTerms"], (int, float)) \
            else float(opts["MaxTerms"])
        max_sqrt = scalar_of("funm", opts["MaxSqrt"], "MaxSqrt") \
            if not isinstance(opts["MaxSqrt"], (int, float)) \
            else float(opts["MaxSqrt"])
        if tol_blk <= 0:
            err("funm", "options.TolBlk باید مثبت باشد")
        if tol_tay <= 0:
            err("funm", "options.TolTay باید مثبت باشد")
        if max_terms != int(max_terms) or max_terms < 1:
            err("funm", "options.MaxTerms عدد صحیح مثبت است")
        if max_sqrt != int(max_sqrt) or max_sqrt < 1:
            err("funm", "options.MaxSqrt عدد صحیح مثبت است")
        max_terms = int(max_terms)

        named = None
        if isinstance(target, str):
            named = target
            if named not in _mr.BUILTINS \
                    and named not in it.functions \
                    and it._resolve_import(named) is None:
                err("funm", f"تابع {named!r} شناخته‌شده نیست؛ "
                            f"دستگیره بده: funm(A, @sin)")
        elif isinstance(target, _mr.FunctionHandle):
            named = target.name
        else:
            err("funm", "ورودی دوم دستگیره یا نام تابع است: "
                        "funm(A, @sin)")
        n = A.shape[0]
        if n == 0:
            out = _funm_output([], [], np.zeros((0, 0)))
            return multi_out(it, [np.zeros((0, 0)), scal(0.0),
                                  out])

        # dedicated algorithms for exp/log/sqrt stay exact
        if named in ("exp", "log", "sqrt") and not extra:
            F = np.asarray(_call1(it, ORIG["funm"], a[:2]))
            exitflag = 0.0
            if named == "log":
                pair = _call1(it, ORIG["logm"], [a[0]])
                # logm single-output context gives F only; ask
                # again with two outputs for the flag
                it._nout_stack.append(2)
                try:
                    pair = ORIG["logm"](it, [a[0]])
                finally:
                    it._nout_stack.pop()
                exitflag = float(np.asarray(pair[1]).ravel()[0])
            from scipy import linalg as sla
            T, U = sla.schur(A, output="complex")
            blocks = [(i, i + 1) for i in range(n)]
            out = _funm_output([1] * n, blocks, T)
            return multi_out(it, [F, scal(exitflag), out])

        # scalar evaluation and derivative source
        def apply_scalar(z, k=None):
            if named is not None and named in _KNOWN_DERIVS \
                    and k is not None:
                return _KNOWN_DERIVS[named](z, k) \
                    * math.factorial(k)
            zarr = np.array([[z]], dtype=complex) \
                if np.iscomplexobj(z) or isinstance(z, complex) \
                else scal(float(z))
            if isinstance(target, str):
                if k is None:
                    y = it.call_named(target, [zarr], 1)
                else:
                    y = it.call_named(
                        target, [zarr, scal(float(k))] + extra, 1)
            else:
                if k is None:
                    y = it.call_handle(target, [zarr] + extra, 1)
                else:
                    y = it.call_handle(
                        target, [zarr, scal(float(k))] + extra, 1)
            arr = as_array(y)
            if not isinstance(arr, np.ndarray) or arr.size != 1:
                err("funm", "تابع باید اسکالر برگرداند")
            return arr.ravel()[0]

        two_arg = False
        if named not in _KNOWN_DERIVS:
            try:
                na = _call1(it, ORIG["nargin"], [target]) \
                    if not isinstance(target, str) else None
                if na is not None:
                    two_arg = float(np.asarray(na).ravel()[0]) >= 2
            except Exception:
                two_arg = False
            if isinstance(target, str) \
                    and target in it.functions:
                try:
                    na = _call1(it, ORIG["nargin"],
                                [_mr.FunctionHandle(name=target)])
                    two_arg = float(
                        np.asarray(na).ravel()[0]) >= 2
                except Exception:
                    two_arg = False

        def taylor_coeff(center):
            """Callable k -> c_k = f^{(k)}(center)/k!."""
            if named in _KNOWN_DERIVS:
                return lambda k: _KNOWN_DERIVS[named](center, k)
            if two_arg:
                return lambda k: apply_scalar(center, k) \
                    / math.factorial(k)
            # Cauchy integral on a circle, trapezoid = FFT:
            # c_k = r^-k * mean_j f(c + r w^j) w^(-jk)
            N = 512
            r = 0.25
            for _try in range(6):
                pts = center + r * np.exp(
                    2j * np.pi * np.arange(N) / N)
                vals = np.array([apply_scalar(z) for z in pts],
                                dtype=complex)
                if np.all(np.isfinite(vals)) and \
                        float(np.max(np.abs(vals))) < 1e100:
                    break
                r /= 4.0
            else:
                err("funm", "تابع روی دایرهٔ کوشی متناهی نیست؛ "
                            "دستگیرهٔ دوآرگومانی fun(x, k) بده")
            raw = np.fft.fft(vals) / N
            return lambda k: raw[k] / r ** k

        from scipy import linalg as sla
        T, U = sla.schur(A, output="complex")
        eigs = np.diag(T).copy()
        # ---- blocking: cluster close eigenvalues (or Ord)
        ord_vec = opts["Ord"]
        if ord_vec is not None and not (
                isinstance(ord_vec, np.ndarray)
                and ord_vec.size == 0):
            ov = dense("funm", ord_vec).ravel()
            if ov.size != n:
                err("funm", "options.Ord بردار هم‌طول A است")
            labels = [int(v) for v in ov]
            cluster_of_pos = labels
            uniq = sorted(set(labels))
            remap = {v: i for i, v in enumerate(uniq)}
            cluster_of_pos = [remap[v] for v in labels]
        else:
            scale = max(1.0, float(np.linalg.norm(T, "fro")) / n)
            thresh = tol_blk * scale
            cluster_of_pos = [-1] * n
            cid = 0
            for i in range(n):
                if cluster_of_pos[i] >= 0:
                    continue
                cluster_of_pos[i] = cid
                for j in range(i + 1, n):
                    if cluster_of_pos[j] < 0 and \
                            abs(eigs[j] - eigs[i]) <= thresh:
                        cluster_of_pos[j] = cid
                cid += 1
        nblocks = max(cluster_of_pos) + 1
        sizes = [cluster_of_pos.count(c) for c in range(nblocks)]

        def cluster_of_value(z):
            # nearest original eigenvalue identifies its cluster
            return cluster_of_pos[int(np.argmin(np.abs(eigs - z)))]

        # reorder Schur form so blocks are contiguous
        placed = 0
        for c in range(nblocks):
            if placed + sizes[c] >= n:
                break
            if all(cluster_of_value(eigs[i]) == c
                   for i in range(placed, placed + sizes[c])) \
                    and all(cluster_of_value(eigs[i]) != c
                            for i in range(placed + sizes[c], n)):
                placed += sizes[c]
                continue
            select = lambda z, c=c: cluster_of_value(z) <= c
            T, U, _sdim = sla.ordschur(U, T, select=select)
            eigs = np.diag(T).copy()
            placed += sizes[c]
        blocks = []
        start = 0
        for s in sizes:
            blocks.append((start, start + s))
            start += s

        # ---- diagonal blocks by Taylor series
        F = np.zeros((n, n), dtype=complex)
        terms = []
        exitflag = 0.0
        for (i0, i1) in blocks:
            Tb = T[i0:i1, i0:i1]
            center = np.mean(np.diag(Tb))
            M = Tb - center * np.eye(i1 - i0)
            coeff = taylor_coeff(center)
            Fb = coeff(0) * np.eye(i1 - i0)
            Mk = np.eye(i1 - i0, dtype=complex)
            used = 1
            converged = False
            for k in range(1, max_terms + 1):
                Mk = Mk @ M
                used = k + 1
                if not np.any(Mk):
                    converged = True
                    break
                term = coeff(k) * Mk
                if not np.all(np.isfinite(term)):
                    break
                Fb = Fb + term
                if float(np.linalg.norm(term, "fro")) <= \
                        tol_tay * max(1.0, float(
                            np.linalg.norm(Fb, "fro"))) \
                        and k >= (i1 - i0):
                    converged = True
                    break
            if not converged:
                exitflag = 1.0
            terms.append(used)
            F[i0:i1, i0:i1] = Fb

        # ---- off-diagonal blocks: Sylvester equations
        for dist in range(1, nblocks):
            for bi in range(nblocks - dist):
                bj = bi + dist
                i0, i1 = blocks[bi]
                j0, j1 = blocks[bj]
                rhs = F[i0:i1, i0:i1] @ T[i0:i1, j0:j1] \
                    - T[i0:i1, j0:j1] @ F[j0:j1, j0:j1]
                for bk in range(bi + 1, bj):
                    k0, k1 = blocks[bk]
                    rhs = rhs + F[i0:i1, k0:k1] @ T[k0:k1, j0:j1] \
                        - T[i0:i1, k0:k1] @ F[k0:k1, j0:j1]
                F[i0:i1, j0:j1] = sla.solve_sylvester(
                    T[i0:i1, i0:i1], -T[j0:j1, j0:j1], rhs)
        result = maybe_real(U @ F @ U.conj().T)
        if display.strip().lower() != "off":
            print(f"funm: {nblocks} block(s), terms={terms}, "
                  f"exitflag={int(exitflag)}")
        out = _funm_output(terms, blocks, T)
        return multi_out(it, [result, scal(exitflag), out])

    def _funm_output(terms, blocks, T):
        ind = CellArray([[np.arange(i0 + 1, i1 + 1,
                                     dtype=float).reshape(1, -1)
                          for (i0, i1) in blocks]])
        ord_vec = np.zeros((len(blocks) and
                            max(i1 for _i0, i1 in blocks) or 0, 1))
        for c, (i0, i1) in enumerate(blocks):
            ord_vec[i0:i1, 0] = c + 1
        return StructArray(
            ["terms", "ind", "ord", "T"],
            [[{"terms": np.asarray(terms, dtype=float)
               .reshape(-1, 1),
               "ind": ind,
               "ord": ord_vec,
               "T": maybe_real(np.asarray(T))}]])

    # ext_compat293 loads after this module (lexicographic
    # order) and re-registers balance with two outputs, so
    # the three-output form is intercepted at call_named,
    # before the arity check inside _call_named.
    def install_balance_patch():
        if getattr(_mr, "_compat1249_installed", False):
            return
        _mr._compat1249_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named

        def call_named(self, name, args, requested=1):
            if name == "balance" and requested >= 3 \
                    and name not in self.env \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                _mr.BUILTIN_ARITY["balance"] = (-1, 3)
                help_text = _mr.BUILTIN_HELP.get("balance", "")
                if "[S, P, B]" not in help_text:
                    _mr.BUILTIN_HELP["balance"] = help_text + \
                        "\n[S, P, B] = balance(A) بردار مقیاس " \
                        "S و بردار جایگشت P را می‌دهد با " \
                        "B = diag(1./S)*A(P,P)*diag(S)."
                self._nout_stack.append(requested)
                try:
                    return balance_fn(self, list(args))
                finally:
                    self._nout_stack.pop()
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    install_balance_patch()
    # lazy mode keeps this; eager mode is overwritten by
    # ext_compat293 and self-heals on the first 3-output call
    _mr.BUILTIN_ARITY["balance"] = (-1, 3)

    cat = "جبر خطی"
    return {
        "vecnorm": (vecnorm_fn,
                    "N = vecnorm(A)  یا  vecnorm(A, p, dim)\n"
                    "نرم برداری در امتداد یک بعد: پیش‌فرض نرم 2 "
                    "ستون‌ها (نخستین بعد ناتک‌عضوی)؛ p اسکالر مثبت "
                    "یا inf و dim بعد کاهش است و آن بعد در خروجی "
                    "یک می‌شود.\n"
                    "مثال: vecnorm([3 4; 0 0])",
                    (-1, 1), cat),
        "sylvester": (sylvester_fn,
                      "X = sylvester(A, B, C)\n"
                      "حل معادلهٔ سیلوستر A*X + X*B = C؛ A مربعی "
                      "m در m و B مربعی n در n و C ‏m در n است و "
                      "جواب وقتی یکتاست که A و ‎-B مقدار ویژهٔ "
                      "مشترک نداشته باشند.\n"
                      "مثال: sylvester([2 0; 0 3], eye(2), eye(2))",
                      (3, 1), cat),
        "condest": (condest_fn,
                    help_plus("condest",
                              "condest(A, t) شمار ستون‌های ماتریس "
                              "تکرار برآوردگر بلوکی را می‌گیرد "
                              "(پیش‌فرض 2؛ بزرگ‌تر معمولاً برآورد "
                              "بهتر و هزینهٔ بیشتر است)."),
                    (-1, 2), cat),
        "sqrtm": (sqrtm_fn,
                  help_plus("sqrtm",
                            "[X, residual] = sqrtm(A) ماندهٔ "
                            "norm(A-X^2,1)/norm(A,1) و "
                            "[X, alpha, condx] عامل پایداری و "
                            "برآورد عدد وضعیت 1-نرم ریشهٔ ماتریسی "
                            "را نیز می‌دهد."),
                  (1, 3), cat),
        "funm": (funm_fn,
                 help_plus("funm",
                           "[F, exitflag, output] = funm(A, fun, "
                           "options, p1, ...)؛ fun(x,k) مشتق kام "
                           "را برمی‌گرداند و options میدان‌های "
                           "Display و TolBlk و TolTay و MaxTerms "
                           "و MaxSqrt و Ord دارد؛ exitflag صفر "
                           "یعنی موفقیت و output ساختار terms و "
                           "ind و ord و T است."),
                 (-1, 3), cat),
        "balance": (balance_fn,
                    help_plus("balance",
                              "[S, P, B] = balance(A) بردار مقیاس "
                              "S و بردار جایگشت P را می‌دهد با "
                              "B = diag(1./S)*A(P,P)*diag(S)."),
                    (-1, 3), cat),
        "cholupdate": (cholupdate_fn,
                       help_plus("cholupdate",
                                 "[R1, info] = cholupdate(R, x, "
                                 "sign)؛ info صفر یعنی موفقیت و "
                                 "یک یعنی downdate معین‌مثبت‌بودن "
                                 "را شکست و R1 همان R است."),
                       (-1, 2), cat),
        "qr": (qr_fn,
               help_plus("qr",
                         "[C, R] = qr(S, B) برای S اسپارس "
                         "C = Q'*B می‌دهد و [C, R, P] جایگشت "
                         "را نیز؛ جواب کمترین مربعات X = R\\C "
                         "یا X = P*(R\\C) است و گزینه‌های 'econ' "
                         "و 'vector' پذیرفته می‌شوند."),
               (-1, 3), cat),
        "lu": (lu_fn,
               help_plus("lu",
                         "[L, U, P, Q, D] = lu(S) برای S اسپارس "
                         "مقیاس سطری D را می‌دهد با "
                         "P*(D\\S)*Q = L*U و thresh در [0,1] "
                         "پذیرفته می‌شود."),
               (-1, 5), cat),
        "chol": (chol_fn,
                 help_plus("chol",
                           "[R, p, s] = chol(S, 'vector') برای S "
                           "اسپارس جایگشت را بردار s می‌دهد و "
                           "'lower','vector' و 'matrix' نیز "
                           "پذیرفته می‌شوند."),
                 (-1, 3), cat),
        "ldl": (ldl_fn,
                help_plus("ldl",
                          "[U, D, P] = ldl(A, 'upper') و "
                          "[U, D, p] = ldl(A, 'upper', 'vector') "
                          "با P'*A*P = U'*D*U؛ فقط مثلث نام‌برده "
                          "خوانده می‌شود و تجزیهٔ نامعین با محور "
                          "2x2 بازسازی دقیق دارد."),
                (-1, 4), cat),
        "lscov": (lscov_fn,
                  help_plus("lscov",
                            "lscov(A, b, w) با بردار وزن نامنفی "
                            "w کمینهٔ (b-Ax)'*diag(w)*(b-Ax) را "
                            "می‌دهد؛ وزن صفر سطر را نادیده "
                            "می‌گیرد."),
                  (-1, 4), cat),
    }
