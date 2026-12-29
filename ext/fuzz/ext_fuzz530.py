"""گام ۵۳۰ — هستهٔ Predictive Maintenance Toolbox (لاین ۲).

خانوادهٔ برگزیده، هستهٔ نگهداری پیش‌بینانه، در لاین فازینگ
دست نخورده بود: هیچ گزارش fuzz آن را ندارد و نه نام
bearingFaultBands و gearMeshFaultBands و faultBands و
faultBandMetrics و gearConditionMetrics و
phaseSpaceReconstruction و approximateEntropy و
correlationDimension و lyapunovExponent هیچ‌یک builtin
نبودند. قرارداد و پیش‌فرض هر نام پیش از ساخت از صفحه‌های
رسمی MathWorks خوانده شد: باندهای یاتاقان با Width پیش‌فرض
ده درصد FR و Harmonics پیش‌فرض 1 و Sidebands پیش‌فرض 0 و
Domain پیش‌فرض 'frequency' و فرکانس‌های Fo و Fi و Fb و Fc
از بخش Algorithms؛ باندهای چرخ‌دنده با Fi و Fo و Fa و Fm؛
faultBands با Width پیش‌فرض پنج درصد F0 و F1 پیش‌فرض ده
درصد F0 و Type پیش‌فرض 'additive'؛ faultBandMetrics با
سه سنجهٔ PeakAmplitude و PeakFrequency و BandPower برای
هر باند و TotalBandPower؛ gearConditionMetrics با نه سنجهٔ
RMS و Kurtosis و CrestFactor و FM4 و M6A و M8A و FM0 و
EnergyRatio و NA4 و NaN برای سیگنال غایب؛
phaseSpaceReconstruction با HistogramBins پیش‌فرض 10 و
MaxLag پیش‌فرض 10 و PercentFalseNeighbors پیش‌فرض 0.1 و
DistanceThreshold پیش‌فرض 10 و MaxDim پیش‌فرض 5؛
approximateEntropy با Radius پیش‌فرض 0.2*std(X)؛
correlationDimension با Dimension پیش‌فرض 2 و Lag پیش‌فرض
1 و MaxRadius پیش‌فرض 0.2*sqrt(trace(cov(X))) و MinRadius
پیش‌فرض MaxRadius/1000 و NumPoints پیش‌فرض 10؛
lyapunovExponent با Dimension پیش‌فرض 2 و Lag پیش‌فرض 1 و
ExpansionRange پیش‌فرض [1 5] و MinSeparation پیش‌فرض
ceil(fs/max(meanfreq(X,fs))). شاهد فازینگ بذردار در
test_fuzz530.py و گزارش fuzz530-fa.md است؛ ثبت با glob
خودکار ext_*.py است و mr.py دست نخورده است و هیچ نام
موجودی override نمی‌شود.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    TableArray = H["TableArray"]
    cat = "نگهداری پیش‌بینانه"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def arr_of(name, v, what="ورودی"):
        if text_of(v) is not None:
            err(name, f"{what} عددی باشد، نه رشته")
        a = as_array(v)
        if not isinstance(a, np.ndarray) or a.ndim != 2:
            err(name, f"{what} ماتریس عددی باشد")
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(name, f"{what} حقیقی باشد")
            a = a.real
        return a.astype(float)

    def scalar(name, v, what):
        a = arr_of(name, v, what)
        if a.size != 1 or not math.isfinite(a.ravel()[0]):
            err(name, f"{what} اسکالر متناهی باشد")
        return float(a.ravel()[0])

    def pos_scalar(name, v, what):
        x = scalar(name, v, what)
        if x <= 0:
            err(name, f"{what} مثبت باشد")
        return x

    def pos_int(name, v, what):
        x = scalar(name, v, what)
        if x != int(x) or x < 1:
            err(name, f"{what} صحیح مثبت باشد")
        return int(x)

    def int_vec(name, v, what, lo):
        a = arr_of(name, v, what).ravel()
        if a.size == 0 or np.any(~np.isfinite(a)) or \
                np.any(a != np.round(a)) or np.any(a < lo):
            err(name, f"{what} بردار صحیح >= {lo} باشد")
        return [int(x) for x in a]

    def nv_pairs(name, args, allowed):
        if len(args) % 2:
            err(name, "آرگومان‌ها جفت نام-مقدار باشند")
        out = {}
        for i in range(0, len(args), 2):
            key = text_of(args[i])
            if key is None:
                err(name, "نام گزینه رشته باشد")
            match = next((f for f in allowed
                          if f.lower() == key.strip().lower()),
                         None)
            if match is None:
                err(name, f"گزینهٔ '{key}' مستند نیست؛ "
                    f"گزینه‌ها: {', '.join(allowed)}")
            out[match] = args[i + 1]
        return out

    def text_opt(name, opts, key, allowed, default):
        if key not in opts:
            return default
        t = text_of(opts[key])
        if t is None or t.strip().lower() not in allowed:
            err(name, f"{key} یکی از {allowed} باشد")
        return t.strip().lower()

    def logical_opt(name, opts, key, default=False):
        if key not in opts:
            return default
        v = opts[key]
        t = text_of(v)
        if t is not None:
            if t.strip().lower() in ("true", "1"):
                return True
            if t.strip().lower() in ("false", "0"):
                return False
            err(name, f"{key} منطقی باشد")
        a = arr_of(name, v, key)
        if a.size != 1:
            err(name, f"{key} منطقی اسکالر باشد")
        return bool(a.ravel()[0] != 0)

    def struct_of(pairs):
        fields = [k for k, _ in pairs]
        return StructArray(fields, [[dict(pairs)]])

    def labels_cell(labels):
        return CellArray([list(labels)])

    # ---------- fault bands ----------
    def side_offsets(sidebands):
        offs = []
        for k in sidebands:
            if k == 0:
                offs.append(0)
            else:
                offs.extend([-k, k])
        return sorted(set(offs))

    def bands_result(name, rows, width, folding, info_extra):
        """rows: (center, label, group). Returns (FB, info)."""
        kept = []
        for center, label, group in rows:
            if center < 0 and not folding:
                continue
            kept.append((center, label, group))
        if not kept:
            err(name, "هیچ باند مثبتی نماند")
        fb = []
        centers = []
        for center, label, group in kept:
            if center < 0:  # folding
                c = abs(center)
                fb.append([max(0.0, c - width / 2),
                           c + width / 2])
                centers.append(c)
            else:
                fb.append([center - width / 2,
                           center + width / 2])
                centers.append(center)
        info = struct_of(
            [("Centers", np.array([centers], dtype=float)),
             info_extra,
             ("Labels", labels_cell(
                 [r[1] for r in kept]))])
        return np.array(fb, dtype=float), info

    def band_opts(name, opts, width_default):
        harmonics = int_vec(name, opts["Harmonics"],
                            "Harmonics", 1) \
            if "Harmonics" in opts else [1]
        sidebands = int_vec(name, opts["Sidebands"],
                            "Sidebands", 0) \
            if "Sidebands" in opts else [0]
        width = pos_scalar(name, opts["Width"], "Width") \
            if "Width" in opts else width_default
        folding = logical_opt(name, opts, "Folding", False)
        return harmonics, sidebands, width, folding

    def bearing_fault_bands(it, a):
        name = "bearingFaultBands"
        if len(a) < 5:
            err(name, "FB = bearingFaultBands(FR,NB,DB,DP,"
                "beta) می‌خواهد")
        fr = pos_scalar(name, a[0], "FR")
        nb = pos_int(name, a[1], "NB")
        db = pos_scalar(name, a[2], "DB")
        dp = pos_scalar(name, a[3], "DP")
        beta = scalar(name, a[4], "beta")
        if beta < 0:
            err(name, "beta نامنفی باشد")
        opts = nv_pairs(name, a[5:], ["Harmonics",
                        "Sidebands", "Width", "Domain",
                        "Folding"])
        domain = text_opt(name, opts, "Domain",
                          ("frequency", "order"),
                          "frequency")
        scale = 1.0 / fr if domain == "order" else 1.0
        harmonics, sidebands, width, folding = band_opts(
            name, opts, 0.1 * fr * scale)
        r = db / dp * math.cos(math.radians(beta))
        fo = nb / 2 * fr * (1 - r)
        fi = nb / 2 * fr * (1 + r)
        fb_ = dp / (2 * db) * fr * (1 - r ** 2)
        fc = fr / 2 * (1 - r)
        rows = []
        group = 0
        for h in harmonics:
            group += 1
            rows.append((h * fo * scale, f"{h}Fo", group))
            group += 1
            for s in side_offsets(sidebands):
                lab = f"{h}Fi" if s == 0 else \
                    f"{h}Fi{'+' if s > 0 else '-'}"
                if s != 0:
                    lab += f"{abs(s)}Fr"
                rows.append(((h * fi + s * fr) * scale,
                             lab, group))
            group += 1
            for s in side_offsets(sidebands):
                lab = f"{h}Fb" if s == 0 else \
                    f"{h}Fb{'+' if s > 0 else '-'}"
                if s != 0:
                    lab += f"{abs(s)}Fc"
                rows.append(((h * fb_ + s * fc) * scale,
                             lab, group))
            group += 1
            rows.append((h * fc * scale, f"{h}Fc", group))
        fb, info = bands_result(
            name, rows, width, folding,
            ("FaultGroups", np.array(
                [[r[2] for r in rows
                  if r[0] >= 0 or folding]], dtype=float)))
        return multi_out(it, [fb, info])

    def gear_mesh_fault_bands(it, a):
        name = "gearMeshFaultBands"
        if len(a) < 3:
            err(name, "FB = gearMeshFaultBands(FR,Ni,No) "
                "می‌خواهد")
        fr = pos_scalar(name, a[0], "FR")
        ni = pos_int(name, a[1], "Ni")
        no = pos_int(name, a[2], "No")
        opts = nv_pairs(name, a[3:], ["Harmonics",
                        "Sidebands", "Width", "Domain",
                        "Folding"])
        domain = text_opt(name, opts, "Domain",
                          ("frequency", "order"),
                          "frequency")
        scale = 1.0 / fr if domain == "order" else 1.0
        harmonics, sidebands, width, folding = band_opts(
            name, opts, 0.1 * fr * scale)
        fi = fr
        fo = ni / no * fr
        fm = ni * fr
        fa = fm / math.gcd(ni, no)
        rows = []
        group = 0
        for h in harmonics:
            for center, lab in ((h * fi, f"{h}Fi"),
                                (h * fo, f"{h}Fo"),
                                (h * fa, f"{h}Fa")):
                group += 1
                rows.append((center * scale, lab, group))
            for step, tag in ((fi, "Fi"), (fo, "Fo")):
                group += 1
                for s in side_offsets(sidebands):
                    lab = f"{h}Fm" if s == 0 else \
                        f"{h}Fm{'+' if s > 0 else '-'}" \
                        f"{abs(s)}{tag}"
                    rows.append(
                        ((h * fm + s * step) * scale,
                         lab, group))
        fb, info = bands_result(
            name, rows, width, folding,
            ("FaultGroups", np.array(
                [[r[2] for r in rows
                  if r[0] >= 0 or folding]], dtype=float)))
        return multi_out(it, [fb, info])

    def fault_bands(it, a):
        name = "faultBands"
        if not a:
            err(name, "FB = faultBands(F0,N0) می‌خواهد")
        f0 = pos_scalar(name, a[0], "F0")
        rest = list(a[1:])
        n0 = None
        f1 = None
        n1 = None
        # positional N0, F1, N1 until a text name appears
        pos = []
        while rest and text_of(rest[0]) is None \
                and len(pos) < 3:
            pos.append(rest.pop(0))
        if len(pos) >= 1:
            n0 = int_vec(name, pos[0], "N0", 1)
        if len(pos) >= 2:
            f1 = pos_scalar(name, pos[1], "F1")
        if len(pos) >= 3:
            n1 = int_vec(name, pos[2], "N1", 0)
        opts = nv_pairs(name, rest, ["Harmonics",
                        "Sidebands", "Width", "Type",
                        "Folding"])
        if n0 is None:
            n0 = int_vec(name, opts["Harmonics"],
                         "Harmonics", 1) \
                if "Harmonics" in opts else [1]
        if n1 is None:
            n1 = int_vec(name, opts["Sidebands"],
                         "Sidebands", 0) \
                if "Sidebands" in opts else [0]
        if f1 is None:
            f1 = 0.1 * f0
        width = pos_scalar(name, opts["Width"], "Width") \
            if "Width" in opts else 0.05 * f0
        typ = text_opt(name, opts, "Type",
                       ("additive", "multiplicative"),
                       "additive")
        folding = logical_opt(name, opts, "Folding", False)
        rows = []
        for h in n0:
            for s in side_offsets(n1):
                if typ == "additive":
                    center = h * f0 + s * f1
                else:
                    center = h * (f0 + s * f1)
                lab = f"{h}F0" if s == 0 else \
                    f"{h}F0{'+' if s > 0 else '-'}" \
                    f"{abs(s)}F1"
                rows.append((center, lab, h))
        fb, info = bands_result(
            name, rows, width, folding,
            ("HarmonicGroups", np.array(
                [[r[2] for r in rows
                  if r[0] >= 0 or folding]], dtype=float)))
        return multi_out(it, [fb, info])

    # ---------- faultBandMetrics ----------
    def column_index(name, opts, key, default, ncols):
        if key not in opts:
            return default
        v = opts[key]
        t = text_of(v)
        if t is not None:
            s = t.strip()
            if s.lower().startswith("var") and \
                    s[3:].isdigit():
                idx = int(s[3:])
            else:
                err(name, f"{key} شمارهٔ ستون یا 'VarK' "
                    "باشد")
        else:
            idx = pos_int(name, v, key)
        if idx < 1 or idx > ncols:
            err(name, f"{key} بیرون از ستون‌هاست")
        return idx

    def metrics_row(name, psd, freq, fb):
        if psd.size != freq.size or psd.size == 0:
            err(name, "psd و freqGrid هم‌اندازه و ناتهی "
                "باشند")
        if np.any(np.diff(freq) <= 0):
            err(name, "freqGrid صعودی باشد")
        out = []
        total = 0.0
        for lo, hi in fb:
            if lo < freq[0] or hi > freq[-1] or lo > hi:
                err(name, "باندهای FB در بازهٔ freqGrid "
                    "باشند")
            sel = (freq >= lo) & (freq <= hi)
            if not np.any(sel):
                err(name, "باندی بی‌نقطهٔ شبکه است")
            seg_p = psd[sel]
            seg_f = freq[sel]
            j = int(np.argmax(seg_p))
            power = float((getattr(np, "trapezoid", None) or np.trapz)(seg_p, seg_f)) \
                if seg_p.size > 1 else 0.0
            out.extend([float(seg_p[j]), float(seg_f[j]),
                        power])
            total += power
        out.append(total)
        return out

    def fault_band_metrics(it, a):
        name = "faultBandMetrics"
        if len(a) < 2:
            err(name, "spectralMetrics = faultBandMetrics"
                "(psd,freqGrid,FB) می‌خواهد")
        datasets = []  # (psd, freq)
        if isinstance(a[0], CellArray):
            fb = arr_of(name, a[1], "FB")
            opts = nv_pairs(name, a[2:], ["SpectrumColumn",
                            "FrequencyColumn",
                            "DataVariable"])
            for row in a[0].data:
                for cell in row:
                    m = arr_of(name, cell, "X")
                    sc = column_index(
                        name, opts, "SpectrumColumn", 1,
                        m.shape[1])
                    fc = column_index(
                        name, opts, "FrequencyColumn",
                        m.shape[1], m.shape[1])
                    datasets.append((m[:, sc - 1],
                                     m[:, fc - 1]))
            spec_name = f"Var{sc}"
            freq_name = f"Var{fc}"
        elif isinstance(a[0], TableArray):
            err(name, "ورودی جدول/ensemble ساخته نشده است؛ "
                "صورت psd و freqGrid یا سلولی به کار رود")
        else:
            if len(a) < 3:
                err(name, "spectralMetrics = "
                    "faultBandMetrics(psd,freqGrid,FB) "
                    "می‌خواهد")
            psd_m = arr_of(name, a[0], "psd")
            freq = arr_of(name, a[1], "freqGrid").ravel()
            fb = arr_of(name, a[2], "FB")
            opts = nv_pairs(name, a[3:], ["SpectrumColumn",
                            "FrequencyColumn",
                            "DataVariable"])
            if psd_m.shape[0] == 1 and psd_m.shape[1] > 1 \
                    and freq.size == psd_m.shape[1]:
                psd_m = psd_m.T
            sc = column_index(name, opts, "SpectrumColumn",
                              1, psd_m.shape[1])
            datasets.append((psd_m[:, sc - 1], freq))
            spec_name = f"Var{sc}"
            freq_name = "Var2"
        if fb.ndim != 2 or fb.shape[1] != 2 or \
                fb.shape[0] == 0:
            err(name, "FB آرایهٔ Nx2 باشد")
        rows = [metrics_row(name, p, f, fb)
                for p, f in datasets]
        names = []
        for k in range(fb.shape[0]):
            names.extend([f"PeakAmplitude{k + 1}",
                          f"PeakFrequency{k + 1}",
                          f"BandPower{k + 1}"])
        names.append("TotalBandPower")
        cols = [np.array([[r[j]] for r in rows],
                         dtype=float)
                for j in range(len(names))]
        table = TableArray(names, cols)
        info = struct_of([("DataVariable", "Var1"),
                          ("FrequencyColumn", freq_name),
                          ("SpectrumColumn", spec_name)])
        return multi_out(it, [table, info])

    # ---------- gearConditionMetrics ----------
    def kurtosis_unbiased(x):
        n = x.size
        if n < 4:
            return float("nan")
        z = (x - x.mean()) / x.std(ddof=1)
        return float(n * (n + 1) / ((n - 1) * (n - 2)
                                    * (n - 3))
                     * np.sum(z ** 4)
                     - 3 * (n - 1) ** 2
                     / ((n - 2) * (n - 3)) + 3)

    def moment_ratio(d, order):
        c = d - d.mean()
        denom = np.sum(c ** 2)
        if denom == 0:
            return float("nan")
        return float(d.size ** (order / 2 - 1)
                     * np.sum(c ** order)
                     / denom ** (order / 2))

    def gear_condition_metrics(it, a):
        name = "gearConditionMetrics"
        if not a:
            err(name, "gearMetrics = gearConditionMetrics(X) "
                "می‌خواهد")
        if isinstance(a[0], TableArray):
            err(name, "ورودی جدول/ensemble ساخته نشده است؛ "
                "صورت سلولی X به کار رود")
        if not isinstance(a[0], CellArray):
            err(name, "X آرایهٔ سلولی ماتریس‌ها باشد")
        opts = nv_pairs(name, a[1:], ["SignalVariable",
                        "DifferenceVariable",
                        "RegularVariable",
                        "ResidualVariable", "SortBy"])
        if "SortBy" in opts:
            err(name, "SortBy فقط برای ورودی جدولی است و "
                "ساخته نشده است")
        keys = ["SignalVariable", "DifferenceVariable",
                "RegularVariable", "ResidualVariable"]
        mats = []
        for row in a[0].data:
            for cell in row:
                mats.append(arr_of(name, cell, "X"))
        if not mats:
            err(name, "X ناتهی باشد")
        col_of = []
        var_names = []
        for idx, key in enumerate(keys):
            if key in opts:
                v = opts[key]
                t = text_of(v)
                if t is not None and t.strip() == "":
                    col_of.append(None)
                    var_names.append("")
                    continue
                aa = as_array(v) if t is None else None
                if aa is not None and isinstance(
                        aa, np.ndarray) and aa.size == 0:
                    col_of.append(None)
                    var_names.append("")
                    continue
                c = column_index(name, opts, key, idx + 1,
                                 mats[0].shape[1])
            else:
                c = idx + 1 if idx < mats[0].shape[1] \
                    else None
            col_of.append(c)
            var_names.append(f"Var{c}" if c else "")
        signals = []
        for m in mats:
            sig = []
            for c in col_of:
                if c is None or c > m.shape[1]:
                    sig.append(None)
                else:
                    sig.append(m[:, c - 1])
            signals.append(sig)
        rows = []
        res_vars = []
        for sig in signals:
            tsa, dif, reg, res = sig
            nan = float("nan")
            if tsa is not None and tsa.size:
                rms = float(np.sqrt(np.mean(tsa ** 2)))
                kurt = kurtosis_unbiased(tsa)
                crest = float(np.max(np.abs(tsa)) / rms) \
                    if rms > 0 else nan
            else:
                rms = kurt = crest = nan
            if dif is not None and dif.size:
                fm4 = moment_ratio(dif, 4)
                m6a = moment_ratio(dif, 6)
                m8a = moment_ratio(dif, 8)
            else:
                fm4 = m6a = m8a = nan
            if tsa is not None and reg is not None \
                    and reg.size:
                amp = np.sum(np.abs(np.fft.fft(reg))) \
                    / reg.size
                fm0 = float((np.max(tsa) - np.min(tsa))
                            / amp) if amp > 0 else nan
            else:
                fm0 = nan
            if dif is not None and reg is not None \
                    and dif.size > 1 and reg.size > 1 \
                    and reg.std(ddof=1) > 0:
                er = float(dif.std(ddof=1)
                           / reg.std(ddof=1))
            else:
                er = nan
            if res is not None and res.size > 1:
                res_vars.append(float(np.var(res, ddof=1)))
                run = float(np.mean(res_vars))
                na4 = float(np.mean((res - res.mean())
                                    ** 4)
                            / run ** 2) if run > 0 else nan
            else:
                na4 = nan
            rows.append([rms, kurt, crest, fm4, m6a, m8a,
                         fm0, er, na4])
        names = ["RMS", "Kurtosis", "CrestFactor", "FM4",
                 "M6A", "M8A", "FM0", "EnergyRatio", "NA4"]
        cols = [np.array([[r[j]] for r in rows],
                         dtype=float)
                for j in range(len(names))]
        table = TableArray(names, cols)
        info = struct_of([
            ("SignalVariable", var_names[0]),
            ("DifferenceVariable", var_names[1]),
            ("RegularVariable", var_names[2]),
            ("ResidualVariable", var_names[3]),
            ("SortBy", "")])
        return multi_out(it, [table, info])

    # ---------- nonlinear features ----------
    def signal_matrix(name, v):
        x = arr_of(name, v, "X")
        if x.size == 0 or np.any(~np.isfinite(x)):
            err(name, "X ناتهی و متناهی باشد")
        if x.shape[0] == 1 and x.shape[1] > 1:
            x = x.T  # row vector is univariate
        return x

    def lag_dim_args(name, args, opts, lag_default=1,
                     dim_default=2):
        """Positional [lag[,dim]] then name-value pairs.
        Empty [] means default/estimate (None marker)."""
        pos = []
        rest = list(args)
        while rest and text_of(rest[0]) is None \
                and len(pos) < 2:
            pos.append(rest.pop(0))
        parsed = nv_pairs(name, rest, list(opts))
        lag = dim = None
        if len(pos) >= 1:
            a = arr_of(name, pos[0], "lag")
            if a.size:
                lag = int_vec(name, pos[0], "lag", 1)
        if len(pos) >= 2:
            a = arr_of(name, pos[1], "dim")
            if a.size:
                dim = int_vec(name, pos[1], "dim", 1)
        if "Lag" in parsed:
            lag = int_vec(name, parsed["Lag"], "Lag", 1)
        if "Dimension" in parsed:
            dim = int_vec(name, parsed["Dimension"],
                          "Dimension", 1)
        return lag, dim, parsed

    def per_column(name, vals, ncols, what):
        if vals is None:
            return None
        if len(vals) == 1:
            return vals * ncols
        if len(vals) != ncols:
            err(name, f"{what} اسکالر یا به شمار ستون‌ها "
                "باشد")
        return list(vals)

    def embed(x, lags, dims):
        """Delayed reconstruction; columns concatenated,
        truncated to the shortest column embedding."""
        parts = []
        rows = None
        for j in range(x.shape[1]):
            lag, dim = lags[j], dims[j]
            n = x.shape[0] - (dim - 1) * lag
            if n < 1:
                return None
            part = np.column_stack(
                [x[k * lag:k * lag + n, j]
                 for k in range(dim)])
            parts.append(part)
            rows = n if rows is None else min(rows, n)
        return np.hstack([p[:rows] for p in parts])

    def ami_lag(x, max_lag, bins):
        """First local minimum of average mutual
        information over lags 1..MaxLag (equal-width
        HistogramBins); minimum lag if none."""
        lo, hi = float(np.min(x)), float(np.max(x))
        if hi == lo:
            return 1
        edges = np.linspace(lo, hi, bins + 1)
        edges[-1] += 1e-12
        idx = np.clip(np.digitize(x, edges) - 1, 0,
                      bins - 1)
        amis = []
        for lag in range(1, max_lag + 1):
            a, b = idx[:-lag], idx[lag:]
            joint = np.zeros((bins, bins))
            np.add.at(joint, (a, b), 1)
            joint /= joint.sum()
            pa = joint.sum(axis=1, keepdims=True)
            pb = joint.sum(axis=0, keepdims=True)
            nz = joint > 0
            amis.append(float(np.sum(
                joint[nz] * np.log(
                    joint[nz]
                    / (pa @ pb)[nz]))))
        for k in range(1, len(amis) - 1):
            if amis[k] <= amis[k - 1] and \
                    amis[k] <= amis[k + 1]:
                return k + 1
        return int(np.argmin(amis)) + 1

    def fnn_dim(x, lag, max_dim, percent, threshold):
        """Smallest d<=MaxDim whose false-nearest-neighbor
        ratio drops below PercentFalseNeighbors."""
        for d in range(1, max_dim + 1):
            y = embed(x, [lag], [d])
            y1 = embed(x, [lag], [d + 1])
            if y is None or y1 is None or y1.shape[0] < 2:
                return d
            y = y[:y1.shape[0]]
            dist = np.sqrt(np.sum(
                (y[:, None, :] - y[None, :, :]) ** 2,
                axis=2))
            np.fill_diagonal(dist, np.inf)
            nn = np.argmin(dist, axis=1)
            rd = dist[np.arange(len(y)), nn]
            extra = np.abs(y1[:, -1] - y1[nn, -1])
            with np.errstate(divide="ignore",
                             invalid="ignore"):
                ratio = np.where(rd > 0, extra / rd,
                                 np.where(extra > 0,
                                          np.inf, 0.0))
            if float(np.mean(ratio > threshold)) < percent:
                return d
        return max_dim

    def phase_space_reconstruction(it, a):
        name = "phaseSpaceReconstruction"
        if not a:
            err(name, "XR = phaseSpaceReconstruction(X,lag,"
                "dim) می‌خواهد")
        x = signal_matrix(name, a[0])
        lag, dim, opts = lag_dim_args(
            name, a[1:], ["HistogramBins", "MaxLag",
                          "PercentFalseNeighbors",
                          "DistanceThreshold", "MaxDim"])
        ncols = x.shape[1]
        lags = per_column(name, lag, ncols, "lag")
        dims = per_column(name, dim, ncols, "dim")
        if lags is None or dims is None:
            bins = pos_int(name, opts["HistogramBins"],
                           "HistogramBins") \
                if "HistogramBins" in opts else 10
            max_lag = pos_int(name, opts["MaxLag"],
                              "MaxLag") \
                if "MaxLag" in opts else 10
            percent = scalar(
                name, opts["PercentFalseNeighbors"],
                "PercentFalseNeighbors") \
                if "PercentFalseNeighbors" in opts else 0.1
            if not 0 <= percent <= 1:
                err(name, "PercentFalseNeighbors در [0,1] "
                    "باشد")
            threshold = pos_scalar(
                name, opts["DistanceThreshold"],
                "DistanceThreshold") \
                if "DistanceThreshold" in opts else 10.0
            max_dim = pos_int(name, opts["MaxDim"],
                              "MaxDim") \
                if "MaxDim" in opts else 5
            est_lag = ami_lag(x[:, 0], max_lag, bins) \
                if lags is None else lags[0]
            est_dim = fnn_dim(x[:, :1], est_lag, max_dim,
                              percent, threshold) \
                if dims is None else dims[0]
            if lags is None:
                lags = [est_lag] * ncols
            if dims is None:
                dims = [est_dim] * ncols
        xr = embed(x, lags, dims)
        if xr is None:
            err(name, "سیگنال برای lag و dim داده‌شده "
                "کوتاه است")
        return multi_out(it, [
            xr,
            np.array([[float(lags[0])]]),
            np.array([[float(dims[0])]])])

    def phi_value(y, radius):
        dist = np.max(np.abs(y[:, None, :]
                             - y[None, :, :]), axis=2)
        counts = np.sum(dist < radius, axis=1) / len(y)
        return float(np.mean(np.log(counts)))

    def approximate_entropy(it, a):
        name = "approximateEntropy"
        if not a:
            err(name, "approxEnt = approximateEntropy(X) "
                "می‌خواهد")
        x = signal_matrix(name, a[0])
        lag, dim, opts = lag_dim_args(
            name, a[1:], ["Dimension", "Lag", "Radius"])
        ncols = x.shape[1]
        lags = per_column(name, lag, ncols, "lag") \
            or [1] * ncols
        dims = per_column(name, dim, ncols, "dim") \
            or [2] * ncols
        if "Radius" in opts:
            radius = pos_scalar(name, opts["Radius"],
                                "Radius")
        elif ncols == 1:
            radius = 0.2 * float(np.std(x[:, 0], ddof=1)) \
                if x.shape[0] > 1 else 0.0
        else:
            radius = 0.2 * math.sqrt(
                float(np.trace(np.cov(x, rowvar=False))))
        if radius <= 0:
            err(name, "Radius مثبت باشد؛ سیگنال ثابت "
                "شعاع صفر می‌دهد")
        y = embed(x, lags, dims)
        y1 = embed(x, lags, [d + 1 for d in dims])
        if y is None or y1 is None or len(y1) < 2:
            err(name, "سیگنال برای lag و dim داده‌شده "
                "کوتاه است")
        value = phi_value(y, radius) - phi_value(y1, radius)
        return np.array([[value]])

    def correlation_dimension(it, a):
        name = "correlationDimension"
        if not a:
            err(name, "corDim = correlationDimension(X) "
                "می‌خواهد")
        x = signal_matrix(name, a[0])
        lag, dim, opts = lag_dim_args(
            name, a[1:], ["Dimension", "Lag", "MinRadius",
                          "MaxRadius", "NumPoints"])
        ncols = x.shape[1]
        lags = per_column(name, lag, ncols, "lag") \
            or [1] * ncols
        dims = per_column(name, dim, ncols, "dim") \
            or [2] * ncols
        if "MaxRadius" in opts:
            rmax = pos_scalar(name, opts["MaxRadius"],
                              "MaxRadius")
        else:
            cov = np.cov(x, rowvar=False) \
                if x.shape[0] > 1 else np.zeros((ncols,
                                                 ncols))
            rmax = 0.2 * math.sqrt(
                float(np.trace(np.atleast_2d(cov))))
        rmin = pos_scalar(name, opts["MinRadius"],
                          "MinRadius") \
            if "MinRadius" in opts else rmax / 1000
        if rmax <= 0 or rmin >= rmax:
            err(name, "MinRadius < MaxRadius و مثبت باشد")
        npoints = pos_int(name, opts["NumPoints"],
                          "NumPoints") \
            if "NumPoints" in opts else 10
        if npoints <= 1:
            err(name, "NumPoints بزرگ‌تر از 1 باشد")
        y = embed(x, lags, dims)
        if y is None or len(y) < 2:
            err(name, "سیگنال برای lag و dim داده‌شده "
                "کوتاه است")
        r_range = np.exp(np.linspace(math.log(rmin),
                                     math.log(rmax),
                                     npoints))
        dist = np.sqrt(np.sum(
            (y[:, None, :] - y[None, :, :]) ** 2, axis=2))
        np.fill_diagonal(dist, np.inf)
        cor_int = np.array([
            float(np.mean(np.sum(dist < r, axis=1)
                          / (len(y) - 1)))
            for r in r_range])
        ok = cor_int > 0
        if np.sum(ok) < 2:
            err(name, "انتگرال همبستگی در بازهٔ شعاع صفر "
                "است")
        slope = float(np.polyfit(np.log(r_range[ok]),
                                 np.log(cor_int[ok]),
                                 1)[0])
        return multi_out(it, [
            np.array([[slope]]),
            r_range.reshape(-1, 1),
            cor_int.reshape(-1, 1)])

    def mean_freq(x, fs):
        """PSD centroid (meanfreq) per column."""
        out = []
        for j in range(x.shape[1]):
            seg = x[:, j] - np.mean(x[:, j])
            spec = np.abs(np.fft.rfft(seg)) ** 2
            freqs = np.fft.rfftfreq(len(seg), 1 / fs)
            out.append(float(np.sum(freqs * spec)
                             / np.sum(spec))
                       if np.sum(spec) > 0 else 0.0)
        return out

    def lyapunov_exponent(it, a):
        name = "lyapunovExponent"
        if not a:
            err(name, "lyapExp = lyapunovExponent(X,fs) "
                "می‌خواهد")
        x = signal_matrix(name, a[0])
        rest = list(a[1:])
        fs = 2 * math.pi
        if rest and text_of(rest[0]) is None:
            first = arr_of(name, rest[0], "fs")
            if first.size == 1:
                fs = pos_scalar(name, rest.pop(0), "fs")
        lag, dim, opts = lag_dim_args(
            name, rest, ["Dimension", "Lag",
                         "MinSeparation",
                         "ExpansionRange"])
        ncols = x.shape[1]
        lags = per_column(name, lag, ncols, "lag") \
            or [1] * ncols
        dims = per_column(name, dim, ncols, "dim") \
            or [2] * ncols
        if "MinSeparation" in opts:
            min_sep = pos_int(name, opts["MinSeparation"],
                              "MinSeparation")
        else:
            mf = max(mean_freq(x, fs))
            min_sep = int(math.ceil(fs / mf)) if mf > 0 \
                else 1
        if "ExpansionRange" in opts:
            er = int_vec(name, opts["ExpansionRange"],
                         "ExpansionRange", 1)
            if len(er) == 1:
                kmin, kmax = 1, er[0]
            elif len(er) == 2 and er[0] <= er[1]:
                kmin, kmax = er
            else:
                err(name, "ExpansionRange اسکالر یا "
                    "[Kmin Kmax] باشد")
        else:
            kmin, kmax = 1, 5
        y = embed(x, lags, dims)
        if y is None or len(y) <= kmax + min_sep:
            err(name, "سیگنال برای lag و dim و "
                "ExpansionRange کوتاه است")
        dist = np.sqrt(np.sum(
            (y[:, None, :] - y[None, :, :]) ** 2, axis=2))
        idx = np.arange(len(y))
        far = np.abs(idx[:, None] - idx[None, :]) \
            > min_sep
        masked = np.where(far, dist, np.inf)
        nn = np.argmin(masked, axis=1)
        base = dist[idx, nn]
        estep = np.arange(kmin, kmax + 1)
        ldiv = []
        for k in estep:
            valid = (idx + k < len(y)) & (nn + k < len(y)) \
                & (base > 0)
            num = np.sqrt(np.sum(
                (y[idx[valid] + k]
                 - y[nn[valid] + k]) ** 2, axis=1))
            ok = num > 0
            if not np.any(ok):
                err(name, "واگرایی لگاریتمی تعریف‌نشده است")
            ldiv.append(float(np.mean(np.log(
                num[ok] / base[valid][ok]))))
        ldiv = np.array(ldiv)
        slope = float(np.polyfit(estep / fs, ldiv, 1)[0])
        return multi_out(it, [
            np.array([[slope]]),
            estep.reshape(-1, 1).astype(float),
            ldiv.reshape(-1, 1)])

    S = {}

    def add(name, fn, help_text, arity):
        S[name] = (fn, help_text, arity, cat)

    add("bearingFaultBands", bearing_fault_bands,
        "FB = bearingFaultBands(FR,NB,DB,DP,beta)\n"
        "باندهای فرکانس خطای یاتاقان؛ Width پیش‌فرض ده "
        "درصد FR و Harmonics پیش‌فرض 1 و Sidebands پیش‌فرض "
        "0 و Domain پیش‌فرض 'frequency'؛ [FB,info] نیز "
        "مستند است.\n"
        "مثال: FB = bearingFaultBands(25,8,2,12,15); "
        "s = FB(1,1)", (-1, 2))
    add("gearMeshFaultBands", gear_mesh_fault_bands,
        "FB = gearMeshFaultBands(FR,Ni,No)\n"
        "باندهای فرکانس خطای درگیری چرخ‌دنده؛ Width "
        "پیش‌فرض ده درصد FR و Harmonics پیش‌فرض 1 و "
        "Sidebands پیش‌فرض 0؛ [FB,info] نیز مستند است.\n"
        "مثال: FB = gearMeshFaultBands(20,8,42); "
        "s = FB(1,1)", (-1, 2))
    add("faultBands", fault_bands,
        "FB = faultBands(F0,N0)\n"
        "باندهای فرکانس خطا پیرامون هارمونیک‌های F0؛ "
        "Width پیش‌فرض پنج درصد F0 و F1 پیش‌فرض ده درصد "
        "F0 و Type پیش‌فرض 'additive'؛ صورت "
        "faultBands(F0,N0,F1,N1) و [FB,info] مستند است.\n"
        "مثال: FB = faultBands(60,1:5); s = FB(1,1)",
        (-1, 2))
    add("faultBandMetrics", fault_band_metrics,
        "spectralMetrics = faultBandMetrics(psd,freqGrid,"
        "FB)\n"
        "سنجه‌های طیفی هر باند: PeakAmplitude و "
        "PeakFrequency و BandPower و در پایان "
        "TotalBandPower؛ صورت سلولی faultBandMetrics(X,FB) "
        "نیز مستند است.\n"
        "مثال: m = faultBandMetrics([1;2;1],[0;1;2],"
        "[0 2]); s = m.PeakAmplitude1", (-1, 2))
    add("gearConditionMetrics", gear_condition_metrics,
        "gearMetrics = gearConditionMetrics(X)\n"
        "نه سنجهٔ وضعیت چرخ‌دنده از سیگنال‌های TSA و "
        "تفاضلی و منظم و مانده در ستون‌های هر سلول X؛ "
        "سیگنال غایب NaN می‌دهد.\n"
        "مثال: X = {[1 0.5 1 0.2;2 0.1 1 0.3;"
        "3 0.2 2 0.1;4 0.3 2 0.4]}; "
        "g = gearConditionMetrics(X); s = g.RMS",
        (-1, 2))
    add("phaseSpaceReconstruction",
        phase_space_reconstruction,
        "XR = phaseSpaceReconstruction(X,lag,dim)\n"
        "بازسازی فضای فاز با تأخیر lag و بعد dim؛ "
        "[XR,eLag,eDim] با برآورد AMI و FNN و پیش‌فرض‌های "
        "HistogramBins=10 و MaxLag=10 و MaxDim=5 مستند "
        "است.\n"
        "مثال: XR = phaseSpaceReconstruction("
        "[1;2;3;4;5],1,2); s = XR(1,2)", (-1, 3))
    add("approximateEntropy", approximate_entropy,
        "approxEnt = approximateEntropy(X,lag,dim)\n"
        "آنتروپی تقریبی سری زمانی؛ Radius پیش‌فرض "
        "0.2*std(X) و Dimension پیش‌فرض 2 و Lag پیش‌فرض "
        "1.\n"
        "مثال: v = approximateEntropy("
        "repmat([1;0],50,1)); s = v(1)", (-1, 1))
    add("correlationDimension", correlation_dimension,
        "corDim = correlationDimension(X,lag,dim)\n"
        "بعد همبستگی؛ Dimension پیش‌فرض 2 و Lag پیش‌فرض "
        "1 و NumPoints پیش‌فرض 10 و MaxRadius پیش‌فرض "
        "0.2*sqrt(trace(cov(X)))؛ [corDim,rRange,corInt] "
        "نیز مستند است.\n"
        "مثال: c = correlationDimension(sin(0.3*(1:200)')"
        ",1,2); s = c(1)", (-1, 3))
    add("lyapunovExponent", lyapunov_exponent,
        "lyapExp = lyapunovExponent(X,fs,lag,dim)\n"
        "بزرگ‌ترین نمای لیاپانوف به روش Rosenstein؛ "
        "Dimension پیش‌فرض 2 و Lag پیش‌فرض 1 و "
        "ExpansionRange پیش‌فرض [1 5]؛ "
        "[lyapExp,estep,ldiv] نیز مستند است.\n"
        "مثال: v = lyapunovExponent(sin(0.3*(1:200)'),"
        "10,1,2); s = v(1)", (-1, 3))
    return S
