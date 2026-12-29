# -*- coding: utf-8 -*-
"""گام ۶۰۵ — سازگاری Robust Control: نقص‌های D1 تا D8
گام ۶۰۲ (fuzz602-fa.md).

این گام می‌سازد: mixsyn و ncfsyn و loopsyn و gapmetric و
جبر عدم‌قطعیت ultidyn و ureal و ucomplex و umat و uss و
umargin با تحلیل robstab و wcgain و robuststab و
robustperf و wcmargin و wcsens و loopmargin و تنظیم
ساخت‌یافتهٔ systune و looptune و tunablePID و
tunableGain و tunableTF و dksyn و mussv. overrideها:
diskmargin چندورودی‌چندخروجی (DM حلقه‌به‌حلقه و MM
چندحلقه و MMIO ورودی‌خروجی)، h2syn با منظم‌سازی خودکار
D11 ناصفر و اثر گزینه‌ها، hinfsyn صورت سامانه‌ای،
lncf و rncf و fitmagfrd گسسته و وزن و تمرکز، و
feedback و tf و ss و horzcat و vertcat و series و
parallel و append و blkdiag و lft و augw و loopsens و
musyn هرجا ورودی نامطمئن یا قابل‌تنظیم باشد؛ در غیر
این صورت کار عیناً به نسخهٔ پیشین (ORIG) سپرده می‌شود
تا شاهد فاز گام ۶۰۲ دست‌نخورده بماند.

سنتز H∞ با دو ریکاتی تعمیم‌یافتهٔ DGKF و جمله‌های
متقاطع D11 و D12 و D21 انجام می‌شود و gamma گزارش‌شده
نرم H∞ واقعی حلقهٔ بستهٔ ساخته‌شده است، نه عدد هدف
دوبخشی. تحلیل استواری بر نمایش LFT ‏(M,Delta) و
کران‌های mu (بالا با مقیاس‌بندی D و پایین با
بهینه‌سازی روی Delta ساخت‌یافته) استوار است؛ هرجا
کران‌ها باز بمانند، همان بازه گزارش می‌شود و عدد
ساخته نمی‌شود. باقی‌مانده‌های نام‌برده در
compat605-fa.md ثبت‌اند.
"""
import math

