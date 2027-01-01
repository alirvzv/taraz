# -*- coding: utf-8 -*-
"""گام ۱۱۱۹ — خانوادهٔ پردازش سیگنال: بستن رده‌های واقعی
فازینگ ۱۱۱۵ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از اصلاح،
همان اسکریپت fuzz/fuzz1115.py با بذر 11151115 روی همین ماشین:
۴٬۴۱۱ مورد، ۸۰٬۳۹۴ عنصر، ۸۷۹ ناهمخوانی در ۱۷ رده (D01 تا
D17). mr.py دست نخورد؛ چون ext_compat1119 در ترتیب الفبایی
بارگذاری پیش از بیشتر ماژول‌های compat می‌نشیند و override
بازگشتی زیر overrideهای بعدی (از جمله ext_compat325 و 733)
می‌ماند، صورت‌های مستند با رهگیری Interpreter.call_named
گرفته می‌شوند و هر صورت دیگر به مسیر پیشین واگذار می‌شود،
چنان‌که در ext_compat1114 نیز چنین است. نام‌های تازهٔ D10
با register ثبت می‌شوند.

داوری پایانی هشت ردهٔ مانده (۲۴۵ ناهمخوانی) در
notes/compat/compat1119-fa.md ثبت است: فقط D10 واقعی بود
(cfirpm و fircls و fircls1 و designfilt نبودند و این‌جا
پیاده شدند)؛ هفت ردهٔ دیگر خطای اوراکل فازینگ‌اند و با
سند MathWorks یا حساب خود اسکریپت رد می‌شوند: sos تک‌سطری
(K=1) در freqz/grpdelay/impz/stepz بردار صورت است و در
isstable خطاست (K>=2 لازم است)، dpss پیش‌فرض round(2*NW)
تیپر می‌دهد نه 2*NW-1، tf2sos گزینهٔ نام-مقدار 'order','up'
ندارد و اندازهٔ sos آن در اوراکل غلط حساب شده بود، sosfilt
با zi/zf صورت مستند MATLAB نیست، و در D03 و D05 مقدار
مورد انتظار اوراکل با ورودیِ فراخوانی نمی‌خواند.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    name_value = H["name_value"]
    logical_scalar = H["logical_scalar"]
    import mr as _mr

    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for nm in names:
            CATEGORY[nm] = title
    CAT = CATEGORY.get("freqz", "پردازش سیگنال")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # -------------------------------------------------- values
    def arr(v):
        if isinstance(v, np.ndarray) and v.dtype.kind in "fciu b".replace(" ", ""):
            return v
        return None

    def is_empty(v):
        a = arr(v)
        return a is not None and a.size == 0

    def num(name, v, what="ورودی"):
        a = arr(v)
        if a is None:
            err(name, f"{what} ماتریس عددی است")
        return a

    def vec(name, v, what="ورودی"):
        a = num(name, v, what)
        if a.ndim != 2 or a.size == 0 or min(a.shape) != 1:
            err(name, f"{what} بردار ناتهی است")
        return a.ravel()

    def real_vec(name, v, what="ورودی"):
        a = vec(name, v, what)
        if np.iscomplexobj(a) and np.any(a.imag != 0):
            err(name, f"{what} باید حقیقی باشد")
        a = np.real(a).astype(float)
        if not np.all(np.isfinite(a)):
            err(name, f"{what} باید متناهی باشد")
        return a

    def scalar(name, v, what="ورودی"):
        a = num(name, v, what)
        if a.size != 1 or (np.iscomplexobj(a)
                           and a.ravel()[0].imag != 0):
            err(name, f"{what} اسکالر حقیقی است")
        x = float(np.real(a.ravel()[0]))
        if not np.isfinite(x):
            err(name, f"{what} باید متناهی باشد")
        return x

    def scalar_int(name, v, what, lo, hi=None):
        x = scalar(name, v, what)
        if x != int(x) or x < lo or (hi is not None and x > hi):
            err(name, f"{what} عدد صحیح دست‌کم {lo} است")
        return int(x)

    def is_vec(v):
        a = arr(v)
        return a is not None and a.ndim == 2 and a.size > 0 \
            and min(a.shape) == 1

    def is_matrix(v):
        a = arr(v)
        return a is not None and a.ndim == 2 and a.size > 0 \
            and min(a.shape) > 1

    def sos_of(v):
        """K-by-6 sos matrix with K >= 2, else None.  A single
        row is a numerator vector in MATLAB (documented for
        freqz/impz/isstable), never a one-section sos."""
        a = arr(v)
        if a is not None and a.ndim == 2 and a.shape[1] == 6 \
                and a.shape[0] >= 2:
            return a
        return None

    def is_digital_filter(v):
        return isinstance(v, StructArray) and v.shape == (1, 1) \
            and v.data[0][0].get("TarazKind") == "digitalFilter"

    def digital_filter_tf(v):
        """(b, a, sos, g) of a digitalFilter object (the
        StructArray shape ext_compat501 seats): sos is not
        None only for a K-by-6 Numerator with K >= 2."""
        d = v.data[0][0]
        num = np.asarray(d["Numerator"])
        den = np.asarray(d["Denominator"]).ravel()
        g = float(np.asarray(d["ScaleValues"]).ravel()[0]) \
            if np.asarray(d["ScaleValues"]).size else 1.0
        if num.ndim == 2 and num.shape[1] == 6 \
                and num.shape[0] >= 2:
            b, a = tf_from_sos(num)
            return b * g, a, num, g
        return num.ravel(), den, None, g

    def outs(requested, values):
        if requested <= 1:
            return values[0]
        return _mr.MultiOut(values[:requested])

    def row(v):
        return np.asarray(v).reshape(1, -1)

    def col(v):
        return np.asarray(v).reshape(-1, 1)

    def tf_from_sos(sos):
        b = np.array([1.0 + 0j])
        a = np.array([1.0 + 0j])
        for r in sos:
            b = np.convolve(b, np.asarray(r[:3], dtype=complex))
            a = np.convolve(a, np.asarray(r[3:], dtype=complex))
        if np.all(b.imag == 0) and np.all(a.imag == 0):
            b, a = b.real, a.real
        return b, a

    def polyval_z(c, w):
        c = np.asarray(c)
        e = np.exp(-1j * np.asarray(w, dtype=float))
        out = np.zeros(len(w), dtype=complex)
        for coef in c[::-1]:
            out = out * e + coef
        return out

    def freq_resp(b, a, w):
        return polyval_z(b, w) / polyval_z(a, w)

    def group_delay_poly(c, w):
        c = np.asarray(c, dtype=complex)
        k = np.arange(len(c))
        den = polyval_z(c, w)
        numd = polyval_z(k * c, w)
        with np.errstate(divide="ignore", invalid="ignore"):
            gd = np.real(numd / den)
        bad = ~np.isfinite(gd) | (np.abs(den) < 1e-14)
        if np.any(bad):
            # limit at a zero/pole on the unit circle from
            # either side (grpdelay([1 1],1,4,'whole') is 0.5
            # at w = pi, where H vanishes)
            alts = []
            for sgn in (1.0, -1.0):
                ww = np.asarray(w, dtype=float) + sgn * 1e-4
                alts.append(np.real(polyval_z(k * c, ww)
                                    / polyval_z(c, ww)))
            alt = 0.5 * (alts[0] + alts[1])
            gd = np.where(bad & np.isfinite(alt), alt, gd)
        return gd

    def group_delay_tf(b, a, w):
        return group_delay_poly(b, w) - group_delay_poly(a, w)

    def parse_freq(name, rest):
        """(w, freq) for the n / w / 'whole' / fs argument tail
        shared by freqz and grpdelay."""
        npts = None
        w = None
        fs = None
        whole = False
        for pos, opt in enumerate(rest):
            t = text_of(opt)
            if t is not None:
                if t.strip().lower() != "whole" or whole:
                    err(name, "گزینهٔ متنی فقط 'whole' است")
                whole = True
                continue
            a = num(name, opt, "n یا w یا fs")
            if a.size == 0:
                if npts is not None or w is not None:
                    err(name, "شمار نقطه‌ها n یک بار می‌آید")
                npts = 512
                continue
            if a.size == 1:
                value = scalar(name, opt, "n یا fs")
                if npts is None and w is None and fs is None:
                    if value != int(value) or value < 2:
                        err(name, "شمار نقطه‌ها n عدد صحیح "
                                  "دست‌کم 2 است")
                    npts = int(value)
                elif fs is None:
                    if not value > 0:
                        err(name, "fs نرخ نمونه‌برداری مثبت است")
                    fs = value
                else:
                    err(name, "ورودی اضافی")
                continue
            if w is not None or npts is not None \
                    or min(a.shape) != 1:
                err(name, "w بردار فرکانس‌هاست")
            w = real_vec(name, opt, "w")
        if whole and w is not None:
            err(name, "'whole' فقط با شمار نقطه‌ها n می‌آید")
        if w is None:
            if npts is None:
                npts = 512
            # n points on [0, pi) (or [0, 2*pi) with 'whole'),
            # as documented: w(k) = pi*(k-1)/n
            span = 2 * np.pi if whole else np.pi
            w = span * np.arange(npts) / npts
            freq = w / (2 * np.pi) * fs if fs is not None else w
        elif fs is not None:
            freq = w
            w = 2 * np.pi * w / fs
        else:
            freq = w
        return w, freq

    def has_text(args, word):
        return any(text_of(v) is not None
                   and text_of(v).strip().lower() == word
                   for v in args)

    # -------------------------------------------------- D01/D02
    def h_freqz(it, a, requested):
        if a and is_digital_filter(a[0]):
            if requested == 0:
                return None
            b, den, _sos, _g = digital_filter_tf(a[0])
            w, freq = parse_freq("freqz", a[1:])
            return outs(requested,
                        [col(freq_resp(b, den, w)), col(freq)])
        sos = sos_of(a[0]) if a else None
        if sos is None and not (has_text(a[1:], "whole")
                                and len(a) >= 5):
            return None  # b/a forms already exact, delegate
        if requested == 0:
            return None
        if sos is not None:
            w, freq = parse_freq("freqz", a[1:])
            h = np.ones(len(w), dtype=complex)
            for r in sos:
                h = h * freq_resp(r[:3], r[3:], w)
        else:
            b = vec("freqz", a[0], "b")
            den = vec("freqz", a[1], "a")
            w, freq = parse_freq("freqz", a[2:])
            h = freq_resp(b, den, w)
        return outs(requested, [col(h), col(freq)])

    def h_grpdelay(it, a, requested):
        if a and is_digital_filter(a[0]):
            if requested == 0:
                return None
            b, den, _sos, _g = digital_filter_tf(a[0])
            w, freq = parse_freq("grpdelay", a[1:])
            return outs(requested,
                        [col(group_delay_tf(b, den, w)),
                         col(freq)])
        sos = sos_of(a[0]) if a else None
        if sos is None and not has_text(a[1:], "whole"):
            return None
        if requested == 0:
            return None
        if sos is not None:
            w, freq = parse_freq("grpdelay", a[1:])
            gd = np.zeros(len(w))
            for r in sos:
                gd = gd + group_delay_tf(r[:3], r[3:], w)
        else:
            b = vec("grpdelay", a[0], "b")
            den = vec("grpdelay", a[1], "a")
            w, freq = parse_freq("grpdelay", a[2:])
            gd = group_delay_tf(b, den, w)
        return outs(requested, [col(gd), col(freq)])

    def imp_step(name, it, a, requested, step):
        sos = sos_of(a[0]) if a else None
        rest = None
        b = den = None
        if a and is_digital_filter(a[0]):
            b, den, _sos, _g = digital_filter_tf(a[0])
            rest = list(a[1:])
            if not rest:
                ndef = float(np.asarray(
                    b_impzlength(it, [row(b), row(den)]))
                    .ravel()[0])
                rest = [np.array([[ndef]])]
        elif sos is not None:
            b, den = tf_from_sos(sos)
            rest = list(a[1:])
        elif len(a) >= 3 and is_vec(a[2]) and arr(a[2]).size > 1:
            b = vec(name, a[0], "b")
            den = vec(name, a[1], "a")
            rest = list(a[2:])
        else:
            return None
        if requested == 0:
            return None
        if not rest:
            return None  # default length: delegate b/a path
        idx = None
        npts = None
        first = rest[0]
        if is_empty(first):
            return None
        fa = num(name, first, "n")
        if fa.size == 1:
            npts = scalar_int(name, first, "n", 1)
            idx = np.arange(npts)
        else:
            idxf = real_vec(name, first, "n")
            if np.any(idxf != np.floor(idxf)) \
                    or np.any(idxf < 0):
                err(name, "بردار n شاخص‌های نمونهٔ نامنفی است")
            idx = idxf.astype(int)
            npts = int(idx.max()) + 1 if len(idx) else 0
        fs = None
        if len(rest) > 1:
            fs = scalar(name, rest[1], "fs")
            if not fs > 0:
                err(name, "fs نرخ نمونه‌برداری مثبت است")
        if len(rest) > 2:
            err(name, "ورودی اضافی")
        from scipy import signal as _sg
        x = np.ones(npts) if step else np.eye(1, npts, 0).ravel()
        h = _sg.lfilter(np.asarray(b, dtype=complex)
                        if np.iscomplexobj(b) else np.asarray(b, float),
                        np.asarray(den, dtype=complex)
                        if np.iscomplexobj(den)
                        else np.asarray(den, float), x)
        t = idx.astype(float) / fs if fs else idx.astype(float)
        return outs(requested, [col(np.asarray(h)[idx]), col(t)])

    def h_impz(it, a, requested):
        return imp_step("impz", it, a, requested, False)

    def h_stepz(it, a, requested):
        return imp_step("stepz", it, a, requested, True)

    # -------------------------------------------------- D09
    def stable_den(den):
        den = np.asarray(den)
        while len(den) > 1 and den[0] == 0:
            den = den[1:]
        if len(den) <= 1:
            return True
        if den[0] == 0:
            return False
        poles = np.roots(den)
        return bool(np.all(np.abs(poles) < 1 - 1e-12))

    def h_isstable(it, a, requested):
        if len(a) == 2 and is_vec(a[0]) and is_vec(a[1]):
            den = vec("isstable", a[1], "a")
            return np.array([[stable_den(den)]])
        if len(a) == 1 and is_digital_filter(a[0]):
            _b, den, sos, _g = digital_filter_tf(a[0])
            if sos is not None:
                ok = all(stable_den(np.asarray(r[3:]))
                         for r in sos)
            else:
                ok = stable_den(den)
            return np.array([[bool(ok)]])
        sos = sos_of(a[0]) if len(a) == 1 else None
        if sos is not None:
            ok = all(stable_den(np.asarray(r[3:])) for r in sos)
            return np.array([[bool(ok)]])
        if len(a) == 1:
            av = arr(a[0])
            if av is not None and av.shape == (1, 6):
                # documented sos needs K >= 2 sections; unlike
                # freqz/impz, isstable has no numerator-vector
                # fallback for a single row
                err("isstable",
                    "sos ماتریس K-by-6 با K>=2 است؛ سطر تنها "
                    "بخش دوم‌مرتبه نیست: isstable(b,a) یا "
                    "isstable(sos)")
        return None  # system object / state matrix: delegate

    # -------------------------------------------------- D07
    def h_tf2sos(it, a, requested):
        if len(a) <= 2:
            return None
        b = vec("tf2sos", a[0], "b")
        den = vec("tf2sos", a[1], "a")
        order = "up"
        scale = "none"
        rest = list(a[2:])
        if rest:
            t = text_of(rest[0])
            if t is None or t.strip().lower() not in ("up", "down"):
                err("tf2sos", "order فقط 'up' یا 'down' است: "
                              "[sos,g] = tf2sos(b,a,order,scale)")
            order = t.strip().lower()
            rest = rest[1:]
        if rest:
            t = text_of(rest[0])
            if t is None or t.strip().lower() not in \
                    ("none", "inf", "two"):
                err("tf2sos", "scale فقط 'none' یا 'inf' یا "
                              "'two' است")
            scale = t.strip().lower()
            rest = rest[1:]
        if rest:
            err("tf2sos", "ورودی اضافی")
        from scipy import signal as _sg
        sos = np.asarray(_sg.tf2sos(np.real(b) if not np.iscomplexobj(b)
                                    else b,
                                    np.real(den)
                                    if not np.iscomplexobj(den)
                                    else den), dtype=float) \
            if not (np.iscomplexobj(b) or np.iscomplexobj(den)) \
            else np.asarray(_sg.tf2sos(b, den))
        # scipy embeds the gain in the first section; split it
        # back out as MATLAB's [sos, g] does
        g = 1.0
        # pole distance of each section for ordering
        def pole_mag(r):
            d = np.asarray(r[3:])
            while len(d) > 1 and d[-1] == 0:
                d = d[:-1]
            if len(d) <= 1:
                return 0.0
            return float(np.max(np.abs(np.roots(d))))
        dist = [abs(1.0 - pole_mag(r)) for r in sos]
        idx = np.argsort(dist)
        if order == "up":
            idx = idx[::-1]  # farthest from unit circle first
        sos = sos[idx]
        if scale != "none":
            w = np.linspace(0, np.pi, 4097)
            cum = np.ones(len(w), dtype=complex)
            for i in range(len(sos)):
                resp = freq_resp(sos[i, :3], sos[i, 3:], w)
                trial = cum * resp
                if scale == "inf":
                    norm = float(np.max(np.abs(trial)))
                else:
                    norm = float(np.sqrt(np.mean(
                        np.abs(trial) ** 2)))
                if norm > 0 and np.isfinite(norm):
                    sos[i, :3] = sos[i, :3] / norm
                    g = g * norm
                    cum = trial / norm
                else:
                    cum = trial
        if requested <= 1:
            sos = sos.copy()
            sos[0, :3] = sos[0, :3] * g
            return sos
        return outs(requested, [sos, np.array([[g]])])

    # -------------------------------------------------- D03
    def resample_filter(p, q, n, beta):
        from scipy import signal as _sg
        maxpq = max(p, q)
        h = _sg.firwin(2 * n * maxpq + 1, 1.0 / maxpq,
                       window=("kaiser", beta))
        return h, h * p

    def apply_columns(xa, fn):
        """fn on each column; row vector stays row."""
        if xa.shape[0] == 1 and xa.shape[1] > 1:
            return row(fn(xa.ravel()))
        cols = [fn(xa[:, j]) for j in range(xa.shape[1])]
        return np.stack(cols, axis=1)

    def h_resample(it, a, requested):
        if len(a) < 2:
            return None
        # nonuniform form resample(x, tx[, method])
        if is_vec(a[1]) and arr(a[1]).size > 1:
            # غلام (گام ۱۵۲۷): x غیرعددی (مثل opc.hda.Data)
            # مال این هندلر نیست؛ به مسیر پیشین واگذار کن تا
            # صاحبش (ext_compat733) اجراش کند، خطای عددی نده.
            if arr(a[0]) is None:
                return None
            xa = num("resample", a[0], "x")
            if min(xa.shape) != 1:
                return None
            x = xa.ravel()
            txa = num("resample", a[1], "tx")
            tx = real_vec("resample", a[1], "tx")
            if len(tx) != len(x):
                err("resample", "x و tx هم‌طول‌اند")
            if len(a) > 2:
                t = text_of(a[2])
                if t is None or t.strip().lower() != "linear" \
                        or len(a) > 3:
                    # resample(x,tx,fs,...) polyphase form is
                    # not implemented here; delegate (error)
                    return None
            keep = np.isfinite(tx) & np.isfinite(np.real(x)) \
                if not np.iscomplexobj(x) else np.isfinite(tx)
            txk, xk = tx[keep], x[keep]
            if len(txk) < 2 or np.any(np.diff(txk) <= 0):
                err("resample", "tx صعودی است")
            ty = np.linspace(txk[0], txk[-1], len(tx))
            y = np.interp(ty, txk, np.real(xk)) \
                if not np.iscomplexobj(xk) else \
                np.interp(ty, txk, xk.real) \
                + 1j * np.interp(ty, txk, xk.imag)
            yv = row(y) if xa.shape[0] == 1 else col(y)
            tyv = row(ty) if txa.shape[0] == 1 else col(ty)
            return outs(requested, [yv, tyv])
        if len(a) < 3:
            return None
        p = scalar_int("resample", a[1], "p", 1)
        q = scalar_int("resample", a[2], "q", 1)
        rest = list(a[3:])
        bvec = None
        n = 10
        beta = 5.0
        if rest and is_vec(rest[0]) and arr(rest[0]).size > 1:
            bvec = vec("resample", rest[0], "b")
            rest = rest[1:]
        elif rest:
            nv = scalar("resample", rest[0], "n")
            if nv != int(nv) or nv < 0:
                err("resample", "n عدد صحیح نامنفی است")
            n = int(nv)
            rest = rest[1:]
            if rest:
                beta = scalar("resample", rest[0], "beta")
                rest = rest[1:]
        if rest:
            err("resample", "ورودی اضافی")
        if requested <= 1 and bvec is None and n > 0:
            return None  # core resample(x,p,q,n,beta) is exact
        xa = num("resample", a[0], "x")
        if xa.ndim != 2 or xa.size == 0:
            err("resample", "x بردار یا ماتریس ناتهی است")
        if n == 0 and bvec is None:
            # documented nearest-neighbour form
            def nn(x):
                m = int(np.ceil(len(x) * p / q))
                idx = np.floor(np.arange(m) * q / p
                               + 0.5).astype(int)
                y = np.zeros(m, dtype=x.dtype)
                ok = idx < len(x)
                y[ok] = x[idx[ok]]
                return y
            return outs(requested,
                        [apply_columns(xa, nn),
                         row(np.array([1.0]))])
        from scipy import signal as _sg
        if bvec is not None:
            win = np.asarray(bvec, dtype=float) / p \
                if not np.iscomplexobj(bvec) else bvec / p
            b_out = np.asarray(bvec)
        else:
            win, b_out = resample_filter(p, q, n, beta)
        y = apply_columns(
            xa, lambda x: _sg.resample_poly(x, p, q, window=win))
        return outs(requested, [y, row(b_out)])

    # -------------------------------------------------- D04
    def lagrange_filter(r, n):
        nodes = list(range(-(n // 2), (n + 1) // 2 + 1))
        taps = {}
        for j in nodes:
            d = -j
            for s in range(r):
                t = s / r
                wgt = 1.0
                for m in nodes:
                    if m != j:
                        wgt *= (t - m) / (j - m)
                taps[d * r + s] = wgt
        ks = sorted(taps)
        vals = [taps[k] for k in ks]
        while len(vals) > 1 and abs(vals[0]) < 1e-15:
            vals.pop(0)
        while len(vals) > 1 and abs(vals[-1]) < 1e-15:
            vals.pop()
        return np.array(vals, dtype=float)

    def h_intfilt(it, a, requested):
        if len(a) == 3 and text_of(a[2]) is not None:
            t = text_of(a[2]).strip().lower()
            if t not in ("lagrange", "l"):
                err("intfilt", "گزینه فقط 'Lagrange' است")
            r = scalar_int("intfilt", a[0], "l", 1)
            n = scalar_int("intfilt", a[1], "n", 0)
            return col(lagrange_filter(r, n))
        return None

    def h_interp(it, a, requested):
        if requested < 2 or len(a) < 2:
            return None
        r = scalar_int("interp", a[1], "r", 1)
        l = scalar_int("interp", a[2], "l", 1) if len(a) > 2 else 4
        alpha = scalar("interp", a[3], "alpha") if len(a) > 3 \
            else 0.5
        y = _ORIG_CALL(it, "interp", list(a), 1)
        b = _ORIG_CALL(it, "intfilt",
                       [np.array([[float(r)]]),
                        np.array([[float(l)]]),
                        np.array([[alpha]])], 1)
        return outs(requested, [y, col(np.asarray(b).ravel())])

    # -------------------------------------------------- D05
    def h_upfirdn(it, a, requested):
        if len(a) < 2:
            return None
        if not (is_matrix(a[0]) or is_matrix(a[1])):
            return None
        xa = num("upfirdn", a[0], "x")
        ha = num("upfirdn", a[1], "h")
        p = scalar_int("upfirdn", a[2], "p", 1) if len(a) > 2 else 1
        q = scalar_int("upfirdn", a[3], "q", 1) if len(a) > 3 else 1
        if len(a) > 4:
            err("upfirdn", "ورودی اضافی")
        from scipy import signal as _sg
        x_cols = [xa.ravel()] if min(xa.shape) == 1 else \
            [xa[:, j] for j in range(xa.shape[1])]
        h_cols = [ha.ravel()] if min(ha.shape) == 1 else \
            [ha[:, j] for j in range(ha.shape[1])]
        if len(x_cols) == 1 and len(h_cols) > 1:
            pairs = [(x_cols[0], h) for h in h_cols]
        elif len(h_cols) == 1:
            pairs = [(x, h_cols[0]) for x in x_cols]
        elif len(x_cols) == len(h_cols):
            pairs = list(zip(x_cols, h_cols))
        else:
            err("upfirdn", "x و h ماتریسی شمار ستون برابر "
                           "می‌خواهند")
        cols = [_sg.upfirdn(h, x, p, q) for x, h in pairs]
        return np.stack(cols, axis=1)

    # -------------------------------------------------- D06
    def h_fir1(it, a, requested):
        texts = [text_of(v) for v in a[2:]]
        if not any(t is not None
                   and t.strip().lower() in ("dc-0", "dc-1")
                   for t in texts):
            return None
        n = scalar_int("fir1", a[0], "n", 1)
        wn = real_vec("fir1", a[1], "Wn")
        dc = None
        window = "hamming"
        scale = True
        for v in a[2:]:
            t = text_of(v)
            if t is not None:
                low = t.strip().lower()
                if low in ("dc-0", "dc-1"):
                    if dc is not None:
                        err("fir1", "'DC-0' و 'DC-1' با هم نمی‌آیند")
                    dc = low
                elif low == "noscale":
                    scale = False
                elif low == "scale":
                    scale = True
                else:
                    err("fir1", f"گزینهٔ ناشناخته {t!r}")
            else:
                window = real_vec("fir1", v, "window")
        if dc is None:
            return None
        ntaps = n + 1
        if isinstance(window, np.ndarray) \
                and len(window) != ntaps:
            err("fir1", "window طول n+1 می‌خواهد")
        from scipy import signal as _sg
        try:
            b = _sg.firwin(ntaps, wn, window=window,
                           pass_zero=(dc == "dc-1"), scale=scale)
        except ValueError as exc:
            err("fir1", f"شدنی نیست ({exc})")
        return row(b)

    def h_fir2(it, a, requested):
        if len(a) != 4 or not is_vec(a[3]) \
                or arr(a[3]).size <= 1:
            return None
        n = scalar_int("fir2", a[0], "n", 1)
        f = real_vec("fir2", a[1], "f")
        m = real_vec("fir2", a[2], "m")
        window = real_vec("fir2", a[3], "window")
        if len(window) != n + 1:
            err("fir2", "window طول n+1 می‌خواهد")
        from scipy import signal as _sg
        try:
            # firwin2 takes a window name, not a vector; the
            # unwindowed design times the given window vector
            # is exactly the documented fir2(n,f,m,window)
            b = _sg.firwin2(n + 1, f, m, window=None) * window
        except ValueError as exc:
            err("fir2", f"شدنی نیست ({exc})")
        return row(b)

    # -------------------------------------------------- D13
    def apply_digital_filter(name, dval, xv, zi, zero_phase):
        from scipy import signal as _sg
        b, den, sos, g = digital_filter_tf(dval)
        xa = num(name, xv, "x")
        if xa.ndim != 2 or xa.size == 0:
            err(name, "x بردار یا ماتریس ناتهی است")
        was_row = xa.shape[0] == 1 and xa.shape[1] > 1
        cols = [xa.ravel()] if was_row else \
            [xa[:, j] for j in range(xa.shape[1])]
        ys, zfs = [], []
        for j, x in enumerate(cols):
            if sos is not None:
                s = np.asarray(sos, dtype=float).copy()
                s[0, :3] *= g
                if zero_phase:
                    ys.append(_sg.sosfiltfilt(s, x))
                elif zi is not None:
                    z = np.asarray(zi, dtype=float)
                    z = z[:, :, j] if z.ndim == 3 else z
                    y, zf = _sg.sosfilt(s, x, zi=z)
                    ys.append(y)
                    zfs.append(zf)
                else:
                    ys.append(_sg.sosfilt(s, x))
            elif zero_phase:
                ys.append(_sg.filtfilt(b, den, x))
            elif zi is not None:
                z = np.asarray(zi)
                z = z[:, j] if z.ndim == 2 \
                    and z.shape[1] == len(cols) \
                    and z.shape[0] != len(cols) else z.ravel()
                y, zf = _sg.lfilter(b, den, x, zi=z)
                ys.append(y)
                zfs.append(zf)
            else:
                ys.append(_sg.lfilter(b, den, x))
        y = row(ys[0]) if was_row else np.stack(ys, axis=1)
        if zi is None or zero_phase:
            return y, None
        if sos is not None:
            zf = np.stack(zfs, axis=2) if len(zfs) > 1 \
                else zfs[0]
        else:
            zf = np.stack(zfs, axis=1)
        return y, zf

    def h_filter(it, a, requested):
        if a and is_digital_filter(a[0]):
            if len(a) not in (2, 3):
                err("filter", "y = filter(d,x) یا "
                              "[y,zf] = filter(d,x,zi)")
            zi = None
            if len(a) == 3 and not is_empty(a[2]):
                zi = num("filter", a[2], "zi")
            y, zf = apply_digital_filter(
                "filter", a[0], a[1], zi, False)
            if requested <= 1:
                return y
            if zf is None:
                err("filter", "zf فقط با zi داده می‌شود")
            return outs(requested, [y, zf])
        if len(a) != 5 or is_empty(a[3]):
            return None
        dim_a = arr(a[4])
        if dim_a is None or dim_a.size != 1 \
                or float(np.real(dim_a.ravel()[0])) != 2:
            return None
        b = vec("filter", a[0], "b")
        den = vec("filter", a[1], "a")
        xa = num("filter", a[2], "x")
        if xa.ndim != 2:
            return None
        zi = num("filter", a[3], "zi")
        m = max(len(b), len(den)) - 1
        nrows = xa.shape[0]
        if m == 0:
            return None
        if zi.shape == (m, nrows):
            zi_rows = [zi[:, j] for j in range(nrows)]
        elif zi.shape == (nrows, m):
            zi_rows = [zi[j, :] for j in range(nrows)]
        elif zi.size == m * nrows:
            zr = zi.reshape(m, nrows, order="F")
            zi_rows = [zr[:, j] for j in range(nrows)]
        else:
            err("filter", "zi برای dim=2 اندازهٔ "
                          f"{m}x{nrows} می‌خواهد")
        from scipy import signal as _sg
        ys, zfs = [], []
        for j in range(nrows):
            y, zf = _sg.lfilter(b, den, xa[j, :], zi=zi_rows[j])
            ys.append(y)
            zfs.append(zf)
        return outs(requested,
                    [np.stack(ys, axis=0),
                     np.stack(zfs, axis=1)])

    # -------------------------------------------------- D14
    def h_decimate(it, a, requested):
        if len(a) == 3 and text_of(a[2]) is not None \
                and text_of(a[2]).strip().lower() == "fir":
            xa = num("decimate", a[0], "x")
            if min(xa.shape) != 1:
                return None
            r = scalar_int("decimate", a[1], "r", 1)
            from scipy import signal as _sg
            x = xa.ravel()
            if np.iscomplexobj(x) and np.any(x.imag != 0):
                err("decimate", "x باید حقیقی باشد")
            # documented default FIR order is 30, identical to
            # the explicit decimate(x,r,30,'fir') path
            y = _sg.decimate(np.real(x).astype(float), r, n=30,
                             ftype="fir", zero_phase=True)
            return row(y) if xa.shape[0] == 1 else col(y)
        return None

    # -------------------------------------------------- D15
    def h_sosfiltfilt(it, a, requested):
        if len(a) not in (2, 3):
            return None
        sos = num("sosfiltfilt", a[0], "sos")
        if sos.ndim != 2 or sos.shape[1] != 6:
            return None
        gain = 1.0
        xv = a[1]
        if len(a) == 3:
            if arr(a[1]) is not None and arr(a[1]).size == 1:
                gain = scalar("sosfiltfilt", a[1], "g")
                xv = a[2]
            else:
                return None
        xa = num("sosfiltfilt", xv, "x")
        sos = np.asarray(sos, dtype=float).copy()
        sos[0, :3] *= gain
        from scipy import signal as _sg
        try:
            if xa.shape[0] == 1 and xa.shape[1] > 1:
                y = _sg.sosfiltfilt(sos, xa.ravel())
                return row(y)
            y = _sg.sosfiltfilt(sos, xa, axis=0)
            return y
        except ValueError as exc:
            err("sosfiltfilt",
                f"سیگنال برای فیلتر کوتاه است ({exc})")

    def h_filtfilt(it, a, requested):
        if a and is_digital_filter(a[0]):
            if len(a) != 2:
                err("filtfilt", "y = filtfilt(d,x)")
            y, _zf = apply_digital_filter(
                "filtfilt", a[0], a[1], None, True)
            return y
        return None

    def h_filtord(it, a, requested):
        if len(a) == 1 and is_digital_filter(a[0]):
            b, den, sos, _g = digital_filter_tf(a[0])
            if sos is not None:
                order = 0
                for r in sos:
                    deg = 0
                    for part in (r[:3], r[3:]):
                        nz = np.nonzero(np.asarray(part))[0]
                        deg = max(deg, int(nz[-1])
                                  if len(nz) else 0)
                    order += deg
                return np.array([[float(order)]])
            return np.array([[float(max(len(b), len(den))
                                     - 1)]])
        sos = sos_of(a[0]) if len(a) == 1 else None
        if sos is not None:
            order = 0
            for r in sos:
                deg = 0
                for part in (r[:3], r[3:]):
                    nz = np.nonzero(np.asarray(part))[0]
                    deg = max(deg, int(nz[-1]) if len(nz) else 0)
                order += deg
            return np.array([[float(order)]])
        return None

    # -------------------------------------------------- D12/D16
    def welch_cross(x, y, win, noverlap, nfft):
        m = len(win)
        starts = list(range(0, len(x) - m + 1, m - noverlap)) \
            or [0]
        sx, sy = [], []
        for s in starts:
            segx = x[s:s + m]
            segy = y[s:s + m]
            if len(segx) < m:
                segx = np.pad(segx, (0, m - len(segx)))
                segy = np.pad(segy, (0, m - len(segy)))
            sx.append(np.fft.fft(segx * win, n=nfft))
            sy.append(np.fft.fft(segy * win, n=nfft))
        sx = np.stack(sx, axis=1)
        sy = np.stack(sy, axis=1)
        rows = nfft // 2 + 1
        pxy = np.mean(np.conj(sx[:rows]) * sy[:rows], axis=1)
        pxx = np.mean(np.abs(sx[:rows]) ** 2, axis=1)
        return pxy, pxx

    def h_tfestimate(it, a, requested):
        if len(a) < 2 or not is_vec(a[0]) or not is_vec(a[1]):
            return None
        x = vec("tfestimate", a[0], "x")
        y = vec("tfestimate", a[1], "y")
        if len(x) != len(y):
            err("tfestimate", "x و y هم‌طول‌اند")
        rest = list(a[2:])
        if any(text_of(v) is not None for v in rest):
            return None
        rest += [None] * (4 - len(rest))
        win = None
        if rest[0] is not None and not is_empty(rest[0]):
            wa = num("tfestimate", rest[0], "window")
            if wa.size == 1:
                seg = scalar_int("tfestimate", rest[0],
                                 "window", 1)
                from scipy import signal as _sg
                win = _sg.windows.hamming(seg, sym=True)
            else:
                win = real_vec("tfestimate", rest[0], "window")
        if win is None:
            seg = max(1, int(len(x) / 4.5))
            from scipy import signal as _sg
            win = _sg.windows.hamming(seg, sym=True)
        noverlap = len(win) // 2
        if rest[1] is not None and not is_empty(rest[1]):
            noverlap = scalar_int("tfestimate", rest[1],
                                  "noverlap", 0)
            if noverlap >= len(win):
                err("tfestimate", "noverlap از طول پنجره کمتر است")
        nfft = None
        if rest[2] is not None and not is_empty(rest[2]):
            nfft = scalar_int("tfestimate", rest[2], "nfft", 2)
        if nfft is None:
            nfft = max(256, 1 << int(np.ceil(
                np.log2(max(2, len(win))))))
        fs = None
        if rest[3] is not None and not is_empty(rest[3]):
            fs = scalar("tfestimate", rest[3], "fs")
            if not fs > 0:
                err("tfestimate", "fs نرخ نمونه‌برداری مثبت است")
        # no segment detrending, as in cpsd/pwelch here and in
        # the documented tfestimate = Pxy/Pxx identity
        pxy, pxx = welch_cross(x, y, win, noverlap, nfft)
        with np.errstate(divide="ignore", invalid="ignore"):
            txy = np.where(pxx > 0, pxy / np.where(pxx > 0, pxx, 1),
                           0.0)
        rows = nfft // 2 + 1
        f = np.arange(rows) / nfft * (fs if fs else 2 * np.pi)
        return outs(requested, [col(txy), col(f)])

    def h_pyulear(it, a, requested):
        if len(a) == 2 and is_vec(a[0]):
            x = vec("pyulear", a[0], "x")
            nfft = max(256, 1 << int(np.ceil(
                np.log2(max(2, len(x))))))
            return _ORIG_CALL(
                it, "pyulear",
                [a[0], a[1], np.array([[float(nfft)]])], requested)
        if len(a) >= 3 and is_empty(a[2]):
            x = vec("pyulear", a[0], "x")
            nfft = max(256, 1 << int(np.ceil(
                np.log2(max(2, len(x))))))
            args = [a[0], a[1], np.array([[float(nfft)]])] \
                + list(a[3:])
            return _ORIG_CALL(it, "pyulear", args, requested)
        return None

    # -------------------------------------------------- D17
    def h_periodogram(it, a, requested):
        if len(a) < 3 or not is_vec(a[0]):
            return None
        if arr(a[2]) is None or arr(a[2]).size != 1:
            return None
        x = vec("periodogram", a[0], "x")
        nfft = scalar_int("periodogram", a[2], "nfft", 1)
        if nfft >= len(x):
            return None
        if any(text_of(v) is not None
               and text_of(v).strip().lower()
               in ("twosided", "centered", "reassigned",
                   "confidencelevel") for v in a[3:]):
            return None
        win = np.ones(len(x))
        if not is_empty(a[1]):
            win = real_vec("periodogram", a[1], "window")
            if len(win) != len(x):
                err("periodogram", "window هم‌طول x است")
        fs = None
        power = False
        for v in a[3:]:
            t = text_of(v)
            if t is not None:
                low = t.strip().lower()
                if low == "power":
                    power = True
                elif low in ("psd", "onesided"):
                    pass
                else:
                    return None
            else:
                fs = scalar("periodogram", v, "fs")
        fs_eff = fs if fs else 2 * np.pi
        # documented FFT truncation: the windowed signal is
        # truncated to nfft, scaling keeps sum(w.^2) of the
        # full window
        spec = np.fft.fft(x * win, n=nfft)
        rows = nfft // 2 + 1
        if power:
            scale = 1.0 / float(np.sum(win)) ** 2
        else:
            scale = 1.0 / (fs_eff * float(np.sum(win ** 2)))
        p = np.abs(spec[:rows]) ** 2 * scale
        if rows > 2:
            p[1:-1] *= 2
        elif rows == 2 and nfft % 2 == 1:
            p[1] *= 2
        f = np.arange(rows) / nfft * fs_eff
        return outs(requested, [col(p), col(f)])

    # -------------------------------------------------- D10
    def zpk_out(it, z, p, k):
        return multi_out(it, [col(np.asarray(z)), col(np.asarray(p)),
                              np.array([[k]])])

    def make_ap(name, fn, extra):
        def builtin(it, a):
            if len(a) != 1 + extra:
                err(name, f"{1 + extra} ورودی می‌خواهد")
            n = scalar_int(name, a[0], "n", 1)
            args = [scalar(name, v, "پارامتر") for v in a[1:]]
            from scipy import signal as _sg
            z, p, k = getattr(_sg, fn)(n, *args)
            return zpk_out(it, z, p, k)
        return builtin

    def make_lp(name, ba_fn, zpk_fn, extra):
        def builtin(it, a):
            from scipy import signal as _sg
            if len(a) == 2 + extra:
                b = vec(name, a[0], "b")
                den = vec(name, a[1], "a")
                args = [scalar(name, v, "فرکانس")
                        for v in a[2:]]
                bb, aa = getattr(_sg, ba_fn)(b, den, *args)
                return multi_out(it, [row(bb), row(aa)])
            if len(a) == 3 + extra:
                z = vec(name, a[0], "z")
                p = vec(name, a[1], "p")
                k = scalar(name, a[2], "k")
                args = [scalar(name, v, "فرکانس")
                        for v in a[3:]]
                zz, pp, kk = getattr(_sg, zpk_fn)(z, p, k, *args)
                return zpk_out(it, zz, pp, kk)
            err(name, "صورت b,a یا z,p,k می‌خواهد")
        return builtin

    def prony_coeffs(h, nb, na):
        h = np.asarray(h, dtype=float)
        if na == 0:
            b = np.zeros(nb + 1)
            b[:min(nb + 1, len(h))] = h[:nb + 1]
            return b, np.array([1.0])
        rows = []
        rhs = []
        for i in range(nb + 1, len(h)):
            rows.append([h[i - k] if i - k >= 0 else 0.0
                         for k in range(1, na + 1)])
            rhs.append(-h[i])
        if rows:
            sol, *_ = np.linalg.lstsq(np.array(rows),
                                      np.array(rhs), rcond=None)
        else:
            sol = np.zeros(na)
        a = np.concatenate([[1.0], sol])
        b_full = np.convolve(h, a)
        b = np.zeros(nb + 1)
        b[:min(nb + 1, len(b_full))] = b_full[:nb + 1]
        return b, a

    def b_prony(it, a):
        if len(a) != 3:
            err("prony", "[b,a] = prony(h,nb,na)")
        h = real_vec("prony", a[0], "h")
        nb = scalar_int("prony", a[1], "nb", 0)
        na = scalar_int("prony", a[2], "na", 0)
        b, den = prony_coeffs(h, nb, na)
        return multi_out(it, [row(b), row(den)])

    def b_stmcb(it, a):
        # stmcb(h,nb,na[,niter[,ai]]) or stmcb(y,x,nb,na,...)
        if len(a) >= 4 and is_vec(a[1]) and arr(a[1]).size > 1:
            y = real_vec("stmcb", a[0], "y")
            x = real_vec("stmcb", a[1], "x")
            rest = list(a[2:])
        elif len(a) >= 3:
            y = real_vec("stmcb", a[0], "h")
            x = np.eye(1, len(y), 0).ravel()
            rest = list(a[1:])
        else:
            err("stmcb", "[b,a] = stmcb(h,nb,na)")
        if len(x) != len(y):
            err("stmcb", "x و y هم‌طول‌اند")
        nb = scalar_int("stmcb", rest[0], "nb", 0)
        na = scalar_int("stmcb", rest[1], "na", 0)
        niter = scalar_int("stmcb", rest[2], "niter", 1) \
            if len(rest) > 2 else 5
        if len(rest) > 3:
            ai = real_vec("stmcb", rest[3], "ai")
        else:
            _, ai = prony_coeffs(y, 0, na)
        from scipy import signal as _sg
        b = np.zeros(nb + 1)
        den = np.asarray(ai, dtype=float)
        if len(den) < na + 1:
            den = np.pad(den, (0, na + 1 - len(den)))
        den = den[:na + 1]
        for _ in range(niter):
            yf = _sg.lfilter([1.0], den, y)
            xf = _sg.lfilter([1.0], den, x)
            rows = []
            for i in range(len(y)):
                rowv = [xf[i - k] if i - k >= 0 else 0.0
                        for k in range(nb + 1)]
                rowv += [-yf[i - k] if i - k >= 0 else 0.0
                         for k in range(1, na + 1)]
                rows.append(rowv)
            sol, *_ = np.linalg.lstsq(np.array(rows), yf,
                                      rcond=None)
            b = sol[:nb + 1]
            den = np.concatenate([[1.0], sol[nb + 1:]])
        return multi_out(it, [row(b), row(den)])

    def b_impinvar(it, a):
        if len(a) not in (2, 3, 4):
            err("impinvar", "[bz,az] = impinvar(b,a,fs)")
        b = vec("impinvar", a[0], "b")
        den = vec("impinvar", a[1], "a")
        fs = scalar("impinvar", a[2], "fs") if len(a) > 2 \
            and not is_empty(a[2]) else 1.0
        if not fs > 0:
            err("impinvar", "fs مثبت است")
        from scipy import signal as _sg
        r, p, k = _sg.residue(b, den)
        if len(k) and np.any(np.abs(k) > 0):
            err("impinvar", "صورت مستقیم (درجهٔ صورت >= مخرج) "
                            "در impinvar پشتیبانی نمی‌شود")
        if len(p) != len(set(np.round(p, 9))):
            err("impinvar", "قطب تکراری پشتیبانی نمی‌شود")
        bz, az = _sg.invresz(r / fs, np.exp(p / fs), np.array([]))
        bz = np.real_if_close(bz, tol=1000).real \
            if np.allclose(bz.imag, 0) else bz
        az = np.real_if_close(az, tol=1000).real \
            if np.allclose(az.imag, 0) else az
        return multi_out(it, [row(bz), row(az)])

    def step_down(a):
        a = np.asarray(a, dtype=float).copy()
        n = len(a) - 1
        k = np.zeros(n)
        cur = a / a[0]
        for m in range(n, 0, -1):
            km = cur[m]
            k[m - 1] = km
            if abs(1 - km ** 2) < 1e-15:
                err("tf2latc", "ضریب بازتاب واحد؛ گام پایین شدنی "
                               "نیست")
            cur = np.array([(cur[i] - km * cur[m - i])
                            / (1 - km ** 2) for i in range(m)])
        return k

    def step_up(k):
        a = np.array([1.0])
        for m, km in enumerate(k, start=1):
            new = np.zeros(m + 1)
            new[:m] = a
            for i in range(1, m + 1):
                new[i] += km * a[m - i]
            a = new
        return a

    def ladder_matrix(k):
        n = len(k)
        cols = []
        for i in range(n + 1):
            ai = step_up(k[:i])
            r = np.zeros(n + 1)
            r[:i + 1] = ai[::-1]
            cols.append(r)
        return np.stack(cols, axis=1)

    def b_tf2latc(it, a):
        if len(a) == 1:
            b = real_vec("tf2latc", a[0], "b")
            return col(step_down(b))
        if len(a) == 2:
            b = real_vec("tf2latc", a[0], "b")
            den = real_vec("tf2latc", a[1], "a")
            n = max(len(b), len(den)) - 1
            den_p = np.pad(den / den[0], (0, n + 1 - len(den)))
            b_p = np.pad(b / den[0], (0, n + 1 - len(b)))
            k = step_down(den_p)
            v = np.linalg.solve(ladder_matrix(k), b_p)
            return multi_out(it, [col(k), col(v)])
        err("tf2latc", "k = tf2latc(b) یا [k,v] = tf2latc(b,a)")

    def b_latc2tf(it, a):
        if len(a) == 1:
            k = real_vec("latc2tf", a[0], "k")
            return row(step_up(k))
        if len(a) == 2:
            k = real_vec("latc2tf", a[0], "k")
            v = real_vec("latc2tf", a[1], "v")
            if len(v) != len(k) + 1:
                err("latc2tf", "v طول length(k)+1 می‌خواهد")
            den = step_up(k)
            b = ladder_matrix(k) @ v
            return multi_out(it, [row(b), row(den)])
        err("latc2tf", "b = latc2tf(k) یا [b,a] = latc2tf(k,v)")

    def levinson_coeffs(r, order):
        acoef = np.zeros(order + 1)
        acoef[0] = 1.0
        errv = r[0]
        k = np.zeros(order)
        for i in range(1, order + 1):
            acc = r[i] + np.sum(acoef[1:i] * r[i - 1:0:-1])
            kref = -acc / errv if errv != 0 else 0.0
            acoef[1:i] += kref * acoef[i - 1:0:-1]
            acoef[i] = kref
            k[i - 1] = kref
            errv *= (1 - kref ** 2)
        return acoef, errv, k

    def b_schurrc(it, a):
        if len(a) != 1:
            err("schurrc", "[k,e] = schurrc(r)")
        ra = num("schurrc", a[0], "r")
        if ra.ndim != 2:
            err("schurrc", "r بردار یا ماتریس است")
        cols = [ra.ravel()] if min(ra.shape) == 1 else \
            [ra[:, j] for j in range(ra.shape[1])]
        ks, es = [], []
        for r in cols:
            r = np.real(r).astype(float)
            _, e, k = levinson_coeffs(r, len(r) - 1)
            ks.append(k)
            es.append(e)
        k_out = np.stack(ks, axis=1) if len(ks) > 1 else col(ks[0])
        e_out = col(es) if len(es) > 1 else np.array([[es[0]]])
        return multi_out(it, [k_out, e_out])

    def b_durbin(it, a):
        if len(a) not in (1, 2):
            err("durbin", "[a,e,k] = durbin(r,n)")
        r = real_vec("durbin", a[0], "r")
        order = scalar_int("durbin", a[1], "n", 0) \
            if len(a) > 1 else len(r) - 1
        if order >= len(r):
            err("durbin", "n از طول r کمتر است")
        acoef, e, k = levinson_coeffs(r, order)
        return multi_out(it, [row(acoef), np.array([[e]]), col(k)])

    def b_zerophase(it, a):
        sos = sos_of(a[0]) if a else None
        if sos is not None:
            b, den = tf_from_sos(sos)
            rest = list(a[1:])
        elif len(a) >= 2:
            b = vec("zerophase", a[0], "b")
            den = vec("zerophase", a[1], "a")
            rest = list(a[2:])
        else:
            err("zerophase", "[hr,w] = zerophase(b,a,n)")
        npts = scalar_int("zerophase", rest[0], "n", 2) \
            if rest else 512
        w = np.linspace(0, np.pi, npts)
        h = freq_resp(b, den, w)
        hr = np.abs(h)
        # sign flips at odd-multiplicity zeros/poles on the
        # unit circle; global sign from the linear-phase
        # (delay-removed) response at the magnitude peak
        d_eff = (len(b) - len(den)) / 2
        j = int(np.argmax(np.abs(h)))
        ref = np.real(h[j] * np.exp(1j * w[j] * d_eff))
        sign = -1.0 if ref < 0 else 1.0
        flips = []
        for poly in (b, den):
            pp = np.asarray(poly)
            while len(pp) > 1 and pp[0] == 0:
                pp = pp[1:]
            if len(pp) > 1:
                for root in np.roots(pp):
                    if abs(abs(root) - 1) < 1e-6:
                        ang = abs(np.angle(root))
                        if 1e-9 < ang < np.pi - 1e-9:
                            flips.append(ang)
        # conjugate pairs give one angle each; odd count flips
        for ang in sorted(set(np.round(flips, 6))):
            cnt = sum(1 for f in flips if abs(f - ang) < 1e-5)
            if cnt % 2 == 1:
                hr = np.where(w > ang, -hr, hr)
        return multi_out(it, [col(sign * hr), col(w)])

    def b_impzlength(it, a):
        sos = sos_of(a[0]) if a else None
        if sos is not None:
            b, den = tf_from_sos(sos)
        elif len(a) == 2:
            b = vec("impzlength", a[0], "b")
            den = vec("impzlength", a[1], "a")
        elif len(a) == 1:
            b = vec("impzlength", a[0], "b")
            den = np.array([1.0])
        else:
            err("impzlength", "len = impzlength(b,a)")
        from scipy import signal as _sg
        n = 1024
        while True:
            h = _sg.lfilter(np.asarray(b, float)
                            if not np.iscomplexobj(b) else b,
                            np.asarray(den, float)
                            if not np.iscomplexobj(den) else den,
                            np.eye(1, n, 0).ravel())
            peak = np.max(np.abs(h)) if len(h) else 0
            tol = max(peak, 1.0) * 1e-7
            above = np.nonzero(np.abs(h) > tol)[0]
            last = int(above[-1]) if len(above) else 0
            if last < n - 64 or n >= 1 << 20:
                return np.array([[float(last + 1)]])
            n *= 4

    def b_iirnotch(it, a):
        if len(a) not in (2, 3):
            err("iirnotch", "[b,a] = iirnotch(wo,bw)")
        wo = scalar("iirnotch", a[0], "wo")
        bw = scalar("iirnotch", a[1], "bw")
        if not (0 < wo < np.pi and bw > 0):
            err("iirnotch", "wo میان 0 و pi و bw مثبت است")
        from scipy import signal as _sg
        b, den = _sg.iirnotch(wo, wo / bw)
        return multi_out(it, [row(b), row(den)])

    def b_iirpeak(it, a):
        if len(a) not in (2, 3):
            err("iirpeak", "[b,a] = iirpeak(wo,bw)")
        wo = scalar("iirpeak", a[0], "wo")
        bw = scalar("iirpeak", a[1], "bw")
        if not (0 < wo < np.pi and bw > 0):
            err("iirpeak", "wo میان 0 و pi و bw مثبت است")
        from scipy import signal as _sg
        b, den = _sg.iirpeak(wo, wo / bw)
        return multi_out(it, [row(b), row(den)])

    def b_iircomb(it, a):
        if len(a) not in (2, 3, 4):
            err("iircomb", "[b,a] = iircomb(n,bw,type)")
        n = scalar_int("iircomb", a[0], "n", 1)
        bw = scalar("iircomb", a[1], "bw")
        kind = "notch"
        if len(a) > 2 and text_of(a[2]) is not None:
            kind = text_of(a[2]).strip().lower()
        if kind not in ("notch", "peak"):
            err("iircomb", "type فقط 'notch' یا 'peak' است")
        beta = np.tan(bw / 2)
        alpha = (1 - beta) / (1 + beta)
        b = np.zeros(n + 1)
        den = np.zeros(n + 1)
        if kind == "notch":
            b[0] = 1 / (1 + beta)
            b[n] = -1 / (1 + beta)
            den[0] = 1.0
            den[n] = -alpha
        else:
            b[0] = beta / (1 + beta)
            b[n] = beta / (1 + beta)
            den[0] = 1.0
            den[n] = -alpha
        return multi_out(it, [row(b), row(den)])

    def b_firgauss(it, a):
        if len(a) == 2 and text_of(a[1]) is None:
            k = scalar_int("firgauss", a[0], "k", 1)
            n = scalar_int("firgauss", a[1], "n", 1)
            b = np.array([1.0])
            for _ in range(k):
                b = np.convolve(b, np.ones(n) / n)
            return row(b)
        if len(a) == 3 and text_of(a[1]) is not None \
                and text_of(a[1]).strip().lower() == "minorder":
            k = scalar_int("firgauss", a[0], "k", 1)
            v = scalar("firgauss", a[2], "v")
            if not v > 0:
                err("firgauss", "v واریانس مثبت است")
            n = max(1, int(np.ceil(np.sqrt(12 * v / k + 1))))
            b = np.array([1.0])
            for _ in range(k):
                b = np.convolve(b, np.ones(n) / n)
            return multi_out(it, [row(b), np.array([[float(n)]])])
        err("firgauss", "b = firgauss(k,n)")

    # -------------------------------------------------- D10 CLS
    def sym_basis(n, w):
        """Amplitude basis of a symmetric (linear-phase) FIR:
        A(w) = Phi @ c, c the half-tap parameters."""
        if n % 2 == 0:
            ks = np.arange(n // 2 + 1)
            phi = np.cos(np.outer(w, ks))
            phi[:, 1:] *= 2
            return phi
        ks = np.arange((n + 1) // 2) + 0.5
        return 2 * np.cos(np.outer(w, ks))

    def sym_taps(n, c):
        if n % 2 == 0:
            b = np.zeros(n + 1)
            mid = n // 2
            b[mid] = c[0]
            for k in range(1, n // 2 + 1):
                b[mid - k] = b[mid + k] = c[k]
            return b
        half = np.asarray(c)[::-1]
        return np.concatenate([half, half[::-1]])

    def cls_design(name, n, bands):
        """Constrained least squares on a frequency grid:
        minimise the weighted squared integral error against
        the piecewise-constant amplitude, subject to the
        per-band upper/lower bounds.  bands is a list of
        (f0, f1, amp, lo, up, weight) with f normalised to
        Nyquist.  A shrinking exclusion zone around interior
        band edges (where the desired response jumps and no
        finite filter can meet both bounds) is widened until
        the QP is feasible, as in the documented multiple
        exchange behaviour."""
        from scipy.optimize import LinearConstraint, minimize
        best = None
        for ex_mult in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0):
            ex = ex_mult / (n + 1)
            ws, ds, los, ups, wts = [], [], [], [], []
            for f0, f1, amp, lo, up, wt in bands:
                g0 = f0 + (ex if f0 > 0 else 0.0)
                g1 = f1 - (ex if f1 < 1 else 0.0)
                if g1 <= g0:
                    g0, g1 = f0, f1
                m = max(32, int(8 * (n + 1) * (g1 - g0)))
                g = np.linspace(g0, g1, m)
                ws.append(g * np.pi)
                ds.append(np.full(m, amp))
                los.append(np.full(m, lo))
                ups.append(np.full(m, up))
                wts.append(np.full(
                    m, wt * np.sqrt((g1 - g0) / m)))
            w = np.concatenate(ws)
            d = np.concatenate(ds)
            lo = np.concatenate(los)
            up = np.concatenate(ups)
            wt = np.concatenate(wts)
            phi = sym_basis(n, w)
            pw = phi * wt[:, None]
            gram = pw.T @ pw
            q = -(pw.T @ (d * wt))
            c0, *_ = np.linalg.lstsq(pw, d * wt, rcond=None)
            res = minimize(
                lambda c: 0.5 * c @ gram @ c + q @ c, c0,
                jac=lambda c: gram @ c + q,
                constraints=[LinearConstraint(phi, lo, up)],
                method="SLSQP",
                options={"ftol": 1e-14, "maxiter": 300})
            resp = phi @ res.x
            viol = float(np.max(np.maximum(lo - resp,
                                           resp - up)))
            if best is None or viol < best[0]:
                best = (viol, res.x)
            if res.success and viol <= 1e-9:
                return sym_taps(n, res.x)
        return sym_taps(n, best[1])

    def b_fircls(it, a):
        if len(a) not in (5, 6):
            err("fircls", "b = fircls(n,f,amp,up,lo)")
        if len(a) == 6:
            t = text_of(a[5])
            if t is None or t.strip().lower() not in \
                    ("plots", "design"):
                err("fircls", "گزینه فقط 'plots' است")
        n = scalar_int("fircls", a[0], "n", 1)
        f = real_vec("fircls", a[1], "f")
        amp = real_vec("fircls", a[2], "amp")
        up = real_vec("fircls", a[3], "up")
        lo = real_vec("fircls", a[4], "lo")
        if len(f) < 2 or f[0] != 0 or f[-1] != 1 \
                or np.any(np.diff(f) <= 0):
            err("fircls", "f از 0 تا 1 صعودی است")
        if not (len(amp) == len(up) == len(lo)
                == len(f) - 1):
            err("fircls", "amp و up و lo طول length(f)-1 "
                          "می‌خواهند")
        if np.any(up < lo):
            err("fircls", "up از lo کمتر نیست")
        if n % 2 == 1 and amp[-1] != 0:
            n += 1  # passband at Nyquist needs even order
        bands = [(f[i], f[i + 1], amp[i], lo[i], up[i], 1.0)
                 for i in range(len(amp))]
        return row(cls_design("fircls", n, bands))

    def b_fircls1(it, a):
        if len(a) < 4:
            err("fircls1", "b = fircls1(n,wo,dp,ds)")
        n = scalar_int("fircls1", a[0], "n", 1)
        wo = scalar("fircls1", a[1], "wo")
        dp = scalar("fircls1", a[2], "dp")
        ds = scalar("fircls1", a[3], "ds")
        if not 0 < wo < 1:
            err("fircls1", "wo میان 0 و 1 است")
        if dp <= 0 or ds <= 0:
            err("fircls1", "dp و ds مثبت‌اند")
        rest = list(a[4:])
        high = False
        wt_freq = None
        wp = ws = None
        k_ratio = 1.0
        nums = []
        for v in rest:
            t = text_of(v)
            if t is not None:
                low = t.strip().lower()
                if low == "high":
                    high = True
                elif low in ("plots", "design"):
                    pass
                else:
                    err("fircls1", f"گزینهٔ ناشناخته {t!r}")
            else:
                nums.append(scalar("fircls1", v, "پارامتر"))
        if len(nums) == 1:
            wt_freq = nums[0]
            if not 0 < wt_freq < 1:
                err("fircls1", "wt میان 0 و 1 است")
        elif len(nums) == 3:
            wp, ws, k_ratio = nums
            if not (0 < wp < 1 and 0 < ws < 1 and k_ratio > 0):
                err("fircls1", "wp و ws میان 0 و 1 و k مثبت است")
        elif nums:
            err("fircls1", "wt یا wp,ws,k می‌خواهد")
        if high and n % 2 == 1:
            n += 1  # documented even order for highpass
        # constraint bands around the cutoff; wt moves the
        # guaranteed edge, wp/ws/k set the L2 weighting
        if wt_freq is None:
            pass_edge, stop_edge = wo, wo
        elif high:
            pass_edge, stop_edge = max(wo, wt_freq), wo
        else:
            pass_edge, stop_edge = wo, max(wo, wt_freq) \
                if wt_freq > wo else wo
            if wt_freq < wo:
                pass_edge = wt_freq
        w_pass, w_stop = 1.0, 1.0
        if wp is not None:
            w_stop = k_ratio
            if high:
                stop_edge, pass_edge = wp, ws
            else:
                pass_edge, stop_edge = wp, ws
        if high:
            bands = [(0.0, stop_edge, 0.0, -ds, ds, w_stop),
                     (pass_edge, 1.0, 1.0, 1 - dp, 1 + dp,
                      w_pass)]
        else:
            bands = [(0.0, pass_edge, 1.0, 1 - dp, 1 + dp,
                      w_pass),
                     (stop_edge, 1.0, 0.0, -ds, ds, w_stop)]
        return row(cls_design("fircls1", n, bands))

    # -------------------------------------------------- D10 cfirpm
    def lawson(phi, desired, band_w, real_params):
        """Lawson iteratively reweighted least squares for
        the Chebyshev (equiripple) fit min max band_w*|err|.
        phi maps parameters to the complex response on the
        grid; real_params stacks real/imag equations."""
        w = np.asarray(band_w, dtype=float).copy()
        c = None
        err = None
        for _ in range(80):
            sw = np.sqrt(w)
            mat = phi * sw[:, None]
            rhs = desired * sw
            if real_params:
                mat = np.vstack([mat.real, mat.imag])
                rhs = np.concatenate([rhs.real, rhs.imag])
            c, *_ = np.linalg.lstsq(mat, rhs, rcond=None)
            err = np.abs(phi @ c - desired)
            weighted = band_w * err
            delta = float(np.max(weighted)) \
                if len(weighted) else 0.0
            if delta == 0:
                break
            w = w * np.maximum(err, 1e-12)
            w = w / np.mean(w)
        return c, err

    def b_cfirpm(it, a):
        if len(a) < 3:
            err("cfirpm", "b = cfirpm(n,f,a) یا "
                          "cfirpm(n,f,@fresp)")
        n = scalar_int("cfirpm", a[0], "n", 1)
        f = real_vec("cfirpm", a[1], "f")
        if len(f) % 2 or len(f) < 2 or np.any(f < -1) \
                or np.any(f > 1) or np.any(np.diff(f) <= 0):
            err("cfirpm", "f جفت لبه‌های باند صعودی در "
                          "[-1,1] است")
        nb = len(f) // 2
        delay = 0.0
        sym = None
        kind = "multiband"
        amp_edges = None
        fs_diff = 1.0
        spec = a[2]
        rest = list(a[3:])

        def handle_name(v):
            return getattr(v, "name", None)

        if isinstance(spec, CellArray):
            cells = [spec.data[0][j]
                     for j in range(spec.shape[1])]
            if not cells or handle_name(cells[0]) is None:
                err("cfirpm", "سلول {@fresp,...} می‌خواهد")
            kind = handle_name(cells[0]).lower()
            params = cells[1:]
            if kind == "multiband":
                if not params:
                    err("cfirpm", "{@multiband,a} می‌خواهد")
                amp_edges = vec("cfirpm", params[0], "a")
                if len(params) > 1:
                    delay = scalar("cfirpm", params[1], "d")
            elif kind == "differentiator":
                if params:
                    fs_diff = scalar("cfirpm", params[0], "fs")
                if len(params) > 1:
                    delay = scalar("cfirpm", params[1], "d")
            elif kind in ("lowpass", "highpass", "allpass",
                          "bandpass", "bandstop", "hilbfilt"):
                if params:
                    delay = scalar("cfirpm", params[0], "d")
            else:
                err("cfirpm", f"fresp ناشناخته {kind!r}")
        elif handle_name(spec) is not None:
            kind = handle_name(spec).lower()
            if kind not in ("lowpass", "highpass", "allpass",
                            "bandpass", "bandstop",
                            "hilbfilt", "differentiator"):
                err("cfirpm", f"fresp ناشناخته {kind!r}")
        elif arr(spec) is not None:
            amp_edges = vec("cfirpm", spec, "a")
        else:
            err("cfirpm", "a یا @fresp می‌خواهد")
        if amp_edges is not None and len(amp_edges) != len(f):
            err("cfirpm", "a هم‌طول f است")
        weights = np.ones(nb)
        for v in rest:
            t = text_of(v)
            if t is not None:
                low = t.strip().lower()
                if low in ("even", "odd", "none"):
                    sym = low
                elif low in ("skip_stage2", "debug"):
                    pass
                else:
                    err("cfirpm", f"گزینهٔ ناشناخته {t!r}")
            elif isinstance(v, CellArray):
                pass  # {lgrid}: grid density, grid is dense
            elif is_vec(v):
                weights = real_vec("cfirpm", v, "w")
                if len(weights) != nb or np.any(weights <= 0):
                    err("cfirpm", "w مثبت و طولش شمار باندها "
                                  "است")
            else:
                err("cfirpm", "w یا sym می‌خواهد")
        if sym is None:
            sym = "odd" if kind in ("hilbfilt",
                                    "differentiator") \
                else "even"
        # desired amplitude on a dense grid per band
        grids, desired_amp, band_w = [], [], []
        for i in range(nb):
            f0, f1 = f[2 * i], f[2 * i + 1]
            m = max(64, int(24 * (n + 1) * (f1 - f0)))
            g = np.linspace(f0, f1, m)
            grids.append(g)
            if amp_edges is not None:
                a0, a1 = amp_edges[2 * i], amp_edges[2 * i + 1]
                amp = a0 + (a1 - a0) * (g - f0) / (f1 - f0) \
                    if f1 > f0 else np.full(m, a0)
            elif kind == "lowpass":
                amp = np.full(m, 1.0 if i == 0 else 0.0)
            elif kind == "highpass":
                amp = np.full(m, 1.0 if i == nb - 1 else 0.0)
            elif kind == "allpass":
                amp = np.ones(m)
            elif kind == "bandpass":
                amp = np.full(m, 0.0 if i in (0, nb - 1)
                              else 1.0)
            elif kind == "bandstop":
                amp = np.full(m, 1.0 if i in (0, nb - 1)
                              else 0.0)
            elif kind == "hilbfilt":
                amp = -1j * np.sign(g)
            else:  # differentiator
                amp = 1j * np.pi * g * fs_diff
            desired_amp.append(np.asarray(amp, dtype=complex))
            bw = np.full(m, weights[i])
            if kind == "differentiator":
                bw = bw / np.maximum(np.abs(g), 1e-3)
                bw = bw / np.max(bw) * weights[i]
            band_w.append(bw)
        gf = np.concatenate(grids)
        w_rad = gf * np.pi
        amp_all = np.concatenate(desired_amp)
        band_w = np.concatenate(band_w)
        desired = amp_all * np.exp(
            -1j * w_rad * (n / 2 + delay))
        complex_taps = (bool(np.any(np.imag(amp_all) != 0))
                        and kind == "multiband") \
            or sym == "none"
        if sym == "even" and delay == 0 and not complex_taps:
            phi = sym_basis(n, w_rad).astype(complex)
            c, errv = lawson(phi, amp_all, band_w, False)
            b = sym_taps(n, np.real(c)) \
                if np.all(np.imag(c) == 0) else \
                sym_taps(n, c)
            resp = phi @ c * np.exp(-1j * w_rad * n / 2)
        elif sym == "odd" and delay == 0:
            half = (n + 1) // 2
            ks = np.arange(half)
            phi = (np.exp(-1j * np.outer(w_rad, ks))
                   - np.exp(-1j * np.outer(w_rad, n - ks)))
            c, errv = lawson(phi, desired, band_w, True)
            b = np.zeros(n + 1)
            b[:half] = c
            b[n - ks] = -c
            if n % 2 == 0:
                b[n // 2] = 0.0
            resp = phi @ c
        else:
            ks = np.arange(n + 1)
            phi = np.exp(-1j * np.outer(w_rad, ks))
            c, errv = lawson(phi, desired, band_w,
                             not complex_taps)
            b = c
            resp = phi @ c
        delta = float(np.max(band_w * errv)) if len(errv) \
            else 0.0
        opt = StructArray(
            ["fgrid", "des", "wts", "H", "error"],
            [[{"fgrid": col(gf), "des": col(desired),
               "wts": col(band_w), "H": col(resp),
               "error": col(resp - desired)}]])
        return multi_out(it, [row(np.asarray(b)),
                              np.array([[delta]]), opt])

    # -------------------------------------------------- D10 designfilt
    def make_digital_filter(num, den, g, sample_rate):
        num = np.asarray(num, dtype=float)
        den = np.asarray(den, dtype=float)
        if num.ndim == 2 and num.shape[1] == 6 \
                and num.shape[0] >= 2:
            coeff = num.copy()
        else:
            width = max(num.size, den.size)
            coeff = np.zeros((2, width))
            coeff[0, :num.size] = num.ravel()
            coeff[1, :den.size] = den.ravel()
            num = row(num.ravel())
            den = row(den.ravel())
        fields = {
            "TarazKind": "digitalFilter",
            "Numerator": num,
            "Denominator": den,
            "Coefficients": coeff,
            "ScaleValues": np.array([[float(g)]]),
            "SampleRate": sample_rate,
            "NormalizedFrequency": logical_scalar(
                isinstance(sample_rate, str)),
        }
        return StructArray(list(fields.keys()), [[fields]])

    def b_designfilt(it, a):
        if len(a) == 1 and is_digital_filter(a[0]):
            return a[0]  # edit form: no assistant headless
        if not a or text_of(a[0]) is None:
            err("designfilt",
                "d = designfilt(resp,Name,Value)")
        resp = text_of(a[0]).strip().lower()
        shapes = ("lowpass", "highpass", "bandpass",
                  "bandstop")
        shape = kind = None
        for s in shapes:
            if resp == s + "fir":
                shape, kind = s, "fir"
            elif resp == s + "iir":
                shape, kind = s, "iir"
        if shape is None:
            err("designfilt", f"resp ناشناخته {resp!r}")
        allowed = ["FilterOrder", "PassbandFrequency",
                   "StopbandFrequency", "PassbandFrequency1",
                   "PassbandFrequency2", "StopbandFrequency1",
                   "StopbandFrequency2", "CutoffFrequency",
                   "CutoffFrequency1", "CutoffFrequency2",
                   "HalfPowerFrequency", "HalfPowerFrequency1",
                   "HalfPowerFrequency2", "PassbandRipple",
                   "StopbandAttenuation", "DesignMethod",
                   "SampleRate", "Window", "ScalePassband",
                   "PassbandWeight", "StopbandWeight",
                   "MinOrder", "PassbandOffset"]
        opts = name_value("designfilt", list(a[1:]), allowed) \
            if len(a) > 1 else {}

        def opt_num(key, default=None):
            if key not in opts:
                return default
            return scalar("designfilt", opts[key], key)

        def opt_text(key, default=None):
            if key not in opts:
                return default
            t = text_of(opts[key])
            if t is None:
                err("designfilt", f"{key} متنی است")
            return t.strip().lower()

        sample_rate = opt_num("SampleRate")
        sr_out = sample_rate if sample_rate else "normalized"
        scale_f = 2.0 / sample_rate if sample_rate else 1.0

        def freq(key, default=None):
            v = opt_num(key, default)
            return None if v is None else v * scale_f

        order = opt_num("FilterOrder")
        if order is not None:
            if order != int(order) or order < 1:
                err("designfilt", "FilterOrder صحیح مثبت است")
            order = int(order)
        ripple = opt_num("PassbandRipple")
        atten = opt_num("StopbandAttenuation")
        method = opt_text("DesignMethod")
        from scipy import signal as _sg

        if kind == "fir":
            fpass = [freq("PassbandFrequency1"),
                     freq("PassbandFrequency2")]
            fstop = [freq("StopbandFrequency1"),
                     freq("StopbandFrequency2")]
            if fpass[0] is None:
                fpass = [freq("PassbandFrequency")]
            if fstop[0] is None:
                fstop = [freq("StopbandFrequency")]
            cutoff = [freq("CutoffFrequency1"),
                      freq("CutoffFrequency2")]
            if cutoff[0] is None:
                cutoff = [freq("CutoffFrequency")]
            if cutoff[0] is None:
                cutoff = [freq("HalfPowerFrequency1"),
                          freq("HalfPowerFrequency2")]
                if cutoff[0] is None:
                    cutoff = [freq("HalfPowerFrequency")]
            cutoff = [c for c in cutoff if c is not None]
            if fpass[0] is not None and fstop[0] is not None:
                # band edges in firpm form
                if shape == "lowpass":
                    bands = [0, fpass[0], fstop[0], 1]
                    amps = [1, 1, 0, 0]
                    dev = [ripple, atten]
                elif shape == "highpass":
                    bands = [0, fstop[0], fpass[0], 1]
                    amps = [0, 0, 1, 1]
                    dev = [atten, ripple]
                elif shape == "bandpass":
                    bands = [0, fstop[0], fpass[0], fpass[1],
                             fstop[1], 1]
                    amps = [0, 0, 1, 1, 0, 0]
                    dev = [atten, ripple, atten]
                else:
                    bands = [0, fpass[0], fstop[0], fstop[1],
                             fpass[1], 1]
                    amps = [1, 1, 0, 0, 1, 1]
                    dev = [ripple, atten, ripple]
                if any(v is None for v in bands):
                    err("designfilt",
                        "فرکانس‌های گذر و توقف کامل می‌خواهند")
                method = method or "equiripple"
                if order is None:
                    if ripple is None or atten is None:
                        err("designfilt",
                            "بی FilterOrder، PassbandRipple و "
                            "StopbandAttenuation لازم است")
                    # transition width in cycles/sample
                    df = min(abs(fstop[0] - fpass[0]),
                             abs(fstop[-1] - fpass[-1])) / 2
                    if method == "kaiserwin":
                        order = int(np.ceil(
                            (atten - 7.95)
                            / (14.36 * max(df, 1e-6))))
                    else:
                        dp = (10 ** (ripple / 20) - 1) \
                            / (10 ** (ripple / 20) + 1)
                        ds = 10 ** (-atten / 20)
                        order = int(np.ceil(
                            (-10 * np.log10(dp * ds) - 13)
                            / (14.6 * max(df, 1e-6))))
                    order = max(order, 4)
                if shape in ("highpass", "bandstop") \
                        and order % 2 == 1:
                    order += 1
                if method == "equiripple":
                    wts = None
                    if ripple is not None and atten is not None:
                        dp = (10 ** (ripple / 20) - 1) \
                            / (10 ** (ripple / 20) + 1)
                        ds = 10 ** (-atten / 20)
                        devs = [dp if d is ripple else ds
                                for d in dev]
                        wts = [max(devs) / d for d in devs]
                    b = _sg.remez(order + 1,
                                  np.asarray(bands) / 2,
                                  amps[::2], weight=wts, fs=1.0)
                elif method in ("ls", "leastsquares"):
                    b = _sg.firls(order + 1, bands, amps, fs=2)
                elif method == "kaiserwin":
                    if atten is None:
                        err("designfilt",
                            "kaiserwin به StopbandAttenuation "
                            "نیاز دارد")
                    beta = _sg.kaiser_beta(atten)
                    fc = [(bands[1] + bands[2]) / 2] \
                        if shape in ("lowpass", "highpass") \
                        else [(bands[1] + bands[2]) / 2,
                              (bands[3] + bands[4]) / 2]
                    b = _sg.firwin(order + 1, fc,
                                   window=("kaiser", beta),
                                   pass_zero=shape in
                                   ("lowpass", "bandstop"))
                elif method == "cls":
                    if ripple is None or atten is None:
                        err("designfilt",
                            "cls به PassbandRipple و "
                            "StopbandAttenuation نیاز دارد")
                    dp = (10 ** (ripple / 20) - 1) \
                        / (10 ** (ripple / 20) + 1)
                    ds = 10 ** (-atten / 20)
                    cls_bands = []
                    for i in range(len(bands) // 2):
                        amp = amps[2 * i]
                        bound = dp if amp else ds
                        cls_bands.append(
                            (bands[2 * i], bands[2 * i + 1],
                             float(amp), amp - bound,
                             amp + bound, 1.0))
                    b = cls_design("designfilt", order,
                                   cls_bands)
                else:
                    err("designfilt",
                        f"DesignMethod ناشناخته {method!r}")
                return make_digital_filter(b, [1.0], 1.0,
                                           sr_out)
            if cutoff and order is not None:
                window = "hamming"
                if "Window" in opts:
                    t = text_of(opts["Window"])
                    if t is not None:
                        window = t.strip().lower()
                    else:
                        window = real_vec(
                            "designfilt", opts["Window"],
                            "Window")
                scale_pass = True
                if "ScalePassband" in opts:
                    v = opts["ScalePassband"]
                    t = text_of(v)
                    scale_pass = not (
                        t is not None
                        and t.strip().lower() == "false") \
                        and bool(np.asarray(
                            num("designfilt", v,
                                "ScalePassband")).ravel()[0]) \
                        if t is None else scale_pass
                if shape in ("highpass", "bandstop") \
                        and order % 2 == 1:
                    order += 1
                b = _sg.firwin(order + 1, cutoff, window=window,
                               pass_zero=shape in
                               ("lowpass", "bandstop"),
                               scale=scale_pass)
                return make_digital_filter(b, [1.0], 1.0,
                                           sr_out)
            err("designfilt",
                "مشخصات FIR کامل نیست: FilterOrder با "
                "CutoffFrequency، یا PassbandFrequency و "
                "StopbandFrequency")
        # IIR
        method = method or "butter"
        if method not in ("butter", "cheby1", "cheby2",
                          "ellip", "bessel"):
            err("designfilt",
                f"DesignMethod ناشناخته {method!r}")
        btype = {"lowpass": "low", "highpass": "high",
                 "bandpass": "bandpass",
                 "bandstop": "bandstop"}[shape]
        half = [freq("HalfPowerFrequency1"),
                freq("HalfPowerFrequency2")]
        if half[0] is None:
            half = [freq("HalfPowerFrequency")]
        if half[0] is None:
            half = [freq("CutoffFrequency1"),
                    freq("CutoffFrequency2")]
            if half[0] is None:
                half = [freq("CutoffFrequency")]
        half = [h for h in half if h is not None]
        wn = None
        if order is not None and half:
            wn = half[0] if len(half) == 1 else half
        else:
            fpass = [freq("PassbandFrequency1"),
                     freq("PassbandFrequency2")]
            fstop = [freq("StopbandFrequency1"),
                     freq("StopbandFrequency2")]
            if fpass[0] is None:
                fpass = [freq("PassbandFrequency")]
            if fstop[0] is None:
                fstop = [freq("StopbandFrequency")]
            if fpass[0] is None or fstop[0] is None \
                    or ripple is None or atten is None:
                err("designfilt",
                    "مشخصات IIR کامل نیست: FilterOrder با "
                    "HalfPowerFrequency، یا فرکانس‌های گذر و "
                    "توقف با PassbandRipple و "
                    "StopbandAttenuation")
            wp = fpass[0] if len(fpass) == 1 \
                or fpass[1] is None else fpass
            ws = fstop[0] if len(fstop) == 1 \
                or fstop[1] is None else fstop
            ord_fn = {"butter": _sg.buttord,
                      "cheby1": _sg.cheb1ord,
                      "cheby2": _sg.cheb2ord,
                      "ellip": _sg.ellipord,
                      "bessel": _sg.buttord}[method]
            est_order, wn = ord_fn(wp, ws, ripple, atten,
                                   fs=2.0)
            if order is None:
                order = int(est_order)
        if method == "butter":
            sos = _sg.butter(order, wn, btype=btype,
                             output="sos")
        elif method == "cheby1":
            if ripple is None:
                err("designfilt",
                    "cheby1 به PassbandRipple نیاز دارد")
            sos = _sg.cheby1(order, ripple, wn, btype=btype,
                             output="sos")
        elif method == "cheby2":
            if atten is None:
                err("designfilt",
                    "cheby2 به StopbandAttenuation نیاز دارد")
            sos = _sg.cheby2(order, atten, wn, btype=btype,
                             output="sos")
        elif method == "ellip":
            if ripple is None or atten is None:
                err("designfilt",
                    "ellip به PassbandRipple و "
                    "StopbandAttenuation نیاز دارد")
            sos = _sg.ellip(order, ripple, atten, wn,
                            btype=btype, output="sos")
        else:
            sos = _sg.bessel(order, wn, btype=btype,
                             norm="delay", output="sos")
        sos = np.asarray(sos, dtype=float)
        if sos.shape[0] == 1:
            sos = np.vstack([sos, [1, 0, 0, 1, 0, 0]])
        return make_digital_filter(sos, [1.0], 1.0, sr_out)

    HANDLERS = {
        "freqz": h_freqz, "grpdelay": h_grpdelay,
        "impz": h_impz, "stepz": h_stepz,
        "isstable": h_isstable, "tf2sos": h_tf2sos,
        "resample": h_resample, "interp": h_interp,
        "intfilt": h_intfilt, "upfirdn": h_upfirdn,
        "fir1": h_fir1, "fir2": h_fir2, "filter": h_filter,
        "decimate": h_decimate, "sosfiltfilt": h_sosfiltfilt,
        "tfestimate": h_tfestimate, "pyulear": h_pyulear,
        "periodogram": h_periodogram, "filtfilt": h_filtfilt,
        "filtord": h_filtord,
    }

    _ORIG = {}

    def _ORIG_CALL(it, name, args, requested):
        return _ORIG["call_named"](it, name, args, requested)

    def install_patches():
        if getattr(_mr, "_compat1119_installed", False):
            return
        _mr._compat1119_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

        def guarded(self, name):
            return name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            handler = HANDLERS.get(name)
            if handler is not None and guarded(self, name):
                out = handler(self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    install_patches()

    entries = {
        "buttap": (make_ap("buttap", "buttap", 0),
                   "buttap(n) نمونهٔ آنالوگ باترورث: [z,p,k] = buttap(n)",
                   (-1, 3), CAT),
        "cheb1ap": (make_ap("cheb1ap", "cheb1ap", 1),
                    "cheb1ap(n,Rp) نمونهٔ آنالوگ چبیشف نوع ۱",
                    (-1, 3), CAT),
        "cheb2ap": (make_ap("cheb2ap", "cheb2ap", 1),
                    "cheb2ap(n,Rs) نمونهٔ آنالوگ چبیشف نوع ۲",
                    (-1, 3), CAT),
        "ellipap": (make_ap("ellipap", "ellipap", 2),
                    "ellipap(n,Rp,Rs) نمونهٔ آنالوگ بیضوی",
                    (-1, 3), CAT),
        "lp2lp": (make_lp("lp2lp", "lp2lp", "lp2lp_zpk", 1),
                  "lp2lp(b,a,Wo) تبدیل پایین‌گذر آنالوگ به پایین‌گذر",
                  (-1, 3), CAT),
        "lp2hp": (make_lp("lp2hp", "lp2hp", "lp2hp_zpk", 1),
                  "lp2hp(b,a,Wo) تبدیل پایین‌گذر آنالوگ به بالاگذر",
                  (-1, 3), CAT),
        "lp2bp": (make_lp("lp2bp", "lp2bp", "lp2bp_zpk", 2),
                  "lp2bp(b,a,Wo,Bw) تبدیل پایین‌گذر به میان‌گذر",
                  (-1, 3), CAT),
        "lp2bs": (make_lp("lp2bs", "lp2bs", "lp2bs_zpk", 2),
                  "lp2bs(b,a,Wo,Bw) تبدیل پایین‌گذر به میان‌نگذر",
                  (-1, 3), CAT),
        "prony": (b_prony, "[b,a] = prony(h,nb,na) روش پرونی",
                  (-1, 2), CAT),
        "stmcb": (b_stmcb,
                  "[b,a] = stmcb(h,nb,na) تکرار استیگلیتز-مک‌براید",
                  (-1, 2), CAT),
        "impinvar": (b_impinvar,
                     "[bz,az] = impinvar(b,a,fs) ناوردایی ضربه",
                     (-1, 2), CAT),
        "tf2latc": (b_tf2latc,
                    "[k,v] = tf2latc(b,a) صورت شبکه‌ای/نردبانی",
                    (-1, 2), CAT),
        "latc2tf": (b_latc2tf,
                    "[b,a] = latc2tf(k,v) از شبکه‌ای به تابع تبدیل",
                    (-1, 2), CAT),
        "schurrc": (b_schurrc,
                    "[k,e] = schurrc(r) ضرایب بازتاب از خودهمبستگی",
                    (-1, 2), CAT),
        "durbin": (b_durbin,
                   "[a,e,k] = durbin(r,n) بازگشت لوینسون-دوربین",
                   (-1, 3), CAT),
        "zerophase": (b_zerophase,
                      "[hr,w] = zerophase(b,a,n) پاسخ فاز صفر",
                      (-1, 2), CAT),
        "impzlength": (b_impzlength,
                       "len = impzlength(b,a) طول مؤثر پاسخ ضربه",
                       (-1, 1), CAT),
        "iirnotch": (b_iirnotch,
                     "[b,a] = iirnotch(wo,bw) فیلتر شکافی آی‌آی‌آر",
                     (-1, 2), CAT),
        "iirpeak": (b_iirpeak,
                    "[b,a] = iirpeak(wo,bw) فیلتر قله‌ای آی‌آی‌آر",
                    (-1, 2), CAT),
        "iircomb": (b_iircomb,
                    "[b,a] = iircomb(n,bw,type) فیلتر شانه‌ای",
                    (-1, 2), CAT),
        "firgauss": (b_firgauss,
                     "b = firgauss(k,n) فیلتر گاوسی از آبشار جعبه‌ای",
                     (-1, 2), CAT),
        "cfirpm": (b_cfirpm,
                   "b = cfirpm(n,f,a) طراحی FIR هم‌موج مختلط و "
                   "غیرخطی‌فاز؛ [b,delta,opt] = cfirpm(n,f,"
                   "{@multiband,a},w,sym)",
                   (-1, 3), CAT),
        "fircls": (b_fircls,
                   "b = fircls(n,f,amp,up,lo) طراحی FIR چندباندی "
                   "کمترین مربعات مقید",
                   (-1, 1), CAT),
        "fircls1": (b_fircls1,
                    "b = fircls1(n,wo,dp,ds) طراحی FIR پایین‌گذر "
                    "کمترین مربعات مقید؛ 'high' برای بالاگذر",
                    (-1, 1), CAT),
        "designfilt": (b_designfilt,
                       "d = designfilt(resp,Name,Value) طراحی "
                       "فیلتر دیجیتال؛ resp چون 'lowpassfir' و "
                       "'lowpassiir'",
                       (-1, 1), CAT),
    }
    
    _EXAMPLES = {
        'buttap': '[z,p,k]=buttap(2);',
        'cfirpm': 'b=cfirpm(10,[0 0.4 0.6 1],[1 1 0 0]);',
        'cheb1ap': '[z,p,k]=cheb1ap(2,3);',
        'cheb2ap': '[z,p,k]=cheb2ap(2,20);',
        'designfilt': "d=designfilt('lowpassfir','FilterOrder',10,'CutoffFrequency',0.4);",
        'durbin': 'a=durbin([1 0.5 0.2],2);',
        'ellipap': '[z,p,k]=ellipap(2,3,20);',
        'fircls': 'b=fircls(20,[0 0.4 0.6 1],[1 1 0],[1.02 1.02 0.02],[0.98 0.98 -0.02]);',
        'fircls1': 'b=fircls1(20,0.4,0.02,0.008);',
        'firgauss': 'b=firgauss(2,5);',
        'iircomb': "[b,a]=iircomb(6,0.1,'notch');",
        'iirnotch': '[b,a]=iirnotch(0.5,0.1);',
        'iirpeak': '[b,a]=iirpeak(0.5,0.1);',
        'impinvar': '[b,a]=impinvar([1],[1 1],10);',
        'impzlength': 'n=impzlength([1 0.5],[1 -0.5]);',
        'latc2tf': 'b=latc2tf([0.5 0.25]);',
        'lp2bp': '[b,a]=lp2bp([1],[1 1],1,0.5);',
        'lp2bs': '[b,a]=lp2bs([1],[1 1],1,0.5);',
        'lp2hp': '[b,a]=lp2hp([1],[1 1],1);',
        'lp2lp': '[b,a]=lp2lp([1],[1 1],2);',
        'prony': '[b,a]=prony([1 0.5 0.25 0.125],1,1);',
        'schurrc': 'k=schurrc([1 0.5 0.2]);',
        'stmcb': '[b,a]=stmcb([1 0.5 0.25 0.125],1,1);',
        'tf2latc': 'k=tf2latc([1 0.5],[1 -0.5 0.2]);',
        'zerophase': 'h=zerophase([0.25 0.5 0.25],1,8);',
    }
    entries = {k: (v[0], v[1] + "\nمثال: " + _EXAMPLES[k], v[2], v[3])
               if k in _EXAMPLES else v
               for k, v in entries.items()}
    return entries
