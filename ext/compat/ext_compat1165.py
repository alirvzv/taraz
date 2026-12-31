# -*- coding: utf-8 -*-
"""گام ۱۱۶۵ — صورت‌های کنترل: بستن رده‌های فازینگ ۱۱۵۹
(لاین ۱ سازگاری). شاهد پیش از اصلاح، همان اسکریپت
fuzz/fuzz1159.py با بذر 11591159 روی همین ماشین: ۲٬۳۱۴ مورد،
۷٬۶۱۴ عنصر، ۱٬۳۶۴ ناهمخوانی در ۲۲ رده (D01 تا D22).
mr.py دست نخورد؛ اصلاح‌ها رهگیری Interpreter.call_named در
همین فایل‌اند (الگوی ext_compat1152)، چون ext_compat1165 در
ترتیب الفبایی بارگذاری پیش از ext_compat333 می‌نشیند و
بازتعریف‌های آن را زنجیرهٔ زیر می‌پوشاند؛ صورت‌های معیوب این‌جا
پیش از زنجیره اصلاح و بقیه به همان زنجیره سپرده می‌شود. دو
رهگیری دیگر نیز همین‌جا است: Interpreter._struct_concat برای
الحاق براکتی سامانه‌ها ([sys1 sys2] سامانهٔ MIMO است، نه آرایهٔ
ساختار) و Interpreter._field_value برای پیش‌فرض ویژگی‌های LTI
(Name و TimeUnit و مانندشان). نام‌های تازه با register ثبت
می‌شوند.

بسته‌شده: D01 تأخیر پیوسته در step و impulse و lsim (شبیه‌سازی
دقیق قطعه‌ای با نقطه‌های شکست t و t+tau، تأخیر ورودی و خروجی
به‌ازای هر کانال)؛ D02 پاسخ بسامدی frd در bode و nyquist و
sigma و nichols از دادهٔ خود مدل؛ D03 گزینه‌های stepinfo
(RiseTimeLimits و SettlingTimeThreshold)؛ D04 جای‌نگهدار [] در
lsim با روش zoh و foh؛ D05 صورت سیستمی ctrb و obsv؛ D07 خروجی
دوم [z,gain]=zero؛ D08 خروجی دوم [ninf,fpeak]=norm(sys,inf)؛
D09 صورت hinfnorm(sys,tol)؛ D11 تأخیر درونی feedback با میدان
InternalDelay و شبیه‌سازی معادلهٔ تأخیری (RK4 با تاریخچه) و
پاسخ بسامدی دقیق حلقه؛ D13 صورت سلولی tf چندورودی‌چندخروجی
(و zpk سلولی)؛ D14 الحاق [sys1 sys2] و [sys1;sys2] و cat؛
D15 صورت سیستمی dlqr؛ D16 پیش‌فرض ویژگی‌های LTI؛ D17 میدان‌های
مستند stepinfo (TransientTime و SettlingMin و SettlingMax)؛
بخش مستند D18 در lsiminfo (TransientTime و Peak و PeakTime و
گزینهٔ آستانه)؛ D19 pidtuneOptions و پذیرش آن در pidtune با
تنظیم بهره برای حاشیهٔ فاز هدف؛ D20 freqresp(sys,Inf)؛ نام‌های
مستند D21 (iopzmap و خانوادهٔ ‎*plot) و D22 (TuningGoal و
hinfstruct و usample و usubs و ucover و getNominal و
getUncertainty و balancmr و dlqe).

رد اوراکل‌ها با سند رسمی MathWorks (جزئیات و نشانی‌ها در
notes/compat/compat1165-fa.md): D06 پیش‌فرض modred برابر
MatchDC است و modred روی تحقق داده‌شده حذف حالت می‌کند، نه
برش متوازن (آن کار balred با Elimination برابر Truncate است و
عدد اوراکل فاز دقیقاً همان است)؛ D10 موج مربعی gensig از صفر
آغاز می‌شود؛ D12 صورت مستند loopsens فقط loopsens(P,C) است؛
پنج میدان D18 در lsiminfo مستند نیستند؛ gangof4 نام
python-control است و diskgain و coprimefact در سند MathWorks
نیستند (نام‌های مستند diskmargin و rncf و lncf از پیش هستند).
وابستگی تازه جز numpy و scipy نیست.

تکمیل گام ۱۱۷۰ (لاین ۱): همان fuzz/fuzz1159.py بی‌تغییر از
۱٬۳۶۴ ناهمخوانی به ۲۵۳ رسید و نقص راستین باقی‌مانده، یعنی
lsim با روش صریح 'foh' (۴۰ مورد)، در همین فایل بسته شد: سند
MathWorks lsim را گسسته‌سازی c2d و شبیه‌سازی مدل گسسته
می‌داند، پس روش صریح بر شبکهٔ یکنواخت بی‌تأخیر از معادل c2d
پاسخ می‌گیرد. شمار پایانی ۲۱۳ ناهمخوانی در ۷ رده است و هر
هفت رده اوراکل ردشده با سند یا سنجش است؛ جزئیات و عددها در
notes/compat/compat1170-fa.md و تست نگهبان
tests/compat/test_compat1170.py (۱۳/۱۳ سبز).
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    expm = H["lazy_attr"]("scipy.linalg", "expm")
    solve_discrete_are = H["lazy_attr"](
        "scipy.linalg", "solve_discrete_are")
    cont2discrete = H["lazy_attr"](
        "scipy.signal", "cont2discrete")

    import mr as _mr

    CAT = "کنترل"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # -------------------------------------------------- values
    def arr(v):
        if text_of(v) is not None:
            return None
        try:
            a = H["as_array"](v)
        except EvalError:
            return None
        return a if isinstance(a, np.ndarray) else None

    def scalar(v):
        a = arr(v)
        if a is None or a.size != 1 or np.iscomplexobj(a):
            return None
        return float(np.real(a.ravel()[0]))

    def text(v):
        t = text_of(v)
        return t if isinstance(t, str) else None

    def sc(x):
        return np.array([[float(x)]])

    def col(v):
        a = np.asarray(v)
        if not np.iscomplexobj(a):
            a = a.astype(float)
        return a.reshape(-1, 1)

    def make_struct(d):
        return StructArray(list(d.keys()), [[dict(d)]])

    def outs(requested, values):
        if requested <= 1:
            return values[0]
        return _mr.MultiOut(values[:requested])

    def nout_of(it):
        stack = getattr(it, "_nout_stack", None)
        return stack[-1] if stack else 1

    _ORIG = {}

    def delegate(it, name, args, requested):
        return _ORIG["call_named"](it, name, list(args), requested)

    def delegate_nout(it, name, args, requested):
        stack = getattr(it, "_nout_stack", None)
        if stack is None:
            return delegate(it, name, args, requested)
        stack.append(max(1, requested))
        try:
            return delegate(it, name, args, requested)
        finally:
            stack.pop()

    def unpack(v, n):
        if isinstance(v, _mr.MultiOut):
            vals = list(v)
        elif isinstance(v, tuple):
            vals = list(v)
        else:
            vals = [v]
        while len(vals) < n:
            vals.append(None)
        return vals[:n]

    # -------------------------------------------------- systems
    SYS_KEYS = ("Numerator", "A", "ResponseData", "Z", "Kp")

    def fields(v):
        if isinstance(v, StructArray) and v.size == 1:
            return v.data[0][0]
        return None

    def is_sys(v):
        d = fields(v)
        return d is not None and any(k in d for k in SYS_KEYS) \
            and ("Ts" in d or "Numerator" in d)

    def is_frd(v):
        d = fields(v)
        return d is not None and "ResponseData" in d

    def has_tree(v):
        d = fields(v)
        return d is not None and "Tree" in d

    def ts_of(d):
        if d is not None and "Ts" in d:
            t = scalar(d["Ts"])
            return 0.0 if t is None else t
        return 0.0

    def trim(p):
        p = np.asarray(p, dtype=float).ravel()
        nz = np.nonzero(np.abs(p) > 0)[0]
        if len(nz) == 0:
            return np.array([0.0])
        return p[nz[0]:]

    def poly_of(name, v):
        a = arr(v)
        if a is None or a.ndim != 2 or min(a.shape) != 1 \
                or a.size == 0 or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(name, "بردار ضرایب چندجمله‌ای حقیقی می‌خواهد")
        return trim(a.ravel().astype(float))

    def mat_of(name, v):
        a = arr(v)
        if a is None or a.ndim != 2 or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(name, "ماتریس حقیقی متناهی می‌خواهد")
        return a.astype(float)

    def realisation(num, den):
        num = trim(num)
        den = trim(den)
        n = len(den) - 1
        if len(num) - 1 > n:
            raise EvalError("improper")
        if n == 0:
            return (np.zeros((0, 0)), np.zeros((0, 1)),
                    np.zeros((1, 0)),
                    np.array([[num[0] / den[0]]]))
        a = den / den[0]
        b = np.zeros(n + 1)
        b[n + 1 - len(num):] = num / den[0]
        A = np.zeros((n, n))
        A[0, :] = -a[1:]
        if n > 1:
            A[1:, :-1] = np.eye(n - 1)
        B = np.zeros((n, 1))
        B[0, 0] = 1.0
        C = (b[1:] - b[0] * a[1:]).reshape(1, -1)
        return A, B, C, np.array([[b[0]]])

    def ss_numden(A, B, C, D):
        n = A.shape[0]
        if n == 0:
            return np.array([D[0, 0]]), np.array([1.0])
        Mk = np.eye(n)
        coeffs = [1.0]
        adj = [Mk.copy()]
        for k in range(1, n + 1):
            AM = A @ Mk
            ck = -np.trace(AM) / k
            coeffs.append(ck)
            Mk = AM + ck * np.eye(n)
            if k < n:
                adj.append(Mk.copy())
        den = np.array(coeffs)
        num = D[0, 0] * den.copy()
        for k in range(n):
            num[k + 1] += float(np.real((C @ adj[k] @ B)[0, 0]))
        return trim(num), trim(den)

    def make_tf(num, den, ts, extra=None):
        d = {"Numerator": np.asarray(num, float).reshape(1, -1),
             "Denominator": np.asarray(den, float).reshape(1, -1),
             "Ts": sc(ts)}
        if extra:
            d.update(extra)
        return make_struct(d)

    def make_ss(A, B, C, D, ts, extra=None):
        A = np.asarray(A, float)
        B = np.asarray(B, float)
        C = np.asarray(C, float)
        D = np.asarray(D, float)
        d = {"A": A, "B": B, "C": C, "D": D, "Ts": sc(ts)}
        if B.shape[1] == 1 and C.shape[0] == 1 and A.shape[0]:
            num, den = ss_numden(A, B, C, D)
            d["Numerator"] = num.reshape(1, -1)
            d["Denominator"] = den.reshape(1, -1)
        elif B.shape[1] == 1 and C.shape[0] == 1:
            d["Numerator"] = D.reshape(1, -1).copy()
            d["Denominator"] = np.array([[1.0]])
        if extra:
            d.update(extra)
        return make_struct(d)

    def sys_ss(name, v):
        """(A,B,C,D,ts) for any proper system struct."""
        d = fields(v)
        if d is None or not is_sys(v):
            err(name, "سامانهٔ دینامیکی می‌خواهد (tf/ss/zpk/frd)")
        ts = ts_of(d)
        if "A" in d and arr(d["A"]) is not None \
                and arr(d["A"]).size:
            return (mat_of(name, d["A"]), mat_of(name, d["B"]),
                    mat_of(name, d["C"]), mat_of(name, d["D"]), ts)
        if "Numerator" in d and isinstance(d["Numerator"],
                                           CellArray):
            nums, dens = d["Numerator"], d["Denominator"]
            ny, nu = nums.shape
            blocks = []
            total = 0
            for i in range(ny):
                for j in range(nu):
                    try:
                        blocks.append(realisation(
                            poly_of(name, nums.data[i][j]),
                            poly_of(name, dens.data[i][j])))
                    except EvalError:
                        err(name, "سامانهٔ ناسره (improper) "
                                  "فضای حالت ندارد")
                    total += blocks[-1][0].shape[0]
            A = np.zeros((total, total))
            B = np.zeros((total, nu))
            C = np.zeros((ny, total))
            D = np.zeros((ny, nu))
            off = 0
            k = 0
            for i in range(ny):
                for j in range(nu):
                    a, b, c, dd = blocks[k]
                    k += 1
                    n = a.shape[0]
                    A[off:off + n, off:off + n] = a
                    B[off:off + n, j:j + 1] = b
                    C[i:i + 1, off:off + n] = c
                    D[i, j] = dd[0, 0]
                    off += n
            return A, B, C, D, ts
        if "Numerator" in d:
            try:
                A, B, C, D = realisation(
                    poly_of(name, d["Numerator"]),
                    poly_of(name, d["Denominator"]))
            except EvalError:
                err(name, "سامانهٔ ناسره (improper) فضای حالت "
                          "ندارد")
            return A, B, C, D, ts
        if "A" in d:  # static gain with empty A
            D = mat_of(name, d["D"])
            return (np.zeros((0, 0)), np.zeros((0, D.shape[1])),
                    np.zeros((D.shape[0], 0)), D, ts)
        err(name, "سامانهٔ tf/ss/zpk می‌خواهد")

    def io_size(name, v):
        d = fields(v)
        if d is not None and "Numerator" in d and isinstance(
                d["Numerator"], CellArray):
            return d["Numerator"].shape
        if d is not None and "ResponseData" in d:
            a = arr(d["ResponseData"])
            if a is None:
                return (1, 1)
            if a.ndim == 3:
                return (a.shape[0], a.shape[1])
            return (1, 1)
        A, B, C, D, ts = sys_ss(name, v)
        return C.shape[0], B.shape[1]

    def delay_vec(d, key, n):
        """Per-channel delay (seconds, continuous) or None."""
        if d is None or key not in d:
            return np.zeros(n)
        a = arr(d[key])
        if a is None or a.size == 0:
            return np.zeros(n)
        a = np.asarray(np.real(a), dtype=float)
        if a.size == 1:
            return np.full(n, float(a.ravel()[0]))
        flat = a.ravel()
        if flat.size == n:
            return flat.copy()
        return np.full(n, float(np.max(np.abs(flat))))

    def io_delays(name, v):
        """(input delays per input, output delays per output)
        in seconds for continuous models; ioDelay matrix adds
        its row/column maxima split as input delay."""
        d = fields(v)
        ny, nu = io_size(name, v)
        din = delay_vec(d, "InputDelay", nu)
        dout = delay_vec(d, "OutputDelay", ny)
        if d is not None and "ioDelay" in d:
            a = arr(d["ioDelay"])
            if a is not None and a.size:
                a = np.asarray(np.real(a), dtype=float)
                if a.shape == (ny, nu):
                    din = din + np.max(a, axis=0)
                    dout = dout + np.maximum(
                        np.max(a, axis=1) - np.max(a), 0.0)
                elif a.size == 1:
                    din = din + float(a.ravel()[0])
        return din, dout

    def total_delay(name, v):
        din, dout = io_delays(name, v)
        return float(np.max(din) + np.max(dout)) \
            if din.size and dout.size else 0.0

    def has_internal_delay(v):
        d = fields(v)
        return d is not None and "InternalDelay" in d \
            and (scalar(d["InternalDelay"]) or 0.0) > 0

    # -------------------------------------------------- algebra
    def ss_series(p, q):
        """p * q (q acts first); p,q are (A,B,C,D)."""
        A1, B1, C1, D1 = p
        A2, B2, C2, D2 = q
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, B1 @ C2],
                      [np.zeros((n2, n1)), A2]])
        B = np.vstack([B1 @ D2, B2])
        C = np.hstack([C1, D1 @ C2])
        return A, B, C, D1 @ D2

    def ss_parallel(p, q, sign=1.0):
        A1, B1, C1, D1 = p
        A2, B2, C2, D2 = q
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, np.zeros((n1, n2))],
                      [np.zeros((n2, n1)), A2]])
        B = np.vstack([B1, B2])
        C = np.hstack([C1, sign * C2])
        return A, B, C, D1 + sign * D2

    def ss_feedback(p, q, sign=-1.0):
        """feedback(p,q,sign): u = r + sign*q*y, y = p*u."""
        A1, B1, C1, D1 = p
        A2, B2, C2, D2 = q
        M = np.eye(D1.shape[0]) - sign * D1 @ D2
        Mi = np.linalg.inv(M)
        Cy = Mi @ np.hstack([C1, sign * D1 @ C2])
        Dy = Mi @ D1
        Cu = sign * np.hstack(
            [np.zeros((C2.shape[0], A1.shape[0])), C2]) \
            + sign * D2 @ Cy
        Du = np.eye(B1.shape[1]) + sign * D2 @ Dy
        top = np.hstack([A1, np.zeros((A1.shape[0],
                                       A2.shape[0]))]) + B1 @ Cu
        bot = np.hstack([np.zeros((A2.shape[0], A1.shape[0])),
                         A2]) + B2 @ Cy
        A = np.vstack([top, bot])
        B = np.vstack([B1 @ Du, B2 @ Dy])
        return A, B, Cy, Dy

    def ss_hcat(parts):
        ny = parts[0][2].shape[0]
        n = sum(p[0].shape[0] for p in parts)
        nu = sum(p[1].shape[1] for p in parts)
        A = np.zeros((n, n))
        B = np.zeros((n, nu))
        C = np.zeros((ny, n))
        D = np.zeros((ny, nu))
        ox = ou = 0
        for a, b, c, dd in parts:
            nx, nui = a.shape[0], b.shape[1]
            A[ox:ox + nx, ox:ox + nx] = a
            B[ox:ox + nx, ou:ou + nui] = b
            C[:, ox:ox + nx] = c
            D[:, ou:ou + nui] = dd
            ox += nx
            ou += nui
        return A, B, C, D

    def ss_vcat(parts):
        nu = parts[0][1].shape[1]
        n = sum(p[0].shape[0] for p in parts)
        ny = sum(p[2].shape[0] for p in parts)
        A = np.zeros((n, n))
        B = np.zeros((n, nu))
        C = np.zeros((ny, n))
        D = np.zeros((ny, nu))
        ox = oy = 0
        for a, b, c, dd in parts:
            nx, nyi = a.shape[0], c.shape[0]
            A[ox:ox + nx, ox:ox + nx] = a
            B[ox:ox + nx, :] = b
            C[oy:oy + nyi, ox:ox + nx] = c
            D[oy:oy + nyi, :] = dd
            ox += nx
            oy += nyi
        return A, B, C, D

    def ss_blkdiag(parts):
        n = sum(p[0].shape[0] for p in parts)
        ny = sum(p[2].shape[0] for p in parts)
        nu = sum(p[1].shape[1] for p in parts)
        A = np.zeros((n, n))
        B = np.zeros((n, nu))
        C = np.zeros((ny, n))
        D = np.zeros((ny, nu))
        ox = oy = ou = 0
        for a, b, c, dd in parts:
            nx, nyi, nui = a.shape[0], c.shape[0], b.shape[1]
            A[ox:ox + nx, ox:ox + nx] = a
            B[ox:ox + nx, ou:ou + nui] = b
            C[oy:oy + nyi, ox:ox + nx] = c
            D[oy:oy + nyi, ou:ou + nui] = dd
            ox += nx
            oy += nyi
            ou += nui
        return A, B, C, D

    def ss_inv(p):
        A, B, C, D = p
        Di = np.linalg.inv(D)
        return (A - B @ Di @ C, B @ Di, -Di @ C, Di)

    def static_ss(gain):
        g = np.atleast_2d(np.asarray(gain, dtype=float))
        return (np.zeros((0, 0)), np.zeros((0, g.shape[1])),
                np.zeros((g.shape[0], 0)), g)

    def operand_ss(name, v):
        """(A,B,C,D,ts) for a system or numeric gain."""
        if is_sys(v):
            return sys_ss(name, v)
        a = arr(v)
        if a is not None and a.ndim == 2 \
                and not np.iscomplexobj(a):
            A, B, C, D = static_ss(a.astype(float))
            return A, B, C, D, 0.0
        err(name, "سامانه یا بهرهٔ عددی می‌خواهد")

    # ---------------------------------------------- simulation
    def input_value(t, u, s, method, u_before):
        """Input sample vector at time s (u rows on grid t).
        Before t[0] the value is u_before; zoh holds the last
        sample at or before s, foh interpolates linearly."""
        if s < t[0]:
            return u_before.copy()
        if s >= t[-1]:
            return u[-1].copy()
        k = int(np.searchsorted(t, s, side="right")) - 1
        k = max(0, min(k, len(t) - 2))
        if method == "zoh":
            return u[k].copy()
        w = (s - t[k]) / (t[k + 1] - t[k])
        return u[k] * (1.0 - w) + u[k + 1] * w

    def simulate_cont(A, B, C, D, t, u, x0, method, din, dout,
                      u_before=None):
        """Exact segment simulation of a continuous system with
        per-channel input/output delays. Breakpoints are the
        sample times and their delay shifts, so a step edge
        delayed by tau lands exactly at t0+tau and the response
        before it is exactly the pre-input response. Between
        breakpoints the delayed input is constant (zoh) or
        linear (foh) and the state update is the exact matrix
        exponential of the augmented system."""
        t = np.asarray(t, dtype=float).ravel()
        u = np.asarray(u, dtype=float)
        if u.ndim == 1:
            u = u.reshape(-1, 1)
        n, nu, ny = A.shape[0], B.shape[1], C.shape[0]
        if u_before is None:
            u_before = np.zeros(nu)
        u_before = np.asarray(u_before, dtype=float).ravel()

        def delayed_input(s):
            return np.array([
                input_value(t, u, s - din[j], method,
                            u_before)[j]
                for j in range(nu)])

        pts = set(t.tolist())
        for tau in list(din) + list(dout):
            if tau > 0:
                for ti in t:
                    s = ti + tau
                    if t[0] < s < t[-1]:
                        pts.add(float(s))
                # output delay evaluates the undelayed output
                # at t-tau; make those segment starts too
                for ti in t:
                    s = ti - tau
                    if t[0] < s < t[-1]:
                        pts.add(float(s))
        bp = np.array(sorted(pts))
        cache = {}

        def step_mat(dt):
            key = round(float(dt), 12)
            if key not in cache:
                # augmented [A B 0; 0 0 I; 0 0 0] * dt
                m = n + 2 * nu
                M = np.zeros((m, m))
                M[:n, :n] = A
                M[:n, n:n + nu] = B
                M[n:n + nu, n + nu:] = np.eye(nu)
                cache[key] = expm(M * dt)
            return cache[key]

        def advance(x, s0, s1, u0, slope):
            dt = s1 - s0
            if dt <= 0 or n == 0:
                return x.copy()
            E = step_mat(dt)
            z = np.concatenate([x, u0, slope])
            return (E @ z)[:n]

        xs = [np.asarray(x0, dtype=float).ravel().copy()]
        us = [delayed_input(bp[0])]
        slopes = []
        for k in range(len(bp) - 1):
            s0, s1 = bp[k], bp[k + 1]
            u0 = us[k]
            if method == "zoh":
                slope = np.zeros(nu)
            else:
                # delayed input is linear on the open segment;
                # sample its slope just inside the segment
                eps = (s1 - s0) * 1e-9
                ua = delayed_input(s0 + eps)
                ub = delayed_input(s1 - eps)
                slope = (ub - ua) / (s1 - s0 - 2 * eps)
                u0 = ua - slope * eps
                us[k] = u0
            slopes.append(slope)
            xs.append(advance(xs[k], s0, s1, u0, slope))
            us.append(delayed_input(s1))
        slopes.append(np.zeros(nu))

        def state_at(s):
            if s <= bp[0]:
                return xs[0].copy()
            if s >= bp[-1]:
                return xs[-1].copy()
            k = int(np.searchsorted(bp, s, side="right")) - 1
            k = max(0, min(k, len(bp) - 2))
            return advance(xs[k], bp[k], s, us[k], slopes[k])

        def output_at(s):
            x = state_at(s)
            return C @ x + D @ delayed_input(s)

        y = np.zeros((len(t), ny))
        xout = np.zeros((len(t), n))
        for i, ti in enumerate(t):
            xout[i] = state_at(ti)
            base = output_at(ti)
            for c in range(ny):
                if dout[c] > 0:
                    y[i, c] = output_at(ti - dout[c])[c] \
                        if ti - dout[c] >= bp[0] else \
                        float((C @ xs[0]
                               + D @ u_before)[c])
                else:
                    y[i, c] = base[c]
        return y, xout

    def simulate_dde(fwd, fbk, sign, tau_f, tau_h, t, r, method,
                     x10=None, r_before=None):
        """Closed loop with internal delay: y = fwd(u),
        u = r + sign*fbk(y), fwd input delayed by tau_f and
        fbk input by tau_h (seconds, continuous). RK4 with
        stored history; zero history before t[0], so a step
        response is exactly zero until the delay elapses."""
        A1, B1, C1, D1 = fwd
        A2, B2, C2, D2 = fbk
        t = np.asarray(t, dtype=float).ravel()
        r = np.asarray(r, dtype=float)
        if r.ndim == 1:
            r = r.reshape(-1, 1)
        nu, ny = B1.shape[1], C1.shape[0]
        n1, n2 = A1.shape[0], A2.shape[0]
        if r_before is None:
            r_before = np.zeros(nu)
        T = t[-1] - t[0]
        tau = tau_f + tau_h
        rho = 0.0
        for A in (A1, A2):
            if A.shape[0]:
                rho = max(rho, float(np.max(
                    np.abs(np.linalg.eigvals(A)))))
        h = min(tau / 100.0 if tau > 0 else T / 2000.0,
                T / 2000.0 if T > 0 else 1e-3)
        if rho > 0:
            h = min(h, 0.5 / rho)
        steps = int(math.ceil(T / h)) if T > 0 else 1
        if steps > 400000:
            steps = 400000
        h = T / steps if T > 0 else h
        grid = t[0] + h * np.arange(steps + 1)
        X1 = np.zeros((steps + 1, n1))
        X2 = np.zeros((steps + 1, n2))
        U = np.zeros((steps + 1, nu))
        Y = np.zeros((steps + 1, ny))
        if x10 is not None:
            X1[0] = np.asarray(x10, dtype=float).ravel()
        # algebraic loop through D1, D2 with delays: the
        # delayed terms make it explicit unless a delay is 0
        def hist(M, s, before):
            if s < grid[0]:
                return before.copy()
            pos = (s - grid[0]) / h
            k = int(math.floor(pos))
            if k >= steps:
                return M[steps].copy()
            w = pos - k
            return M[k] * (1.0 - w) + M[k + 1] * w

        def rhs(s, x1, x2):
            rd = input_value(t, r, s, method, r_before)
            ud = hist(U, s - tau_f, r_before) if tau_f > 0 \
                else None
            yd = hist(Y, s - tau_h, np.zeros(ny)) \
                if tau_h > 0 else None
            # current y and u, resolving zero-delay algebra
            if tau_f > 0:
                y = C1 @ x1 + D1 @ ud
                u = rd + sign * (C2 @ x2
                                 + D2 @ (yd if tau_h > 0
                                         else y))
            elif tau_h > 0:
                u = rd + sign * (C2 @ x2 + D2 @ yd)
                y = C1 @ x1 + D1 @ u
            else:
                M = np.eye(ny) - sign * D1 @ D2
                y = np.linalg.solve(
                    M, C1 @ x1 + D1 @ rd
                    + sign * D1 @ (C2 @ x2))
                u = rd + sign * (C2 @ x2 + D2 @ y)
            dx1 = A1 @ x1 + B1 @ (ud if tau_f > 0 else u)
            dx2 = A2 @ x2 + B2 @ (yd if tau_h > 0 else y)
            return dx1, dx2, u, y

        _, _, U[0], Y[0] = rhs(grid[0], X1[0], X2[0])
        for k in range(steps):
            s = grid[k]
            x1, x2 = X1[k], X2[k]
            a1, a2, _, _ = rhs(s, x1, x2)
            b1, b2, _, _ = rhs(s + h / 2, x1 + h / 2 * a1,
                               x2 + h / 2 * a2)
            c1, c2, _, _ = rhs(s + h / 2, x1 + h / 2 * b1,
                               x2 + h / 2 * b2)
            d1, d2, _, _ = rhs(s + h, x1 + h * c1,
                               x2 + h * c2)
            X1[k + 1] = x1 + h / 6 * (a1 + 2 * b1 + 2 * c1 + d1)
            X2[k + 1] = x2 + h / 6 * (a2 + 2 * b2 + 2 * c2 + d2)
            _, _, U[k + 1], Y[k + 1] = rhs(
                grid[k + 1], X1[k + 1], X2[k + 1])

        def sample(M, s):
            return hist(M, s, M[0])

        y = np.array([sample(Y, ti) for ti in t])
        x = np.hstack([np.array([sample(X1, ti) for ti in t]),
                       np.array([sample(X2, ti) for ti in t])]) \
            if n1 + n2 else np.zeros((len(t), 0))
        return y, x

    def internal_parts(v):
        d = fields(v)
        fwd = sys_ss("feedback", d["ForwardSystem"])[:4]
        fbk = sys_ss("feedback", d["FeedbackSystem"])[:4]
        sign = scalar(d.get("FeedbackSign", sc(-1.0)))
        tau_f = scalar(d.get("ForwardDelay", sc(0.0))) or 0.0
        tau_h = scalar(d.get("FeedbackDelay", sc(0.0))) or 0.0
        return fwd, fbk, (-1.0 if sign is None else sign), \
            tau_f, tau_h

    # ------------------------------------------ freq response
    def frd_data(v):
        d = fields(v)
        resp = arr(d["ResponseData"])
        freq = arr(d["Frequency"])
        if resp is None or freq is None:
            return None
        w = np.real(freq).ravel().astype(float)
        if resp.ndim == 3:
            return w, resp.astype(complex)
        return w, resp.astype(complex).reshape(1, 1, -1)

    def resp_at(A, B, C, D, ts, w, din, dout):
        """Frequency response matrices at angular freqs w."""
        out = np.empty((C.shape[0], B.shape[1], len(w)),
                       dtype=complex)
        for k, wk in enumerate(w):
            if ts > 0:
                z = np.exp(1j * wk * ts)
                G = C @ np.linalg.solve(
                    z * np.eye(A.shape[0]) - A, B) + D \
                    if A.shape[0] else D.astype(complex)
            elif A.shape[0]:
                G = C @ np.linalg.solve(
                    1j * wk * np.eye(A.shape[0]) - A, B) + D
            else:
                G = D.astype(complex)
            if np.any(din) or np.any(dout):
                G = (np.exp(-1j * wk * dout)[:, None] * G
                     * np.exp(-1j * wk * din)[None, :])
            out[:, :, k] = G
        return out

    def internal_resp(v, w):
        fwd, fbk, sign, tau_f, tau_h = internal_parts(v)
        d = fields(v)
        ts = ts_of(d)
        din, dout = io_delays("freqresp", v)
        G = resp_at(*fwd, ts, w, np.full(fwd[1].shape[1],
                                         tau_f),
                    np.zeros(fwd[2].shape[0]))
        Hm = resp_at(*fbk, ts, w, np.full(fbk[1].shape[1],
                                          tau_h),
                     np.zeros(fbk[2].shape[0]))
        ny, nu = G.shape[0], G.shape[1]
        out = np.empty_like(G)
        for k in range(len(w)):
            M = np.eye(ny) - sign * G[:, :, k] @ Hm[:, :, k]
            out[:, :, k] = np.linalg.solve(M, G[:, :, k])
        if np.any(din) or np.any(dout):
            for k, wk in enumerate(w):
                out[:, :, k] = (
                    np.exp(-1j * wk * dout)[:, None]
                    * out[:, :, k]
                    * np.exp(-1j * wk * din)[None, :])
        return out

    def sys_resp(name, v, w):
        """Response (ny,nu,nw) for frd / internal-delay /
        ordinary systems at frequencies w."""
        if is_frd(v):
            data = frd_data(v)
            if data is None:
                err(name, "دادهٔ frd خوانا نیست")
            wf, resp = data
            if len(w) == len(wf) and np.allclose(w, wf):
                return resp
            # interpolate in log frequency (MATLAB evaluates
            # an frd model at requested frequencies from its
            # data); exact at the data points
            if np.any(w <= 0) or np.any(wf <= 0):
                err(name, "بسامد frd باید مثبت باشد")
            lw, lwf = np.log10(w), np.log10(wf)
            out = np.empty(resp.shape[:2] + (len(w),),
                           dtype=complex)
            for i in range(resp.shape[0]):
                for j in range(resp.shape[1]):
                    out[i, j] = np.interp(
                        lw, lwf, np.real(resp[i, j])) \
                        + 1j * np.interp(
                            lw, lwf, np.imag(resp[i, j]))
            return out
        if has_internal_delay(v):
            return internal_resp(v, w)
        A, B, C, D, ts = sys_ss(name, v)
        din, dout = io_delays(name, v)
        return resp_at(A, B, C, D, ts, w, din, dout)

    def limit_resp(name, v):
        """freqresp at w = Inf: the high-frequency limit."""
        if is_frd(v):
            err(name, "frd در بسامد بی‌نهایت داده ندارد")
        if has_internal_delay(v):
            fwd, fbk, sign, tau_f, tau_h = internal_parts(v)
            G = fwd[3].astype(complex)
            Hm = fbk[3].astype(complex)
            return np.linalg.solve(
                np.eye(G.shape[0]) - sign * G @ Hm, G)
        d = fields(v)
        if d is not None and "Numerator" in d and isinstance(
                d["Numerator"], CellArray):
            ny, nu = d["Numerator"].shape
            out = np.zeros((ny, nu), dtype=complex)
            for i in range(ny):
                for j in range(nu):
                    num = poly_of(name, d["Numerator"].data[i][j])
                    den = poly_of(name,
                                  d["Denominator"].data[i][j])
                    if len(num) == len(den):
                        out[i, j] = num[0] / den[0]
                    elif len(num) > len(den):
                        out[i, j] = np.inf * np.sign(
                            num[0] / den[0])
            return out
        A, B, C, D, ts = sys_ss(name, v)
        return D.astype(complex)

    def phase_deg(resp):
        """Continuous phase (degrees) along the last axis."""
        ph = np.unwrap(np.angle(resp), axis=2)
        return np.degrees(ph)

    # --------------------------------------- time responses
    def horizon_of(name, v, extra=0.0):
        """Settling horizon from the slowest pole (seconds)."""
        if has_internal_delay(v):
            fwd, fbk, sign, tau_f, tau_h = internal_parts(v)
            A = ss_feedback(fwd, fbk, sign)[0]
            tau = tau_f + tau_h
        elif is_frd(v):
            return 10.0
        else:
            A = sys_ss(name, v)[0]
            tau = total_delay(name, v)
        T = 1.0
        if A.shape[0]:
            ev = np.linalg.eigvals(A)
            slow = [abs(z.real) for z in ev if z.real < -1e-12]
            if slow:
                T = max(T, 8.0 / min(slow))
            wmax = max((abs(z) for z in ev), default=0.0)
            if wmax > 0:
                T = max(T, 20.0 * math.pi / wmax)
        return T + tau + extra

    def parse_time_arg(name, v, arg):
        """Time vector from a vector or Tfinal scalar."""
        a = arr(arg)
        if a is None:
            err(name, "بردار زمان یا زمان نهایی می‌خواهد")
        d = fields(v)
        ts = ts_of(d) if d else 0.0
        if a.size == 1:
            tf_ = float(np.real(a.ravel()[0]))
            if ts > 0:
                return np.arange(0.0, tf_ + 0.5 * ts, ts)
            return np.linspace(0.0, tf_, 501)
        t = np.real(a).ravel().astype(float)
        if len(t) < 1 or np.any(np.diff(t) <= 0):
            err(name, "بردار زمان باید صعودی باشد")
        return t

    def default_time(name, v):
        d = fields(v)
        ts = ts_of(d) if d else 0.0
        T = horizon_of(name, v)
        if ts > 0:
            return np.arange(0.0, T + 0.5 * ts, ts)
        return np.linspace(0.0, T, 501)

    def step_options(args):
        """(amp, offset, rest) from stepDataOptions-like args."""
        amp, offset, rest = 1.0, 0.0, []
        for a in args:
            d = fields(a)
            if d is not None and ("Amplitude" in d
                                  or "InputOffset" in d):
                if "Amplitude" in d:
                    amp = scalar(d["Amplitude"]) or amp
                if "InputOffset" in d:
                    offset = scalar(d["InputOffset"]) or 0.0
            else:
                rest.append(a)
        return amp, offset, rest

    def needs_time_fix(v):
        if not is_sys(v) or has_tree(v):
            return False
        if has_internal_delay(v):
            return True
        d = fields(v)
        if ts_of(d) > 0:
            return False  # discrete delay already exact
        return total_delay("step", v) > 0

    def step_impulse(name, args, requested, kind):
        if not args or not is_sys(args[0]):
            return None
        sys = args[0]
        if has_tree(sys) or is_frd(sys):
            return None
        amp, offset, rest = step_options(args[1:])
        if not needs_time_fix(sys) and amp == 1.0 \
                and offset == 0.0:
            return None
        if len(rest) > 1:
            return None
        t = parse_time_arg(name, sys, rest[0]) if rest \
            else default_time(name, sys)
        ny, nu = io_size(name, sys)
        if has_internal_delay(sys):
            fwd, fbk, sign, tau_f, tau_h = internal_parts(sys)
            din, dout = io_delays(name, sys)
            y_all, x_all = [], []
            for j in range(nu):
                r = np.zeros((len(t), nu))
                if kind == "step":
                    r[:, j] = offset + amp
                    rb = np.full(nu, offset)
                    y, x = simulate_dde(
                        fwd, fbk, sign, tau_f + float(din[j]),
                        tau_h, t, r, "zoh", r_before=rb)
                else:
                    if np.any(fwd[3] != 0):
                        err(name, "ضربه برای سامانهٔ با "
                                  "feedthrough مستقیم تعریف "
                                  "نشده است")
                    y, x = simulate_dde(
                        fwd, fbk, sign, tau_f + float(din[j]),
                        tau_h, t, r, "zoh",
                        x10=fwd[1][:, j])
                    y[t < t[0] + tau_f + din[j]] = 0.0
                y_all.append(y)
                x_all.append(x)
            return shape_time_out(name, requested, t, y_all,
                                  x_all, ny, nu)
        A, B, C, D, ts = sys_ss(name, sys)
        if ts > 0:
            return None
        din, dout = io_delays(name, sys)
        y_all, x_all = [], []
        for j in range(nu):
            u = np.zeros((len(t), nu))
            if kind == "step":
                u[:, j] = offset + amp
                x0 = np.zeros(A.shape[0])
                if offset != 0.0 and A.shape[0]:
                    try:
                        x0 = -np.linalg.solve(
                            A, B @ np.full(nu, offset))
                    except np.linalg.LinAlgError:
                        x0 = np.zeros(A.shape[0])
                y, x = simulate_cont(
                    A, B, C, D, t, u, x0, "zoh", din, dout,
                    u_before=np.full(nu, offset))
            else:
                if np.any(D != 0):
                    err(name, "ضربه برای سامانهٔ با feedthrough "
                              "مستقیم تعریف نشده است")
                # impulse enters state B*e_j at t0+din[j];
                # simulate the free response on the shifted
                # grid and zero everything before the delay
                y, x = simulate_cont(
                    A, B, C, D, t, u, B[:, j].copy(), "zoh",
                    np.zeros(nu), dout)
                # shift: response at t is the free response
                # at t-din[j]; recompute on shifted times
                ts_ = np.maximum(t - din[j], t[0])
                y2, x2 = simulate_cont(
                    A, B, C, D, ts_, np.zeros((len(t), nu)),
                    B[:, j].copy(), "zoh", np.zeros(nu), dout)
                before = t < t[0] + din[j]
                y2[before] = 0.0
                x2[before] = 0.0
                y, x = y2, x2
            y_all.append(y)
            x_all.append(x)
        return shape_time_out(name, requested, t, y_all, x_all,
                              ny, nu)

    def shape_time_out(name, requested, t, y_all, x_all, ny,
                       nu):
        if nu == 1:
            y = y_all[0]
            x = x_all[0]
        else:
            y = np.stack(y_all, axis=2)
            x = np.stack(x_all, axis=2)
        if requested == 0:
            return sc(0.0)
        return outs(requested, [y, col(t), x])

    def lsim_c2d(sys, u_arg, t_arg, x0, method, requested):
        """lsim with an explicit method via the c2d equivalent
        (step 1170). Returns None when the form is outside
        this route (discrete model, delays, non-uniform t,
        static gain), so the caller falls back."""
        A, B, C, D, ts = sys_ss("lsim", sys)
        if ts > 0 or A.shape[0] == 0:
            return None
        din, dout = io_delays("lsim", sys)
        if np.any(din) or np.any(dout):
            return None
        t = parse_time_arg("lsim", sys, t_arg)
        u = arr(u_arg)
        if u is None:
            err("lsim", "ماتریس ورودی عددی می‌خواهد")
        u = np.real(u).astype(float)
        ny, nu = io_size("lsim", sys)
        if u.ndim == 1:
            u = u.reshape(-1, 1)
        if u.shape[0] != len(t):
            err("lsim", "شمار سطرهای ورودی با بردار زمان "
                        "برابر نیست")
        if u.shape[1] == 1 and nu > 1:
            u = np.repeat(u, nu, axis=1)
        if len(t) < 2:
            return None
        dt = np.diff(t)
        if dt[0] <= 0 or not np.allclose(
                dt, dt[0], rtol=1e-9, atol=1e-12):
            return None
        Ad, Bd, Cd, Dd = cont2discrete(
            (A, B, C, D), float(dt[0]), method=method)[:4]
        Ad = np.asarray(Ad, dtype=float)
        Bd = np.asarray(Bd, dtype=float)
        Cd = np.asarray(Cd, dtype=float)
        Dd = np.asarray(Dd, dtype=float)
        x = np.zeros(A.shape[0]) if x0 is None \
            else np.asarray(x0, dtype=float).ravel()
        if x.size != A.shape[0]:
            err("lsim", "بردار حالت اولیه با مرتبهٔ سامانه "
                        "نمی‌خواند")
        y = np.zeros((len(t), ny))
        xh = np.zeros((len(t), A.shape[0]))
        for k in range(len(t)):
            xh[k] = x
            y[k] = Cd @ x + Dd @ u[k]
            x = Ad @ x + Bd @ u[k]
        return outs(requested, [y, col(t), xh])

    def lsim_handler(it, args, requested):
        if len(args) < 3 or not is_sys(args[0]):
            return None
        sys, u_arg, t_arg = args[0], args[1], args[2]
        if has_tree(sys) or is_frd(sys):
            return None
        extra = list(args[3:])
        x0 = None
        method = None
        placeholder = False
        kept = []
        for a in extra:
            s = text(a)
            aa = arr(a)
            if s is not None and s.lower() in ("zoh", "foh"):
                method = s.lower()
            elif aa is not None and aa.size == 0:
                placeholder = True  # [] x0 placeholder (D04)
            elif aa is not None:
                x0 = np.real(aa).ravel().astype(float)
                kept.append(a)
            else:
                kept.append(a)
        if not needs_time_fix(sys) and not placeholder \
                and not method:
            return None
        if not needs_time_fix(sys):
            # Explicit method (step 1170): MathWorks lsim
            # discretizes the continuous model with c2d
            # ('zoh'/'foh', dt = t(2)-t(1)) and simulates the
            # discrete model, so the foh equivalent carries a
            # feedthrough term and y(1) need not be zero.
            # Exact interpolation (the chain below) is a
            # different answer; use the c2d equivalent on a
            # uniform grid without delays.
            if method:
                got = lsim_c2d(sys, u_arg, t_arg, x0,
                               method, requested)
                if got is not None:
                    return got
            # only the [] placeholder was wrong: drop it and
            # let the underlying chain simulate
            new_args = [sys, u_arg, t_arg]
            if x0 is not None:
                new_args.append(col(x0))
            if method:
                new_args.append(method)
            return delegate(it, "lsim", new_args, requested)
        t = parse_time_arg("lsim", sys, t_arg)
        u = arr(u_arg)
        if u is None:
            err("lsim", "ماتریس ورودی عددی می‌خواهد")
        u = np.real(u).astype(float)
        ny, nu = io_size("lsim", sys)
        if u.ndim == 1:
            u = u.reshape(-1, 1)
        if u.shape[0] != len(t):
            err("lsim", "شمار سطرهای ورودی با بردار زمان "
                        "برابر نیست")
        if u.shape[1] == 1 and nu > 1:
            u = np.repeat(u, nu, axis=1)
        method = method or "foh"
        if has_internal_delay(sys):
            fwd, fbk, sign, tau_f, tau_h = internal_parts(sys)
            din, dout = io_delays("lsim", sys)
            if np.any(din) or np.any(dout):
                # input delay shifts the reference history
                r = np.array([input_value(
                    t, u, ti - float(np.max(din)), method,
                    np.zeros(nu)) for ti in t])
            else:
                r = u
            y, x = simulate_dde(fwd, fbk, sign, tau_f, tau_h,
                                t, r, method)
            return outs(requested, [y, col(t), x])
        A, B, C, D, ts = sys_ss("lsim", sys)
        if ts > 0:
            return None
        din, dout = io_delays("lsim", sys)
        x0v = np.zeros(A.shape[0]) if x0 is None else x0
        if x0v.size != A.shape[0]:
            err("lsim", "بردار حالت اولیه با مرتبهٔ سامانه "
                        "نمی‌خواند")
        y, x = simulate_cont(A, B, C, D, t, u, x0v, method,
                             din, dout)
        return outs(requested, [y, col(t), x])

    # --------------------------------------- freq handlers
    def parse_w(name, sys, arg):
        a = arr(arg)
        if a is None:
            err(name, "بردار بسامد عددی می‌خواهد")
        w = np.real(a).ravel().astype(float)
        if len(w) == 0 or np.any(w < 0) \
                or np.any(np.diff(w) <= 0):
            err(name, "بردار بسامد باید نامنفی و صعودی باشد")
        return w

    def default_w(name, sys):
        if is_frd(sys):
            return frd_data(sys)[0]
        if has_internal_delay(sys):
            fwd, fbk, sign, tau_f, tau_h = internal_parts(sys)
            A = ss_feedback(fwd, fbk, sign)[0]
        else:
            A = sys_ss(name, sys)[0]
        poles = np.linalg.eigvals(A) if A.shape[0] \
            else np.array([1.0])
        mags = np.abs(poles)
        mags = mags[mags > 0]
        lo = min(mags) / 100.0 if len(mags) else 1e-2
        hi = max(mags) * 100.0 if len(mags) else 1e2
        return np.logspace(math.log10(lo), math.log10(hi), 200)

    def freq_handler(name):
        def handler(it, args, requested):
            if not args or not is_sys(args[0]):
                return None
            sys = args[0]
            if has_tree(sys):
                return None
            special = is_frd(sys) or has_internal_delay(sys)
            if not special:
                return None
            rest = [a for a in args[1:]
                    if text(a) is None]
            w = parse_w(name, sys, rest[0]) if rest \
                else default_w(name, sys)
            resp = sys_resp(name, sys, w)
            ny, nu = resp.shape[0], resp.shape[1]
            if name == "bode":
                mag = np.abs(resp)
                ph = phase_deg(resp)
                if ny == 1 and nu == 1:
                    return outs(requested, [col(mag[0, 0]),
                                            col(ph[0, 0]),
                                            col(w)])
                return outs(requested, [mag, ph, col(w)])
            if name == "nyquist":
                if ny == 1 and nu == 1:
                    return outs(requested,
                                [col(resp[0, 0].real),
                                 col(resp[0, 0].imag),
                                 col(w)])
                return outs(requested,
                            [resp.real, resp.imag, col(w)])
            if name == "nichols":
                magdb = 20 * np.log10(np.maximum(
                    np.abs(resp), 1e-300))
                ph = phase_deg(resp)
                if ny == 1 and nu == 1:
                    return outs(requested, [col(magdb[0, 0]),
                                            col(ph[0, 0]),
                                            col(w)])
                return outs(requested, [magdb, ph, col(w)])
            if name == "sigma":
                sv = np.array([np.linalg.svd(
                    resp[:, :, k], compute_uv=False)
                    for k in range(len(w))])
                return outs(requested, [sv, col(w)])
            return None
        return handler

    def freqresp_handler(it, args, requested):
        if len(args) < 2 or not is_sys(args[0]):
            return None
        sys = args[0]
        if has_tree(sys):
            return None
        w_arg = arr(args[1])
        if w_arg is None:
            return None
        w = np.real(w_arg).ravel().astype(float)
        has_inf = np.any(np.isinf(w))
        if not has_inf and not has_internal_delay(sys):
            return None
        if has_inf and is_frd(sys):
            err("freqresp", "frd در بسامد بی‌نهایت داده "
                            "ندارد")
        finite = np.isfinite(w)
        ny, nu = io_size("freqresp", sys)
        resp = np.empty((ny, nu, len(w)), dtype=complex)
        if np.any(finite):
            resp[:, :, finite] = sys_resp(
                "freqresp", sys, w[finite])
        if has_inf:
            lim = limit_resp("freqresp", sys)
            for k in np.nonzero(~finite)[0]:
                resp[:, :, k] = lim
        if ny == 1 and nu == 1:
            return outs(requested, [col(resp[0, 0]), col(w)])
        return outs(requested,
                    [np.transpose(resp, (0, 1, 2)), col(w)])

    def evalfr_handler(it, args, requested):
        if len(args) < 2 or not is_sys(args[0]):
            return None
        sys = args[0]
        if not has_internal_delay(sys) or has_tree(sys):
            return None
        s = arr(args[1])
        if s is None or s.size != 1:
            return None
        sv = complex(s.ravel()[0])
        fwd, fbk, sign, tau_f, tau_h = internal_parts(sys)

        def at(p, tau):
            A, B, C, D = p
            G = C @ np.linalg.solve(
                sv * np.eye(A.shape[0]) - A, B) + D \
                if A.shape[0] else D.astype(complex)
            return G * np.exp(-sv * tau)

        G = at(fwd, tau_f)
        Hm = at(fbk, tau_h)
        out = np.linalg.solve(
            np.eye(G.shape[0]) - sign * G @ Hm, G)
        return outs(requested, [out])

    # ----------------------------------- stepinfo / lsiminfo
    def parse_info_options(name, args, allow_rise):
        """Name-value options; returns (rise_limits, thresh,
        positional args)."""
        rise = (0.1, 0.9)
        thresh = 0.02
        pos = []
        i = 0
        while i < len(args):
            s = text(args[i])
            if s is not None and i + 1 < len(args):
                key = s.lower()
                if key in ("risetimelimits",
                           "risetimethreshold") and allow_rise:
                    a = arr(args[i + 1])
                    if a is None or a.size != 2:
                        err(name, "RiseTimeLimits بردار "
                                  "دوعنصری می‌خواهد")
                    lo, hi = np.real(a).ravel()
                    if not (0.0 <= lo < hi <= 1.0):
                        err(name, "RiseTimeLimits باید "
                                  "0<=lo<hi<=1 باشد")
                    rise = (float(lo), float(hi))
                    i += 2
                    continue
                if key == "settlingtimethreshold":
                    v = scalar(args[i + 1])
                    if v is None or not (0.0 < v < 1.0):
                        err(name, "SettlingTimeThreshold "
                                  "اسکالر میان 0 و 1 می‌خواهد")
                    thresh = v
                    i += 2
                    continue
                err(name, f"گزینهٔ ناشناختهٔ «{s}»")
            pos.append(args[i])
            i += 1
        return rise, thresh, pos

    def cross_time(t, y, level, direction):
        """First time y crosses level moving in direction
        (+1 rising, -1 falling), linear interpolation."""
        s = direction * (y - level)
        for k in range(1, len(t)):
            if s[k - 1] < 0 <= s[k]:
                if s[k] == s[k - 1]:
                    return float(t[k])
                w = -s[k - 1] / (s[k] - s[k - 1])
                return float(t[k - 1]
                             + w * (t[k] - t[k - 1]))
        if s[0] >= 0:
            return float(t[0])
        return None

    def last_exit_time(t, errv, band):
        """First T after which |err| stays within band;
        None if still outside at the end."""
        outside = np.abs(errv) > band
        if not np.any(outside):
            return float(t[0])
        k = int(np.nonzero(outside)[0][-1])
        if k >= len(t) - 1:
            return None
        a0, a1 = abs(errv[k]), abs(errv[k + 1])
        if a0 == a1:
            return float(t[k + 1])
        w = (a0 - band) / (a0 - a1)
        return float(t[k] + w * (t[k + 1] - t[k]))

    def stepinfo_calc(t, y, yfinal, yinit, rise, thresh):
        t = np.asarray(t, float).ravel()
        y = np.asarray(y, float).ravel()
        span = yfinal - yinit
        direction = 1.0 if span >= 0 else -1.0
        lo_lvl = yinit + rise[0] * span
        hi_lvl = yinit + rise[1] * span
        t_lo = cross_time(t, y, lo_lvl, direction)
        t_hi = cross_time(t, y, hi_lvl, direction)
        rise_time = (t_hi - t_lo) if (t_lo is not None
                                      and t_hi is not None) \
            else float("nan")
        errv = y - yfinal
        emax = float(np.max(np.abs(errv))) if len(y) else 0.0
        settling = last_exit_time(
            t, errv, thresh * abs(span) if span != 0
            else thresh * emax)
        transient = last_exit_time(t, errv, thresh * emax)
        if t_hi is None:
            smin = smax = float("nan")
        else:
            tail = y[t >= t_hi]
            if len(tail) == 0:
                tail = y[-1:]
            # the response at the upper rise limit itself
            # belongs to the settling window
            smin = float(min(np.min(tail), hi_lvl))
            smax = float(max(np.max(tail), hi_lvl))
        dev = direction * (y - yinit)
        kpk = int(np.argmax(dev))
        peak = float(y[kpk])
        peak_time = float(t[kpk])
        if 0 < kpk < len(t) - 1:
            # parabolic refinement of the peak
            x = t[kpk - 1:kpk + 2]
            yy = dev[kpk - 1:kpk + 2]
            den = (x[0] - x[1]) * (x[0] - x[2]) * (x[1] - x[2])
            if den != 0:
                a_ = (x[2] * (yy[1] - yy[0])
                      + x[1] * (yy[0] - yy[2])
                      + x[0] * (yy[2] - yy[1])) / den
                b_ = (x[2] ** 2 * (yy[0] - yy[1])
                      + x[1] ** 2 * (yy[2] - yy[0])
                      + x[0] ** 2 * (yy[1] - yy[2])) / den
                if a_ < 0:
                    xv = -b_ / (2 * a_)
                    if x[0] <= xv <= x[2]:
                        peak_time = float(xv)
                        peak = float(yinit + direction * (
                            yy[1] + a_ * (xv - x[1]) ** 2
                            + b_ * (xv - x[1])
                            + 0.0))
                        # recompute peak value from the
                        # parabola through the three points
                        c_ = yy[0] - a_ * x[0] ** 2 - b_ * x[0]
                        peak = float(yinit + direction * (
                            a_ * xv ** 2 + b_ * xv + c_))
        if span != 0:
            over = max(0.0, direction * (peak - yfinal)
                       / abs(span) * 100.0)
            under_dev = float(np.min(dev))
            under = max(0.0, -under_dev / abs(span) * 100.0)
        else:
            over = under = 0.0
        return {
            "RiseTime": sc(rise_time),
            "TransientTime": sc(
                transient if transient is not None
                else float("nan")),
            "SettlingTime": sc(
                settling if settling is not None
                else float("nan")),
            "SettlingMin": sc(smin),
            "SettlingMax": sc(smax),
            "Overshoot": sc(over),
            "Undershoot": sc(under),
            "Peak": sc(peak),
            "PeakTime": sc(peak_time),
            # SteadyState is a Taraz extension kept for
            # compatibility with existing code; the nine
            # documented fields above come first
            "SteadyState": sc(yfinal),
        }

    def dcgain_of(name, v):
        if is_frd(v):
            w, resp = frd_data(v)
            k = int(np.argmin(np.abs(w)))
            return np.real(resp[:, :, k])
        if has_internal_delay(v):
            fwd, fbk, sign, tau_f, tau_h = internal_parts(v)
            G = dcgain_ss(fwd)
            Hm = dcgain_ss(fbk)
            return np.linalg.solve(
                np.eye(G.shape[0]) - sign * G @ Hm, G)
        return dcgain_ss(sys_ss(name, v)[:4])

    def dcgain_ss(p):
        A, B, C, D = p
        if A.shape[0] == 0:
            return D.copy()
        try:
            return D - C @ np.linalg.solve(A, B)
        except np.linalg.LinAlgError:
            return np.full_like(D, np.inf)

    def step_response_grid(name, sys, thresh):
        """Dense step response per input channel."""
        ny, nu = io_size(name, sys)
        d = fields(sys)
        ts = ts_of(d)
        if ts > 0:
            T = horizon_of(name, sys)
            steps = min(int(T / ts) + 1, 200001)
            t = ts * np.arange(steps)
        else:
            T = horizon_of(name, sys)
            # widen for tight settling thresholds
            if thresh < 0.02:
                T = T * max(1.0, math.log(thresh)
                            / math.log(0.02))
            t = np.linspace(0.0, T, 20001)
        ys = []
        for j in range(nu):
            if has_internal_delay(sys):
                fwd, fbk, sign, tau_f, tau_h = \
                    internal_parts(sys)
                din, dout = io_delays(name, sys)
                r = np.zeros((len(t), nu))
                r[:, j] = 1.0
                y, _ = simulate_dde(
                    fwd, fbk, sign, tau_f + float(din[j]),
                    tau_h, t, r, "zoh")
            elif ts > 0:
                # discrete: exact difference equation with
                # sample delays from InputDelay/Ts
                A, B, C, D, _ = sys_ss(name, sys)
                din, dout = io_delays(name, sys)
                nd = int(round(float(din[j]) / ts)) \
                    if din[j] else 0
                x = np.zeros(A.shape[0])
                y = np.zeros((len(t), ny))
                for k in range(len(t)):
                    u = np.zeros(nu)
                    u[j] = 1.0 if k >= nd else 0.0
                    y[k] = C @ x + D @ u
                    x = A @ x + B @ u
                if np.any(dout):
                    for c in range(ny):
                        nd_o = int(round(float(dout[c]) / ts))
                        if nd_o:
                            y[:, c] = np.concatenate(
                                [np.zeros(nd_o),
                                 y[:-nd_o, c]])
            else:
                A, B, C, D, _ = sys_ss(name, sys)
                din, dout = io_delays(name, sys)
                u = np.zeros((len(t), nu))
                u[:, j] = 1.0
                y, _ = simulate_cont(
                    A, B, C, D, t, u, np.zeros(A.shape[0]),
                    "zoh", din, dout)
            ys.append(y)
        return t, ys

    def stepinfo_handler(it, args, requested):
        if not args:
            return None
        rise, thresh, pos = parse_info_options(
            "stepinfo", list(args), allow_rise=True)
        if not pos:
            return None
        if is_sys(pos[0]):
            if has_tree(pos[0]) or is_frd(pos[0]):
                return None
            if len(pos) > 1:
                return None
            sys = pos[0]
            ny, nu = io_size("stepinfo", sys)
            t, ys = step_response_grid("stepinfo", sys, thresh)
            dc = dcgain_of("stepinfo", sys)
            rows = []
            for i in range(ny):
                row = []
                for j in range(nu):
                    yf = float(dc[i, j])
                    if not np.isfinite(yf):
                        yf = float(ys[j][-1, i])
                    row.append(stepinfo_calc(
                        t, ys[j][:, i], yf, 0.0, rise, thresh))
                rows.append(row)
            keys = list(rows[0][0].keys())
            return outs(requested,
                        [StructArray(keys, rows)])
        # data form stepinfo(y,t[,yfinal[,yinit]])
        if len(pos) < 2 or len(pos) > 4:
            return None
        y = arr(pos[0])
        t = arr(pos[1])
        if y is None or t is None:
            return None
        y = np.real(y).astype(float)
        t = np.real(t).ravel().astype(float)
        if y.ndim == 1:
            y = y.reshape(-1, 1)
        elif y.shape[0] == 1 and y.shape[1] == len(t) \
                and len(t) != 1:
            y = y.T
        if y.shape[0] != len(t):
            err("stepinfo", "طول y و t برابر نیست")
        yfinal = scalar(pos[2]) if len(pos) > 2 else None
        yinit = scalar(pos[3]) if len(pos) > 3 else 0.0
        row = []
        for c in range(y.shape[1]):
            yf = float(y[-1, c]) if yfinal is None else yfinal
            row.append(stepinfo_calc(
                t, y[:, c], yf, yinit or 0.0, rise, thresh))
        keys = list(row[0].keys())
        return outs(requested, [StructArray(keys, [row])])

    def lsiminfo_handler(it, args, requested):
        if not args:
            return None
        rise, thresh, pos = parse_info_options(
            "lsiminfo", list(args), allow_rise=False)
        if len(pos) < 2 or len(pos) > 4:
            return None
        y = arr(pos[0])
        t = arr(pos[1])
        if y is None or t is None:
            return None
        y = np.real(y).astype(float)
        t = np.real(t).ravel().astype(float)
        if y.ndim == 1:
            y = y.reshape(-1, 1)
        elif y.shape[0] == 1 and y.shape[1] == len(t) \
                and len(t) != 1:
            y = y.T
        if y.shape[0] != len(t):
            err("lsiminfo", "طول y و t برابر نیست")
        yfinal = scalar(pos[2]) if len(pos) > 2 else None
        yinit = scalar(pos[3]) if len(pos) > 3 else 0.0
        row = []
        for c in range(y.shape[1]):
            yc = y[:, c]
            yf = float(yc[-1]) if yfinal is None else yfinal
            yi = yinit or 0.0
            errv = yc - yf
            emax = float(np.max(np.abs(errv))) if len(yc) \
                else 0.0
            band_s = thresh * abs(yf - yi) if yf != yi \
                else thresh * emax
            settling = last_exit_time(t, errv, band_s)
            transient = last_exit_time(t, errv,
                                       thresh * emax)
            dev = np.abs(yc - yi)
            kpk = int(np.argmax(dev)) if len(yc) else 0
            kmin = int(np.argmin(yc)) if len(yc) else 0
            kmax = int(np.argmax(yc)) if len(yc) else 0
            row.append({
                "TransientTime": sc(
                    transient if transient is not None
                    else float("nan")),
                "SettlingTime": sc(
                    settling if settling is not None
                    else float("nan")),
                "Peak": sc(float(dev[kpk]) if len(yc)
                           else float("nan")),
                "PeakTime": sc(float(t[kpk]) if len(yc)
                               else float("nan")),
                "Min": sc(float(yc[kmin])),
                "MinTime": sc(float(t[kmin])),
                "Max": sc(float(yc[kmax])),
                "MaxTime": sc(float(t[kmax])),
            })
        keys = list(row[0].keys())
        return outs(requested, [StructArray(keys, [row])])

    # --------------------------- system-form design calls
    def ctrb_obsv_handler(name):
        def handler(it, args, requested):
            if len(args) != 1 or not is_sys(args[0]):
                return None
            if has_tree(args[0]) or is_frd(args[0]):
                return None
            A, B, C, D, ts = sys_ss(name, args[0])
            if name == "ctrb":
                return delegate(it, "ctrb", [A, B], requested)
            return delegate(it, "obsv", [A, C], requested)
        return handler

    def dlqr_handler(it, args, requested):
        if len(args) < 3 or not is_sys(args[0]):
            return None
        if has_tree(args[0]) or is_frd(args[0]):
            return None
        A, B, C, D, ts = sys_ss("dlqr", args[0])
        return delegate(it, "dlqr", [A, B] + list(args[1:]),
                        requested)

    def zero_handler(it, args, requested):
        if requested < 2 or not args or not is_sys(args[0]):
            return None
        sys = args[0]
        if has_tree(sys) or is_frd(sys):
            return None
        ny, nu = io_size("zero", sys)
        if ny != 1 or nu != 1:
            err("zero", "خروجی بهره فقط برای سامانهٔ تک‌ورودی"
                        "‌تک‌خروجی مستند است")
        d = fields(sys)
        if "Numerator" in d and not isinstance(
                d["Numerator"], CellArray):
            num = poly_of("zero", d["Numerator"])
            den = poly_of("zero", d["Denominator"])
            gain = num[0] / den[0] if np.any(num) else 0.0
        elif "K" in d and scalar(d["K"]) is not None:
            gain = scalar(d["K"])
            num = None
        else:
            A, B, C, D, ts = sys_ss("zero", sys)
            num, den = ss_numden(A, B, C, D)
            gain = num[0] / den[0] if np.any(num) else 0.0
        z = delegate_nout(it, "zero", [sys], 1)
        return outs(requested, [z, sc(gain)])

    def tol_value(name, v):
        tol = scalar(v)
        if tol is None or tol <= 0:
            err(name, "تلرانس اسکالر مثبت می‌خواهد")
        return tol

    def norm_handler(it, args, requested):
        if not args or not is_sys(args[0]):
            return None
        sys = args[0]
        if has_tree(sys):
            return None
        kind = None
        tol = None
        if len(args) >= 2:
            s = text(args[1])
            v = scalar(args[1])
            if s is not None:
                kind = s.lower()
            elif v is not None and math.isinf(v):
                kind = "inf"
            elif v is not None and v == 2:
                return None
            else:
                return None
        if len(args) >= 3:
            tol = tol_value("norm", args[2])
        if kind in (None, "inf", "infinity"):
            # MATLAB norm(sys) is the H-infinity norm
            if is_frd(sys):
                w, resp = frd_data(sys)
                sv = [np.linalg.svd(resp[:, :, k],
                                    compute_uv=False)[0]
                      for k in range(len(w))]
                k = int(np.argmax(sv))
                return outs(requested,
                            [sc(sv[k]), sc(w[k])])
            if requested >= 2 or kind is None or tol:
                g = delegate_nout(it, "getPeakGain", [sys], 2)
                g0, f0 = unpack(g, 2)
                return outs(requested, [g0, f0])
            return None
        return None

    def hinfnorm_handler(it, args, requested):
        if len(args) < 2 or not is_sys(args[0]):
            return None
        tol_value("hinfnorm", args[1])
        return delegate(it, "hinfnorm", [args[0]], requested)

    # ------------------------------------------ feedback
    def feedback_handler(it, args, requested):
        if len(args) < 2:
            return None
        g_arg, h_arg = args[0], args[1]
        if has_tree(g_arg) or has_tree(h_arg):
            return None
        if is_frd(g_arg) or is_frd(h_arg):
            return None
        sign = -1.0
        if len(args) >= 3:
            s = scalar(args[2])
            if s is None or s == 0:
                return None
            sign = 1.0 if s > 0 else -1.0
        g_sys = is_sys(g_arg)
        h_sys = is_sys(h_arg)
        if not g_sys and not h_sys:
            return None
        # delays live on the operands; a static gain has none
        tau_f = tau_h = 0.0
        if g_sys:
            din, dout = io_delays("feedback", g_arg)
            tau_f = float(np.max(din)) if din.size else 0.0
            if np.any(dout):
                tau_h += float(np.max(dout))
        if h_sys:
            din, dout = io_delays("feedback", h_arg)
            tau_h += float(np.max(din)) if din.size else 0.0
            if np.any(dout):
                tau_f += float(np.max(dout))
        if has_internal_delay(g_arg) \
                or has_internal_delay(h_arg):
            return None
        if tau_f + tau_h <= 0:
            return None
        A1, B1, C1, D1, ts1 = operand_ss("feedback", g_arg)
        A2, B2, C2, D2, ts2 = operand_ss("feedback", h_arg)
        ts = ts1 or ts2
        if ts > 0:
            return None  # discrete internal delay: remainder
        if C1.shape[0] != B2.shape[1] \
                or C2.shape[0] != B1.shape[1]:
            err("feedback", "ابعاد حلقه نمی‌خواند")
        fwd = make_ss(A1, B1, C1, D1, 0.0)
        fbk = make_ss(A2, B2, C2, D2, 0.0)
        A, B, C, D = ss_feedback((A1, B1, C1, D1),
                                 (A2, B2, C2, D2), sign)
        extra = {
            "InternalDelay": sc(tau_f + tau_h),
            "ForwardSystem": fwd,
            "FeedbackSystem": fbk,
            "FeedbackSign": sc(sign),
            "ForwardDelay": sc(tau_f),
            "FeedbackDelay": sc(tau_h),
        }
        return outs(requested,
                    [make_ss(A, B, C, D, 0.0, extra)])

    # -------------------------------------- tf / zpk cells
    def parse_nv(name, args):
        """Split positional args from name-value pairs."""
        pos, nv = [], {}
        i = 0
        while i < len(args):
            s = text(args[i])
            if s is not None and i + 1 < len(args):
                nv[s] = args[i + 1]
                i += 2
            else:
                pos.append(args[i])
                i += 1
        return pos, nv

    def cell_polys(name, v):
        if not isinstance(v, CellArray):
            return None
        rows = []
        for i in range(v.shape[0]):
            row = []
            for j in range(v.shape[1]):
                row.append(poly_of(name, v.data[i][j]))
            rows.append(row)
        return rows

    def tf_handler(it, args, requested):
        if len(args) < 2:
            return None
        if not isinstance(args[0], CellArray) \
                or not isinstance(args[1], CellArray):
            return None
        pos, nv = parse_nv("tf", list(args[2:]))
        ts = 0.0
        if pos:
            v = scalar(pos[0])
            if v is None:
                return None
            ts = v
        nums = cell_polys("tf", args[0])
        dens = cell_polys("tf", args[1])
        if len(nums) != len(dens) or any(
                len(r1) != len(r2)
                for r1, r2 in zip(nums, dens)):
            err("tf", "ابعاد سلول صورت و مخرج برابر نیست")
        num_cell = CellArray(
            [[p.reshape(1, -1) for p in row] for row in nums])
        den_cell = CellArray(
            [[p.reshape(1, -1) for p in row] for row in dens])
        d = {"Numerator": num_cell, "Denominator": den_cell,
             "Ts": sc(ts)}
        for k, v in nv.items():
            d[k] = v
        return outs(requested, [make_struct(d)])

    def zpk_handler(it, args, requested):
        if len(args) < 3:
            return None
        if not isinstance(args[0], CellArray) \
                or not isinstance(args[1], CellArray):
            return None
        pos, nv = parse_nv("zpk", list(args[3:]))
        ts = scalar(pos[0]) if pos else 0.0
        if ts is None:
            return None
        k_arg = arr(args[2])
        if k_arg is None:
            return None
        ny, nu = args[0].shape
        if args[1].shape != (ny, nu):
            err("zpk", "ابعاد سلول صفر و قطب برابر نیست")
        gains = np.real(k_arg).astype(float)
        if gains.size == 1:
            gains = np.full((ny, nu), gains.ravel()[0])
        nums, dens = [], []
        for i in range(ny):
            nrow, drow = [], []
            for j in range(nu):
                z = arr(args[0].data[i][j])
                p = arr(args[1].data[i][j])
                z = np.array([]) if z is None or z.size == 0 \
                    else z.ravel()
                p = np.array([]) if p is None or p.size == 0 \
                    else p.ravel()
                num = np.poly(z) * gains[i, j] if len(z) \
                    else np.array([gains[i, j]])
                den = np.poly(p) if len(p) else np.array([1.0])
                nrow.append(np.real(num).reshape(1, -1))
                drow.append(np.real(den).reshape(1, -1))
            nums.append(nrow)
            dens.append(drow)
        d = {"Numerator": CellArray(nums),
             "Denominator": CellArray(dens), "Ts": sc(ts)}
        for k, v in nv.items():
            d[k] = v
        return outs(requested, [make_struct(d)])

    # ------------------------------------------ pidtune
    def is_pidtune_options(v):
        d = fields(v)
        return d is not None and "PhaseMargin" in d \
            and "DesignFocus" in d \
            and "NumUnstablePoles" in d

    def pidtune_handler(it, args, requested):
        opts = None
        kept = []
        for a in args:
            if is_pidtune_options(a):
                opts = fields(a)
            else:
                kept.append(a)
        if opts is None:
            return None
        if not kept or not is_sys(kept[0]):
            err("pidtune", "سامانه می‌خواهد")
        result = delegate(it, "pidtune", kept,
                          max(requested, 1))
        vals = unpack(result, max(requested, 1))
        ctrl = vals[0]
        target = scalar(opts["PhaseMargin"])
        if target is not None and is_sys(ctrl):
            ctrl = tune_phase_margin(it, kept[0], ctrl,
                                     target)
            vals[0] = ctrl
        return outs(requested, vals)

    def loop_pm_wc(ctrl, sys, cache=None):
        """(phase margin deg, gain crossover) of ctrl*sys;
        smallest phase margin over gain crossovers. The
        plant response is cached across retune trials and
        the pid response is analytic."""
        if cache is None:
            w = np.logspace(-5, 5, 2001)
            try:
                rs = sys_resp("pidtune", sys, w)[0, 0]
            except EvalError:
                return None, None, None
            cache = (w, rs)
        w, rs = cache
        d = fields(ctrl)
        kp = scalar(d.get("Kp")) or 0.0
        ki = scalar(d.get("Ki")) or 0.0
        kd = scalar(d.get("Kd")) or 0.0
        tf_ = scalar(d.get("Tf")) or 0.0
        jw = 1j * w
        rc = kp + ki / jw + kd * jw / (tf_ * jw + 1.0)
        L = rc * rs
        mag = np.abs(L)
        ph = np.degrees(np.unwrap(np.angle(L)))
        cross = np.nonzero((mag[:-1] - 1.0)
                           * (mag[1:] - 1.0) <= 0)[0]
        best = None
        for k in cross:
            if mag[k + 1] == mag[k]:
                continue
            f = (math.log(1.0 / mag[k])
                 / math.log(mag[k + 1] / mag[k]))
            pm = 180.0 + ph[k] + f * (ph[k + 1] - ph[k])
            wc = w[k] * (w[k + 1] / w[k]) ** f
            if best is None or pm < best[0]:
                best = (pm, wc)
        if best is None:
            return None, None, cache
        return best[0], best[1], cache

    def retune_pid(ctrl, k, m):
        """Gain factor k and integral-corner factor m."""
        d = dict(fields(ctrl))
        kp = (scalar(d.get("Kp")) or 0.0) * k
        ki = (scalar(d.get("Ki")) or 0.0) * k * m
        kd = (scalar(d.get("Kd")) or 0.0) * k
        tf_ = scalar(d.get("Tf")) or 0.0
        d["Kp"], d["Ki"], d["Kd"] = sc(kp), sc(ki), sc(kd)
        if ki != 0.0:
            d["Ti"] = sc(kp / ki if ki else 0.0)
        if kd != 0.0 and kp != 0.0:
            d["Td"] = sc(kd / kp)
        # C(s) = (Kd s^2 + Kp s + Ki) / (s (Tf s + 1)),
        # dropping leading zero coefficients
        num = trim(np.array([kd, kp, ki]))
        den = np.array([tf_, 1.0, 0.0]) if tf_ > 0 \
            else np.array([1.0, 0.0])
        if ki == 0.0:
            num = trim(np.array([kd, kp]))
            den = np.array([tf_, 1.0]) if tf_ > 0 \
                else np.array([1.0])
        d["Numerator"] = num.reshape(1, -1)
        d["Denominator"] = den.reshape(1, -1)
        return make_struct(d)

    def tune_phase_margin(it, sys, ctrl, target):
        """Retune (gain, integral corner) so the loop phase
        margin meets the target; among the solutions take
        the highest crossover, as pidtune pushes bandwidth
        when a smaller phase margin is requested."""
        d = fields(ctrl)
        if d is None or "Kp" not in d:
            return ctrl
        pm0, wc0, cache = loop_pm_wc(ctrl, sys)
        if pm0 is None or not np.isfinite(pm0):
            return ctrl
        if abs(pm0 - target) < 0.5:
            return ctrl
        solutions = []
        for m in np.logspace(-2, 2, 25):
            ks = np.logspace(-4, 4, 25)
            prev = None
            for k in ks:
                pm, wc, _ = loop_pm_wc(
                    retune_pid(ctrl, k, m), sys, cache)
                if pm is None:
                    prev = None
                    continue
                if prev is not None and (prev[1] - target) \
                        * (pm - target) <= 0 \
                        and prev[1] != pm:
                    lo, hi = prev[0], k
                    pm_lo = prev[1]
                    for _ in range(24):
                        mid = math.sqrt(lo * hi)
                        pm_mid, wc_mid, _ = loop_pm_wc(
                            retune_pid(ctrl, mid, m), sys,
                            cache)
                        if pm_mid is None:
                            break
                        if (pm_mid - target) \
                                * (pm_lo - target) > 0:
                            lo, pm_lo = mid, pm_mid
                        else:
                            hi = mid
                    k_sol = math.sqrt(lo * hi)
                    pm_sol, wc_sol, _ = loop_pm_wc(
                        retune_pid(ctrl, k_sol, m), sys, cache)
                    if pm_sol is not None and abs(
                            pm_sol - target) < 1.0:
                        solutions.append((wc_sol, k_sol, m))
                    break
                prev = (k, pm)
        if not solutions:
            return ctrl
        solutions.sort(reverse=True)
        _, k, m = solutions[0]
        return retune_pid(ctrl, k, m)

    def scale_pid(ctrl, k):
        d = dict(fields(ctrl))
        for key in ("Kp", "Ki", "Kd", "Numerator"):
            if key in d and arr(d[key]) is not None:
                d[key] = np.real(arr(d[key])) * k
        return make_struct(d)

    # ------------------------------------------ get / cat
    LTI_DEFAULTS = ("Name", "TimeUnit", "Notes", "UserData",
                    "InputName", "OutputName", "InputDelay",
                    "OutputDelay", "ioDelay", "StateName",
                    "Variable")

    def lti_default(name, sys, prop):
        d = fields(sys)
        if d is None or not is_sys(sys):
            return None, False
        if prop in d:
            return d[prop], True
        ny, nu = io_size(name, sys)
        ts = ts_of(d)
        if prop == "Name":
            return "", True
        if prop == "TimeUnit":
            return "seconds", True
        if prop == "Notes":
            return CellArray([[np.zeros((0, 0))]]), True
        if prop == "UserData":
            return np.zeros((0, 0)), True
        if prop == "InputName":
            return CellArray([[""] * nu]), True
        if prop == "OutputName":
            return CellArray([[""] * ny]), True
        if prop == "InputDelay":
            return np.zeros((1, nu)), True
        if prop == "OutputDelay":
            return np.zeros((ny, 1)), True
        if prop == "ioDelay":
            return np.zeros((ny, nu)), True
        if prop == "StateName":
            if "A" in d and arr(d["A"]) is not None:
                n = arr(d["A"]).shape[0]
            else:
                n = 0
            return CellArray([[""] * n]), True
        if prop == "Variable":
            if "Numerator" in d or "Z" in d or "Kp" in d:
                return ("z" if ts > 0 else "s"), True
            return None, False
        return None, False

    def get_handler(it, args, requested):
        if not args or not is_sys(args[0]):
            return None
        sys = args[0]
        if len(args) == 1:
            base = delegate(it, "get", [sys], 1)
            bd = fields(base)
            if bd is None:
                return base
            d = dict(bd)
            for prop in LTI_DEFAULTS:
                if prop not in d:
                    v, ok = lti_default("get", sys, prop)
                    if ok:
                        d[prop] = v
            return outs(requested, [make_struct(d)])
        prop = text(args[1])
        if prop is None:
            return None
        v, ok = lti_default("get", sys, prop)
        if ok:
            return outs(requested, [v])
        return None

    def cat_handler(it, args, requested):
        if len(args) < 3:
            return None
        dim = scalar(args[0])
        parts = list(args[1:])
        if dim not in (1.0, 2.0):
            return None
        if not any(is_sys(p) for p in parts):
            return None
        fn = "vertcat" if dim == 1.0 else "horzcat"
        result = parts[0]
        for p in parts[1:]:
            result = delegate_nout(it, fn, [result, p], 1)
        return outs(requested, [result])

    # --------------------- uncertainty tree evaluation
    BLOCK_KEYS = ("NominalValue", "Range", "PlusMinus",
                  "Percentage", "Mode", "Radius", "Bound",
                  "DGM", "Skew", "Size", "WL", "WR",
                  "SampleStateDimension")

    def block_from_row(row):
        b = {"Name": row["Name"], "Type": row["Type"]}
        for k in BLOCK_KEYS:
            if k in row:
                b[k] = row[k]
        return b

    def block_to_struct(b):
        d = {"Name": b["Name"], "Type": b["Type"]}
        for k in BLOCK_KEYS:
            if k in b:
                d[k] = b[k]
        return make_struct(d)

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
            node["block"] = block_from_row(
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
        d = {"NodeType": node["kind"]}
        if "sign" in node:
            d["Sign"] = sc(node["sign"])
        if "scalar" in node:
            d["Scalar"] = sc(node["scalar"])
        if "left" in node:
            d["Left"] = node_to_struct(node["left"])
        if "right" in node:
            d["Right"] = node_to_struct(node["right"])
        if "sys" in node:
            d["Sys"] = node["sys"]
        if "block" in node:
            d["Block"] = block_to_struct(node["block"])
        if "tunable" in node:
            d["Tunable"] = node["tunable"]
        if "num" in node:
            d["Num"] = CellArray(
                [[node_to_struct(c) for c in node["num"]]])
            d["Den"] = CellArray(
                [[node_to_struct(c) for c in node["den"]]])
        if "mats" in node:
            d["Mats"] = CellArray([[
                CellArray([[CellArray(
                    [[node_to_struct(c) for c in r]])
                    for r in mat]])
                for mat in node["mats"]]])
        return make_struct(d)

    def tree_of(v):
        d = fields(v)
        if d is not None and "Tree" in d:
            return node_from_struct(d["Tree"])
        return None

    def collect_blocks(node, out=None):
        if out is None:
            out = []
        if node["kind"] == "block":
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

    def block_nominal_value(b):
        t = b["Type"]
        if t == "ureal":
            return sc(float(np.asarray(
                b["NominalValue"], float).ravel()[0]))
        if t == "ucomplex":
            return np.asarray(b["NominalValue"],
                              complex).reshape(1, 1)
        if t == "ultidyn":
            r, c = [int(x) for x in np.asarray(
                b["Size"], float).ravel()]
            return np.zeros((r, c))
        if t == "umat":
            return np.asarray(b["NominalValue"], float)
        if t == "umargin":
            return sc(1.0)
        err("usubs", f"نوع بلوک {t} شناخته نیست")

    def value_ss(name, v):
        """(A,B,C,D,ts) for a substituted/sampled value."""
        if is_sys(v):
            return sys_ss(name, v)
        a = arr(v)
        if a is None:
            err(name, "مقدار جایگذاری عدد یا سامانه باشد")
        if np.iscomplexobj(a):
            return (np.zeros((0, 0)), np.zeros((0, a.shape[1])),
                    np.zeros((a.shape[0], 0)), a.astype(complex),
                    0.0)
        A, B, C, D = static_ss(a.astype(float))
        return A, B, C, D, 0.0

    def eval_tree(name, node, values):
        """Numeric (A,B,C,D,ts); values maps block name to a
        value/system, missing blocks take nominal values."""
        k = node["kind"]
        if k == "sys":
            return sys_ss(name, node["sys"])
        if k == "block":
            b = node["block"]
            if b["Name"] in values:
                return value_ss(name, values[b["Name"]])
            return value_ss(name, block_nominal_value(b))
        if k == "scalar":
            return value_ss(name, sc(node["scalar"]))
        if k == "tunable":
            row = node["tunable"].data[0][0]
            if row.get("Name") in values:
                return value_ss(name, values[row["Name"]])
            return sys_ss(name, node["tunable"])
        if k == "tfpoly":
            num = np.array([eval_tree(name, c, values)[3]
                            .ravel()[0]
                            for c in node["num"]], dtype=float)
            den = np.array([eval_tree(name, c, values)[3]
                            .ravel()[0]
                            for c in node["den"]], dtype=float)
            A, B, C, D = realisation(num, den)
            return A, B, C, D, 0.0
        if k == "ssmat":
            mats = []
            for mat in node["mats"]:
                mats.append(np.array(
                    [[eval_tree(name, c, values)[3].ravel()[0]
                      for c in r] for r in mat], dtype=float))
            A, B, C, D = mats
            return A, B, C, D, 0.0
        if k == "neg":
            A, B, C, D, ts = eval_tree(name, node["left"],
                                       values)
            return A, B, -C, -D, ts
        if k == "scale":
            A, B, C, D, ts = eval_tree(name, node["left"],
                                       values)
            g = node["scalar"]
            return A, B, g * C, g * D, ts
        if k == "inv":
            p = eval_tree(name, node["left"], values)
            return ss_inv(p[:4]) + (p[4],)
        if k == "transpose":
            A, B, C, D, ts = eval_tree(name, node["left"],
                                       values)
            return A.T, C.T, B.T, D.T, ts
        if k == "lft":
            P = eval_tree(name, node["left"], values)
            K = eval_tree(name, node["right"], values)
            return lft_ss(name, P, K), P[4]
        if k == "augw":
            err(name, "جایگذاری در سامانهٔ ساخته‌شده با augw "
                      "در این گام پشتیبانی نمی‌شود")
        L = eval_tree(name, node["left"], values)
        R = eval_tree(name, node["right"], values)
        if k == "add":
            return ss_parallel(L[:4], R[:4], 1.0) + (L[4],)
        if k == "sub":
            return ss_parallel(L[:4], R[:4], -1.0) + (L[4],)
        if k == "series":
            return ss_series(L[:4], R[:4]) + (L[4],)
        if k == "hcat":
            return ss_hcat([L[:4], R[:4]]) + (L[4],)
        if k == "vcat":
            return ss_vcat([L[:4], R[:4]]) + (L[4],)
        if k == "blkdiag":
            return ss_blkdiag([L[:4], R[:4]]) + (L[4],)
        if k == "feedback":
            return ss_feedback(L[:4], R[:4],
                               node.get("sign", -1.0)) + (L[4],)
        err(name, f"گرهٔ {k} شناخته نیست")

    def lft_ss(name, P, K):
        """Upper LFT: z=P11 w+P12 u, y=P21 w+P22 u, w=K z."""
        A, B, C, D, ts = P
        Ak, Bk, Ck, Dk, _ = K
        nz, nw = Ck.shape[1], Bk.shape[1]
        # D partitioned [D11 D12; D21 D22], D11: nz x nw
        Bw, Bu = B[:, :nw], B[:, nw:]
        Cz, Cy = C[:nz], C[nz:]
        D11, D12 = D[:nz, :nw], D[:nz, nw:]
        D21, D22 = D[nz:, :nw], D[nz:, nw:]
        M = np.eye(nz) - D11 @ Dk
        Mi = np.linalg.inv(M)
        # z = Mi (Cz x + D11 Ck xk + D12 u)
        Zx = Mi @ Cz
        Zk = Mi @ (D11 @ Ck)
        Zu = Mi @ D12
        Acl = np.block([
            [A + Bw @ Dk @ Zx, Bw @ (Ck + Dk @ Zk)],
            [Bk @ Zx, Ak + Bk @ Zk]])
        Bcl = np.vstack([Bu + Bw @ Dk @ Zu, Bk @ Zu])
        Ccl = np.hstack([Cy + D21 @ Dk @ Zx,
                         D21 @ (Ck + Dk @ Zk)])
        Dcl = D22 + D21 @ Dk @ Zu
        return Acl, Bcl, Ccl, Dcl

    def substitute_tree(node, values):
        k = node["kind"]
        if k == "block" and node["block"]["Name"] in values:
            v = values[node["block"]["Name"]]
            if not is_sys(v):
                a = arr(v)
                v = make_ss(*static_ss(
                    np.real(a).astype(float)), 0.0) \
                    if a is not None \
                    and not np.iscomplexobj(a) else v
            return {"kind": "sys", "sys": v}
        node = dict(node)
        for key in ("left", "right"):
            if key in node:
                node[key] = substitute_tree(node[key], values)
        for key in ("num", "den"):
            if key in node:
                node[key] = [substitute_tree(c, values)
                             for c in node[key]]
        if "mats" in node:
            node["mats"] = [[[substitute_tree(c, values)
                              for c in r] for r in mat]
                            for mat in node["mats"]]
        return node

    def wrap_tree(name, node, values=None):
        values = values or {}
        blocks = collect_blocks(node)
        nominal = eval_tree(name, node, values)
        A, B, C, D, ts = nominal
        if np.iscomplexobj(D) and np.any(D.imag != 0):
            d = {"A": A, "B": B, "C": C, "D": D, "Ts": sc(ts),
                 "NominalValue": make_struct(
                     {"A": A, "B": B, "C": C, "D": D,
                      "Ts": sc(ts)})}
        else:
            base = make_ss(np.real(A), np.real(B), np.real(C),
                           np.real(D), ts)
            d = dict(fields(base))
            d["NominalValue"] = base
        if blocks:
            unc = {}
            for b in blocks:
                unc[b["Name"]] = block_to_struct(b)
            d["Uncertainty"] = make_struct(unc)
        d["Tree"] = node_to_struct(node)
        return make_struct(d)

    def parse_subs(name, args):
        values = {}
        i = 0
        while i < len(args):
            s = text(args[i])
            if s is not None and i + 1 < len(args):
                values[s] = args[i + 1]
                i += 2
            elif isinstance(args[i], StructArray) \
                    and args[i].size == 1:
                for k, v in fields(args[i]).items():
                    values[k] = v
                i += 1
            else:
                err(name, "جفت نام-مقدار یا ساختار مقدارها "
                          "می‌خواهد")
        return values

    def usubs_fn(it, a):
        if not a:
            err("usubs", "سامانه می‌خواهد")
        sys = a[0]
        values = parse_subs("usubs", list(a[1:]))
        node = tree_of(sys)
        if node is None:
            d = fields(sys)
            if d is not None and d.get("Type") in (
                    "ureal", "ucomplex", "ultidyn", "umat",
                    "umargin"):
                b = block_from_row(d)
                if b["Name"] in values:
                    return value_to_system(
                        values[b["Name"]])
                return sys
            return sys
        new_node = substitute_tree(node, values)
        remaining = collect_blocks(new_node)
        if not remaining:
            A, B, C, D, ts = eval_tree("usubs", new_node, {})
            return make_ss(A, B, C, D, ts)
        return wrap_tree("usubs", new_node)

    def value_to_system(v):
        if is_sys(v):
            return v
        a = arr(v)
        if a is None:
            err("usubs", "مقدار عدد یا سامانه باشد")
        if np.iscomplexobj(a):
            return make_struct({
                "A": np.zeros((0, 0)),
                "B": np.zeros((0, a.shape[1])),
                "C": np.zeros((a.shape[0], 0)),
                "D": a.astype(complex), "Ts": sc(0.0)})
        return make_ss(*static_ss(a.astype(float)), 0.0)

    def sample_block(it, b):
        rng = getattr(it, "_rng", None) \
            or np.random.default_rng()
        t = b["Type"]
        if t == "ureal":
            lo, hi = np.asarray(b["Range"], float).ravel()
            return sc(lo + (hi - lo) * rng.random())
        if t == "ucomplex":
            nom = complex(np.asarray(
                b["NominalValue"], complex).ravel()[0])
            rad = float(np.asarray(b["Radius"], float)
                        .ravel()[0])
            r = rad * math.sqrt(rng.random())
            th = 2 * math.pi * rng.random()
            return np.array([[nom + r * np.exp(1j * th)]])
        if t == "umat":
            nom = np.asarray(b["NominalValue"], float)
            WL = np.asarray(b["WL"], float)
            WR = np.asarray(b["WR"], float)
            return nom + WL @ rng.standard_normal(
                (WL.shape[1], WR.shape[0])) @ WR
        if t == "umargin":
            dgm = b.get("DGM")
            if dgm is not None:
                g = float(np.asarray(dgm, float).ravel()[0])
                if g > 1:
                    return sc(math.exp(
                        rng.uniform(-0.5, 0.5)
                        * math.log(g)))
            return sc(1.0)
        if t == "ultidyn":
            r, c = [int(x) for x in np.asarray(
                b["Size"], float).ravel()]
            bound = float(np.asarray(
                b.get("Bound", sc(1.0)), float).ravel()[0])
            n = 2
            if "SampleStateDimension" in b:
                n = int(np.asarray(
                    b["SampleStateDimension"], float)
                    .ravel()[0]) or 2
            A = rng.standard_normal((n, n))
            ev = np.linalg.eigvals(A)
            A = A - (max(ev.real) + 0.5
                     + rng.random()) * np.eye(n)
            B = rng.standard_normal((n, c))
            C = rng.standard_normal((r, n))
            D = np.zeros((r, c))
            probe = make_ss(A, B, C, D, 0.0)
            g = delegate_nout(it, "getPeakGain", [probe], 1)
            peak = scalar(unpack(g, 1)[0])
            if peak and peak > 0:
                C = C * (bound * rng.uniform(0.3, 1.0) / peak)
            return make_ss(A, B, C, D, 0.0)
        err("usample", f"نوع بلوک {t} شناخته نیست")

    def usample_fn(it, a):
        if not a:
            err("usample", "سامانه می‌خواهد")
        sys = a[0]
        n = int(scalar(a[1])) if len(a) > 1 \
            and scalar(a[1]) is not None else 1
        if n < 1:
            err("usample", "شمار نمونه مثبت باشد")
        node = tree_of(sys)
        if node is None:
            d = fields(sys)
            if d is not None and d.get("Type") in (
                    "ureal", "ucomplex", "ultidyn", "umat",
                    "umargin"):
                node = {"kind": "block",
                        "block": block_from_row(d)}
            else:
                # numeric system: every sample is itself
                rows = [dict(fields(sys)) for _ in range(n)]
                keys = list(rows[0].keys())
                return multi_out(it, [
                    StructArray(keys, [rows]),
                    StructArray([], [[{}] * n])])
        blocks = collect_blocks(node)
        uniq = {}
        for b in blocks:
            uniq[b["Name"]] = b
        samples, value_rows = [], []
        for _ in range(n):
            values = {name: sample_block(it, b)
                      for name, b in uniq.items()}
            A, B, C, D, ts = eval_tree("usample", node, values)
            if np.iscomplexobj(D) and np.any(D.imag != 0):
                samples.append({"A": A, "B": B, "C": C,
                                "D": D, "Ts": sc(ts)})
            else:
                samples.append(dict(fields(make_ss(
                    np.real(A), np.real(B), np.real(C),
                    np.real(D), ts))))
            value_rows.append(values)
        keys = []
        for s in samples:
            for k in s:
                if k not in keys:
                    keys.append(k)
        for s in samples:
            for k in keys:
                s.setdefault(k, np.zeros((0, 0)))
        vkeys = list(uniq.keys())
        return multi_out(it, [
            StructArray(keys, [samples]),
            StructArray(vkeys, [value_rows])])

    def get_nominal_fn(it, a):
        if not a:
            err("getNominal", "سامانه می‌خواهد")
        d = fields(a[0])
        if d is not None and "NominalValue" in d:
            return d["NominalValue"]
        if d is not None and d.get("Type") in (
                "ureal", "ucomplex", "ultidyn", "umat",
                "umargin"):
            return value_to_system(
                block_nominal_value(block_from_row(d)))
        return a[0]

    def get_uncertainty_fn(it, a):
        if not a:
            err("getUncertainty", "سامانه می‌خواهد")
        d = fields(a[0])
        if d is not None and "Uncertainty" in d:
            return d["Uncertainty"]
        if d is not None and d.get("Type") in (
                "ureal", "ucomplex", "ultidyn", "umat",
                "umargin"):
            b = block_from_row(d)
            return make_struct({b["Name"]: block_to_struct(b)})
        return StructArray([], [[{}]])

    # ------------------------------------------ ucover
    def cover_weight(w, bound, order):
        """Stable weight Wt(s) with |Wt(jw)| >= bound(w) on
        the grid, of the requested order: constant for order
        0, else a shelf ((s/w0+1)/(s/w1+1))^order fitted by
        grid search over corner frequencies, scaled up to
        cover. Returns (num, den)."""
        bound = np.maximum(np.asarray(bound, float), 1e-12)
        if order <= 0:
            return np.array([float(np.max(bound))]), \
                np.array([1.0])
        lw = np.log10(np.maximum(w, 1e-12))
        best = None
        for c0 in np.linspace(lw.min(), lw.max(), 25):
            for span in (0.5, 1.0, 2.0, 4.0):
                for sgn in (1, -1):
                    w0 = 10 ** c0
                    w1 = 10 ** (c0 + sgn * span)
                    shape = np.abs((1j * w / w0 + 1)
                                   / (1j * w / w1 + 1)) ** order
                    gain = float(np.max(bound / shape))
                    excess = float(np.mean(
                        np.log10(gain * shape / bound)))
                    if best is None or excess < best[0]:
                        best = (excess, gain, w0, w1)
        _, gain, w0, w1 = best
        num = gain * np.poly([-w0] * order) \
            / (w0 ** order)
        den = np.poly([-w1] * order) / (w1 ** order)
        # num/den already carry the shelf ratio; normalise
        # so DC gain is gain
        return np.real(num), np.real(den)

    def ucover_fn(it, a):
        if len(a) < 2:
            err("ucover", "آرایهٔ مدل و مدل نامی می‌خواهد")
        parray, pnom = a[0], a[1]
        order = int(scalar(a[2])) if len(a) > 2 \
            and scalar(a[2]) is not None else 1
        typ = text(a[3]) if len(a) > 3 else "InputMult"
        typ = (typ or "InputMult").lower()
        if typ in ("in", "inputmult", "input"):
            mode = "in"
        elif typ in ("out", "outputmult", "output"):
            mode = "out"
        elif typ in ("add", "additive"):
            mode = "add"
        else:
            err("ucover", f"نوع پوشش «{typ}» شناخته نیست")
        if not is_sys(pnom):
            err("ucover", "مدل نامی سامانه باشد")
        # gather member responses on a frequency grid
        members = []
        if isinstance(parray, StructArray):
            for row in parray.data:
                for cell in row:
                    members.append(
                        StructArray(parray.fields, [[cell]]))
        elif is_sys(parray):
            ny0, nu0 = io_size("ucover", parray)
            if ny0 > 1 and nu0 == 1 and not is_frd(parray):
                A, B, C, D, ts = sys_ss("ucover", parray)
                members = [make_ss(A, B, C[i:i + 1],
                                   D[i:i + 1], ts)
                           for i in range(ny0)]
            else:
                members = [parray]
        else:
            err("ucover", "آرایهٔ مدل سامانه‌ها باشد")
        if not members:
            err("ucover", "آرایهٔ مدل تهی است")
        if is_frd(members[0]):
            w = frd_data(members[0])[0]
        else:
            w = np.logspace(-3, 3, 240)
        nom = sys_resp("ucover", pnom, w)
        ny, nu = nom.shape[0], nom.shape[1]
        if ny != 1 or nu != 1:
            err("ucover", "در این گام فقط SISO پوشش داده "
                          "می‌شود")
        bound = np.zeros(len(w))
        for m in members:
            resp = sys_resp("ucover", m, w)[0, 0]
            if mode == "add":
                errv = np.abs(resp - nom[0, 0])
            else:
                errv = np.abs(resp - nom[0, 0]) / np.maximum(
                    np.abs(nom[0, 0]), 1e-300)
            bound = np.maximum(bound, errv)
        num, den = cover_weight(w, bound, order)
        wt = make_tf(num, den, ts_of(fields(pnom)))
        hook = getattr(_mr, "_SYS_BINOP_HOOK", None)
        if hook is None:
            err("ucover", "ماشین عدم‌قطعیت در دسترس نیست")
        delta = delegate_nout(
            it, "ultidyn",
            ["Parray_" + ("InputMult" if mode == "in"
                          else "OutputMult" if mode == "out"
                          else "Additive") + "Delta",
             np.array([[1.0, 1.0]])], 1)
        delta = unpack(delta, 1)[0]
        wd = hook("*", wt, delta)
        if mode == "add":
            usys = hook("+", pnom, wd)
        elif mode == "in":
            usys = hook("*", pnom, hook("+", sc(1.0), wd))
        else:
            usys = hook("*", hook("+", sc(1.0), wd), pnom)
        info = make_struct({
            "W1": wt,
            "Type": {"in": "InputMult", "out": "OutputMult",
                     "add": "Additive"}[mode],
            "Order": sc(order),
        })
        return multi_out(it, [usys, info])

    # ------------------------------------------ balancmr
    def balancmr_fn(it, a):
        if not a or not is_sys(a[0]):
            err("balancmr", "سامانه می‌خواهد")
        sys = a[0]
        pos, nv = parse_nv("balancmr", list(a[1:]))
        hsv = delegate_nout(it, "hsvd", [sys], 1)
        hsv = np.real(arr(unpack(hsv, 1)[0])).ravel()
        max_err = None
        for k, v in nv.items():
            if k.lower() == "maxerror":
                max_err = scalar(v)
        if pos:
            order_arg = arr(pos[0])
            orders = [int(x) for x in
                      np.real(order_arg).ravel()]
        elif max_err is not None:
            orders = [len(hsv)]
            for r in range(len(hsv) + 1):
                if 2.0 * float(np.sum(hsv[r:])) <= max_err:
                    orders = [r]
                    break
        else:
            err("balancmr", "مرتبهٔ کاهش یا MaxError لازم "
                            "است؛ صورت تعاملی MATLAB در "
                            "تراز پرسش نمی‌کند")
        models, infos = [], []
        for r in orders:
            if r >= len(hsv):
                models.append(sys)
            else:
                red = delegate_nout(
                    it, "balred",
                    [sys, sc(r), "Elimination", "Truncate"],
                    1)
                models.append(unpack(red, 1)[0])
            infos.append({
                "ErrorBound": sc(2.0 * float(
                    np.sum(hsv[r:]))),
                "StabSV": col(hsv),
                "UnstabSV": np.zeros((0, 1)),
            })
        if len(models) == 1:
            return multi_out(it, [
                models[0], make_struct(infos[0])])
        rows = [dict(fields(m)) for m in models]
        keys = []
        for r_ in rows:
            for k in r_:
                if k not in keys:
                    keys.append(k)
        for r_ in rows:
            for k in keys:
                r_.setdefault(k, np.zeros((0, 0)))
        return multi_out(it, [
            StructArray(keys, [rows]),
            StructArray(list(infos[0].keys()), [infos])])

    # ------------------------------------------ dlqe
    def dlqe_fn(it, a):
        if len(a) < 5:
            err("dlqe", "dlqe(A,G,C,Q,R[,S]) می‌خواهد")
        A = mat_of("dlqe", a[0])
        C = mat_of("dlqe", a[2])
        Q = mat_of("dlqe", a[3])
        R = mat_of("dlqe", a[4])
        g_arg = arr(a[1])
        if g_arg is None or g_arg.size == 0:
            G = np.eye(A.shape[0])
        else:
            G = mat_of("dlqe", a[1])
        S = mat_of("dlqe", a[5]) if len(a) > 5 \
            else np.zeros((G.shape[1], C.shape[0]))
        P = solve_discrete_are(
            A.T, C.T, G @ Q @ G.T, R, s=G @ S)
        P = 0.5 * (P + P.T)
        CPC = C @ P @ C.T + R
        M = P @ C.T @ np.linalg.inv(CPC)
        Z = P - M @ C @ P
        Z = 0.5 * (Z + Z.T)
        Aerr = A - A @ M @ C \
            - G @ S @ np.linalg.inv(CPC) @ C
        e = np.linalg.eigvals(Aerr)
        return multi_out(it, [M, P, Z, col(e)])

    # --------------------------------- hinfstruct/TuningGoal
    def hinfstruct_fn(it, a):
        if not a or not is_sys(a[0]):
            err("hinfstruct", "حلقهٔ قابل تنظیم می‌خواهد")
        cl0 = a[0]
        d = fields(cl0)
        tunable = d is not None and "Tunable" in d
        cl = cl0
        if tunable:
            tuned = delegate_nout(it, "systune", [cl0], 1)
            cl = unpack(tuned, 1)[0]
        gamma = delegate_nout(it, "hinfnorm", [cl], 1)
        gamma = unpack(gamma, 1)[0]
        info = make_struct({
            "Gamma": gamma,
            "Stable": sc(1.0 if scalar(gamma) is not None
                         and np.isfinite(scalar(gamma))
                         else 0.0),
        })
        return multi_out(it, [cl, gamma, info])

    TUNING_GOALS = {
        "gain": ("Input", "Output", "MaxGain"),
        "steptracking": ("Input", "Output", "ResponseTime"),
        "steprejection": ("Input", "Output", "ResponseTime"),
        "overshoot": ("Input", "Output", "MaxOvershoot"),
        "poles": ("MinDecay", "MaxFrequency", "MinDamping"),
        "margins": ("Location", "MinGainMargin",
                    "MinPhaseMargin"),
        "variance": ("Input", "Output", "MaxVariance"),
        "weightedgain": ("Input", "Output", "Weight"),
        "lfgain": ("Input", "Output", "MaxGain"),
        "hfgain": ("Input", "Output", "MaxGain"),
        "conicsector": ("Input", "Output", "Sector"),
        "minloopgain": ("Location", "MinGain"),
        "maxloopgain": ("Location", "MaxGain"),
    }

    def tuning_goal_fn(it, a):
        if not a:
            return make_struct({"Type": "TuningGoal"})
        kind = text(a[0])
        if kind is None:
            err("TuningGoal", "نام هدف می‌خواهد، مانند "
                              "TuningGoal('Gain',...)")
        key = kind.lower()
        if key not in TUNING_GOALS:
            err("TuningGoal", f"هدف «{kind}» شناخته نیست")
        d = {"Type": kind}
        names = TUNING_GOALS[key]
        for i, v in enumerate(a[1:]):
            d[names[i] if i < len(names) else f"Arg{i + 1}"] \
                = v
        return make_struct(d)

    # --------------------------------- pidtuneOptions
    def pidtune_options_fn(it, a):
        d = {"PhaseMargin": sc(60.0),
             "DesignFocus": "balanced",
             "NumUnstablePoles": sc(0.0)}
        i = 0
        while i < len(a):
            s = text(a[i])
            if s is None or i + 1 >= len(a):
                err("pidtuneOptions", "جفت نام-مقدار می‌خواهد")
            key = s.lower()
            v = a[i + 1]
            if key == "phasemargin":
                pm = scalar(v)
                if pm is None or pm <= 0 or pm >= 180:
                    err("pidtuneOptions", "PhaseMargin "
                                          "اسکالر میان 0 و "
                                          "180 باشد")
                d["PhaseMargin"] = sc(pm)
            elif key == "designfocus":
                df = text(v)
                if df is None or df.lower() not in (
                        "balanced", "reference-tracking",
                        "disturbance-rejection"):
                    err("pidtuneOptions", "DesignFocus یکی "
                                          "از balanced و "
                                          "reference-tracking و "
                                          "disturbance-rejection "
                                          "باشد")
                d["DesignFocus"] = df.lower()
            elif key == "numunstablepoles":
                nv = scalar(v)
                if nv is None or nv < 0 or nv != int(nv):
                    err("pidtuneOptions", "NumUnstablePoles "
                                          "عدد صحیح نامنفی باشد")
                d["NumUnstablePoles"] = sc(nv)
            else:
                err("pidtuneOptions", f"ویژگی «{s}» شناخته "
                                      "نیست")
            i += 2
        return make_struct(d)

    # ------------------------------------------ plot family
    def plot_call(it, name, args):
        try:
            return delegate_nout(it, name, args, 1)
        except EvalError:
            return None

    def handle_of(it, v):
        v = unpack(v, 1)[0] if v is not None else None
        if v is not None and arr(v) is not None \
                and arr(v).size:
            return v
        g = plot_call(it, "gca", [])
        g = unpack(g, 1)[0] if g is not None else None
        return g if g is not None else sc(0.0)

    def split_plot_args(a):
        systems, nums, strs = [], [], []
        for v in a:
            if is_sys(v):
                systems.append(v)
            elif text(v) is not None:
                strs.append(text(v))
            elif arr(v) is not None:
                nums.append(v)
        return systems, nums, strs

    def time_plot(name, kind):
        def fn(it, a):
            systems, nums, strs = split_plot_args(a)
            if not systems:
                err(name, "سامانه می‌خواهد")
            handle = None
            for idx, sys in enumerate(systems):
                if idx:
                    plot_call(it, "hold", ["on"])
                if kind == "lsim":
                    if len(nums) < 2:
                        err(name, "lsimplot(sys,u,t) می‌خواهد")
                    out = delegate_nout(
                        it, "lsim",
                        [sys, nums[0], nums[1]], 2)
                    y, t = unpack(out, 2)
                elif kind == "initial":
                    if not nums:
                        err(name, "initialplot(sys,x0) "
                                  "می‌خواهد")
                    out = delegate_nout(
                        it, "initial",
                        [sys, nums[0]] + nums[1:2], 2)
                    y, t = unpack(out, 2)
                else:
                    out = delegate_nout(
                        it, kind, [sys] + nums[:1], 2)
                    y, t = unpack(out, 2)
                handle = plot_call(it, "plot", [t, y])
            plot_call(it, "xlabel", ["Time"])
            plot_call(it, "ylabel", ["Amplitude"])
            plot_call(it, "grid", ["on"])
            if len(systems) > 1:
                plot_call(it, "hold", ["off"])
            return handle_of(it, handle)
        return fn

    def bode_plot(it, a):
        systems, nums, strs = split_plot_args(a)
        if not systems:
            err("bodeplot", "سامانه می‌خواهد")
        handle = None
        for idx, sys in enumerate(systems):
            out = delegate_nout(it, "bode",
                                [sys] + nums[:1], 3)
            mag, ph, w = unpack(out, 3)
            magdb = 20 * np.log10(np.maximum(
                np.real(arr(mag)), 1e-300))
            plot_call(it, "subplot", [sc(2), sc(1), sc(1)])
            if idx:
                plot_call(it, "hold", ["on"])
            handle = plot_call(it, "semilogx", [w, magdb])
            plot_call(it, "ylabel", ["Magnitude (dB)"])
            plot_call(it, "grid", ["on"])
            plot_call(it, "subplot", [sc(2), sc(1), sc(2)])
            if idx:
                plot_call(it, "hold", ["on"])
            plot_call(it, "semilogx", [w, ph])
            plot_call(it, "ylabel", ["Phase (deg)"])
            plot_call(it, "xlabel", ["Frequency (rad/s)"])
            plot_call(it, "grid", ["on"])
        return handle_of(it, handle)

    def freq_plot(name, kind):
        def fn(it, a):
            systems, nums, strs = split_plot_args(a)
            if not systems:
                err(name, "سامانه می‌خواهد")
            handle = None
            for idx, sys in enumerate(systems):
                if idx:
                    plot_call(it, "hold", ["on"])
                if kind == "nyquist":
                    out = delegate_nout(
                        it, "nyquist", [sys] + nums[:1], 3)
                    re, im, w = unpack(out, 3)
                    handle = plot_call(it, "plot", [re, im])
                    plot_call(it, "xlabel", ["Real Axis"])
                    plot_call(it, "ylabel",
                              ["Imaginary Axis"])
                elif kind == "nichols":
                    out = delegate_nout(
                        it, "nichols", [sys] + nums[:1], 3)
                    magdb, ph, w = unpack(out, 3)
                    handle = plot_call(it, "plot",
                                       [ph, magdb])
                    plot_call(it, "xlabel",
                              ["Open-Loop Phase (deg)"])
                    plot_call(it, "ylabel",
                              ["Open-Loop Gain (dB)"])
                elif kind == "sigma":
                    out = delegate_nout(
                        it, "sigma", [sys] + nums[:1], 2)
                    sv, w = unpack(out, 2)
                    svdb = 20 * np.log10(np.maximum(
                        np.real(arr(sv)), 1e-300))
                    handle = plot_call(it, "semilogx",
                                       [w, svdb])
                    plot_call(it, "ylabel",
                              ["Singular Values (dB)"])
                    plot_call(it, "xlabel",
                              ["Frequency (rad/s)"])
                plot_call(it, "grid", ["on"])
            return handle_of(it, handle)
        return fn

    def margin_plot(it, a):
        systems, nums, strs = split_plot_args(a)
        if not systems:
            err("marginplot", "سامانه می‌خواهد")
        handle = bode_plot(it, a)
        for sys in systems:
            try:
                m = delegate_nout(it, "margin", [sys], 4)
                gm, pm, wcg, wcp = unpack(m, 4)
                plot_call(it, "title", [
                    f"Gm={scalar(gm):.4g} at "
                    f"{scalar(wcg):.4g} rad/s, "
                    f"Pm={scalar(pm):.4g} deg at "
                    f"{scalar(wcp):.4g} rad/s"])
            except (EvalError, TypeError):
                pass
        return handle

    def pz_plot(name):
        def fn(it, a):
            systems, nums, strs = split_plot_args(a)
            if not systems:
                err(name, "سامانه می‌خواهد")
            handle = None
            for idx, sys in enumerate(systems):
                if idx:
                    plot_call(it, "hold", ["on"])
                ny, nu = io_size(name, sys)
                poles = delegate_nout(it, "pole", [sys], 1)
                poles = arr(unpack(poles, 1)[0])
                zeros = []
                if ny == 1 and nu == 1:
                    z = delegate_nout(it, "zero", [sys], 1)
                    z = arr(unpack(z, 1)[0])
                    if z is not None and z.size:
                        zeros.append(z.ravel())
                else:
                    # per-channel zeros from the tf cells
                    d = fields(sys)
                    if d is not None and isinstance(
                            d.get("Numerator"), CellArray):
                        for i in range(ny):
                            for j in range(nu):
                                num = poly_of(
                                    name,
                                    d["Numerator"].data[i][j])
                                if len(num) > 1:
                                    zeros.append(
                                        np.roots(num))
                if poles is not None and poles.size:
                    handle = plot_call(it, "plot", [
                        col(np.real(poles.ravel())),
                        col(np.imag(poles.ravel())), "x"])
                if zeros:
                    zall = np.concatenate(zeros)
                    plot_call(it, "hold", ["on"])
                    handle = plot_call(it, "plot", [
                        col(np.real(zall)),
                        col(np.imag(zall)), "o"])
                    plot_call(it, "hold", ["off"])
                plot_call(it, "xlabel", ["Real Axis"])
                plot_call(it, "ylabel", ["Imaginary Axis"])
                plot_call(it, "grid", ["on"])
            return handle_of(it, handle)
        return fn

    def rlocus_plot(it, a):
        systems, nums, strs = split_plot_args(a)
        if not systems:
            err("rlocusplot", "سامانه می‌خواهد")
        handle = None
        for idx, sys in enumerate(systems):
            if idx:
                plot_call(it, "hold", ["on"])
            out = delegate_nout(it, "rlocus",
                                [sys] + nums[:1], 2)
            r, k = unpack(out, 2)
            ra = arr(r)
            if ra is not None and ra.size:
                handle = plot_call(it, "plot", [
                    np.real(ra), np.imag(ra)])
            plot_call(it, "xlabel", ["Real Axis"])
            plot_call(it, "ylabel", ["Imaginary Axis"])
            plot_call(it, "grid", ["on"])
        return handle_of(it, handle)

    # ------------------------------------------ patches
    HANDLERS = {
        "step": lambda it, a, r: step_impulse("step", a, r,
                                              "step"),
        "impulse": lambda it, a, r: step_impulse(
            "impulse", a, r, "impulse"),
        "lsim": lsim_handler,
        "bode": freq_handler("bode"),
        "nyquist": freq_handler("nyquist"),
        "nichols": freq_handler("nichols"),
        "sigma": freq_handler("sigma"),
        "freqresp": freqresp_handler,
        "evalfr": evalfr_handler,
        "stepinfo": stepinfo_handler,
        "lsiminfo": lsiminfo_handler,
        "ctrb": ctrb_obsv_handler("ctrb"),
        "obsv": ctrb_obsv_handler("obsv"),
        "dlqr": dlqr_handler,
        "zero": zero_handler,
        "norm": norm_handler,
        "hinfnorm": hinfnorm_handler,
        "feedback": feedback_handler,
        "tf": tf_handler,
        "zpk": zpk_handler,
        "pidtune": pidtune_handler,
        "get": get_handler,
        "cat": cat_handler,
    }

    def install_patches():
        if getattr(_mr, "_compat1165_installed", False):
            return
        _mr._compat1165_installed = True
        orig_call_named = _mr.Interpreter.call_named
        _ORIG["call_named"] = orig_call_named

        def call_named(self, name, args, requested):
            handler = HANDLERS.get(name)
            if handler is not None \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                result = handler(self, list(args), requested)
                if result is not None:
                    return result
            return orig_call_named(self, name, args,
                                   requested)

        _mr.Interpreter.call_named = call_named

        orig_concat = _mr.Interpreter._struct_concat

        def struct_concat(raw):
            try:
                rows = [[c for c in row] for row in raw]
                flat = [c for row in rows for c in row]
                if flat and all(
                        is_sys(c) or (arr(c) is not None
                                      and text(c) is None)
                        for c in flat) and any(
                        is_sys(c) for c in flat):
                    if any(has_tree(c) for c in flat):
                        return concat_via_builtins(rows)
                    row_sys = []
                    for row in rows:
                        parts = [operand_ss("horzcat", c)
                                 for c in row]
                        ts = max(p[4] for p in parts)
                        if len(parts) == 1:
                            row_sys.append(parts[0])
                        else:
                            row_sys.append(
                                ss_hcat([p[:4]
                                         for p in parts])
                                + (ts,))
                    if len(row_sys) == 1:
                        A, B, C, D, ts = row_sys[0]
                    else:
                        ts = max(p[4] for p in row_sys)
                        A, B, C, D = ss_vcat(
                            [p[:4] for p in row_sys])
                    din = []
                    for row in rows:
                        for c in row:
                            if is_sys(c):
                                d_in, _ = io_delays(
                                    "horzcat", c)
                                din.extend(d_in.tolist())
                            else:
                                a = arr(c)
                                din.extend(
                                    [0.0] * a.shape[1])
                    extra = {}
                    if any(v > 0 for v in din) \
                            and len(din) == B.shape[1]:
                        extra["InputDelay"] = np.array(
                            [din], dtype=float)
                    return make_ss(A, B, C, D, ts, extra)
            except EvalError:
                raise
            except Exception:
                pass
            return orig_concat(raw)

        def concat_via_builtins(rows):
            class _FakeIt:
                _nout_stack = [1]
                output = []
            fake = _FakeIt()
            row_vals = []
            for row in rows:
                v = row[0]
                for c in row[1:]:
                    v = _mr.BUILTINS["horzcat"][0](fake, [v, c])
                row_vals.append(v)
            v = row_vals[0]
            for r_ in row_vals[1:]:
                v = _mr.BUILTINS["vertcat"][0](fake, [v, r_])
            return v

        _mr.Interpreter._struct_concat = staticmethod(
            struct_concat)

        orig_field = _mr.Interpreter._field_value

        def field_value(self, base, field, node=None):
            d = fields(base)
            if d is not None and field not in d \
                    and is_sys(base):
                v, ok = lti_default("get", base, field)
                if ok:
                    return v
            return orig_field(self, base, field)

        _mr.Interpreter._field_value = field_value

    install_patches()

    _examples = {
        "iopzmap": "iopzmap(tf(1,[1 1]));",
        "pzplot": "pzplot(tf(1,[1 1]));",
        "rlocusplot": "rlocusplot(tf(1,[1 1 0]));",
        "stepplot": "stepplot(tf(1,[1 1]));",
        "impulseplot": "impulseplot(tf(1,[1 1]));",
        "initialplot": "initialplot(ss(-1,1,1,0),1);",
        "lsimplot": "lsimplot(tf(1,[1 1]),[1;1;1],[0;1;2]);",
        "bodeplot": "bodeplot(tf(1,[1 1]));",
        "nyquistplot": "nyquistplot(tf(1,[1 1]));",
        "nicholsplot": "nicholsplot(tf(1,[1 1]));",
        "sigmaplot": "sigmaplot(tf(1,[1 1]));",
        "marginplot": "marginplot(tf(1,[1 1 0]));",
        "pidtuneOptions": "o=pidtuneOptions('PhaseMargin',60);",
        "TuningGoal": "g=TuningGoal('Gain','u','y',2);",
        "hinfstruct": "[cl,g]=hinfstruct(tf(1,[1 1]));",
        "usample": "[s,v]=usample(tf(1,[1 1]),3);",
        "usubs": "u=usubs(tf(1,[1 1]));",
        "ucover": "[u,i]=ucover(tf(1,[1 1]),tf(1,[1 1]),1,'InputMult');",
        "getNominal": "n=getNominal(tf(1,[1 1]));",
        "getUncertainty": "u=getUncertainty(tf(1,[1 1]));",
        "balancmr": "[r,i]=balancmr(ss([-1 0;0 -5],[1;1],[1 1],0),1);",
        "dlqe": "[m,p]=dlqe(0.9,1,1,0.1,0.2);",
    }

    def entry(fn, help_text, arity=(-1, 1)):
        return (fn, help_text, arity, CAT)

    entries = {
        "iopzmap": entry(
            pz_plot("iopzmap"),
            "iopzmap(sys) قطب و صفر هر کانال ورودی/خروجی را "
            "رسم می‌کند (رندر متنی تراز)."),
        "pzplot": entry(
            pz_plot("pzplot"),
            "pzplot(sys) نمودار قطب-صفر را رسم می‌کند "
            "(رندر متنی تراز)."),
        "rlocusplot": entry(
            rlocus_plot,
            "rlocusplot(sys) مکان ریشه‌ها را رسم می‌کند "
            "(رندر متنی تراز)."),
        "stepplot": entry(
            time_plot("stepplot", "step"),
            "stepplot(sys[,t]) پاسخ پله را رسم می‌کند "
            "(رندر متنی تراز)."),
        "impulseplot": entry(
            time_plot("impulseplot", "impulse"),
            "impulseplot(sys[,t]) پاسخ ضربه را رسم می‌کند "
            "(رندر متنی تراز)."),
        "initialplot": entry(
            time_plot("initialplot", "initial"),
            "initialplot(sys,x0) پاسخ حالت اولیه را رسم "
            "می‌کند (رندر متنی تراز)."),
        "lsimplot": entry(
            time_plot("lsimplot", "lsim"),
            "lsimplot(sys,u,t) پاسخ ورودی دلخواه را رسم "
            "می‌کند (رندر متنی تراز)."),
        "bodeplot": entry(
            bode_plot,
            "bodeplot(sys[,w]) اندازه و فاز بود را در دو "
            "زیرنمودار رسم می‌کند (رندر متنی تراز)."),
        "nyquistplot": entry(
            freq_plot("nyquistplot", "nyquist"),
            "nyquistplot(sys) نمودار نایکویست را رسم "
            "می‌کند (رندر متنی تراز)."),
        "nicholsplot": entry(
            freq_plot("nicholsplot", "nichols"),
            "nicholsplot(sys) نمودار نیکولز را رسم می‌کند "
            "(رندر متنی تراز)."),
        "sigmaplot": entry(
            freq_plot("sigmaplot", "sigma"),
            "sigmaplot(sys) مقدارهای تکین را رسم می‌کند "
            "(رندر متنی تراز)."),
        "marginplot": entry(
            margin_plot,
            "marginplot(sys) بود را با حاشیه‌های بهره و فاز "
            "رسم می‌کند (رندر متنی تراز)."),
        "pidtuneOptions": entry(
            pidtune_options_fn,
            "opt = pidtuneOptions('PhaseMargin',60,"
            "'DesignFocus','balanced','NumUnstablePoles',0) "
            "گزینه‌های pidtune است."),
        "TuningGoal": entry(
            tuning_goal_fn,
            "TuningGoal('Gain',input,output,maxgain) و "
            "هدف‌های هم‌خانواده برای systune؛ در تراز "
            "ساختار هدف برمی‌گرداند."),
        "hinfstruct": entry(
            hinfstruct_fn,
            "[CL,gamma,info] = hinfstruct(CL0) تنظیم "
            "ساخت‌یافته؛ در تراز بر systune تکیه دارد و "
            "gamma نرم H-infinity حلقهٔ تنظیم‌شده است.",
            arity=(-1, 3)),
        "usample": entry(
            usample_fn,
            "[samples,values] = usample(sys,N) نمونه‌های "
            "تصادفی سامانهٔ نامطمئن در بازهٔ بلوک‌ها است.",
            arity=(-1, 2)),
        "usubs": entry(
            usubs_fn,
            "usubs(sys,'a',value,...) جایگذاری مقدار بلوک "
            "نامطمئن است؛ بلوک‌های باقی‌مانده نامطمئن "
            "می‌مانند."),
        "ucover": entry(
            ucover_fn,
            "[Usys,Info] = ucover(Parray,Pnom,orderWt,type) "
            "پوشش عدم‌قطعیت ضربی یا جمعی آرایهٔ مدل حول "
            "مدل نامی است (SISO).",
            arity=(-1, 2)),
        "getNominal": entry(
            get_nominal_fn,
            "getNominal(sys) مدل نامی سامانهٔ نامطمئن است."),
        "getUncertainty": entry(
            get_uncertainty_fn,
            "getUncertainty(sys) ساختار بلوک‌های نامطمئن "
            "است."),
        "balancmr": entry(
            balancmr_fn,
            "[rsys,redinfo] = balancmr(sys,order) برش "
            "متوازن با کران خطای 2*sum مقدارهای تکین "
            "حذف‌شده است.",
            arity=(-1, 2)),
        "dlqe": entry(
            dlqe_fn,
            "[M,P,Z,E] = dlqe(A,G,C,Q,R[,S]) برآوردگر "
            "کالمن گسسته است؛ G تهی یعنی همانی.",
            arity=(-1, 4)),
    }
    for _name, _ex in _examples.items():
        _fn, _help, _arity, _cat = entries[_name]
        entries[_name] = (_fn, _help + "\nمثال: " + _ex, _arity, _cat)
    return entries
