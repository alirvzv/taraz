"""Phase 218: butter2 / cheby1 filter design and freqz2 response.

Named butter2/freqz2 because the core already provides butter/freqz;
these variants also return magnitude (dB) and phase from freqz2.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def real(name, v, what):
        if text_of(v) is not None:
            err(f"{name}: {what} عددی است، نه رشته")
        a = as_array(v)
        if not isinstance(a, np.ndarray) or a.ndim != 2:
            err(f"{name}: {what} ماتریس عددی دوبعدی است")
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(f"{name}: {what} باید حقیقی باشد")
            a = a.real
        a = a.astype(float)
        if not np.all(np.isfinite(a)):
            err(f"{name}: {what} باید متناهی باشد (NaN و Inf نه)")
        return a

    def order(name, v):
        a = real(name, v, "مرتبهٔ n")
        if a.size != 1:
            err(f"{name}: مرتبهٔ n اسکالر است")
        x = float(a.ravel()[0])
        if x != int(x) or x < 1 or x > 100:
            err(f"{name}: مرتبهٔ n عدد صحیح میان 1 و 100 است")
        return int(x)

    def cutoff(name, v, analog):
        a = real(name, v, "فرکانس قطع Wn")
        if a.size not in (1, 2) or min(a.shape) != 1:
            err(f"{name}: Wn اسکالر یا جفت [W1 W2] است")
        wn = a.ravel()
        if np.any(wn <= 0):
            err(f"{name}: Wn مثبت است")
        if not analog and np.any(wn >= 1):
            err(f"{name}: در فیلتر دیجیتال Wn نرمال‌شده به فرکانس "
                "نایکوئیست و میان 0 و 1 است")
        if len(wn) == 2 and not wn[0] < wn[1]:
            err(f"{name}: در جفت Wn باید W1 < W2 باشد")
        return wn

    def parse_ftype(name, opts):
        ftype, analog = None, False
        for opt in opts:
            t = text_of(opt)
            if t is None:
                err(f"{name}: گزینهٔ متنی فقط ftype و 's' است")
            t = t.strip().lower()
            if t == "s" and not analog:
                analog = True
            elif t in ("low", "high", "bandpass", "stop") \
                    and ftype is None:
                ftype = t
            else:
                err(f"{name}: گزینه فقط ftype ('low' و 'high' و "
                    "'bandpass' و 'stop') و 's' برای آنالوگ است")
        return ftype, analog

    def design(name, it, n, wn, ftype, analog, make):
        if ftype is None:
            ftype = "low" if len(wn) == 1 else "bandpass"
        if len(wn) == 1 and ftype in ("bandpass", "stop"):
            err(f"{name}: '{ftype}' جفت Wn=[W1 W2] می‌خواهد")
        if len(wn) == 2 and ftype in ("low", "high"):
            err(f"{name}: '{ftype}' Wn اسکالر می‌خواهد؛ برای جفت "
                "'bandpass' یا 'stop' بده")
        btype = {"low": "lowpass", "high": "highpass",
                 "bandpass": "bandpass", "stop": "bandstop"}[ftype]
        requested = it._nout_stack[-1]
        # SciPy >= 1.14 rejects a one-element array cutoff here.
        wn = float(wn[0]) if len(wn) == 1 else wn
        # Extreme designs (order 100 at Wn=0.999, analog Wn=1e308,
        # Rp=1e308) overflow inside SciPy; surface that as a
        # deliberate error, never a raw OverflowError leak
        # (fuzz_lane2_129, err-68..73). Tiny Rp (below ~1e-15 dB)
        # underflows eps to 0 inside SciPy and silently yields
        # NaN coefficients/poles/gain in every output form, with
        # RuntimeWarnings leaked to stderr; a non-finite result
        # is the same deliberate error (fuzz_filters150).
        import warnings

        def finite(*arrs):
            return all(np.all(np.isfinite(np.asarray(x)))
                       for x in arrs)

        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                if requested >= 3:
                    z, p, k = make(n, wn, btype=btype,
                                   analog=analog, output="zpk")
                    if not finite(z, p, k):
                        err(f"{name}: این طراحی شدنی نیست؛ مرتبه "
                            "یا Wn یا Rp را در بازهٔ معقول‌تری بده")
                    if requested == 3:
                        return multi_out(it, [
                            np.asarray(z).reshape(-1, 1),
                            np.asarray(p).reshape(-1, 1),
                            np.array([[complex(k)]])
                            if np.iscomplexobj(k)
                            else np.array([[float(k)]])])
                    from scipy import signal
                    A, B, C, D = signal.zpk2ss(z, p, k)
                    if not finite(A, B, C, D):
                        err(f"{name}: این طراحی شدنی نیست؛ مرتبه "
                            "یا Wn یا Rp را در بازهٔ معقول‌تری بده")
                    return multi_out(it, [
                        np.asarray(A, dtype=float),
                        np.asarray(B, dtype=float),
                        np.asarray(C, dtype=float),
                        np.asarray(D, dtype=float)])
                b, den = make(n, wn, btype=btype, analog=analog,
                              output="ba")
        except (ValueError, OverflowError) as exc:
            err(f"{name}: این طراحی شدنی نیست؛ مرتبه یا Wn یا Rp "
                f"را در بازهٔ معقول‌تری بده ({exc})")
        if not finite(b, den):
            err(f"{name}: این طراحی شدنی نیست؛ مرتبه یا Wn یا Rp "
                "را در بازهٔ معقول‌تری بده")
        b = np.asarray(b, dtype=float).ravel()
        den = np.asarray(den, dtype=float).ravel()
        width = max(len(b), len(den))
        b = np.pad(b, (width - len(b), 0))
        den = np.pad(den, (width - len(den), 0))
        return multi_out(it, [b.reshape(1, -1), den.reshape(1, -1)])

    def butter2(it, a):
        if len(a) not in (2, 3, 4):
            err("butter2 دو تا چهار ورودی می‌خواهد: "
                "[b, a] = butter2(n, Wn) یا butter2(n, Wn, 'high') "
                "یا butter2(n, Wn, 's')")
        n = order("butter2", a[0])
        ftype, analog = parse_ftype("butter2", a[2:])
        wn = cutoff("butter2", a[1], analog)
        from scipy import signal
        return design("butter2", it, n, wn, ftype, analog,
                      signal.butter)

    def cheby1(it, a):
        if len(a) not in (3, 4, 5):
            err("cheby1 سه تا پنج ورودی می‌خواهد: "
                "[b, a] = cheby1(n, Rp, Wn) یا cheby1(n, Rp, Wn, "
                "'high') یا cheby1(n, Rp, Wn, 's')")
        n = order("cheby1", a[0])
        rp_arr = real("cheby1", a[1], "موج گذر Rp")
        if rp_arr.size != 1:
            err("cheby1: Rp (موج باند گذر بر حسب dB) اسکالر است")
        rp = float(rp_arr.ravel()[0])
        if not rp > 0:
            err("cheby1: Rp مثبت است (dB)")
        ftype, analog = parse_ftype("cheby1", a[3:])
        wn = cutoff("cheby1", a[2], analog)
        from scipy import signal
        return design("cheby1", it, n, wn, ftype, analog,
                      lambda nn, ww, **kw: signal.cheby1(
                          nn, rp, ww, **kw))

    def coef(name, v, what):
        a = as_array(v) if text_of(v) is None else None
        if a is None or not isinstance(a, np.ndarray) \
                or a.ndim != 2 or a.size == 0 \
                or min(a.shape) != 1:
            err(f"{name}: {what} بردار ضرایب ناتهی است")
        a = a.ravel()
        if not np.all(np.isfinite(a)):
            err(f"{name}: {what} باید متناهی باشد")
        return a

    def freqz2(it, a):
        if not a or len(a) > 5:
            err("freqz2 یک تا پنج ورودی می‌خواهد: "
                "[h, w, magdb, phase] = freqz2(b, a) یا "
                "freqz2(b, a, n, fs) یا freqz2(b, a, w)")
        b = coef("freqz2", a[0], "b")
        den = np.array([1.0])
        rest = list(a[1:])
        if rest:
            den = coef("freqz2", rest.pop(0), "a")
        if den[0] == 0:
            err("freqz2: a(1) نباید صفر باشد")
        # Strict forms (MATLAB freqz): (b,a), (b,a,n),
        # (b,a,n,'whole'), (b,a,n,fs), (b,a,n,'whole',fs),
        # (b,a,w), (b,a,f,fs). Contradictory combinations must
        # error, never silently reinterpret an argument
        # (fuzz_lane2_129, err-61..67: freqz2(b,a,4,1000,2000)
        # used to return a 1-point response at f=2000).
        npts, w, fs, whole = 512, None, None, False
        npts_set = False
        for pos, opt in enumerate(rest):
            t = text_of(opt)
            if t is not None:
                if t.strip().lower() != "whole" or whole \
                        or not npts_set:
                    err("freqz2: 'whole' فقط پس از شمار نقطه‌ها "
                        "می‌آید: freqz2(b, a, n, 'whole')")
                whole = True
                continue
            mat = real("freqz2", opt, "ورودی فرکانس")
            if mat.size == 0 and pos == 0:
                # Empty frequency vector: MATLAB/SciPy return
                # empty outputs, not an error (fuzz_filters150).
                w = mat.ravel()
            elif mat.size == 1 and pos == 0:
                value = float(mat.ravel()[0])
                if value != int(value) or value < 1 \
                        or value > 10_000_000:
                    # Uncapped n (e.g. 1e9) leaked a raw
                    # MemoryError / OOM instead of a deliberate
                    # error (fuzz_filters150).
                    err("freqz2: شمار نقطه‌ها n عدد صحیح میان "
                        "1 و 10000000 است")
                npts = int(value)
                npts_set = True
            elif mat.size == 1 and fs is None \
                    and (npts_set or w is not None):
                fs = float(mat.ravel()[0])
                if not fs > 0:
                    err("freqz2: fs نرخ نمونه‌برداری مثبت است")
            elif mat.size != 1 and pos == 0:
                if min(mat.shape) != 1:
                    err("freqz2: w بردار فرکانس‌هاست")
                w = mat.ravel()
            else:
                err("freqz2: ورودی‌ها یکی از این صورت‌هاست: "
                    "(b, a, n)، (b, a, n, 'whole')، (b, a, n, fs)، "
                    "(b, a, n, 'whole', fs)، (b, a, w)، (b, a, f, fs)")
        if w is None:
            span = 2 * np.pi if whole else np.pi
            w = span * np.arange(npts) / npts
            freq = w / (2 * np.pi) * fs if fs is not None else w
        elif fs is not None:
            freq = w
            w = 2 * np.pi * w / fs
        else:
            freq = w
        kb = np.arange(len(b))
        ka = np.arange(len(den))
        # Chunked rows: the full outer product is
        # len(w) x len(b) complex, a memory blowup for long
        # coefficient vectors at many frequencies
        # (fuzz_filters150); chunking is bit-identical.
        h = np.empty(len(w), dtype=complex)
        for lo in range(0, len(w), 65536):
            wc = w[lo:lo + 65536]
            h[lo:lo + 65536] = \
                (np.exp(-1j * np.outer(wc, kb)) @ b) \
                / (np.exp(-1j * np.outer(wc, ka)) @ den)
        magdb = 20 * np.log10(np.maximum(np.abs(h), 1e-300))
        phase = np.angle(h)
        return multi_out(it, [h.reshape(-1, 1),
                              np.asarray(freq).reshape(-1, 1),
                              magdb.reshape(-1, 1),
                              phase.reshape(-1, 1)])

    cat = "سیگنال و FFT"
    return {
        "butter2": (butter2,
                    "[b, a] = butter2(n, Wn)  یا  [z, p, k] = "
                    "butter2(n, Wn, 'high')\n"
                    "طراحی فیلتر باترورث IIR مرتبهٔ n: دیجیتال با Wn "
                    "نرمال‌شده به نایکوئیست (میان 0 و 1)، یا آنالوگ "
                    "با 's' و Wn بر حسب rad/s. ftype یکی از 'low' "
                    "(پیش‌فرض تک‌قطع) و 'high' و 'bandpass' و 'stop' "
                    "است. خروجی بر حسب شمار: [b, a] ضرایب، [z, p, k] "
                    "صفر و قطب و بهره، و چهار خروجی فضای حالت "
                    "[A, B, C, D]. (نام butter در هسته هست؛ این "
                    "گونه butter2 است.)\n"
                    "مثال: [b, a] = butter2(4, 0.5)",
                    (-1, 4), cat),
        "cheby1": (cheby1,
                   "[b, a] = cheby1(n, Rp, Wn)  یا  [z, p, k] = "
                   "cheby1(n, Rp, Wn, 'high')\n"
                   "طراحی فیلتر چبیشف نوع یک مرتبهٔ n با موج باند "
                   "گذر Rp دسی‌بل: دیجیتال با Wn نرمال‌شده به "
                   "نایکوئیست یا آنالوگ با 's'. ftype و خروجی‌ها "
                   "چون butter2 اند؛ در فرکانس قطع بهره دقیقاً "
                   "Rp- دسی‌بل است و گذر تندتر از باترورث هم‌مرتبه "
                   "به بهای موج گذر.\n"
                   "مثال: [b, a] = cheby1(4, 1, 0.5)",
                   (-1, 4), cat),
        "freqz2": (freqz2,
                   "[h, w, magdb, phase] = freqz2(b, a)  یا  "
                   "freqz2(b, a, n, fs)\n"
                   "پاسخ فرکانسی H(e^{jw}) = B(e^{jw})/A(e^{jw}) "
                   "فیلتر دیجیتال: h مختلط، w فرکانس (rad/sample یا "
                   "با fs هرتز)، magdb اندازه بر حسب dB و phase فاز "
                   "بر حسب رادیان، همه ستونی. ورودی سوم اسکالر شمار "
                   "نقطه روی [0, pi) است (پیش‌فرض 512، با 'whole' "
                   "روی [0, 2pi)) و بردار یعنی خود فرکانس‌ها. (نام "
                   "freqz در هسته هست؛ این گونهٔ با اندازه و فاز "
                   "freqz2 است.)\n"
                   "مثال: [h, w, magdb, phase] = freqz2("
                   "[1 1]/2, 1, 8)",
                   (-1, 4), cat),
    }
