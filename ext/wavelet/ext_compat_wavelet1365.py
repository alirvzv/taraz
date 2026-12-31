# -*- coding: utf-8 -*-
"""گام ۱۳۶۵ — عمق عمودی wavedec/waverec (لاین ۲).

شکاف از notes/wavelet/vertical1358-fa.md: ‏wavedec/waverec مسیر
داخلی خودشان را داشتند و نام‌هایی را که wfilters و dwt (گام
۱۳۵۸) داشتند نمی‌گرفتند: sym2/3/5..10 و coif2/3 و db21..24
(از جمله sym6/coif3) خطای نام‌دار می‌دادند. بدتر، در حالت
dwtmode ‏'asymw' ضریب‌ها غلط بودند هرچند رفت‌وبرگشت دقیق
می‌ماند: سنجیده شد بیشینهٔ |wavedec − dwt تکرارشده| برای db2
با n=64 برابر 4.13 و برای bior2.2 با n=16 برابر 25.06 بود،
در حالی که بقیهٔ حالت‌ها (sym/asym/symw/zpd/ppd/sp0/sp1/per)
با dwt تکرارشده دقیقاً یکی بودند. صورت برداری فیلترها هم در
asymw همین نقص را داشت (بیشینهٔ اختلاف 1.49).

این ماژول override است (نام فایل پس از ext_compat_wavelet1358
بار می‌شود؛ mr.py دست نخورده) و فقط همین دو مسیر را خودش
می‌رود: (۱) نام افزوده در wavedec/waverec، (۲) wavedec در
حالت asymw با هر نام یا فیلتر برداری. بقیه عیناً به پیاده‌سازی
قبلی (ORIG) می‌رود. تحلیل همان بانک فیلتر مستند است: گام dwt
با کرنل reverse(Lo_D)/reverse(Hi_D) روی گسترش dwtmode (برای
bior هم همین کرنل است، نه Lo_R؛ با dwt هسته در حالت sym
سنجیده شد و Lo_R اختلاف 1.28 می‌داد)، و سنتز waverec با
upsample و کانولوشن Lo_R/Hi_R و برش lf-2. گسترش asymw بازتاب
آفین تمام‌نقطه‌ای است: f(j)=2*x[0]-f(-j) در چپ و
f(j)=2*x[-1]-f(2n-2-j) در راست (شاخص صفرمبنا)، با تاخوردن
تکراری وقتی گسترش از سیگنال بلندتر است.

اعتبارسنجی همان قرارداد قبلی است: x بردار عددی با دست‌کم دو
عنصر، N صحیح و 1<=N<=floor(log2(numel(x)))، و در waverec
مجموع طول‌های L منهای آخری برابر شمار C. نام‌های بی‌منبع
ضریب (sym11..45 و coif4/5 و db25..45 و dmey و fk) همچنان به
ORIG می‌روند و خطای نام‌دار خودشان را می‌دهند؛ ضریب حدسی
ساخته نمی‌شود. شاهد: tests/wavelet/test_vertical1365.py از
9/71 به 71/71 (اوراکل بانک فیلتر brute-force از تعریف‌های
مستند، نه بازاستفاده از منطق سازنده).
"""

