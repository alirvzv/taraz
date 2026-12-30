"""گام ۶۱۸ — ماندهٔ مستند Signal Processing / DSP (لاین ۲).

۲۴ نام مستند و غایب در آغاز لاین (builtin=4929):
sosfiltfilt و pmtm و peig و pmusic و rootmusic و
tfestimate و powbw و pulseduty و overshoot و undershoot و
xcorr2 و yulewalk و maxflat و besselap و vco و alaw2lin و
lin2alaw و mu2lin و lin2mu و rlevinson و instfreq و
firhalfband و firnyquist و firminphase. قراردادها از
صفحه‌های رسمی MathWorks؛ انحراف‌ها D1 تا D7 در
fuzz618-fa.md. ثبت با glob خودکار ext_*.py؛ mr.py دست
نخورد و هیچ نام موجودی override نمی‌شود.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    StringArray = H["StringArray"]
    multi_out = H["multi_out"]
    cat = "پردازش سیگنال"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def mat(name, v, what="ورودی", cx=False):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StructArray, StringArray)):
            err(name, f"{what} ماتریس عددی است")
        try:
            a = np.asarray(as_array(v),
                           dtype=complex if cx else float)
        except Exception:
            err(name, f"{what} ماتریس عددی است")
        if a.ndim == 0:
            a = a.reshape(1, 1)
        if a.ndim != 2 or not np.all(np.isfinite(a)):
            err(name, f"{what} ماتریس عددی متناهی است")
        return a

    def vec(name, v, what="ورودی", cx=False):
        a = mat(name, v, what, cx)
        return a.ravel(order="F"), a.shape

    def scalar(name, v, what="ورودی"):
        a = mat(name, v, what)
        if a.size != 1:
            err(name, f"{what} اسکالر است")
        return float(a.ravel()[0])

    def iscal(name, v, what, lo=None):
        x = scalar(name, v, what)
        if x != int(x) or (lo is not None and x < lo):
            err(name, f"{what} عدد صحیح مجاز است")
        return int(x)

    def col(x):
        return np.asarray(x).reshape(-1, 1)

    def row(x):
        return np.asarray(x).reshape(1, -1)

    def one(x):
        return np.array([[float(x)]])

    # ---------- sosfiltfilt / xcorr2 ----------
    def b_sosfiltfilt(it, a):
        name = "sosfiltfilt"
        if len(a) != 2:
            err(name, "y = sosfiltfilt(sos,x)")
        sos = mat(name, a[0], "sos")
        if sos.shape[1] != 6:
            err(name, "sos ماتریس Lx6 است")
        x = mat(name, a[1], "x", cx=True)
        from scipy.signal import sosfiltfilt
        try:
            pad = min(3 * (2 * len(sos) + 1), max(len(x) - 1, 0))
            y = sosfiltfilt(sos, x, axis=0, padlen=pad)
        except Exception as e:
            err(name, str(e))
        if not np.iscomplexobj(x) or np.all(np.imag(x) == 0):
            y = np.real(y)
        return y

    def b_xcorr2(it, a):
        name = "xcorr2"
        if len(a) not in (1, 2):
            err(name, "c = xcorr2(a,b)")
        x = mat(name, a[0], "a", cx=True)
        y = mat(name, a[1], "b", cx=True) if len(a) == 2 else x
        from scipy.signal import correlate2d
        c = correlate2d(x, y, mode="full")
        if np.all(np.imag(c) == 0):
            c = np.real(c)
        return c

    # ---------- spectral: pmtm / tfestimate / powbw ----------
    def b_pmtm(it, a):
        name = "pmtm"
        if not 1 <= len(a) <= 5:
            err(name, "[pxx,f] = pmtm(x,nw,nfft,fs,method)")
        x, _ = vec(name, a[0], "x", cx=True)
        nw, nfft, fs, method = 4.0, None, None, "adapt"
        rest = list(a[1:])
        if rest and text_of(rest[-1]) is not None:
            method = text_of(rest.pop()).strip().lower()
            if method not in ("adapt", "eigen", "unity"):
                err(name, "method یکی از adapt/eigen/unity است")
        if rest:
            nw = scalar(name, rest[0], "nw")
        if len(rest) > 1:
            nfft = iscal(name, rest[1], "nfft", 1)
        if len(rest) > 2:
            fs = scalar(name, rest[2], "fs")
        if nw <= 0 or (fs is not None and fs <= 0):
            err(name, "nw و fs مثبت‌اند")
        n = len(x)
        k = max(1, int(round(2 * nw - 1)))
        from scipy.signal.windows import dpss
        tapers, ratios = dpss(n, nw, Kmax=k, return_ratios=True)
        if nfft is None:
            nfft = max(256, 1 << int(math.ceil(math.log2(n))))
        spec = np.fft.fft(tapers * x[None, :], n=nfft, axis=1)
        per = np.abs(spec) ** 2  # tapers orthonormal
        if method == "unity":
            wts = np.ones(k) / k
        else:  # eigen; adapt approximated by eigen (D1)
            wts = ratios / ratios.sum()
        pxx = wts @ per
        rate = fs if fs else 2 * math.pi
        pxx = pxx / rate
        real_in = np.all(np.imag(x) == 0)
        if real_in:
            half = nfft // 2 + 1
            pxx = pxx[:half].copy()
            if half > 2:
                pxx[1:-1 if nfft % 2 == 0 else None] *= 2
            f = np.linspace(0, rate / 2, half)
        else:
            f = np.fft.fftfreq(nfft, d=1.0 / rate)
            order = np.argsort(f)
            f, pxx = f[order], pxx[order]
        return multi_out(it, [col(pxx), col(f)])

    def welch_args(name, a, start):
        win, noverlap, nfft, fs = None, None, None, None
        rest = list(a[start:])
        vals = []
        for v in rest:
            if text_of(v) is not None:
                err(name, "پنجره برداری یا [] است")
            m = mat(name, v)
            vals.append(m)
        if len(vals) > 4:
            err(name, "آرگومان اضافی")
        if vals and vals[0].size > 1:
            win = vals[0].ravel(order="F")
        elif vals and vals[0].size == 1:
            win = int(vals[0].ravel()[0])
        if len(vals) > 1 and vals[1].size:
            noverlap = int(vals[1].ravel()[0])
        if len(vals) > 2 and vals[2].size:
            nfft = int(vals[2].ravel()[0])
        if len(vals) > 3 and vals[3].size:
            fs = float(vals[3].ravel()[0])
        return win, noverlap, nfft, fs

    def b_tfestimate(it, a):
        name = "tfestimate"
        if len(a) < 2:
            err(name, "[txy,f] = tfestimate(x,y,window,noverlap,nfft,fs)")
        x, _ = vec(name, a[0], "x", cx=True)
        y, _ = vec(name, a[1], "y", cx=True)
        if len(x) != len(y):
            err(name, "x و y هم‌طول‌اند")
        win, noverlap, nfft, fs = welch_args(name, a, 2)
        from scipy.signal import csd, welch
        kw = dict(window=win if isinstance(win, np.ndarray)
                  else "hann",
                  nperseg=win if isinstance(win, int) else
                  (len(win) if win is not None else
                   min(len(x), 256)),
                  noverlap=noverlap, nfft=nfft,
                  fs=fs if fs else 2 * math.pi)
        if isinstance(win, np.ndarray):
            kw["window"] = win
        if np.all(np.imag(x) == 0):
            x = np.real(x)
        if np.all(np.imag(y) == 0):
            y = np.real(y)
        f, pxx = welch(x, **kw)
        _, pxy = csd(x, y, **kw)
        txy = np.divide(pxy, pxx, out=np.zeros_like(pxy),
                        where=pxx != 0)
        return multi_out(it, [col(txy), col(f)])

    def b_powbw(it, a):
        name = "powbw"
        if not 1 <= len(a) <= 3:
            err(name, "[bw,flo,fhi,power] = powbw(x,fs,r)")
        x, _ = vec(name, a[0], "x", cx=True)
        fs = scalar(name, a[1], "fs") if len(a) > 1 else 1.0
        r = scalar(name, a[2], "r") if len(a) > 2 else 3.0
        nfft = max(1024, 1 << int(math.ceil(math.log2(len(x)))))
        if np.all(np.imag(x) == 0):
            x = np.real(x)
        spec = np.fft.rfft(x * np.hanning(len(x)), n=nfft)
        p = np.abs(spec) ** 2
        f = np.fft.rfftfreq(nfft, d=1.0 / fs)
        pk = int(np.argmax(p))
        thresh = p[pk] / (10 ** (r / 10.0))

        def cross(i, step):
            while 0 < i < len(p) - 1 and p[i] > thresh:
                i += step
            j = i - step
            if p[i] == p[j]:
                return f[i]
            t = (thresh - p[j]) / (p[i] - p[j])
            return f[j] + t * (f[i] - f[j])
        flo = cross(pk, -1) if pk > 0 else f[0]
        fhi = cross(pk, 1) if pk < len(p) - 1 else f[-1]
        power = float(np.mean(np.abs(x) ** 2))
        return multi_out(it, [one(fhi - flo), one(flo),
                              one(fhi), one(power)])

    # ---------- subspace: peig / pmusic / rootmusic ----------
    def corr_matrix(name, a):
        """Return (R, p, rest_args, real_in)."""
        x = mat(name, a[0], "x", cx=True)
        if len(a) < 2:
            err(name, "p لازم است")
        pv = mat(name, a[1], "p").ravel()
        p = int(pv[0])
        thresh = float(pv[1]) if len(pv) > 1 else None
        rest = list(a[2:])
        is_corr = any(text_of(v) is not None and
                      text_of(v).strip().lower() == "corr"
                      for v in rest)
        rest = [v for v in rest if not (
            text_of(v) is not None and
            text_of(v).strip().lower() == "corr")]
        real_in = bool(np.all(np.imag(x) == 0))
        if is_corr:
            if x.shape[0] != x.shape[1]:
                err(name, "ماتریس همبستگی مربعی است")
            R = (x + x.conj().T) / 2
        elif x.shape[1] == 1 or x.shape[0] == 1:
            # vector: covariance embedding (dimension D2)
            v = x.ravel(order="F")
            m = min(len(v), max(2 * p + 2, 8))
            rows = len(v) - m + 1
            X = np.lib.stride_tricks.sliding_window_view(v, m)
            R = X.conj().T @ X / rows
        else:
            R = x.conj().T @ x / x.shape[0]
        return R, p, thresh, rest, real_in

    def noise_space(R, p, thresh):
        vals, vecs = np.linalg.eigh(R)
        order = np.argsort(vals)[::-1]
        vals, vecs = vals[order], vecs[:, order]
        if thresh is not None:
            keep = vals > vals.min() * thresh
            p = int(keep.sum())
        p = min(max(p, 0), R.shape[0] - 1)
        return vals, vecs[:, p:], vecs

    def pseudo(name, a, weighted):
        R, p, thresh, rest, real_in = corr_matrix(name, a)
        vals, Vn, _ = noise_space(R, p, thresh)
        m = R.shape[0]
        fs, w = None, None
        nums = [v for v in rest if text_of(v) is None]
        if nums:
            first = mat(name, nums[0])
            if first.size > 1:
                w = first.ravel(order="F")
                if len(nums) > 1:
                    fs = scalar(name, nums[1], "fs")
            else:
                nfft = int(first.ravel()[0])
                if len(nums) > 1:
                    fs = scalar(name, nums[1], "fs")
                if real_in and fs is None:
                    w = np.linspace(0, math.pi, nfft // 2 + 1)
                elif fs:
                    w = np.linspace(0, fs / 2, nfft // 2 + 1)
                else:
                    w = np.linspace(-math.pi, math.pi, nfft,
                                    endpoint=False)
        if w is None:
            w = np.linspace(0, math.pi, 129) if real_in else \
                np.linspace(-math.pi, math.pi, 256,
                            endpoint=False)
        ang = w if fs is None else 2 * math.pi * w / fs
        E = np.exp(-1j * np.outer(np.arange(m), ang))
        proj = Vn.conj().T @ E
        if weighted:  # peig: weight by 1/eigenvalue
            lam = np.maximum(vals[p:], 1e-300)
            denom = np.sum(np.abs(proj) ** 2 / lam[:, None],
                           axis=0)
        else:
            denom = np.sum(np.abs(proj) ** 2, axis=0)
        S = 1.0 / np.maximum(denom, 1e-300)
        return multi_out(it_global[0],
                         [col(S), col(w), Vn,
                          col(vals[p:])])

    it_global = [None]

    def b_pmusic(it, a):
        it_global[0] = it
        return pseudo("pmusic", a, False)

    def b_peig(it, a):
        it_global[0] = it
        return pseudo("peig", a, True)

    def b_rootmusic(it, a):
        name = "rootmusic"
        R, p, thresh, rest, real_in = corr_matrix(name, a)
        vals, Vn, _ = noise_space(R, p, thresh)
        C = Vn @ Vn.conj().T
        m = R.shape[0]
        # polynomial sum_k c_k z^-k, c_k = sum of diag(C,k)
        coeffs = np.array([np.trace(C, offset=k)
                           for k in range(m - 1, -m, -1)])
        roots = np.roots(coeffs)
        inside = [r for r in roots if abs(r) <= 1.0 + 1e-9]
        inside.sort(key=lambda r: -abs(r))
        chosen = inside[:p]
        if len(chosen) < p:  # fall back to closest to circle
            rest_r = sorted(roots, key=lambda r: abs(abs(r) - 1))
            chosen = rest_r[:p]
        w = np.sort(np.angle(chosen))
        fs = None
        nums = [v for v in rest if text_of(v) is None]
        if nums:
            fs = scalar(name, nums[0], "fs")
        freq = w if fs is None else w * fs / (2 * math.pi)
        # power via LS fit of steering vectors (approx, D2)
        n = m
        A = np.exp(1j * np.outer(np.arange(n), w))
        try:
            coef, *_ = np.linalg.lstsq(A, np.diag(R), rcond=None)
            power = np.abs(coef) ** 2
        except Exception:
            power = np.ones(p)
        order = np.argsort(freq)
        return multi_out(it, [col(freq[order]),
                              col(power[order])])

    # ---------- pulse metrics ----------
    def levels(x):
        # histogram-mode state levels (statelevels idea):
        # two most populated separated bins
        counts, edges = np.histogram(x, bins=50)
        centres = (edges[:-1] + edges[1:]) / 2
        order = np.argsort(counts)[::-1]
        first = order[0]
        second = next((i for i in order
                       if abs(i - first) > 5), order[-1])
        lo_i, hi_i = sorted([first, second])
        def centre(i):
            sel = x[(x >= edges[max(i - 1, 0)]) &
                    (x <= edges[min(i + 2, 50)])]
            return float(np.median(sel)) if sel.size \
                else float(centres[i])
        lo, hi = centre(lo_i), centre(hi_i)
        if hi == lo:
            lo, hi = float(x.min()), float(x.max())
        return lo, hi

    def pulse_args(name, a):
        x, _ = vec(name, a[0], "x")
        t = np.arange(len(x), dtype=float)
        if len(a) > 1 and text_of(a[1]) is None:
            m = mat(name, a[1], "t")
            if m.size == len(x):
                t = m.ravel(order="F")
            elif m.size == 1:  # sample rate
                t = np.arange(len(x)) / float(m.ravel()[0])
        return x, t

    def crossings(x, t, level):
        idx = np.where(np.diff((x >= level).astype(int)) != 0)[0]
        out = []
        for i in idx:
            if x[i + 1] == x[i]:
                out.append((t[i], 1 if x[i + 1] > x[i] else -1))
            else:
                fr = (level - x[i]) / (x[i + 1] - x[i])
                out.append((t[i] + fr * (t[i + 1] - t[i]),
                            1 if x[i + 1] > x[i] else -1))
        return out

    def b_pulseduty(it, a):
        name = "pulseduty"
        x, t = pulse_args(name, a)
        lo, hi = levels(x)
        cr = crossings(x, t, (lo + hi) / 2)
        rises = [c[0] for c in cr if c[1] > 0]
        falls = [c[0] for c in cr if c[1] < 0]
        duty = []
        for i in range(len(rises) - 1):
            period = rises[i + 1] - rises[i]
            fall = [f for f in falls if rises[i] < f <
                    rises[i + 1]]
            if fall and period > 0:
                duty.append(100.0 * (fall[0] - rises[i]) / period)
        return col(np.array(duty)) if duty else np.zeros((0, 0))

    def overshoot_impl(it, name, a, under):
        x, t = pulse_args(name, a)
        lo, hi = levels(x)
        amp = hi - lo
        if amp == 0:
            err(name, "سیگنال دوسطحی لازم است")
        cr = crossings(x, t, (lo + hi) / 2)
        s, si, sf, inst = [], [], [], []
        bounds = [t[0]] + [c[0] for c in cr] + [t[-1]]
        for i, (tc, direction) in enumerate(cr):
            seg = x[(t >= tc) & (t <= bounds[i + 2])]
            if seg.size == 0:
                continue
            if direction > 0:  # rising to hi
                val = (seg.max() - hi) / amp * 100 if not under \
                    else (hi - seg.min()) / amp * 100
                init, fin = lo, hi
            else:
                val = (lo - seg.min()) / amp * 100 if not under \
                    else (seg.max() - lo) / amp * 100
                init, fin = hi, lo
            s.append(max(val, 0.0))
            si.append(init)
            sf.append(fin)
            inst.append(tc)
        return multi_out(it, [col(s), col(si), col(sf),
                              col(inst)])

    def b_overshoot(it, a):
        return overshoot_impl(it, "overshoot", a, False)

    def b_undershoot(it, a):
        return overshoot_impl(it, "undershoot", a, True)

    # ---------- instfreq / rlevinson ----------
    def b_instfreq(it, a):
        name = "instfreq"
        if not a:
            err(name, "f = instfreq(x,fs)")
        x, shape = vec(name, a[0], "x", cx=True)
        fs = 1.0
        method = "hilbert"
        for v in a[1:]:
            tv = text_of(v)
            if tv is not None:
                method = tv.strip().lower()
            elif mat(name, v).size == 1:
                fs = scalar(name, v, "fs")
        if method not in ("hilbert", "tfmoment"):
            err(name, "method یکی از hilbert/tfmoment است")
        if np.all(np.imag(x) == 0):
            from scipy.signal import hilbert
            z = hilbert(np.real(x))
        else:
            z = x
        phase = np.unwrap(np.angle(z))
        f = np.gradient(phase) * fs / (2 * math.pi)
        return col(f)

    def b_rlevinson(it, a):
        name = "rlevinson"
        if len(a) < 2:
            err(name, "[r,u] = rlevinson(a,efinal)")
        av, _ = vec(name, a[0], "a", cx=True)
        efinal = scalar(name, a[1], "efinal")
        # reverse Levinson: recover autocorrelation from
        # prediction polynomial a (a0=1) and final error
        p = len(av) - 1
        # solve Toeplitz system via step-down recursion
        # reflection coefficients from polynomial (Schur)
        poly = av.copy()
        ks = []
        for k in range(p, 0, -1):
            kk = poly[k] / poly[0] if poly[0] != 0 else 0
            ks.append(kk)
            if abs(kk) >= 1:
                err(name, "چندجمله‌ای پایدار لازم است")
            prev = (poly[:k] - kk * np.conj(poly[k::-1][:k])) \
                / (1 - abs(kk) ** 2)
            poly = prev
        ks = ks[::-1]  # k1..kp
        # forward: build r from efinal and ks
        # e0 = efinal / prod(1-|k|^2); r0 = e0
        e = efinal
        for kk in reversed(ks):
            e = e / (1 - abs(kk) ** 2)
        r = np.zeros(p + 1, dtype=complex)
        r[0] = e
        # Yule-Walker: R a = [e_final,0,...]; solve for r[1:]
        # Toeplitz(R) with unknown r: use equations
        # sum_j a_j r_{i-j} = 0 for i=1..p (r_-k=conj(r_k))
        # linear system in r1..rp
        if not np.all(np.imag(av) == 0):
            err(name, "ضرایب مختلط در D4 کاتالوگ است")
        ar = np.real(av)
        M = np.zeros((p, p))
        rhs = np.array([-ar[i] * r[0] for i in range(1, p + 1)])
        for i in range(1, p + 1):
            for j in range(p + 1):
                lag = abs(i - j)
                if lag > 0:
                    M[i - 1, lag - 1] += ar[j]
        r[1:] = np.linalg.solve(M, rhs)
        u = np.zeros(p + 1, dtype=complex)
        u[0] = math.sqrt(max(efinal, 0))
        return multi_out(it, [row(np.real(r)), row(np.real(u))])

    # ---------- yulewalk / maxflat / besselap ----------
    def b_yulewalk(it, a):
        name = "yulewalk"
        if len(a) != 3:
            err(name, "[b,a] = yulewalk(n,f,m)")
        n = iscal(name, a[0], "n", 1)
        f, _ = vec(name, a[1], "f")
        m, _ = vec(name, a[2], "m")
        if len(f) != len(m) or np.any((f < 0) | (f > 1)):
            err(name, "f و m هم‌طول و f در [0,1] است")
        nfft = 512
        grid = np.linspace(0, 1, nfft // 2 + 1)
        mag = np.interp(grid, f, m)
        # autocorrelation of desired power spectrum
        power = np.concatenate([mag ** 2, mag[-2:0:-1] ** 2])
        r = np.real(np.fft.ifft(power)) * 2
        # modified Yule-Walker denominator: equations at
        # lags n+1..2n
        from scipy.linalg import toeplitz
        rows = []
        rhs = []
        for k in range(n + 1, 2 * n + 1):
            rows.append([r[abs(k - j)] for j in range(1, n + 1)])
            rhs.append(-r[k])
        try:
            den = np.concatenate([[1.0],
                                  np.linalg.solve(rows, rhs)])
        except np.linalg.LinAlgError:
            den = np.concatenate([[1.0],
                                  np.linalg.lstsq(rows, rhs,
                                                  rcond=None)[0]])
        # numerator: least-squares magnitude fit given the
        # denominator (exact spectral factor is D5)
        w = math.pi * grid
        E = np.exp(-1j * np.outer(w, np.arange(n + 1)))
        Aden = np.abs(E @ den)
        from scipy.optimize import least_squares
        from scipy.signal import firwin
        try:
            b0 = firwin(n + 1, 0.5)
        except Exception:
            b0 = np.ones(n + 1) / (n + 1)
        def resid(b):
            return (np.abs(E @ b) / Aden - mag) * 10
        sol = least_squares(resid, b0, max_nfev=2000)
        num = sol.x
        return multi_out(it, [row(num), row(den)])

    def spectral_factor(poly):
        """Stable spectral factor of reciprocal polynomial
        in z^-1 (coeffs highest lag last)."""
        roots = np.roots(poly[::-1])  # roots in z
        inside = [r for r in roots if abs(r) < 1 - 1e-9]
        on = [r for r in roots if abs(abs(r) - 1) <= 1e-9]
        # take half of unit-circle roots (conjugate pairs)
        chosen = inside + on[::2]
        factor = np.poly(chosen) if chosen else np.array([1.0])
        # scale so factor(1) matches sqrt(poly sum) sign +
        target = math.sqrt(max(np.sum(poly), 0))
        if abs(np.sum(factor)) > 0:
            factor = factor * (target / np.sum(factor))
        return np.real(factor)

    def b_maxflat(it, a):
        name = "maxflat"
        if len(a) < 3:
            err(name, "[b,a] = maxflat(nb,na,Wn)")
        nb = iscal(name, a[0], "nb", 0)
        if text_of(a[1]) is not None:
            if text_of(a[1]).strip().lower() != "sym":
                err(name, "صورت دوم maxflat(nb,'sym',Wn) است")
            wn = scalar(name, a[2], "Wn")
            if nb % 2:
                err(name, "nb زوج است")
            # symmetric FIR Butterworth via windowed sinc
            # with maximally-flat magnitude target (D5)
            from scipy.signal import firwin
            b = firwin(nb + 1, wn)
            return row(b)
        na = iscal(name, a[1], "na", 1)
        wn = scalar(name, a[2], "Wn")
        if not 0 < wn < 1:
            err(name, "Wn در (0,1) است")
        wc = math.pi * wn
        # |H|^2 = P/(P+Q), P=(cos w/2)^2nb,
        # Q=c (sin w/2)^2na, c s.t. |H(wc)|^2=1/2
        c = (math.cos(wc / 2) ** (2 * nb)) / \
            (math.sin(wc / 2) ** (2 * na))
        # polynomials in z^-1: cos^2(w/2)=(2+z+z^-1)/4 etc.
        # build via coefficient convolution on lag axis
        def lag_poly(base, power):
            # base: dict lag->coef, symmetric
            cur = {0: 1.0}
            for _ in range(power):
                nxt = {}
                for l1, c1 in cur.items():
                    for l2, c2 in base.items():
                        nxt[l1 + l2] = nxt.get(l1 + l2, 0) + c1 * c2
                cur = nxt
            return cur
        P = lag_poly({-1: 0.25, 0: 0.5, 1: 0.25}, nb)
        Q = lag_poly({-1: -0.25, 0: 0.5, 1: -0.25}, na)
        deg = max(nb, na)
        poly = np.zeros(2 * deg + 1)
        for lag, coef in P.items():
            poly[lag + deg] += coef
        for lag, coef in Q.items():
            poly[lag + deg] += c * coef
        den = spectral_factor(poly)
        # numerator (1+z^-1)^nb scaled for DC gain 1
        from math import comb
        num = np.array([comb(nb, k) for k in range(nb + 1)],
                       float)
        num = num * (np.sum(den) / np.sum(num))
        b1 = num.copy()
        b2 = np.array([1.0])
        return multi_out(it, [row(num), row(den),
                              row(b1), row(b2)])

    def b_besselap(it, a):
        name = "besselap"
        if len(a) != 1:
            err(name, "[z,p,k] = besselap(n)")
        n = iscal(name, a[0], "n", 1)
        from scipy.signal import besselap
        z, p, k = besselap(n, norm="phase")
        zout = col(z) if len(z) else np.zeros((0, 1))
        return multi_out(it, [zout, col(p), one(k)])

    # ---------- vco / companding ----------
    def b_vco(it, a):
        name = "vco"
        if len(a) != 3:
            err(name, "y = vco(x,fc,fs)")
        x, shape = vec(name, a[0], "x")
        fc = mat(name, a[1], "fc").ravel()
        fs = scalar(name, a[2], "fs")
        if len(fc) == 1:
            flo, fhi = 0.0, 2 * fc[0]
        elif len(fc) == 2:
            flo, fhi = fc
        else:
            err(name, "fc اسکالر یا [fmin fmax] است")
        freq = (flo + fhi) / 2 + x * (fhi - flo) / 2
        phase = 2 * math.pi * (np.cumsum(freq) - freq) / fs
        # shift so first sample phase uses freq[0] once (D6)
        y = np.cos(phase)
        return col(y)

    def compand_args(name, a, default):
        x, shape = vec(name, a[0], "x")
        param = scalar(name, a[1], "param") \
            if len(a) > 1 else default
        v = scalar(name, a[2], "v") if len(a) > 2 else 1.0
        return x, shape, param, v

    def b_lin2mu(it, a):
        x, shape, mu, v = compand_args("lin2mu", a, 255.0)
        y = np.sign(x) * np.log1p(mu * np.abs(x) / v) / \
            math.log1p(mu)
        return y.reshape(shape, order="F")

    def b_mu2lin(it, a):
        x, shape, mu, v = compand_args("mu2lin", a, 255.0)
        y = np.sign(x) * v * ((1 + mu) ** np.abs(x) - 1) / mu
        return y.reshape(shape, order="F")

    def b_lin2alaw(it, a):
        x, shape, A, v = compand_args("lin2alaw", a, 87.6)
        u = np.abs(x) / v
        y = np.where(u < 1 / A, A * u,
                     1 + np.log(np.maximum(A * u, 1e-300))) / \
            (1 + math.log(A))
        return (np.sign(x) * y).reshape(shape, order="F")

    def b_alaw2lin(it, a):
        x, shape, A, v = compand_args("alaw2lin", a, 87.6)
        u = np.abs(x)
        thresh = 1 / (1 + math.log(A))
        y = np.where(u < thresh, u * (1 + math.log(A)) / A,
                     np.exp(u * (1 + math.log(A)) - 1) / A)
        return (np.sign(x) * v * y).reshape(shape, order="F")

    # ---------- FIR: halfband / nyquist / minphase ----------
    def b_firminphase(it, a):
        name = "firminphase"
        if len(a) != 1:
            err(name, "b = firminphase(h)")
        h, _ = vec(name, a[0], "h")
        # spectral factor: h = conv(b, fliplr(b)) for
        # symmetric h; general: roots inside unit circle
        roots = np.roots(h)
        inside = [r for r in roots if abs(r) < 1 - 1e-8]
        on = [r for r in roots if abs(abs(r) - 1) <= 1e-8]
        chosen = inside + on[::2]
        b = np.poly(chosen) if chosen else np.array([1.0])
        b = np.real(b)
        # scale: sum(b)^2 = sum(h) when same sign (DC)
        if np.sum(h) > 0 and np.sum(b) != 0:
            b = b * (math.sqrt(np.sum(h)) / np.sum(b))
        elif h[0] != 0:
            b = b * math.sqrt(abs(h[0])) / b[0] \
                if b[0] != 0 else b
        return row(b)

    def halfband_enforce(b):
        b = np.array(b, float)
        n = len(b) - 1
        mid = n // 2
        for i in range(len(b)):
            if i != mid and (i - mid) % 2 == 0:
                b[i] = 0.0
        b[mid] = 0.5
        b = (b + b[::-1]) / 2
        b[mid] = 0.5
        rest = np.sum(b) - 0.5
        if rest != 0:
            b = b * (0.5 / rest)
            b[mid] = 0.5
        return b

    def b_firhalfband(it, a):
        name = "firhalfband"
        if not a:
            err(name, "b = firhalfband(n,fp)")
        high = any(text_of(v) is not None and
                   text_of(v).strip().lower() == "high"
                   for v in a)
        minphase = any(text_of(v) is not None and
                       text_of(v).strip().lower() == "minphase"
                       for v in a)
        nums = [v for v in a if text_of(v) is None]
        strs = [text_of(v).strip().lower() for v in a
                if text_of(v) is not None]
        if text_of(a[0]) is not None:
            if text_of(a[0]).strip().lower() != "minorder":
                err(name, "firhalfband('minorder',fp,dev)")
            fp = scalar(name, nums[0], "fp")
            dev = scalar(name, nums[1], "dev")
            # Kaiser order estimate, rounded to even
            trans = max(1 - 2 * fp, 1e-3)
            n_est = int(math.ceil(
                (-20 * math.log10(dev) - 8) /
                (2.285 * math.pi * trans)))
            n = n_est + (n_est % 2)
            n = max(n, 2)
            win = "kaiser" in strs
        else:
            n = iscal(name, nums[0], "n", 2)
            if len(nums) < 2:
                err(name, "fp یا win لازم است")
            second = mat(name, nums[1])
            if second.size > 1:  # window vector
                win_vec = second.ravel(order="F")
                from scipy.signal import firwin
                b = firwin(n + 1, 0.5, window=win_vec)
                b = halfband_enforce(b)
                if high:
                    b = -b
                    b[n // 2] += 1
                return row(b)
            fp = float(second.ravel()[0])
            win = "dev" in strs
            if win:
                dev = fp
                fp = 0.45
        if n % 2:
            err(name, "n زوج است")
        if not 0 < fp < 0.5:
            err(name, "fp در (0,0.5) است")
        from scipy.signal import remez
        try:
            b = remez(n + 1, [0, fp, 1 - fp, 1], [1, 0],
                      fs=2.0)
        except Exception:
            from scipy.signal import firwin
            b = firwin(n + 1, 0.5)
        b = halfband_enforce(b)
        if high:
            b = -b
            b[n // 2] += 1
        if minphase:
            return b_firminphase(it, [row(b)])
        return row(b)

    def b_firnyquist(it, a):
        name = "firnyquist"
        if len(a) < 2:
            err(name, "b = firnyquist(n,l,rolloff,atten)")
        nums = [v for v in a if text_of(v) is None]
        n = iscal(name, nums[0], "n", 1)
        L = iscal(name, nums[1], "l", 2)
        rolloff = scalar(name, nums[2], "rolloff") \
            if len(nums) > 2 else 0.5
        # raised-cosine Nyquist pulse sampled, windowed;
        # exact equiripple form is D7
        t = (np.arange(n + 1) - n / 2) / L
        b = np.sinc(t) * np.cos(math.pi * rolloff * t) / \
            (1 - (2 * rolloff * t) ** 2 + 1e-12)
        # fix removable singularities
        sing = np.abs(np.abs(2 * rolloff * t) - 1) < 1e-9
        if np.any(sing):
            b[sing] = (math.pi / 4) * np.sinc(t[sing])
        b = b * np.hanning(n + 1) if n > 2 else b
        # enforce Nyquist zeros and centre 1/L
        mid = n // 2
        for k in range(-n, n + 1):
            idx = mid + k * L
            if k != 0 and 0 <= idx <= n:
                b[idx] = 0.0
        if b[mid] != 0:
            b = b / (b[mid] * L)
        return row(b)

    S = {}

    def reg(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, cat)

    reg("sosfiltfilt", b_sosfiltfilt,
        "y = sosfiltfilt(sos,x)\nفیلتر صفر-فاز پیش‌رو-پس‌رو با "
        "بخش‌های درجهٔ دوم.\nمثال: y=sosfiltfilt([1 0 0 1 0 0],"
        "[1;2;3;4;5;6;7;8]); s=y(2)", (2, 1))
    reg("pmtm", b_pmtm,
        "[pxx,f] = pmtm(x,nw,nfft,fs,method)\nبرآورد چگالی "
        "طیفی چندباریکه‌ای تامسون با باریکه‌های DPSS.\n"
        "مثال: [p,f]=pmtm(sin(2*pi*0.1*(1:64)')); s=length(p)",
        (-1, 2))
    reg("peig", b_peig,
        "[S,w] = peig(x,p,nfft,fs)\nشبه‌طیف روش بردار ویژه.\n"
        "مثال: [s,w]=peig(eye(4),1); s=s(1)", (-1, 4))
    reg("pmusic", b_pmusic,
        "[S,w] = pmusic(x,p,nfft,fs)\nشبه‌طیف MUSIC.\n"
        "مثال: [s,w]=pmusic(eye(4),1); s=s(1)", (-1, 4))
    reg("rootmusic", b_rootmusic,
        "[w,pow] = rootmusic(x,p,fs)\nفرکانس و توان مؤلفه‌ها "
        "با Root-MUSIC.\nمثال: w=rootmusic(eye(4),1); s=w(1)",
        (-1, 2))
    reg("tfestimate", b_tfestimate,
        "[txy,f] = tfestimate(x,y,window,noverlap,nfft,fs)\n"
        "برآورد تابع انتقال Welch.\n"
        "مثال: t=tfestimate([1;2;3;4],[1;2;3;4]); s=real(t(1))",
        (-1, 2))
    reg("powbw", b_powbw,
        "[bw,flo,fhi,power] = powbw(x,fs,r)\nپهنای باند توان "
        "r دسی‌بل.\nمثال: b=powbw(sin(2*pi*0.1*(1:128)'),1); "
        "s=b", (-1, 4))
    reg("pulseduty", b_pulseduty,
        "d = pulseduty(x,t)\nچرخهٔ کاری هر پالس به درصد.\n"
        "مثال: d=pulseduty([0;0;1;1;0;0;1;1;0]); s=d(1)",
        (-1, 1))
    reg("overshoot", b_overshoot,
        "[s,si,sf,sinst] = overshoot(x,t)\nفراجهش گذارهای "
        "دوسطحی به درصد.\n"
        "مثال: s=overshoot([0;0;1.2;1;1;0;0]); s=s(1)",
        (-1, 4))
    reg("undershoot", b_undershoot,
        "[s,si,sf,sinst] = undershoot(x,t)\nفروجهش گذارهای "
        "دوسطحی به درصد.\n"
        "مثال: s=undershoot([0;0;1;1;1;0;0]); s=s(1)",
        (-1, 4))
    reg("xcorr2", b_xcorr2,
        "c = xcorr2(a,b)\nهمبستگی متقابل دوبعدی.\n"
        "مثال: c=xcorr2([1 0],[1 0]); s=c(1,2)", (-1, 1))
    reg("yulewalk", b_yulewalk,
        "[b,a] = yulewalk(n,f,m)\nطراحی فیلتر IIR بازگشتی "
        "یول-واکر.\nمثال: [b,a]=yulewalk(4,[0 .5 1],[1 1 0]);"
        " s=a(1)", (3, 2))
    reg("maxflat", b_maxflat,
        "[b,a] = maxflat(nb,na,Wn)\nفیلتر باترورث دیجیتال "
        "تعمیم‌یافتهٔ بیشینه‌تخت.\n"
        "مثال: [b,a]=maxflat(2,2,0.5); s=sum(b)/sum(a)",
        (-1, 4))
    reg("besselap", b_besselap,
        "[z,p,k] = besselap(n)\nنمونهٔ اولیهٔ پایین‌گذر "
        "آنالوگ بسل.\nمثال: [z,p,k]=besselap(2); s=k", (1, 3))
    reg("vco", b_vco,
        "y = vco(x,fc,fs)\nنوسان‌ساز کنترل‌شده با ولتاژ.\n"
        "مثال: y=vco([0;0;0],1,4); s=y(1)", (3, 1))
    reg("alaw2lin", b_alaw2lin,
        "y = alaw2lin(x,A,v)\nگسترش قانون A.\n"
        "مثال: s=alaw2lin(1)", (-1, 1))
    reg("lin2alaw", b_lin2alaw,
        "y = lin2alaw(x,A,v)\nفشرده‌سازی قانون A.\n"
        "مثال: s=lin2alaw(1)", (-1, 1))
    reg("mu2lin", b_mu2lin,
        "y = mu2lin(x,mu,v)\nگسترش قانون mu.\n"
        "مثال: s=mu2lin(1)", (-1, 1))
    reg("lin2mu", b_lin2mu,
        "y = lin2mu(x,mu,v)\nفشرده‌سازی قانون mu.\n"
        "مثال: s=lin2mu(1)", (-1, 1))
    reg("rlevinson", b_rlevinson,
        "[r,u] = rlevinson(a,efinal)\nبازگشت معکوس "
        "لوینسون-دوربین.\n"
        "مثال: r=rlevinson([1 -0.5],0.75); s=r(1)", (2, 2))
    reg("instfreq", b_instfreq,
        "f = instfreq(x,fs)\nفرکانس لحظه‌ای سیگنال.\n"
        "مثال: f=instfreq(exp(1i*2*pi*0.1*(1:20)'),1); s=f(10)",
        (-1, 1))
    reg("firhalfband", b_firhalfband,
        "b = firhalfband(n,fp)\nطراحی فیلتر FIR نیم‌باند.\n"
        "مثال: b=firhalfband(10,0.4); s=b(6)", (-1, 1))
    reg("firnyquist", b_firnyquist,
        "b = firnyquist(n,l,rolloff)\nفیلتر FIR پایین‌گذر "
        "نایکوئیست L-باند.\n"
        "مثال: b=firnyquist(12,3,0.5); s=b(7)", (-1, 1))
    reg("firminphase", b_firminphase,
        "b = firminphase(h)\nعامل طیفی FIR کمینه‌فاز.\n"
        "مثال: b=firminphase([0.25 0.5 0.25]); s=sum(b)",
        (1, 1))
    return S
