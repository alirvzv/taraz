"""Phase 179: stepinfo, lsim, impulse for SISO linear systems.

A system is the struct tf() builds (Numerator/Denominator fields,
phase 180) or, for lsim/impulse, a (num, den) pair. Simulation
is exact zero-order-hold discretisation via the matrix
exponential of the augmented [A B; 0 0] block -- no ODE solver
step-size error, whatever the sample spacing.
"""


def register(H):
    expm = H["lazy_attr"]("scipy.linalg", "expm")
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]

    def poly(name, v):
        arr = H["as_array"](v)
        if isinstance(arr, str) or arr.ndim != 2 \
                or min(arr.shape) != 1 or arr.size == 0:
            raise EvalError(f"{name}: بردار ضرایب چندجمله‌ای است")
        if np.iscomplexobj(arr) or not np.all(np.isfinite(arr)):
            raise EvalError(f"{name}: ضرایب حقیقی و متناهی‌اند")
        p = arr.ravel().astype(float)
        nz = np.nonzero(p)[0]
        return p[nz[0]:] if len(nz) else np.array([0.0])

    def parse_sys(name, a):
        """(num, den, rest) from a tf struct or (num, den)."""
        if a and isinstance(a[0], StructArray):
            s = a[0]
            if s.size != 1 or "Numerator" not in s.fields \
                    or "Denominator" not in s.fields:
                raise EvalError(
                    f"{name}: سامانه ساختار tf است: "
                    "sys = tf(num, den)")
            d = s.data[0][0]
            return (poly(name, d["Numerator"]),
                    poly(name, d["Denominator"]), a[1:])
        if len(a) >= 2:
            return poly(name, a[0]), poly(name, a[1]), a[2:]
        raise EvalError(
            f"{name}: سامانه می‌خواهد: {name}(tf(num, den)) "
            f"یا {name}(num, den)")

    def check_proper(name, num, den):
        if len(num) > len(den):
            raise EvalError(
                f"{name}: سامانه ناسره است (درجهٔ صورت از مخرج "
                "بیشتر) و پاسخ متناهی ندارد")
        if np.all(den == 0):
            raise EvalError(f"{name}: مخرج صفر است")

    def state_space(num, den):
        """Controllable canonical form; returns A, B, C, D."""
        n = len(den) - 1
        if n == 0:
            return (np.zeros((0, 0)), np.zeros((0, 1)),
                    np.zeros((1, 0)),
                    np.array([[num[0] / den[0]]]))
        a = den / den[0]
        b = np.zeros(n + 1)
        b[n + 1 - len(num):] = num / den[0]
        D = b[0]
        A = np.zeros((n, n))
        A[0, :] = -a[1:]
        if n > 1:
            A[1:, :-1] = np.eye(n - 1)
        B = np.zeros((n, 1))
        B[0, 0] = 1.0
        C = (b[1:] - D * a[1:]).reshape(1, -1)
        return A, B, C, np.array([[D]])

    def simulate(num, den, u, t, x0=None, foh=False):
        # foh: MATLAB lsim interpolates u linearly between samples
        # (first-order hold), exact via the augmented [A B 0; 0 0 1;
        # 0 0 0] exponential. ZOH understated a ramp response by
        # 8.7% at t=1 (wave-2 external campaign).
        A, B, C, D = state_space(num, den)
        n = A.shape[0]
        x = np.zeros(n) if x0 is None else x0.astype(float).copy()
        y = np.empty(len(t))
        cache = {}
        for k in range(len(t)):
            y[k] = float(C @ x + D[0, 0] * u[k]) if n \
                else D[0, 0] * u[k]
            if k + 1 < len(t) and n:
                dt = float(t[k + 1] - t[k])
                if dt not in cache:
                    if foh:
                        aug = np.zeros((n + 2, n + 2))
                        aug[:n, :n] = A * dt
                        aug[:n, n:n + 1] = B * dt
                        aug[n, n + 1] = dt
                        cache[dt] = expm(aug)
                    else:
                        aug = np.zeros((n + 1, n + 1))
                        aug[:n, :n] = A * dt
                        aug[:n, n:] = B * dt
                        cache[dt] = expm(aug)
                disc = cache[dt]
                if foh:
                    slope = (u[k + 1] - u[k]) / dt
                    x = disc[:n, :n] @ x + disc[:n, n] * u[k] \
                        + disc[:n, n + 1] * slope
                else:
                    x = disc[:n, :n] @ x + disc[:n, n] * u[k]
        return y

    def default_time(num, den):
        poles = np.roots(den) if len(den) > 1 else np.array([])
        decay = [abs(p.real) for p in poles if p.real < -1e-12]
        t_end = 10.0 / min(decay) if decay else 10.0
        t_end = min(max(t_end, 1.0), 1e4)
        return np.linspace(0, t_end, 2001)

    def time_vector(name, v):
        arr = H["as_array"](v)
        if isinstance(arr, str) or arr.ndim != 2 \
                or min(arr.shape) != 1 or arr.size < 2:
            raise EvalError(f"{name}: بردار زمان دست‌کم 2 نمونه است")
        t = arr.ravel().astype(float)
        if not np.all(np.isfinite(t)) or np.any(np.diff(t) <= 0):
            raise EvalError(
                f"{name}: زمان باید صعودی و متناهی باشد")
        return t

    def step_response(num, den, t):
        # absolute time: step(sys, [0.2 0.5 ...]) answers at those
        # times, input applied from 0 (wave-2 campaign)
        if t[0] > 0:
            tt = np.concatenate([[0.0], t])
            return simulate(num, den, np.ones(len(tt)), tt)[1:]
        return simulate(num, den, np.ones(len(t)), t)

    def info_from(name, y, t, final):
        y0 = y[0]
        span = final - y0
        fields = ["RiseTime", "SettlingTime", "Overshoot",
                  "Undershoot", "Peak", "PeakTime", "SteadyState"]
        nan = np.array([[np.nan]])
        if span == 0:
            vals = [nan, nan, np.array([[0.0]]),
                    np.array([[0.0]]),
                    np.array([[float(np.max(y))]]),
                    np.array([[float(t[np.argmax(y)])]]),
                    np.array([[float(final)]])]
            return StructArray(fields, [[dict(zip(fields, vals))]])

        def cross_time(level):
            target = y0 + level * span
            if span > 0:
                idx = np.nonzero(y >= target)[0]
            else:
                idx = np.nonzero(y <= target)[0]
            if not len(idx) or idx[0] == 0:
                return float(t[idx[0]]) if len(idx) else np.nan
            i = idx[0]
            frac = (target - y[i - 1]) / (y[i] - y[i - 1]) \
                if y[i] != y[i - 1] else 0.0
            return float(t[i - 1] + frac * (t[i] - t[i - 1]))

        rise = cross_time(0.9) - cross_time(0.1)
        band = 0.02 * abs(span)
        outside = np.nonzero(np.abs(y - final) > band)[0]
        settling = float(t[outside[-1]]) if len(outside) \
            else float(t[0])
        if span > 0:
            peak_i = int(np.argmax(y))
            overshoot = max(0.0, (y[peak_i] - final)
                            / abs(span) * 100)
            undershoot = max(0.0, (y0 - np.min(y))
                             / abs(span) * 100)
        else:
            peak_i = int(np.argmin(y))
            overshoot = max(0.0, (final - y[peak_i])
                            / abs(span) * 100)
            undershoot = max(0.0, (np.max(y) - y0)
                             / abs(span) * 100)
        vals = [np.array([[rise]]), np.array([[settling]]),
                np.array([[overshoot]]), np.array([[undershoot]]),
                np.array([[float(y[peak_i])]]),
                np.array([[float(t[peak_i])]]),
                np.array([[float(final)]])]
        return StructArray(fields, [[dict(zip(fields, vals))]])

    def stepinfo(it, a):
        if a and isinstance(a[0], StructArray):
            num, den, rest = parse_sys("stepinfo", a)
            check_proper("stepinfo", num, den)
            t = time_vector("stepinfo", rest[0]) if rest \
                else default_time(num, den)
            if len(rest) > 1:
                raise EvalError(
                    "stepinfo(sys) یا stepinfo(sys, t)")
            y = step_response(num, den, t)
            poles = np.roots(den) if len(den) > 1 else np.array([])
            if np.all(poles.real < 0) and den[-1] != 0:
                final = float(np.polyval(num, 0)
                              / np.polyval(den, 0))
            else:
                final = float(y[-1])
            return info_from("stepinfo", y, t, final)
        if len(a) == 2:
            y_arr = H["as_array"](a[0])
            if isinstance(y_arr, str) or y_arr.ndim != 2 \
                    or min(y_arr.shape) != 1:
                raise EvalError(
                    "stepinfo: یا سامانه یا (y, t) می‌خواهد")
            y = y_arr.ravel().astype(float)
            t = time_vector("stepinfo", a[1])
            if len(y) != len(t):
                raise EvalError(
                    "stepinfo: y و t هم‌طول‌اند "
                    f"({len(y)} در برابر {len(t)})")
            return info_from("stepinfo", y, t, float(y[-1]))
        raise EvalError(
            "stepinfo(sys) یا stepinfo(y, t)")

    def simulate_general(A, B, C, D, U, t, x0, method):
        """Exact ZOH/FOH discretisation, MIMO, state trajectory.

        U is (len(t), inputs); returns (y, x) with y (len(t),
        outputs) and x (len(t), states).  FOH augments one ramp
        state per input: [A B 0; 0 0 I; 0 0 0]."""
        n = A.shape[0]
        m = B.shape[1]
        x = x0.astype(float).copy()
        y = np.empty((len(t), C.shape[0]))
        xs = np.empty((len(t), n))
        cache = {}
        for k in range(len(t)):
            xs[k] = x
            y[k] = C @ x + D @ U[k]
            if k + 1 < len(t) and n:
                dt = float(t[k + 1] - t[k])
                if dt not in cache:
                    if method == "foh":
                        aug = np.zeros((n + 2 * m, n + 2 * m))
                        aug[:n, :n] = A * dt
                        aug[:n, n:n + m] = B * dt
                        aug[n:n + m, n + m:] = np.eye(m) * dt
                    else:
                        aug = np.zeros((n + m, n + m))
                        aug[:n, :n] = A * dt
                        aug[:n, n:] = B * dt
                    cache[dt] = expm(aug)
                disc = cache[dt]
                x = disc[:n, :n] @ x + disc[:n, n:n + m] @ U[k]
                if method == "foh":
                    slope = (U[k + 1] - U[k]) / dt
                    x = x + disc[:n, n + m:] @ slope
        return y, xs

    def mat_arg(name, v, what):
        arr = H["as_array"](v)
        if isinstance(arr, str) or arr.ndim != 2 \
                or arr.size == 0:
            raise EvalError(f"{name}: {what} ماتریس عددی است")
        if np.iscomplexobj(arr) or not np.all(np.isfinite(arr)):
            raise EvalError(
                f"{name}: {what} حقیقی و متناهی است")
        return arr.astype(float)

    def lsim(it, a):
        # lsim(sys, u, t [, x0 [, method]]) documented MathWorks
        # form (step 112); lsim(num, den, u, t, ...) also kept.
        # x0 is the state at t(1); default zero at t(1) -- the
        # input history starts at t(1), unlike step/impulse
        # whose event is at 0.  x0 and the state trajectory x
        # exist only for ss models; [] is the documented
        # placeholder when only method is given.
        is_ss = bool(a) and isinstance(a[0], StructArray) \
            and "A" in a[0].fields and "B" in a[0].fields \
            and "C" in a[0].fields and "D" in a[0].fields
        if is_ss:
            s = a[0]
            if s.size != 1:
                raise EvalError("lsim: سامانه ss تکی است")
            d = s.data[0][0]
            A = mat_arg("lsim", d["A"], "A")
            B = mat_arg("lsim", d["B"], "B")
            C = mat_arg("lsim", d["C"], "C")
            D = mat_arg("lsim", d["D"], "D")
            if A.shape[0] != A.shape[1] \
                    or B.shape[0] != A.shape[0] \
                    or C.shape[1] != A.shape[0] \
                    or D.shape != (C.shape[0], B.shape[1]):
                raise EvalError(
                    "lsim: ابعاد A و B و C و D سازگار نیستند")
            rest = a[1:]
        elif a and isinstance(a[0], StructArray):
            num, den, rest = parse_sys("lsim", a)
            check_proper("lsim", num, den)
            A, B, C, D = state_space(num, den)
        elif len(a) >= 4:
            num, den, rest = parse_sys("lsim", a)
            check_proper("lsim", num, den)
            A, B, C, D = state_space(num, den)
        else:
            raise EvalError(
                "lsim(sys, u, t) یا lsim(num, den, u, t)")
        if len(rest) not in (2, 3, 4):
            raise EvalError(
                "lsim(sys, u, t) یا lsim(sys, u, t, x0) یا "
                "lsim(sys, u, t, x0, method)")
        t = time_vector("lsim", rest[1])
        U = mat_arg("lsim", rest[0], "u")
        if B.shape[1] == 1 and min(U.shape) == 1 \
                and U.size == len(t):
            U = U.reshape(-1, 1)
        if U.shape != (len(t), B.shape[1]):
            raise EvalError(
                f"lsim: u باید {len(t)} سطر و {B.shape[1]} "
                f"ستون داشته باشد (دارد {U.shape[0]}x"
                f"{U.shape[1]})")
        n = A.shape[0]
        x0 = np.zeros(n)
        if len(rest) >= 3:
            x0_arr = H["as_array"](rest[2])
            empty = isinstance(x0_arr, np.ndarray) \
                and x0_arr.size == 0
            if not empty:
                if not is_ss:
                    raise EvalError(
                        "lsim: x0 فقط برای مدل فضای حالت ss "
                        "است؛ برای tf جای آن [] بگذار")
                xv = mat_arg("lsim", rest[2], "x0")
                if xv.size != n or min(xv.shape) != 1:
                    raise EvalError(
                        f"lsim: x0 بردار {n} عضوی است")
                x0 = xv.ravel()
        method = "foh"
        if len(rest) == 4:
            if not isinstance(rest[3], str) \
                    or rest[3].lower() not in ("zoh", "foh"):
                raise EvalError(
                    "lsim: method یا 'zoh' است یا 'foh'")
            method = rest[3].lower()
        requested = it._nout_stack[-1] if getattr(
            it, "_nout_stack", None) else 1
        if requested >= 3 and not is_ss:
            raise EvalError(
                "lsim: خروجی سوم x (مسیر حالت) فقط برای مدل "
                "فضای حالت ss است")
        y, xs = simulate_general(A, B, C, D, U, t, x0, method)
        return H["multi_out"](
            it, [y, t.reshape(-1, 1), xs])

    def impulse(it, a):
        num, den, rest = parse_sys("impulse", a)
        check_proper("impulse", num, den)
        if len(num) == len(den):
            raise EvalError(
                "impulse: سامانه دوسره (درجهٔ صورت = مخرج) "
                "پاسخ ضربه‌اش دلتای دیراک دارد و نمونه‌برداری "
                "نمی‌شود؛ صورت را اکیداً سره کن")
        if len(rest) > 1:
            raise EvalError("impulse(sys) یا impulse(sys, t)")
        t = time_vector("impulse", rest[0]) if rest \
            else default_time(num, den)
        _A, B, _C, _D = state_space(num, den)
        if t[0] > 0:
            tt = np.concatenate([[0.0], t])
            y = simulate(num, den, np.zeros(len(tt)), tt,
                         x0=B.ravel())[1:]
        else:
            y = simulate(num, den, np.zeros(len(t)), t,
                         x0=B.ravel())
        return H["multi_out"](
            it, [y.reshape(-1, 1), t.reshape(-1, 1)])

    cat = "سامانهٔ خطی و کنترل"
    return {
        "stepinfo": (stepinfo,
                     "s = stepinfo(sys)  یا  stepinfo(y, t)\n"
                     "مشخصه‌های پاسخ پله: RiseTime (10 تا 90 درصد)، SettlingTime (باند 2 درصد)، Overshoot و Undershoot (درصد)، Peak و PeakTime و SteadyState. برای سامانه، مقدار نهایی بهرهٔ DC است.\n"
                     "مثال: s = stepinfo(tf(1, [1 1]))",
                     (-1, 1), cat),
        "lsim": (lsim,
                 "[y, t, x] = lsim(sys, u, t, x0, method)  یا  lsim(num, den, u, t)\n"
                 "پاسخ سامانهٔ خطی به ورودی دلخواه u در زمان‌های t، با گسسته‌سازی دقیق نمایی ماتریسی. x0 حالت در t(1) است و پیش‌فرض صفر در t(1) است؛ method یا 'foh' (درون‌یابی خطی ورودی، پیش‌فرض متلب) یا 'zoh' (نگهدارندهٔ مرتبهٔ صفر) است و برای دادن method بی x0 جای x0 براکت تهی [] می‌آید. x0 و خروجی سوم x (مسیر حالت) فقط برای مدل فضای حالت ss هستند؛ مدل ss چندورودی‌چندخروجی هم پذیرفته است و u به ازای هر ورودی یک ستون دارد.\n"
                 "مثال: [y, t, x] = lsim(ss(-1, 1, 1, 0), ones(5, 1), (0:4)', 1)",
                 (-1, 3), cat),
        "impulse": (impulse,
                    "[y, t] = impulse(sys)  یا  impulse(sys, t)\n"
                    "پاسخ ضربهٔ سامانهٔ اکیداً سره: شرط آغازین معادل ضربه و ورودی صفر، با همان گسسته‌سازی دقیق lsim.\n"
                    "مثال: [y, t] = impulse(tf(1, [1 1]), 0:0.5:2)",
                    (-1, 2), cat),
    }