import mr as _mr


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    lazy_import = H["lazy_import"]

    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _n in _ns:
            ORIG_CAT[_n] = _t
    CAT = "سامانهٔ خطی و کنترل"
    S = {}

    def override(name, fn, note, arity=None):
        help_text = ORIG_HELP.get(name, name)
        if "مثال:" in help_text:
            head, tail = help_text.split("مثال:", 1)
            help_text = (head.rstrip() + "\nگام ۶۰۵: " + note +
                         "\nمثال:" + tail)
        else:
            help_text = help_text + "\nگام ۶۰۵: " + note
        S[name] = (fn, help_text,
                   ORIG_ARITY.get(name, (-1, 1))
                   if arity is None else arity,
                   ORIG_CAT.get(name, CAT))

    def new_name(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, CAT)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def need(name, a, lo, hi=None):
        if len(a) < lo or (hi is not None and len(a) > hi):
            err(name, "شمار ورودی‌ها نادرست است")

    def call_orig(name, it, args, nout=1):
        it._nout_stack.append(nout)
        try:
            return ORIG[name](it, list(args))
        finally:
            it._nout_stack.pop()

    def nout(it):
        stack = getattr(it, "_nout_stack", None)
        return stack[-1] if stack else 1

    def struct(fields):
        return StructArray(list(fields), [[fields]])

    def is_empty(v):
        if getattr(v, "fields", None) is not None:
            return False
        a = as_array(v)
        return isinstance(a, np.ndarray) and a.size == 0

    def arr(name, v, what="ورودی", complex_ok=False):
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.dtype == object or a.ndim != 2:
            err(name, f"{what} آرایهٔ عددی باشد")
        if np.iscomplexobj(a):
            if not complex_ok and np.any(a.imag != 0):
                err(name, f"{what} حقیقی باشد")
            if not complex_ok:
                a = a.real
        else:
            a = np.asarray(a, dtype=float)
        if not np.all(np.isfinite(a)):
            err(name, f"{what} متناهی باشد")
        return a

    def scalar(name, v, what="ورودی"):
        a = arr(name, v, what)
        if a.size != 1:
            err(name, f"{what} اسکالر باشد")
        return float(a.ravel()[0])

    def text_arg(name, v, what="ورودی"):
        t = text_of(v)
        if t is None:
            err(name, f"{what} رشته باشد")
        return t.strip()

    # ---------- state-space core ----------
    # system tuple (A, B, C, D, Ts); static gain has 0 states

    def parse_sys(name, v, what="سامانه"):
        fields = getattr(v, "fields", None)
        if fields is not None:
            row = v.data[0][0]
            if "NominalValue" in row and "Tree" in row:
                return parse_sys(name, row["NominalValue"],
                                 what)
            ts = float(np.asarray(row.get("Ts", 0.0), float)
                       .ravel()[0])
            if "A" in row and "B" in row:
                A, B, C, D = (np.asarray(row[k], float)
                              for k in ("A", "B", "C", "D"))
                return (A.reshape(A.shape[0], A.shape[0])
                        if A.size else np.zeros((0, 0)),
                        B.reshape(A.shape[0], D.shape[1]),
                        C.reshape(D.shape[0], A.shape[0]),
                        D, ts), row
            if "Numerator" in row and "Denominator" in row:
                num = np.asarray(row["Numerator"], float).ravel()
                den = np.asarray(row["Denominator"],
                                 float).ravel()
                if den.size == 1:
                    return (np.zeros((0, 0)), np.zeros((0, 1)),
                            np.zeros((1, 0)),
                            np.array([[num[0] / den[0]]]),
                            ts), row
                signal = lazy_import("scipy.signal")
                A, B, C, D = signal.tf2ss(num, den)
                return (np.asarray(A, float), np.asarray(B, float),
                        np.asarray(C, float),
                        np.asarray(D, float), ts), row
            if "ResponseData" in row and "Frequency" in row:
                err(name, f"{what} مدل frd است و این صورت در "
                          "این گام نیست")
            err(name, f"{what} مدل دینامیکی ss یا tf باشد")
        a = arr(name, v, what)
        if a.size == 0:
            err(name, f"{what} تهی نباشد")
        return (np.zeros((0, 0)), np.zeros((0, a.shape[1])),
                np.zeros((a.shape[0], 0)), a, 0.0), {}

    def sys_of(name, v, what="سامانه"):
        return parse_sys(name, v, what)[0]

    def dims(s):
        return s[3].shape

    def make_sys(s, extra=None):
        A, B, C, D, ts = s
        fields = {"A": A, "B": B, "C": C, "D": D,
                  "Ts": np.array([[ts]])}
        if D.shape == (1, 1):
            if A.shape[0] == 0:
                fields["Numerator"] = D.copy()
                fields["Denominator"] = np.array([[1.0]])
            else:
                signal = lazy_import("scipy.signal")
                num, den = signal.ss2tf(A, B, C, D)
                num = np.real(num).ravel()
                while num.size > 1 and num[0] == 0:
                    num = num[1:]
                fields["Numerator"] = num.reshape(1, -1)
                fields["Denominator"] = np.real(den).ravel() \
                    .reshape(1, -1)
        if extra:
            fields.update(extra)
        return struct(fields)

    def check_ts(name, s1, s2):
        if s1[4] != s2[4]:
            err(name, "Ts دو سامانه برابر باشد")
        return s1[4]

    def series(name, s2, s1):
        ts = check_ts(name, s1, s2)
        A1, B1, C1, D1, _ = s1
        A2, B2, C2, D2, _ = s2
        if D1.shape[0] != D2.shape[1]:
            err(name, "ابعاد ورودی و خروجی دو سامانه سازگار نیست")
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, np.zeros((n1, n2))], [B2 @ C1, A2]])
        B = np.vstack([B1, B2 @ D1])
        C = np.hstack([D2 @ C1, C2])
        return A, B, C, D2 @ D1, ts

    def add_sys(name, s1, s2, sign=1.0):
        ts = check_ts(name, s1, s2)
        A1, B1, C1, D1, _ = s1
        A2, B2, C2, D2, _ = s2
        if D1.shape != D2.shape:
            err(name, "ابعاد دو سامانه برابر باشد")
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, np.zeros((n1, n2))],
                      [np.zeros((n2, n1)), A2]])
        B = np.vstack([B1, B2])
        C = np.hstack([C1, sign * C2])
        return A, B, C, D1 + sign * D2, ts

    def neg_sys(s):
        A, B, C, D, ts = s
        return A, B, -C, -D, ts

    def eye_sys(n, ts=0.0):
        return (np.zeros((0, 0)), np.zeros((0, n)),
                np.zeros((n, 0)), np.eye(n), ts)

    def static_sys(D, ts=0.0):
        D = np.atleast_2d(np.asarray(D, float))
        return (np.zeros((0, 0)), np.zeros((0, D.shape[1])),
                np.zeros((D.shape[0], 0)), D, ts)

    def inv_sys(name, s):
        A, B, C, D, ts = s
        if D.shape[0] != D.shape[1]:
            err(name, "وارون سامانهٔ مربعی می‌خواهد")
        try:
            Di = np.linalg.inv(D)
        except np.linalg.LinAlgError:
            err(name, "ماتریس D وارون‌پذیر نیست و وارون سامانه "
                      "ساخته نمی‌شود")
        if not np.all(np.isfinite(Di)):
            err(name, "ماتریس D وارون‌پذیر نیست")
        return A - B @ Di @ C, B @ Di, -Di @ C, Di, ts

    def hcat(name, s1, s2):
        ts = check_ts(name, s1, s2)
        A1, B1, C1, D1, _ = s1
        A2, B2, C2, D2, _ = s2
        if D1.shape[0] != D2.shape[0]:
            err(name, "شمار خروجی‌های دو سامانه برابر باشد")
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, np.zeros((n1, n2))],
                      [np.zeros((n2, n1)), A2]])
        B = np.block([[B1, np.zeros((n1, D2.shape[1]))],
                      [np.zeros((n2, D1.shape[1])), B2]])
        C = np.hstack([C1, C2])
        return A, B, C, np.hstack([D1, D2]), ts

    def vcat(name, s1, s2):
        ts = check_ts(name, s1, s2)
        A1, B1, C1, D1, _ = s1
        A2, B2, C2, D2, _ = s2
        if D1.shape[1] != D2.shape[1]:
            err(name, "شمار ورودی‌های دو سامانه برابر باشد")
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, np.zeros((n1, n2))],
                      [np.zeros((n2, n1)), A2]])
        B = np.vstack([B1, B2])
        C = np.block([[C1, np.zeros((D1.shape[0], n2))],
                      [np.zeros((D2.shape[0], n1)), C2]])
        return A, B, C, np.vstack([D1, D2]), ts

    def blkdiag_sys(name, s1, s2):
        ts = check_ts(name, s1, s2)
        A1, B1, C1, D1, _ = s1
        A2, B2, C2, D2, _ = s2
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, np.zeros((n1, n2))],
                      [np.zeros((n2, n1)), A2]])
        B = np.block([[B1, np.zeros((n1, D2.shape[1]))],
                      [np.zeros((n2, D1.shape[1])), B2]])
        C = np.block([[C1, np.zeros((D1.shape[0], n2))],
                      [np.zeros((D2.shape[0], n1)), C2]])
        D = np.block([[D1, np.zeros((D1.shape[0],
                                     D2.shape[1]))],
                      [np.zeros((D2.shape[0],
                                 D1.shape[1])), D2]])
        return A, B, C, D, ts

    def block_diag_sys(name, s, k):
        out = s
        for _ in range(k - 1):
            out = blkdiag_sys(name, out, s)
        return out

    def lft_ss(name, P, K, nu=None, ny=None):
        A, B, C, D, ts = P
        Ak, Bk, Ck, Dk, _ = K
        check_ts(name, P, K)
        if nu is None:
            nu = min(D.shape[1], Dk.shape[0])
        if ny is None:
            ny = min(D.shape[0], Dk.shape[1])
        if nu < 0 or ny < 0 or nu > D.shape[1] \
                or ny > D.shape[0] or nu > Dk.shape[0] \
                or ny > Dk.shape[1]:
            err(name, "nu و ny با ابعاد دو سامانه سازگار نیست")
        Bk1, Bk2 = Bk[:, :ny], Bk[:, ny:]
        Ck1, Ck2 = Ck[:nu], Ck[nu:]
        Dk11, Dk12 = Dk[:nu, :ny], Dk[:nu, ny:]
        Dk21, Dk22 = Dk[nu:, :ny], Dk[nu:, ny:]
        nw = D.shape[1] - nu
        nz = D.shape[0] - ny
        B1, B2 = B[:, :nw], B[:, nw:]
        C1, C2 = C[:nz], C[nz:]
        D11, D12 = D[:nz, :nw], D[:nz, nw:]
        D21, D22 = D[nz:, :nw], D[nz:, nw:]
        try:
            M = np.linalg.inv(np.eye(nu) - Dk11 @ D22)
            N = np.linalg.inv(np.eye(ny) - D22 @ Dk11)
        except np.linalg.LinAlgError:
            err(name, "حلقهٔ جبری اتصال تکین است")
        Acl = np.block([
            [A + B2 @ M @ Dk11 @ C2, B2 @ M @ Ck1],
            [Bk1 @ N @ C2, Ak + Bk1 @ D22 @ M @ Ck1]])
        Bcl = np.block([
            [B1 + B2 @ M @ Dk11 @ D21, B2 @ M @ Dk12],
            [Bk1 @ N @ D21, Bk2 + Bk1 @ D22 @ M @ Dk12]])
        Ccl = np.block([
            [C1 + D12 @ M @ Dk11 @ C2, D12 @ M @ Ck1],
            [Dk21 @ N @ C2, Ck2 + Dk21 @ D22 @ M @ Ck1]])
        Dcl = np.block([
            [D11 + D12 @ M @ Dk11 @ D21, D12 @ M @ Dk12],
            [Dk21 @ N @ D21, Dk22 + Dk21 @ D22 @ M @ Dk12]])
        return Acl, Bcl, Ccl, Dcl, ts

    def feedback_ss(name, G, K, sign=-1.0):
        # y = G u, u = sign * K y + w  (sign=-1 negative fb)
        Ks = K if sign > 0 else neg_sys(K)
        # generalized plant: inputs [w; u], outputs [y; y]
        A, B, C, D, ts = G
        p, m = D.shape
        P = (A, np.hstack([np.zeros((A.shape[0], m)), B]),
             np.vstack([C, C]),
             np.block([[np.zeros((p, m)), D],
                       [np.zeros((p, m)), D]]), ts)
        # u = w + Ks y: Kfull inputs y, outputs u, plus w feed
        Ak, Bk, Ck, Dk, _ = Ks
        Kfull = (Ak, Bk, Ck, Dk, ts)
        CL = lft_ss(name, P, Kfull, m, p)
        # CL inputs w, outputs y; but u=w+Ks y not in P:
        # rebuild directly below instead
        return CL

    def feedback_direct(name, G, K, sign=-1.0):
        # closed loop w -> y with u = w + sign*K*y, y = G*u
        A, B, C, D, ts = G
        Ak, Bk, Ck, Dk, _ = K
        check_ts(name, G, K)
        p, m = D.shape
        if Dk.shape != (m, p):
            err(name, "ابعاد G و K برای پس‌خور سازگار نیست")
        try:
            M = np.linalg.inv(np.eye(m) - sign * Dk @ D)
            N = np.linalg.inv(np.eye(p) - sign * D @ Dk)
        except np.linalg.LinAlgError:
            err(name, "حلقهٔ جبری پس‌خور تکین است")
        # u = M (w + sign Ck xk + sign Dk C x)
        Acl = np.block([
            [A + sign * B @ M @ Dk @ C, sign * B @ M @ Ck],
            [Bk @ N @ C, Ak + sign * Bk @ D @ M @ Ck]])
        Bcl = np.vstack([B @ M, Bk @ D @ M])
        Ccl = np.hstack([N @ C, sign * D @ M @ Ck])
        Dcl = D @ M
        return Acl, Bcl, Ccl, Dcl, ts

    def freq_resp(s, w):
        A, B, C, D, ts = s
        if ts > 0:
            z = np.exp(1j * w * ts)
            if A.shape[0] == 0:
                return D.astype(complex)
            return C @ np.linalg.solve(
                z * np.eye(A.shape[0]) - A, B) + D
        if A.shape[0] == 0:
            return D.astype(complex)
        return C @ np.linalg.solve(
            1j * w * np.eye(A.shape[0]) - A, B) + D

    def poles_of(s):
        A = s[0]
        return np.linalg.eigvals(A) if A.shape[0] \
            else np.array([])

    def is_stable(s):
        p = poles_of(s)
        if s[4] > 0:
            return bool(np.all(np.abs(p) < 1))
        return bool(np.all(p.real < 0))

    def hinf_norm(name, s):
        A, B, C, D, ts = s
        if ts > 0:
            # discrete: dense sweep on unit circle + refine
            ws = np.linspace(0, math.pi / ts, 4001)
            vals = [np.linalg.svd(freq_resp(s, w),
                                  compute_uv=False)[0]
                    for w in ws]
            i = int(np.argmax(vals))
            return float(vals[i]), float(ws[i])
        if A.shape[0] and np.any(np.linalg.eigvals(A).real
                                 >= 0):
            return math.inf, float("nan")
        ws = np.concatenate([[0.0], np.logspace(-6, 6, 1200)])
        vals = [np.linalg.svd(freq_resp(s, w),
                              compute_uv=False)[0] for w in ws]
        lo = max(vals + [np.linalg.svd(D, compute_uv=False)[0]
                         if D.size else 0.0])
        w_best = float(ws[int(np.argmax(vals))])

        def has_imag_eig(gam):
            R = gam ** 2 * np.eye(D.shape[1]) - D.T @ D
            try:
                Ri = np.linalg.inv(R)
            except np.linalg.LinAlgError:
                return True
            Abar = A + B @ Ri @ D.T @ C
            Ham = np.block([[Abar, B @ Ri @ B.T],
                            [-C.T @ (np.eye(D.shape[0])
                                     + D @ Ri @ D.T) @ C,
                             -Abar.T]])
            ev = np.linalg.eigvals(Ham)
            scale = max(1.0, np.max(np.abs(ev)))
            return np.any(np.abs(ev.real) < 1e-8 * scale)

        if lo == 0:
            return 0.0, 0.0
        hi = lo * 1.0001 + 1e-12
        while has_imag_eig(hi):
            lo = hi
            hi *= 1.5
            if hi > 1e12:
                err(name, "نرم H∞ همگرا نشد")
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if has_imag_eig(mid):
                lo = mid
            else:
                hi = mid
        optimize = lazy_import("scipy.optimize")
        if w_best > 0:
            res = optimize.minimize_scalar(
                lambda lw: -np.linalg.svd(
                    freq_resp(s, math.exp(lw)),
                    compute_uv=False)[0],
                bounds=(math.log(w_best) - 0.2,
                        math.log(w_best) + 0.2),
                method="bounded")
            w_best = math.exp(res.x)
        return hi, w_best

    def h2_norm(name, s):
        A, B, C, D, ts = s
        if np.any(D != 0):
            return math.inf
        if A.shape[0] == 0:
            return 0.0
        if ts > 0:
            if np.any(np.abs(np.linalg.eigvals(A)) >= 1):
                return math.inf
            linalg = lazy_import("scipy.linalg")
            Q = linalg.solve_discrete_lyapunov(A, B @ B.T)
            return math.sqrt(max(0.0, np.trace(C @ Q @ C.T)))
        if np.any(np.linalg.eigvals(A).real >= 0):
            return math.inf
        linalg = lazy_import("scipy.linalg")
        Q = linalg.solve_continuous_lyapunov(A, -B @ B.T)
        return math.sqrt(max(0.0, np.trace(C @ Q @ C.T)))

    def care(name, A, B, Q, R, S=None):
        linalg = lazy_import("scipy.linalg")
        try:
            if S is None:
                X = linalg.solve_continuous_are(A, B, Q, R)
            else:
                X = linalg.solve_continuous_are(A, B, Q, R, s=S)
        except Exception:
            err(name, "معادلهٔ ریکاتی جواب پایدارساز ندارد")
        return (X + X.T) / 2

    def dare(name, A, B, Q, R, S=None):
        linalg = lazy_import("scipy.linalg")
        try:
            if S is None:
                X = linalg.solve_discrete_are(A, B, Q, R)
            else:
                X = linalg.solve_discrete_are(A, B, Q, R, s=S)
        except Exception:
            err(name, "معادلهٔ ریکاتی گسسته جواب پایدارساز ندارد")
        return (X + X.T) / 2

    # ---------- generalized H-infinity synthesis ----------
    def dgkf(name, P, nmeas, ncont, gamma):
        """Central controller at gamma, or None if infeasible.
        P partition: inputs [w; u], outputs [z; y], D22 = 0.
        General D11/D12/D21 cross terms via the game AREs."""
        A, B, C, D, ts = P
        n = A.shape[0]
        B1, B2 = B[:, :-ncont], B[:, -ncont:]
        C1, C2 = C[:-nmeas], C[-nmeas:]
        D11, D12 = D[:-nmeas, :-ncont], D[:-nmeas, -ncont:]
        D21 = D[-nmeas:, :-ncont]
        nw, nz, nu, ny = B1.shape[1], C1.shape[0], ncont, nmeas
        if gamma <= np.linalg.svd(D11, compute_uv=False)[0] \
                if D11.size else False:
            return None
        M = np.block([[D12.T @ D12, D12.T @ D11],
                      [D11.T @ D12,
                       D11.T @ D11 - gamma ** 2 * np.eye(nw)]])
        N = np.block([[D21 @ D21.T, D21 @ D11.T],
                      [D11 @ D21.T,
                       D11 @ D11.T - gamma ** 2 * np.eye(nz)]])
        linalg = lazy_import("scipy.linalg")
        try:
            X = linalg.solve_continuous_are(
                A, np.hstack([B2, B1]), C1.T @ C1, M,
                s=np.hstack([C1.T @ D12, C1.T @ D11]))
            Y = linalg.solve_continuous_are(
                A.T, np.hstack([C2.T, C1.T]), B1 @ B1.T, N,
                s=np.hstack([B1 @ D21.T, B1 @ D11.T]))
        except Exception:
            return None
        X = (X + X.T) / 2
        Y = (Y + Y.T) / 2
        if not (np.all(np.isfinite(X))
                and np.all(np.isfinite(Y))):
            return None
        tol = 1e-7 * (1 + np.max(np.abs(X))
                      + np.max(np.abs(Y)))
        if n and (np.min(np.linalg.eigvalsh(X)) < -tol
                  or np.min(np.linalg.eigvalsh(Y)) < -tol):
            return None
        rho = float(np.max(np.abs(np.linalg.eigvals(X @ Y)))) \
            if n else 0.0
        if rho >= gamma ** 2 * (1 - 1e-9):
            return None
        try:
            FG = -np.linalg.solve(
                M, np.vstack([B2.T @ X + D12.T @ C1,
                              B1.T @ X + D11.T @ C1]))
            LL = -np.hstack([Y @ C2.T + B1 @ D21.T,
                             Y @ C1.T + B1 @ D11.T]) \
                @ np.linalg.inv(N)
            Z = np.linalg.inv(np.eye(n) - Y @ X / gamma ** 2) \
                if n else np.zeros((0, 0))
        except np.linalg.LinAlgError:
            return None
        F, Fw = FG[:nu], FG[nu:]
        L = LL[:, :ny]
        AK = A + B2 @ F + B1 @ Fw + Z @ L @ (C2 + D21 @ Fw) \
            if n else np.zeros((0, 0))
        BK = -Z @ L if n else np.zeros((0, ny))
        K = (AK, BK, F, np.zeros((nu, ny)), ts)
        return K, X, Y, rho

    def synth_options(name, rest):
        opts = {"Method": "ric", "RelTol": 0.001,
                "Display": "off", "Regularize": "on",
                "Scaling": "on"}
        gam_try = None
        gam_range = None
        for v in rest:
            if getattr(v, "fields", None) is not None:
                row = v.data[0][0]
                for k in opts:
                    if k in row:
                        val = row[k]
                        if text_of(val) is not None:
                            opts[k] = text_arg(name, val, k)
                        else:
                            opts[k] = float(np.asarray(
                                val, float).ravel()[0])
            elif text_of(v) is not None:
                err(name, "گزینهٔ رشته‌ای شناخته نیست؛ "
                          "hinfsynOptions به کار ببر")
            else:
                a = arr(name, v, "gamTry/gamRange").ravel()
                if a.size == 1:
                    gam_try = float(a[0])
                elif a.size == 2:
                    gam_range = (float(a[0]), float(a[1]))
                else:
                    err(name, "gamTry اسکالر یا gamRange "
                              "دوبردار باشد")
        return opts, gam_try, gam_range

    def synth_hinf(name, P, nmeas, ncont, opts=None,
                   gam_try=None, gam_range=None):
        """Returns (K, CL, gamma, info_dict) or
        (None, None, inf, info) when gam_try infeasible."""
        if opts is None:
            opts = {"Method": "ric", "RelTol": 0.001,
                    "Display": "off", "Regularize": "on",
                    "Scaling": "on"}
        A, B, C, D, ts = P
        if ts > 0:
            err(name, "سنتز H∞ گسسته در این گام نیست "
                      "(باقی‌ماندهٔ D8)")
        nout_, nin_ = D.shape
        if not (0 < nmeas <= nout_ and 0 < ncont <= nin_):
            err(name, "nmeas و ncont در ابعاد گیاه باشند")
        B1, B2 = B[:, :-ncont], B[:, -ncont:]
        C1, C2 = C[:-nmeas], C[-nmeas:]
        D11, D12 = D[:-nmeas, :-ncont], D[:-nmeas, -ncont:]
        D21, D22 = D[-nmeas:, :-ncont], D[-nmeas:, -ncont:]
        regularize = str(opts.get("Regularize", "on")) \
            .lower() != "off"
        # rank regularization: eps*u rows in z, eps*w noise in y
        eps = 1e-4
        Pr = P
        nmeas_r = nmeas
        if np.linalg.matrix_rank(D12) < ncont:
            if not regularize:
                err(name, "D12 رتبهٔ ستونی کامل ندارد و "
                          "Regularize خاموش است")
            A_, B_, C_, D_, _ = Pr
            nz_ = D_.shape[0] - nmeas_r
            C_ = np.vstack([C_[:nz_],
                            np.zeros((ncont, A_.shape[0])),
                            C_[nz_:]])
            D_ = np.vstack([D_[:nz_],
                            np.hstack([np.zeros(
                                (ncont, D_.shape[1] - ncont)),
                                eps * np.eye(ncont)]),
                            D_[nz_:]])
            Pr = (A_, B_, C_, D_, ts)
        if np.linalg.matrix_rank(D21) < nmeas:
            if not regularize:
                err(name, "D21 رتبهٔ سطری کامل ندارد و "
                          "Regularize خاموش است")
            A_, B_, C_, D_, _ = Pr
            nw_ = D_.shape[1] - ncont
            B_ = np.hstack([B_[:, :nw_],
                            np.zeros((A_.shape[0], nmeas)),
                            B_[:, nw_:]])
            D_ = np.block([
                [D_[:-nmeas_r, :nw_],
                 np.zeros((D_.shape[0] - nmeas_r, nmeas)),
                 D_[:-nmeas_r, nw_:]],
                [D_[-nmeas_r:, :nw_], eps * np.eye(nmeas),
                 D_[-nmeas_r:, nw_:]]])
            Pr = (A_, B_, C_, D_, ts)
        # D22 shift: synthesize for yhat = y - D22 u
        D22r = Pr[3][-nmeas:, -ncont:]
        P0 = (Pr[0], Pr[1], Pr[2],
              np.block([[Pr[3][:-nmeas, :]],
                        [Pr[3][-nmeas:, :-ncont],
                         np.zeros_like(D22r)]]), ts)
        # optional state balancing (similarity; K unchanged)
        if str(opts.get("Scaling", "on")).lower() != "off" \
                and P0[0].shape[0] and is_stable(P0):
            try:
                linalg = lazy_import("scipy.linalg")
                Wc = linalg.solve_continuous_lyapunov(
                    P0[0], -P0[1] @ P0[1].T)
                Wo = linalg.solve_continuous_lyapunov(
                    P0[0].T, -P0[2].T @ P0[2])
                d = np.sqrt(np.maximum(
                    np.diag(Wo) / np.maximum(np.diag(Wc),
                                             1e-300), 1e-300))
                d = np.clip(d, 1e-6, 1e6)
                Ti = np.diag(1.0 / d)
                T = np.diag(d)
                P0 = (Ti @ P0[0] @ T, Ti @ P0[1],
                      P0[2] @ T, P0[3], ts)
            except Exception:
                pass

        def feas(g):
            return dgkf(name, P0, nmeas, ncont, g)

        reltol = float(np.asarray(opts.get("RelTol", 0.001), dtype=float).ravel()[0])
        lo = 0.0
        if gam_range is not None:
            lo = max(0.0, gam_range[0])
            hi = gam_range[1]
            if not np.isfinite(hi):
                hi = max(1.0, lo * 2)
                while feas(hi) is None:
                    hi *= 2
                    if hi > 1e10:
                        err(name, "برای هیچ gammaای جواب "
                                  "پایدارساز یافت نشد")
            elif feas(hi) is None:
                return None, None, math.inf, {"gopt": hi}
        else:
            hi = 1.0
            while feas(hi) is None:
                hi *= 2
                if hi > 1e10:
                    err(name, "برای هیچ gammaای جواب "
                              "پایدارساز یافت نشد؛ "
                              "پایدارپذیری و آشکارپذیری را "
                              "بررسی کن")
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if feas(mid) is None:
                lo = mid
            else:
                hi = mid
            if hi - lo < 1e-10 * max(1.0, hi):
                break
        gopt = hi
        if gam_try is not None:
            if feas(gam_try) is None:
                return None, None, math.inf, {"gopt": gopt}
            g_target = gam_try
        else:
            g_target = gopt * (1 + max(reltol, 1e-6))
        got = feas(g_target)
        if got is None:
            got = feas(gopt * 1.01)
            g_target = gopt * 1.01
        Kp, X, Y, rho = got
        Ak, Bk, Ck, Dk, _ = Kp
        try:
            Mrec = np.linalg.inv(np.eye(ncont) + Dk @ D22r)
        except np.linalg.LinAlgError:
            err(name, "حلقهٔ جبری D22 تکین است")
        K = (Ak - Bk @ D22r @ Mrec @ Ck,
             Bk - Bk @ D22r @ Mrec @ Dk,
             Mrec @ Ck, Mrec @ Dk, ts)
        CL = lft_ss(name, P, K, ncont, nmeas)
        if not is_stable(CL):
            err(name, "حلقهٔ بسته پایدار نشد؛ بزرگ‌ترین قطب "
                      f"{np.max(poles_of(CL).real):.6g}")
        gamma, _w = hinf_norm(name, CL)
        info = {"X": X, "Y": Y, "gopt": gopt,
                "gamma": gamma, "rhoXY": rho}
        if str(opts.get("Display", "off")).lower() == "on":
            print(f"{name}: gamma = {gamma:.6g} "
                  f"(gopt = {gopt:.6g})")
        return K, CL, gamma, info

    def partition(name, P, row, args):
        nout_, nin_ = dims(P)
        nmeas = ncont = None
        rest = []
        for v in args:
            if text_of(v) is not None or \
                    getattr(v, "fields", None) is not None:
                rest.append(v)
            else:
                val = arr(name, v, "nmeas/ncont")
                if val.size == 1 and nmeas is None:
                    nmeas = int(val.ravel()[0])
                elif val.size == 1 and ncont is None:
                    ncont = int(val.ravel()[0])
                else:
                    rest.append(v)
        if nmeas is None or ncont is None:
            ig = row.get("InputGroup")
            og = row.get("OutputGroup")
            if ig is not None and og is not None:
                igd = ig.data[0][0]
                ogd = og.data[0][0]
                if ncont is None and "U2" in igd:
                    ncont = int(np.asarray(igd["U2"]).size)
                if nmeas is None and "Y2" in ogd:
                    nmeas = int(np.asarray(ogd["Y2"]).size)
        if nmeas is None or ncont is None:
            err(name, "nmeas و ncont یا گروه‌های mktito و "
                      "augw لازم است")
        if not 0 < nmeas <= nout_ or not 0 < ncont <= nin_:
            err(name, "nmeas و ncont در ابعاد گیاه باشند")
        return nmeas, ncont, rest

    def group_fields(nmeas, ncont, nout_, nin_):
        ig = struct({"U1": np.arange(1, nin_ - ncont + 1)
                     .reshape(1, -1).astype(float),
                     "U2": np.arange(nin_ - ncont + 1,
                                     nin_ + 1)
                     .reshape(1, -1).astype(float)})
        og = struct({"Y1": np.arange(1, nout_ - nmeas + 1)
                     .reshape(1, -1).astype(float),
                     "Y2": np.arange(nout_ - nmeas + 1,
                                     nout_ + 1)
                     .reshape(1, -1).astype(float)})
        return {"InputGroup": ig, "OutputGroup": og}

    def weight_sys(name, v, size, ts, what):
        if v is None:
            return None
        if isinstance(v, tuple) and len(v) == 5:
            W = v
        elif is_empty(v):
            return None
        else:
            W = sys_of(name, v, what)
        if W[4] == 0 and ts > 0 and W[0].shape[0] == 0:
            W = W[0], W[1], W[2], W[3], ts
        if W[4] != ts:
            err(name, f"Ts {what} با گیاه برابر باشد")
        if dims(W) == (1, 1) and size > 1:
            return block_diag_sys(name, W, size)
        if dims(W) != (size, size):
            err(name, f"{what} مربعی {size} در {size} یا "
                      "SISO باشد")
        return W

    def augw_ss(name, G, W1, W2, W3):
        p, m = dims(G)
        ts = G[4]
        W1 = weight_sys(name, W1, p, ts, "W1")
        W2 = weight_sys(name, W2, m, ts, "W2")
        W3 = weight_sys(name, W3, p, ts, "W3")
        Ag, Bg, Cg, Dg, _ = G
        weights = [("W1", W1), ("W2", W2), ("W3", W3)]
        present = [(k, w) for k, w in weights if w is not None]
        ns = [Ag.shape[0]] + [w[0].shape[0] for _, w in present]
        n = sum(ns)
        offsets = np.cumsum([0] + ns)
        A = np.zeros((n, n))
        B = np.zeros((n, p + m))
        A[:ns[0], :ns[0]] = Ag
        B[:ns[0], p:] = Bg
        rows = []
        for (kind, W), off, nw in zip(present, offsets[1:],
                                      ns[1:]):
            Aw, Bw, Cw, Dw, _ = W
            A[off:off + nw, off:off + nw] = Aw
            if kind == "W1":
                A[off:off + nw, :ns[0]] = -Bw @ Cg
                B[off:off + nw, :p] = Bw
                B[off:off + nw, p:] = -Bw @ Dg
                crow = np.zeros((Dw.shape[0], n))
                crow[:, :ns[0]] = -Dw @ Cg
                crow[:, off:off + nw] = Cw
                drow = np.hstack([Dw, -Dw @ Dg])
            elif kind == "W2":
                B[off:off + nw, p:] = Bw
                crow = np.zeros((Dw.shape[0], n))
                crow[:, off:off + nw] = Cw
                drow = np.hstack([np.zeros((Dw.shape[0], p)),
                                  Dw])
            else:
                A[off:off + nw, :ns[0]] = Bw @ Cg
                B[off:off + nw, p:] = Bw @ Dg
                crow = np.zeros((Dw.shape[0], n))
                crow[:, :ns[0]] = Dw @ Cg
                crow[:, off:off + nw] = Cw
                drow = np.hstack([np.zeros((Dw.shape[0], p)),
                                  Dw @ Dg])
            rows.append((crow, drow))
        crow = np.zeros((p, n))
        crow[:, :ns[0]] = -Cg
        rows.append((crow, np.hstack([np.eye(p), -Dg])))
        C = np.vstack([r[0] for r in rows])
        D = np.vstack([r[1] for r in rows])
        return (A, B, C, D, ts), p, m

    # ---------- D1: mixsyn / hinfsyn system form ----------
    def hinfsyn605(it, a):
        name = "hinfsyn"
        # matrix form A,B1,B2,C1,C2,D12,D21 delegates to ORIG
        if len(a) == 7 and all(
                getattr(v, "fields", None) is None for v in a):
            return call_orig(name, it, a, nout(it))
        need(name, a, 1, 6)
        if is_uncertain(a[0]) or is_tunable(a[0]):
            err(name, "hinfsyn برای گیاه نامطمئن نیست؛ "
                      "dksyn یا musyn به کار ببر")
        P, row = parse_sys(name, a[0], "P")
        nmeas, ncont, rest = partition(name, P, row, a[1:])
        opts, gam_try, gam_range = synth_options(name, rest)
        K, CL, gamma, info = synth_hinf(
            name, P, nmeas, ncont, opts, gam_try, gam_range)
        if K is None:
            return multi_out(it, [np.zeros((0, 0)),
                                  np.zeros((0, 0)),
                                  np.array([[math.inf]]),
                                  struct({"gopt": np.array(
                                      [[info["gopt"]]])})])
        info_s = struct({
            "X": info["X"], "Y": info["Y"],
            "gopt": np.array([[info["gopt"]]]),
            "gamma": np.array([[gamma]])})
        return multi_out(it, [make_sys(K), make_sys(CL),
                              np.array([[gamma]]), info_s])

    def mixsyn(it, a):
        name = "mixsyn"
        need(name, a, 1, 7)
        if is_uncertain(a[0]) or is_tunable(a[0]):
            err(name, "mixsyn گیاه نامطمئن را با مقدار "
                      "اسمی می‌گیرد؛ نخست NominalValue را "
                      "بردار")
        G = sys_of(name, a[0], "G")
        W = [a[i] if len(a) > i else None for i in (1, 2, 3)]
        P, p, m = augw_ss(name, G, W[0], W[1], W[2])
        opts, gam_try, gam_range = synth_options(name, a[4:])
        K, CL, gamma, info = synth_hinf(
            name, P, p, m, opts, gam_try, gam_range)
        if K is None:
            return multi_out(it, [np.zeros((0, 0)),
                                  np.zeros((0, 0)),
                                  np.array([[math.inf]]),
                                  struct({"gopt": np.array(
                                      [[info["gopt"]]])})])
        info_s = struct({
            "X": info["X"], "Y": info["Y"],
            "gopt": np.array([[info["gopt"]]]),
            "gamma": np.array([[gamma]])})
        return multi_out(it, [make_sys(K), make_sys(CL),
                              np.array([[gamma]]), info_s])

    # ---------- D2: ncfsyn / loopsyn ----------
    def ncf_plant(name, Gs):
        # generalized plant with lft(P,Ks) =
        # [I; Gs] (I-Ks Gs)^-1 [I, -Ks]; inputs [w1;w2;u],
        # outputs [z1;z2;y]
        A, B, C, D, ts = Gs
        p, m = D.shape
        n = A.shape[0]
        Bm = np.block([[B, np.zeros((n, p)), B]])
        Cm = np.vstack([np.zeros((m, n)), C, C])
        Dm = np.block([[np.eye(m), np.zeros((m, p)),
                        np.eye(m)],
                       [D, np.zeros((p, p)), D],
                       [D, -np.eye(p), D]])
        return A, Bm, Cm, Dm, ts

    def ncfsyn_core(name, Gs, tol):
        P = ncf_plant(name, Gs)
        p, m = dims(Gs)
        opts = {"Method": "ric", "RelTol": tol,
                "Display": "off", "Regularize": "on",
                "Scaling": "on"}
        Ks, CL, gamma, info = synth_hinf(name, P, p, m, opts)
        return Ks, CL, gamma, info["gopt"]

    def ncfsyn(it, a):
        name = "ncfsyn"
        need(name, a, 1, 4)
        G = sys_of(name, a[0], "G")
        p, m = dims(G)
        ts = G[4]
        W1 = weight_sys(name, a[1], m, ts, "W1") \
            if len(a) >= 2 else None
        W2 = weight_sys(name, a[2], p, ts, "W2") \
            if len(a) >= 3 else None
        tol = scalar(name, a[3], "tol") if len(a) == 4 \
            else 1e-3
        if tol <= 0:
            err(name, "tol مثبت باشد")
        if W1 is None:
            W1 = eye_sys(m, ts)
        if W2 is None:
            W2 = eye_sys(p, ts)
        Gs = series(name, W2, series(name, G, W1))
        Ks, CL, gamma, gopt = ncfsyn_core(name, Gs, tol)
        K = series(name, W1, series(name, Ks, W2))
        info = struct({
            "gopt": np.array([[gopt]]),
            "emax": np.array([[1.0 / gopt]]),
            "Gs": make_sys(Gs), "Ks": make_sys(Ks)})
        return multi_out(it, [make_sys(K), make_sys(CL),
                              np.array([[gamma]]), info])

    def loopsyn(it, a):
        name = "loopsyn"
        need(name, a, 2, 4)
        G = sys_of(name, a[0], "G")
        Gd = sys_of(name, a[1], "Gd")
        p, m = dims(G)
        if dims(Gd) != (p, p):
            err(name, "Gd مربعی هم‌اندازهٔ خروجی G باشد")
        alpha = 0.5
        order = None
        for v in a[2:]:
            val = scalar(name, v, "alpha/order")
            if 0.0 <= val <= 1.0 and alpha == 0.5 \
                    and order is None and val != int(val) \
                    or val in (0.0, 1.0):
                alpha = val
            elif val == int(val) and val > 0:
                order = int(val)
            else:
                alpha = val
        if not 0.0 <= alpha <= 1.0:
            err(name, "alpha در [0,1] باشد")
        ts = G[4]
        # performance plant: mixed-sensitivity stack with
        # sensitivity weight set by the Gd crossover wc:
        # W1=(s/2+wc)/(s+0.01wc), z=[W1 e; 0.01 u], y=e.
        # (Exact MATLAB loopsyn weight factorization is a
        # labelled remainder; see compat605-fa.md.)
        ws_scan = np.logspace(-5, 5, 800)
        wc = 1.0
        prev = None
        for w in ws_scan:
            sv = np.linalg.svd(freq_resp(Gd, w),
                               compute_uv=False)[-1]
            if prev is not None and (prev[1] - 1) * (sv - 1) < 0:
                wc = float(w)
                break
            prev = (w, sv)
        signal = lazy_import("scipy.signal")
        Aw, Bw, Cw, Dw = signal.tf2ss(
            np.array([0.5, wc]), np.array([1.0, 0.01 * wc]))
        W1 = (np.asarray(Aw, float), np.asarray(Bw, float),
              np.asarray(Cw, float), np.asarray(Dw, float),
              ts)
        if p > 1:
            W1 = block_diag_sys(name, W1, p)
        W2 = static_sys(0.01 * np.eye(m), ts)
        Pp, _p, _m = augw_ss(name, G, W1, W2, None)
        # robustness plant: lft = [I;G](I+KG)^-1[I,K],
        # gamma_r = 1/b(G,K); Ks=-K in ncf_plant form
        Pr = ncf_plant(name, G)
        # sign flip measurement and w2 so controller is K
        # (negative feedback): y -> -y gives u=K(-y_ncf)
        A_, B_, C_, D_, _ = Pr
        C_ = C_.copy()
        D_ = D_.copy()
        C_[-p:] *= -1
        D_[-p:] *= -1
        Pr = (A_, B_, C_, D_, ts)

        def perf_gamma(K):
            CLp = lft_ss(name, Pp, K, m, p)
            return hinf_norm(name, CLp)[0], CLp

        def rob_gamma(K):
            CLr = lft_ss(name, Pr, K, m, p)
            return hinf_norm(name, CLr)[0]

        if alpha == 0.0:
            K, CL, gamma, info = synth_hinf(name, Pp, p, m)
            lam = 0.0
        elif alpha == 1.0:
            Ks, _CL, _g, gopt_r = ncfsyn_core(name, G, 1e-3)
            K = neg_sys(Ks)
            gamma, CL = perf_gamma(K)
            lam = math.inf
        else:
            # max robustness (ncfsyn gopt on G) sets the cap
            _Ks, _CL, _g, gopt_r = ncfsyn_core(name, G, 1e-3)
            cap = gopt_r / alpha
            # stacked plant [z_p; lam z_r], bisect lam so
            # rob_gamma(K) <= cap with perf as small as
            # the stack allows
            def stacked(lam_):
                # Single measurement y_m = -G u + w2 (the
                # robustness-plant measurement); perf error
                # e = w_p - G u. Inputs [w_p; w1; w2; u],
                # outputs [z_p; lam z_r; y_m] with
                # z_p=[W1 e; 0.01 u], z_r=[u+w1; G(u+w1)].
                Ag, Bg, Cg, Dg, _ = G
                Aw, Bw, Cw, Dw, _ = W1
                ng, nw_ = Ag.shape[0], Aw.shape[0]
                n = ng + nw_
                A = np.block([[Ag, np.zeros((ng, nw_))],
                              [-Bw @ Cg, Aw]])
                # input cols [w_p(p), w1(m), w2(p), u(m)]
                B = np.block([
                    [np.zeros((ng, p)), np.zeros((ng, m)),
                     np.zeros((ng, p)), Bg],
                    [Bw, np.zeros((nw_, m)),
                     np.zeros((nw_, p)), -Bw @ Dg]])
                zp = Dw.shape[0] + m
                zr = m + p
                C = np.zeros((zp + zr + p, n))
                D = np.zeros((zp + zr + p, p + m + p + m))
                # z_p1 = Cw xw + Dw e, e=-Cg x -Dg u + w_p
                C[:Dw.shape[0], :ng] = -Dw @ Cg
                C[:Dw.shape[0], ng:] = Cw
                D[:Dw.shape[0], :p] = Dw
                D[:Dw.shape[0], p + m + p:] = -Dw @ Dg
                # z_p2 = 0.01 u
                D[Dw.shape[0]:zp, p + m + p:] = 0.01 * np.eye(m)
                # z_r1 = lam (u + w1)
                D[zp:zp + m, p:p + m] = lam_ * np.eye(m)
                D[zp:zp + m, p + m + p:] = lam_ * np.eye(m)
                # z_r2 = lam (Cg x + Dg u + Dg w1)
                C[zp + m:zp + zr, :ng] = lam_ * Cg
                D[zp + m:zp + zr, p:p + m] = lam_ * Dg
                D[zp + m:zp + zr, p + m + p:] = lam_ * Dg
                # y_m = -Cg x - Dg u + w2
                C[zp + zr:, :ng] = -Cg
                D[zp + zr:, p + m:p + m + p] = np.eye(p)
                D[zp + zr:, p + m + p:] = -Dg
                return A, B, C, D, ts

            def solve_lam(lam_):
                Ps = stacked(lam_)
                K_, _CL, _g, _i = synth_hinf(name, Ps, p, m)
                return K_

            K_lo = solve_lam(0.0)
            if rob_gamma(K_lo) <= cap:
                K = K_lo
                lam = 0.0
            else:
                lo_l, hi_l = 0.0, 1.0
                K_hi = solve_lam(hi_l)
                while rob_gamma(K_hi) > cap and hi_l < 1e6:
                    lo_l = hi_l
                    hi_l *= 4
                    K_hi = solve_lam(hi_l)
                for _ in range(14):
                    mid = math.sqrt(max(lo_l, 1e-12) * hi_l) \
                        if lo_l > 0 else hi_l / 4
                    K_mid = solve_lam(mid)
                    if rob_gamma(K_mid) > cap:
                        lo_l = mid
                    else:
                        hi_l = mid
                        K_hi = K_mid
                K = K_hi
                lam = hi_l
            gamma, CL = perf_gamma(K)
        if order is not None and K[0].shape[0] > order:
            K = balanced_truncate(name, K, order)[0]
            gamma, CL = perf_gamma(K)
        b = 1.0 / rob_gamma(K)
        info = struct({
            "alpha": np.array([[alpha]]),
            "gamma": np.array([[gamma]]),
            "RobustnessMargin": np.array([[b]]),
            "lambda": np.array([[lam]])})
        return multi_out(it, [make_sys(K), make_sys(CL),
                              np.array([[gamma]]), info])

    def balanced_truncate(name, s, order):
        A, B, C, D, ts = s
        n = A.shape[0]
        if order >= n:
            return s, np.array([])
        if ts > 0:
            linalg = lazy_import("scipy.linalg")
            Wc = linalg.solve_discrete_lyapunov(A, B @ B.T)
            Wo = linalg.solve_discrete_lyapunov(A.T, C.T @ C)
        else:
            linalg = lazy_import("scipy.linalg")
            Wc = linalg.solve_continuous_lyapunov(A, -B @ B.T)
            Wo = linalg.solve_continuous_lyapunov(
                A.T, -C.T @ C)
        ev, V = np.linalg.eigh((Wc + Wc.T) / 2)
        ev = np.maximum(ev, 0)
        Lc = V @ np.diag(np.sqrt(ev)) @ V.T
        Mm = Lc @ Wo @ Lc
        ev2, U = np.linalg.eigh((Mm + Mm.T) / 2)
        idx = np.argsort(ev2)[::-1]
        ev2 = np.maximum(ev2[idx], 0)
        U = U[:, idx]
        hsv = np.sqrt(ev2)
        keep = order
        if np.any(hsv[:keep] <= 0):
            err(name, "مرتبهٔ کاهش‌یافته با مقادیر تکین "
                      "هانکل صفر سازگار نیست")
        T = Lc @ U[:, :keep] @ np.diag(hsv[:keep] ** -0.5)
        Ti = np.diag(hsv[:keep] ** -0.5) @ U[:, :keep].T \
            @ np.linalg.inv(Lc)
        return (Ti @ A @ T, Ti @ B, C @ T, D, ts), hsv

    # ---------- coprime factorizations ----------
    def rncf_ss(name, s):
        A, B, C, D, ts = s
        if ts > 0:
            R = np.eye(D.shape[1]) + D.T @ D
            X = dare(name, A, B, C.T @ C, R, S=C.T @ D)
            F = -np.linalg.solve(R + B.T @ X @ B,
                                 B.T @ X @ A + D.T @ C)
            Acl = A + B @ F
            S = R + B.T @ X @ B
            ev, V = np.linalg.eigh((S + S.T) / 2)
            Sinv_sqrt = V @ np.diag(ev ** -0.5) @ V.T
            Mr = Acl, B @ Sinv_sqrt, F, Sinv_sqrt, ts
            Nr = Acl, B @ Sinv_sqrt, C + D @ F, D @ Sinv_sqrt, ts
            return vcat(name, Mr, Nr), Mr, Nr
        R = np.eye(D.shape[1]) + D.T @ D
        Ri = np.linalg.inv(R)
        X = care(name, A - B @ Ri @ D.T @ C, B,
                 C.T @ C - C.T @ D @ Ri @ D.T @ C, R)
        F = -Ri @ (B.T @ X + D.T @ C)
        Acl = A + B @ F
        ev, V = np.linalg.eigh(R)
        S = V @ np.diag(ev ** -0.5) @ V.T
        Mr = Acl, B @ S, F, S, ts
        Nr = Acl, B @ S, C + D @ F, D @ S, ts
        return vcat(name, Mr, Nr), Mr, Nr

    def lncf_ss(name, s):
        A, B, C, D, ts = s
        if ts > 0:
            Sm = np.eye(D.shape[0]) + D @ D.T
            Y = dare(name, A.T, C.T, B @ B.T, Sm, S=B @ D.T)
            Hm = -np.linalg.solve(
                (Sm + C @ Y @ C.T).T,
                (A @ Y @ C.T + B @ D.T).T).T
            Acl = A + Hm @ C
            S = Sm + C @ Y @ C.T
            ev, V = np.linalg.eigh((S + S.T) / 2)
            Sinv_sqrt = V @ np.diag(ev ** -0.5) @ V.T
            Ml = Acl, Hm, Sinv_sqrt @ C, Sinv_sqrt, ts
            Nl = Acl, B + Hm @ D, Sinv_sqrt @ C, \
                Sinv_sqrt @ D, ts
            return hcat(name, Ml, Nl), Ml, Nl
        Sm = np.eye(D.shape[0]) + D @ D.T
        Si = np.linalg.inv(Sm)
        Y = care(name, (A - B @ D.T @ Si @ C).T, C.T,
                 B @ B.T - B @ D.T @ Si @ D @ B.T, Sm)
        Hm = -(Y @ C.T + B @ D.T) @ Si
        Acl = A + Hm @ C
        ev, V = np.linalg.eigh(Sm)
        S = V @ np.diag(ev ** -0.5) @ V.T
        Ml = Acl, Hm, S @ C, S, ts
        Nl = Acl, B + Hm @ D, S @ C, S @ D, ts
        return hcat(name, Ml, Nl), Ml, Nl

    def lncf605(it, a):
        name = "lncf"
        need(name, a, 1, 1)
        s = sys_of(name, a[0], "sys")
        if s[4] == 0:
            return call_orig(name, it, a, nout(it))
        fact, Ml, Nl = lncf_ss(name, s)
        return multi_out(it, [make_sys(fact), make_sys(Ml),
                              make_sys(Nl)])

    def rncf605(it, a):
        name = "rncf"
        need(name, a, 1, 1)
        s = sys_of(name, a[0], "sys")
        if s[4] == 0:
            return call_orig(name, it, a, nout(it))
        fact, Mr, Nr = rncf_ss(name, s)
        return multi_out(it, [make_sys(fact), make_sys(Mr),
                              make_sys(Nr)])

    # ---------- D6: gapmetric ----------
    def gapmetric(it, a):
        name = "gapmetric"
        need(name, a, 2, 3)
        P1 = sys_of(name, a[0], "P1")
        P2 = sys_of(name, a[1], "P2")
        if dims(P1) != dims(P2):
            err(name, "P1 و P2 ابعاد ورودی و خروجی برابر "
                      "داشته باشند")
        if P1[4] != P2[4]:
            err(name, "Ts دو سامانه برابر باشد")
        tol = scalar(name, a[2], "tol") if len(a) == 3 \
            else 1e-3
        if tol <= 0:
            err(name, "tol مثبت باشد")
        # directed gaps via normalized coprime factors
        _f1, Mr1, Nr1 = rncf_ss(name, P1)
        _f2, Mr2, Nr2 = rncf_ss(name, P2)
        _g1, Ml1, Nl1 = lncf_ss(name, P1)
        _g2, Ml2, Nl2 = lncf_ss(name, P2)
        G1 = vcat(name, Mr1, Nr1)
        G2 = vcat(name, Mr2, Nr2)
        ann2 = hcat(name, neg_sys(Nl2), Ml2)
        ann1 = hcat(name, neg_sys(Nl1), Ml1)
        d12 = hinf_norm(name, series(name, ann2, G1))[0]
        d21 = hinf_norm(name, series(name, ann1, G2))[0]
        gap = min(1.0, max(d12, d21))
        # nu-gap: peak chordal distance + winding condition
        def kappa(w):
            g1 = freq_resp(P1, w)
            g2 = freq_resp(P2, w)
            p, m = g1.shape
            A1 = np.eye(m) + g1.conj().T @ g1
            A2 = np.eye(p) + g2 @ g2.conj().T
            ev1, V1 = np.linalg.eigh(A1)
            ev2, V2 = np.linalg.eigh(A2)
            L = V2 @ np.diag(ev2 ** -0.5) @ V2.conj().T
            R = V1 @ np.diag(ev1 ** -0.5) @ V1.conj().T
            return np.linalg.svd(L @ (g2 - g1) @ R,
                                 compute_uv=False)[0]

        if P1[4] > 0:
            ws = np.linspace(0, math.pi / P1[4], 2001)
        else:
            ws = np.concatenate([[0.0],
                                 np.logspace(-7, 7, 3000)])
        vals = []
        for w in ws:
            try:
                vals.append(kappa(w))
            except np.linalg.LinAlgError:
                vals.append(1.0)
        i = int(np.argmax(vals))
        nugap = float(vals[i])
        optimize = lazy_import("scipy.optimize")
        if 0 < i < len(ws) - 1 and ws[i] > 0:
            if P1[4] > 0:
                res = optimize.minimize_scalar(
                    lambda w: -kappa(w),
                    bounds=(ws[i - 1], ws[i + 1]),
                    method="bounded")
                nugap = max(nugap, -res.fun)
            else:
                res = optimize.minimize_scalar(
                    lambda lw: -kappa(math.exp(lw)),
                    bounds=(math.log(ws[i - 1]),
                            math.log(ws[i + 1])),
                    method="bounded")
                nugap = max(nugap, -res.fun)
        # winding condition:
        # wno(det(I+P2* P1)) + eta(P1) - eta(P2) == 0
        def eta(s):
            p = poles_of(s)
            if s[4] > 0:
                return int(np.sum(np.abs(p) > 1))
            return int(np.sum(p.real > 0))

        if P1[4] > 0:
            wgrid = np.linspace(0, 2 * math.pi / P1[4], 4001)
        else:
            wgrid = np.concatenate(
                [-np.logspace(7, -7, 2000),
                 np.logspace(-7, 7, 2000)])
        phases = []
        for w in wgrid:
            try:
                g1 = freq_resp(P1, w)
                g2 = freq_resp(P2, w)
                det = np.linalg.det(
                    np.eye(g1.shape[1]) + g1.conj().T @ g2)
                phases.append(np.angle(det))
            except np.linalg.LinAlgError:
                phases.append(phases[-1] if phases else 0.0)
        total = np.sum(np.diff(np.unwrap(phases)))
        wno = int(round(total / (2 * math.pi)))
        if wno + eta(P1) - eta(P2) != 0:
            nugap = 1.0
        nugap = min(1.0, nugap, gap) if nugap < 1.0 else 1.0
        return multi_out(it, [np.array([[gap]]),
                              np.array([[nugap]])])

    # ---------- structured singular value bounds ----------
    # block spec: list of dicts {kind: 'complex'|'real'|'full',
    # rows, cols, name}; Delta = blkdiag, repeated scalar
    # blocks have rows==cols and kind real/complex with
    # 'repeat' = size; full block rows x cols.
    def mu_bounds(Mm, blocks, seed=0):
        """(ub, lb, Delta_lb) for mu_Delta(Mm),
        det(I-Mm Delta)=0 convention."""
        Mm = np.asarray(Mm, dtype=complex)
        if Mm.size == 0 or not blocks:
            return 0.0, 0.0, np.zeros_like(Mm.T), \
                np.zeros(len(blocks)), 0.0
        if len(blocks) == 1 and blocks[0]["kind"] in (
                "full", "complex"):
            # mu = sigma_max for one full/complex block
            # (repeated complex scalar: mu = rho bound via
            # D=I is exact only for rows=cols=1; fall
            # through otherwise)
            if blocks[0]["kind"] == "full" or (
                    blocks[0]["rows"] == 1
                    and blocks[0]["cols"] == 1):
                U, sv, Vh = np.linalg.svd(Mm)
                mu = float(sv[0]) if sv.size else 0.0
                delta = np.outer(Vh[0].conj(), U[:, 0].conj()) \
                    if mu > 0 else np.zeros_like(Mm.T)
                return mu, mu, delta, np.zeros(1), complex(mu)
        # row/col offsets: Delta is (sum cols) x (sum rows)?
        # M: z -> w? Convention: w = M z, z = Delta w,
        # Delta block i: rows_i x cols_i, M is
        # (sum cols_i) x (sum rows_i)?? Standard mussv:
        # M square-ish, Delta diag blocks, det(I-M Delta).
        # Here blocks give Delta dims (r_i, c_i); M dims
        # (sum c_i) x (sum r_i).
        optimize = lazy_import("scipy.optimize")
        # ----- upper bound: D scaling -----
        # D = blkdiag(d_i I) on M rows, D^-1 on cols with
        # matching block sizes when r_i==c_i groups align;
        # general: scale per block with d_i for rows of
        # block i (c_i rows) and 1/d_i for cols (r_i).
        row_scale_idx = []
        col_scale_idx = []
        for i, b in enumerate(blocks):
            rep = b.get("repeat", 1)
            if b["kind"] in ("full", "realfull"):
                row_scale_idx += [i] * b["cols"] * rep
                col_scale_idx += [i] * b["rows"] * rep
            else:
                row_scale_idx += [i] * b["cols"]
                col_scale_idx += [i] * b["rows"]
        row_scale_idx = np.array(row_scale_idx)
        col_scale_idx = np.array(col_scale_idx)
        nb = len(blocks)

        def ub_of(logd):
            d = np.exp(logd)
            Ms = Mm * (d[row_scale_idx][:, None]
                       / d[col_scale_idx][None, :])
            return np.linalg.svd(Ms, compute_uv=False)[0]

        best_ub = ub_of(np.zeros(nb))
        best_logd = np.zeros(nb)
        if nb > 1:
            res = optimize.minimize(
                ub_of, np.zeros(nb), method="Nelder-Mead",
                options={"maxiter": 150, "xatol": 1e-3,
                         "fatol": 1e-9})
            if float(res.fun) < best_ub:
                best_ub = float(res.fun)
                best_logd = res.x
        # ----- lower bound: maximize rho(M Delta) -----
        # parametrize Delta blocks with norm <= 1
        rng = np.random.default_rng(12345 + seed)
        # parameter layout
        layout = []
        for b in blocks:
            if b["kind"] == "full":
                layout.append(("full", b["rows"] * b["cols"]
                               * 2))
            elif b["kind"] == "realfull":
                layout.append(("realfull",
                               b["rows"] * b["cols"]))
            elif b["kind"] == "real":
                layout.append(("real", 1))
            else:
                layout.append(("complex", 1))
        npar = sum(k for _t, k in layout)

        def build_delta(x):
            parts = []
            pos = 0
            for b, (kind, k) in zip(blocks, layout):
                if kind == "full":
                    v = x[pos:pos + k]
                    Dm = (v[:k // 2]
                          + 1j * v[k // 2:]).reshape(
                              b["rows"], b["cols"])
                    sv = np.linalg.svd(Dm, compute_uv=False)
                    if sv.size and sv[0] > 0:
                        Dm = Dm / sv[0]
                elif kind == "realfull":
                    Dm = x[pos:pos + k].reshape(
                        b["rows"], b["cols"]).astype(complex)
                    sv = np.linalg.svd(Dm, compute_uv=False)
                    if sv.size and sv[0] > 0:
                        Dm = Dm / sv[0]
                elif kind == "real":
                    Dm = np.eye(b["rows"]) * math.tanh(x[pos])
                else:
                    Dm = np.eye(b["rows"]) * np.exp(
                        1j * x[pos])
                parts.append(Dm)
                pos += k
            # blkdiag (full blocks repeat verbatim)
            def tot(b, key):
                if b["kind"] in ("full", "realfull"):
                    return b[key] * b.get("repeat", 1)
                return b[key]
            R = sum(tot(b, "rows") for b in blocks)
            Cc = sum(tot(b, "cols") for b in blocks)
            Delta = np.zeros((R, Cc), dtype=complex)
            r0 = c0 = 0
            for b, Dm in zip(blocks, parts):
                rep = b.get("repeat", 1) \
                    if b["kind"] in ("full", "realfull") \
                    else 1
                for _ in range(rep):
                    Delta[r0:r0 + b["rows"],
                          c0:c0 + b["cols"]] = Dm
                    r0 += b["rows"]
                    c0 += b["cols"]
            return Delta

        def neg_rho(x):
            Delta = build_delta(x)
            ev = np.linalg.eigvals(Mm @ Delta)
            return -float(np.max(np.abs(ev))) if ev.size \
                else 0.0

        best_lb = 0.0
        best_delta = build_delta(np.zeros(npar))
        starts = [np.zeros(npar)]
        for _ in range(1):
            starts.append(rng.normal(0, 1.5, npar))
        for x0 in starts:
            if npar == 0:
                break
            res = optimize.minimize(
                neg_rho, x0, method="Nelder-Mead",
                options={"maxiter": 250, "xatol": 1e-4,
                         "fatol": 1e-10})
            lb = -float(res.fun)
            if lb > best_lb:
                best_lb = lb
                best_delta = build_delta(res.x)
        # scale Delta so rho = 1: Delta_lb = Delta / lambda
        # with lambda the max-modulus eigenvalue (complex
        # scaling breaks real blocks; keep unscaled and
        # report lb separately)
        if best_lb > best_ub:
            best_lb = best_ub
        ev = np.linalg.eigvals(Mm @ best_delta)
        lam = ev[int(np.argmax(np.abs(ev)))] if ev.size \
            else 0.0
        return float(best_ub), float(best_lb), best_delta, \
            best_logd, complex(lam)

    def mu_peak(M_of_w, blocks, ws):
        """Peak mu bounds over frequency grid + refinement.
        Returns (ub_peak, lb_peak, w_ub, w_lb, delta_lb)."""
        ubs = []
        lbs = []
        deltas = []
        for w in ws:
            ub, lb, dl = mu_bounds(M_of_w(w), blocks)[:3]
            ubs.append(ub)
            lbs.append(lb)
            deltas.append(dl)
        ubs = np.array(ubs)
        lbs = np.array(lbs)
        i_ub = int(np.argmax(ubs))
        i_lb = int(np.argmax(lbs))
        optimize = lazy_import("scipy.optimize")
        # refine ub peak in log w
        if 0 < i_ub < len(ws) - 1 and ws[i_ub] > 0:
            res = optimize.minimize_scalar(
                lambda lw: -mu_bounds(
                    M_of_w(math.exp(lw)), blocks)[0],
                bounds=(math.log(ws[i_ub - 1]),
                        math.log(ws[i_ub + 1])),
                method="bounded",
                options={"xatol": 1e-4})
            if -res.fun > ubs[i_ub]:
                ubs[i_ub] = -res.fun
                ws = list(ws)
                ws[i_ub] = math.exp(res.x)
        return (float(ubs[i_ub]), float(lbs[i_lb]),
                float(ws[i_ub]), float(ws[i_lb]),
                deltas[i_lb])

    def freq_grid(s, n=240):
        if s[4] > 0:
            return np.linspace(0, math.pi / s[4], n)
        return np.concatenate([[0.0],
                               np.logspace(-5, 5, n)])

    # ---------- D3: MIMO diskmargin ----------
    def disk_pm(gmin, gmax):
        if gmin <= 0 or np.isinf(gmax):
            # disk reaching 0 or inf gain: pm from geometry
            # limit alpha>=2 sigma=0 gives 90 deg
            c = 0.0
            return 90.0
        c = (1.0 + gmin * gmax) / (gmin + gmax)
        return math.degrees(math.acos(max(-1.0, min(1.0, c))))

    def dm_to_dgm(alpha, sigma):
        u = alpha * (1 - sigma) / 2
        v = alpha * (1 + sigma) / 2
        if 1 - v == 0:
            return (1 - u) / (1 + v), math.inf
        if 1 + v == 0:
            return -math.inf, (1 + u) / (1 - v)
        return (1 - u) / (1 + v), (1 + u) / (1 - v)

    def margin_struct(alpha_lb, alpha_ub, sigma, freq,
                      worst_D, stable):
        if not stable:
            return struct({
                "GainMargin": np.array([[1.0, 1.0]]),
                "PhaseMargin": np.array([[0.0, 0.0]]),
                "DiskMargin": np.array([[0.0]]),
                "LowerBound": np.array([[0.0]]),
                "UpperBound": np.array([[0.0]]),
                "Frequency": np.array([[freq]]),
                "WorstPerturbation": make_sys(
                    static_sys(np.eye(worst_D.shape[0]))),
                "Stable": np.array([[0.0]])})
        gmin, gmax = dm_to_dgm(alpha_lb, sigma)
        pm = disk_pm(gmin, gmax) if gmin > 0 else 90.0
        if alpha_lb >= 2 and sigma == 0:
            gmin, gmax, pm = 0.0, math.inf, 90.0
        return struct({
            "GainMargin": np.array([[gmin, gmax]]),
            "PhaseMargin": np.array([[-pm, pm]]),
            "DiskMargin": np.array([[alpha_lb]]),
            "LowerBound": np.array([[alpha_lb]]),
            "UpperBound": np.array([[alpha_ub]]),
            "Frequency": np.array([[freq]]),
            "WorstPerturbation": make_sys(
                static_sys(np.real(worst_D))),
            "Stable": np.array([[1.0]])})

    def cl_stable_loop(L):
        # feedback(L, I) internal stability
        n = dims(L)[0]
        CL = feedback_direct("diskmargin", L, eye_sys(n, L[4]),
                             sign=-1.0)
        return is_stable(CL)

    def diskmargin_mimo(name, L, sigma):
        """Returns (DM struct array, MM struct)."""
        n = dims(L)[0]
        if dims(L)[0] != dims(L)[1]:
            err(name, "L مربعی باشد")
        stable = cl_stable_loop(L)
        ws = freq_grid(L, 600)
        # loop-at-a-time per channel
        dm_rows = []
        for i in range(n):
            alphas = []
            fcrits = []
            for w in ws:
                Lv = freq_resp(L, w)
                try:
                    T = np.linalg.solve(np.eye(n) + Lv, Lv)
                except np.linalg.LinAlgError:
                    alphas.append(0.0)
                    fcrits.append(1.0)
                    continue
                t = T[i, i]
                if t == 0:
                    alphas.append(math.inf)
                    fcrits.append(complex(math.inf))
                    continue
                f = 1 - 1 / t
                den = abs((1 - sigma) / 2
                          + (1 + sigma) / 2 * f)
                alphas.append(abs(f - 1) / den
                              if den else math.inf)
                fcrits.append(f)
            alphas = np.array(alphas)
            j = int(np.argmin(alphas))
            alpha, w_best, f_best = float(alphas[j]), \
                float(ws[j]), fcrits[j]
            optimize = lazy_import("scipy.optimize")
            if 0 < j < len(ws) - 1 and ws[j] > 0 \
                    and np.isfinite(alpha):
                def alpha_at(lw):
                    Lv = freq_resp(L, math.exp(lw))
                    T = np.linalg.solve(np.eye(n) + Lv, Lv)
                    t = T[i, i]
                    if t == 0:
                        return math.inf
                    f = 1 - 1 / t
                    den = abs((1 - sigma) / 2
                              + (1 + sigma) / 2 * f)
                    return abs(f - 1) / den if den \
                        else math.inf
                res = optimize.minimize_scalar(
                    alpha_at,
                    bounds=(math.log(ws[j - 1]),
                            math.log(ws[j + 1])),
                    method="bounded")
                if res.fun < alpha:
                    alpha = float(res.fun)
                    w_best = math.exp(res.x)
                    Lv = freq_resp(L, w_best)
                    T = np.linalg.solve(np.eye(n) + Lv, Lv)
                    f_best = 1 - 1 / T[i, i]
            if alpha >= 2 and sigma == 0:
                # margin capped at 2 in MATLAB display when
                # disk reaches origin; keep true alpha in
                # bounds only if finite... MATLAB reports 2
                alpha_disp = 2.0
            else:
                alpha_disp = alpha
            if j == len(ws) - 1 and alpha >= 2:
                w_best = math.inf
            elif j <= 1 and alpha >= 2:
                w_best = 0.0
            worst = np.eye(n, dtype=complex)
            worst[i, i] = f_best if np.isfinite(f_best) \
                else 0.0
            dm_rows.append(margin_struct(
                alpha_disp, alpha_disp, sigma, w_best,
                worst, stable).data[0][0])
        fields = list(dm_rows[0])
        DM = StructArray(fields, [[r] for r in dm_rows])
        # multiloop
        blocks = [{"kind": "complex", "rows": 1, "cols": 1}
                  for _ in range(n)]

        def M_of_w(w):
            Lv = freq_resp(L, w)
            return np.linalg.solve(
                np.eye(n) + Lv,
                (1 - sigma) * Lv - (1 + sigma) * np.eye(n))

        ws_mu = freq_grid(L, 80)
        ub, lb, w_ub, w_lb, delta_lb = mu_peak(
            M_of_w, blocks, ws_mu)
        alpha_lb = 2.0 / ub if ub > 0 else math.inf
        alpha_ub = 2.0 / lb if lb > 0 else math.inf
        # worst perturbation diag f_i from delta_lb at w_lb
        u = alpha_ub * (1 - sigma) / 2
        v = alpha_ub * (1 + sigma) / 2
        worst = np.eye(n, dtype=complex)
        for i in range(n):
            d = delta_lb[i, i] if delta_lb.shape == (n, n) \
                else 0.0
            worst[i, i] = (1 + u * d) / (1 - v * d) \
                if 1 - v * d != 0 else 0.0
        MM = margin_struct(alpha_lb, alpha_ub, sigma, w_ub,
                           worst, stable)
        return DM, MM

    def diskmargin_io(name, P, C, sigma):
        """Multiloop margin with disk variations at plant
        input and output."""
        p, m = dims(P)
        if dims(C) != (m, p):
            err(name, "ابعاد P و C سازگار نیست")
        Lo = series(name, P, C)
        stable = cl_stable_loop(Lo)
        blocks = [{"kind": "complex", "rows": 1, "cols": 1}
                  for _ in range(p + m)]

        def M_of_w(w):
            Pv = freq_resp(P, w)
            Cv = freq_resp(C, w)
            # a = (I+PC)^-1 alpha (P z_i + z_o)
            # w_o = P(-C a + alpha z_i) + v z_o
            # w_i = -C a + v z_i ; alpha=1 scale, v=(1+sig)/2
            # M = v I + M0, alpha_margin = 1/mu(M)
            S = np.linalg.inv(np.eye(p) + Pv @ Cv)
            # a = S [I, P] z  (alpha factored)
            Acoef = S @ np.hstack([np.eye(p), Pv])
            Wo = np.hstack([np.zeros((p, p)), Pv]) \
                - Pv @ Cv @ Acoef
            Wi = -Cv @ Acoef
            M0 = np.vstack([Wo, Wi])
            return (1 + sigma) / 2 * np.eye(p + m) + M0

        ws = freq_grid(Lo, 60)
        ub, lb, w_ub, w_lb, delta_lb = mu_peak(
            M_of_w, blocks, ws)
        alpha_lb = 1.0 / ub if ub > 0 else math.inf
        alpha_ub = 1.0 / lb if lb > 0 else math.inf
        u = alpha_ub * (1 - sigma) / 2
        v = alpha_ub * (1 + sigma) / 2
        worst = np.eye(p + m, dtype=complex)
        for i in range(p + m):
            d = delta_lb[i, i] \
                if delta_lb.shape == (p + m, p + m) else 0.0
            worst[i, i] = (1 + u * d) / (1 - v * d) \
                if 1 - v * d != 0 else 0.0
        return margin_struct(alpha_lb, alpha_ub, sigma,
                             w_ub, worst, stable)

    def diskmargin605(it, a):
        name = "diskmargin"
        need(name, a, 1, 3)
        sigma = 0.0
        args = list(a)
        if len(args) >= 2 and text_of(args[-1]) is None \
                and getattr(args[-1], "fields", None) is None:
            last = arr(name, args[-1], "sigma")
            if last.size == 1:
                sigma = float(last.ravel()[0])
                args = args[:-1]
        if len(args) == 1:
            v = args[0]
            fields = getattr(v, "fields", None)
            if fields is not None and "ResponseData" in fields:
                # frd: margins at represented frequencies
                row = v.data[0][0]
                resp = np.asarray(row["ResponseData"])
                w = np.asarray(row["Frequency"],
                               float).ravel()
                if resp.ndim == 3:
                    resp = resp[:, :, :]
                else:
                    resp = resp.reshape(1, 1, -1)
                n = resp.shape[0]
                blocks = [{"kind": "complex", "rows": 1,
                           "cols": 1} for _ in range(n)]
                best = None
                for k in range(resp.shape[2]):
                    Lv = resp[:, :, k]
                    Mm = np.linalg.solve(
                        np.eye(n) + Lv,
                        (1 - sigma) * Lv
                        - (1 + sigma) * np.eye(n))
                    ub, lb = mu_bounds(Mm, blocks)[:2]
                    alpha = 2.0 / ub if ub > 0 else math.inf
                    if best is None or alpha < best[0]:
                        best = (alpha, 2.0 / lb if lb > 0
                                else math.inf, float(w[k]))
                MM = margin_struct(best[0], best[1], sigma,
                                   best[2], np.eye(n), True)
                return multi_out(it, [MM, MM])
            L = sys_of(name, v, "L")
            if dims(L) == (1, 1) and nout(it) <= 1:
                # SISO single output: delegate to ORIG for
                # exact step-602 behaviour
                return call_orig(name, it, a, nout(it))
            DM, MM = diskmargin_mimo(name, L, sigma)
            if dims(L) == (1, 1):
                DM = StructArray(DM.fields, [[DM.data[0][0]]])
            return multi_out(it, [DM, MM])
        if len(args) == 2:
            P = sys_of(name, args[0], "P")
            C = sys_of(name, args[1], "C")
            return diskmargin_io(name, P, C, sigma)
        err(name, "diskmargin(L) یا diskmargin(P,C) با sigma "
                  "اختیاری باشد")

    def loopmargin(it, a):
        name = "loopmargin"
        need(name, a, 2, 3)
        P = sys_of(name, a[0], "P")
        C = sys_of(name, a[1], "C")
        sigma = scalar(name, a[2], "sigma") if len(a) == 3 \
            else 0.0
        Li = series(name, C, P)
        Lo = series(name, P, C)
        DMi, MMi = diskmargin_mimo(name, Li, sigma)
        DMo, MMo = diskmargin_mimo(name, Lo, sigma)
        MMio = diskmargin_io(name, P, C, sigma)

        def classical(L):
            # loop-at-a-time classical margins per channel
            # via equivalent SISO loop t_ii/(1-t_ii)? Use
            # channel loop Li_ii with other loops closed:
            # L_eq = t/(1-t), t = diag((I+L)^-1 L)
            n = dims(L)[0]
            rows = []
            ws = freq_grid(L, 2000)
            for i in range(n):
                gm = math.inf
                pm = math.inf
                gmf = float("nan")
                pmf = float("nan")
                prev = None
                for w in ws:
                    Lv = freq_resp(L, w)
                    T = np.linalg.solve(np.eye(n) + Lv, Lv)
                    t = T[i, i]
                    leq = t / (1 - t) if t != 1 else \
                        complex(math.inf)
                    if prev is not None:
                        w0, l0 = prev
                        # phase crossover: imag sign change
                        # with real < 0
                        if l0.imag == 0 or \
                                (l0.imag * leq.imag < 0
                                 and leq.real < 0):
                            g = 1.0 / abs(leq) \
                                if abs(leq) > 0 else math.inf
                            if g < gm:
                                gm, gmf = g, w
                        if (abs(l0) - 1) * (abs(leq) - 1) < 0:
                            ph = 180 + math.degrees(
                                np.angle(leq))
                            if ph > 180:
                                ph -= 360
                            if abs(ph) < abs(pm):
                                pm, pmf = ph, w
                    prev = (w, leq)
                rows.append({
                    "GainMargin": np.array([[gm]]),
                    "PhaseMargin": np.array([[pm]]),
                    "GMFrequency": np.array([[gmf]]),
                    "PMFrequency": np.array([[pmf]]),
                    "Stable": np.array(
                        [[1.0 if cl_stable_loop(L) else 0.0]])})
            return StructArray(list(rows[0]),
                               [[r] for r in rows])

        I_ = classical(Li)
        O_ = classical(Lo)
        return multi_out(it, [I_, DMi, MMi, O_, DMo, MMo,
                              MMio])

    # ---------- expression trees: uncertainty / tunable ----
    UNC_TYPES = ("ureal", "ucomplex", "ultidyn", "umat",
                 "umargin")
    TUN_TYPES = ("tunablePID", "tunableGain", "tunableTF")

    def tree_of(v):
        fields = getattr(v, "fields", None)
        if fields is not None:
            row = v.data[0][0]
            if "Tree" in row:
                return node_from_struct(row["Tree"])
        return None

    def is_uncertain(v):
        fields = getattr(v, "fields", None)
        if fields is None:
            return False
        row = v.data[0][0]
        if row.get("Type") in UNC_TYPES:
            return True
        unc = row.get("Uncertainty")
        return unc is not None and len(
            getattr(unc, "fields", []) or []) > 0

    def is_tunable(v):
        fields = getattr(v, "fields", None)
        if fields is None:
            return False
        row = v.data[0][0]
        if row.get("Type") in TUN_TYPES:
            return True
        tun = row.get("Tunable")
        return tun is not None and len(
            getattr(tun, "fields", []) or []) > 0

    def has_tree(v):
        fields = getattr(v, "fields", None)
        return fields is not None and "Tree" in v.data[0][0]

    def block_from_struct(row):
        b = {"Name": row["Name"], "Type": row["Type"]}
        for k in ("NominalValue", "Range", "PlusMinus",
                  "Percentage", "Mode", "Radius", "Bound",
                  "DGM", "Skew", "Size", "WL", "WR",
                  "SampleStateDimension"):
            if k in row:
                b[k] = row[k]
        return b

    def block_to_struct(b):
        fields = {"Name": b["Name"], "Type": b["Type"]}
        for k in ("NominalValue", "Range", "PlusMinus",
                  "Percentage", "Mode", "Radius", "Bound",
                  "DGM", "Skew", "Size", "WL", "WR",
                  "SampleStateDimension"):
            if k in b:
                fields[k] = b[k]
        return struct(fields)

    def node_from_struct(v):
        row = v.data[0][0]
        node = {"kind": row["NodeType"]}
        for k in ("Sign", "Scalar"):
            if k in row:
                node[k.lower()] = float(np.asarray(
                    row[k], float).ravel()[0])
        if "Left" in row:
            node["left"] = node_from_struct(row["Left"])
        if "Right" in row:
            node["right"] = node_from_struct(row["Right"])
        if "Sys" in row:
            node["sys"] = row["Sys"]
        if "Block" in row:
            node["block"] = block_from_struct(
                row["Block"].data[0][0])
        if "Tunable" in row:
            node["tunable"] = row["Tunable"]
        if "Num" in row:
            node["num"] = [node_from_struct(c)
                           for c in row["Num"].data[0]]
            node["den"] = [node_from_struct(c)
                           for c in row["Den"].data[0]]
        if "Mats" in row:
            mats = []
            for mat in row["Mats"].data[0]:
                rows = []
                for r in mat.data[0]:
                    rows.append([node_from_struct(c)
                                 for c in r.data[0]])
                mats.append(rows)
            node["mats"] = mats
        return node

    def node_to_struct(node):
        fields = {"NodeType": node["kind"]}
        if "sign" in node:
            fields["Sign"] = np.array([[node["sign"]]])
        if "scalar" in node:
            fields["Scalar"] = np.array([[node["scalar"]]])
        if "left" in node:
            fields["Left"] = node_to_struct(node["left"])
        if "right" in node:
            fields["right"] = None
            fields["Right"] = node_to_struct(node["right"])
            del fields["right"]
        if "sys" in node:
            fields["Sys"] = node["sys"]
        if "block" in node:
            fields["Block"] = block_to_struct(node["block"])
        if "tunable" in node:
            fields["Tunable"] = node["tunable"]
        if "num" in node:
            fields["Num"] = CellArray(
                [[node_to_struct(c) for c in node["num"]]])
            fields["Den"] = CellArray(
                [[node_to_struct(c) for c in node["den"]]])
        if "mats" in node:
            fields["Mats"] = CellArray([[
                CellArray([[CellArray(
                    [[node_to_struct(c) for c in r]])
                    for r in mat]])
                for mat in node["mats"]]])
        return struct(fields)

    def collect_blocks(node, out=None):
        if out is None:
            out = []
        k = node["kind"]
        if k == "block":
            out.append(node["block"])
        for key in ("left", "right"):
            if key in node:
                collect_blocks(node[key], out)
        for key in ("num", "den"):
            for c in node.get(key, []):
                collect_blocks(c, out)
        for mat in node.get("mats", []):
            for r in mat:
                for c in r:
                    collect_blocks(c, out)
        return out

    def collect_tunables(node, out=None):
        if out is None:
            out = {}
        if node["kind"] == "tunable":
            row = node["tunable"].data[0][0]
            out[row["Name"]] = node["tunable"]
        for key in ("left", "right"):
            if key in node:
                collect_tunables(node[key], out)
        return out

    def block_nominal(b):
        t = b["Type"]
        if t == "ureal":
            return np.array([[float(np.asarray(
                b["NominalValue"], float).ravel()[0])]])
        if t == "ucomplex":
            return np.asarray(b["NominalValue"], complex) \
                .reshape(1, 1)
        if t == "ultidyn":
            r, c = [int(x) for x in np.asarray(
                b["Size"], float).ravel()]
            return np.zeros((r, c))
        if t == "umat":
            return np.asarray(b["NominalValue"], float)
        if t == "umargin":
            return np.array([[1.0]])
        err("uncertainty", f"نوع بلوک {t} شناخته نیست")

    def block_dims(b):
        t = b["Type"]
        if t in ("ureal", "ucomplex", "umargin"):
            return 1, 1
        if t == "ultidyn":
            r, c = [int(x) for x in np.asarray(
                b["Size"], float).ravel()]
            return r, c
        if t == "umat":
            WL = np.asarray(b["WL"], float)
            WR = np.asarray(b["WR"], float)
            return WL.shape[1], WR.shape[0]
        err("uncertainty", f"نوع بلوک {t} شناخته نیست")

    def block_lft(b, scale=1.0):
        """M for block as system: inputs [w_delta; u],
        outputs [z_delta; y]; y = actual(scale,delta) u."""
        t = b["Type"]
        if t == "ureal":
            nom = float(np.asarray(b["NominalValue"], float)
                        .ravel()[0])
            lo, hi = np.asarray(b["Range"], float).ravel()
            c = 0.5 * (lo + hi)
            rad = 0.5 * (hi - lo)
            a0 = nom + scale * (c - nom)
            a1 = scale * rad
            D = np.array([[0.0, 1.0], [a1, a0]])
        elif t == "ucomplex":
            nom = complex(np.asarray(b["NominalValue"],
                                     complex).ravel()[0])
            rad = float(np.asarray(b["Radius"], float)
                        .ravel()[0])
            D = np.array([[0.0, 1.0],
                          [scale * rad, nom]], dtype=complex)
        elif t == "ultidyn":
            r, c = block_dims(b)
            bound = float(np.asarray(b.get("Bound", 1.0),
                                     float).ravel()[0])
            D = np.block([[np.zeros((c, r)), np.eye(c)],
                          [scale * bound * np.eye(r),
                           np.zeros((r, c))]])
        elif t == "umat":
            nom = np.asarray(b["NominalValue"], float)
            WL = np.asarray(b["WL"], float)
            WR = np.asarray(b["WR"], float)
            D = np.block([[np.zeros((WR.shape[0],
                                     WL.shape[1])), WR],
                          [scale * WL, nom]])
        elif t == "umargin":
            dgm = np.asarray(b["DGM"], float).ravel()
            alpha = float(dgm[0]) * scale
            sigma = float(np.asarray(b.get("Skew", 0.0),
                                     float).ravel()[0])
            v = alpha * (1 + sigma) / 2
            D = np.array([[v, 1.0], [alpha, 1.0]])
        else:
            err("uncertainty", f"نوع بلوک {t} شناخته نیست")
        nz = D.shape[0] - block_nominal(b).shape[0]
        nw = D.shape[1] - block_nominal(b).shape[1]
        return (np.zeros((0, 0)), np.zeros((0, D.shape[1])),
                np.zeros((D.shape[0], 0)), D, 0.0), nz, nw

    def tunable_sys(name, blk_struct, params=None):
        row = blk_struct.data[0][0]
        t = row["Type"]
        ts = float(np.asarray(row.get("Ts", 0.0), float)
                   .ravel()[0])
        vals = {}
        for pname in ("Kp", "Ki", "Kd", "Tf", "Gain",
                      "Numerator", "Denominator"):
            if pname in row:
                prow = row[pname].data[0][0] \
                    if getattr(row[pname], "fields", None) \
                    else None
                if prow is not None and "Value" in prow:
                    vals[pname] = np.asarray(prow["Value"],
                                             float)
                else:
                    vals[pname] = np.asarray(row[pname],
                                             float)
        if params:
            for k, v in params.items():
                vals[k] = np.asarray(v, float)
        if t == "tunableGain":
            return static_sys(vals["Gain"], ts)
        if t == "tunableTF":
            num = vals["Numerator"].ravel()
            den = vals["Denominator"].ravel()
            if den.size == 1:
                return static_sys(
                    np.array([[num[0] / den[0]]]), ts)
            signal = lazy_import("scipy.signal")
            A, B, C, D = signal.tf2ss(num, den)
            return (np.asarray(A, float), np.asarray(B, float),
                    np.asarray(C, float),
                    np.asarray(D, float), ts)
        # tunablePID: Kp + Ki/s + Kd s/(Tf s+1)
        Kp = float(np.asarray(vals.get("Kp", 0.0), dtype=float).ravel()[0])
        Ki = float(np.asarray(vals.get("Ki", 0.0), dtype=float).ravel()[0])
        Kd = float(np.asarray(vals.get("Kd", 0.0), dtype=float).ravel()[0])
        Tf = float(np.asarray(vals.get("Tf", 1.0), dtype=float).ravel()[0])
        if ts > 0:
            err(name, "tunablePID گسسته در این گام نیست "
                      "(باقی‌ماندهٔ D7)")
        # states: integrator, derivative filter
        A = np.array([[0.0, 0.0], [0.0, -1.0 / Tf]])
        B = np.array([[1.0], [1.0 / Tf]])
        C = np.array([[Ki, Kd / Tf]])
        D = np.array([[Kp + Kd / Tf]])
        if Ki == 0 and Kd == 0:
            return static_sys(D, ts)
        if Ki == 0:
            return (np.array([[-1.0 / Tf]]),
                    np.array([[1.0 / Tf]]),
                    np.array([[Kd / Tf]]), D, ts)
        if Kd == 0:
            return (np.zeros((1, 1)), np.ones((1, 1)),
                    np.array([[Ki]]), np.array([[Kp]]), ts)
        return A, B, C, D, ts

    def eval_nominal(name, node, params=None):
        k = node["kind"]
        if k == "sys":
            return sys_of(name, node["sys"])
        if k == "block":
            return static_sys(np.real(block_nominal(
                node["block"]))) \
                if not np.iscomplexobj(block_nominal(
                    node["block"])) else \
                (np.zeros((0, 0)), np.zeros((0, 1)),
                 np.zeros((1, 0)),
                 block_nominal(node["block"]), 0.0)
        if k == "tunable":
            row = node["tunable"].data[0][0]
            p = None
            if params and row["Name"] in params:
                p = params[row["Name"]]
            return tunable_sys(name, node["tunable"], p)
        if k == "scalar":
            return static_sys(np.array([[node["scalar"]]]))
        if k in ("tfpoly", "ssmat"):
            return eval_nominal(name, {
                "kind": "sys",
                "sys": make_sys(lft_to_nominal(
                    name, node))}, params)
        if k == "neg":
            return neg_sys(eval_nominal(name, node["left"],
                                        params))
        if k == "scale":
            A, B, C, D, ts = eval_nominal(name, node["left"],
                                          params)
            g = node["scalar"]
            return A, B, g * C, g * D, ts
        if k == "inv":
            return inv_sys(name, eval_nominal(
                name, node["left"], params))
        if k == "transpose":
            A, B, C, D, ts = eval_nominal(name, node["left"],
                                          params)
            return A.T, C.T, B.T, D.T, ts
        if k == "lft":
            P = eval_nominal(name, node["left"], params)
            K = eval_nominal(name, node["right"], params)
            return lft_ss(name, P, K, int(node["scalar"]),
                          int(node["sign"]))
        if k == "augw":
            G = eval_nominal(name, node["left"], params)
            ws = []
            for wn in node["num"]:
                if wn["kind"] == "scalar" \
                        and wn["scalar"] == 0.0:
                    ws.append(None)
                else:
                    ws.append(eval_nominal(name, wn, params))
            P, _p, _m = augw_ss(name, G, ws[0], ws[1],
                                ws[2])
            return P
        L = eval_nominal(name, node["left"], params)
        R = eval_nominal(name, node["right"], params)
        if k == "add":
            return add_sys(name, L, R, 1.0)
        if k == "sub":
            return add_sys(name, L, R, -1.0)
        if k == "series":
            return series(name, L, R)
        if k == "hcat":
            return hcat(name, L, R)
        if k == "vcat":
            return vcat(name, L, R)
        if k == "blkdiag":
            return blkdiag_sys(name, L, R)
        if k == "feedback":
            return feedback_direct(name, L, R,
                                   node.get("sign", -1.0))
        err(name, f"گرهٔ {k} شناخته نیست")

    def lft_to_nominal(name, node):
        M, blocks = build_lft(name, node, 1.0)
        # nominal delta values
        return lft_close_nominal(name, M, blocks)

    def lft_close_nominal(name, M, blocks):
        """Close delta channels at nominal delta value:
        ureal delta0=(nom-c)/rad, others 0, umargin 0
        (F=1)."""
        A, B, C, D, ts = M
        nz = sum(block_dims(b)[0] for b in blocks)
        nw = sum(block_dims(b)[1] for b in blocks)
        # delta nominal matrix (nw x nz)
        Dn = np.zeros((nw, nz))
        r0 = c0 = 0
        for b in blocks:
            r, c = block_dims(b)
            if b["Type"] == "ureal":
                nom = float(np.asarray(b["NominalValue"],
                                       float).ravel()[0])
                lo, hi = np.asarray(b["Range"],
                                    float).ravel()
                rad = 0.5 * (hi - lo)
                d0 = (nom - 0.5 * (lo + hi)) / rad \
                    if rad else 0.0
                Dn[r0, c0] = d0
            r0 += c
            c0 += r
        Bz, Bu = B[:, :nw], B[:, nw:]
        Cz, Cy = C[:nz], C[nz:]
        Dzz, Dzu = D[:nz, :nw], D[:nz, nw:]
        Dyz, Dyu = D[nz:, :nw], D[nz:, nw:]
        try:
            Mi = np.linalg.inv(np.eye(nz) - Dzz @ Dn)
        except np.linalg.LinAlgError:
            err(name, "حلقهٔ اسمی عدم‌قطعیت تکین است")
        Acl = A + Bz @ Dn @ Mi @ Cz
        Bcl = Bu + Bz @ Dn @ Mi @ Dzu
        Ccl = Cy + Dyz @ Dn @ Mi @ Cz
        Dcl = Dyu + Dyz @ Dn @ Mi @ Dzu
        return Acl, Bcl, Ccl, Dcl, ts

    def partition_lft(M, nz, nw):
        A, B, C, D, ts = M
        return {
            "A": A, "Bz": B[:, :nw], "Bu": B[:, nw:],
            "Cz": C[:nz], "Cy": C[nz:],
            "Dzz": D[:nz, :nw], "Dzu": D[:nz, nw:],
            "Dyz": D[nz:, :nw], "Dyu": D[nz:, nw:],
            "ts": ts, "nz": nz, "nw": nw,
            "ny": D.shape[0] - nz, "nu": D.shape[1] - nw,
            "n": A.shape[0]}

    def assemble_lft(P):
        A = P["A"]
        B = np.hstack([P["Bz"], P["Bu"]])
        C = np.vstack([P["Cz"], P["Cy"]])
        D = np.block([[P["Dzz"], P["Dzu"]],
                      [P["Dyz"], P["Dyu"]]])
        return A, B, C, D, P["ts"]

    def build_lft(name, node, scale=1.0):
        """Returns (M, blocks): M inputs [w_delta; u],
        outputs [z_delta; y]."""
        k = node["kind"]
        if k == "sys":
            s = sys_of(name, node["sys"])
            return s, []
        if k == "scalar":
            return static_sys(np.array([[node["scalar"]]])), []
        if k == "block":
            M, nz, nw = block_lft(node["block"], scale)
            return M, [node["block"]]
        if k == "tunable":
            return tunable_sys(name, node["tunable"]), []
        if k == "tfpoly":
            return build_tfpoly_lft(name, node, scale)
        if k == "ssmat":
            return build_ssmat_lft(name, node, scale)
        if k in ("neg", "scale"):
            M, blocks = build_lft(name, node["left"], scale)
            nz = sum(block_dims(b)[0] for b in blocks)
            nw = sum(block_dims(b)[1] for b in blocks)
            P = partition_lft(M, nz, nw)
            g = -1.0 if k == "neg" else node["scalar"]
            P["Cy"] = g * P["Cy"]
            P["Dyz"] = g * P["Dyz"]
            P["Dyu"] = g * P["Dyu"]
            return assemble_lft(P), blocks
        if k == "transpose":
            M, blocks = build_lft(name, node["left"], scale)
            nz = sum(block_dims(b)[0] for b in blocks)
            nw = sum(block_dims(b)[1] for b in blocks)
            P = partition_lft(M, nz, nw)
            # transposed: delta dims swap per block
            blocks_t = []
            for b in blocks:
                bt = dict(b)
                if b["Type"] == "ultidyn":
                    r, c = block_dims(b)
                    bt["Size"] = np.array([[c, r]], float)
                elif b["Type"] == "umat":
                    bt["WL"], bt["WR"] = b["WR"], b["WL"]
                    bt["NominalValue"] = np.asarray(
                        b["NominalValue"], float).T
                blocks_t.append(bt)
            Q = {"A": P["A"].T, "Bz": P["Cz"].T,
                 "Bu": P["Cy"].T, "Cz": P["Bz"].T,
                 "Cy": P["Bu"].T, "Dzz": P["Dzz"].T,
                 "Dzu": P["Dyz"].T, "Dyz": P["Dzu"].T,
                 "Dyu": P["Dyu"].T, "ts": P["ts"]}
            return assemble_lft(Q), blocks_t
        if k == "inv":
            M, blocks = build_lft(name, node["left"], scale)
            nz = sum(block_dims(b)[0] for b in blocks)
            nw = sum(block_dims(b)[1] for b in blocks)
            P = partition_lft(M, nz, nw)
            if P["ny"] != P["nu"]:
                err(name, "وارون سامانهٔ مربعی می‌خواهد")
            try:
                Di = np.linalg.inv(P["Dyu"])
            except np.linalg.LinAlgError:
                err(name, "Dyu وارون‌پذیر نیست و وارون "
                          "سامانه ساخته نمی‌شود")
            Q = {"A": P["A"] - P["Bu"] @ Di @ P["Cy"],
                 "Bz": P["Bz"] - P["Bu"] @ Di @ P["Dyz"],
                 "Bu": P["Bu"] @ Di,
                 "Cz": P["Cz"] - P["Dzu"] @ Di @ P["Cy"],
                 "Cy": -Di @ P["Cy"],
                 "Dzz": P["Dzz"] - P["Dzu"] @ Di @ P["Dyz"],
                 "Dzu": P["Dzu"] @ Di,
                 "Dyz": -Di @ P["Dyz"],
                 "Dyu": Di, "ts": P["ts"]}
            return assemble_lft(Q), blocks
        if k == "lft":
            M1, b1 = build_lft(name, node["left"], scale)
            K = eval_nominal(name, node["right"])
            nz = sum(block_dims(b)[0] for b in b1)
            nw = sum(block_dims(b)[1] for b in b1)
            A, B, C, D, ts = M1
            nu = int(node["scalar"])
            ny = int(node["sign"])
            Ak, Bk, Ck, Dk, _ = K
            nw_ex = D.shape[1] - nw - nu
            nz_ex = D.shape[0] - nz - ny
            Bz, Bw, Bu = B[:, :nw], B[:, nw:nw + nw_ex], \
                B[:, nw + nw_ex:]
            Cz, Czz, Cy = C[:nz], C[nz:nz + nz_ex], \
                C[nz + nz_ex:]
            Dzz = D[:nz, :nw]
            Dzw = D[:nz, nw:nw + nw_ex]
            Dzu = D[:nz, nw + nw_ex:]
            Dzzw = D[nz:nz + nz_ex, :nw]
            Dzww = D[nz:nz + nz_ex, nw:nw + nw_ex]
            Dzuw = D[nz:nz + nz_ex, nw + nw_ex:]
            Dyz = D[nz + nz_ex:, :nw]
            Dyw = D[nz + nz_ex:, nw:nw + nw_ex]
            Dyu = D[nz + nz_ex:, nw + nw_ex:]
            try:
                Mi = np.linalg.inv(np.eye(nu) - Dk @ Dyu)
            except np.linalg.LinAlgError:
                err(name, "حلقهٔ جبری lft تکین است")
            # u = Mi (Ck xk + Dk (Cy x + Dyz wz + Dyw w))
            Ux = Mi @ np.hstack([Dk @ Cy, Ck])
            Uw = Mi @ np.hstack([Dk @ Dyz, np.zeros(
                (nu, 0))]) if False else Mi @ Dk @ Dyz
            Uww = Mi @ Dk @ Dyw
            n_ = A.shape[0]
            nk = Ak.shape[0]
            Acl = np.block([[A, np.zeros((n_, nk))],
                            [Bk @ Cy, Ak]]) \
                + np.vstack([Bu, Bk @ Dyu]) @ Ux
            Bcl = np.block([
                [Bz, Bw],
                [Bk @ Dyz, Bk @ Dyw]]) \
                + np.vstack([Bu, Bk @ Dyu]) @ np.hstack(
                    [Uw, Uww])
            Ccl = np.block([
                [Cz, np.zeros((nz, nk))],
                [Czz, np.zeros((nz_ex, nk))]]) \
                + np.vstack([Dzu, Dzuw]) @ Ux
            Dcl = np.block([[Dzz, Dzw], [Dzzw, Dzww]]) \
                + np.vstack([Dzu, Dzuw]) @ np.hstack(
                    [Uw, Uww])
            return (Acl, Bcl, Ccl, Dcl, ts), b1
        if k == "augw":
            M1, b1 = build_lft(name, node["left"], scale)
            nz = sum(block_dims(b)[0] for b in b1)
            nw = sum(block_dims(b)[1] for b in b1)
            P = partition_lft(M1, nz, nw)
            p, m = P["ny"], P["nu"]
            ts = P["ts"]
            weights = []
            for wn in node["num"]:
                if wn["kind"] == "scalar" \
                        and wn["scalar"] == 0.0:
                    weights.append(None)
                else:
                    weights.append(eval_nominal(name, wn))
            W1 = weight_sys(name, make_sys(weights[0])
                            if weights[0] else None, p, ts,
                            "W1") if weights[0] else None
            W2 = weight_sys(name, make_sys(weights[1])
                            if weights[1] else None, m, ts,
                            "W2") if weights[1] else None
            W3 = weight_sys(name, make_sys(weights[2])
                            if weights[2] else None, p, ts,
                            "W3") if weights[2] else None
            # generalized plant on M1: inputs [wz; w; u],
            # outputs [zz; z; e]; y_G = Cy x + Dyz wz
            # + Dyu u ; e = w - y_G
            present = [(kind, W) for kind, W in
                       (("W1", W1), ("W2", W2), ("W3", W3))
                       if W is not None]
            ns = [P["n"]] + [W[0].shape[0]
                             for _k, W in present]
            ntot = sum(ns)
            offsets = np.cumsum([0] + ns)
            A = np.zeros((ntot, ntot))
            B = np.zeros((ntot, nw + p + m))
            A[:ns[0], :ns[0]] = P["A"]
            B[:ns[0], :nw] = P["Bz"]
            B[:ns[0], nw + p:] = P["Bu"]
            rows = []
            # delta output row
            crow = np.zeros((nz, ntot))
            crow[:, :ns[0]] = P["Cz"]
            rows.append((crow, np.hstack(
                [P["Dzz"], np.zeros((nz, p)), P["Dzu"]])))
            for (kind, W), off, nww in zip(
                    present, offsets[1:], ns[1:]):
                Aw, Bw, Cw, Dw, _ = W
                A[off:off + nww, off:off + nww] = Aw
                if kind == "W1":
                    A[off:off + nww, :ns[0]] = -Bw @ P["Cy"]
                    B[off:off + nww, :nw] = -Bw @ P["Dyz"]
                    B[off:off + nww, nw:nw + p] = Bw
                    B[off:off + nww, nw + p:] = \
                        -Bw @ P["Dyu"]
                    crow = np.zeros((Dw.shape[0], ntot))
                    crow[:, :ns[0]] = -Dw @ P["Cy"]
                    crow[:, off:off + nww] = Cw
                    drow = np.hstack([-Dw @ P["Dyz"], Dw,
                                      -Dw @ P["Dyu"]])
                elif kind == "W2":
                    B[off:off + nww, nw + p:] = Bw
                    crow = np.zeros((Dw.shape[0], ntot))
                    crow[:, off:off + nww] = Cw
                    drow = np.hstack(
                        [np.zeros((Dw.shape[0], nw + p)),
                         Dw])
                else:
                    A[off:off + nww, :ns[0]] = Bw @ P["Cy"]
                    B[off:off + nww, :nw] = Bw @ P["Dyz"]
                    B[off:off + nww, nw + p:] = Bw @ P["Dyu"]
                    crow = np.zeros((Dw.shape[0], ntot))
                    crow[:, :ns[0]] = Dw @ P["Cy"]
                    crow[:, off:off + nww] = Cw
                    drow = np.hstack(
                        [Dw @ P["Dyz"],
                         np.zeros((Dw.shape[0], p)),
                         Dw @ P["Dyu"]])
                rows.append((crow, drow))
            crow = np.zeros((p, ntot))
            crow[:, :ns[0]] = -P["Cy"]
            rows.append((crow, np.hstack(
                [-P["Dyz"], np.eye(p), -P["Dyu"]])))
            C = np.vstack([r[0] for r in rows])
            D = np.vstack([r[1] for r in rows])
            return (A, B, C, D, ts), b1
        M1, b1 = build_lft(name, node["left"], scale)
        M2, b2 = build_lft(name, node["right"], scale)
        nz1 = sum(block_dims(b)[0] for b in b1)
        nw1 = sum(block_dims(b)[1] for b in b1)
        nz2 = sum(block_dims(b)[0] for b in b2)
        nw2 = sum(block_dims(b)[1] for b in b2)
        P = partition_lft(M1, nz1, nw1)
        Q = partition_lft(M2, nz2, nw2)
        if P["ts"] != Q["ts"]:
            err(name, "Ts دو سامانه برابر باشد")
        n1, n2 = P["n"], Q["n"]
        Z = lambda r, c: np.zeros((r, c))
        if k in ("add", "sub"):
            sgn = 1.0 if k == "add" else -1.0
            if P["ny"] != Q["ny"] or P["nu"] != Q["nu"]:
                err(name, "ابعاد دو سامانه برابر باشد")
            R = {"A": np.block([[P["A"], Z(n1, n2)],
                                [Z(n2, n1), Q["A"]]]),
                 "Bz": np.block([[P["Bz"], Z(n1, nw2)],
                                 [Z(n2, nw1), Q["Bz"]]]),
                 "Bu": np.vstack([P["Bu"], Q["Bu"]]),
                 "Cz": np.block([[P["Cz"], Z(nz1, n2)],
                                 [Z(nz2, n1), Q["Cz"]]]),
                 "Cy": np.hstack([P["Cy"], sgn * Q["Cy"]]),
                 "Dzz": np.block([[P["Dzz"], Z(nz1, nw2)],
                                  [Z(nz2, nw1), Q["Dzz"]]]),
                 "Dzu": np.vstack([P["Dzu"], Q["Dzu"]]),
                 "Dyz": np.hstack([P["Dyz"],
                                   sgn * Q["Dyz"]]),
                 "Dyu": P["Dyu"] + sgn * Q["Dyu"],
                 "ts": P["ts"]}
            return assemble_lft(R), b1 + b2
        if k == "series":
            # y = P(Q(u))  [left applied after right]
            if P["nu"] != Q["ny"]:
                err(name, "ابعاد ورودی و خروجی سازگار نیست")
            R = {"A": np.block([
                    [P["A"], P["Bu"] @ Q["Cy"]],
                    [Z(n2, n1), Q["A"]]]),
                 "Bz": np.block([
                    [P["Bz"], P["Bu"] @ Q["Dyz"]],
                    [Z(n2, nw1), Q["Bz"]]]),
                 "Bu": np.vstack([P["Bu"] @ Q["Dyu"],
                                  Q["Bu"]]),
                 "Cz": np.block([
                    [P["Cz"], P["Dzu"] @ Q["Cy"]],
                    [Z(nz2, n1), Q["Cz"]]]),
                 "Cy": np.hstack([P["Cy"],
                                  P["Dyu"] @ Q["Cy"]]),
                 "Dzz": np.block([
                    [P["Dzz"], P["Dzu"] @ Q["Dyz"]],
                    [Z(nz2, nw1), Q["Dzz"]]]),
                 "Dzu": np.vstack([P["Dzu"] @ Q["Dyu"],
                                   Q["Dzu"]]),
                 "Dyz": np.hstack([P["Dyz"],
                                   P["Dyu"] @ Q["Dyz"]]),
                 "Dyu": P["Dyu"] @ Q["Dyu"],
                 "ts": P["ts"]}
            return assemble_lft(R), b1 + b2
        if k == "hcat":
            if P["ny"] != Q["ny"]:
                err(name, "شمار خروجی‌ها برابر باشد")
            R = {"A": np.block([[P["A"], Z(n1, n2)],
                                [Z(n2, n1), Q["A"]]]),
                 "Bz": np.block([[P["Bz"], Z(n1, nw2)],
                                 [Z(n2, nw1), Q["Bz"]]]),
                 "Bu": np.block([[P["Bu"], Z(n1, Q["nu"])],
                                 [Z(n2, P["nu"]), Q["Bu"]]]),
                 "Cz": np.block([[P["Cz"], Z(nz1, n2)],
                                 [Z(nz2, n1), Q["Cz"]]]),
                 "Cy": np.hstack([P["Cy"], Q["Cy"]]),
                 "Dzz": np.block([[P["Dzz"], Z(nz1, nw2)],
                                  [Z(nz2, nw1), Q["Dzz"]]]),
                 "Dzu": np.block(
                     [[P["Dzu"], Z(nz1, Q["nu"])],
                      [Z(nz2, P["nu"]), Q["Dzu"]]]),
                 "Dyz": np.hstack([P["Dyz"], Q["Dyz"]]),
                 "Dyu": np.hstack([P["Dyu"], Q["Dyu"]]),
                 "ts": P["ts"]}
            return assemble_lft(R), b1 + b2
        if k == "vcat":
            if P["nu"] != Q["nu"]:
                err(name, "شمار ورودی‌ها برابر باشد")
            R = {"A": np.block([[P["A"], Z(n1, n2)],
                                [Z(n2, n1), Q["A"]]]),
                 "Bz": np.block([[P["Bz"], Z(n1, nw2)],
                                 [Z(n2, nw1), Q["Bz"]]]),
                 "Bu": np.vstack([P["Bu"], Q["Bu"]]),
                 "Cz": np.block([[P["Cz"], Z(nz1, n2)],
                                 [Z(nz2, n1), Q["Cz"]]]),
                 "Cy": np.block([[P["Cy"], Z(P["ny"], n2)],
                                 [Z(Q["ny"], n1), Q["Cy"]]]),
                 "Dzz": np.block([[P["Dzz"], Z(nz1, nw2)],
                                  [Z(nz2, nw1), Q["Dzz"]]]),
                 "Dzu": np.vstack([P["Dzu"], Q["Dzu"]]),
                 "Dyz": np.block(
                     [[P["Dyz"], Z(P["ny"], nw2)],
                      [Z(Q["ny"], nw1), Q["Dyz"]]]),
                 "Dyu": np.vstack([P["Dyu"], Q["Dyu"]]),
                 "ts": P["ts"]}
            return assemble_lft(R), b1 + b2
        if k == "blkdiag":
            R = {"A": np.block([[P["A"], Z(n1, n2)],
                                [Z(n2, n1), Q["A"]]]),
                 "Bz": np.block([[P["Bz"], Z(n1, nw2)],
                                 [Z(nz2 and n2, nw1),
                                  Q["Bz"]]]),
                 "Bu": np.block([[P["Bu"], Z(n1, Q["nu"])],
                                 [Z(n2, P["nu"]), Q["Bu"]]]),
                 "Cz": np.block([[P["Cz"], Z(nz1, n2)],
                                 [Z(nz2, n1), Q["Cz"]]]),
                 "Cy": np.block([[P["Cy"], Z(P["ny"], n2)],
                                 [Z(Q["ny"], n1), Q["Cy"]]]),
                 "Dzz": np.block([[P["Dzz"], Z(nz1, nw2)],
                                  [Z(nz2, nw1), Q["Dzz"]]]),
                 "Dzu": np.block(
                     [[P["Dzu"], Z(nz1, Q["nu"])],
                      [Z(nz2, P["nu"]), Q["Dzu"]]]),
                 "Dyz": np.block(
                     [[P["Dyz"], Z(P["ny"], nw2)],
                      [Z(Q["ny"], nw1), Q["Dyz"]]]),
                 "Dyu": np.block(
                     [[P["Dyu"], Z(P["ny"], Q["nu"])],
                      [Z(Q["ny"], P["nu"]), Q["Dyu"]]]),
                 "ts": P["ts"]}
            return assemble_lft(R), b1 + b2
        if k == "feedback":
            sgn = node.get("sign", -1.0)
            # G=P, K=Q; u_G = w + sgn*y_K, u_K = y_G, y=y_G
            if P["nu"] != Q["ny"] or Q["nu"] != P["ny"]:
                err(name, "ابعاد پس‌خور سازگار نیست")
            try:
                M1 = np.linalg.inv(
                    np.eye(P["nu"])
                    - sgn * Q["Dyu"] @ P["Dyu"])
            except np.linalg.LinAlgError:
                err(name, "حلقهٔ جبری پس‌خور تکین است")
            # u_G = M1 (w + sgn ck + sgn DyuK cg)
            # cg = CyG xG + DyzG wG ; ck = CyK xK + DyzK wK
            # y_G = cg + DyuG u_G
            # Assemble via substitution matrices:
            # u_G = Ug_x [xG;xK] + Ug_w [wG;wK] + Ug_u w
            Ug_x = M1 @ np.hstack(
                [sgn * Q["Dyu"] @ P["Cy"], sgn * Q["Cy"]])
            Ug_w = M1 @ np.hstack(
                [sgn * Q["Dyu"] @ P["Dyz"], sgn * Q["Dyz"]])
            Ug_u = M1
            Yg_x = np.hstack([P["Cy"], Z(P["ny"], n2)]) \
                + P["Dyu"] @ Ug_x
            Yg_w = np.hstack([P["Dyz"], Z(P["ny"], nw2)]) \
                + P["Dyu"] @ Ug_w
            Yg_u = P["Dyu"] @ Ug_u
            R = {"A": np.block([
                    [P["A"], Z(n1, n2)],
                    [Z(n2, n1), Q["A"]]])
                 + np.vstack([P["Bu"] @ Ug_x,
                              Q["Bu"] @ Yg_x]),
                 "Bz": np.block([
                     [P["Bz"], Z(n1, nw2)],
                     [Z(n2, nw1), Q["Bz"]]])
                 + np.vstack([P["Bu"] @ Ug_w,
                              Q["Bu"] @ Yg_w]),
                 "Bu": np.vstack([P["Bu"] @ Ug_u,
                                  Q["Bu"] @ Yg_u]),
                 "Cz": np.block([
                     [P["Cz"], Z(nz1, n2)],
                     [Z(nz2, n1), Q["Cz"]]])
                 + np.vstack([P["Dzu"] @ Ug_x,
                              Q["Dzu"] @ Yg_x]),
                 "Cy": Yg_x,
                 "Dzz": np.block([
                     [P["Dzz"], Z(nz1, nw2)],
                     [Z(nz2, nw1), Q["Dzz"]]])
                 + np.vstack([P["Dzu"] @ Ug_w,
                              Q["Dzu"] @ Yg_w]),
                 "Dzu": np.vstack([P["Dzu"] @ Ug_u,
                                   Q["Dzu"] @ Yg_u]),
                 "Dyz": Yg_w, "Dyu": Yg_u,
                 "ts": P["ts"]}
            return assemble_lft(R), b1 + b2
        err(name, f"گرهٔ {k} شناخته نیست")

    def coeff_affine(name, node, scale):
        """Scalar coefficient node -> (a0, a1, block|None)
        with value = a0 + a1*delta at given scale; nominal
        value separately via coeff_nominal."""
        k = node["kind"]
        if k == "scalar":
            return node["scalar"], 0.0, None
        if k == "block":
            b = node["block"]
            if b["Type"] == "ureal":
                nom = float(np.asarray(b["NominalValue"],
                                       float).ravel()[0])
                lo, hi = np.asarray(b["Range"],
                                    float).ravel()
                c = 0.5 * (lo + hi)
                rad = 0.5 * (hi - lo)
                return nom + scale * (c - nom), scale * rad, b
            if b["Type"] == "ucomplex":
                nom = complex(np.asarray(b["NominalValue"],
                                         complex).ravel()[0])
                rad = float(np.asarray(b["Radius"], float)
                            .ravel()[0])
                return nom, scale * rad, b
            err(name, "ضریب چندجمله‌ای فقط ureal و ucomplex "
                      "باشد")
        if k == "neg":
            a0, a1, b = coeff_affine(name, node["left"],
                                     scale)
            return -a0, -a1, b
        if k == "scale":
            a0, a1, b = coeff_affine(name, node["left"],
                                     scale)
            return node["scalar"] * a0, \
                node["scalar"] * a1, b
        err(name, "ضریب چندجمله‌ای اسکالر یا بلوک نامطمئن "
                  "باشد")

    def build_tfpoly_lft(name, node, scale):
        num = [coeff_affine(name, c, scale)
               for c in node["num"]]
        den = [coeff_affine(name, c, scale)
               for c in node["den"]]
        if den[0][2] is not None or den[0][0] == 0:
            err(name, "ضریب پیشروی مخرج عددی ناصفر باشد")
        lead = den[0][0]
        num = [(a0 / lead, a1 / lead, b) for a0, a1, b in num]
        den = [(a0 / lead, a1 / lead, b) for a0, a1, b in den]
        n = len(den) - 1
        if len(num) > n + 1:
            err(name, "tf نامناسب (improper) نیست")
        num = [(0.0, 0.0, None)] * (n + 1 - len(num)) + num
        # states x1..xn: xi' = x(i+1); xn' = -sum den[i+1]
        # x(n-i) + u ; y = sum (num[i] - num[0] den[i])
        # x(n-i+1) + num[0] u  (controllable canonical)
        blocks = []
        channels = []  # (block, z_expr, w_coeff_state_row,
        #                w_coeff_out)
        # collect uncertain coeffs: den[1:], num[0..n]
        A = np.zeros((n, n), dtype=complex) \
            if any(np.iscomplexobj(a0) for a0, _a, _b
                   in num + den) else np.zeros((n, n))
        for i in range(n - 1):
            A[i, i + 1] = 1.0
        B = np.zeros((n, 1))
        if n:
            B[-1, 0] = 1.0
            for i in range(n):
                A[-1, n - 1 - i] = -den[i + 1][0]
        C = np.zeros((1, n), dtype=A.dtype)
        for i in range(n):
            C[0, n - 1 - i] = num[i + 1][0] \
                - num[0][0] * den[i + 1][0]
        D = np.array([[num[0][0]]], dtype=A.dtype)
        # delta channels
        z_rows = []
        w_state = []  # coeff of w in x'
        w_out = []
        for i in range(n):
            a0, a1, b = den[i + 1]
            if b is not None:
                blocks.append(b)
                z = np.zeros((1, n))
                z[0, n - 1 - i] = 1.0
                z_rows.append((z, 0.0))
                ws_ = np.zeros((n, 1))
                ws_[-1, 0] = -a1
                w_state.append(ws_)
                w_out.append(-num[0][0] * a1)
        for i in range(n + 1):
            a0, a1, b = num[i]
            if b is not None:
                blocks.append(b)
                if i == 0:
                    z_rows.append((np.zeros((1, n)), 1.0))
                    w_state.append(np.zeros((n, 1)))
                    w_out.append(a1)
                else:
                    z = np.zeros((1, n))
                    z[0, n - i] = 1.0
                    z_rows.append((z, 0.0))
                    w_state.append(np.zeros((n, 1)))
                    w_out.append(a1)
        nz = len(blocks)
        if nz == 0:
            return (A, B, C, D, 0.0), []
        Bz = np.hstack(w_state)
        Cz = np.vstack([z[0] for z in z_rows])
        Dzu = np.array([[z[1]] for z in z_rows],
                       dtype=A.dtype)
        Dyz = np.array([w_out], dtype=A.dtype)
        Dzz = np.zeros((nz, nz), dtype=A.dtype)
        M = (A, np.hstack([Bz, B]),
             np.vstack([Cz, C]),
             np.block([[Dzz, Dzu], [Dyz, D]]), 0.0)
        return M, blocks

    def build_ssmat_lft(name, node, scale):
        mats = node["mats"]  # [A, B, C, D] entry nodes
        vals = []
        blocks = []
        channels = []  # (block, kind, i, j, a1)
        for mi, mat in enumerate(mats):
            rows = []
            for i, r in enumerate(mat):
                row = []
                for j, c in enumerate(r):
                    a0, a1, b = coeff_affine(name, c, scale)
                    row.append(a0)
                    if b is not None:
                        blocks.append(b)
                        channels.append((b, mi, i, j, a1))
                rows.append(row)
            vals.append(np.array(rows, dtype=complex)
                        if any(np.iscomplexobj(x)
                               for r in rows for x in r)
                        else np.array(rows, float))
        A0, B0, C0, D0 = vals
        n = A0.shape[0]
        p, m = D0.shape
        nz = len(channels)
        if nz == 0:
            return (A0, B0, C0, D0, 0.0), []
        Bz = np.zeros((n, nz), dtype=A0.dtype)
        Cz = np.zeros((nz, n), dtype=A0.dtype)
        Dzu = np.zeros((nz, m), dtype=A0.dtype)
        Dyz = np.zeros((p, nz), dtype=A0.dtype)
        for ci, (b, mi, i, j, a1) in enumerate(channels):
            if mi == 0:      # A[i,j]: z = x_j, x' += a1 w e_i
                Cz[ci, j] = 1.0
                Bz[i, ci] = a1
            elif mi == 1:    # B[i,j]: z = u_j
                Dzu[ci, j] = 1.0
                Bz[i, ci] = a1
            elif mi == 2:    # C[i,j]: z = x_j, y += a1 w
                Cz[ci, j] = 1.0
                Dyz[i, ci] = a1
            else:            # D[i,j]: z = u_j
                Dzu[ci, j] = 1.0
                Dyz[i, ci] = a1
        M = (A0, np.hstack([Bz, B0]),
             np.vstack([Cz, C0]),
             np.block([[np.zeros((nz, nz)), Dzu],
                       [Dyz, D0]]), 0.0)
        return M, blocks

    def wrap_tree(name, node):
        blocks = collect_blocks(node)
        tunables = collect_tunables(node)
        nominal = eval_nominal(name, node)
        fields = {}
        if np.iscomplexobj(nominal[3]) and \
                np.any(np.asarray(nominal[3]).imag != 0):
            fields["A"] = nominal[0]
            fields["B"] = nominal[1]
            fields["C"] = nominal[2]
            fields["D"] = nominal[3]
            fields["Ts"] = np.array([[nominal[4]]])
            fields["NominalValue"] = struct({
                "A": nominal[0], "B": nominal[1],
                "C": nominal[2], "D": nominal[3],
                "Ts": np.array([[nominal[4]]])})
        else:
            nominal = tuple(np.real(x) if isinstance(
                x, np.ndarray) else x for x in nominal)
            base = make_sys(nominal).data[0][0]
            fields.update(base)
            fields["NominalValue"] = make_sys(nominal)
        if blocks:
            unc = {}
            for b in blocks:
                unc[b["Name"]] = block_to_struct(b)
            fields["Uncertainty"] = struct(unc)
        if tunables:
            fields["Tunable"] = struct(tunables)
        fields["Tree"] = node_to_struct(node)
        return struct(fields)

    def node_of_operand(name, v):
        if has_tree(v):
            return tree_of(v)
        fields = getattr(v, "fields", None)
        if fields is not None:
            return {"kind": "sys", "sys": v}
        a = as_array(v)
        if isinstance(a, np.ndarray) and a.size == 1 \
                and not np.iscomplexobj(a):
            return {"kind": "scalar",
                    "scalar": float(a.ravel()[0])}
        a = arr(name, v, "عملوند")
        return {"kind": "sys",
                "sys": make_sys(static_sys(a))}

    def operand_dims(name, node):
        s = eval_nominal(name, node)
        return dims(s)

    # ---------- block constructors ----------
    def parse_name_value(name, args, allowed):
        out = {}
        i = 0
        while i < len(args):
            key = text_arg(name, args[i], "نام ویژگی")
            if key not in allowed:
                err(name, f"ویژگی {key} شناخته نیست")
            if i + 1 >= len(args):
                err(name, f"برای ویژگی {key} مقدار لازم است")
            out[key] = args[i + 1]
            i += 2
        return out

    def wrap_block(b):
        node = {"kind": "block", "block": b}
        wrapped = wrap_tree(b["Type"], node)
        row = dict(wrapped.data[0][0])
        fields = {"Name": b["Name"], "Type": b["Type"]}
        for k in ("NominalValue", "Range", "PlusMinus",
                  "Percentage", "Mode", "Radius", "Bound",
                  "DGM", "Skew", "Size", "WL", "WR",
                  "SampleStateDimension"):
            if k in b:
                fields[k] = b[k]
        fields.update(row)
        return struct(fields)

    def ureal(it, a):
        name = "ureal"
        need(name, a, 2)
        nm = text_arg(name, a[0], "name")
        nom = scalar(name, a[1], "nominalvalue")
        props = parse_name_value(name, a[2:], (
            "Range", "Percent", "Percentage", "PlusMinus",
            "Mode", "AutoSimplify"))
        mode = "PlusMinus"
        if "Range" in props:
            lo, hi = arr(name, props["Range"],
                         "Range").ravel()
            mode = "Range"
        elif "Percent" in props or "Percentage" in props:
            v = props.get("Percent", props.get("Percentage"))
            pv = arr(name, v, "Percentage").ravel()
            if pv.size == 1 and pv[0] < 0:
                err(name, "Percentage نامنفی باشد")
            if pv.size == 1:
                pv = np.array([-pv[0], pv[0]])
            lo = nom + nom * pv[0] / 100.0
            hi = nom + nom * pv[1] / 100.0
            if lo > hi:
                lo, hi = hi, lo
            mode = "Percentage"
        elif "PlusMinus" in props:
            pv = arr(name, props["PlusMinus"],
                     "PlusMinus").ravel()
            if pv.size == 1 and pv[0] < 0:
                err(name, "PlusMinus نامنفی باشد")
            if pv.size == 1:
                pv = np.array([-pv[0], pv[0]])
            lo, hi = nom + pv[0], nom + pv[1]
        else:
            lo, hi = nom - 1.0, nom + 1.0
        if not lo <= nom <= hi or hi < lo:
            err(name, "nominalvalue در Range باشد")
        if "Mode" in props:
            mode = text_arg(name, props["Mode"], "Mode")
        b = {"Name": nm, "Type": "ureal",
             "NominalValue": np.array([[nom]]),
             "Range": np.array([[lo, hi]]),
             "PlusMinus": np.array([[lo - nom, hi - nom]]),
             "Percentage": np.array(
                 [[100 * (lo - nom) / nom if nom else 0.0,
                   100 * (hi - nom) / nom if nom else 0.0]]),
             "Mode": mode}
        return wrap_block(b)

    def ucomplex(it, a):
        name = "ucomplex"
        need(name, a, 2)
        nm = text_arg(name, a[0], "name")
        nom_a = arr(name, a[1], "nominalvalue",
                    complex_ok=True)
        if nom_a.size != 1:
            err(name, "nominalvalue اسکالر باشد")
        nom = complex(nom_a.ravel()[0])
        props = parse_name_value(name, a[2:], (
            "Radius", "Mode", "AutoSimplify"))
        radius = scalar(name, props["Radius"], "Radius") \
            if "Radius" in props else 1.0
        if radius < 0:
            err(name, "Radius نامنفی باشد")
        b = {"Name": nm, "Type": "ucomplex",
             "NominalValue": np.array([[nom]]),
             "Radius": np.array([[radius]])}
        return wrap_block(b)

    def ultidyn(it, a):
        name = "ultidyn"
        need(name, a, 2)
        nm = text_arg(name, a[0], "name")
        size = arr(name, a[1], "ioSize").ravel()
        if size.size != 2 or np.any(size < 1):
            err(name, "ioSize بردار [nout nin] مثبت باشد")
        props = parse_name_value(name, a[2:], (
            "Bound", "SampleStateDimension",
            "SampleStateDim", "Type", "AutoSimplify"))
        bound = scalar(name, props["Bound"], "Bound") \
            if "Bound" in props else 1.0
        if bound < 0:
            err(name, "Bound نامنفی باشد")
        b = {"Name": nm, "Type": "ultidyn",
             "Size": np.array([[size[0], size[1]]], float),
             "Bound": np.array([[bound]]),
             "NominalValue": np.zeros((int(size[0]),
                                       int(size[1])))}
        if "SampleStateDimension" in props or \
                "SampleStateDim" in props:
            v = props.get("SampleStateDimension",
                          props.get("SampleStateDim"))
            b["SampleStateDimension"] = np.array(
                [[scalar(name, v, "SampleStateDimension")]])
        if "Type" in props:
            b["Mode"] = text_arg(name, props["Type"], "Type")
        return wrap_block(b)

    def umat(it, a):
        name = "umat"
        need(name, a, 1, 4)
        if text_of(a[0]) is not None:
            nm = text_arg(name, a[0], "name")
            rest = a[1:]
        else:
            nm = "umat"
            rest = a
        if not rest:
            err(name, "umat(name,nominal) یا umat(nominal) "
                      "باشد")
        nom = arr(name, rest[0], "nominalvalue")
        WL = arr(name, rest[1], "WL") if len(rest) >= 2 \
            else np.eye(nom.shape[0])
        WR = arr(name, rest[2], "WR") if len(rest) >= 3 \
            else np.eye(nom.shape[1])
        if WL.shape[0] != nom.shape[0] \
                or WR.shape[1] != nom.shape[1]:
            err(name, "ابعاد WL و WR با nominal سازگار باشد")
        b = {"Name": nm, "Type": "umat",
             "NominalValue": nom, "WL": WL, "WR": WR}
        return wrap_block(b)

    def umargin(it, a):
        name = "umargin"
        need(name, a, 2)
        nm = text_arg(name, a[0], "name")
        skew = 0.0
        rest = list(a[2:])
        if rest and text_of(rest[0]) is None:
            skew = scalar(name, rest[0], "skew")
            rest = rest[1:]
        props = parse_name_value(name, rest, (
            "Skew", "AutoSimplify"))
        if "Skew" in props:
            skew = scalar(name, props["Skew"], "Skew")
        dgm_a = arr(name, a[1], "DGM").ravel()
        if dgm_a.size == 1:
            alpha = float(dgm_a[0])
        elif dgm_a.size == 2:
            # [gmin gmax] gain margin interval, sigma=skew:
            # alpha from gm2dm relation
            gmin, gmax = dgm_a
            if gmin <= 0 or gmax <= 0:
                err(name, "DGM مثبت باشد")
            # (1-u)/(1+v)=gmin, (1+u)/(1-v)=gmax with
            # u=alpha(1-s)/2, v=alpha(1+s)/2: solve alpha
            s = skew
            # from gmin: 1-gmin = alpha[(1-s)+gmin(1+s)]/2
            alpha = 2 * (1 - gmin) / ((1 - s)
                                      + gmin * (1 + s))
        else:
            err(name, "DGM اسکالر alpha یا [gmin gmax] باشد")
        if alpha < 0:
            err(name, "DGM نامنفی باشد")
        b = {"Name": nm, "Type": "umargin",
             "DGM": np.array([[alpha]]),
             "Skew": np.array([[skew]]),
             "NominalValue": np.array([[1.0]])}
        return wrap_block(b)

    def uss(it, a):
        name = "uss"
        need(name, a, 1, 4)
        if len(a) == 4 and all(
                getattr(v, "fields", None) is None
                or is_uncertain(v) for v in a):
            return ss605(it, a)
        v = a[0]
        if has_tree(v):
            return v
        s = sys_of(name, v, "sys")
        return wrap_tree(name, {"kind": "sys",
                                "sys": make_sys(s)})

    # ---------- operators ----------
    PREV_BINOP = getattr(_mr, "_SYS_BINOP_HOOK", None)
    PREV_UNOP = getattr(_mr, "_SYS_UNOP_HOOK", None)
    PREV_TRANSPOSE = getattr(_mr, "_FIXED_TRANSPOSE_HOOK",
                             None)

    def binop_hook(op, x, y):
        if not (has_tree(x) or has_tree(y)):
            if PREV_BINOP is not None:
                return PREV_BINOP(op, x, y)
            return None
        name = "uncertainty"
        nx = node_of_operand(name, x)
        ny = node_of_operand(name, y)
        if op == "+":
            node = {"kind": "add", "left": nx, "right": ny}
        elif op == "-":
            node = {"kind": "sub", "left": nx, "right": ny}
        elif op == "*":
            if nx["kind"] == "scalar":
                node = {"kind": "scale", "left": ny,
                        "scalar": nx["scalar"]}
            elif ny["kind"] == "scalar":
                node = {"kind": "scale", "left": nx,
                        "scalar": ny["scalar"]}
            else:
                node = {"kind": "series", "left": nx,
                        "right": ny}
        elif op == "/":
            if ny["kind"] == "scalar":
                node = {"kind": "scale", "left": nx,
                        "scalar": 1.0 / ny["scalar"]}
            else:
                node = {"kind": "series", "left": nx,
                        "right": {"kind": "inv",
                                  "left": ny}}
        elif op == "\\":
            node = {"kind": "series",
                    "left": {"kind": "inv", "left": nx},
                    "right": ny}
        elif op == "^":
            if ny["kind"] != "scalar" \
                    or ny["scalar"] != int(ny["scalar"]):
                err(name, "توان سامانه عدد صحیح باشد")
            p = int(ny["scalar"])
            if p == 0:
                d = operand_dims(name, nx)
                return make_sys(eye_sys(d[0]))
            node = nx
            for _ in range(abs(p) - 1):
                node = {"kind": "series", "left": nx,
                        "right": node}
            if p < 0:
                node = {"kind": "inv", "left": node}
        else:
            if PREV_BINOP is not None:
                return PREV_BINOP(op, x, y)
            return None
        return wrap_tree(name, node)

    def unop_hook(op, x):
        if not has_tree(x):
            if PREV_UNOP is not None:
                return PREV_UNOP(op, x)
            return None
        if op == "-":
            return wrap_tree("uncertainty",
                             {"kind": "neg",
                              "left": tree_of(x)})
        if op == "+":
            return x
        if PREV_UNOP is not None:
            return PREV_UNOP(op, x)
        return None

    def transpose_hook(v, conjugate):
        if not has_tree(v):
            if PREV_TRANSPOSE is not None:
                return PREV_TRANSPOSE(v, conjugate)
            return None
        return wrap_tree("uncertainty",
                         {"kind": "transpose",
                          "left": tree_of(v)})

    _mr._SYS_BINOP_HOOK = binop_hook
    _mr._SYS_UNOP_HOOK = unop_hook
    _mr._FIXED_TRANSPOSE_HOOK = transpose_hook

    # ---------- interconnection overrides ----------
    def feedback605(it, a):
        name = "feedback"
        need(name, a, 2, 3)
        if not (has_tree(a[0]) or has_tree(a[1])):
            return call_orig(name, it, a, nout(it))
        sign = -1.0
        if len(a) == 3:
            sign = scalar(name, a[2], "sign")
            if sign not in (-1.0, 1.0):
                err(name, "sign برابر 1 یا -1 باشد")
        node = {"kind": "feedback",
                "left": node_of_operand(name, a[0]),
                "right": node_of_operand(name, a[1]),
                "sign": sign}
        return wrap_tree(name, node)

    def binary_override(kind):
        def fn(it, a):
            name = kind
            need(name, a, 2, 2)
            if not (has_tree(a[0]) or has_tree(a[1])):
                # system + numeric static for cat functions
                if kind in ("horzcat", "vertcat") and (
                        getattr(a[0], "fields", None)
                        is not None
                        or getattr(a[1], "fields", None)
                        is not None):
                    nx = node_of_operand(name, a[0])
                    ny = node_of_operand(name, a[1])
                    node = {"kind": "hcat"
                            if kind == "horzcat" else "vcat",
                            "left": nx, "right": ny}
                    return make_sys(eval_nominal(name, node))
                return call_orig(name, it, a, nout(it))
            node = {"kind": {"series": "series",
                             "parallel": "add",
                             "append": "blkdiag",
                             "blkdiag": "blkdiag",
                             "horzcat": "hcat",
                             "vertcat": "vcat"}[kind],
                    "left": node_of_operand(name, a[0]),
                    "right": node_of_operand(name, a[1])}
            return wrap_tree(name, node)
        return fn

    def lft605(it, a):
        name = "lft"
        need(name, a, 2, 4)
        if not (has_tree(a[0]) or has_tree(a[1])):
            return call_orig(name, it, a, nout(it))
        P = eval_nominal(name, node_of_operand(name, a[0]))
        K = eval_nominal(name, node_of_operand(name, a[1]))
        nu = int(scalar(name, a[2], "nu")) if len(a) >= 3 \
            else min(dims(P)[1], dims(K)[0])
        ny = int(scalar(name, a[3], "ny")) if len(a) >= 4 \
            else min(dims(P)[0], dims(K)[1])
        node = {"kind": "lft",
                "left": node_of_operand(name, a[0]),
                "right": node_of_operand(name, a[1]),
                "scalar": float(nu), "sign": float(ny)}
        return wrap_tree(name, node)

    def augw605(it, a):
        name = "augw"
        need(name, a, 4, 4)
        if not any(has_tree(v) for v in a):
            return call_orig(name, it, a, nout(it))
        weights = []
        for v in a[1:]:
            if is_empty(v):
                weights.append({"kind": "scalar",
                                "scalar": 0.0})
            else:
                weights.append(node_of_operand(name, v))
        node = {"kind": "augw",
                "left": node_of_operand(name, a[0]),
                "num": weights}
        return wrap_tree(name, node)

    def loopsens605(it, a):
        name = "loopsens"
        need(name, a, 2, 2)
        if not (has_tree(a[0]) or has_tree(a[1])):
            return call_orig(name, it, a, nout(it))
        Pn = node_of_operand(name, a[0])
        Cn = node_of_operand(name, a[1])
        P = eval_nominal(name, Pn)
        C = eval_nominal(name, Cn)
        p, m = dims(P)
        ts = P[4]

        def eye_node(n):
            return {"kind": "sys",
                    "sys": make_sys(eye_sys(n, ts))}

        def inv_node(node):
            return {"kind": "inv", "left": node}

        def add_node(x, y):
            return {"kind": "add", "left": x, "right": y}

        def series_node(x, y):
            return {"kind": "series", "left": x, "right": y}

        Si = inv_node(add_node(eye_node(m),
                               series_node(Cn, Pn)))
        So = inv_node(add_node(eye_node(p),
                               series_node(Pn, Cn)))
        Ti = {"kind": "sub", "left": eye_node(m),
              "right": Si}
        To = {"kind": "sub", "left": eye_node(p),
              "right": So}
        PSi = series_node(Pn, Si)
        CSo = series_node(Cn, So)
        CL = feedback_direct(name, P, C, -1.0)
        poles = poles_of(CL)
        fields = {
            "Si": wrap_tree(name, Si),
            "So": wrap_tree(name, So),
            "Ti": wrap_tree(name, Ti),
            "To": wrap_tree(name, To),
            "PSi": wrap_tree(name, PSi),
            "CSo": wrap_tree(name, CSo),
            "Poles": poles.reshape(-1, 1)
            if poles.size else np.zeros((0, 1)),
            "Stable": np.array(
                [[1.0 if is_stable(CL) else 0.0]])}
        return struct(fields)

    def coeff_node(name, v):
        if has_tree(v):
            return tree_of(v)
        a = as_array(v)
        if isinstance(a, np.ndarray) and a.size == 1:
            if np.iscomplexobj(a) and a.ravel()[0].imag:
                err(name, "ضریب مختلط عددی در این گام نیست")
            return {"kind": "scalar",
                    "scalar": float(np.real(a.ravel()[0]))}
        err(name, "ضریب اسکالر یا بلوک نامطمئن باشد")

    def tf605(it, a):
        name = "tf"
        is_cell = [isinstance(v, CellArray)
                   for v in a[:2]]
        if len(a) >= 2 and (has_tree(a[0]) or has_tree(a[1])
                            or any(is_cell)):
            if len(a) >= 3:
                ts = scalar(name, a[2], "Ts")
                if ts > 0:
                    err(name, "tf نامطمئن گسسته در این گام "
                              "نیست (باقی‌ماندهٔ D4)")
            def coeffs(v):
                if isinstance(v, CellArray):
                    return [coeff_node(name, c)
                            for c in v.data[0]]
                if has_tree(v):
                    return [tree_of(v)]
                av = arr(name, v, "ضریب").ravel()
                return [{"kind": "scalar",
                         "scalar": float(x)} for x in av]
            node = {"kind": "tfpoly", "num": coeffs(a[0]),
                    "den": coeffs(a[1])}
            return wrap_tree(name, node)
        return call_orig(name, it, a, nout(it))

    def ss605(it, a):
        name = "ss"
        if len(a) == 1 and has_tree(a[0]):
            return a[0]
        if len(a) >= 4 and any(
                has_tree(v) or isinstance(v, CellArray) for v in a[:4]):
            if len(a) >= 5:
                ts = scalar(name, a[4], "Ts")
                if ts > 0:
                    err(name, "ss نامطمئن گسسته در این گام "
                              "نیست (باقی‌ماندهٔ D4)")
            mats = []
            for v in a[:4]:
                if isinstance(v, CellArray):
                    rows = []
                    for r in v.data[0]:
                        if isinstance(r, CellArray):
                            rows.append([coeff_node(name, c)
                                         for c in r.data[0]])
                        else:
                            rows.append([coeff_node(name, r)])
                    mats.append(rows)
                elif has_tree(v):
                    # umat block as whole matrix
                    row = v.data[0][0]
                    if row.get("Type") == "umat":
                        nom = np.asarray(row["NominalValue"],
                                         float)
                        if nom.shape == (1, 1):
                            mats.append([[tree_of(v)]])
                        else:
                            err(name, "umat چنددرایه‌ای در ss "
                                      "با سلول درایه‌ها ساخته "
                                      "شود")
                    else:
                        mats.append([[tree_of(v)]])
                else:
                    av = arr(name, v, "ماتریس")
                    mats.append(
                        [[{"kind": "scalar",
                           "scalar": float(x)} for x in r]
                         for r in av])
            node = {"kind": "ssmat", "mats": mats}
            return wrap_tree(name, node)
        return call_orig(name, it, a, nout(it))

    # ---------- robust analysis ----------
    def mu_block_specs(blocks):
        """Group occurrences by name -> mu block specs."""
        order = []
        groups = {}
        for b in blocks:
            if b["Name"] not in groups:
                groups[b["Name"]] = []
                order.append(b["Name"])
            groups[b["Name"]].append(b)
        specs = []
        for nm in order:
            occ = groups[nm]
            b = occ[0]
            t = b["Type"]
            if t == "ureal":
                specs.append({"kind": "real",
                              "rows": len(occ),
                              "cols": len(occ),
                              "name": nm, "block": b})
            elif t in ("ucomplex", "umargin"):
                specs.append({"kind": "complex",
                              "rows": len(occ),
                              "cols": len(occ),
                              "name": nm, "block": b})
            elif t == "ultidyn":
                r, c = block_dims(b)
                kind = "realfull" if str(
                    b.get("Mode", "")).lower() == "real" \
                    else "full"
                specs.append({"kind": kind, "rows": r,
                              "cols": c, "repeat": len(occ),
                              "name": nm, "block": b})
            elif t == "umat":
                r, c = block_dims(b)
                specs.append({"kind": "full", "rows": r,
                              "cols": c, "repeat": len(occ),
                              "name": nm, "block": b})
        return specs

    def scale_invariant(blocks):
        for b in blocks:
            if b["Type"] == "umargin":
                return False
            if b["Type"] == "ureal":
                nom = float(np.asarray(b["NominalValue"],
                                       float).ravel()[0])
                lo, hi = np.asarray(b["Range"],
                                    float).ravel()
                if abs(0.5 * (lo + hi) - nom) > 1e-12:
                    return False
        return True

    def mu_peak_system(name, node, scale=1.0, perf_gamma=None,
                       n_grid=70):
        """Peak mu bounds of delta channel (and optional
        performance block at gamma). Returns dict."""
        M, blocks = build_lft(name, node, scale)
        nz = sum(block_dims(b)[0] for b in blocks)
        nw = sum(block_dims(b)[1] for b in blocks)
        P = partition_lft(M, nz, nw)
        specs = mu_block_specs(blocks)
        if perf_gamma is not None:
            specs = specs + [{"kind": "full",
                              "rows": P["nu"],
                              "cols": P["ny"],
                              "name": "__perf__"}]
        nominal = eval_nominal(name, node)

        def M_of_w(w):
            A, B, C, D, ts = M
            if A.shape[0]:
                z = np.exp(1j * w * ts) if ts > 0 else 1j * w
                H = C @ np.linalg.solve(
                    z * np.eye(A.shape[0]) - A, B) + D
            else:
                H = D.astype(complex)
            M11 = H[:nz, :nw]
            if perf_gamma is None:
                return M11
            M12 = H[:nz, nw:]
            M21 = H[nz:, :nw] / perf_gamma
            M22 = H[nz:, nw:] / perf_gamma
            return np.block([[M11, M12], [M21, M22]])

        ws = freq_grid(nominal, n_grid)
        ub, lb, w_ub, w_lb, delta_lb = mu_peak(
            M_of_w, specs, ws)
        return {"ub": ub, "lb": lb, "w_ub": w_ub,
                "w_lb": w_lb, "delta": delta_lb,
                "blocks": blocks, "specs": specs,
                "M": M, "nz": nz, "nw": nw,
                "M_of_w": M_of_w}

    def wcu_from(name, res, margin):
        """Worst-case uncertain values struct from the
        lower-bound delta at the critical frequency."""
        blocks = res["blocks"]
        specs = res["specs"]
        delta = res["delta"]
        # recompute lambda at w_lb for phase correction
        Mm = res["M_of_w"](res["w_lb"])
        # delta may include perf block; trim to delta part
        nz, nw = res["nz"], res["nw"]
        dsub = delta[:nw, :nz] if delta.shape[0] >= nw \
            else delta
        ev = np.linalg.eigvals(Mm[:nz, :nw] @ dsub) \
            if nz else np.array([])
        lam = ev[int(np.argmax(np.abs(ev)))] if ev.size \
            else 1.0
        if lam == 0:
            lam = 1.0
        dstar = dsub / lam
        fields = {}
        r0 = c0 = 0
        seen = {}
        for b in blocks:
            r, c = block_dims(b)
            blk = dstar[r0:r0 + c, c0:c0 + r]
            r0 += c
            c0 += r
            if b["Name"] in seen:
                continue
            seen[b["Name"]] = True
            t = b["Type"]
            if t == "ureal":
                nom = float(np.asarray(b["NominalValue"],
                                       float).ravel()[0])
                lo, hi = np.asarray(b["Range"],
                                    float).ravel()
                ctr = 0.5 * (lo + hi)
                rad = 0.5 * (hi - lo)
                val = nom + margin * ((ctr - nom)
                                      + rad * blk[0, 0].real)
                fields[b["Name"]] = np.array([[val]])
            elif t == "ucomplex":
                nom = complex(np.asarray(b["NominalValue"],
                                         complex).ravel()[0])
                rad = float(np.asarray(b["Radius"], float)
                            .ravel()[0])
                fields[b["Name"]] = np.array(
                    [[nom + margin * rad * blk[0, 0]]])
            elif t == "ultidyn":
                bound = float(np.asarray(b.get("Bound", 1.0),
                                         float).ravel()[0])
                fields[b["Name"]] = make_sys(static_sys(
                    np.real(bound * blk)))
            elif t == "umargin":
                alpha = float(np.asarray(b["DGM"], float)
                              .ravel()[0]) * margin
                sigma = float(np.asarray(b.get("Skew", 0.0),
                                         float).ravel()[0])
                u = alpha * (1 - sigma) / 2
                v = alpha * (1 + sigma) / 2
                d = blk[0, 0]
                fields[b["Name"]] = make_sys(static_sys(
                    np.real(np.array(
                        [[(1 + u * d) / (1 - v * d)]]))))
            elif t == "umat":
                nom = np.asarray(b["NominalValue"], float)
                WL = np.asarray(b["WL"], float)
                WR = np.asarray(b["WR"], float)
                fields[b["Name"]] = np.real(
                    nom + margin * WL @ blk @ WR)
        return struct(fields), dstar

    def robstab_core(name, node):
        blocks = collect_blocks(node)
        if not blocks:
            nominal = eval_nominal(name, node)
            stable = is_stable(nominal)
            return {"LowerBound": math.inf if stable else 0.0,
                    "UpperBound": math.inf if stable else 0.0,
                    "CriticalFrequency": float("nan"),
                    "wcu": struct({}), "delta": None,
                    "res": None}
        if scale_invariant(blocks):
            res = mu_peak_system(name, node, 1.0)
            lb_m = 1.0 / res["ub"] if res["ub"] > 0 \
                else math.inf
            ub_m = 1.0 / res["lb"] if res["lb"] > 0 \
                else math.inf
            wcu, dstar = wcu_from(name, res, ub_m)
            return {"LowerBound": lb_m, "UpperBound": ub_m,
                    "CriticalFrequency": res["w_lb"],
                    "wcu": wcu, "delta": dstar, "res": res}
        # bisect scale m: ub(m) crossing 1 -> lower bound,
        # lb(m) crossing 1 -> upper bound
        def peak(m):
            return mu_peak_system(name, node, m, n_grid=45)
        lo, hi = 0.0, 1.0
        res_hi = peak(hi)
        while res_hi["lb"] < 1.0 and hi < 1e6:
            lo = hi
            hi *= 2
            res_hi = peak(hi)
        res = res_hi
        for _ in range(18):
            mid = 0.5 * (lo + hi)
            res = peak(mid)
            if res["lb"] < 1.0:
                lo = mid
            else:
                hi = mid
        ub_m = hi
        # lower bound from ub crossing
        lo2, hi2 = 0.0, ub_m
        for _ in range(14):
            mid = 0.5 * (lo2 + hi2)
            if peak(mid)["ub"] < 1.0:
                lo2 = mid
            else:
                hi2 = mid
        wcu, dstar = wcu_from(name, res, ub_m)
        return {"LowerBound": lo2, "UpperBound": ub_m,
                "CriticalFrequency": res["w_lb"],
                "wcu": wcu, "delta": dstar, "res": res}

    def robstab(it, a):
        name = "robstab"
        need(name, a, 1, 3)
        node = node_of_operand(name, a[0])
        # optional frequency vector / options accepted;
        # frequency restriction is a labelled remainder
        out = robstab_core(name, node)
        stabmarg = struct({
            "LowerBound": np.array([[out["LowerBound"]]]),
            "UpperBound": np.array([[out["UpperBound"]]]),
            "CriticalFrequency": np.array(
                [[out["CriticalFrequency"]]])})
        info = struct({
            "Sensitivity": struct({}),
            "Report": "کران‌ها از mu با مقیاس‌بندی D و "
                      "بهینه‌سازی Delta؛ حساسیت در این گام "
                      "نیست"})
        return multi_out(it, [stabmarg, out["wcu"], info])

    def wcgain_core(name, node):
        blocks = collect_blocks(node)
        nominal = eval_nominal(name, node)
        g_nom, w_nom = hinf_norm(name, nominal)
        if not blocks:
            return {"LowerBound": g_nom,
                    "UpperBound": g_nom,
                    "CriticalFrequency": w_nom,
                    "wcu": struct({}), "delta": None,
                    "res": None}
        # check robust stability first
        res_inf = mu_peak_system(name, node, 1.0,
                                 perf_gamma=1e12, n_grid=45)
        if res_inf["lb"] >= 1.0:
            return {"LowerBound": math.inf,
                    "UpperBound": math.inf,
                    "CriticalFrequency": res_inf["w_lb"],
                    "wcu": struct({}), "delta": None,
                    "res": res_inf}
        # bisect gamma for ub crossing (upper) and lb
        # crossing (lower)
        def peak(g):
            return mu_peak_system(name, node, 1.0,
                                  perf_gamma=g, n_grid=45)
        lo = max(g_nom, 1e-12)
        hi = lo * 2 + 1e-12
        res_hi = peak(hi)
        while res_hi["ub"] > 1.0 and hi < 1e12:
            lo = hi
            hi *= 2
            res_hi = peak(hi)
        # upper bound: smallest gamma with ub <= 1
        a_, b_ = lo, hi
        for _ in range(11):
            mid = math.sqrt(a_ * b_)
            if peak(mid)["ub"] > 1.0:
                a_ = mid
            else:
                b_ = mid
        gamma_ub = b_
        # lower bound: largest gamma with lb > 1
        a_, b_ = max(g_nom, 1e-12), gamma_ub
        res = peak(a_)
        for _ in range(11):
            mid = math.sqrt(a_ * b_)
            res = peak(mid)
            if res["lb"] > 1.0:
                a_ = mid
            else:
                b_ = mid
        gamma_lb = a_
        res = peak(gamma_lb)
        wcu, dstar = wcu_from(name, res, 1.0)
        return {"LowerBound": gamma_lb,
                "UpperBound": gamma_ub,
                "CriticalFrequency": res["w_lb"],
                "wcu": wcu, "delta": dstar, "res": res}

    def wcgain(it, a):
        name = "wcgain"
        need(name, a, 1, 3)
        node = node_of_operand(name, a[0])
        out = wcgain_core(name, node)
        peak = struct({
            "LowerBound": np.array([[out["LowerBound"]]]),
            "UpperBound": np.array([[out["UpperBound"]]]),
            "CriticalFrequency": np.array(
                [[out["CriticalFrequency"]]])})
        return multi_out(it, [peak, out["wcu"]])

    def robuststab(it, a):
        name = "robuststab"
        need(name, a, 1, 2)
        node = node_of_operand(name, a[0])
        out = robstab_core(name, node)
        stabmarg = struct({
            "UpperBound": np.array([[out["UpperBound"]]]),
            "LowerBound": np.array([[out["LowerBound"]]]),
            "DestabilizingFrequency": np.array(
                [[out["CriticalFrequency"]]])})
        report = (f"حاشیهٔ استواری استوار در "
                  f"[{out['LowerBound']:.6g}, "
                  f"{out['UpperBound']:.6g}]")
        info = struct({"Sensitivity": struct({})})
        return multi_out(it, [stabmarg, out["wcu"], report,
                              info])

    def robustperf(it, a):
        name = "robustperf"
        need(name, a, 1, 2)
        node = node_of_operand(name, a[0])
        blocks = collect_blocks(node)
        if not blocks:
            nominal = eval_nominal(name, node)
            g, w = hinf_norm(name, nominal)
            marg = 1.0 / g if g > 0 else math.inf
            perfmarg = struct({
                "UpperBound": np.array([[marg]]),
                "LowerBound": np.array([[marg]]),
                "DestabilizingFrequency": np.array([[w]])})
            return multi_out(it, [perfmarg, struct({}),
                                  "سامانهٔ اسمی", struct({})])
        # margin m: augmented mu at gamma=1, scale m
        def peak(m):
            return mu_peak_system(name, node, m,
                                  perf_gamma=1.0, n_grid=45)
        lo, hi = 0.0, 1.0
        res = peak(hi)
        while res["lb"] < 1.0 and hi < 1e6:
            lo = hi
            hi *= 2
            res = peak(hi)
        for _ in range(11):
            mid = 0.5 * (lo + hi)
            res = peak(mid)
            if res["lb"] < 1.0:
                lo = mid
            else:
                hi = mid
        ub_m = hi
        lo2, hi2 = 0.0, ub_m
        for _ in range(12):
            mid = 0.5 * (lo2 + hi2)
            if peak(mid)["ub"] < 1.0:
                lo2 = mid
            else:
                hi2 = mid
        wcu, _d = wcu_from(name, res, ub_m)
        perfmarg = struct({
            "UpperBound": np.array([[ub_m]]),
            "LowerBound": np.array([[lo2]]),
            "DestabilizingFrequency": np.array(
                [[res["w_lb"]]])})
        report = (f"حاشیهٔ عملکرد استوار در "
                  f"[{lo2:.6g}, {ub_m:.6g}]")
        return multi_out(it, [perfmarg, wcu, report,
                              struct({"Sensitivity":
                                      struct({})})])

    def wcmargin(it, a):
        name = "wcmargin"
        need(name, a, 1, 3)
        if len(a) >= 2 and getattr(a[1], "fields", None) \
                is not None:
            P = node_of_operand(name, a[0])
            C = node_of_operand(name, a[1])
            sigma = scalar(name, a[2], "sigma") \
                if len(a) == 3 else 0.0
            Li = {"kind": "series", "left": C, "right": P}
            Lo = {"kind": "series", "left": P, "right": C}
            wci = wcmargin_loop(name, Li, sigma)
            wco = wcmargin_loop(name, Lo, sigma)
            return multi_out(it, [wci, wco])
        L = node_of_operand(name, a[0])
        sigma = scalar(name, a[1], "sigma") if len(a) >= 2 \
            else 0.0
        return wcmargin_loop(name, L, sigma)

    def wcmargin_loop(name, Lnode, sigma):
        nominal = eval_nominal(name, Lnode)
        n = dims(nominal)[0]
        blocks = collect_blocks(Lnode)
        if not blocks:
            DM, _MM = diskmargin_mimo(name, nominal, sigma)
            rows = []
            for r in DM.data:
                row = dict(r[0])
                row["WCUnc"] = struct({})
                row["Sensitivity"] = struct({})
                rows.append(row)
            return StructArray(list(rows[0]),
                               [[r] for r in rows])
        rows = []
        for i in range(n):
            def margin_at(alpha):
                b = {"Name": "__wcdisk__", "Type": "umargin",
                     "DGM": np.array([[alpha]]),
                     "Skew": np.array([[sigma]]),
                     "NominalValue": np.array([[1.0]])}
                F = {"kind": "block", "block": b}
                if n == 1:
                    Fdiag = F
                else:
                    parts = []
                    for j in range(n):
                        parts.append(F if j == i else
                                     {"kind": "scalar",
                                      "scalar": 1.0})
                    Fdiag = parts[0]
                    for part in parts[1:]:
                        Fdiag = {"kind": "blkdiag",
                                 "left": Fdiag,
                                 "right": part}
                Lpert = {"kind": "series", "left": Lnode,
                         "right": Fdiag}
                CL = {"kind": "feedback", "left": Lpert,
                      "right": {"kind": "sys",
                                "sys": make_sys(
                                    eye_sys(n, nominal[4]))},
                      "sign": -1.0}
                return robstab_core(name, CL)
            # bisect alpha: margin LowerBound >= 1
            lo, hi = 0.0, 0.5
            out = margin_at(hi)
            while out["LowerBound"] >= 1.0 and hi < 64:
                lo = hi
                hi *= 2
                out = margin_at(hi)
            for _ in range(10):
                mid = 0.5 * (lo + hi)
                out = margin_at(mid)
                if out["LowerBound"] >= 1.0:
                    lo = mid
                else:
                    hi = mid
            alpha_lb = lo
            # upper alpha from margin UpperBound crossing
            lo2, hi2 = alpha_lb, max(hi, alpha_lb * 2)
            for _ in range(8):
                mid = 0.5 * (lo2 + hi2)
                out2 = margin_at(mid)
                if out2["UpperBound"] >= 1.0:
                    lo2 = mid
                else:
                    hi2 = mid
            alpha_ub = hi2
            gmin, gmax = dm_to_dgm(alpha_lb, sigma)
            pm = disk_pm(gmin, gmax) if gmin > 0 else 90.0
            rows.append({
                "GainMargin": np.array([[gmin, gmax]]),
                "PhaseMargin": np.array([[-pm, pm]]),
                "DiskMargin": np.array([[alpha_lb]]),
                "LowerBound": np.array([[alpha_lb]]),
                "UpperBound": np.array([[alpha_ub]]),
                "Frequency": np.array(
                    [[out["CriticalFrequency"]]]),
                "WCUnc": out["wcu"],
                "Sensitivity": struct({})})
        return StructArray(list(rows[0]),
                           [[r] for r in rows])

    def wcsens(it, a):
        name = "wcsens"
        need(name, a, 1, 3)
        if len(a) >= 2 and getattr(a[1], "fields", None) \
                is not None:
            Pn = node_of_operand(name, a[0])
            Cn = node_of_operand(name, a[1])
        else:
            # wcsens(L): P=L, C=I
            Pn = node_of_operand(name, a[0])
            nominal = eval_nominal(name, Pn)
            Cn = {"kind": "sys",
                  "sys": make_sys(eye_sys(dims(nominal)[0],
                                          nominal[4]))}
        P = eval_nominal(name, Pn)
        p, m = dims(P)
        ts = P[4]

        def eye_node(n):
            return {"kind": "sys",
                    "sys": make_sys(eye_sys(n, ts))}

        def inv_node(node):
            return {"kind": "inv", "left": node}

        def add_node(x, y):
            return {"kind": "add", "left": x, "right": y}

        def series_node(x, y):
            return {"kind": "series", "left": x, "right": y}

        sens = {}
        Si = inv_node(add_node(eye_node(m),
                               series_node(Cn, Pn)))
        So = inv_node(add_node(eye_node(p),
                               series_node(Pn, Cn)))
        sens["Si"] = Si
        sens["So"] = So
        sens["Ti"] = {"kind": "sub", "left": eye_node(m),
                      "right": Si}
        sens["To"] = {"kind": "sub", "left": eye_node(p),
                      "right": So}
        sens["PSi"] = series_node(Pn, Si)
        sens["CSo"] = series_node(Cn, So)
        fields = {}
        for key, node in sens.items():
            out = wcgain_core(name, node)
            nominal_s = eval_nominal(name, node)
            bad = nominal_s
            if out["res"] is not None \
                    and out["delta"] is not None:
                # close delta at worst-case delta matrix
                M, blocks = build_lft(name, node, 1.0)
                nz = sum(block_dims(b)[0] for b in blocks)
                nw = sum(block_dims(b)[1] for b in blocks)
                A, B, C, D, ts_ = M
                Dn = out["delta"]
                Bz, Bu = B[:, :nw], B[:, nw:]
                Cz, Cy = C[:nz], C[nz:]
                Dzz, Dzu = D[:nz, :nw], D[:nz, nw:]
                Dyz, Dyu = D[nz:, :nw], D[nz:, nw:]
                try:
                    Mi = np.linalg.inv(
                        np.eye(nz) - Dzz @ Dn)
                    bad = (A + Bz @ Dn @ Mi @ Cz,
                           Bu + Bz @ Dn @ Mi @ Dzu,
                           Cy + Dyz @ Dn @ Mi @ Cz,
                           Dyu + Dyz @ Dn @ Mi @ Dzu, ts_)
                    bad = tuple(np.real(x) if isinstance(
                        x, np.ndarray) else x for x in bad)
                except np.linalg.LinAlgError:
                    bad = nominal_s
            fields[key] = struct({
                "MaximumGain": struct({
                    "LowerBound": np.array(
                        [[out["LowerBound"]]]),
                    "UpperBound": np.array(
                        [[out["UpperBound"]]]),
                    "CriticalFrequency": np.array(
                        [[out["CriticalFrequency"]]])}),
                "BadUncertainValues": out["wcu"],
                "System": make_sys(nominal_s),
                "BadSystem": make_sys(bad),
                "Sensitivity": struct({})})
        return struct(fields)

    # ---------- mussv ----------
    def mussv(it, a):
        name = "mussv"
        need(name, a, 1, 3)
        v = a[0]
        fields = getattr(v, "fields", None)
        block_spec = None
        opt = ""
        for extra in a[1:]:
            if text_of(extra) is not None:
                opt = text_arg(name, extra, "opt")
            else:
                block_spec = arr(name, extra,
                                 "BlockStructure")
        if fields is not None and "ResponseData" in fields:
            row = v.data[0][0]
            resp = np.asarray(row["ResponseData"],
                              dtype=complex)
            if resp.ndim == 2:
                resp = resp[:, :, None]
            specs = mussv_specs(name, block_spec,
                                resp.shape[0])
            bounds = []
            for k in range(resp.shape[2]):
                ub, lb = mu_bounds(resp[:, :, k],
                                   specs)[:2]
                bounds.append([ub, lb])
            bounds = np.array(bounds)
            info = struct({"Options": opt})
            return multi_out(it, [bounds, info])
        if fields is not None:
            s = sys_of(name, v, "M")
            specs = mussv_specs(name, block_spec,
                                dims(s)[0])
            ws = freq_grid(s, 200)
            ub, lb, w_ub, w_lb, _d = mu_peak(
                lambda w: freq_resp(s, w), specs, ws)
            bounds = np.array([[ub, lb]])
            info = struct({
                "CriticalFrequency": np.array([[w_lb]]),
                "Options": opt})
            return multi_out(it, [bounds, info])
        Mm = arr(name, v, "M", complex_ok=True)
        specs = mussv_specs(name, block_spec, Mm.shape[0])
        ub, lb, delta, logd, lam = mu_bounds(Mm, specs)
        bounds = np.array([[ub, lb]])
        info = struct({
            "SpectralRadius": np.array([[lb]]),
            "Delta": delta,
            "Options": opt})
        return multi_out(it, [bounds, info])

    def mussv_specs(name, block_spec, n):
        if block_spec is None:
            return [{"kind": "complex", "rows": 1,
                     "cols": 1} for _ in range(n)]
        if block_spec.ndim != 2 or block_spec.shape[1] != 2:
            err(name, "BlockStructure ماتریس دو ستونی باشد")
        specs = []
        for r, c in block_spec:
            r, c = int(r), int(c)
            if c == 0 and r < 0:
                specs.append({"kind": "real",
                              "rows": -r, "cols": -r})
            elif c == 0 and r > 0:
                specs.append({"kind": "complex",
                              "rows": r, "cols": r})
            elif r > 0 and c > 0:
                specs.append({"kind": "full", "rows": r,
                              "cols": c})
            else:
                err(name, "سطر BlockStructure نادرست است")
        return specs

    # ---------- dksyn / musyn synthesis ----------
    def fit_d_scaling(name, ws, mags):
        """Stable min-phase order-2 fit to |D(jw)| data."""
        ws = np.asarray(ws, float)
        mags = np.asarray(mags, float)
        ok = (ws > 0) & np.isfinite(mags) & (mags > 0)
        ws, mags = ws[ok], mags[ok]
        if ws.size < 4 or np.max(mags) / np.min(mags) < 1.05:
            g = float(np.exp(np.mean(np.log(mags)))) \
                if mags.size else 1.0
            return static_sys(np.array([[g]]))
        optimize = lazy_import("scipy.optimize")
        target = np.log(mags)

        def resid(x):
            g, z1, z2, p1, p2 = x
            lw = np.log(ws)
            val = g + 0.5 * (np.log(ws ** 2 + np.exp(2 * z1))
                             + np.log(ws ** 2
                                      + np.exp(2 * z2))
                             - np.log(ws ** 2
                                      + np.exp(2 * p1))
                             - np.log(ws ** 2
                                      + np.exp(2 * p2))) \
                - (z1 + z2 - p1 - p2)
            return val - target

        x0 = np.array([target.mean(), np.log(np.median(ws)),
                       np.log(np.median(ws)),
                       np.log(np.median(ws)),
                       np.log(np.median(ws))])
        res = optimize.least_squares(resid, x0)
        g, z1, z2, p1, p2 = res.x
        gain = math.exp(g - (z1 + z2 - p1 - p2))
        num = gain * np.polymul([1, math.exp(z1)],
                                [1, math.exp(z2)])
        den = np.polymul([1, math.exp(p1)],
                         [1, math.exp(p2)])
        signal = lazy_import("scipy.signal")
        A, B, C, D = signal.tf2ss(num, den)
        return (np.asarray(A, float), np.asarray(B, float),
                np.asarray(C, float), np.asarray(D, float),
                0.0)

    def dksyn_core(name, node, nmeas, ncont, iterations=4):
        M, blocks = build_lft(name, node, 1.0)
        nz = sum(block_dims(b)[0] for b in blocks)
        nw = sum(block_dims(b)[1] for b in blocks)
        specs = mu_block_specs(blocks)
        nominal = eval_nominal(name, node)
        ts = nominal[4]
        if ts > 0:
            err(name, "dksyn گسسته در این گام نیست "
                      "(باقی‌ماندهٔ D7)")
        # channel groups for D scaling: per spec, row dims
        # (z side) and col dims (w side)
        groups = []
        r0 = c0 = 0
        for sp in specs:
            rep = sp.get("repeat", 1)
            if sp["kind"] in ("full", "realfull"):
                rz = sp["cols"] * rep
                cw = sp["rows"] * rep
            else:
                rz = sp["cols"]
                cw = sp["rows"]
            groups.append((r0, rz, c0, cw))
            r0 += rz
            c0 += cw
        Dsys = [eye_sys(max(rz, 1)) for _r, rz, _c, _w
                in groups]
        best = None
        history = []
        for itn in range(iterations):
            # scaled plant: z' = D z, w = D^-1 w'
            # build via series blkdiag(D, I) * M *
            # blkdiag(D^-1, I) on delta channels only:
            # M inputs [w_delta; w_ex; u], outputs
            # [z_delta; z_ex; y]
            n_ex_in = M[3].shape[1] - nw - ncont
            n_ex_out = M[3].shape[0] - nz - nmeas
            Dblk = None
            for (r0_, rz, _c, _w), ds in zip(groups, Dsys):
                d_i = ds if dims(ds) == (rz, rz) else \
                    block_diag_sys(name, ds, rz) \
                    if dims(ds) == (1, 1) else ds
                Dblk = d_i if Dblk is None else \
                    blkdiag_sys(name, Dblk, d_i)
            if Dblk is None:
                Dblk = eye_sys(0)
            Dinv = inv_sys(name, Dblk) if nz else eye_sys(0)
            left = blkdiag_sys(name, Dblk,
                               eye_sys(n_ex_out + nmeas))
            right = blkdiag_sys(
                name, Dinv, eye_sys(n_ex_in + ncont))
            Pscaled = series(name, left,
                             series(name, M, right))
            K, CLs, gamma, info = synth_hinf(
                name, Pscaled, nmeas, ncont)
            # evaluate robust performance bound
            CLnode = {"kind": "lft", "left": node,
                      "right": {"kind": "sys",
                                "sys": make_sys(K)},
                      "scalar": float(ncont),
                      "sign": float(nmeas)}
            res = mu_peak_system(name, CLnode, 1.0,
                                 perf_gamma=1.0, n_grid=45)
            bnd = res["ub"]
            history.append((bnd, gamma))
            if best is None or bnd < best[0]:
                best = (bnd, K, CLnode)
            if itn == iterations - 1 or not specs:
                break
            # D fit from mu upper bound scalings per freq
            ws = freq_grid(nominal, 60)
            logd_data = [[] for _ in specs]
            w_data = []
            for w in ws:
                if w == 0:
                    continue
                Mm = res["M_of_w"](w)
                ub, lb, _dl, logd, _lam = mu_bounds(
                    Mm, specs + [{"kind": "full",
                                  "rows": n_ex_in,
                                  "cols": n_ex_out,
                                  "name": "__perf__"}])
                w_data.append(w)
                for i in range(len(specs)):
                    logd_data[i].append(logd[i])
            Dsys = []
            for i, sp in enumerate(specs):
                mags = np.exp(np.array(logd_data[i]))
                # normalize geometric mean to 1 per block
                mags = mags / np.exp(np.mean(np.log(mags)))
                Dsys.append(fit_d_scaling(
                    name, np.array(w_data), mags))
        bnd, K, CLnode = best
        return K, CLnode, bnd, history

    def dksyn(it, a):
        name = "dksyn"
        need(name, a, 1, 5)
        node = node_of_operand(name, a[0])
        nominal = eval_nominal(name, node)
        row = a[0].data[0][0] \
            if getattr(a[0], "fields", None) else {}
        nmeas, ncont, rest = partition(
            name, nominal, row, a[1:])
        K, CLnode, bnd, history = dksyn_core(
            name, node, nmeas, ncont)
        clp = wrap_tree(name, CLnode)
        dkinfo = CellArray([[
            struct({"Iteration": np.array([[i + 1]]),
                    "Bnd": np.array([[h[0]]]),
                    "Gamma": np.array([[h[1]]])})
            for i, h in enumerate(history)]])
        return multi_out(it, [make_sys(K), clp,
                              np.array([[bnd]]), dkinfo])

    def musyn605(it, a):
        name = "musyn"
        if len(a) >= 1 and has_tree(a[0]):
            node = node_of_operand(name, a[0])
            nominal = eval_nominal(name, node)
            row = a[0].data[0][0]
            nmeas, ncont, rest = partition(
                name, nominal, row, a[1:])
            K, CLnode, bnd, history = dksyn_core(
                name, node, nmeas, ncont)
            info = struct({
                "Bnd": np.array([[bnd]]),
                "History": np.array(
                    [[h[0] for h in history]])})
            return multi_out(it, [make_sys(K),
                                  wrap_tree(name, CLnode),
                                  info])
        return call_orig(name, it, a, nout(it))

    # ---------- D5/D8: h2syn regularization + discrete ----
    def h2syn_core(name, P, nmeas, ncont, regularize=True):
        A, B, C, D, ts = P
        B1, B2 = B[:, :-ncont], B[:, -ncont:]
        C1, C2 = C[:-nmeas], C[-nmeas:]
        D11, D12 = D[:-nmeas, :-ncont], D[:-nmeas, -ncont:]
        D21, D22 = D[-nmeas:, :-ncont], D[-nmeas:, -ncont:]
        eps = 1e-6
        R = D12.T @ D12
        S = D21 @ D21.T
        if np.linalg.matrix_rank(D12) < ncont:
            if not regularize:
                err(name, "D12 رتبهٔ ستونی کامل ندارد و "
                          "Regularize خاموش است")
            R = R + eps * np.eye(ncont)
        if np.linalg.matrix_rank(D21) < nmeas:
            if not regularize:
                err(name, "D21 رتبهٔ سطری کامل ندارد و "
                          "Regularize خاموش است")
            S = S + eps * np.eye(nmeas)
        if ts > 0:
            X = dare(name, A, B2, C1.T @ C1, R,
                     S=C1.T @ D12)
            F = -np.linalg.solve(
                R + B2.T @ X @ B2, B2.T @ X @ A + D12.T @ C1)
            Y = dare(name, A.T, C2.T, B1 @ B1.T, S,
                     S=B1 @ D21.T)
            Hm = -(A @ Y @ C2.T + B1 @ D21.T) @ np.linalg.inv(
                S + C2 @ Y @ C2.T)
            Kp = (A + B2 @ F + Hm @ C2, -Hm, F,
                  np.zeros((ncont, nmeas)), ts)
        else:
            Ri = np.linalg.inv(R)
            Si = np.linalg.inv(S)
            Abar = A - B2 @ Ri @ D12.T @ C1
            Q = C1.T @ C1 - C1.T @ D12 @ Ri @ D12.T @ C1
            X = care(name, Abar, B2, Q, R)
            F = -Ri @ (B2.T @ X + D12.T @ C1)
            Abar2 = A - B1 @ D21.T @ Si @ C2
            Q2 = B1 @ B1.T - B1 @ D21.T @ Si @ D21 @ B1.T
            Y = care(name, Abar2.T, C2.T, Q2, S)
            Hm = -(Y @ C2.T + B1 @ D21.T) @ Si
            Kp = (A + B2 @ F + Hm @ C2, -Hm, F,
                  np.zeros((ncont, nmeas)), ts)
        Ak, Bk, Ck, Dk, _ = Kp
        try:
            Mrec = np.linalg.inv(np.eye(ncont) + Dk @ D22)
        except np.linalg.LinAlgError:
            err(name, "حلقهٔ جبری D22 تکین است")
        K = (Ak - Bk @ D22 @ Mrec @ Ck,
             Bk - Bk @ D22 @ Mrec @ Dk,
             Mrec @ Ck, Mrec @ Dk, ts)
        return K, X, Y

    def h2syn605(it, a):
        name = "h2syn"
        need(name, a, 1, 5)
        P, row = parse_sys(name, a[0], "P")
        nmeas, ncont, rest = partition(name, P, row, a[1:])
        opts = {"Display": "off", "Regularize": "on",
                "Scaling": "on"}
        for v in rest:
            if getattr(v, "fields", None) is not None:
                r = v.data[0][0]
                for k in opts:
                    if k in r:
                        opts[k] = text_arg(name, r[k], k) \
                            if text_of(r[k]) is not None \
                            else r[k]
        A, B, C, D, ts = P
        D11 = D[:-nmeas, :-ncont]
        regularize = str(opts["Regularize"]).lower() != "off"
        if ts == 0 and not np.any(D11 != 0) and regularize:
            return call_orig(name, it, a, nout(it))
        if np.any(D11 != 0) and not regularize:
            err(name, "D11 ناصفر است و Regularize خاموش "
                      "است؛ نرم H2 حلقهٔ بسته بی‌نهایت است")
        # regularized plant: D11 := 0 (feedthrough removed),
        # eps weights for rank-deficient D12/D21 in core
        Preg = (A, B, C,
                np.block([[np.zeros_like(D11),
                           D[:-nmeas, -ncont:]],
                          [D[-nmeas:, :]]]), ts)
        K, X, Y = h2syn_core(name, Preg, nmeas, ncont,
                             regularize)
        CL = lft_ss(name, P, K, ncont, nmeas)
        CLreg = lft_ss(name, Preg, K, ncont, nmeas)
        if not is_stable(CL):
            err(name, "حلقهٔ بسته پایدار نشد")
        # With D11 nonzero the original closed loop has
        # nonzero feedthrough and infinite H2 norm; the
        # reported gamma is the regularized plant's, as
        # in MATLAB's regularization.
        gamma = h2_norm(name, CLreg) \
            if np.any(D11 != 0) else h2_norm(name, CL)
        info = struct({
            "X": X, "Y": Y,
            "Preg": make_sys(Preg),
            "Regularized": np.array(
                [[1.0 if np.any(D11 != 0) else 0.0]]),
            "GammaRegularized": np.array(
                [[h2_norm(name, CLreg)]])})
        if str(opts["Display"]).lower() == "on":
            print(f"h2syn: gamma = {gamma:.6g}")
        return multi_out(it, [make_sys(K), make_sys(CL),
                              np.array([[gamma]]), info])

    # ---------- D8: fitmagfrd wt/focus/discrete ----------
    def fitmagfrd605(it, a):
        name = "fitmagfrd"
        need(name, a, 2, 5)
        v = a[0]
        fields = getattr(v, "fields", None)
        wt = None
        focus = None
        if len(a) >= 3 and not is_empty(a[2]):
            wt = arr(name, a[2], "wt").ravel()
        if len(a) >= 4 and not is_empty(a[3]):
            focus = arr(name, a[3], "focus").ravel()
        ts = 0.0
        if fields is not None:
            row = v.data[0][0]
            ts = float(np.asarray(row.get("Ts", 0.0), float)
                       .ravel()[0])
        if wt is None and focus is None and ts == 0:
            return call_orig(name, it, a, nout(it))
        if fields is None or "ResponseData" not in fields:
            err(name, "fitmagfrd مدل frd می‌خواهد")
        row = v.data[0][0]
        resp = np.asarray(row["ResponseData"],
                          dtype=complex).ravel()
        w = np.asarray(row["Frequency"], float).ravel()
        order = int(scalar(name, a[1], "order"))
        if order < 0:
            err(name, "order نامنفی باشد")
        if wt is None:
            wt = np.ones_like(w)
        if wt.size != w.size:
            err(name, "wt هم‌اندازهٔ بردار بسامد باشد")
        mask = np.ones_like(w, dtype=bool)
        if focus is not None:
            if focus.size != 2:
                err(name, "focus بردار [wmin wmax] باشد")
            mask = (w >= focus[0]) & (w <= focus[1])
            if np.sum(mask) < 3:
                err(name, "focus دست‌کم سه نقطهٔ بسامدی "
                          "داشته باشد")
        target = np.log(np.maximum(np.abs(resp), 1e-300))
        optimize = lazy_import("scipy.optimize")
        # parametrize poles/zeros: real roots and pairs
        n_pair = order // 2
        n_real = order - 2 * n_pair

        def unpack(x):
            # returns (loggain, zeros list, poles list)
            pos = 1
            zeros = []
            poles = []
            for lst in (zeros, poles):
                for _ in range(n_real):
                    lst.append(-math.exp(x[pos]))
                    pos += 1
                for _ in range(n_pair):
                    re = -math.exp(x[pos])
                    im = math.exp(x[pos + 1])
                    lst.append(complex(re, im))
                    lst.append(complex(re, -im))
                    pos += 2
            return x[0], zeros, poles

        def model_logmag(x, ww):
            g, zeros, poles = unpack(x)
            if ts > 0:
                z = np.exp(1j * ww * ts)
                val = np.full_like(ww, g, dtype=float)
                for zz in zeros:
                    # map continuous root to discrete
                    zd = np.exp(zz * ts)
                    val = val + np.log(np.abs(z - zd))
                for pp in poles:
                    pd = np.exp(pp * ts)
                    val = val - np.log(np.abs(z - pd))
                return val
            val = np.full_like(ww, g, dtype=float)
            for zz in zeros:
                val = val + 0.5 * np.log(ww ** 2
                                         + abs(zz) ** 2
                                         - 2 * zz.imag * 0) \
                    if zz.imag == 0 else val
            # exact: |jw - z|
            val = np.full_like(ww, g, dtype=float)
            for zz in zeros:
                val = val + np.log(np.abs(1j * ww - zz))
            for pp in poles:
                val = val - np.log(np.abs(1j * ww - pp))
            return val

        w0 = np.median(w[mask & (w > 0)]) \
            if np.any(mask & (w > 0)) else 1.0
        npar = 1 + 2 * (n_real + 2 * n_pair)
        x0 = np.zeros(npar)
        x0[0] = np.mean(target[mask])
        x0[1:] = math.log(w0)
        res = optimize.least_squares(
            lambda x: np.sqrt(wt[mask]) * (
                model_logmag(x, w[mask]) - target[mask]),
            x0)
        g, zeros, poles = unpack(res.x)
        gain = math.exp(g)
        if ts > 0:
            zd = [np.exp(z * ts) for z in zeros]
            pd = [np.exp(p * ts) for p in poles]
            num = gain * np.poly(zd) if zd else \
                np.array([gain])
            den = np.poly(pd) if pd else np.array([1.0])
            signal = lazy_import("scipy.signal")
            A, B, C, D = signal.tf2ss(np.real(num),
                                      np.real(den))
            return make_sys((np.asarray(A, float),
                             np.asarray(B, float),
                             np.asarray(C, float),
                             np.asarray(D, float), ts))
        num = gain * np.poly(zeros) if zeros else \
            np.array([gain])
        den = np.poly(poles) if poles else np.array([1.0])
        signal = lazy_import("scipy.signal")
        A, B, C, D = signal.tf2ss(np.real(num), np.real(den))
        return make_sys((np.asarray(A, float),
                         np.asarray(B, float),
                         np.asarray(C, float),
                         np.asarray(D, float), 0.0))

    # ---------- D7: tunable blocks ----------
    def param_struct(pname, value, free=1.0, minimum=-math.inf,
                     maximum=math.inf):
        return struct({
            "Name": pname,
            "Value": np.asarray(value, float),
            "Minimum": np.array([[minimum]], float)
            if np.isscalar(minimum) else np.asarray(
                minimum, float),
            "Maximum": np.array([[maximum]], float)
            if np.isscalar(maximum) else np.asarray(
                maximum, float),
            "Free": np.full(np.asarray(value, float).shape,
                            free, float)
            if np.isscalar(free) else np.asarray(
                free, float),
            "Scale": np.array([[1.0]])})

    def wrap_tunable(name, blk_fields, node):
        wrapped = wrap_tree(name, node)
        # Block parameter fields win over the wrapped
        # system's fields of the same name (tunableTF
        # Numerator/Denominator are parameter objects
        # with .Value, not coefficient rows).
        fields = dict(wrapped.data[0][0])
        fields.update(blk_fields)
        return struct(fields)

    def tunablePID(it, a):
        name = "tunablePID"
        need(name, a, 2, 3)
        nm = text_arg(name, a[0], "name")
        ts = 0.0
        vals = {"Kp": 0.0, "Ki": 0.001, "Kd": 0.0, "Tf": 1.0}
        if getattr(a[1], "fields", None) is not None:
            # tunablePID(name, sys)
            s = sys_of(name, a[1], "sys")
            ts = s[4]
            row = a[1].data[0][0]
            for k in vals:
                if k in row:
                    vals[k] = float(np.asarray(
                        row[k], float).ravel()[0])
            typ = "pid"
        else:
            typ = text_arg(name, a[1], "type").lower()
            if len(a) == 3:
                ts = scalar(name, a[2], "Ts")
        free = {"Kp": 1.0, "Ki": 1.0, "Kd": 1.0, "Tf": 1.0}
        if typ == "p":
            vals["Ki"] = vals["Kd"] = 0.0
            vals["Tf"] = 1.0
            free.update({"Ki": 0.0, "Kd": 0.0, "Tf": 0.0})
        elif typ == "i":
            vals["Kp"] = vals["Kd"] = 0.0
            vals["Tf"] = 1.0
            free.update({"Kp": 0.0, "Kd": 0.0, "Tf": 0.0})
        elif typ == "pi":
            vals["Kd"] = 0.0
            vals["Tf"] = 1.0
            free.update({"Kd": 0.0, "Tf": 0.0})
        elif typ == "pd":
            vals["Ki"] = 0.0
            free.update({"Ki": 0.0})
        elif typ == "pid":
            pass
        else:
            err(name, "type یکی از p و i و pi و pd و pid "
                      "باشد")
        blk = {"Name": nm, "Type": "tunablePID",
               "Ts": np.array([[ts]])}
        for k in ("Kp", "Ki", "Kd", "Tf"):
            blk[k] = param_struct(
                k, np.array([[vals[k]]]), free[k],
                minimum=0.0 if k == "Tf" else -math.inf)
        node = {"kind": "tunable",
                "tunable": struct(blk)}
        return wrap_tunable(name, blk, node)

    def tunableGain(it, a):
        name = "tunableGain"
        need(name, a, 1, 2)
        nm = text_arg(name, a[0], "name")
        gain = np.array([[1.0]])
        if len(a) == 2:
            v = arr(name, a[1], "gain/size")
            if v.size == 2 and np.all(v == np.round(v)) \
                    and np.all(v >= 1) and v[0, 0] != 1 \
                    or (v.shape == (1, 2)
                        and np.all(v >= 1)
                        and np.max(v) > 1):
                gain = np.ones((int(v.ravel()[0]),
                                int(v.ravel()[1])))
            else:
                gain = v
        blk = {"Name": nm, "Type": "tunableGain",
               "Ts": np.array([[0.0]]),
               "Gain": param_struct(
                   "Gain", gain, np.ones_like(gain),
                   minimum=np.full_like(gain, -math.inf),
                   maximum=np.full_like(gain, math.inf))}
        node = {"kind": "tunable", "tunable": struct(blk)}
        return wrap_tunable(name, blk, node)

    def tunableTF(it, a):
        name = "tunableTF"
        need(name, a, 2, 4)
        nm = text_arg(name, a[0], "name")
        ts = 0.0
        if getattr(a[1], "fields", None) is not None:
            s = sys_of(name, a[1], "sys")
            ts = s[4]
            row = a[1].data[0][0]
            if "Numerator" not in row:
                err(name, "sys مدل tf باشد")
            num = np.asarray(row["Numerator"], float)
            den = np.asarray(row["Denominator"], float)
        else:
            npole = int(scalar(name, a[1], "np"))
            nzero = int(scalar(name, a[2], "nz")) \
                if len(a) >= 3 else npole
            if len(a) == 4:
                ts = scalar(name, a[3], "Ts")
            num = np.zeros((1, nzero + 1))
            num[0, -1] = 1.0
            den = np.zeros((1, npole + 1))
            den[0, 0] = 1.0
            den[0, -1] = 1.0
        free_num = np.ones_like(num)
        free_den = np.ones_like(den)
        free_den[0, 0] = 0.0
        blk = {"Name": nm, "Type": "tunableTF",
               "Ts": np.array([[ts]]),
               "Numerator": param_struct(
                   "Numerator", num, free_num,
                   minimum=np.full_like(num, -math.inf),
                   maximum=np.full_like(num, math.inf)),
               "Denominator": param_struct(
                   "Denominator", den, free_den,
                   minimum=np.full_like(den, -math.inf),
                   maximum=np.full_like(den, math.inf))}
        node = {"kind": "tunable", "tunable": struct(blk)}
        return wrap_tunable(name, blk, node)

    def tunable_params(node):
        """List of (blockname, paramname, index, x0, lo, hi)
        for free parameters."""
        tunables = collect_tunables(node)
        params = []
        for bname, blk in tunables.items():
            row = blk.data[0][0]
            for pname in ("Kp", "Ki", "Kd", "Tf", "Gain",
                          "Numerator", "Denominator"):
                if pname not in row:
                    continue
                prow = row[pname].data[0][0]
                value = np.asarray(prow["Value"], float)
                free = np.asarray(prow["Free"], float)
                minimum = np.asarray(prow["Minimum"], float)
                maximum = np.asarray(prow["Maximum"], float)
                for idx in np.ndindex(value.shape):
                    if free[idx]:
                        lo = minimum[idx] \
                            if minimum.shape == value.shape \
                            else minimum.ravel()[0]
                        hi = maximum[idx] \
                            if maximum.shape == value.shape \
                            else maximum.ravel()[0]
                        params.append({
                            "block": bname, "param": pname,
                            "idx": idx,
                            "x0": float(value[idx]),
                            "lo": float(lo), "hi": float(hi)})
        return params, tunables

    def params_dict(node, params, x):
        tunables = collect_tunables(node)
        out = {}
        for bname, blk in tunables.items():
            row = blk.data[0][0]
            out[bname] = {}
            for pname in ("Kp", "Ki", "Kd", "Tf", "Gain",
                          "Numerator", "Denominator"):
                if pname in row:
                    out[bname][pname] = np.asarray(
                        row[pname].data[0][0]["Value"],
                        float).copy()
        for p, v in zip(params, x):
            out[p["block"]][p["param"]][p["idx"]] = v
        return out

    def update_tunables(node, pdict):
        k = node["kind"]
        if k == "tunable":
            row = dict(node["tunable"].data[0][0])
            bname = row["Name"]
            if bname in pdict:
                for pname, value in pdict[bname].items():
                    if pname in row:
                        prow = dict(row[pname].data[0][0])
                        prow["Value"] = np.asarray(value,
                                                   float)
                        row[pname] = struct(prow)
            return {"kind": "tunable",
                    "tunable": struct(row)}
        out = dict(node)
        for key in ("left", "right"):
            if key in node:
                out[key] = update_tunables(node[key], pdict)
        return out

    def grid_hinf(s, n=120):
        ws = freq_grid(s, n)
        best = 0.0
        for w in ws:
            try:
                val = np.linalg.svd(freq_resp(s, w),
                                    compute_uv=False)[0]
            except np.linalg.LinAlgError:
                return math.inf
            best = max(best, float(val))
        return best

    def goal_value(name, goal, CL):
        gtype = goal.get("Type", "Gain")
        if gtype == "Gain":
            bound = float(np.asarray(
                goal.get("Bound", 1.0), float).ravel()[0])
            return grid_hinf(CL) / bound
        if gtype == "Tracking":
            bw = float(np.asarray(
                goal.get("Bandwidth", 1.0), float).ravel()[0])
            maxerr = float(np.asarray(
                goal.get("MaxError", 0.01), float).ravel()[0])
            # weight W(s) = (s/bw + ... ) sensitivity-like:
            # ||W (1-CL)||inf with W dc=1/maxerr, hf=0.5
            W = None
            signal = lazy_import("scipy.signal")
            num = np.array([0.5, bw / maxerr * 0 + bw])
            # W(s) = (s/2 + bw)/(s + bw*maxerr) approx:
            num = np.array([0.5, bw])
            den = np.array([1.0, bw * maxerr])
            A, B, C, D = signal.tf2ss(num, den)
            W = (np.asarray(A, float), np.asarray(B, float),
                 np.asarray(C, float), np.asarray(D, float),
                 0.0)
            p = dims(CL)[0]
            Wb = block_diag_sys(name, W, p) if p > 1 else W
            err_sys = add_sys(name, eye_sys(p), CL, -1.0)
            return grid_hinf(series(name, Wb, err_sys))
        if gtype == "Margins":
            # handled by caller via loop; here disk margin
            # of CL treated as loop
            DM, MM = diskmargin_mimo(name, CL, 0.0)
            alpha = float(np.asarray(
                MM.data[0][0]["DiskMargin"], float)
                .ravel()[0])
            target = float(np.asarray(
                goal.get("Bound", 0.5), float).ravel()[0])
            return target / alpha if alpha > 0 else math.inf
        err(name, f"نوع هدف {gtype} شناخته نیست؛ Gain و "
                  "Tracking و Margins در این گام‌اند")

    def parse_goals(name, v):
        if v is None or is_empty(v):
            return []
        goals = []
        if isinstance(v, CellArray):
            for c in v.data[0]:
                goals.append(c.data[0][0])
            return goals
        if getattr(v, "fields", None) is not None:
            for r in v.data:
                goals.append(r[0])
            return goals
        err(name, "هدف‌ها ساختار یا سلول ساختار باشند؛ "
                  "TuningGoal در این گام نیست")

    def systune(it, a):
        name = "systune"
        need(name, a, 1, 4)
        node = node_of_operand(name, a[0])
        soft = parse_goals(name, a[1]) if len(a) >= 2 \
            else []
        hard = parse_goals(name, a[2]) if len(a) >= 3 \
            else []
        if not soft and not hard:
            soft = [{"Type": "Gain",
                     "Bound": np.array([[1.0]])}]
        params, _tun = tunable_params(node)
        if not params:
            err(name, "پارامتر آزاد قابل‌تنظیمی در CL0 نیست")
        optimize = lazy_import("scipy.optimize")
        x0 = np.array([p["x0"] for p in params])
        bounds = []
        for p in params:
            scale = max(10.0, 100 * abs(p["x0"]))
            lo = p["lo"] if np.isfinite(p["lo"]) else -scale
            hi = p["hi"] if np.isfinite(p["hi"]) else scale
            if p["param"] == "Tf":
                lo = max(lo, 1e-6)
            bounds.append((lo, hi))

        def evaluate(x):
            pdict = params_dict(node, params, x)
            try:
                CL = eval_nominal(name, node, pdict)
            except Exception:
                return 1e6, [1e6], [1e6]
            if not is_stable(CL):
                poles = poles_of(CL)
                pen = 100 + max(0.0, float(
                    np.max(poles.real)) if poles.size else 0)
                return pen, [pen], [pen]
            soft_vals = [goal_value(name, g, CL)
                         for g in soft]
            hard_vals = [goal_value(name, g, CL)
                         for g in hard]
            f_soft = max(soft_vals) if soft_vals else 0.0
            pen = sum(100 * max(0.0, h - 1) ** 2
                      for h in hard_vals)
            return f_soft + pen, soft_vals, hard_vals

        best_x, best_f = x0, evaluate(x0)[0]
        rng = np.random.default_rng(605)
        starts = [x0]
        for _ in range(4):
            starts.append(np.clip(
                x0 * rng.uniform(0.3, 3.0, size=len(x0))
                + rng.normal(0, 0.1, size=len(x0)),
                [b[0] for b in bounds],
                [b[1] for b in bounds]))
        for xs in starts:
            res = optimize.minimize(
                lambda x: evaluate(x)[0], xs,
                method="Nelder-Mead",
                options={"maxiter": 800, "xatol": 1e-6,
                         "fatol": 1e-8})
            x = np.clip(res.x, [b[0] for b in bounds],
                        [b[1] for b in bounds])
            f = evaluate(x)[0]
            if f < best_f:
                best_f, best_x = f, x
        _f, soft_vals, hard_vals = evaluate(best_x)
        f_soft = max(soft_vals) if soft_vals else 0.0
        g_hard = max(hard_vals) if hard_vals else 0.0
        pdict = params_dict(node, params, best_x)
        tuned = update_tunables(node, pdict)
        info = struct({
            "SoftValues": np.array([soft_vals], float),
            "HardValues": np.array([hard_vals], float),
            "Iterations": np.array([[len(starts)]])})
        return multi_out(it, [wrap_tree(name, tuned),
                              np.array([[f_soft]]),
                              np.array([[g_hard]]), info])

    def looptune(it, a):
        name = "looptune"
        need(name, a, 3, 5)
        Gnode = node_of_operand(name, a[0])
        Cnode = node_of_operand(name, a[1])
        wc_a = arr(name, a[2], "wc").ravel()
        if wc_a.size == 1:
            wc = float(wc_a[0])
        elif wc_a.size == 2:
            wc = math.sqrt(wc_a[0] * wc_a[1])
        else:
            err(name, "wc اسکالر یا [wmin wmax] باشد")
        if wc <= 0:
            err(name, "wc مثبت باشد")
        G = eval_nominal(name, Gnode)
        p, m = dims(G)
        params, _tun = tunable_params(Cnode)
        if not params:
            err(name, "C0 پارامتر آزاد قابل‌تنظیم داشته "
                      "باشد")
        optimize = lazy_import("scipy.optimize")
        signal = lazy_import("scipy.signal")
        # weights: W1 sensitivity, W2 control, W3 comp.
        def wsys(num, den):
            A, B, C, D = signal.tf2ss(
                np.array(num, float), np.array(den, float))
            return (np.asarray(A, float),
                    np.asarray(B, float),
                    np.asarray(C, float),
                    np.asarray(D, float), 0.0)
        W1 = wsys([0.5, wc], [1.0, 0.01 * wc])
        W3 = wsys([1.0 / wc, 0.0], [1.0 / (10 * wc), 1.0])

        def gamma_of(x):
            pdict = params_dict(Cnode, params, x)
            try:
                C = eval_nominal(name, Cnode, pdict)
            except Exception:
                return 1e6
            L = series(name, G, C)
            CL = feedback_direct(name, G, C, -1.0)
            if not is_stable(CL):
                poles = poles_of(CL)
                return 100 + max(0.0, float(
                    np.max(poles.real)) if poles.size else 0)
            ws = freq_grid(L, 140)
            best = 0.0
            for w in ws:
                Lv = freq_resp(L, w)
                Cv = freq_resp(C, w)
                So = np.linalg.inv(np.eye(p) + Lv)
                To = Lv @ So
                w1 = freq_resp(W1, w)[0, 0]
                w3 = freq_resp(W3, w)[0, 0]
                stack = np.vstack([w1 * So,
                                   0.01 * Cv @ So,
                                   w3 * To])
                best = max(best, float(np.linalg.svd(
                    stack, compute_uv=False)[0]))
            return best

        x0 = np.array([pp["x0"] for pp in params])
        bounds = []
        for pp in params:
            scale = max(10.0, 100 * abs(pp["x0"]))
            lo = pp["lo"] if np.isfinite(pp["lo"]) else -scale
            hi = pp["hi"] if np.isfinite(pp["hi"]) else scale
            if pp["param"] == "Tf":
                lo = max(lo, 1e-6)
            bounds.append((lo, hi))
        best_x, best_f = x0, gamma_of(x0)
        rng = np.random.default_rng(605)
        starts = [x0] + [np.clip(
            x0 * rng.uniform(0.3, 3.0, size=len(x0))
            + rng.normal(0, 0.1, size=len(x0)),
            [b[0] for b in bounds], [b[1] for b in bounds])
            for _ in range(4)]
        for xs in starts:
            res = optimize.minimize(
                gamma_of, xs, method="Nelder-Mead",
                options={"maxiter": 600, "xatol": 1e-6,
                         "fatol": 1e-8})
            x = np.clip(res.x, [b[0] for b in bounds],
                        [b[1] for b in bounds])
            f = gamma_of(x)
            if f < best_f:
                best_f, best_x = f, x
        pdict = params_dict(Cnode, params, best_x)
        tuned_C = update_tunables(Cnode, pdict)
        C = eval_nominal(name, tuned_C)
        L = series(name, G, C)
        # achieved crossover (SISO or sigma_min=1)
        ws = np.logspace(-4, 5, 4000)
        gains = [np.linalg.svd(freq_resp(L, w),
                               compute_uv=False)[-1]
                 for w in ws]
        w_cross = float("nan")
        for i in range(len(ws) - 1):
            if (gains[i] - 1) * (gains[i + 1] - 1) < 0:
                w_cross = float(ws[i])
                break
        DM, MM = diskmargin_mimo(name, L, 0.0)
        info = struct({
            "wc": np.array([[wc]]),
            "CrossoverFrequency": np.array([[w_cross]]),
            "DiskMargin": MM.data[0][0]["DiskMargin"],
            "Gamma": np.array([[best_f]])})
        if nout(it) <= 1:
            return wrap_tree(name, tuned_C)
        if nout(it) == 2:
            return multi_out(it, [wrap_tree(name, tuned_C),
                                  np.array([[best_f]])])
        return multi_out(it, [a[0],
                              wrap_tree(name, tuned_C),
                              np.array([[best_f]]), info])

    def ncfmargin605(it, a):
        name = "ncfmargin"
        need(name, a, 2, 4)
        P = sys_of(name, a[0], "P")
        C = sys_of(name, a[1], "C")
        sign = -1.0
        for v in a[2:]:
            val = scalar(name, v, "sign/tol")
            if val in (-1.0, 1.0):
                sign = val
            elif not 0 < val < 1:
                err(name, "sign یکی از -1 و +1 و tol در "
                          "(0,1) باشد")
        if sign > 0:
            C = neg_sys(C)
        p, m = dims(P)
        ts = P[4]
        CL = feedback_direct(name, P, C, -1.0)
        if not is_stable(CL):
            return multi_out(it, [np.array([[0.0]]),
                                  np.array([[float("nan")]])])
        Li = series(name, C, P)
        Lo = series(name, P, C)
        Si = inv_sys(name, add_sys(name, eye_sys(m, ts), Li))
        So = inv_sys(name, add_sys(name, eye_sys(p, ts), Lo))
        To = add_sys(name, eye_sys(p, ts), So, sign=-1.0)
        PSi = series(name, P, Si)
        CSo = series(name, C, So)
        T = vcat(name, hcat(name, To, PSi),
                 hcat(name, CSo, Si))
        ws = np.concatenate([[0.0],
                             np.logspace(-7, 7, 2400)])
        vals = []
        for w in ws:
            try:
                val = np.linalg.svd(freq_resp(T, w),
                                    compute_uv=False)[0]
            except np.linalg.LinAlgError:
                val = 0.0
            vals.append(val if np.isfinite(val) else 0.0)
        i = int(np.argmax(vals))
        gamma = float(vals[i])
        w_peak = float(ws[i])
        optimize = lazy_import("scipy.optimize")
        if 0 < i < len(ws) - 1 and ws[i] > 0:
            res = optimize.minimize_scalar(
                lambda lw: -np.linalg.svd(
                    freq_resp(T, math.exp(lw)),
                    compute_uv=False)[0],
                bounds=(math.log(ws[i - 1]),
                        math.log(ws[i + 1])),
                method="bounded")
            if -res.fun > gamma:
                gamma = float(-res.fun)
                w_peak = math.exp(res.x)
        b = 1.0 / gamma if gamma > 0 else math.inf
        return multi_out(it, [np.array([[b]]),
                              np.array([[w_peak]])])

    # ---------- registration ----------
    override("hinfsyn", hinfsyn605,
             "صورت سامانه‌ای hinfsyn(P,nmeas,ncont) با "
             "دو ریکاتی تعمیم‌یافته و gamTry و gamRange و "
             "گزینه‌های hinfsynOptions افزوده شد؛ صورت "
             "هفت‌ماتریسی به نسخهٔ پیشین سپرده می‌شود.")
    override("diskmargin", diskmargin605,
             "diskmargin(L) برای چندورودی‌چندخروجی DM "
             "حلقه‌به‌حلقه و MM چندحلقه می‌دهد و "
             "diskmargin(P,C) حاشیهٔ هم‌زمان ورودی‌خروجی "
             "MMIO است؛ WorstPerturbation مدل ss است.",
             arity=(-1, 2))
    override("h2syn", h2syn605,
             "منظم‌سازی خودکار D11 ناصفر و اثر گزینه‌های "
             "h2synOptions و صورت گسسته افزوده شد؛ حالت "
             "منظم پیوسته به نسخهٔ پیشین سپرده می‌شود.")
    override("lncf", lncf605,
             "صورت گسستهٔ تجزیهٔ هم‌اول نرمال چپ افزوده "
             "شد.")
    override("rncf", rncf605,
             "صورت گسستهٔ تجزیهٔ هم‌اول نرمال راست "
             "افزوده شد.")
    override("fitmagfrd", fitmagfrd605,
             "wt و focus و صورت گسسته و قطب‌های مختلط "
             "افزوده شد؛ حالت پیش‌فرض پیوسته به نسخهٔ "
             "پیشین سپرده می‌شود.")
    override("feedback", feedback605,
             "پس‌خور سامانه‌های نامطمئن و قابل‌تنظیم "
             "افزوده شد.")
    override("series", binary_override("series"),
             "اتصال سری سامانه‌های نامطمئن و قابل‌تنظیم "
             "افزوده شد.")
    override("parallel", binary_override("parallel"),
             "اتصال موازی سامانه‌های نامطمئن و "
             "قابل‌تنظیم افزوده شد.")
    override("append", binary_override("append"),
             "append سامانه‌های نامطمئن و قابل‌تنظیم "
             "افزوده شد.")
    override("blkdiag", binary_override("blkdiag"),
             "blkdiag سامانه‌های نامطمئن و قابل‌تنظیم "
             "افزوده شد.")
    override("horzcat", binary_override("horzcat"),
             "horzcat سامانه با عدد و سامانه‌های "
             "نامطمئن و قابل‌تنظیم افزوده شد.")
    override("vertcat", binary_override("vertcat"),
             "vertcat سامانه با عدد و سامانه‌های "
             "نامطمئن و قابل‌تنظیم افزوده شد.")
    override("lft", lft605,
             "lft گیاه نامطمئن با کنترل‌کننده افزوده شد.")
    override("augw", augw605,
             "augw گیاه نامطمئن با یک رخداد عدم‌قطعیت "
             "افزوده شد.")
    override("loopsens", loopsens605,
             "حساسیت‌های سامانهٔ نامطمئن افزوده شد.")
    override("tf", tf605,
             "tf با ضریب‌های سلولی نامطمئن مانند "
             "tf(18,{1,1.8,k}) افزوده شد.")
    override("ss", ss605,
             "ss با ماتریس‌های سلولی نامطمئن افزوده شد.")
    override("ncfmargin", ncfmargin605,
             "محاسبهٔ حاشیه با نرم H∞ ماتریس T بازنویسی "
             "شد تا کنترل‌کننده‌های ncfsyn با قطب سریع "
             "نیز سنجیده شوند.",
             arity=(-1, 2))
    override("musyn", musyn605,
             "صورت سنتز musyn(P,nmeas,ncont) با تکرار "
             "D-K افزوده شد؛ صورت ماتریسی کران mu به "
             "نسخهٔ پیشین سپرده می‌شود.")

    new_name("mixsyn", mixsyn,
             "mixsyn — سنتز H∞ مختلط حساسیت\n"
             "[K,CL,gamma,info]=mixsyn(G,W1,W2,W3) نرم H∞ "
             "برهم‌نهادهٔ [W1*S; W2*K*S; W3*T] را کمینه "
             "می‌کند؛ gamTry و gamRange و hinfsynOptions "
             "نیز پذیرفته می‌شود و gamTry دست‌نیافتنی K و "
             "CL تهی و gamma بی‌نهایت می‌دهد.\n"
             "مثال: G=tf(1,[1 1]); [K,CL,g]=mixsyn(G,1,0.1,[]); s=g;", arity=(-1, 4))
    new_name("ncfsyn", ncfsyn,
             "ncfsyn — سنتز هم‌اول نرمال شکل‌داده‌شده\n"
             "[K,CL,gamma,info]=ncfsyn(G,W1,W2,tol) با "
             "Gs=W2*G*W1 و K=W1*Ks*W2؛ info.gopt و "
             "info.emax و info.Gs و info.Ks را دارد و "
             "gamma=1/ncfmargin(Gs,-Ks) است.\n"
             "مثال: G=tf([1 5],[1 2 10]); [K,CL,g]=ncfsyn(G,tf(1,[1 0])); s=g;", arity=(-1, 4))
    new_name("loopsyn", loopsyn,
             "loopsyn — سنتز شکل حلقه\n"
             "[K,CL,gamma,info]=loopsyn(G,Gd,alpha)؛ "
             "alpha صفر کارایی و یک استواری بیشینه و "
             "میانی موازنهٔ مقید استواری است؛ gamma نرم "
             "H∞ برهم‌نهادهٔ حساسیت مختلط با وزن گذر Gd "
             "است.\n"
             "مثال: G=tf(1,[1 1]); Gd=tf(2,[1 0]); [K,CL,g]=loopsyn(G,Gd,0); s=g;", arity=(-1, 4))
    new_name("gapmetric", gapmetric,
             "gapmetric — فاصلهٔ گپ و نوگپ دو سامانه\n"
             "[gap,nugap]=gapmetric(P1,P2) از تجزیه‌های "
             "هم‌اول نرمال و فاصلهٔ وتر بسامدی با شرط "
             "سیم‌پیچی به دست می‌آید.\n"
             "مثال: [g,nu]=gapmetric(tf(1,[1 0.001]),tf(1,[1 -0.001])); s=g;", arity=(-1, 2))
    new_name("ureal", ureal,
             "ureal — پارامتر حقیقی نامطمئن\n"
             "p=ureal(name,nominal) با عدم‌قطعیت پیش‌فرض "
             "±1؛ 'Range' و 'Percent' و 'Percentage' و "
             "'PlusMinus' بازه را تعیین می‌کند.\n"
             "مثال: p=ureal('p',10,'Percent',40); s=p.Range(2);")
    new_name("ucomplex", ucomplex,
             "ucomplex — پارامتر مختلط نامطمئن\n"
             "p=ucomplex(name,nominal,'Radius',r) دیسک "
             "مختلط به مرکز nominal و شعاع r است.\n"
             "مثال: p=ucomplex('p',1,'Radius',0.2); s=p.Radius;")
    new_name("ultidyn", ultidyn,
             "ultidyn — دینامیک نامطمئن کران‌دار\n"
             "D=ultidyn(name,[nout nin]) سامانهٔ نامعلوم "
             "با بهرهٔ قلهٔ حداکثر Bound (پیش‌فرض 1) "
             "است.\n"
             "مثال: D=ultidyn('Delta',[1 1]); s=D.Bound;")
    new_name("umat", umat,
             "umat — ماتریس نامطمئن\n"
             "M=umat(name,nominal,WL,WR) یعنی "
             "nominal+WL*Delta*WR با ||Delta||<=1.\n"
             "مثال: M=umat('M',eye(2)); s=M.NominalValue(1,1);")
    new_name("umargin", umargin,
             "umargin — عدم‌قطعیت بهره و فاز دیسکی\n"
             "F=umargin(name,DGM) عامل دیسکی با حاشیهٔ "
             "دیسکی DGM و skew اختیاری است.\n"
             "مثال: F=umargin('F',0.5); s=F.DGM;")
    new_name("uss", uss,
             "uss — سامانهٔ فضای حالت نامطمئن\n"
             "usys=uss(sys) مدل اسمی را به سامانهٔ "
             "نامطمئن بدل می‌کند؛ uss(A,B,C,D) نیز هست.\n"
             "مثال: usys=uss(tf(1,[1 1])); s=dcgain(usys.NominalValue);")
    new_name("robstab", robstab,
             "robstab — حاشیهٔ استواری استوار\n"
             "[stabmarg,wcu,info]=robstab(usys) کران‌های "
             "حاشیه و بسامد بحرانی و بدترین مقادیر "
             "نامطمئن را می‌دهد.\n"
             "مثال: k=ureal('k',1,'Percent',10); G=tf(k,[1 1]); [m,w]=robstab(feedback(G,1)); s=m.LowerBound;", arity=(-1, 3))
    new_name("wcgain", wcgain,
             "wcgain — بهرهٔ قلهٔ بدترین حالت\n"
             "[PeakGain,wcu]=wcgain(usys) کران‌های بهرهٔ "
             "قله و بسامد بحرانی و بدترین مقادیر را "
             "می‌دهد.\n"
             "مثال: k=ureal('k',1,'Percent',10); [g,w]=wcgain(tf(k,[1 1])); s=g.UpperBound;", arity=(-1, 2))
    new_name("robuststab", robuststab,
             "robuststab — حاشیهٔ استواری استوار (صورت "
             "قدیمی)\n"
             "[stabmarg,destabunc,report,info]="
             "robuststab(sys)؛ robstab صورت تازه است.\n"
             "مثال: d=ultidyn('d',[1 1]); [m,u]=robuststab(feedback(tf(1,[1 1])*(1+0.1*d),1)); s=m.LowerBound;", arity=(-1, 4))
    new_name("robustperf", robustperf,
             "robustperf — حاشیهٔ عملکرد استوار (صورت "
             "قدیمی)\n"
             "[perfmarg,destabunc,report,info]="
             "robustperf(sys) مقیاس عدم‌قطعیت را می‌دهد "
             "که بهرهٔ قلهٔ بدترین حالت به 1 می‌رسد.\n"
             "مثال: k=ureal('k',1,'Percent',10); [m,u]=robustperf(tf(k,[1 1])); s=m.LowerBound;", arity=(-1, 4))
    new_name("wcmargin", wcmargin,
             "wcmargin — حاشیهٔ دیسکی بدترین حالت\n"
             "wcmarg=wcmargin(L) و [wci,wco]=wcmargin(P,C) "
             "حاشیهٔ حلقه‌به‌حلقه را در حضور عدم‌قطعیت "
             "می‌دهد.\n"
             "مثال: L=tf(2,[1 1]); m=wcmargin(L); s=m.DiskMargin;", arity=(-1, 2))
    new_name("wcsens", wcsens,
             "wcsens — حساسیت‌های بدترین حالت\n"
             "wcs=wcsens(P,C) بهرهٔ بیشینهٔ بدترین حالت "
             "Si و So و Ti و To و PSi و CSo را می‌دهد.\n"
             "مثال: w=wcsens(tf(1,[1 1]),1); s=w.So.MaximumGain.UpperBound;")
    new_name("loopmargin", loopmargin,
             "loopmargin — تحلیل جامع حاشیه‌های حلقه\n"
             "[I,DI,MMi,O,DO,MMo,MMio]=loopmargin(P,C) "
             "حاشیه‌های کلاسیک و دیسکی ورودی و خروجی و "
             "هم‌زمان را می‌دهد.\n"
             "مثال: [I,DI,MMi,O,DO,MMo,MMio]=loopmargin(tf(2,[1 1]),1); s=MMo.DiskMargin;", arity=(-1, 7))
    new_name("mussv", mussv,
             "mussv — کران‌های مقدار تکین ساخت‌یافته\n"
             "[bounds,muinfo]=mussv(M,BlockStructure)؛ "
             "سطر [-r 0] اسکالر حقیقی تکراری و [r 0] "
             "مختلط تکراری و [r c] بلوک کامل مختلط است.\n"
             "مثال: [b,info]=mussv([0 2;0.5 0],[-1 0;-1 0]); s=b(1);", arity=(-1, 2))
    new_name("dksyn", dksyn,
             "dksyn — سنتز D-K عملکرد استوار\n"
             "[K,clp,bnd,dkinfo]=dksyn(P,nmeas,ncont) با "
             "تکرار D-K؛ bnd کران بالای mu عملکرد "
             "استوار است.\n"
             "مثال: P=augw(tf(1,[1 1]),1,0.1,[]); [K,clp,b]=dksyn(P,1,1); s=b;", arity=(-1, 4))
    new_name("tunablePID", tunablePID,
             "tunablePID — بلوک PID قابل‌تنظیم\n"
             "blk=tunablePID(name,type) با type از p و i "
             "و pi و pd و pid؛ پارامترهای Kp و Ki و Kd و "
             "Tf هر یک Value و Free و Minimum و Maximum "
             "دارند.\n"
             "مثال: C=tunablePID('C','pi'); s=C.Ki.Value;")
    new_name("tunableGain", tunableGain,
             "tunableGain — بهرهٔ قابل‌تنظیم\n"
             "blk=tunableGain(name) یا tunableGain(name,"
             "[r c]) یا با مقدار آغازین.\n"
             "مثال: K=tunableGain('K'); s=K.Gain.Value;")
    new_name("tunableTF", tunableTF,
             "tunableTF — تابع تبدیل قابل‌تنظیم\n"
             "blk=tunableTF(name,np,nz) یا "
             "tunableTF(name,sys).\n"
             "مثال: C=tunableTF('C',1,0); s=C.Denominator.Value(1);")
    new_name("systune", systune,
             "systune — تنظیم ساخت‌یافتهٔ حلقهٔ بسته\n"
             "[CL,fSoft,gHard,info]=systune(CL0,SoftReqs,"
             "HardReqs) پارامترهای آزاد را برای هدف‌های "
             "ساختاری Gain و Tracking و Margins تنظیم "
             "می‌کند؛ بی‌هدف نرم H∞ حلقه کمینه می‌شود.\n"
             "مثال: C=tunablePID('C','pi'); CL0=feedback(tf(1,[1 1])*C,1); [CL,f]=systune(CL0); s=f;", arity=(-1, 4))
    new_name("looptune", looptune,
             "looptune — تنظیم حلقه با بسامد گذر هدف\n"
             "[G,C,gam,info]=looptune(G,C0,wc) پارامترهای "
             "آزاد C0 را برای گذر wc و حاشیه‌های دیسکی "
             "تنظیم می‌کند.\n"
             "مثال: [G,C,gam]=looptune(tf(1,[1 1]),tunableGain('K'),2); s=gam;", arity=(-1, 4))

    return S
