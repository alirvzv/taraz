"""Plan-2 step 246 (coordinator integration): control-system
defect classes from the step-246 differential fuzz
(fuzz_246.py, 9,102 cases vs SciPy + documented MathWorks
contract; 2,925 mismatches after ext_fuzz246.py) that are
reachable by overriding existing names (only ext_compat*
may override).  Closed here, each delegating to the
captured original for non-system inputs so matrix/signal
meanings are untouched:

- D7 norm(sys,inf) = H-infinity peak gain, norm(sys,2) =
  H2 norm (strictly proper, stable; discrete via gramian),
  bandwidth(sys) = -3 dB bandwidth (continuous/discrete),
  gram(sys,'c'/'o') controllability/observability gramian.
- D10 gensig square starts at 0 (sign of sine, zero at
  period starts) and pulse is 1 on the first sample of
  each period (mod(t,per) < Ts), per documented waveforms.
- D2 margin: no gain/phase crossover gives Wcg/Wcp = NaN
  (documented), not Inf; Gm/Pm stay Inf.
- D11 getPeakGain: biproper system whose peak is the
  high-frequency gain reports fpeak = Inf.
- D5 c2d 'prewarp' (bilinear with prewarp frequency) and
  'matched' (matched pole-zero) methods.
- D1 (partial) damp(sys) for discrete systems uses
  s = log(p)/Ts; sysbandwidth discrete uses z = exp(jwTs).
Remaining catalogue (D1 bode/nyquist/margin/step/lsim
discrete, D3 operators, D4 stepinfo forms, D6/D8/D9/D12/
D13) stays in ext_fuzz246.py for later steps.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    multi_out = H["multi_out"]
    text_of = H["text_of"]
    solve_lyap = H["lazy_attr"](
        "scipy.linalg", "solve_continuous_lyapunov")
    solve_dlyap = H["lazy_attr"](
        "scipy.linalg", "solve_discrete_lyapunov")
    CAT = "سامانهٔ خطی و کنترل"
    import mr as _mr
    ORIG = dict(_mr.BUILTINS)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def is_sys(v):
        return isinstance(v, StructArray) and v.size == 1 \
            and "Numerator" in v.fields \
            and "Denominator" in v.fields

    def fields(v):
        return v.data[0][0]

    def arr(v):
        return np.asarray(H["as_array"](v), dtype=float)

    def scalar(v):
        a = arr(v)
        return float(a.ravel()[0]) if a.size == 1 else None

    def num_den_ts(d):
        num = arr(d["Numerator"]).ravel()
        den = arr(d["Denominator"]).ravel()
        ts = scalar(d["Ts"]) if "Ts" in d else 0.0
        return num, den, (ts or 0.0)

    def ss_of(name, d):
        if all(k in d for k in ("A", "B", "C", "D")):
            return (arr(d["A"]), arr(d["B"]), arr(d["C"]),
                    arr(d["D"]))
        num, den, _ = num_den_ts(d)
        nz = np.nonzero(num)[0]
        num = num[nz[0]:] if len(nz) else np.array([0.0])
        n = len(den) - 1
        if n == 0:
            return (np.zeros((0, 0)), np.zeros((0, 1)),
                    np.zeros((1, 0)),
                    np.array([[num[-1] / den[0]]]))
        a = den / den[0]
        b = np.zeros(n + 1)
        b[n + 1 - len(num):] = num / den[0]
        A = np.zeros((n, n))
        A[0, :] = -a[1:]
        if n > 1:
            A[1:, :-1] = np.eye(n - 1)
        B = np.zeros((n, 1))
        B[0, 0] = 1.0
        C = b[1:].reshape(1, -1) - b[0] * a[1:].reshape(1, -1)
        return A, B, C, np.array([[b[0]]])

    def resp(num, den, w, ts):
        s = np.exp(1j * w * ts) if ts > 0 else 1j * w
        return np.polyval(num, s) / np.polyval(den, s)

    def peak(num, den, ts):
        hi = np.pi / ts if ts > 0 else 1e6
        w = np.linspace(0, hi, 40001) if ts > 0 \
            else np.logspace(-6, 6, 60001)
        mag = np.abs(resp(num, den, w, ts))
        k = int(np.argmax(mag))
        if ts == 0 and len(num) == len(den):
            hf = abs(num[0] / den[0])
            if hf >= mag[k] * (1 - 1e-9):
                return hf, np.inf
        if k == 0:
            return float(mag[0]), 0.0
        a, b = w[k - 1], w[min(k + 1, len(w) - 1)]
        for _ in range(100):
            m1 = a + 0.382 * (b - a)
            m2 = a + 0.618 * (b - a)
            if abs(resp(num, den, np.array([m1]), ts)[0]) \
                    < abs(resp(num, den, np.array([m2]), ts)[0]):
                a = m1
            else:
                b = m2
        f = 0.5 * (a + b)
        return float(abs(resp(num, den, np.array([f]), ts)[0])), \
            float(f)

    def bandwidth_val(num, den, ts):
        dc = abs(resp(num, den, np.array([0.0]), ts)[0])
        if not np.isfinite(dc) or dc == 0:
            return np.nan
        target = dc / math.sqrt(2)
        hi = np.pi / ts if ts > 0 else 1e6
        w = np.linspace(1e-9, hi, 20001) if ts > 0 \
            else np.logspace(-6, 6, 40001)
        mag = np.abs(resp(num, den, w, ts))
        below = np.nonzero(mag < target)[0]
        if len(below) == 0:
            return np.inf
        if below[0] == 0:
            return np.nan
        k = below[0]
        a, b = w[k - 1], w[k]
        for _ in range(80):
            m = math.sqrt(a * b) if ts == 0 else 0.5 * (a + b)
            if abs(resp(num, den, np.array([m]), ts)[0]) > target:
                a = m
            else:
                b = m
        return math.sqrt(a * b) if ts == 0 else 0.5 * (a + b)

    def gram_val(name, d, kind):
        A, B, C, D = ss_of(name, d)
        _, _, ts = num_den_ts(d)
        if A.shape[0] == 0:
            return np.zeros((0, 0))
        if kind == "c":
            return solve_dlyap(A, B @ B.T) if ts > 0 \
                else solve_lyap(A, -B @ B.T)
        return solve_dlyap(A.T, C.T @ C) if ts > 0 \
            else solve_lyap(A.T, -C.T @ C)

    def norm_(it, a):
        if a and is_sys(a[0]):
            d = fields(a[0])
            num, den, ts = num_den_ts(d)
            p = np.roots(den) if len(den) > 1 else np.array([])
            stable = np.all(np.abs(p) < 1) if ts > 0 \
                else np.all(p.real < 0)
            if not stable:
                return np.array([[np.inf]])
            kind = scalar(a[1]) if len(a) > 1 else 2.0
            if kind is not None and math.isinf(kind):
                return np.array([[peak(num, den, ts)[0]]])
            if kind == 2.0:
                if len(num) >= len(den) and ts == 0:
                    return np.array([[np.inf]])
                A, B, C, D = ss_of("norm", d)
                Wc = gram_val("norm", d, "c")
                val = float((C @ Wc @ C.T).ravel()[0]) \
                    + (float((D @ D.T).ravel()[0])
                       if ts > 0 else 0.0)
                return np.array([[math.sqrt(max(0.0, val))]])
            err("norm", "برای سامانه فقط norm(sys,inf) و "
                        "norm(sys,2) هست")
        return ORIG["norm"](it, a)

    def bandwidth_(it, a):
        if a and is_sys(a[0]):
            num, den, ts = num_den_ts(fields(a[0]))
            return np.array([[bandwidth_val(num, den, ts)]])
        return ORIG["bandwidth"](it, a)

    def sysbandwidth_(it, a):
        if a and is_sys(a[0]):
            num, den, ts = num_den_ts(fields(a[0]))
            return np.array([[bandwidth_val(num, den, ts)]])
        return ORIG["sysbandwidth"](it, a)

    def gram_(it, a):
        if a and is_sys(a[0]):
            kind = text_of(a[1]) if len(a) > 1 else None
            if kind not in ("c", "o"):
                err("gram", "gram(sys,'c') یا gram(sys,'o') "
                            "می‌خواهد")
            return gram_val("gram", fields(a[0]), kind)
        return ORIG["gram"](it, a)

    def gensig_(it, a):
        kind = text_of(a[0]) if a else None
        if kind in ("square", "pulse") and len(a) >= 3:
            per, dur = scalar(a[1]), scalar(a[2])
            ts = scalar(a[3]) if len(a) > 3 else None
            if per and dur is not None and ts:
                t = np.arange(0, dur + 1e-9, ts)
                if kind == "square":
                    u = np.sign(np.round(
                        np.sin(2 * np.pi * t / per), 9))
                else:
                    u = np.where(np.mod(t, per) < ts, 1.0, 0.0)
                return multi_out(it, [u.reshape(-1, 1),
                                  t.reshape(-1, 1)])
        return ORIG["gensig"](it, a)

    def margin_(it, a):
        out = ORIG["margin"](it, a)
        vals = tuple(out) if isinstance(out, tuple) else None
        if vals is not None and len(vals) == 4:
            gm, pm, wcg, wcp = [float(np.asarray(v).ravel()[0])
                                for v in vals]
            if math.isinf(gm) and math.isinf(wcg):
                wcg = np.nan
            if math.isinf(pm) and math.isinf(wcp):
                wcp = np.nan
            return multi_out(it, [np.array([[gm]]),
                              np.array([[pm]]),
                              np.array([[wcg]]),
                              np.array([[wcp]])])
        return out

    def get_peak_gain(it, a):
        if a and is_sys(a[0]):
            num, den, ts = num_den_ts(fields(a[0]))
            g, f = peak(num, den, ts)
            return multi_out(it, [np.array([[g]]),
                              np.array([[f]])])
        return ORIG["getPeakGain"](it, a)

    def damp_(it, a):
        if a and is_sys(a[0]):
            num, den, ts = num_den_ts(fields(a[0]))
            if ts > 0:
                p = np.roots(den) if len(den) > 1 \
                    else np.array([])
                with np.errstate(divide="ignore",
                                 invalid="ignore"):
                    s = np.log(p.astype(complex)) / ts
                wn = np.abs(s)
                zeta = np.where(wn > 0, -s.real / wn, np.nan)
                order = np.argsort(wn)
                return multi_out(it, [
                    wn[order].reshape(-1, 1),
                    zeta[order].reshape(-1, 1),
                    p[order].reshape(-1, 1)])
        return ORIG["damp"](it, a)

    def c2d_(it, a):
        method = text_of(a[2]) if len(a) > 2 else None
        if a and is_sys(a[0]) and method in ("prewarp",
                                             "matched"):
            d = dict(fields(a[0]))
            num, den, _ = num_den_ts(d)
            ts = scalar(a[1])
            if not ts or ts <= 0:
                err("c2d", "زمان نمونه‌برداری مثبت می‌خواهد")
            if method == "prewarp":
                wp = scalar(a[3]) if len(a) > 3 else None
                if not wp or wp <= 0:
                    err("c2d", "c2d(sys,Ts,'prewarp',Wp) "
                               "می‌خواهد")
                c = wp / math.tan(wp * ts / 2)
                # bilinear s = c (z-1)/(z+1)
                def sub(poly):
                    n = max(len(num), len(den)) - 1
                    poly = np.r_[np.zeros(n + 1 - len(poly)),
                                 poly]
                    out = np.zeros(n + 1)
                    for i, coef in enumerate(poly):
                        k = n - i
                        term = np.array([1.0])
                        for _ in range(k):
                            term = np.convolve(term, [1, -1])
                        for _ in range(n - k):
                            term = np.convolve(term, [1, 1])
                        out += coef * (c ** k) * term
                    return out
                dn, dd = sub(num), sub(den)
                dn, dd = dn / dd[0], dd / dd[0]
            else:
                poles = np.roots(den) if len(den) > 1 \
                    else np.array([])
                zeros = np.roots(num) if len(num) > 1 \
                    else np.array([])
                gain = num[0] / den[0]
                dn = gain * np.poly(np.exp(zeros * ts)).real \
                    if len(zeros) else np.array([gain])
                dd = np.poly(np.exp(poles * ts)).real \
                    if len(poles) else np.array([1.0])
                # zeros at infinity map to z = -1
                while len(dn) < len(dd):
                    dn = np.convolve(dn, [1, 1])
                # Gain matching at DC.  With q net poles at the
                # origin (q = den trailing zeros - num trailing
                # zeros) the DC gain is infinite (q > 0) or zero
                # (q < 0); then match the Laurent coefficient
                # lim s^q H(s) against lim ((z-1)/Ts)^q H_d(z),
                # e.g. 1/s -> (Ts/2)(z+1)/(z-1) and
                # 1/s^2 -> (Ts/2)^2 (z+1)^2/(z-1)^2.
                def _trailing(p):
                    k = 0
                    while k < len(p) - 1 and p[-1 - k] == 0:
                        k += 1
                    return k
                q = _trailing(den) - _trailing(num)
                if q == 0:
                    dc_c = np.polyval(num, 0) \
                        / np.polyval(den, 0)
                    dc_d = np.polyval(dn, 1) \
                        / np.polyval(dd, 1)
                    if np.isfinite(dc_c) and dc_d != 0:
                        dn = dn * (dc_c / dc_d)
                else:
                    c_c = num[len(num) - 1 - _trailing(num)] \
                        / den[len(den) - 1 - _trailing(den)]
                    if q > 0:
                        # dd ~ a (z-1)^q at z = 1 with
                        # a = dd^{(q)}(1) / q!
                        acoef = np.polyval(
                            np.polyder(dd, q), 1) \
                            / math.factorial(q)
                        c_d = np.polyval(dn, 1) \
                            / (acoef * ts ** q)
                    else:
                        acoef = np.polyval(
                            np.polyder(dn, -q), 1) \
                            / math.factorial(-q)
                        c_d = acoef * ts ** (-q) \
                            / np.polyval(dd, 1)
                    if c_d != 0 and np.isfinite(c_d):
                        dn = dn * (c_c / c_d)
            d["Numerator"] = dn.reshape(1, -1)
            d["Denominator"] = dd.reshape(1, -1)
            d["Ts"] = np.array([[ts]])
            names = list(d)
            return StructArray(names, [[{k: d[k]
                                         for k in names}]])
        return ORIG["c2d"](it, a)

    return {
        "norm": (norm_, "n = norm(sys,inf) یا norm(sys,2)\n"
                        "نرم H-infinity یا H2 سامانهٔ پایدار؛ "
                        "برای ماتریس همان نرم ماتریسی.\n"
                        "مثال: n = norm(tf(1,[1 1]),inf)",
                 (-1, 1), CAT),
        "bandwidth": (bandwidth_,
                      "bw = bandwidth(sys)\n"
                      "پهنای باند ‎-3dB سامانه.\n"
                      "مثال: bw = bandwidth(tf(1,[1 1]))",
                      (-1, 1), CAT),
        "sysbandwidth": (sysbandwidth_,
                         "bw = sysbandwidth(sys)\n"
                         "پهنای باند ‎-3dB سامانه.\n"
                         "مثال: bw = sysbandwidth(tf(1,[1 1]))",
                         (-1, 1), CAT),
        "gram": (gram_, "W = gram(sys,'c') یا gram(sys,'o')\n"
                        "گرامیان کنترل‌پذیری یا مشاهده‌پذیری.\n"
                        "مثال: W = gram(ss(-1,1,1,0),'c')",
                 (-1, 1), CAT),
        "gensig": (gensig_,
                   "[u,t] = gensig('square',per,dur,Ts)\n"
                   "موج مربعی از صفر آغاز می‌شود؛ پالس در "
                   "نخستین نمونهٔ هر دوره یک است.\n"
                   "مثال: [u,t] = gensig('pulse',2,4,0.5)",
                   (-1, 2), CAT),
        "margin": (margin_,
                   "[Gm,Pm,Wcg,Wcp] = margin(sys)\n"
                   "حاشیهٔ بهره و فاز؛ بی تقاطع، Wcg/Wcp "
                   "برابر NaN است.\n"
                   "مثال: [Gm,Pm] = margin(tf(1,[1 1 0]))",
                   (-1, 4), CAT),
        "getPeakGain": (get_peak_gain,
                        "[g,f] = getPeakGain(sys)\n"
                        "بیشینهٔ بهره و بسامدش؛ قله در "
                        "بی‌نهایت fpeak=Inf می‌دهد.\n"
                        "مثال: [g,f] = getPeakGain(tf(1,[1 1]))",
                        (-1, 2), CAT),
        "damp": (damp_, "[wn,zeta,p] = damp(sys)\n"
                        "بسامد طبیعی و میرایی قطب‌ها؛ در "
                        "گسسته s=log(p)/Ts.\n"
                        "مثال: [wn,zeta] = damp(tf(1,[1 1]))",
                 (-1, 3), CAT),
        "c2d": (c2d_, "sysd = c2d(sys,Ts,method)\n"
                       "گسسته‌سازی با 'zoh' و 'tustin' و "
                       "'prewarp' و 'matched'.\n"
                       "مثال: sysd = c2d(tf(1,[1 1]),0.1,"
                       "'matched')",
                (-1, 1), CAT),
    }
