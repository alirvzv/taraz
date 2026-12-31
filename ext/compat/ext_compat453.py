"""گام ۴۵۳ (Lane 1) — بستن نقص‌های D1 تا D5 خانوادهٔ Audio
در fuzz450-fa.md.

حکم هر نقص:
D1 بسته شد: extract(aFE,audioIn) دیسپچ می‌شود و extract
رشته‌ای پیشین برای ورودی غیراستخراج‌گر دست‌نخورده می‌ماند.
خروجی قاب در FeatureVectorLength در کانال است و هر ۲۵ ویژگی
به ترتیب info ساخته می‌شوند: طیف خطی/مل/بارک/ERB، mfcc و
gtcc و دلتا و دلتا-دلتای آن‌ها با audioDelta، یازده توصیف‌گر
طیفی روی SpectralDescriptorInput، pitch و harmonicRatio و
zerocrossrate با قاب‌بندی خود استخراج‌گر و shortTimeEnergy
با فرمول مستند sum(xbw.^2,1). صورت datastore ساخته نشد و
خطای نام‌دار است (مانده).
D2 بسته شد: شیء handle است؛ setExtractorParameters درجا
می‌نشیند (بی‌انتساب هم می‌ماند و نام مستعار هم همان را
می‌بیند) و انتساب ویژگی a.mfcc=true از قلاب کمینهٔ
_HANDLE_STRUCT_ASSIGN_HOOK در mr.py می‌گذرد، مقدار را
وارسی می‌کند و FeatureVectorLength را همان دم بازحساب
می‌کند. FeatureVectorLength فقط‌خواندنی و ویژگی ناشناخته
خطای نام‌دار است.
D3 بسته شد: a=audioFeatureExtractor بی‌پرانتز شیء پیش‌فرض
می‌دهد؛ نام به فهرست نام‌های برهنهٔ mr.py افزوده شد (به
الگوی fitoptions گام ۴۴۹).
D4 بسته شد: gtcc و audioDelta و designAuditoryFilterBank
ساخته شدند (دلتا ‎+3‎ نام). gtcc هم‌قرارداد mfcc مستند است:
[coeffs,delta,deltaDelta,loc] و Window پیش‌فرض
hamming(round(0.03*fs),'periodic') و OverlapLength پیش‌فرض
round(0.02*fs) و NumCoeffs پیش‌فرض 13 و LogEnergy پیش‌فرض
'append' و Rectification پیش‌فرض 'log' و DeltaWindowLength
پیش‌فرض 9؛ بانک گاماتون ERB روی FrequencyRange پیش‌فرض
[50,min(8000,fs/2)] با شمار باند
ceil(hz2erb(hi)-hz2erb(lo)). audioDelta قرارداد مستند
علّی را دارد: تأخیر floor(W/2) و ضریب ۲ برابر شیب
کمترین‌مربعات کتابی، حالت آغازین پیش‌فرض صفر و
finalCondition آخرین W-1 نمونهٔ حالت است.
designAuditoryFilterBank قرارداد مستند را دارد: پیش‌فرض
mel با 32 باند مثلثی نیم‌هم‌پوشان و FFTLength برابر 1024 و
513 نقطهٔ یک‌سویه و Normalization پیش‌فرض 'bandwidth' و
OneSided پیش‌فرض true و خروجی‌های Fc و BW؛ bark مثلثی روی
مقیاس Traunmüller و erb گاماتون با مرکزهای هم‌فاصله روی
مقیاس ERB و شمار باند پیش‌فرض
ceil(hz2erb(hi)-hz2erb(lo)) و مقیاس ×۲ یک‌سویهٔ R2020b.
D5 بسته شد: zerocrossrate(TT) روی timetable هر ستون عددی
را کانال مستقل می‌گیرد و گزینه‌های مستند به همان هستهٔ
گام ۴۵۰ می‌رسند؛ جدول غیرزمانی و ستون غیرعددی خطای
نام‌دار است.

قراردادهای پین‌شده (MATLAB زنده وارسی نشده است): قاب‌بندی
از نمونهٔ صفر و فقط قاب‌های کامل و بردار سطری یک کانال
است؛ سیگنال کوتاه‌تر از پنجره صفر قاب می‌دهد. طیف خطی
|X|/sum(Window) با WindowNormalization و توان مربع آن در
SpectrumType='power' است و ApplyLog یعنی log10 با کف eps.
بانک‌های مل/بارک مثلث نیم‌هم‌پوشان‌اند با لبه‌های
هم‌فاصله روی مقیاس و مرکز لبه‌های درونی و BW پهنای
مثلث (لبهٔ راست منهای چپ) بر حسب Hz؛ نرمال‌سازی
'bandwidth' تقسیم بر BW و 'area' تقسیم بر مساحت گسستهٔ
فیلتر است؛ FilterBankDesignDomain='warped' مثلث را در
دامنهٔ مقیاس می‌سازد. مل oshaughnessy برابر
2595*log10(1+f/700) و slaney خطی زیر 1000 Hz با شیب
3/200 و لگاریتمی بالای آن است؛ بارک Traunmüller برابر
26.81/(1+1960/f)-0.53 است. گاماتون ERB پاسخ بزرگی
(1+((f-fc)/b)^2)^-2 با b=1.019*24.7*(1+4.37*fc/1000)
دارد و BW آن همان پهنای ERB مرکز است. کپسترال DCT-II
متعامدبهنجار روی طیف مل/ERB پس از Rectification است
('log' با کف 1e-12 و 'cubic-root' ریشهٔ سوم) و log-energy
برابر log(sum((x.*Window).^2)) با همان کف است. توصیف‌گرها
فرمول‌های گام ۴۵۰ را روی طیف ورودی SpectralDescriptorInput
می‌گیرند و شار قاب نخست صفر است. pitch و harmonicRatio و
zerocrossrate در extract با پنجره و هم‌پوشانی استخراج‌گر
صدا زده می‌شوند. برابری عددی با MATLAB زنده، صورت
datastore و gpuArray در extract و ورودی مختلط gtcc با
loc شمار قاب ماندهٔ صادقانه است.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    name_value = H["name_value"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    TableArray = H["TableArray"]
    cat = "پردازش سیگنال و صوت"

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ---------- generic helpers ----------

    def num(name, v, what, allow_empty=False, ndim=3):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StringArray, StructArray,
                    TableArray)):
            err(name, f"{what} عددی است")
        try:
            a = np.asarray(as_array(v))
        except Exception:
            err(name, f"{what} عددی است")
        if a.dtype == object or a.ndim > ndim:
            err(name, f"{what} آرایهٔ عددی است")
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(name, f"{what} حقیقی است")
            a = a.real
        a = np.asarray(a, dtype=float)
        if a.size == 0 and not allow_empty:
            err(name, f"{what} تهی نیست")
        if not np.all(np.isfinite(a)):
            err(name, f"{what} متناهی است")
        return a

    def scalar_num(name, v, what):
        a = num(name, v, what)
        if a.size != 1:
            err(name, f"{what} اسکالر است")
        return float(a.ravel()[0])

    def pos_scalar(name, v, what):
        x = scalar_num(name, v, what)
        if x <= 0:
            err(name, f"{what} مثبت است")
        return x

    def int_scalar(name, v, what, lo=None):
        x = scalar_num(name, v, what)
        if x != int(x) or (lo is not None and x < lo):
            err(name, f"{what} عدد صحیح"
                + (f" دست‌کم {lo}" if lo is not None else "")
                + " است")
        return int(x)

    def bool_scalar(name, v, what):
        t = text_of(v)
        if t is not None:
            s = t.strip().lower()
            if s in ("true", "on"):
                return True
            if s in ("false", "off"):
                return False
            err(name, f"{what} منطقی است")
        a = num(name, v, what)
        if a.size != 1 or a.ravel()[0] not in (0.0, 1.0):
            err(name, f"{what} منطقی اسکالر است")
        return bool(a.ravel()[0])

    def text_opt(name, v, what, allowed):
        t = text_of(v)
        if t is None:
            err(name, f"{what} رشته است")
        s = t.strip()
        for a in allowed:
            if a.lower() == s.lower():
                return a
        err(name, f"{what} یکی از "
            + " و ".join(repr(a) for a in allowed) + " است")

    def range_pair(name, v, what, hi_max=None, lo_min=0.0):
        a = num(name, v, what)
        if a.size != 2:
            err(name, f"{what} بردار دو عضوی است")
        lo, hi = float(a.ravel()[0]), float(a.ravel()[1])
        if not lo < hi or lo < lo_min:
            err(name, f"{what} بازهٔ افزایشی است")
        if hi_max is not None and hi > hi_max:
            err(name, f"{what} از {hi_max} بزرگ‌تر نیست")
        return lo, hi

    def channels(name, v, what="سیگنال"):
        a = num(name, v, what, ndim=2)
        if a.ndim == 1:
            a = a.reshape(-1, 1)
        if a.shape[0] == 1 and a.shape[1] > 1:
            a = a.T
        return a

    def window_vec(name, v, what="Window"):
        a = num(name, v, what)
        if min(a.shape) != 1:
            err(name, f"{what} بردار است")
        return a.ravel()

    def hamming_periodic(n):
        return 0.54 - 0.46 * np.cos(
            2 * np.pi * np.arange(n) / n)

    def scal(x):
        return np.array([[float(x)]])

    def struct_of(d):
        return StructArray(list(d.keys()), [[dict(d)]])

    def is_struct(v):
        return isinstance(v, StructArray) and v.shape == (1, 1)

    def call_orig(it, name, args, nout=1):
        it._nout_stack.append(nout)
        try:
            out = ORIG[name](it, args)
        finally:
            it._nout_stack.pop()
        if nout <= 1:
            return [out]
        return list(out)

    # ---------- auditory scales and filter banks ----------

    def hz2mel(f, style="oshaughnessy"):
        f = np.asarray(f, dtype=float)
        if style == "slaney":
            return np.where(
                f < 1000.0, f * 3.0 / 200.0,
                15.0 + np.log(np.maximum(f, 1000.0) / 1000.0)
                / math.log(6.4) * 27.0)
        return 2595.0 * np.log10(1.0 + f / 700.0)

    def mel2hz(m, style="oshaughnessy"):
        m = np.asarray(m, dtype=float)
        if style == "slaney":
            return np.where(
                m < 15.0, m * 200.0 / 3.0,
                1000.0 * 6.4 ** ((m - 15.0) / 27.0))
        return 700.0 * (10.0 ** (m / 2595.0) - 1.0)

    def hz2bark(f):
        f = np.asarray(f, dtype=float)
        return np.where(f > 0,
                        26.81 / (1.0 + 1960.0
                                 / np.maximum(f, 1e-12))
                        - 0.53, -0.53)

    def bark2hz(b):
        b = np.asarray(b, dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            out = 1960.0 / (26.81 / (b + 0.53) - 1.0)
        return np.where(b <= -0.53, 0.0, out)

    def hz2erb(f):
        return 21.4 * np.log10(
            1.0 + 0.00437 * np.asarray(f, dtype=float))

    def erb2hz(e):
        return (10.0 ** (np.asarray(e, dtype=float) / 21.4)
                - 1.0) / 0.00437

    def erb_bandwidth(fc):
        return 24.7 * (1.0 + 4.37 * np.asarray(fc) / 1000.0)

    def scale_fwd(scale, f, mel_style):
        if scale == "mel":
            return hz2mel(f, mel_style)
        if scale == "bark":
            return hz2bark(f)
        return hz2erb(f)

    def scale_inv(scale, s, mel_style):
        if scale == "mel":
            return mel2hz(s, mel_style)
        if scale == "bark":
            return bark2hz(s)
        return erb2hz(s)

    def filterbank(scale, nbands, frange, fbin, normalization,
                   design_domain="linear",
                   mel_style="oshaughnessy", one_sided=True):
        """Return (FB bands x bins, centers, bandwidths)."""
        lo, hi = frange
        edges = scale_inv(scale, np.linspace(
            float(scale_fwd(scale, lo, mel_style)),
            float(scale_fwd(scale, hi, mel_style)),
            nbands + 2), mel_style)
        centers = edges[1:-1]
        FB = np.zeros((nbands, len(fbin)))
        if scale == "erb":
            bw = erb_bandwidth(centers)
            for b in range(nbands):
                bb = 1.019 * bw[b]
                FB[b] = (1.0 + ((fbin - centers[b]) / bb) ** 2) \
                    ** -2
            if one_sided:
                FB = FB * 2.0
        else:
            bw = edges[2:] - edges[:-2]
            if design_domain == "warped":
                axis = scale_fwd(scale, np.maximum(fbin, 0.0),
                                 mel_style)
                eaxis = scale_fwd(scale, edges, mel_style)
            else:
                axis = np.asarray(fbin, dtype=float)
                eaxis = edges
            for b in range(nbands):
                elo, ece, ehi = eaxis[b], eaxis[b + 1], \
                    eaxis[b + 2]
                FB[b] = np.clip(np.minimum(
                    (axis - elo) / (ece - elo),
                    (ehi - axis) / (ehi - ece)), 0, None)
        if normalization == "bandwidth":
            FB = FB / bw[:, None]
        elif normalization == "area":
            df = fbin[1] - fbin[0] if len(fbin) > 1 else 1.0
            area = FB.sum(axis=1) * abs(df)
            FB = FB / np.where(area > 0, area, 1.0)[:, None]
        return FB, centers, bw

    # ---------- framing and spectra ----------

    def frame_starts(name, n, winlen, overlap):
        if overlap < 0 or overlap >= winlen:
            err(name, "OverlapLength در بازهٔ "
                "[0, WindowLength) است")
        if winlen > n:
            return []
        hop = winlen - overlap
        return list(range(0, n - winlen + 1, hop))

    def framed(sig, win, starts):
        """frames x winlen x channels, windowed."""
        if not starts:
            return np.zeros((0, len(win), sig.shape[1]))
        return np.stack([
            sig[s:s + len(win), :] * win[:, None]
            for s in starts])

    def linear_spectrum(sig, win, overlap, fftlen, fs,
                        frange, stype, wnorm, apply_log,
                        name="extract"):
        starts = frame_starts(name, sig.shape[0], len(win),
                              overlap)
        fr = framed(sig, win, starts)
        nb = fftlen // 2 + 1
        freqs = np.arange(nb) * fs / fftlen
        keep = (freqs >= frange[0]) & (freqs <= frange[1])
        if not np.any(keep):
            err(name, "FrequencyRange هیچ بینی را نگه نمی‌دارد")
        X = np.fft.fft(fr, fftlen, axis=1)[:, :nb, :]
        mag = np.abs(X)
        if wnorm:
            mag = mag / win.sum()
        spec = mag ** 2 if stype == "power" else mag
        S = np.transpose(spec, (1, 0, 2))[keep]
        if apply_log:
            S = np.log10(np.maximum(
                S, np.finfo(float).eps))
        return S, freqs[keep], starts

    def auditory_spectrum(kind, sig, win, overlap, fftlen, fs,
                          params, name="extract"):
        scale = {"melSpectrum": "mel",
                 "barkSpectrum": "bark",
                 "erbSpectrum": "erb"}[kind]
        frange = tuple(np.asarray(
            params["FrequencyRange"], dtype=float).ravel())
        nbands = int(np.asarray(params["NumBands"]).ravel()[0])
        # full-range linear spectrum under this feature's
        # SpectrumType / WindowNormalization, then the bank
        S, freqs, starts = linear_spectrum(
            sig, win, overlap, fftlen, fs, (0.0, fs / 2),
            params["SpectrumType"],
            bool(np.asarray(
                params["WindowNormalization"]).ravel()[0]),
            False, name)
        FB, centers, _bw = filterbank(
            scale, nbands, frange, freqs,
            params["FilterBankNormalization"],
            params.get("FilterBankDesignDomain", "linear"),
            params.get("MelStyle", "oshaughnessy"))
        out = np.einsum("bf,ftc->btc", FB, S)
        if bool(np.asarray(
                params.get("ApplyLog", scal(0))).ravel()[0]):
            out = np.log10(np.maximum(
                out, np.finfo(float).eps))
        return out, centers, starts

    def cepstral(S, numcoeffs, rectification, name):
        """S bands x frames x channels -> frames x coeffs x ch."""
        bands = S.shape[0]
        if numcoeffs > bands:
            err(name, "NumCoeffs از شمار باندها بزرگ‌تر نیست")
        if rectification == "log":
            R = np.log(np.maximum(S, 1e-12))
        else:
            R = np.cbrt(S)
        n = np.arange(bands)
        dct = np.cos(np.pi * np.outer(
            np.arange(numcoeffs), n + 0.5) / bands) \
            * math.sqrt(2.0 / bands)
        dct[0] /= math.sqrt(2.0)
        return np.transpose(
            np.einsum("kb,btc->ktc", dct, R), (1, 0, 2))

    # ---------- audioDelta (D4) ----------

    def delta_core(name, x, winlen, init):
        """Causal documented delta along axis 0.

        delta[n] = 2 * sum_k k*x[n-M+k] / sum(k^2),
        k=-M..M, M=floor(W/2), x before the start taken
        from the W-1-row initial condition (zeros default).
        Returns (delta, finalCondition)."""
        if winlen < 3 or winlen % 2 == 0:
            err(name, "deltaWindowLength فرد و بزرگ‌تر از 2 است")
        m = winlen // 2
        state_len = winlen - 1
        if init is None:
            state = np.zeros((state_len,) + x.shape[1:])
        else:
            state = init
            if state.shape != (state_len,) + x.shape[1:]:
                err(name, "initialCondition سطرهایش "
                    "deltaWindowLength-1 و بقیهٔ ابعادش "
                    "هم‌اندازهٔ x است")
        padded = np.concatenate([state, x], axis=0)
        k = np.arange(-m, m + 1, dtype=float)
        coeff = 2.0 * k / float(k @ k)
        out = np.zeros_like(x)
        for j, c in enumerate(coeff):
            out = out + c * padded[j:j + x.shape[0]]
        final = padded[x.shape[0]:x.shape[0] + state_len] \
            if x.shape[0] else state
        return out, np.array(final)

    def b_audio_delta(it, a):
        name = "audioDelta"
        if not 1 <= len(a) <= 3:
            err(name, "audioDelta(x,deltaWindowLength,"
                "initialCondition) یک تا سه ورودی می‌خواهد")
        x = num(name, a[0], "x", allow_empty=True)
        winlen = int_scalar(name, a[1], "deltaWindowLength") \
            if len(a) >= 2 else 9
        init = None
        if len(a) == 3:
            iv = a[2]
            if isinstance(iv, np.ndarray) and iv.size == 0:
                init = None
            else:
                init = num(name, iv, "initialCondition",
                           allow_empty=True)
        delta, final = delta_core(name, x, winlen, init)
        return multi_out(it, [delta, final])

    # ---------- designAuditoryFilterBank (D4) ----------

    def b_design_fb(it, a):
        name = "designAuditoryFilterBank"
        if len(a) < 1:
            err(name, "designAuditoryFilterBank(fs,Name,Value) "
                "نرخ نمونه‌برداری می‌خواهد")
        fs = pos_scalar(name, a[0], "fs")
        opts = name_value(name, list(a[1:]), [
            "FrequencyScale", "FFTLength", "NumBands",
            "FrequencyRange", "Normalization", "OneSided",
            "FilterBankDesignDomain", "MelStyle"])
        scale = text_opt(name, opts.get("FrequencyScale",
                                        "mel"),
                         "FrequencyScale",
                         ["mel", "bark", "erb"])
        fftlen = int_scalar(name, opts["FFTLength"],
                            "FFTLength", lo=1) \
            if "FFTLength" in opts else 1024
        frange = range_pair(name, opts["FrequencyRange"],
                            "FrequencyRange", hi_max=fs / 2) \
            if "FrequencyRange" in opts else (0.0, fs / 2)
        if "NumBands" in opts:
            nbands = int_scalar(name, opts["NumBands"],
                                "NumBands", lo=1)
        elif scale == "erb":
            nbands = int(math.ceil(
                float(hz2erb(frange[1]))
                - float(hz2erb(frange[0]))))
        else:
            nbands = 32
        normalization = text_opt(
            name, opts.get("Normalization", "bandwidth"),
            "Normalization", ["bandwidth", "area", "none"])
        one_sided = bool_scalar(name, opts["OneSided"],
                                "OneSided") \
            if "OneSided" in opts else True
        domain = text_opt(
            name, opts.get("FilterBankDesignDomain", "linear"),
            "FilterBankDesignDomain", ["linear", "warped"])
        mel_style = text_opt(name, opts.get("MelStyle",
                                            "oshaughnessy"),
                             "MelStyle",
                             ["oshaughnessy", "slaney"])
        if one_sided:
            fbin = np.arange(fftlen // 2 + 1) * fs / fftlen
        else:
            fbin = np.abs(np.fft.fftfreq(fftlen) * fs)
        FB, centers, bw = filterbank(
            scale, nbands, frange, fbin, normalization,
            domain, mel_style, one_sided)
        return multi_out(it, [FB, centers.reshape(1, -1),
                              bw.reshape(1, -1)])

    # ---------- gtcc (D4) ----------

    def b_gtcc(it, a):
        name = "gtcc"
        if len(a) < 2:
            err(name, "gtcc(audioIn,fs,Name,Value) دو ورودی "
                "می‌خواهد")
        fs = pos_scalar(name, a[1], "fs")
        opts = name_value(name, list(a[2:]), [
            "Window", "WindowLength", "OverlapLength",
            "NumCoeffs", "FrequencyRange", "FFTLength",
            "Rectification", "DeltaWindowLength", "LogEnergy"])
        if "Window" in opts and "WindowLength" in opts:
            err(name, "Window و WindowLength با هم نمی‌آیند")
        numcoeffs = int_scalar(name, opts["NumCoeffs"],
                               "NumCoeffs", lo=1) \
            if "NumCoeffs" in opts else 13
        frange = range_pair(name, opts["FrequencyRange"],
                            "FrequencyRange", hi_max=fs / 2) \
            if "FrequencyRange" in opts else \
            (50.0, min(8000.0, fs / 2))
        if frange[0] >= frange[1]:
            err(name, "FrequencyRange بازهٔ افزایشی در "
                "[0,fs/2] است")
        rect = text_opt(name, opts.get("Rectification", "log"),
                        "Rectification", ["log", "cubic-root"])
        delta_win = int_scalar(name, opts["DeltaWindowLength"],
                               "DeltaWindowLength") \
            if "DeltaWindowLength" in opts else 9
        log_energy = text_opt(name, opts.get("LogEnergy",
                                             "append"),
                              "LogEnergy",
                              ["append", "replace", "ignore"])
        nbands = int(math.ceil(float(hz2erb(frange[1]))
                               - float(hz2erb(frange[0]))))
        raw = a[0]
        arr = None
        if text_of(raw) is None and not isinstance(
                raw, (CellArray, StringArray, StructArray,
                      TableArray)):
            try:
                arr = np.asarray(as_array(raw))
            except Exception:
                arr = None
        if arr is not None and np.iscomplexobj(arr) \
                and np.any(arr.imag != 0):
            # frequency-domain input L-by-M-by-N (pinned)
            S = np.abs(arr) ** 2
            if S.ndim == 2:
                S = S[:, :, None]
            if S.ndim != 3:
                err(name, "audioIn مختلط L-by-M-by-N است")
            fftlen = int_scalar(name, opts["FFTLength"],
                                "FFTLength", lo=1) \
                if "FFTLength" in opts else 2 * (S.shape[0] - 1)
            freqs = np.arange(S.shape[0]) * fs / fftlen
            FB, _c, _b = filterbank("erb", nbands, frange,
                                    freqs, "bandwidth")
            bands = np.einsum("bf,ftc->btc", FB, S)
            coeffs = cepstral(bands, numcoeffs, rect, name)
            loge = np.log(np.maximum(
                S.sum(axis=0), 1e-12))[:, None, :]
            loc = np.arange(1, S.shape[1] + 1,
                            dtype=float).reshape(-1, 1)
        else:
            sig = channels(name, raw, "audioIn")
            if "Window" in opts:
                win = window_vec(name, opts["Window"])
            elif "WindowLength" in opts:
                win = hamming_periodic(int_scalar(
                    name, opts["WindowLength"], "WindowLength",
                    lo=1))
            else:
                win = hamming_periodic(
                    max(1, int(round(fs * 0.03))))
            overlap = int_scalar(name, opts["OverlapLength"],
                                 "OverlapLength", lo=0) \
                if "OverlapLength" in opts \
                else int(round(fs * 0.02))
            fftlen = int_scalar(name, opts["FFTLength"],
                                "FFTLength", lo=1) \
                if "FFTLength" in opts else len(win)
            if fftlen < len(win):
                err(name, "FFTLength از طول پنجره کوچک‌تر نیست")
            params = {
                "FrequencyRange": np.array([list(frange)]),
                "NumBands": scal(nbands),
                "SpectrumType": "power",
                "WindowNormalization": scal(1),
                "FilterBankNormalization": "bandwidth",
                "FilterBankDesignDomain": "linear",
                "ApplyLog": scal(0)}
            bands, _centers, starts = auditory_spectrum(
                "erbSpectrum", sig, win, overlap, fftlen, fs,
                params, name)
            if not starts:
                err(name, "audioIn از طول پنجره کوتاه‌تر است")
            coeffs = cepstral(bands, numcoeffs, rect, name)
            fr = framed(sig, win, starts)
            loge = np.log(np.maximum(
                (fr ** 2).sum(axis=1), 1e-12))[:, None, :]
            loc = np.array([s + len(win) for s in starts],
                           dtype=float).reshape(-1, 1)
        if log_energy == "append":
            coeffs = np.concatenate([loge, coeffs], axis=1)
        elif log_energy == "replace":
            coeffs = np.concatenate(
                [loge, coeffs[:, 1:, :]], axis=1)
        delta, _ = delta_core(name, coeffs, delta_win, None)
        delta_delta, _ = delta_core(name, delta, delta_win,
                                    None)
        if coeffs.shape[2] == 1:
            coeffs = coeffs[:, :, 0]
            delta = delta[:, :, 0]
            delta_delta = delta_delta[:, :, 0]
        return multi_out(it, [coeffs, delta, delta_delta, loc])

    # ---------- audioFeatureExtractor state ----------

    FEATURES = (
        "linearSpectrum melSpectrum barkSpectrum erbSpectrum "
        "mfcc mfccDelta mfccDeltaDelta gtcc gtccDelta "
        "gtccDeltaDelta spectralCentroid spectralCrest "
        "spectralDecrease spectralEntropy spectralFlatness "
        "spectralFlux spectralKurtosis spectralRolloffPoint "
        "spectralSkewness spectralSlope spectralSpread pitch "
        "harmonicRatio zerocrossrate shortTimeEnergy").split()
    DESCRIPTORS = (
        "spectralCentroid spectralCrest spectralDecrease "
        "spectralEntropy spectralFlatness spectralFlux "
        "spectralKurtosis spectralRolloffPoint "
        "spectralSkewness spectralSlope spectralSpread").split()

    def is_afe(v):
        if not is_struct(v):
            return False
        d = v.data[0][0]
        return all(k in d for k in (
            "Window", "OverlapLength", "SampleRate",
            "FFTLength", "SpectralDescriptorInput",
            "FeatureVectorLength", "mfcc", "shortTimeEnergy",
            "ExtractorParameters"))

    def afe_dict(name, v):
        if not is_afe(v):
            err(name, "ورودی audioFeatureExtractor است")
        return v.data[0][0]

    def default_params(feature, sr):
        fr = np.array([[0.0, sr / 2]])
        if feature == "linearSpectrum":
            return {"FrequencyRange": fr,
                    "SpectrumType": "power",
                    "WindowNormalization": scal(1),
                    "ApplyLog": scal(0)}
        if feature in ("melSpectrum", "barkSpectrum",
                       "erbSpectrum"):
            d = {"NumBands": scal(32), "FrequencyRange": fr,
                 "FilterBankNormalization": "bandwidth",
                 "WindowNormalization": scal(1),
                 "SpectrumType": "power",
                 "FilterBankDesignDomain": "linear",
                 "ApplyLog": scal(0)}
            if feature == "erbSpectrum":
                d["NumBands"] = scal(math.ceil(
                    float(hz2erb(sr / 2)) - float(hz2erb(0))))
            if feature == "melSpectrum":
                d["MelStyle"] = "oshaughnessy"
            return d
        if feature in ("mfcc", "gtcc"):
            return {"NumCoeffs": scal(13),
                    "DeltaWindowLength": scal(9),
                    "Rectification": "log"}
        if feature == "spectralFlux":
            return {"NormType": scal(2)}
        if feature == "spectralRolloffPoint":
            return {"Threshold": scal(0.95)}
        if feature == "pitch":
            return {"Method": "NCF",
                    "Range": np.array([[50.0, 400.0]]),
                    "MedianFilterLength": scal(1)}
        if feature == "zerocrossrate":
            return {"Method": "difference", "Level": scal(0),
                    "Threshold": scal(0),
                    "TransitionEdge": "both",
                    "ZeroPositive": scal(0)}
        return {}

    def afe_explicit(d):
        ep = d.get("ExtractorParameters")
        if is_struct(ep):
            return {k: dict(val.data[0][0])
                    for k, val in ep.data[0][0].items()
                    if is_struct(val)}
        return {}

    def afe_params(d, feature):
        sr = float(np.asarray(d["SampleRate"]).ravel()[0])
        p = default_params(feature, sr)
        p.update(afe_explicit(d).get(feature, {}))
        return p

    def afe_fftlen(d, win):
        fft = d.get("FFTLength")
        if fft is not None and np.asarray(fft).size:
            return int(np.asarray(fft).ravel()[0])
        return len(win)

    def afe_feature_length(d, feature):
        sr = float(np.asarray(d["SampleRate"]).ravel()[0])
        win = np.asarray(d["Window"], dtype=float).ravel()
        fftlen = afe_fftlen(d, win)
        if feature == "linearSpectrum":
            p = afe_params(d, feature)
            fr = np.asarray(p["FrequencyRange"],
                            dtype=float).ravel()
            freqs = np.arange(fftlen // 2 + 1) * sr / fftlen
            return int(np.sum((freqs >= fr[0])
                              & (freqs <= fr[1])))
        if feature in ("melSpectrum", "barkSpectrum",
                       "erbSpectrum"):
            p = afe_params(d, feature)
            return int(np.asarray(p["NumBands"]).ravel()[0])
        if feature in ("mfcc", "mfccDelta", "mfccDeltaDelta"):
            p = afe_params(d, "mfcc")
            return int(np.asarray(p["NumCoeffs"]).ravel()[0])
        if feature in ("gtcc", "gtccDelta", "gtccDeltaDelta"):
            p = afe_params(d, "gtcc")
            return int(np.asarray(p["NumCoeffs"]).ravel()[0])
        return 1

    def afe_enabled(d, feature):
        v = d.get(feature)
        return v is not None and bool(np.asarray(v).ravel()[0])

    def afe_sync(d):
        total = sum(afe_feature_length(d, f) for f in FEATURES
                    if afe_enabled(d, f))
        d["FeatureVectorLength"] = scal(total)
        return total

    # D2: handle property assignment hook for mr.py
    # delegate misses to the predecessor hook (see the same
    # fix in ext_compat449: lazy load order can place this
    # hook above side-preloaded setters)
    PREV_ASSIGN_HOOK = getattr(
        _mr, "_HANDLE_STRUCT_ASSIGN_HOOK", None)

    def afe_assign_hook(value, prop, val):
        if not is_afe(value):
            if PREV_ASSIGN_HOOK is not None:
                return PREV_ASSIGN_HOOK(value, prop, val)
            return None
        name = "audioFeatureExtractor"
        d = value.data[0][0]
        if prop == "FeatureVectorLength":
            err(name, "FeatureVectorLength فقط‌خواندنی است")
        if prop in FEATURES:
            d[prop] = np.array([[bool_scalar(name, val, prop)]])
        elif prop == "Window":
            win = window_vec(name, val)
            if float(np.asarray(d["OverlapLength"])
                     .ravel()[0]) >= len(win):
                err(name, "OverlapLength در بازهٔ "
                    "[0, numel(Window)) است")
            d["Window"] = win.reshape(-1, 1)
        elif prop == "OverlapLength":
            ov = int_scalar(name, val, "OverlapLength", lo=0)
            if ov >= np.asarray(d["Window"]).size:
                err(name, "OverlapLength در بازهٔ "
                    "[0, numel(Window)) است")
            d["OverlapLength"] = scal(ov)
        elif prop == "SampleRate":
            d["SampleRate"] = scal(pos_scalar(
                name, val, "SampleRate"))
        elif prop == "FFTLength":
            if isinstance(val, np.ndarray) and val.size == 0:
                d["FFTLength"] = np.empty((0, 0))
            else:
                d["FFTLength"] = scal(int_scalar(
                    name, val, "FFTLength", lo=1))
        elif prop == "SpectralDescriptorInput":
            d["SpectralDescriptorInput"] = text_opt(
                name, val, "SpectralDescriptorInput",
                ["linearSpectrum", "melSpectrum",
                 "barkSpectrum", "erbSpectrum"])
        else:
            err(name, f"ویژگی '{prop}' برای "
                "audioFeatureExtractor نیست")
        afe_sync(d)
        return value

    _mr._HANDLE_STRUCT_ASSIGN_HOOK = afe_assign_hook

    def b_set_params_handle(it, a):
        if a and is_afe(a[0]):
            out = call_orig(it, "setExtractorParameters", a, 1)[0]
            # handle semantics: mutate the original in place
            d = a[0].data[0][0]
            d.clear()
            d.update(out.data[0][0])
            afe_sync(d)
            return a[0]
        return call_orig(it, "setExtractorParameters", a, 1)[0]

    def b_info_sync(it, a):
        if a and is_afe(a[0]):
            afe_sync(a[0].data[0][0])
        requested = it._nout_stack[-1]
        return call_orig(it, "info", a,
                         max(1, requested))[0] \
            if requested <= 1 else multi_out(
                it, call_orig(it, "info", a, requested))

    # ---------- extract (D1) ----------

    def descriptor_value(name, S, freqs, threshold, norm):
        """S bins x frames x channels -> frames x channels.
        Formulas of step 450 (documented Spectral
        Descriptors); first-frame flux is zero."""
        L, M, N = S.shape
        out = np.zeros((M, N))
        for ch in range(N):
            prev = None
            for t in range(M):
                s = S[:, t, ch]
                tot = s.sum()
                cen = float((freqs * s).sum() / tot) \
                    if tot > 0 else 0.0
                var = float(((freqs - cen) ** 2 * s).sum()
                            / tot) if tot > 0 else 0.0
                spr = math.sqrt(max(var, 0.0))
                if name == "spectralCentroid":
                    out[t, ch] = cen
                elif name == "spectralSpread":
                    out[t, ch] = spr
                elif name == "spectralSkewness":
                    out[t, ch] = float(
                        ((freqs - cen) ** 3 * s).sum()
                        / (spr ** 3 * tot)) \
                        if tot > 0 and spr > 0 else 0.0
                elif name == "spectralKurtosis":
                    out[t, ch] = float(
                        ((freqs - cen) ** 4 * s).sum()
                        / (spr ** 4 * tot)) \
                        if tot > 0 and spr > 0 else 0.0
                elif name == "spectralEntropy":
                    if tot > 0 and L > 1:
                        p = s[s > 0] / tot
                        out[t, ch] = float(
                            -(p * np.log(p)).sum()
                            / math.log(L))
                elif name == "spectralFlatness":
                    if tot > 0 and np.all(s > 0):
                        out[t, ch] = float(
                            math.exp(np.log(s).mean())
                            / s.mean())
                elif name == "spectralCrest":
                    out[t, ch] = float(s.max() / s.mean()) \
                        if tot > 0 else 0.0
                elif name == "spectralSlope":
                    if L > 1:
                        df = freqs - freqs.mean()
                        out[t, ch] = float(
                            (df * (s - s.mean())).sum()
                            / (df * df).sum())
                elif name == "spectralDecrease":
                    if L > 1 and s[1:].sum() > 0:
                        k = np.arange(1, L, dtype=float)
                        out[t, ch] = float(
                            ((s[1:] - s[0]) / k).sum()
                            / s[1:].sum())
                elif name == "spectralRolloffPoint":
                    if tot > 0:
                        i = int(np.searchsorted(
                            np.cumsum(s), threshold * tot))
                        out[t, ch] = freqs[min(i, L - 1)]
                elif name == "spectralFlux":
                    base = s if prev is None else prev
                    out[t, ch] = float(
                        np.sum(np.abs(s - base) ** norm)
                        ** (1.0 / norm))
                    prev = s
        return out

    def afe_extract(it, afe, audio):
        name = "extract"
        d = afe_dict(name, afe)
        afe_sync(d)
        if isinstance(audio, TableArray) or is_struct(audio) \
                or text_of(audio) is not None:
            err(name, "extract(aFE,audioIn) سیگنال عددی "
                "می‌خواهد؛ صورت datastore در این خانه نیست")
        sig = channels(name, audio, "audioIn")
        win = np.asarray(d["Window"], dtype=float).ravel()
        overlap = int(np.asarray(d["OverlapLength"])
                      .ravel()[0])
        fs = float(np.asarray(d["SampleRate"]).ravel()[0])
        fftlen = afe_fftlen(d, win)
        if fftlen < len(win):
            err(name, "FFTLength از طول پنجره کوچک‌تر نیست")
        starts = frame_starts(name, sig.shape[0], len(win),
                              overlap)
        nframes = len(starts)
        nchan = sig.shape[1]
        total = int(np.asarray(d["FeatureVectorLength"])
                    .ravel()[0])
        if nframes == 0 or total == 0:
            out = np.zeros((nframes, total, nchan))
            return out[:, :, 0] if nchan == 1 else out
        spectra = {}

        def spectrum(kind):
            if kind not in spectra:
                p = afe_params(d, kind)
                if kind == "linearSpectrum":
                    fr = tuple(np.asarray(
                        p["FrequencyRange"],
                        dtype=float).ravel())
                    spectra[kind] = linear_spectrum(
                        sig, win, overlap, fftlen, fs, fr,
                        p["SpectrumType"],
                        bool(np.asarray(p["WindowNormalization"])
                             .ravel()[0]),
                        bool(np.asarray(p.get(
                            "ApplyLog", scal(0))).ravel()[0]),
                        name)[:2]
                else:
                    spectra[kind] = auditory_spectrum(
                        kind, sig, win, overlap, fftlen, fs,
                        p, name)[:2]
            return spectra[kind]

        def cepstral_feature(base):
            kind = "melSpectrum" if base == "mfcc" \
                else "erbSpectrum"
            S, _f = spectrum(kind)
            p = afe_params(d, base)
            coeffs = cepstral(
                S, int(np.asarray(p["NumCoeffs"]).ravel()[0]),
                p["Rectification"], name)
            dwin = int(np.asarray(p["DeltaWindowLength"])
                       .ravel()[0])
            delta, _ = delta_core(name, coeffs, dwin, None)
            ddelta, _ = delta_core(name, delta, dwin, None)
            return coeffs, delta, ddelta

        blocks = {}
        for feature in FEATURES:
            if not afe_enabled(d, feature):
                continue
            if feature in ("linearSpectrum", "melSpectrum",
                           "barkSpectrum", "erbSpectrum"):
                S, _f = spectrum(feature)
                blocks[feature] = np.transpose(S, (1, 0, 2))
            elif feature in ("mfcc", "mfccDelta",
                             "mfccDeltaDelta"):
                coeffs, delta, ddelta = cepstral_feature("mfcc")
                blocks[feature] = {"mfcc": coeffs,
                                   "mfccDelta": delta,
                                   "mfccDeltaDelta": ddelta}[
                                       feature]
            elif feature in ("gtcc", "gtccDelta",
                             "gtccDeltaDelta"):
                coeffs, delta, ddelta = cepstral_feature("gtcc")
                blocks[feature] = {"gtcc": coeffs,
                                   "gtccDelta": delta,
                                   "gtccDeltaDelta": ddelta}[
                                       feature]
            elif feature in DESCRIPTORS:
                kind = d["SpectralDescriptorInput"]
                S, freqs = spectrum(kind)
                threshold = float(np.asarray(afe_params(
                    d, "spectralRolloffPoint")["Threshold"])
                    .ravel()[0])
                norm = int(np.asarray(afe_params(
                    d, "spectralFlux")["NormType"]).ravel()[0])
                vals = descriptor_value(feature, S, freqs,
                                        threshold, norm)
                blocks[feature] = vals[:, None, :]
            elif feature == "pitch":
                p = afe_params(d, "pitch")
                f0 = call_orig(it, "pitch", [
                    sig, scal(fs), "Method", p["Method"],
                    "Range", np.asarray(p["Range"], dtype=float),
                    "WindowLength", scal(len(win)),
                    "OverlapLength", scal(overlap),
                    "MedianFilterLength",
                    scal(float(np.asarray(
                        p["MedianFilterLength"]).ravel()[0]))],
                    1)[0]
                blocks[feature] = np.asarray(
                    f0, dtype=float)[:, None, :]
            elif feature == "harmonicRatio":
                hr = call_orig(it, "harmonicRatio", [
                    sig, scal(fs), "Window",
                    win.reshape(-1, 1),
                    "OverlapLength", scal(overlap)], 1)[0]
                blocks[feature] = np.asarray(
                    hr, dtype=float)[:, None, :]
            elif feature == "zerocrossrate":
                p = afe_params(d, "zerocrossrate")
                rate = call_orig(it, "zerocrossrate", [
                    sig, "WindowLength", scal(len(win)),
                    "OverlapLength", scal(overlap),
                    "Method", p["Method"],
                    "Level", scal(float(np.asarray(p["Level"])
                                        .ravel()[0])),
                    "Threshold", scal(float(np.asarray(
                        p["Threshold"]).ravel()[0])),
                    "TransitionEdge", p["TransitionEdge"],
                    "ZeroPositive", scal(float(np.asarray(
                        p["ZeroPositive"]).ravel()[0]))], 1)[0]
                blocks[feature] = np.asarray(
                    rate, dtype=float).reshape(
                        nframes, 1, nchan)
            elif feature == "shortTimeEnergy":
                fr = framed(sig, win, starts)
                blocks[feature] = (fr ** 2).sum(
                    axis=1)[:, None, :]
        out = np.concatenate(
            [blocks[f] for f in FEATURES if f in blocks],
            axis=1)
        return out[:, :, 0] if nchan == 1 else out

    def b_extract(it, a):
        if a and is_afe(a[0]):
            if len(a) != 2:
                err("extract", "extract(aFE,audioIn) دو ورودی "
                    "می‌خواهد؛ گزینه‌های datastore در این "
                    "خانه نیست")
            return afe_extract(it, a[0], a[1])
        return call_orig(it, "extract", a, 1)[0]

    # ---------- zerocrossrate timetable (D5) ----------

    def b_zcr(it, a):
        if a and isinstance(a[0], TableArray):
            tt = a[0]
            if not getattr(tt, "is_timetable", False):
                err("zerocrossrate", "ورودی جدول زمانی "
                    "(timetable) است، نه table")
            cols = []
            for col_name, col in zip(tt.names, tt.cols):
                arr = num("zerocrossrate", col,
                          f"ستون {col_name}", ndim=2)
                if arr.ndim == 1:
                    arr = arr.reshape(-1, 1)
                cols.append(arr)
            if not cols:
                err("zerocrossrate", "timetable ستون عددی "
                    "می‌خواهد")
            sig = np.hstack(cols)
            requested = it._nout_stack[-1]
            outs = call_orig(it, "zerocrossrate",
                             [sig] + list(a[1:]),
                             max(1, requested))
            return outs[0] if requested <= 1 else multi_out(
                it, outs)
        requested = it._nout_stack[-1]
        outs = call_orig(it, "zerocrossrate", a,
                         max(1, requested))
        return outs[0] if requested <= 1 else multi_out(
            it, outs)

    # ---------- registration ----------

    S = {}

    def add(nm, fn, help_text, arity):
        S[nm] = (fn, help_text, arity, cat)

    add("gtcc", b_gtcc,
        "[coeffs,delta,deltaDelta,loc] = gtcc(audioIn,fs,"
        "Name,Value)\nضرایب کپسترال گاماتون: هر سطر coeffs یک "
        "قاب و ستون نخست log-energy است (LogEnergy پیش‌فرض "
        "'append'؛ 'replace' و 'ignore' نیز هست). گزینه‌ها: "
        "Window (پیش‌فرض hamming(round(0.03*fs),'periodic')) "
        "و OverlapLength (پیش‌فرض round(0.02*fs)) و "
        "NumCoeffs (پیش‌فرض 13) و FrequencyRange (پیش‌فرض "
        "[50,min(8000,fs/2)]) و FFTLength و Rectification "
        "('log' پیش‌فرض یا 'cubic-root') و "
        "DeltaWindowLength (پیش‌فرض 9). delta و deltaDelta "
        "با audioDelta و loc آخرین نمونهٔ هر قاب است.\n"
        "مثال: c = gtcc(sin(2*pi*440*(0:15999)'/16000),16000)",
        (-1, 4))
    add("audioDelta", b_audio_delta,
        "[delta,finalCondition] = audioDelta(x,"
        "deltaWindowLength,initialCondition)\nدلتای ویژگی "
        "صوتی در راستای بعد نخست: شیب کمترین‌مربعات علّی با "
        "تأخیر floor(W/2) و ضریب ۲ برابر تعریف کتابی. "
        "deltaWindowLength پیش‌فرض 9 و فرد بزرگ‌تر از 2 و "
        "initialCondition پیش‌فرض [] یعنی حالت صفر با "
        "W-1 سطر است؛ finalCondition حالت پایانی برای "
        "جریان است.\n"
        "مثال: d = audioDelta((1:10)',5)",
        (-1, 2))
    add("designAuditoryFilterBank", b_design_fb,
        "[filterBank,Fc,BW] = designAuditoryFilterBank(fs,"
        "Name,Value)\nبانک فیلتر شنیداری حوزهٔ بسامد: "
        "filterBank باند در نقطهٔ بسامد، Fc مرکز باندها و BW "
        "پهنای آن‌ها بر حسب Hz. گزینه‌ها: FrequencyScale "
        "('mel' پیش‌فرض یا 'bark' یا 'erb') و FFTLength "
        "(پیش‌فرض 1024) و NumBands (پیش‌فرض mel/bark برابر "
        "32 و erb برابر ceil(hz2erb(hi)-hz2erb(lo))) و "
        "FrequencyRange (پیش‌فرض [0,fs/2]) و Normalization "
        "('bandwidth' پیش‌فرض یا 'area' یا 'none') و "
        "OneSided (پیش‌فرض true) و FilterBankDesignDomain "
        "('linear' پیش‌فرض یا 'warped') و MelStyle "
        "('oshaughnessy' پیش‌فرض یا 'slaney').\n"
        "مثال: [fb,cf] = designAuditoryFilterBank(44100)",
        (-1, 3))
    # overrides (delta 0): dispatch / handle / timetable
    add("extract", b_extract,
        "features = extract(aFE,audioIn)  یا  "
        "newStr = extract(str,pat)\nاگر ورودی نخست "
        "audioFeatureExtractor باشد ویژگی‌های صوتی هر قاب "
        "در ستون‌های info برمی‌گردد (قاب در "
        "FeatureVectorLength در کانال)؛ وگرنه extract "
        "رشته‌ای است: همهٔ رخدادهای ناهم‌پوشان pat لفظی یا "
        "نویسهٔ جایگاه pos.\n"
        "مثال: aFE = audioFeatureExtractor('mfcc',true); "
        "f = extract(aFE,sin(2*pi*440*(0:7999)'/44100))",
        ARITY.get("extract", (2, 1)))
    add("zerocrossrate", b_zcr,
        "[rate,count,indices] = zerocrossrate(x,Name,Value)"
        "  یا  zerocrossrate(TT,Name,Value)\nنرخ گذر از صفر "
        "سیگنال عددی یا ستون‌های عددی timetable (هر ستون "
        "کانال مستقل). گزینه‌ها Method ('difference' "
        "پیش‌فرض یا 'comparison') و WindowLength و "
        "OverlapLength و Level و Threshold و "
        "TransitionEdge و ZeroPositive و InitialState.\n"
        "مثال: r = zerocrossrate([1;-1;1;-1])",
        ARITY.get("zerocrossrate", (-1, 3)))
    add("setExtractorParameters", b_set_params_handle,
        "setExtractorParameters(aFE,feature,Name,Value)\n"
        "پارامترهای یک ویژگی audioFeatureExtractor را "
        "درجا می‌نشاند (شیء handle است؛ انتساب لازم نیست و "
        "صورت انتسابی هم همان شیء را می‌دهد)؛ بی پارامتر "
        "یعنی بازگشت به پیش‌فرض.\n"
        "مثال: aFE = audioFeatureExtractor('pitch',true); "
        "setExtractorParameters(aFE,'pitch','Method','SRH')",
        ARITY.get("setExtractorParameters", (-1, 1)))
    add("info", b_info_sync,
        HELP.get("info", "[idx,params] = info(aFE)"),
        ARITY.get("info", (-1, 2)))
    add("audioFeatureExtractor",
        lambda it, a: call_orig(
            it, "audioFeatureExtractor", a, 1)[0],
        "aFE = audioFeatureExtractor(Name,Value)  یا  "
        "aFE = audioFeatureExtractor\nاستخراج‌گر ویژگی صوتی "
        "handle: Window (پیش‌فرض hamming(1024,'periodic')) "
        "و OverlapLength (512) و SampleRate (44100) و "
        "FFTLength ([]) و SpectralDescriptorInput "
        "('linearSpectrum') و FeatureVectorLength "
        "فقط‌خواندنی و ویژگی‌های منطقی از linearSpectrum "
        "تا shortTimeEnergy (همه پیش‌فرض false) که با "
        "aFE.mfcc=true نیز نشانده می‌شوند. ویژگی‌ها با "
        "extract و نگاشت ستون‌ها با info و پارامترها با "
        "setExtractorParameters است.\n"
        "مثال: aFE = audioFeatureExtractor('SampleRate',"
        "16000,'mfcc',true)",
        ARITY.get("audioFeatureExtractor", (-1, 1)))
    return S