import math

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

    # Names wfilters/dwt have but wavedec/waverec rejected.
    ADDED = ({f"sym{k}" for k in (2, 3, 5, 6, 7, 8, 9, 10)}
             | {"coif2", "coif3"}
             | {f"db{k}" for k in range(21, 25)})
    # Names the previous wavedec already accepted (measured:
    # haar, db1..20, sym4, coif1, bior/rbio documented set).
    CORE = ({"haar", "sym4", "coif1"}
            | {f"db{k}" for k in range(1, 21)}
            | {"bior1.1", "bior1.3", "bior1.5", "bior2.2",
               "bior2.4", "bior2.6", "bior2.8", "bior3.1",
               "bior3.3", "bior3.5", "bior3.7", "bior3.9",
               "bior4.4", "bior5.5", "bior6.8",
               "rbio1.1", "rbio1.3", "rbio1.5", "rbio2.2",
               "rbio2.4", "rbio2.6", "rbio2.8", "rbio3.1",
               "rbio3.3", "rbio3.5", "rbio3.7", "rbio3.9",
               "rbio4.4", "rbio5.5", "rbio6.8"})
    MODES = ("zpd", "sp0", "sp1", "sym", "symh", "symw",
             "asym", "asymh", "asymw", "ppd", "per")

    def current_mode(it):
        try:
            m = call_orig(it, "dwtmode", [], 1)
        except Exception:
            return "sym"
        t = text_of(m)
        return (t or str(m)).strip().lower()

    def filters_of(it, wname):
        got = call_orig(it, "wfilters", [wname], 4)
        return tuple(np.asarray(g, float).ravel() for g in got)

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
            # affine reflection, folding idx back into [0, n)
            j = idx.astype(float).copy()
            s = np.ones(idx.shape)
            c = np.zeros(idx.shape)
            for _ in range(10000):
                lo = j < 0
                hi = j >= n
                if not (lo.any() or hi.any()):
                    break
                if mode == "asymw":
                    c = np.where(lo, c + s * 2 * x[0], c)
                    c = np.where(hi, c + s * 2 * x[-1], c)
                    j = np.where(lo, -j, j)
                    j = np.where(hi, 2 * n - 2 - j, j)
                else:
                    j = np.where(lo, -1 - j, j)
                    j = np.where(hi, 2 * n - 1 - j, j)
                s = np.where(lo | hi, -s, s)
            return s * x[j.astype(int)] + c
        err("wavedec", f"حالت '{mode}' شناخته نیست")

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

    def idwt1(ca, cd, lor, hir, m, per=False):
        lf = len(lor)
        ua = np.zeros(2 * len(ca))
        ua[::2] = ca
        ud = np.zeros(2 * len(cd))
        ud[::2] = cd
        if per:
            # periodized synthesis is circular (measured on the
            # previous waverec: per decomposition reconstructed
            # under 'sym' was wrong, under 'per' exact)
            full = np.zeros(len(ua))
            for j in range(lf):
                full += lor[j] * np.roll(ua, j) \
                    + hir[j] * np.roll(ud, j)
            return full[(lf - 2 + np.arange(m)) % len(ua)]
        full = np.convolve(ua, lor) + np.convolve(ud, hir)
        seg = full[lf - 2:lf - 2 + m]
        if len(seg) < m:
            seg = np.concatenate([seg, np.zeros(m - len(seg))])
        return seg

    # ---------- wavedec ----------
    def b_wavedec(it, a):
        if len(a) not in (3, 4):
            return ORIG["wavedec"](it, a)
        wname = text_of(a[2]) if len(a) == 3 else None
        key = wname.strip().lower() if wname else None
        mode = current_mode(it)
        if len(a) == 3:
            own = key in ADDED or (mode == "asymw"
                                   and key in CORE | ADDED)
        else:
            own = mode == "asymw"
        if not own or mode not in MODES:
            return ORIG["wavedec"](it, a)
        name = "wavedec"
        X = num(a[0])
        if X is None or X.ndim != 2 or min(X.shape) != 1:
            err(name, "x بردار عددی باشد")
        x = X.ravel(order="F")
        if len(x) < 2:
            err(name, "x دست‌کم دو عنصر داشته باشد")
        nv = num(a[1])
        if nv is None or nv.size != 1 \
                or nv.ravel()[0] != int(nv.ravel()[0]) \
                or nv.ravel()[0] < 1:
            got = float(nv.ravel()[0]) if nv is not None \
                and nv.size == 1 else a[1]
            err(name, f"N عدد صحیح باشد، {got} آمد")
        lev = int(nv.ravel()[0])
        maxlev = int(math.floor(math.log2(len(x))))
        if lev > maxlev:
            err(name, f"برای {len(x)} نمونه بیشینه سطح "
                      f"{maxlev} است، نه {lev}")
        if len(a) == 3:
            lod, hid, _, _ = filters_of(it, wname)
        else:
            f1, f2 = num(a[2]), num(a[3])
            if f1 is None or f2 is None or min(f1.shape) != 1 \
                    or min(f2.shape) != 1 \
                    or f1.size != f2.size or f1.size < 2:
                return ORIG["wavedec"](it, a)
            lod, hid = f1.ravel(order="F"), f2.ravel(order="F")
        details, cur = [], x
        for _ in range(lev):
            cur, d = dwt1(cur, lod, hid, mode)
            details.append(d)
        c = np.concatenate([cur] + details[::-1])
        ell = np.array([len(cur)]
                       + [len(d) for d in details[::-1]]
                       + [len(x)], dtype=float)
        return multi_out(it, [c.reshape(1, -1), ell.reshape(1, -1)])

    # ---------- waverec ----------
    def b_waverec(it, a):
        if len(a) != 3:
            return ORIG["waverec"](it, a)
        wname = text_of(a[2])
        key = wname.strip().lower() if wname else None
        if key not in ADDED:
            return ORIG["waverec"](it, a)
        name = "waverec"
        C, L = num(a[0]), num(a[1])
        if C is None or L is None or C.ndim != 2 or L.ndim != 2 \
                or min(C.shape) != 1 or min(L.shape) != 1:
            return ORIG["waverec"](it, a)
        c = C.ravel(order="F")
        ell = L.ravel(order="F")
        if len(ell) < 3 or np.any(ell != np.floor(ell)) \
                or np.any(ell < 1) \
                or int(np.sum(ell[:-1])) != len(c):
            err(name, "مجموع طول‌های L با شمار C نمی‌خواند")
        lens = [int(v) for v in ell]
        lev = len(lens) - 2
        _, _, lor, hir = filters_of(it, wname)
        cur = c[:lens[0]]
        pos = lens[0]
        details = []
        for j in range(lev):
            details.append(c[pos:pos + lens[1 + j]])
            pos += lens[1 + j]
        # details[0] is level lev, details[-1] is level 1
        for j in range(lev, 0, -1):
            cur = idwt1(cur, details[lev - j], lor, hir,
                        lens[lev - j + 2],
                        per=current_mode(it) == "per")
        return cur.reshape(1, -1)

    override("wavedec", b_wavedec,
             "گام ۱۳۶۵: sym2/3/5..10 و coif2/3 و db21..24 "
             "افزوده شد و ضریب‌های حالت asymw درست شد.")
    override("waverec", b_waverec,
             "گام ۱۳۶۵: sym2/3/5..10 و coif2/3 و db21..24 "
             "افزوده شد.")
    return out
