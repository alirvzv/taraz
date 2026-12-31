# -*- coding: utf-8 -*-
"""گام ۱۳۵۸ — بستن پین‌های عمق عمودی موجک ۱۳۵۱ (لاین ۲).

شاهد پیش از اصلاح، همان tests/wavelet/test_vertical1351.py:
۲۱۷ کیس، ۲۰۱ سبز، ۱۶ پین در سه رده. این ماژول override است و
به‌خاطر نام فایل (ext_compat_wavelet1358) پس از همهٔ
ext_compatهای موجود بار می‌شود؛ هر نامی که این‌جا دست نمی‌خورد
عیناً به پیاده‌سازی قبلی (ORIG) می‌رود و mr.py دست نخورده است.

D03 گسترش پادمتقارن: 'asym' نیم‌نقطه‌ای یعنی قرینهٔ منفی
(‎... -x2 -x1 | x1 x2 ... xn | -xn -xn-1 ...‎، مستند dwtmode و
wextend) ولی wextend قبلی 2*edge-reflected می‌داد؛ 'asymw'
تمام‌نقطه‌ای در dwt با فیلتر بلند خراب بود (cA(1) رمپ db2 برابر
‎-23.30 به‌جای ۰٫۶۳). این‌جا هر دو با بازتاب آفین دقیق ساخته
می‌شوند و dwt در حالت asymw (سراسری یا 'mode') و wextend در
حالت asym/asymh از همین مسیر می‌روند. صورت‌های مستند '1'/'2'
در wextend و طول برداری [r c] برای '2d' هم اضافه شد.

D01 ‏centfrq: مقدار مستند MATLAB روی شبکهٔ iter است
(morl ‏0.8125 و mexh ‏0.25؛ جدول scal2frq مستند با
scal2frq(32,'morl',0.01)=2.5391) نه قلهٔ تحلیلی
(0.79577 و 0.22508). پیاده‌سازی قبلی همان مقدار شبکه‌ای را در
خروجی سوم (RECFREQ) می‌داد؛ این‌جا FREQ همان می‌شود و
scal2frq با همان نسبت اصلاح می‌شود تا رابطهٔ
scal2frq = centfrq/(a*delta) بماند.

D02 پوشش نام: wmaxlev برای هر موجک مستند و صورت بردار Lo_D و
بردار اندازهٔ [m n]؛ dwt/idwt برای نام‌هایی که wfilters دارد
ولی dwt هسته نداشت (sym2/3/5..10 و coif2/3) با همان فیلترهای
wfilters؛ wfilters برای db21 تا db24 با پولیش دستگاه تعامد و
گشتاورهای صفرشونده روی حدس طیفی mr.daub_coeffs (باقی‌ماندهٔ
دستگاه زیر 1e-12 و فاصله از حدس زیر 2e-3 وگرنه خطای نام‌دار).
db25 به بالا و sym11..45 و coif4/5 همچنان خطا می‌دهند:
حدس طیفی آن‌جا یا طول غلط می‌دهد یا پولیش به دقت ماشین
نمی‌رسد (سنجیده شد: db25 باقی‌مانده 1e-10، coif5 با روش
گشتاور 581 در ۶۳ شروع هیچ جوابی نداد، sym45 انتخاب
2^44 ترکیبی است) و ضریب حدسی ساخته نمی‌شود.
"""

import math
import re

import numpy as np


