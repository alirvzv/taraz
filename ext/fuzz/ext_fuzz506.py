"""گام ۵۰۶ — ماندهٔ Wavelet Toolbox (لاین ۲).

نام‌های اصلی dwt/idwt/wavedec/waverec/cwt/icwt/modwt و جز آن
از پیش در هسته بودند؛ سی نام مستند غایب این گام ساخته شد:
swt/iswt/swt2/iswt2 (تبدیل ایستا با گسترش دوره‌ای)،
waveinfo/scal2frq/centfrq، wthcoef/wthcoef2، upwlev/upwlev2،
wnoisest/wdcbm2/wdenoise2، wavefun2، wrev/wshift/wkeep،
wcoherence، wsst/iwsst، cwtft/icwtft،
modwpt/imodwpt/modwptdetails و موجک‌های تحلیلی
gauswavf/cmorwavf/morlet/mexhhat. قرارداد هر نام از
صفحه‌های رسمی MathWorks خوانده شد؛ شاهد fuzz_506.py است:
بازسازی دقیق و پایستگی انرژی (Parseval) تبدیل ایستا و
بستهٔ MODWT، فرمول Fa=Fc/(a*DELTA)، آستانه‌های مستند،
همدوسی واحد برای سیگنال‌های یکسان و مکان قلهٔ بسامدی
سینوسی. خانواده‌های پشتیبانی‌شده همان هسته است: haar و
db1 تا db10 و sym4 و coif1؛ پیش‌فرض‌های fk18 و bior4.4 و
جز آن در fuzz506-fa.md با D1 تا D8 کاتالوگ شده‌اند.
"""


def register(H):
    import math
    import re

    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    cat = "سیگنال و FFT"

    def err(msg):
        raise EvalError(msg)

    # ---------- argument helpers ----------
    def num_mat(v, name, what, complex_ok=False):
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.dtype == object or a.ndim != 2 \
                or a.size == 0 \
                or (np.iscomplexobj(a) and not complex_ok) \
                or not np.all(np.isfinite(a)):
            err(f"{name}: {what} ماتریس عددی متناهی باشد")
        return np.asarray(a, dtype=complex if complex_ok
                          else float)

    def num_vec(v, name, what):
        a = num_mat(v, name, what)
        if min(a.shape) != 1:
            err(f"{name}: {what} بردار عددی باشد")
        return a.ravel(order="F").copy()

    def scalar_num(v, name, what):
        a = num_mat(v, name, what)
        if a.size != 1:
            err(f"{name}: {what} اسکالر عددی باشد")
        return float(a.ravel()[0])

    def scalar_int(v, name, what, lo=None, hi=None):
        x = scalar_num(v, name, what)
        if x != int(x) or (lo is not None and x < lo) \
                or (hi is not None and x > hi):
            err(f"{name}: {what} عدد صحیح باشد، {x} آمد")
        return int(x)

    def text_arg(v, name, what):
        t = text_of(v)
        if t is None:
            err(f"{name}: {what} رشته باشد")
        return t.strip()

    def row(v):
        return np.asarray(v, dtype=float).reshape(1, -1)

    def scal(v):
        return np.array([[float(v)]])

    def name_values(args, name, allowed):
        opts = {}
        rest = list(args)
        while rest:
            key = text_arg(rest[0], name, "گزینه")
            if len(rest) < 2:
                err(f"{name}: گزینهٔ '{key}' مقدار می‌خواهد")
            if key.lower() not in allowed:
                err(f"{name}: گزینهٔ '{key}' شناخته نیست")
            opts[key.lower()] = rest[1]
            rest = rest[2:]
        return opts

    # ---------- filter bank (same families as the core) ----
    _cache = {}

    def lod_of(key):
        if key in _cache:
            return _cache[key]
        if key in ("haar", "db1"):
            lod = np.array([1.0, 1.0]) / np.sqrt(2.0)
            canon = "haar"
        elif re.fullmatch(r"db([2-9]|10)", key):
            from mr import daub_coeffs as daub
            lod = np.asarray(daub(int(key[2:])), dtype=float) \
                [::-1].copy()
            canon = key
        elif key == "sym4":
            lod = np.array(
                [0.03222310060407815, -0.012603967262037833,
                 -0.09921954357693522, 0.29785779560527736,
                 0.8037387518059161, 0.49761866763201545,
                 -0.02963552764599851,
                 -0.07576571478927333])[::-1].copy()
            canon = key
        elif key == "coif1":
            lod = np.array(
                [-0.01565572811320666, -0.07273261960772927,
                 0.38486484703417495, 0.8525720204020061,
                 0.33789766183660336, -0.07273261917875344])
            canon = key
        else:
            return None
        _cache[key] = (canon, lod)
        return canon, lod

    def filters_of(wname, name):
        got = lod_of(wname.strip().lower())
        if got is None:
            err(f"{name}: موجک '{wname}' پشتیبانی نمی‌شود؛ "
                "'haar' و 'db1' تا 'db10' و 'sym4' و 'coif1'، "
                "یا فیلترها را بده (خانواده‌های bior و sym/coif "
                "دیگر ساخته نشده‌اند)")
        canon, lod = got
        lf = len(lod)
        hid = np.array([-((-1.0) ** k) * lod[lf - 1 - k]
                        for k in range(lf)])
        return canon, lod, hid, lod[::-1].copy(), \
            hid[::-1].copy()

    def parse_pair(args, i, name, kind="d"):
        """args[i] wname, or args[i],args[i+1] filter pair for
        kind 'd' (LoD,HiD) or 'r' (LoR,HiR).
        Returns (lod,hid,lor,hir,used)."""
        if i >= len(args):
            err(f"{name}: نام موجک یا جفت فیلتر می‌خواهد")
        t = text_of(args[i])
        if t is not None:
            _, lod, hid, lor, hir = filters_of(t, name)
            return lod, hid, lor, hir, 1
        if i + 1 >= len(args):
            err(f"{name}: دو فیلتر هم‌طول می‌خواهد")
        f1 = num_vec(args[i], name, "فیلتر نخست")
        f2 = num_vec(args[i + 1], name, "فیلتر دوم")
        if len(f1) != len(f2) or len(f1) < 2 or len(f1) % 2:
            err(f"{name}: دو فیلتر هم‌طول زوج با دست‌کم دو "
                "مؤلفه باشند")
        if kind == "d":
            return f1, f2, f1[::-1].copy(), f2[::-1].copy(), 2
        return f1[::-1].copy(), f2[::-1].copy(), f1, f2, 2

    # ---------- decimated core (sym half-point) ----------
    def dwt1(x, lod, hid):
        n, lf = len(x), len(lod)
        cnt = (n + lf - 1) // 2
        pad = lf + 2
        idx0 = np.arange(-pad, n + pad)
        j = idx0 % (2 * n)
        ext = x[np.where(j < n, j, 2 * n - 1 - j)]
        idx = (pad + 2 * np.arange(cnt)[:, None] + 1
               - np.arange(lf)[None, :])
        return ext[idx] @ lod, ext[idx] @ hid

    def idwt1(ca, cd, lor, hir, length):
        ua = np.zeros(2 * len(ca)); ua[::2] = ca
        ud = np.zeros(2 * len(cd)); ud[::2] = cd
        full = np.convolve(ua, lor) + np.convolve(ud, hir)
        return full[len(lor) - 2:len(lor) - 2 + length]

    def dwt2_core(X, lod, hid):
        def along(M, axis):
            lo = np.apply_along_axis(
                lambda v: dwt1(v, lod, hid)[0], axis, M)
            hi = np.apply_along_axis(
                lambda v: dwt1(v, lod, hid)[1], axis, M)
            return lo, hi
        row_lo, row_hi = along(X, 1)
        ca, cv = along(row_lo, 0)
        ch, cd = along(row_hi, 0)
        return ca, ch, cv, cd

    def idwt2_core(ca, ch, cv, cd, lor, hir, shape):
        def inv_axis(lo, hi, length, axis):
            lo = np.moveaxis(lo, axis, 0)
            hi = np.moveaxis(hi, axis, 0)
            cols = [idwt1(lo[:, j], hi[:, j], lor, hir, length)
                    for j in range(lo.shape[1])]
            return np.moveaxis(np.column_stack(cols), 0, axis)
        row_lo = inv_axis(ca, cv, shape[0], 0)
        row_hi = inv_axis(ch, cd, shape[0], 0)
        return inv_axis(row_lo, row_hi, shape[1], 1)

    def parse_cl(a, i, name):
        C = num_vec(a[i], name, "C")
        Lraw = num_vec(a[i + 1], name, "L")
        if len(Lraw) < 3 or np.any(Lraw != np.round(Lraw)) \
                or np.any(Lraw < 1):
            err(f"{name}: L طول‌های صحیح مثبت باشد")
        L = [int(v) for v in Lraw]
        if sum(L[:-1]) != len(C):
            err(f"{name}: مجموع طول‌های L با شمار C نمی‌خواند")
        return C, L

    def segments(C, L):
        """(approx, [D1..DN], offsets) from C/L."""
        nlev = len(L) - 2
        offs, pos = [], 0
        for ln in L[:-1]:
            offs.append(pos); pos += ln
        details = []
        for j in range(1, nlev + 1):
            o = offs[nlev - j + 1]
            details.append(C[o:o + L[nlev - j + 1]])
        return C[:L[0]], details, offs

    def parse_cs(a, i, name):
        C = num_vec(a[i], name, "C")
        Sraw = num_mat(a[i + 1], name, "S")
        if Sraw.shape[1] != 2 or Sraw.shape[0] < 3 \
                or np.any(Sraw != np.round(Sraw)) \
                or np.any(Sraw < 1):
            err(f"{name}: S ماتریس اندازه‌ها باشد")
        S = [(int(r), int(c)) for r, c in Sraw]
        nlev = len(S) - 2
        total = S[0][0] * S[0][1] + sum(
            3 * S[j][0] * S[j][1] for j in range(1, nlev + 1))
        if total != len(C):
            err(f"{name}: اندازه‌های S با شمار C نمی‌خواند")
        return C, S

    def segments2(C, S):
        """(approx, {level:(H,V,D)}, offsets[level]=(oh,ov,od))"""
        nlev = len(S) - 2
        pos = S[0][0] * S[0][1]
        approx = C[:pos].reshape(S[0], order="F")
        details, offs = {}, {}
        for j in range(nlev, 0, -1):
            shp = S[nlev - j + 1]
            cnt = shp[0] * shp[1]
            trio, oo = [], []
            for _ in range(3):
                trio.append(C[pos:pos + cnt].reshape(
                    shp, order="F"))
                oo.append(pos); pos += cnt
            details[j] = tuple(trio)
            offs[j] = tuple(oo)
        return approx, details, offs

    def thresh(x, sorh, thr):
        if sorh == "h":
            return np.where(np.abs(x) > thr, x, 0.0)
        return np.sign(x) * np.maximum(np.abs(x) - thr, 0.0)

    # ---------- stationary (a trous, periodic) ----------
    def swt1_level(x, lod, hid, step):
        n, lf = len(x), len(lod)
        idx = (np.arange(n)[:, None] + step
               - step * np.arange(lf)[None, :]) % n
        return x[idx] @ lod, x[idx] @ hid

    def iswt1_level(a, d, lod, hid, step):
        # adjoint of swt1_level, halved: |Lo|^2+|Hi|^2 = 2
        n, lf = len(a), len(lod)
        idx = (np.arange(n)[:, None] - step
               + step * np.arange(lf)[None, :]) % n
        return 0.5 * (a[idx] @ lod + d[idx] @ hid)

    def swt_core(x, level, lod, hid):
        swa, swd, cur = [], [], x
        for j in range(1, level + 1):
            cur, d = swt1_level(cur, lod, hid, 2 ** (j - 1))
            swa.append(cur); swd.append(d)
        return np.array(swa), np.array(swd)

    def iswt_core(swa_last, swd, lod, hid):
        cur = swa_last
        for j in range(len(swd), 0, -1):
            cur = iswt1_level(cur, swd[j - 1], lod, hid,
                              2 ** (j - 1))
        return cur

    def b_swt(it, a):
        name = "swt"
        if len(a) < 3:
            err("swt سه ورودی می‌خواهد: swc = swt(x,n,'db2')")
        x = num_vec(a[0], name, "x")
        level = scalar_int(a[1], name, "n", 1, 30)
        if len(x) % (2 ** level):
            err(f"swt: 2^n طول x را تقسیم کند؛ طول {len(x)} "
                f"بر {2 ** level} بخش‌پذیر نیست")
        lod, hid, _, _, used = parse_pair(a, 2, name, "d")
        if len(a) != 2 + used:
            err("swt: ورودی اضافه شناخته نیست")
        swa, swd = swt_core(x, level, lod, hid)
        requested = it._nout_stack[-1] \
            if getattr(it, "_nout_stack", None) else 1
        if requested >= 2:
            return multi_out(it, [swa, swd])
        return np.vstack([swd, swa[-1:]])

    def b_iswt(it, a):
        name = "iswt"
        if len(a) < 2:
            err("iswt دو ورودی می‌خواهد: x = iswt(swc,'db2')")
        # SWA,SWD form when second arg is a numeric matrix
        if len(a) >= 3 and text_of(a[1]) is None:
            swa = num_mat(a[0], name, "swa")
            swd = num_mat(a[1], name, "swd")
            if swa.shape[1] != swd.shape[1]:
                err("iswt: swa و swd هم‌پهنا باشند")
            lod, hid, _, _, used = parse_pair(a, 2, name, "r")
            # parse_pair 'r' returns lod=LoR reversed back;
            # reconstruction uses the decomposition pair
            if len(a) != 2 + used:
                err("iswt: ورودی اضافه شناخته نیست")
            return row(iswt_core(swa[-1], swd, lod, hid))
        swc = num_mat(a[0], name, "swc")
        if swc.shape[0] < 2:
            err("iswt: swc دست‌کم دو سطر داشته باشد")
        lod, hid, _, _, used = parse_pair(a, 1, name, "r")
        if len(a) != 1 + used:
            err("iswt: ورودی اضافه شناخته نیست")
        return row(iswt_core(swc[-1], swc[:-1], lod, hid))

    def swt2_level(X, lod, hid, step):
        def along(M, axis):
            lo = np.apply_along_axis(
                lambda v: swt1_level(v, lod, hid, step)[0],
                axis, M)
            hi = np.apply_along_axis(
                lambda v: swt1_level(v, lod, hid, step)[1],
                axis, M)
            return lo, hi
        row_lo, row_hi = along(X, 1)
        ca, cv = along(row_lo, 0)
        ch, cd = along(row_hi, 0)
        return ca, ch, cv, cd

    def iswt2_level(ca, ch, cv, cd, lod, hid, step):
        def inv_axis(lo, hi, axis):
            lo = np.moveaxis(lo, axis, 0)
            hi = np.moveaxis(hi, axis, 0)
            cols = [iswt1_level(lo[:, j], hi[:, j], lod, hid,
                                step)
                    for j in range(lo.shape[1])]
            return np.moveaxis(np.column_stack(cols), 0, axis)
        row_lo = inv_axis(ca, cv, 0)
        row_hi = inv_axis(ch, cd, 0)
        return inv_axis(row_lo, row_hi, 1)

    def b_swt2(it, a):
        name = "swt2"
        if len(a) < 3:
            err("swt2 سه ورودی می‌خواهد: "
                "[A,H,V,D] = swt2(X,n,'db2')")
        X = num_mat(a[0], name, "X")
        level = scalar_int(a[1], name, "n", 1, 30)
        if X.shape[0] % (2 ** level) or X.shape[1] % (2 ** level):
            err("swt2: 2^n هر دو بعد X را تقسیم کند")
        lod, hid, _, _, used = parse_pair(a, 2, name, "d")
        if len(a) != 2 + used:
            err("swt2: ورودی اضافه شناخته نیست")
        As, Hs, Vs, Ds, cur = [], [], [], [], X
        for j in range(1, level + 1):
            cur, h, v, d = swt2_level(cur, lod, hid,
                                      2 ** (j - 1))
            As.append(cur); Hs.append(h); Vs.append(v)
            Ds.append(d)
        A = np.stack(As, axis=2); Hm = np.stack(Hs, axis=2)
        Vm = np.stack(Vs, axis=2); Dm = np.stack(Ds, axis=2)
        requested = it._nout_stack[-1] \
            if getattr(it, "_nout_stack", None) else 1
        if requested >= 2:
            return multi_out(it, [A, Hm, Vm, Dm])
        parts = [Hm[:, :, j] for j in range(level)] \
            + [Vm[:, :, j] for j in range(level)] \
            + [Dm[:, :, j] for j in range(level)] + [A[:, :, -1]]
        return np.vstack(parts)

    def _mat3(v, name, what):
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.dtype == object or a.ndim not in (2, 3) \
                or a.size == 0 or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(f"{name}: {what} ماتریس عددی باشد")
        a = np.asarray(a, dtype=float)
        return a[:, :, None] if a.ndim == 2 else a

    def b_iswt2(it, a):
        name = "iswt2"
        if len(a) < 2:
            err("iswt2 ورودی می‌خواهد: x = iswt2(A,H,V,D,'db2')")
        if len(a) >= 5 and text_of(a[1]) is None:
            A = _mat3(a[0], name, "A")
            Hm = _mat3(a[1], name, "H")
            Vm = _mat3(a[2], name, "V")
            Dm = _mat3(a[3], name, "D")
            if not (Hm.shape == Vm.shape == Dm.shape) \
                    or A.shape[:2] != Hm.shape[:2]:
                err("iswt2: A و H و V و D هم‌اندازه باشند")
            lod, hid, _, _, used = parse_pair(a, 4, name, "r")
            if len(a) != 4 + used:
                err("iswt2: ورودی اضافه شناخته نیست")
            cur = A[:, :, -1]
            level = Hm.shape[2]
            for j in range(level, 0, -1):
                cur = iswt2_level(cur, Hm[:, :, j - 1],
                                  Vm[:, :, j - 1],
                                  Dm[:, :, j - 1], lod, hid,
                                  2 ** (j - 1))
            return cur
        err("iswt2 چهار زیرباند می‌خواهد: "
            "x = iswt2(A,H,V,D,'db2')")

    # ---------- analytic wavelets ----------
    def psi_analytic(wname, t):
        """Real analytic wavelets of the legacy cwt: morl,
        mexh, gaus1..gaus8 (derivative of exp(-t^2/2))."""
        if wname == "morl":
            return np.exp(-t ** 2 / 2.0) * np.cos(5.0 * t)
        if wname == "mexh":
            return 2.0 / (math.sqrt(3.0) * math.pi ** 0.25) \
                * (1.0 - t ** 2) * np.exp(-t ** 2 / 2.0)
        m = re.fullmatch(r"gaus([1-8])", wname)
        if m:
            p = int(m.group(1))
            # derivative^p exp(-t^2/2) = (-1)^p He_p(t)
            # exp(-t^2/2), He probabilists' Hermite
            he_prev = np.ones_like(t)
            he = t.copy()
            if p == 1:
                vals = -he
            else:
                for k in range(1, p):
                    he_next = t * he - k * he_prev
                    he_prev, he = he, he_next
                vals = ((-1.0) ** p) * he
            return vals * np.exp(-t ** 2 / 2.0)
        err(f"موجک تحلیلی '{wname}' پشتیبانی نمی‌شود؛ 'morl' "
            "و 'mexh' و 'gaus1' تا 'gaus8'")

    def cascade_phi_psi(wname, name, iters):
        """phi/psi on dyadic grid over [0,lf-1] by refinement.
        Integer phi values: eigenvector of the transition
        matrix, normalised so sum(phi)=1 (integral of phi)."""
        canon, lod, hid, lor, hir = filters_of(wname, name)
        h, g = lor, hir
        support = len(h) - 1
        if canon == "haar":
            vals = np.array([1.0, 0.0])
        else:
            # phi(k) = sqrt2 * sum_m h[m] phi(2k-m), k=0..support
            T = np.zeros((support + 1, support + 1))
            for k in range(support + 1):
                for m in range(len(h)):
                    j = 2 * k - m
                    if 0 <= j <= support:
                        T[k, j] += math.sqrt(2.0) * h[m]
            w, v = np.linalg.eig(T)
            k = int(np.argmin(np.abs(w - 1.0)))
            vals = np.real(v[:, k])
            if abs(vals.sum()) < 1e-12:
                err(f"{name}: مقادیر صحیح phi به دست نیامد")
            vals = vals / vals.sum()
            vals[0] = 0.0
            vals[-1] = 0.0
        for _ in range(iters):
            new = np.zeros(2 * len(vals) - 1)
            new[0::2] = vals
            step = (len(vals) - 1) // support if support else 1
            for i in range(1, len(new), 2):
                tot = 0.0
                for m in range(len(h)):
                    idx = i - m * step
                    if 0 <= idx < len(vals):
                        tot += h[m] * vals[idx]
                new[i] = math.sqrt(2.0) * tot
            vals = new
        den = 2 ** iters
        x = np.arange(support * den + 1) / den
        phi = vals
        psi = np.zeros_like(phi)
        for i in range(len(phi)):
            tot = 0.0
            for m in range(len(g)):
                idx = 2 * i - m * den
                if 0 <= idx < len(phi):
                    tot += g[m] * phi[idx]
            psi[i] = math.sqrt(2.0) * tot
        return phi, psi, x

    def centfrq_value(wname, name, iters=8):
        w = wname.strip().lower()
        m = re.fullmatch(r"cmor([0-9.]+)-([0-9.]+)", w)
        if m:
            return float(m.group(2))
        if w in ("morl", "mexh") or re.fullmatch(r"gaus[1-8]", w):
            t = np.linspace(-8, 8, 16385)
            psi = psi_analytic(w, t)
            dt = t[1] - t[0]
        elif lod_of(w) is not None:
            _, psi, x = cascade_phi_psi(w, name, max(iters, 10))
            dt = x[1] - x[0]
        else:
            err(f"{name}: موجک '{wname}' پشتیبانی نمی‌شود")
        nfft = 262144
        spec = np.abs(np.fft.rfft(psi, n=nfft))
        freqs = np.fft.rfftfreq(nfft, d=dt)
        k = int(np.argmax(spec[1:])) + 1
        # parabolic interpolation of the peak
        if 0 < k < len(spec) - 1:
            y0, y1, y2 = spec[k - 1], spec[k], spec[k + 1]
            den = y0 - 2 * y1 + y2
            shift = 0.5 * (y0 - y2) / den if den else 0.0
        else:
            shift = 0.0
        return float(freqs[k] + shift * (freqs[1] - freqs[0]))

    def b_centfrq(it, a):
        name = "centfrq"
        if not 1 <= len(a) <= 2:
            err("centfrq نام موجک می‌خواهد: fc = centfrq('morl')")
        wname = text_arg(a[0], name, "نام موجک")
        iters = scalar_int(a[1], name, "iter", 0, 12) \
            if len(a) == 2 else 8
        return scal(centfrq_value(wname, name, iters))

    def b_scal2frq(it, a):
        name = "scal2frq"
        if not 2 <= len(a) <= 3:
            err("scal2frq مقیاس و نام موجک می‌خواهد: "
                "f = scal2frq(A,'morl',delta)")
        A = num_mat(a[0], name, "A")
        if np.any(A <= 0):
            err("scal2frq: مقیاس‌ها مثبت باشند")
        wname = text_arg(a[1], name, "نام موجک")
        delta = scalar_num(a[2], name, "delta") \
            if len(a) == 3 else 1.0
        if delta <= 0:
            err("scal2frq: delta مثبت باشد")
        fc = centfrq_value(wname, name)
        return fc / (A * delta)

    FAMILIES = {
        "haar": ("Haar", "متعامد، تکیه‌گاه فشرده، یک گشتاور "
                 "صفرشونده"),
        "db": ("Daubechies", "متعامد، فاز اکسترمم، بیشینه "
               "گشتاور صفرشونده برای پهنای تکیه‌گاه؛ مرتبه N، "
               "پهنای تکیه‌گاه 2N-1، طول فیلتر 2N"),
        "sym": ("Symlets", "متعامد، نزدیک به متقارن؛ مرتبه N"),
        "coif": ("Coiflets", "متعامد، نزدیک به متقارن، "
                 "گشتاورهای صفرشونده برای phi و psi؛ مرتبه N"),
        "bior": ("Biorthogonal spline", "دوسویه؛ مرتبه Nr.Nd"),
        "rbio": ("Reverse biorthogonal", "دوسویهٔ وارونه"),
        "meyr": ("Meyer", "متعامد بی‌فیلتر FIR"),
        "dmey": ("Discrete Meyer", "تقریب گسستهٔ Meyer"),
        "gaus": ("Gaussian", "مشتق‌های گاوسی، مرتبه ۱ تا ۸، "
                 "تکیه‌گاه مؤثر [-5,5]"),
        "mexh": ("Mexican hat", "کلاه مکزیکی، تکیه‌گاه مؤثر "
                 "[-8,8]"),
        "morl": ("Morlet", "مورلت حقیقی exp(-t^2/2)cos(5t)، "
                 "تکیه‌گاه مؤثر [-8,8]"),
        "cgau": ("Complex Gaussian", "گاوسی مختلط"),
        "shan": ("Shannon", "شنون مختلط"),
        "fbsp": ("Frequency B-spline", "بی‌اسپلاین بسامدی"),
        "cmor": ("Complex Morlet", "مورلت مختلط با پارامترهای "
                 "پهنای باند و بسامد مرکزی"),
        "wsys": ("Wavelet packets", "بسته‌های موجک"),
    }

    def b_waveinfo(it, a):
        name = "waveinfo"
        if len(a) > 1:
            err("waveinfo صفر یا یک ورودی می‌خواهد")
        if not a:
            lines = [f"{k}: {v[0]} — {v[1]}"
                     for k, v in FAMILIES.items()]
            return "\n".join(lines)
        w = text_arg(a[0], name, "نام خانواده").lower()
        key = w
        if key not in FAMILIES:
            # specific wavelet name -> its family
            for fam in ("haar", "db", "sym", "coif", "bior",
                        "rbio", "gaus", "cgau", "shan", "fbsp",
                        "cmor", "morl", "mexh", "meyr", "dmey"):
                if w.startswith(fam):
                    key = fam
                    break
            else:
                err(f"waveinfo: خانوادهٔ '{w}' شناخته نیست")
        full, desc = FAMILIES[key]
        return f"{full} ({key}): {desc}"

    def b_wavefun2(it, a):
        name = "wavefun2"
        if not 1 <= len(a) <= 3:
            err("wavefun2 نام موجک می‌خواهد: "
                "[s,w1,w2,w3,xy] = wavefun2('db2',4,0)")
        wname = text_arg(a[0], name, "نام موجک")
        iters = scalar_int(a[1], name, "iter", 0, 10) \
            if len(a) >= 2 else 4
        if len(a) == 3:
            scalar_int(a[2], name, "plot", 0, 1)
        phi, psi, x = cascade_phi_psi(wname, name, iters)
        s = np.outer(phi, phi)
        w1 = np.outer(phi, psi)
        w2 = np.outer(psi, phi)
        w3 = np.outer(psi, psi)
        return multi_out(it, [s, w1, w2, w3, row(x)])

    # ---------- analytic wavelet grids ----------
    def _grid(a, name):
        if len(a) < 3:
            err(f"{name} سه ورودی می‌خواهد: "
                f"[psi,x] = {name}(lb,ub,n)")
        lb = scalar_num(a[0], name, "lb")
        ub = scalar_num(a[1], name, "ub")
        n = scalar_int(a[2], name, "n", 2)
        if not lb < ub:
            err(f"{name}: lb از ub کوچک‌تر باشد")
        return np.linspace(lb, ub, n)

    def b_morlet(it, a):
        x = _grid(a, "morlet")
        if len(a) != 3:
            err("morlet سه ورودی می‌خواهد")
        return multi_out(it, [row(psi_analytic("morl", x)),
                              row(x)])

    def b_mexhhat(it, a):
        x = _grid(a, "mexhhat")
        if len(a) != 3:
            err("mexhhat سه ورودی می‌خواهد")
        return multi_out(it, [row(psi_analytic("mexh", x)),
                              row(x)])

    def b_gauswavf(it, a):
        name = "gauswavf"
        x = _grid(a, name)
        p = 1
        if len(a) == 4:
            if text_of(a[3]) is not None:
                m = re.fullmatch(r"gaus([1-8])",
                                 text_arg(a[3], name, "نام")
                                 .lower())
                if not m:
                    err("gauswavf: نام 'gausN' با N میان ۱ تا ۸")
                p = int(m.group(1))
            else:
                p = scalar_int(a[3], name, "p", 1, 8)
        elif len(a) != 3:
            err("gauswavf سه یا چهار ورودی می‌خواهد")
        # p-th derivative of exp(-x^2), L2-normalised;
        # sign convention: negative derivative for p=2,3
        def deriv(t):
            poly = np.array([1.0])
            for _ in range(p):
                deg = len(poly) - 1
                dp = poly[:-1] * np.arange(deg, 0, -1) \
                    if deg >= 1 else np.zeros(1)
                new = np.zeros(deg + 2)
                new[:len(dp)] += dp
                new[1:] -= 2.0 * poly
                poly = new
            return np.polyval(poly, t) * np.exp(-t ** 2)
        fine = np.linspace(-10, 10, 200001)
        norm = math.sqrt((getattr(np, "trapezoid", None) or np.trapz)(deriv(fine) ** 2, fine))
        psi = deriv(x) / norm
        if p in (2, 3):
            psi = -psi
        return multi_out(it, [row(psi), row(x)])

    def b_cmorwavf(it, a):
        name = "cmorwavf"
        x = _grid(a, name)
        T = scalar_num(a[3], name, "T") if len(a) >= 4 else 1.0
        fc = scalar_num(a[4], name, "fc") \
            if len(a) >= 5 else 1.0
        if len(a) > 5 or T <= 0 or fc <= 0:
            err("cmorwavf: T و fc مثبت باشند")
        psi = (math.pi * T) ** -0.5 \
            * np.exp(2j * math.pi * fc * x) \
            * np.exp(-x ** 2 / T)
        return multi_out(it, [psi.reshape(1, -1), row(x)])

    # ---------- coefficient thresholding ----------
    def _levels_arg(v, name, nlev):
        N = num_vec(v, name, "N")
        if np.any(N != np.round(N)) or np.any(N < 1) \
                or np.any(N > nlev):
            err(f"{name}: N سطح‌هایی میان ۱ تا {nlev} باشد")
        return [int(x) for x in N]

    def b_wthcoef(it, a):
        name = "wthcoef"
        if len(a) < 3:
            err("wthcoef نوع و C و L می‌خواهد: "
                "NC = wthcoef('t',C,L,N,T,'s')")
        typ = text_arg(a[0], name, "نوع").lower()
        C, L = parse_cl(a, 1, name)
        nlev = len(L) - 2
        _, details, offs = segments(C, L)
        NC = C.copy()
        if typ == "a":
            if len(a) != 3:
                err("wthcoef: صورت 'a' سه ورودی می‌خواهد")
            NC[:L[0]] = 0.0
        elif typ == "d":
            if len(a) not in (4, 5):
                err("wthcoef: صورت 'd' چهار یا پنج ورودی "
                    "می‌خواهد")
            levels = _levels_arg(a[3], name, nlev)
            if len(a) == 4:
                for j in levels:
                    o = offs[nlev - j + 1]
                    NC[o:o + L[nlev - j + 1]] = 0.0
            else:
                # rate compression: keep P(i) percent of the
                # largest coefficients at level N(i)
                P = num_vec(a[4], name, "P")
                if len(P) != len(levels) or np.any(P < 0) \
                        or np.any(P > 100):
                    err("wthcoef: P درصدی هم‌طول N میان ۰ تا "
                        "۱۰۰ باشد")
                for j, p in zip(levels, P):
                    d = details[j - 1]
                    keep = int(math.ceil(p / 100.0 * len(d)))
                    o = offs[nlev - j + 1]
                    if keep <= 0:
                        NC[o:o + len(d)] = 0.0
                    elif keep < len(d):
                        thr = np.sort(np.abs(d))[-keep]
                        NC[o:o + len(d)] = np.where(
                            np.abs(d) >= thr, d, 0.0)
        elif typ == "t":
            if len(a) != 6:
                err("wthcoef: صورت 't' شش ورودی می‌خواهد")
            levels = _levels_arg(a[3], name, nlev)
            T = num_vec(a[4], name, "T")
            sorh = text_arg(a[5], name, "sorh").lower()
            if sorh not in ("s", "h") or len(T) != len(levels) \
                    or np.any(T < 0):
                err("wthcoef: T نامنفی هم‌طول N و sorh 's' "
                    "یا 'h' باشد")
            for j, t in zip(levels, T):
                o = offs[nlev - j + 1]
                NC[o:o + L[nlev - j + 1]] = thresh(
                    details[j - 1], sorh, t)
        else:
            err(f"wthcoef: نوع '{typ}' شناخته نیست؛ 'a' یا "
                "'d' یا 't'")
        return multi_out(it, [row(NC), row(L)])

    def b_wthcoef2(it, a):
        name = "wthcoef2"
        if len(a) < 3:
            err("wthcoef2 نوع و C و S می‌خواهد: "
                "NC = wthcoef2('t',C,S,N,T,'s')")
        typ = text_arg(a[0], name, "نوع").lower()
        C, S = parse_cs(a, 1, name)
        nlev = len(S) - 2
        _, details, offs = segments2(C, S)
        NC = C.copy()
        if typ == "a":
            if len(a) != 3:
                err("wthcoef2: صورت 'a' سه ورودی می‌خواهد")
            NC[:S[0][0] * S[0][1]] = 0.0
        elif typ in ("h", "v", "d", "t"):
            idxs = [0, 1, 2] if typ == "t" else \
                [{"h": 0, "v": 1, "d": 2}[typ]]
            if len(a) == 4:
                levels = _levels_arg(a[3], name, nlev)
                for j in levels:
                    for ix in idxs:
                        o = offs[j][ix]
                        cnt = details[j][ix].size
                        NC[o:o + cnt] = 0.0
            elif len(a) == 6:
                levels = _levels_arg(a[3], name, nlev)
                T = num_vec(a[4], name, "T")
                sorh = text_arg(a[5], name, "sorh").lower()
                if sorh not in ("s", "h") \
                        or len(T) != len(levels) \
                        or np.any(T < 0):
                    err("wthcoef2: T نامنفی هم‌طول N و sorh "
                        "'s' یا 'h' باشد")
                for j, t in zip(levels, T):
                    for ix in idxs:
                        o = offs[j][ix]
                        d = details[j][ix].ravel(order="F")
                        NC[o:o + len(d)] = thresh(d, sorh, t)
            else:
                err("wthcoef2: چهار یا شش ورودی می‌خواهد")
        else:
            err(f"wthcoef2: نوع '{typ}' شناخته نیست؛ 'a' یا "
                "'h' یا 'v' یا 'd' یا 't'")
        return multi_out(it, [row(NC),
                              np.array(S, dtype=float)])

    # ---------- single-level reconstruction ----------
    def b_upwlev(it, a):
        name = "upwlev"
        if len(a) < 3:
            err("upwlev سه ورودی می‌خواهد: "
                "[nc,nl,ca] = upwlev(c,l,'db2')")
        C, L = parse_cl(a, 0, name)
        _, _, lor, hir, used = parse_pair(a, 2, name, "r")
        if len(a) != 2 + used:
            err("upwlev: ورودی اضافه شناخته نیست")
        nlev = len(L) - 2
        approx, details, _ = segments(C, L)
        parent = L[-1] if nlev == 1 else L[2]
        new_approx = idwt1(approx, details[nlev - 1], lor, hir,
                           parent)
        if nlev == 1:
            NC, NL = new_approx, [L[-1]]
        else:
            rest = C[L[0] + L[1]:]
            NC = np.concatenate([new_approx, rest])
            NL = [parent] + L[2:]
        return multi_out(it, [row(NC), row(NL), row(approx)])

    def b_upwlev2(it, a):
        name = "upwlev2"
        if len(a) < 3:
            err("upwlev2 سه ورودی می‌خواهد: "
                "[nc,ns,ca] = upwlev2(c,s,'db2')")
        C, S = parse_cs(a, 0, name)
        _, _, lor, hir, used = parse_pair(a, 2, name, "r")
        if len(a) != 2 + used:
            err("upwlev2: ورودی اضافه شناخته نیست")
        nlev = len(S) - 2
        approx, details, _ = segments2(C, S)
        parent = S[-1] if nlev == 1 else S[2]
        new_approx = idwt2_core(approx, *details[nlev], lor,
                                hir, parent)
        if nlev == 1:
            NC = new_approx.ravel(order="F")
            NS = [S[-1]]
        else:
            rest = C[S[0][0] * S[0][1]
                     + 3 * S[1][0] * S[1][1]:]
            NC = np.concatenate(
                [new_approx.ravel(order="F"), rest])
            NS = [parent] + S[2:]
        return multi_out(it, [row(NC),
                              np.array(NS, dtype=float), approx])

    # ---------- noise estimate / Birge-Massart 2-D ----------
    def b_wnoisest(it, a):
        name = "wnoisest"
        if not a:
            err("wnoisest ورودی می‌خواهد: "
                "stdc = wnoisest(C,L,1:2)")
        if isinstance(a[0], CellArray):
            if len(a) != 1:
                err("wnoisest: صورت سلولی یک ورودی می‌خواهد")
            vals = []
            for cell in a[0].data:
                for v in cell:
                    d = num_vec(v, name, "C{k}")
                    vals.append(np.median(np.abs(d)) / 0.6745)
            return row(vals)
        if len(a) == 1:
            M = num_mat(a[0], name, "C")
            return row([np.median(np.abs(M[i])) / 0.6745
                        for i in range(M.shape[0])])
        if len(a) in (2, 3):
            C, L = parse_cl(a, 0, name)
            nlev = len(L) - 2
            _, details, _ = segments(C, L)
            levels = list(range(1, nlev + 1)) if len(a) == 2 \
                else _levels_arg(a[2], name, nlev)
            return row([np.median(np.abs(details[j - 1]))
                        / 0.6745 for j in levels])
        err("wnoisest یک تا سه ورودی می‌خواهد")

    def b_wdcbm2(it, a):
        name = "wdcbm2"
        if len(a) not in (3, 4):
            err("wdcbm2 سه ورودی می‌خواهد: "
                "[thr,nkeep] = wdcbm2(C,S,alpha,M)")
        C, S = parse_cs(a, 0, name)
        alpha = scalar_num(a[2], name, "alpha")
        if alpha <= 0:
            err("wdcbm2: alpha مثبت باشد")
        M = scalar_num(a[3], name, "M") if len(a) == 4 \
            else float(S[0][0] * S[0][1])
        if M <= 0:
            err("wdcbm2: M مثبت باشد")
        nlev = len(S) - 2
        _, details, _ = segments2(C, S)
        thr_levels, nkeep = [], []
        for j in range(1, nlev + 1):
            all_d = np.concatenate(
                [details[j][ix].ravel() for ix in range(3)])
            ni = int(math.floor(M / (nlev + 2 - j) ** alpha))
            ni = max(0, min(ni, len(all_d)))
            nkeep.append(ni)
            if ni <= 0:
                thr_levels.append(float(np.max(np.abs(all_d)))
                                  if len(all_d) else 0.0)
            elif ni >= len(all_d):
                thr_levels.append(0.0)
            else:
                thr_levels.append(
                    float(np.sort(np.abs(all_d))[-ni]))
        thr = thr_levels * 3
        return multi_out(it, [row(thr), row(nkeep)])

    # ---------- image denoising ----------
    def b_wdenoise2(it, a):
        name = "wdenoise2"
        if not a:
            err("wdenoise2 تصویر می‌خواهد: imden = wdenoise2(IM)")
        X = num_mat(a[0], name, "IM")
        rest = list(a[1:])
        level = None
        if rest and text_of(rest[0]) is None:
            level = scalar_int(rest[0], name, "LEVEL", 1)
            rest = rest[1:]
        opts = name_values(
            rest, name,
            ("wavelet", "denoisingmethod", "thresholdrule",
             "noiseestimate", "colorspace", "cyclespinning"))
        wname = text_arg(opts["wavelet"], name, "Wavelet") \
            if "wavelet" in opts else "sym4"
        for key in ("denoisingmethod", "thresholdrule",
                    "noiseestimate", "colorspace"):
            if key in opts:
                text_arg(opts[key], name, key)
        if "cyclespinning" in opts:
            scalar_int(opts["cyclespinning"], name,
                       "CycleSpinning", 0)
        max_level = int(np.floor(np.log2(min(X.shape))))
        if max_level < 1:
            err("wdenoise2: تصویر دست‌کم ۲×۲ باشد")
        if level is None:
            level = max_level
        if level > max_level:
            err(f"wdenoise2: LEVEL حداکثر {max_level} است")
        _, lod, hid, lor, hir = filters_of(wname, name)
        # wavedec2 core
        details, cur, shapes = [], X, []
        for _ in range(level):
            ca, ch, cv, cd = dwt2_core(cur, lod, hid)
            details.append((ch, cv, cd))
            shapes.append(ca.shape)
            cur = ca
        approx = cur
        sigma = np.median(np.abs(details[0][2])) / 0.6745 \
            if details[0][2].size else 0.0
        clean = []
        for trio in details:
            ct = []
            for d in trio:
                var_x = max(np.var(d) - sigma ** 2, 0.0)
                thr = sigma ** 2 / math.sqrt(var_x) \
                    if var_x > 0 else np.max(np.abs(d)) \
                    if d.size else 0.0
                ct.append(thresh(d, "s", thr))
            clean.append(tuple(ct))
        # parent shapes: level j parent is shapes[j-2] (j>1)
        rec = approx
        for j in range(level, 0, -1):
            target = X.shape if j == 1 else shapes[j - 2]
            rec = idwt2_core(rec, *clean[j - 1], lor, hir,
                             target)
        S = [shapes[-1]] + [shapes[level - j]
                            for j in range(level, 0, -1)] \
            + [X.shape]
        # S rows: approx, detail sizes coarsest..finest, X
        S = [shapes[-1]] + [details[j - 1][0].shape
                            for j in range(level, 0, -1)] \
            + [X.shape]
        def pack(app, dets):
            parts = [app.ravel(order="F")]
            for j in range(level, 0, -1):
                for ix in range(3):
                    parts.append(dets[j - 1][ix].ravel(order="F"))
            return row(np.concatenate(parts))
        requested = it._nout_stack[-1] \
            if getattr(it, "_nout_stack", None) else 1
        outs = [rec, pack(approx, clean), pack(approx, details),
                np.array(S, dtype=float),
                np.zeros((1, 2))]
        return multi_out(it, outs[:max(1, requested)])

    # ---------- general utilities ----------
    def b_wrev(it, a):
        name = "wrev"
        if len(a) != 1:
            err("wrev یک ورودی می‌خواهد: y = wrev(x)")
        X = num_mat(a[0], name, "x")
        if X.shape[1] == 1 and X.shape[0] > 1:
            return X[::-1, :]
        return X[:, ::-1]

    def b_wshift(it, a):
        name = "wshift"
        if len(a) != 3:
            err("wshift سه ورودی می‌خواهد: "
                "y = wshift('1d',x,shift)")
        typ = text_arg(a[0], name, "نوع").lower()
        X = num_mat(a[1], name, "x")
        if typ == "1d":
            if min(X.shape) != 1:
                err("wshift: در '1d' ورودی بردار باشد")
            s = scalar_int(a[2], name, "shift")
            v = np.roll(X.ravel(order="F"), s)
            return v.reshape(-1, 1) if X.shape[1] == 1 \
                and X.shape[0] > 1 else row(v)
        if typ in ("r", "c"):
            s = scalar_int(a[2], name, "shift")
            return np.roll(X, s, axis=0 if typ == "r" else 1)
        if typ == "2d":
            s = num_vec(a[2], name, "shift")
            if len(s) != 2 or np.any(s != np.round(s)):
                err("wshift: در '2d' شیفت [سطر ستون] باشد")
            return np.roll(X, (int(s[0]), int(s[1])),
                           axis=(0, 1))
        err(f"wshift: نوع '{typ}' شناخته نیست؛ '1d' یا '2d' "
            "یا 'r' یا 'c'")

    def _keep_slice(n, length, opt, name):
        if length < 1 or length > n:
            err(f"{name}: طول نگه‌داری میان ۱ تا {n} باشد")
        if opt == "l":
            return slice(0, length)
        if opt == "r":
            return slice(n - length, n)
        if opt == "c":
            start = (n - length) // 2
            return slice(start, start + length)
        err(f"{name}: گزینه '{opt}' شناخته نیست؛ 'l' یا 'c' "
            "یا 'r'")

    def b_wkeep(it, a):
        name = "wkeep"
        if not 2 <= len(a) <= 3:
            err("wkeep دو ورودی می‌خواهد: y = wkeep(x,L,'c')")
        X = num_mat(a[0], name, "x")
        opt = text_arg(a[2], name, "گزینه").lower() \
            if len(a) == 3 else "c"
        if min(X.shape) == 1:
            length = scalar_int(a[1], name, "L", 1)
            v = X.ravel(order="F")
            if len(opt) != 1:
                err("wkeep: گزینهٔ بردار یک حرف باشد")
            y = v[_keep_slice(len(v), length, opt, name)]
            return y.reshape(-1, 1) if X.shape[1] == 1 \
                and X.shape[0] > 1 else row(y)
        L = num_vec(a[1], name, "L")
        if len(L) != 2 or np.any(L != np.round(L)):
            err("wkeep: برای ماتریس L بردار [سطر ستون] باشد")
        if len(opt) == 1:
            opt_r = opt_c = opt
        elif len(opt) == 2:
            opt_r, opt_c = opt[0], opt[1]
        else:
            err("wkeep: گزینهٔ ماتریس یک یا دو حرف باشد")
        rs = _keep_slice(X.shape[0], int(L[0]), opt_r, name)
        cs = _keep_slice(X.shape[1], int(L[1]), opt_c, name)
        return X[rs, cs]

    # ---------- analytic Morlet CWT core ----------
    OMEGA0 = 6.0

    def amor_cwt(x, voices=10):
        """Analytic Morlet CWT, L1-style normalisation.
        Returns (W, freqs cycles/sample descending, scales).
        W rows: highest frequency first, as in cwt."""
        n = len(x)
        max_oct = max(1, int(np.floor(np.log2(max(n, 2) / 2))))
        ks = np.arange(0, voices * max_oct + 1)
        scales = 2.0 ** (ks / voices) * (OMEGA0 / math.pi)
        # smallest scale puts centre freq at 0.5 cycles/sample
        freqs = OMEGA0 / (2 * math.pi * scales)
        X = np.fft.fft(x - np.mean(x))
        w = 2 * math.pi * np.fft.fftfreq(n)
        W = np.zeros((len(scales), n), dtype=complex)
        for i, s in enumerate(scales):
            filt = np.exp(-0.5 * (s * w - OMEGA0) ** 2)
            filt[w <= 0] = 0.0
            W[i] = np.fft.ifft(X * filt)
        return W, freqs, scales

    def _parse_fs_wav(args, name, wav_names):
        fs, wav, opts_args = 1.0, None, []
        rest = list(args)
        while rest:
            if text_of(rest[0]) is not None:
                t = text_arg(rest[0], name, "گزینه").lower()
                if t in wav_names and wav is None \
                        and len(rest) == 1:
                    wav = t
                    rest = rest[1:]
                else:
                    opts_args = rest
                    break
            else:
                fs = scalar_num(rest[0], name, "fs")
                if fs <= 0:
                    err(f"{name}: fs مثبت باشد")
                rest = rest[1:]
        return fs, wav, opts_args

    def b_wsst(it, a):
        name = "wsst"
        if not a:
            err("wsst سیگنال می‌خواهد: [sst,f] = wsst(x,fs)")
        x = num_vec(a[0], name, "x")
        if len(x) < 4:
            err("wsst: x دست‌کم چهار نمونه داشته باشد")
        fs, wav, rest = _parse_fs_wav(
            a[1:], name, ("amor", "morlet", "morse", "bump"))
        if wav in ("morse", "bump"):
            err(f"wsst: موجک '{wav}' ساخته نشده است؛ فقط "
                "'amor' (مورلت تحلیلی)")
        opts = name_values(rest, name,
                           ("voicesperoctave", "boundary"))
        voices = scalar_int(opts["voicesperoctave"], name,
                            "VoicesPerOctave", 1, 64) \
            if "voicesperoctave" in opts else 10
        if "boundary" in opts:
            text_arg(opts["boundary"], name, "Boundary")
        W, freqs, scales = amor_cwt(x, voices)
        n = len(x)
        # derivative CWT for instantaneous frequency:
        # omega_hat = Re( W'/(2*pi*i*W) ), W' = dW/db
        X = np.fft.fft(x - np.mean(x))
        w = 2 * math.pi * np.fft.fftfreq(n)
        sst = np.zeros_like(W)
        logf = np.log(freqs)
        dlog = math.log(2.0) / voices
        thresh = 1e-10 * (np.max(np.abs(W)) if W.size else 0)
        for i, s in enumerate(scales):
            filt = np.exp(-0.5 * (s * w - OMEGA0) ** 2)
            filt[w <= 0] = 0.0
            Wp = np.fft.ifft(X * filt * (1j * w))
            with np.errstate(divide="ignore", invalid="ignore"):
                omega = np.real(Wp / (2j * math.pi * W[i]))
            ok = np.abs(W[i]) > thresh
            # nearest log-frequency bin
            pos = (np.log(np.maximum(omega, 1e-12)) - logf[0]) \
                / (-dlog)
            bins = np.clip(np.round(pos).astype(int),
                           0, len(freqs) - 1)
            for b in range(n):
                if ok[b] and np.isfinite(omega[b]) \
                        and omega[b] > 0:
                    sst[bins[b], b] += W[i, b]
        fbparam = StructArray(
            ["Wavelet", "VoicesPerOctave", "SamplingFrequency"],
            [[{"Wavelet": "amor",
               "VoicesPerOctave": scal(voices),
               "SamplingFrequency": scal(fs)}]])
        return multi_out(it, [sst, row(freqs * fs), fbparam])

    def b_iwsst(it, a):
        name = "iwsst"
        if not a:
            err("iwsst ورودی می‌خواهد: x = iwsst(sst)")
        S = num_mat(a[0], name, "sst", complex_ok=True)
        freqs, frange, wav = None, None, None
        for v in a[1:]:
            if text_of(v) is not None:
                wav = text_arg(v, name, "موجک").lower()
                if wav in ("morse", "bump"):
                    err(f"iwsst: موجک '{wav}' ساخته نشده است")
            else:
                vec = num_vec(v, name, "f")
                if len(vec) == 2 and freqs is not None:
                    frange = vec
                elif len(vec) == S.shape[0]:
                    freqs = vec
                elif len(vec) == 2:
                    frange = vec
                else:
                    err("iwsst: f هم‌طول سطرهای sst باشد")
        rows = np.ones(S.shape[0], dtype=bool)
        if frange is not None and freqs is not None:
            lo, hi = min(frange), max(frange)
            rows = (freqs >= lo) & (freqs <= hi)
        if freqs is not None and len(freqs) > 1:
            dlog = abs(math.log(freqs[1] / freqs[0]))
        else:
            dlog = math.log(2.0) / 10
        # sum over scales of a sine's CWT is
        # (A/2)*sqrt(2*pi)/OMEGA0/dlog; invert that factor
        factor = 2.0 * dlog * OMEGA0 / math.sqrt(2 * math.pi)
        x = factor * np.real(np.sum(S[rows], axis=0))
        return row(x)

    def _smooth_time(M, scales):
        out = np.zeros_like(M)
        n = M.shape[1]
        t = np.arange(n)
        for i, s in enumerate(scales):
            sigma = max(1.0, s / 2.0)
            # circular Gaussian smoothing via FFT
            k = np.exp(-0.5 * (np.minimum(t, n - t) / sigma) ** 2)
            k = k / k.sum()
            vals = np.fft.ifft(np.fft.fft(M[i])
                               * np.fft.fft(k))
            out[i] = vals if np.iscomplexobj(M) \
                else np.real(vals)
        return out

    def _smooth_scale(M, width):
        if width <= 1:
            return M
        ker = np.ones(width) / width
        pad = width // 2
        Mp = np.pad(M, ((pad, pad), (0, 0)), mode="edge")
        return np.apply_along_axis(
            lambda col: np.convolve(col, ker, mode="valid"),
            0, Mp)[:M.shape[0]]

    def b_wcoherence(it, a):
        name = "wcoherence"
        if len(a) < 2:
            err("wcoherence دو سیگنال می‌خواهد: "
                "[wcoh,wcs,f,coi] = wcoherence(x,y,fs)")
        x = num_vec(a[0], name, "x")
        y = num_vec(a[1], name, "y")
        if len(x) != len(y) or len(x) < 4:
            err("wcoherence: x و y هم‌طول با دست‌کم چهار "
                "نمونه باشند")
        fs, wav, rest = _parse_fs_wav(a[2:], name, ())
        opts = name_values(
            rest, name,
            ("numscalestosmooth", "voicesperoctave",
             "phasedisplaythreshold"))
        voices = scalar_int(opts["voicesperoctave"], name,
                            "VoicesPerOctave", 1, 64) \
            if "voicesperoctave" in opts else 12
        nss = scalar_int(opts["numscalestosmooth"], name,
                         "NumScalesToSmooth", 1) \
            if "numscalestosmooth" in opts else 18
        if "phasedisplaythreshold" in opts:
            scalar_num(opts["phasedisplaythreshold"], name,
                       "PhaseDisplayThreshold")
        Wx, freqs, scales = amor_cwt(x, voices)
        Wy, _, _ = amor_cwt(y, voices)
        cross = Wx * np.conj(Wy)
        def smooth(M):
            return _smooth_scale(_smooth_time(M, scales), nss)
        s_cross = smooth(cross)
        s_xx = np.real(smooth(np.abs(Wx) ** 2))
        s_yy = np.real(smooth(np.abs(Wy) ** 2))
        with np.errstate(divide="ignore", invalid="ignore"):
            wcoh = np.abs(s_cross) ** 2 / (s_xx * s_yy)
        wcoh = np.clip(np.where(np.isfinite(wcoh), wcoh, 0.0),
                       0.0, 1.0)
        n = len(x)
        # cone of influence: freq above which edge effects
        # dominate at each time, cycles/sample * fs
        dist = np.minimum(np.arange(n), np.arange(n)[::-1]) + 1
        coi = (OMEGA0 / (2 * math.pi)
               / np.maximum(dist, 1)) * fs
        coi = np.minimum(coi, 0.5 * fs)
        return multi_out(it, [wcoh, cross, row(freqs * fs),
                              row(coi), Wx, Wy])

    # ---------- legacy Fourier CWT ----------
    def _cwtft_core(x, scales, wname):
        n = len(x)
        out = np.zeros((len(scales), n), dtype=complex)
        for i, s in enumerate(scales):
            half = int(min((n - 1) // 2,
                           max(8, math.ceil(8.0 * s))))
            t = np.arange(-half, half + 1) / s
            if wname in ("morl", "amor"):
                psi = np.exp(-t ** 2 / 2.0) \
                    * np.exp(1j * 5.0 * t)
            else:
                psi = psi_analytic(wname, t).astype(complex)
            kern = np.conj(psi) / math.sqrt(s)
            # circular correlation via FFT
            full = np.zeros(n, dtype=complex)
            full[:len(kern)] = kern[::-1]
            full = np.roll(full, -half)
            out[i] = np.fft.ifft(np.fft.fft(x)
                                 * np.fft.fft(full))
        return out

    def b_cwtft(it, a):
        name = "cwtft"
        if not a:
            err("cwtft سیگنال می‌خواهد: "
                "cwtstruct = cwtft({x,dt},'wavelet','morl')")
        dt = 1.0
        if isinstance(a[0], CellArray):
            cells = [v for cell in a[0].data for v in cell]
            if len(cells) < 1:
                err("cwtft: سلول {x,dt} خالی است")
            x = num_vec(cells[0], name, "x")
            if len(cells) >= 2:
                dt = scalar_num(cells[1], name, "dt")
        else:
            x = num_vec(a[0], name, "x")
        opts = name_values(a[1:], name,
                           ("wavelet", "scales", "dt", "norm"))
        wname = text_arg(opts["wavelet"], name, "wavelet") \
            .lower() if "wavelet" in opts else "morl"
        if wname not in ("morl", "amor", "mexh") and not \
                re.fullmatch(r"gaus[1-8]", wname):
            err(f"cwtft: موجک '{wname}' پشتیبانی نمی‌شود")
        if "dt" in opts:
            dt = scalar_num(opts["dt"], name, "dt")
        if dt <= 0:
            err("cwtft: dt مثبت باشد")
        if "scales" in opts:
            scales = num_vec(opts["scales"], name, "scales")
            if np.any(scales <= 0):
                err("cwtft: scales مثبت باشند")
        else:
            voices = 10
            max_oct = max(1, int(np.floor(
                np.log2(max(len(x), 2) / 2))))
            scales = 2.0 ** (np.arange(
                0, voices * max_oct + 1) / voices)
        cfs = _cwtft_core(x - np.mean(x), scales, wname)
        fc_name = "morl" if wname == "amor" else wname
        freq = centfrq_value(fc_name, name) / (scales * dt)
        n = len(x)
        dist = np.minimum(np.arange(n), np.arange(n)[::-1]) + 1
        coi = centfrq_value(fc_name, name) / (dist * dt)
        fields = ["cfs", "scales", "freq", "coi", "dt", "wav"]
        return StructArray(fields, [[{
            "cfs": cfs, "scales": row(scales),
            "freq": row(freq), "coi": row(coi),
            "dt": scal(dt), "wav": wname}]])

    def b_icwtft(it, a):
        name = "icwtft"
        if len(a) != 1 or not isinstance(a[0], StructArray) \
                or not {"cfs", "scales", "wav"} <= set(a[0].fields):
            err("icwtft ساختار cwtft می‌خواهد: "
                "x = icwtft(cwtstruct)")
        d = a[0].data[0][0]
        cfs = np.asarray(d["cfs"], dtype=complex)
        scales = np.asarray(d["scales"], dtype=float).ravel()
        wname = d["wav"] if isinstance(d["wav"], str) else "morl"
        # scale-integral reconstruction (recorded definition):
        # x = (1/Cpsi) sum_s cfs(s,:) * da / s^2.5 with the
        # 1/sqrt(s) analysis normalisation folded in; Cpsi
        # from the admissibility integral of psi.
        tt = np.linspace(-40, 40, 200001)
        if wname in ("morl", "amor"):
            psi = np.exp(-tt ** 2 / 2.0) * np.exp(1j * 5.0 * tt)
        else:
            psi = psi_analytic(wname, tt).astype(complex)
        spec = np.fft.fft(psi)
        freqs = np.fft.fftfreq(len(tt), d=tt[1] - tt[0]) \
            * 2 * math.pi
        with np.errstate(divide="ignore", invalid="ignore"):
            integ = np.abs(spec) ** 2 / np.abs(freqs)
        integ[~np.isfinite(integ)] = 0.0
        cpsi = (getattr(np, "trapezoid", None) or np.trapz)(integ, freqs) \
            * (tt[1] - tt[0]) ** 2 / (2 * math.pi)
        if not np.isfinite(cpsi) or cpsi <= 0:
            err("icwtft: ثابت پذیرفتنی به دست نیامد")
        da = np.gradient(scales) if len(scales) > 1 \
            else np.array([scales[0]])
        x = np.sum(cfs * (da / scales ** 2.5)[:, None],
                   axis=0) / cpsi
        return row(np.real(x))

    # ---------- MODWT packet ----------
    def modwpt_core(x, lor, hir, level):
        """Terminal packet rows (natural order) plus all
        levels' nodes for FullTree.  Filters scaled by
        1/sqrt(2) as in modwt, so terminal energy = ||x||^2."""
        h, g = lor / math.sqrt(2.0), hir / math.sqrt(2.0)
        n = len(x)
        nodes = [[x]]
        cur = [x]
        for j in range(1, level + 1):
            step = 2 ** (j - 1)
            idx = (np.arange(n)[:, None]
                   - step * np.arange(len(h))[None, :]) % n
            nxt = []
            for v in cur:
                nxt.append(v[idx] @ h)
                nxt.append(v[idx] @ g)
            nodes.append(nxt)
            cur = nxt
        return nodes

    def imodwpt_core(rows, lor, hir, level):
        h, g = lor / math.sqrt(2.0), hir / math.sqrt(2.0)
        n = rows.shape[1]
        cur = [rows[i] for i in range(rows.shape[0])]
        for j in range(level, 0, -1):
            step = 2 ** (j - 1)
            idx = (np.arange(n)[:, None]
                   + step * np.arange(len(h))[None, :]) % n
            nxt = []
            for i in range(0, len(cur), 2):
                nxt.append(cur[i][idx] @ h
                           + cur[i + 1][idx] @ g)
            cur = nxt
        return cur[0]

    def _parse_modwpt_args(a, name, first_is_signal=True):
        """(x_or_w, lor, hir, level_or_None, fulltree)"""
        rest = list(a[1:])
        wname, pair, level, full = None, None, None, False
        i = 0
        while i < len(rest):
            v = rest[i]
            if text_of(v) is not None:
                t = text_arg(v, name, "گزینه")
                if t.lower() == "fulltree":
                    if i + 1 >= len(rest):
                        err(f"{name}: 'FullTree' مقدار می‌خواهد")
                    full = scalar_num(rest[i + 1], name,
                                      "FullTree") != 0
                    i += 2
                elif wname is None and pair is None:
                    wname = t
                    i += 1
                else:
                    err(f"{name}: گزینهٔ '{t}' شناخته نیست")
            else:
                # numeric: level scalar or filter pair
                arr = num_mat(v, name, "ورودی")
                if arr.size == 1 and level is None:
                    level = scalar_int(v, name, "lev", 1, 30)
                    i += 1
                elif pair is None and i + 1 < len(rest) \
                        and text_of(rest[i + 1]) is None:
                    lo = num_vec(v, name, "lo")
                    hi = num_vec(rest[i + 1], name, "hi")
                    if len(lo) != len(hi) or len(lo) < 2:
                        err(f"{name}: lo و hi هم‌طول باشند")
                    pair = (lo, hi)
                    i += 2
                else:
                    err(f"{name}: ورودی عددی شناخته نیست")
        if pair is not None:
            lo, hi = pair
            # lo/hi are the orthogonal scaling/wavelet filters
            # in reconstruction order (as in modwt)
            lor, hir = lo, hi
        else:
            _, _, _, lor, hir = filters_of(wname or "sym4",
                                           name)
        return lor, hir, level, full

    def _cfreq(level):
        # centre frequencies of terminal passbands,
        # cycles/sample; natural packet order mapped through
        # the Gray code to frequency order
        m = 2 ** level
        out = []
        for p in range(m):
            gray = p ^ (p >> 1)
            out.append((gray + 0.5) / (2 * m))
        return np.array(out)

    def b_modwpt(it, a):
        name = "modwpt"
        if not a:
            err("modwpt سیگنال می‌خواهد: "
                "[w,levs,cfreq,energy] = modwpt(x,'sym4',4)")
        x = num_vec(a[0], name, "x")
        if len(x) < 2:
            err("modwpt: x دست‌کم دو نمونه داشته باشد")
        lor, hir, level, full = _parse_modwpt_args(a, name)
        if level is None:
            level = min(4, int(np.floor(np.log2(len(x)))))
        nodes = modwpt_core(x, lor, hir, level)
        if full:
            rows, levs = [], []
            for j in range(1, level + 1):
                rows += nodes[j]
                levs += [j] * len(nodes[j])
            W = np.array(rows)
            packetlevs = np.array(levs, dtype=float)
            cfreq = np.concatenate(
                [_cfreq(j) for j in range(1, level + 1)])
        else:
            W = np.array(nodes[level])
            packetlevs = np.full(W.shape[0], float(level))
            cfreq = _cfreq(level)
        energy = np.sum(W ** 2, axis=1)
        return multi_out(it, [W, row(packetlevs), row(cfreq),
                              row(energy)])

    def b_imodwpt(it, a):
        name = "imodwpt"
        if not a:
            err("imodwpt ضرایب می‌خواهد: x = imodwpt(w,'sym4')")
        W = num_mat(a[0], name, "w")
        lor, hir, level, full = _parse_modwpt_args(a, name)
        if full:
            # terminal rows are the last 2^level rows
            if level is None:
                # rows = 2^(level+1)-2
                level = int(round(np.log2(W.shape[0] + 2))) - 1
            W = W[-2 ** level:]
        if level is None:
            level = int(round(np.log2(W.shape[0])))
            if 2 ** level != W.shape[0]:
                err("imodwpt: شمار سطرها توان دو باشد")
        if W.shape[0] != 2 ** level:
            err("imodwpt: شمار سطرها با سطح نمی‌خواند")
        return row(imodwpt_core(W, lor, hir, level))

    def b_modwptdetails(it, a):
        name = "modwptdetails"
        if not a:
            err("modwptdetails سیگنال می‌خواهد: "
                "w = modwptdetails(x,'sym4',4)")
        x = num_vec(a[0], name, "x")
        if len(x) < 2:
            err("modwptdetails: x دست‌کم دو نمونه داشته باشد")
        lor, hir, level, full = _parse_modwpt_args(a, name)
        if level is None:
            level = min(4, int(np.floor(np.log2(len(x)))))
        nodes = modwpt_core(x, lor, hir, level)
        if full:
            rows, levs, cfreqs = [], [], []
            for j in range(1, level + 1):
                Wj = np.array(nodes[j])
                for i in range(Wj.shape[0]):
                    one = np.zeros_like(Wj)
                    one[i] = Wj[i]
                    rows.append(imodwpt_core(one, lor, hir, j))
                levs += [j] * Wj.shape[0]
                cfreqs.append(_cfreq(j))
            W = np.array(rows)
            return multi_out(it, [W, row(levs),
                                  row(np.concatenate(cfreqs))])
        W = np.array(nodes[level])
        rows = []
        for i in range(W.shape[0]):
            one = np.zeros_like(W)
            one[i] = W[i]
            rows.append(imodwpt_core(one, lor, hir, level))
        return multi_out(it, [np.array(rows),
                              row(np.full(W.shape[0],
                                          float(level))),
                              row(_cfreq(level))])

    S = {}

    def add(nm, fn, help_text, arity):
        S[nm] = (fn, help_text, arity, cat)

    add("swt", b_swt,
        "swc = swt(x,n,wname) یا [swa,swd] = swt(x,n,LoD,HiD)\n"
        "تبدیل موجک ایستای یک‌بعدی با گسترش دوره‌ای؛ 2^n طول "
        "x را تقسیم می‌کند و طول ضرایب هر سطح برابر طول "
        "سیگنال است. سطر i از swd جزئیات سطح i و سطر آخر swc "
        "تقریب سطح n است.\n"
        "مثال: [swa,swd] = swt([1 2 3 4 5 6 7 8],2,'db2')",
        (-1, 2))
    add("iswt", b_iswt,
        "x = iswt(swc,wname) یا x = iswt(swa,swd,LoR,HiR)\n"
        "وارون دقیق swt.\n"
        "مثال: swc = swt([1 2 3 4],1,'haar'); "
        "x = iswt(swc,'haar')", (-1, 1))
    add("swt2", b_swt2,
        "[A,H,V,D] = swt2(X,n,wname)\n"
        "تبدیل موجک ایستای دوبعدی؛ 2^n هر دو بعد X را تقسیم "
        "می‌کند و A(:,:,i) تقریب سطح i است. خروجی یگانه "
        "SWC = [H(:,:,1:n);V(:,:,1:n);D(:,:,1:n);A(:,:,n)].\n"
        "مثال: [A,H,V,D] = swt2(magic(8),2,'haar')", (-1, 4))
    add("iswt2", b_iswt2,
        "x = iswt2(A,H,V,D,wname)\n"
        "وارون دقیق swt2.\n"
        "مثال: [A,H,V,D] = swt2(magic(4),1,'haar'); "
        "x = iswt2(A,H,V,D,'haar')", (-1, 1))
    add("waveinfo", b_waveinfo,
        "waveinfo('db')\n"
        "اطلاعات خانوادهٔ موجک؛ بی ورودی همهٔ خانواده‌ها. "
        "اینجا متن برگردانده می‌شود.\n"
        "مثال: s = waveinfo('db')", (-1, 1))
    add("centfrq", b_centfrq,
        "fc = centfrq(wname,iter)\n"
        "بسامد مرکزی موجک: بسامد بیشینهٔ |FFT(psi)|.\n"
        "مثال: fc = centfrq('morl')", (-1, 1))
    add("scal2frq", b_scal2frq,
        "f = scal2frq(A,wname,delta)\n"
        "بسامد شبه‌ای مقیاس‌ها: Fa = Fc/(a*delta).\n"
        "مثال: f = scal2frq([1 2 4],'morl',0.01)", (-1, 1))
    add("wthcoef", b_wthcoef,
        "NC = wthcoef('t',C,L,N,T,sorh) یا wthcoef('d',C,L,N) "
        "یا wthcoef('a',C,L)\n"
        "آستانه‌گذاری ضرایب تجزیهٔ یک‌بعدی: 't' آستانهٔ نرم یا "
        "سخت سطح‌های N، 'd' صفرکردن جزئیات (با P درصد "
        "نگه‌داری بزرگ‌ترین‌ها)، 'a' صفرکردن تقریب.\n"
        "مثال: [C,L] = wavedec([1 2 3 4],1,'haar'); "
        "NC = wthcoef('t',C,L,1,0.5,'s')", (-1, 2))
    add("wthcoef2", b_wthcoef2,
        "NC = wthcoef2('t',C,S,N,T,sorh) یا "
        "wthcoef2('h'|'v'|'d',C,S,N,T,sorh) یا "
        "wthcoef2('a',C,S)\n"
        "آستانه‌گذاری ضرایب تجزیهٔ دوبعدی.\n"
        "مثال: [C,S] = wavedec2(magic(4),1,'haar'); "
        "NC = wthcoef2('t',C,S,1,1,'h')", (-1, 2))
    add("upwlev", b_upwlev,
        "[nc,nl,ca] = upwlev(c,l,wname)\n"
        "بازسازی تک‌سطحی ساختار تجزیه: [nc,nl] تجزیه در سطح "
        "n-1 و ca تقریب سطح n است.\n"
        "مثال: [c,l] = wavedec([1 2 3 4],2,'haar'); "
        "[nc,nl,ca] = upwlev(c,l,'haar')", (-1, 3))
    add("upwlev2", b_upwlev2,
        "[nc,ns,ca] = upwlev2(c,s,wname)\n"
        "بازسازی تک‌سطحی ساختار تجزیهٔ دوبعدی.\n"
        "مثال: [c,s] = wavedec2(magic(4),2,'haar'); "
        "[nc,ns,ca] = upwlev2(c,s,'haar')", (-1, 3))
    add("wnoisest", b_wnoisest,
        "stdc = wnoisest(C,L,S)\n"
        "برآورد انحراف معیار جزئیات سطح‌های S با "
        "MAD/0.6745؛ صورت سلولی و ماتریسی هم هست.\n"
        "مثال: [C,L] = wavedec(randn(1,64),2,'db2'); "
        "stdc = wnoisest(C,L,1:2)", (-1, 1))
    add("wdcbm2", b_wdcbm2,
        "[thr,nkeep] = wdcbm2(C,S,alpha,M)\n"
        "آستانه‌های Birge-Massart دوبعدی: در سطح i شمار "
        "ni = M/(j+2-i)^alpha بزرگ‌ترین ضریب نگه داشته "
        "می‌شود؛ thr سه برابر بردار سطحی است (h و v و d).\n"
        "مثال: [C,S] = wavedec2(magic(8),2,'haar'); "
        "[thr,nkeep] = wdcbm2(C,S,1.5)", (-1, 2))
    add("wdenoise2", b_wdenoise2,
        "imden = wdenoise2(IM,LEVEL,'Wavelet',wname)\n"
        "نویززدایی تصویر با آستانهٔ Bayes سطحی (تعریف "
        "ثبت‌شده؛ پیش‌فرض MATLAB موجک bior4.4 است و اینجا "
        "sym4).\n"
        "مثال: imden = wdenoise2(magic(16))", (-1, 5))
    add("wavefun2", b_wavefun2,
        "[s,w1,w2,w3,xy] = wavefun2(wname,iter,0)\n"
        "توابع مقیاس و موجک دوبعدی با الگوریتم آبشاری: "
        "s=phi(x)phi(y) و w3=psi(x)psi(y).\n"
        "مثال: [s,w1,w2,w3,xy] = wavefun2('db2',4,0)",
        (-1, 5))
    add("wrev", b_wrev,
        "y = wrev(x)\nوارونه‌کردن بردار (ستون‌های ماتریس).\n"
        "مثال: y = wrev([1 2 3])", (1, 1))
    add("wshift", b_wshift,
        "y = wshift('1d',x,shift) یا wshift('2d',X,[r c]) یا "
        "wshift('r'|'c',X,shift)\n"
        "شیفت دایره‌ای.\n"
        "مثال: y = wshift('1d',[1 2 3],1)", (3, 1))
    add("wkeep", b_wkeep,
        "y = wkeep(x,L,'c'|'l'|'r')\n"
        "نگه‌داشتن L عنصر مرکزی (یا چپ یا راست) بردار یا "
        "زیرماتریس L=[سطر ستون].\n"
        "مثال: y = wkeep([1 2 3 4 5],3)", (-1, 1))
    add("wcoherence", b_wcoherence,
        "[wcoh,wcs,f,coi,wtx,wty] = wcoherence(x,y,fs)\n"
        "همدوسی موجکی مربع‌قدر و طیف متقاطع با مورلت تحلیلی "
        "و هموارسازی زمان و مقیاس؛ wcoh میان ۰ و ۱ است.\n"
        "مثال: [wcoh,wcs,f] = wcoherence(sin(0:0.1:20),"
        "cos(0:0.1:20),10)", (-1, 6))
    add("wsst", b_wsst,
        "[sst,f,fbparam] = wsst(x,fs,'amor')\n"
        "تبدیل سینکروسکوییز موجکی با مورلت تحلیلی؛ سطرها "
        "بسامد نزولی‌اند.\n"
        "مثال: [sst,f] = wsst(sin(0:0.05:20),20)", (-1, 3))
    add("iwsst", b_iwsst,
        "x = iwsst(sst) یا x = iwsst(sst,f,[fmin fmax])\n"
        "بازسازی تقریبی از تبدیل سینکروسکوییز.\n"
        "مثال: [sst,f] = wsst(sin(0:0.05:20),20); "
        "x = iwsst(sst,f)", (-1, 1))
    add("cwtft", b_cwtft,
        "cwtstruct = cwtft({x,dt},'wavelet','morl','scales',A)\n"
        "CWT میراثی بر پایهٔ FFT؛ ساختار با فیلدهای cfs و "
        "scales و freq و coi و dt و wav.\n"
        "مثال: s = cwtft({sin(0:0.1:10),0.1},'wavelet','morl')",
        (-1, 1))
    add("icwtft", b_icwtft,
        "x = icwtft(cwtstruct)\n"
        "بازسازی تقریبی از ساختار cwtft با انتگرال مقیاس "
        "(تعریف ثبت‌شده).\n"
        "مثال: s = cwtft({sin(0:0.1:10),0.1}); x = icwtft(s)",
        (1, 1))
    add("modwpt", b_modwpt,
        "[w,packetlevs,cfreq,energy] = modwpt(x,wname,lev)\n"
        "تبدیل بستهٔ موجک MODWT؛ سطرهای پایانی سطح lev و "
        "انرژی هر بسته. پیش‌فرض MATLAB موجک fk18 و سطح ۴ "
        "است؛ اینجا sym4 (ثبت‌شده). 'FullTree',true همهٔ "
        "گره‌ها را می‌دهد.\n"
        "مثال: [w,levs,cf,e] = modwpt(randn(1,64),'sym4',3)",
        (-1, 4))
    add("imodwpt", b_imodwpt,
        "x = imodwpt(w,wname)\nوارون دقیق modwpt.\n"
        "مثال: w = modwpt([1 2 3 4 5 6 7 8],'haar',2); "
        "x = imodwpt(w,'haar')", (-1, 1))
    add("modwptdetails", b_modwptdetails,
        "[w,packetlevs,cfreq] = modwptdetails(x,wname,lev)\n"
        "جزئیات بستهٔ MODWT با فیلتر صفر‌فاز؛ جمع سطرهای "
        "پایانی سیگنال را بازمی‌سازد.\n"
        "مثال: w = modwptdetails(randn(1,64),'sym4',3)",
        (-1, 3))
    add("gauswavf", b_gauswavf,
        "[psi,x] = gauswavf(lb,ub,n,p)\n"
        "مشتق مرتبهٔ p گاوسی exp(-x^2) با نرم L2 واحد، "
        "p میان ۱ تا ۸.\n"
        "مثال: [psi,x] = gauswavf(-5,5,100,1)", (-1, 2))
    add("cmorwavf", b_cmorwavf,
        "[psi,x] = cmorwavf(lb,ub,n,T,fc)\n"
        "مورلت مختلط (pi*T)^-1/2 exp(2*pi*i*fc*x)exp(-x^2/T).\n"
        "مثال: [psi,x] = cmorwavf(-8,8,100,1.5,1)", (-1, 2))
    add("morlet", b_morlet,
        "[psi,x] = morlet(lb,ub,n)\n"
        "موجک مورلت حقیقی exp(-x^2/2)cos(5x).\n"
        "مثال: [psi,x] = morlet(-8,8,100)", (-1, 2))
    add("mexhhat", b_mexhhat,
        "[psi,x] = mexhhat(lb,ub,n)\n"
        "کلاه مکزیکی 2/(sqrt(3)*pi^1/4)(1-x^2)exp(-x^2/2).\n"
        "مثال: [psi,x] = mexhhat(-8,8,100)", (-1, 2))
    return S