def register(H):
    import mr as _mr

    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    ORIG = dict(_mr.BUILTINS)
    OHELP = dict(_mr.BUILTIN_HELP)
    OARITY = dict(_mr.BUILTIN_ARITY)
    OCAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _nm in _ns:
            OCAT[_nm] = _t
    CAT = "سیگنال و FFT"
    out = {}

    def override(name, fn, note):
        out[name] = (fn, OHELP.get(name, name) + "\n" + note,
                     OARITY.get(name, (0, 99)),
                     OCAT.get(name, CAT))

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def call_orig(it, name, args, nout):
        stack = getattr(it, "_nout_stack", None)
        if stack is None:
            return ORIG[name](it, args)
        stack.append(nout)
        try:
            return ORIG[name](it, args)
        finally:
            stack.pop()

    def num(v):
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.dtype == object or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def scal(v):
        return np.array([[float(v)]])

    # ---------- extension values (documented dwtmode) ----------
    def ext_values(x, idx, mode):
        """x at 0-based positions idx (array) under mode."""
        x = np.asarray(x, dtype=float).ravel()
        n = len(x)
        idx = np.asarray(idx, dtype=int)
        if mode == "zpd":
            y = np.zeros(idx.shape)
            m = (idx >= 0) & (idx < n)
            y[m] = x[idx[m]]
            return y
        if mode in ("ppd", "per"):
            return x[np.mod(idx, n)]
        if mode == "sp0":
            return x[np.clip(idx, 0, n - 1)]
        if mode == "sp1":
            if n < 2:
                return np.full(idx.shape, x[0])
            y = x[np.clip(idx, 0, n - 1)].copy()
            lo = idx < 0
            hi = idx >= n
            y[lo] = x[0] + idx[lo] * (x[1] - x[0])
            y[hi] = x[-1] + (idx[hi] - n + 1) * (x[-1] - x[-2])
            return y
        if mode in ("sym", "symh"):
            j = np.mod(idx, 2 * n)
            return x[np.where(j < n, j, 2 * n - 1 - j)]
        if mode == "symw":
            if n == 1:
                return np.full(idx.shape, x[0])
            j = np.mod(idx, 2 * n - 2)
            return x[np.where(j < n, j, 2 * n - 2 - j)]
        if mode in ("asym", "asymh", "asymw"):
            # affine reflection: value = s * x[j] + c, folding
            # idx back into [0, n) one edge at a time
            j = idx.astype(float).copy()
            s = np.ones(idx.shape)
            c = np.zeros(idx.shape)
            for _ in range(10000):
                lo = j < 0
                hi = j >= n
                if not (lo.any() or hi.any()):
                    break
                if mode == "asymw":
                    # f(j) = 2*x[0] - f(-j)      (j < 0)
                    # f(j) = 2*x[-1] - f(2n-2-j) (j >= n)
                    c = np.where(lo, c + s * 2 * x[0], c)
                    c = np.where(hi, c + s * 2 * x[-1], c)
                    j = np.where(lo, -j, j)
                    j = np.where(hi, 2 * n - 2 - j, j)
                else:
                    # f(j) = -f(-1-j)     (j < 0)
                    # f(j) = -f(2n-1-j)   (j >= n)
                    j = np.where(lo, -1 - j, j)
                    j = np.where(hi, 2 * n - 1 - j, j)
                s = np.where(lo | hi, -s, s)
            return s * x[j.astype(int)] + c
        err("wextend", f"حالت '{mode}' شناخته نیست")

    def extend1d(x, mode, left, right):
        n = len(x)
        if mode == "per" and n % 2:
            # documented: append last value, then periodize
            xp = np.concatenate([x, [x[-1]]])
            idx = np.arange(-left, n + right)
            return xp[np.mod(idx, n + 1)]
        return ext_values(x, np.arange(-left, n + right), mode)

    # ---------- filters ----------
    _db_cache = {}

    def db_lod(N):
        """dbN Lo_D for N=21..24: spectral guess polished on the
        orthogonality + vanishing-moment system; verified."""
        if N in _db_cache:
            return _db_cache[N]
        from scipy.optimize import least_squares
        h0 = np.asarray(_mr.daub_coeffs(N), float)
        if len(h0) != 2 * N:
            err("wfilters", f"موجک 'db{N}' پشتیبانی نمی‌شود")
        h0 = h0[::-1].copy()
        L = 2 * N
        idx = np.arange(L)
        t = (idx - (L - 1) / 2.0) / L
        W = np.array([((-1.0) ** idx) * (t ** m)
                      for m in range(N - 1)])

        def resid(h):
            return np.concatenate(
                [[h @ h - 1.0],
                 [h[:-2 * k] @ h[2 * k:] for k in range(1, N)],
                 W @ h,
                 [(h.sum() - math.sqrt(2.0)) / math.sqrt(2.0)]])

        sol = least_squares(resid, h0, method="lm", xtol=1e-15,
                            ftol=1e-15, gtol=1e-15, max_nfev=5000)
        h = sol.x
        if np.max(np.abs(resid(h))) > 1e-12 \
                or np.max(np.abs(h - h0)) > 2e-3:
            err("wfilters", f"موجک 'db{N}' پشتیبانی نمی‌شود؛ "
                "پولیش ضریب‌ها به دقت ماشین نرسید")
        _db_cache[N] = h
        return h

    def orth_quad(lod):
        lf = len(lod)
        hid = np.array([-((-1.0) ** k) * lod[lf - 1 - k]
                        for k in range(lf)])
        return lod, hid, lod[::-1].copy(), hid[::-1].copy()

    def filters_of(it, wname, name):
        """(LoD, HiD, LoR, HiR) via ORIG wfilters / db21-24."""
        key = wname.strip().lower()
        m = re.fullmatch(r"db(2[1-4])", key)
        if m:
            return orth_quad(db_lod(int(m.group(1))))
        got = call_orig(it, "wfilters", [wname], 4)
        return tuple(np.asarray(g, float).ravel() for g in got)

    def lf_of(it, wname, name):
        key = wname.strip().lower()
        if key in ("haar", "db1"):
            return 2
        m = re.fullmatch(r"(db|sym)(\d+)", key)
        if m and 1 <= int(m.group(2)) <= 45:
            return 2 * int(m.group(2))
        m = re.fullmatch(r"coif(\d+)", key)
        if m and 1 <= int(m.group(1)) <= 5:
            return 6 * int(m.group(1))
        return len(filters_of(it, wname, name)[0])

    # ---------- wextend ----------
    MODES = ("zpd", "sp0", "sp1", "spd", "sym", "symh", "symw",
             "asym", "asymh", "asymw", "ppd", "per")

    def b_wextend(it, a):
        if len(a) == 4:
            typ = text_of(a[0])
            mode = text_of(a[1])
            if typ is not None and mode is not None:
                t = typ.strip().lower()
                md = mode.strip().lower()
                ln = num(a[3])
                vec_len = ln is not None and ln.size == 2
                if t in ("1d", "2d", "ar", "ac") \
                        and md not in ("asym", "asymh") \
                        and not vec_len:
                    return ORIG["wextend"](it, a)
                if t in ("1", "1d", "2", "2d", "ar", "ac") \
                        and md in MODES:
                    return wextend_own(a, t, md)
        return ORIG["wextend"](it, a)

    def wextend_own(a, typ, mode):
        name = "wextend"
        X = num(a[2])
        if X is None or X.ndim != 2:
            err(name, "x عددی باشد")
        ln = num(a[3])
        if ln is None or ln.size not in (1, 2) \
                or np.any(ln < 0) or np.any(ln != np.floor(ln)):
            err(name, "طول گسترش عدد صحیح نامنفی باشد")
        if typ in ("1", "1d"):
            if min(X.shape) != 1:
                err(name, "در '1d' ورودی بردار باشد")
            if ln.size != 1:
                err(name, "در '1d' طول اسکالر باشد")
            col = X.shape[1] == 1 and X.shape[0] > 1
            y = extend1d(X.ravel(order="F"), mode,
                         int(ln.ravel()[0]), int(ln.ravel()[0]))
            return y.reshape(-1, 1) if col else y.reshape(1, -1)
        if typ == "ar":
            L = int(ln.ravel()[0])
            return np.column_stack(
                [extend1d(X[:, j], mode, L, L)
                 for j in range(X.shape[1])])
        if typ == "ac":
            L = int(ln.ravel()[0])
            return np.row_stack(
                [extend1d(X[i, :], mode, L, L)
                 for i in range(X.shape[0])])
        # '2' / '2d': len scalar or [rowlen collen]
        rl = int(ln.ravel()[0])
        cl = int(ln.ravel()[-1])
        tmp = np.column_stack(
            [extend1d(X[:, j], mode, rl, rl)
             for j in range(X.shape[1])])
        return np.row_stack(
            [extend1d(tmp[i, :], mode, cl, cl)
             for i in range(tmp.shape[0])])

    # ---------- wmaxlev ----------
    def b_wmaxlev(it, a):
        name = "wmaxlev"
        if len(a) != 2:
            return ORIG[name](it, a)
        sz = num(a[0])
        if sz is None or sz.size == 0 or np.any(sz < 1) \
                or np.any(sz != np.floor(sz)):
            return ORIG[name](it, a)
        n = int(np.min(sz))
        t = text_of(a[1])
        if t is not None:
            lf = lf_of(it, t, name)
        else:
            v = num(a[1])
            if v is None:
                return ORIG[name](it, a)
            if v.size == 1:
                lf = int(v.ravel()[0])
                if lf < 2:
                    return ORIG[name](it, a)
            elif min(v.shape) == 1:
                lf = int(v.size)
            else:
                return ORIG[name](it, a)
        if n < lf - 1:
            return scal(0)
        return scal(int(math.floor(math.log2(n / (lf - 1)))))

    # ---------- dwt / idwt ----------
    CORE_DWT = {"haar", "db1", "sym4", "coif1"} | {
        f"db{k}" for k in range(2, 21)}
    EXTRA_DWT = ({f"sym{k}" for k in (2, 3, 5, 6, 7, 8, 9, 10)}
                 | {"coif2", "coif3"}
                 | {f"db{k}" for k in range(21, 25)})

    def current_mode(it):
        try:
            m = call_orig(it, "dwtmode", [], 1)
        except Exception:
            return "sym"
        t = text_of(m)
        return (t or str(m)).strip().lower()

    def parse_mode_nv(args):
        """Split trailing 'mode',MODE; (rest, mode or None)."""
        if len(args) >= 2:
            t = text_of(args[-2])
            if t is not None and t.strip().lower() == "mode":
                mv = text_of(args[-1])
                if mv is not None:
                    return args[:-2], mv.strip().lower()
        return args, None

    def dwt1(x, lod, hid, mode):
        n, lf = len(x), len(lod)
        if mode == "per":
            xp = x if n % 2 == 0 else np.concatenate(
                [x, [x[-1]]])
            cnt = len(xp) // 2
            seg_idx = (2 * np.arange(cnt)[:, None] - lf + 2
                       + np.arange(lf)[None, :])
            seg = xp[np.mod(seg_idx, len(xp))]
        else:
            cnt = (n + lf - 1) // 2
            seg_idx = (2 * np.arange(cnt)[:, None] - lf + 2
                       + np.arange(lf)[None, :])
            seg = ext_values(x, seg_idx, mode)
        return seg @ lod[::-1], seg @ hid[::-1]

    def b_dwt(it, a):
        args, mode_nv = parse_mode_nv(list(a))
        wname = text_of(args[1]) if len(args) >= 2 else None
        key = wname.strip().lower() if wname else None
        mode = mode_nv or current_mode(it)
        own = mode == "asymw" or key in EXTRA_DWT
        if not own or len(args) not in (2, 3):
            return ORIG["dwt"](it, a)
        name = "dwt"
        X = num(args[0])
        if X is None or X.ndim != 2:
            return ORIG["dwt"](it, a)
        if mode not in MODES:
            return ORIG["dwt"](it, a)
        if key is not None:
            lod, hid, _, _ = filters_of(it, wname, name)
        else:
            f1, f2 = num(args[1]), num(args[2])
            if f1 is None or f2 is None \
                    or f1.size != f2.size or f1.size < 2:
                return ORIG["dwt"](it, a)
            lod, hid = f1.ravel(), f2.ravel()
        rowvec = X.shape[0] == 1 and X.shape[1] > 1
        cols = [X.ravel(order="F")] if min(X.shape) == 1 else \
            [X[:, j] for j in range(X.shape[1])]
        cas, cds = [], []
        for col in cols:
            ca, cd = dwt1(col, lod, hid, mode)
            cas.append(ca)
            cds.append(cd)
        ca = np.column_stack(cas)
        cd = np.column_stack(cds)
        if rowvec:
            ca, cd = ca.T, cd.T
        return multi_out(it, [ca, cd])

    def b_idwt(it, a):
        args, mode_nv = parse_mode_nv(list(a))
        wname = text_of(args[2]) if len(args) >= 3 else None
        key = wname.strip().lower() if wname else None
        if key not in EXTRA_DWT or len(args) not in (3, 4):
            return ORIG["idwt"](it, a)
        name = "idwt"
        CA, CD = num(args[0]), num(args[1])
        if CA is None or CD is None:
            return ORIG["idwt"](it, a)
        _, _, lor, hir = filters_of(it, wname, name)
        lf = len(lor)
        rowvec = CA.shape[0] == 1 and CA.shape[1] > 1
        cas = [CA.ravel(order="F")] if min(CA.shape) == 1 else \
            [CA[:, j] for j in range(CA.shape[1])]
        cds = [CD.ravel(order="F")] if min(CD.shape) == 1 else \
            [CD[:, j] for j in range(CD.shape[1])]
        length = None
        if len(args) == 4:
            lv = num(args[3])
            if lv is None or lv.size != 1:
                return ORIG["idwt"](it, a)
            length = int(lv.ravel()[0])
        # غلام (گام ۱۳۹۵): حالت per سنتز دایره‌ای می‌خواهد؛
        # برش خطی زیر دمِ پیچیده‌شده را می‌انداخت و رفت‌وبرگشت
        # coif2/coif3 (و بقیهٔ EXTRA_DWT) در per خطای ~۱ داشت.
        mode = mode_nv or current_mode(it)
        outs = []
        for ca, cd in zip(cas, cds):
            m = length if length is not None else \
                2 * len(ca) - lf + 2
            ua = np.zeros(2 * len(ca))
            ua[::2] = ca
            ud = np.zeros(2 * len(cd))
            ud[::2] = cd
            if mode == "per":
                full = np.zeros(len(ua))
                for j in range(lf):
                    full += lor[j] * np.roll(ua, j) \
                        + hir[j] * np.roll(ud, j)
                seg = full[(lf - 2 + np.arange(m))
                           % len(ua)]
            else:
                full = np.convolve(ua, lor) \
                    + np.convolve(ud, hir)
                seg = full[lf - 2:lf - 2 + m]
                if len(seg) < m:
                    seg = np.concatenate(
                        [seg, np.zeros(m - len(seg))])
            outs.append(seg)
        y = np.column_stack(outs)
        return y.T if rowvec else y

    # ---------- wfilters db21-24 ----------
    def b_wfilters(it, a):
        if len(a) >= 1:
            t = text_of(a[0])
            if t is not None:
                m = re.fullmatch(r"db(2[1-4])",
                                 t.strip().lower())
                if m:
                    lod, hid, lor, hir = orth_quad(
                        db_lod(int(m.group(1))))
                    if len(a) == 2:
                        typ = text_of(a[1])
                        if typ is not None:
                            pairs = {
                                "d": (lod, hid), "r": (lor, hir),
                                "l": (lod, lor), "h": (hid, hir)}
                            p = pairs.get(
                                typ.strip().lower())
                            if p is not None:
                                return np.vstack(
                                    [p[0], p[1]])
                    return multi_out(
                        it, [lod.reshape(1, -1),
                             hid.reshape(1, -1),
                             lor.reshape(1, -1),
                             hir.reshape(1, -1)])
        return ORIG["wfilters"](it, a)

    # ---------- centfrq / scal2frq ----------
    def centfrq_grid(it, wname):
        """(grid FREQ, XVAL) from ORIG centfrq RECFREQ, or
        None when ORIG cannot answer."""
        try:
            got = call_orig(it, "centfrq", [wname], 3)
            freq, xval, rec = got
            return float(np.asarray(rec, float).ravel()[0]), \
                xval, float(np.asarray(freq, float).ravel()[0])
        except Exception:
            return None

    def b_centfrq(it, a):
        if not 1 <= len(a) <= 3 or text_of(a[0]) is None:
            return ORIG["centfrq"](it, a)
        try:
            got = call_orig(it, "centfrq", list(a), 3)
            freq, xval, rec = got
        except Exception:
            return ORIG["centfrq"](it, a)
        # documented FREQ is the iter-grid peak (RECFREQ)
        return multi_out(it, [scal(np.asarray(
            rec, float).ravel()[0]), xval, rec])

    def b_scal2frq(it, a):
        if len(a) not in (2, 3) or text_of(a[1]) is None:
            return ORIG["scal2frq"](it, a)
        grid = centfrq_grid(it, a[1])
        if grid is None or grid[2] == 0:
            return ORIG["scal2frq"](it, a)
        base = ORIG["scal2frq"](it, a)
        ratio = grid[0] / grid[2]
        return np.asarray(base, float) * ratio

    override("wextend", b_wextend,
             "گام ۱۳۵۸: 'asym' نیم‌نقطه‌ای قرینهٔ منفی است؛ "
             "صورت '1'/'2' و طول [r c] برای '2d' هم هست.")
    override("wmaxlev", b_wmaxlev,
             "گام ۱۳۵۸: هر موجک مستند، بردار Lo_D و بردار "
             "اندازه [m n] پذیرفته می‌شود.")
    override("dwt", b_dwt,
             "گام ۱۳۵۸: حالت asymw درست و sym2/3/5..10 و "
             "coif2/3 و db21..24 افزوده شد.")
    override("idwt", b_idwt,
             "گام ۱۳۵۸: sym2/3/5..10 و coif2/3 و db21..24 "
             "افزوده شد.")
    override("wfilters", b_wfilters,
             "گام ۱۳۵۸: db21 تا db24 با پولیش و وریفای "
             "تعامد و گشتاور افزوده شد.")
    override("centfrq", b_centfrq,
             "گام ۱۳۵۸: FREQ مقدار شبکهٔ iter مستند است "
             "(morl ‏0.8125).")
    override("scal2frq", b_scal2frq,
             "گام ۱۳۵۸: با centfrq شبکه‌ای مستند هم‌خوان "
             "شد.")
    return out
