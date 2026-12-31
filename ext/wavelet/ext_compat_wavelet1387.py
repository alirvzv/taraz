# -*- coding: utf-8 -*-
"""گام ۱۳۸۷ — coif5 (لاین ۲، عمق عمودی موجک).

پین‌های ۱۳۵۱/۱۳۵۸/۱۳۶۵: ‏wfilters('sym45') و
wfilters('coif5') خطای نام‌دار می‌دادند (۲۱۵/۲۱۷). این ماژول
coif5 را می‌بندد و sym45 را پین نگه می‌دارد؛ mr.py دست نخورده
و هر مسیر دیگر عیناً به پیاده‌سازی قبلی (ORIG) می‌رود. نام
فایل پس از ext_compat_wavelet1365 بار می‌شود.

ضریب‌ها از کجا و با چه وریفایی: PyWavelets در این VM نصب نبود؛
در این اجرا wheel آن از PyPI گرفته شد (متادیتای wheel ‏1.10.0،
pywt.__version__ ‏1.8.0) و فقط به‌عنوان اوراکل خوانده شد،
وابستگی تازه‌ای به پروژه نیامد. جدول زیر Lo_D ‏coif5 است و
مستقل از منبع هم سنجیده شد: طول ۳۰، جمع sqrt(2)، نرم ۱،
بیشینهٔ همبستگی تعامد در شیفت‌های زوج 1.6e-17، گشتاورهای
صفرشوندهٔ موجک p=0..9 و گشتاور خام مقیاس W=Lo_R/sqrt(2)
برابر 10^p برای p=1..9 (مرکز 2N=10). قرارداد جهت با نام‌های
مشترک چک شد: Lo_D تراز برای haar/db2/db10/sym10/coif1 با
dec_lo ‏PyWavelets تا 5e-12 یکی است؛ ولی coif2/coif3 تراز
برعکس‌اند (Lo_D تراز = rec_lo، اختلاف 0.87 و 0.78) و با
مثال مستند coifwavf('coif2') هم نمی‌خوانند (مستند
[0.0116 -0.0293 ...]، تراز [-0.00051 -0.00129 ...])؛ آن نقص
جهت در این گام اصلاح نمی‌شود و در یادداشت ۱۳۸۷ کاتالوگ شده،
چون مسیرهای داخلی ext_compat581 از همان جهت تغذیه می‌شوند.
coif5 با جهت مستند می‌آید: Lo_D جدول زیر، Lo_R برعکسش،
Hi_D ‏qmf و coifwavf ‏= Lo_R/sqrt(2).

سطح‌های بسته‌شده برای coif5 همان‌هایی‌اند که coif3 داشت و
coif5 نداشت: wfilters و coifwavf و dwt و idwt و wavedec و
waverec و dwpt. بانک فیلتر همان تعریف مستند گام‌های
۱۳۵۸/۱۳۶۵ است (کرنل reverse(Lo_D)/reverse(Hi_D) روی گسترش
dwtmode، سنتز upsample و کانولوشن Lo_R/Hi_R با برش lf-2 و
سنتز دایره‌ای در per). sym45 همچنان خطای نام‌دار می‌دهد:
PyWavelets سقفش sym20 است و جدول وریفای‌پذیر sym45 در دسترس
نبود؛ ضریب حدسی ساخته نمی‌شود. شاهد:
tests/wavelet/test_vertical1387.py.
"""

import math

import numpy as np

# Lo_D of coif5 (30 taps), verified as described above.
_COIF5_LOD = np.array([
    -9.604010112767894e-08, -1.6237995172048338e-07,
    2.0612203985788783e-06, 3.7007277113394796e-06,
    -2.1270221672515614e-05, -4.12198619242655e-05,
    0.00014035632812373243, 0.0003018579416682448,
    -0.0006375589261258812, -0.0016616273039298788,
    0.0024315754425382886, 0.006761520220620417,
    -0.009159507338676163, -0.019758391600965465,
    0.032674799467057355, 0.041287530472117834,
    -0.10556315130733723, -0.06203775157498196,
    0.4379823066591634, 0.7742936228603274,
    0.42157126673075435, -0.052046670253554764,
    -0.09192158806008609, 0.028169744270532353,
    0.023408322118927783, -0.010131584846900276,
    -0.00415931262757864, 0.0021782943778456947,
    0.0003585777411617577, -0.000212081862067494,
])


def _quad():
    lod = _COIF5_LOD
    lf = len(lod)
    hid = np.array([-((-1.0) ** k) * lod[lf - 1 - k]
                    for k in range(lf)])
    return lod, hid, lod[::-1].copy(), hid[::-1].copy()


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
    LOD, HID, LOR, HIR = _quad()
    MODES = ("zpd", "sp0", "sp1", "spd", "sym", "symh", "symw",
             "asym", "asymh", "asymw", "ppd", "per")

    def override(name, fn, note):
        out[name] = (fn, OHELP.get(name, name) + "\n" + note,
                     OARITY.get(name, (0, 99)),
                     OCAT.get(name, CAT))

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def is_coif5(v):
        t = text_of(v)
        return t is not None and t.strip().lower() == "coif5"

    def num(v):
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.dtype == object or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def current_mode(it):
        try:
            m = ORIG["dwtmode"](it, [])
        except Exception:
            return "sym"
        t = text_of(m)
        return (t or str(m)).strip().lower()

    # ---------- extension values (documented dwtmode) ----------
    def ext_values(x, idx, mode):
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
        err("dwt", f"حالت '{mode}' شناخته نیست")

    def dwt1(x, mode):
        n, lf = len(x), len(LOD)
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
        return seg @ LOD[::-1], seg @ HID[::-1]

    def idwt1(ca, cd, m, per=False):
        lf = len(LOR)
        ua = np.zeros(2 * len(ca))
        ua[::2] = ca
        ud = np.zeros(2 * len(cd))
        ud[::2] = cd
        if per:
            full = np.zeros(len(ua))
            for j in range(lf):
                full += LOR[j] * np.roll(ua, j) \
                    + HIR[j] * np.roll(ud, j)
            return full[(lf - 2 + np.arange(m)) % len(ua)]
        full = np.convolve(ua, LOR) + np.convolve(ud, HIR)
        seg = full[lf - 2:lf - 2 + m]
        if len(seg) < m:
            seg = np.concatenate([seg, np.zeros(m - len(seg))])
        return seg

    # ---------- wfilters / coifwavf ----------
    def b_wfilters(it, a):
        if len(a) >= 1 and is_coif5(a[0]):
            if len(a) == 1:
                return multi_out(it, [f.reshape(1, -1) for f in
                                      (LOD, HID, LOR, HIR)])
            if len(a) == 2:
                t = text_of(a[1])
                key = t.strip().lower() if t else None
                if key == "d":
                    return multi_out(
                        it, [LOD.reshape(1, -1),
                             HID.reshape(1, -1)])
                if key == "r":
                    return multi_out(
                        it, [LOR.reshape(1, -1),
                             HIR.reshape(1, -1)])
        return ORIG["wfilters"](it, a)

    def b_coifwavf(it, a):
        if len(a) == 1 and is_coif5(a[0]):
            return (LOR / math.sqrt(2.0)).reshape(1, -1)
        return ORIG["coifwavf"](it, a)

    # ---------- dwt / idwt ----------
    def parse_mode_nv(args):
        if len(args) >= 2:
            t = text_of(args[-2])
            if t is not None and t.strip().lower() == "mode":
                mv = text_of(args[-1])
                if mv is not None:
                    return args[:-2], mv.strip().lower()
        return args, None

    def b_dwt(it, a):
        args, mode_nv = parse_mode_nv(list(a))
        if len(args) != 2 or not is_coif5(args[1]):
            return ORIG["dwt"](it, a)
        mode = mode_nv or current_mode(it)
        if mode not in MODES:
            return ORIG["dwt"](it, a)
        X = num(args[0])
        if X is None or X.ndim != 2:
            return ORIG["dwt"](it, a)
        rowvec = X.shape[0] == 1 and X.shape[1] > 1
        cols = [X.ravel(order="F")] if min(X.shape) == 1 else \
            [X[:, j] for j in range(X.shape[1])]
        cas, cds = [], []
        for col in cols:
            ca, cd = dwt1(col, mode)
            cas.append(ca)
            cds.append(cd)
        ca = np.column_stack(cas)
        cd = np.column_stack(cds)
        if rowvec:
            ca, cd = ca.T, cd.T
        return multi_out(it, [ca, cd])

    def b_idwt(it, a):
        args, mode_nv = parse_mode_nv(list(a))
        if len(args) not in (3, 4) or not is_coif5(args[2]):
            return ORIG["idwt"](it, a)
        CA, CD = num(args[0]), num(args[1])
        if CA is None or CD is None:
            return ORIG["idwt"](it, a)
        mode = mode_nv or current_mode(it)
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
        outs = []
        for ca, cd in zip(cas, cds):
            m = length if length is not None else \
                2 * len(ca) - len(LOR) + 2
            outs.append(idwt1(ca, cd, m, per=mode == "per"))
        y = np.column_stack(outs)
        return y.T if rowvec else y

    # ---------- wavedec / waverec ----------
    def b_wavedec(it, a):
        if len(a) != 3 or not is_coif5(a[2]):
            return ORIG["wavedec"](it, a)
        name = "wavedec"
        mode = current_mode(it)
        if mode not in MODES:
            return ORIG["wavedec"](it, a)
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
        details, cur = [], x
        for _ in range(lev):
            cur, d = dwt1(cur, mode)
            details.append(d)
        c = np.concatenate([cur] + details[::-1])
        ell = np.array([len(cur)]
                       + [len(d) for d in details[::-1]]
                       + [len(x)], dtype=float)
        return multi_out(it, [c.reshape(1, -1),
                              ell.reshape(1, -1)])

    def b_waverec(it, a):
        if len(a) != 3 or not is_coif5(a[2]):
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
        cur = c[:lens[0]]
        pos = lens[0]
        details = []
        for j in range(lev):
            details.append(c[pos:pos + lens[1 + j]])
            pos += lens[1 + j]
        for j in range(lev, 0, -1):
            cur = idwt1(cur, details[lev - j],
                        lens[lev - j + 2],
                        per=current_mode(it) == "per")
        return cur.reshape(1, -1)

    # ---------- dwpt (delegate with explicit filters) ----------
    def b_dwpt(it, a):
        if len(a) >= 2 and is_coif5(a[1]):
            return ORIG["dwpt"](
                it, [a[0], LOD.reshape(1, -1),
                     HID.reshape(1, -1)] + list(a[2:]))
        return ORIG["dwpt"](it, a)

    override("wfilters", b_wfilters,
             "گام ۱۳۸۷: coif5 (۳۰ ضریب، وریفای تعامد و "
             "گشتاور) افزوده شد؛ sym45 پین ماند.")
    override("coifwavf", b_coifwavf,
             "گام ۱۳۸۷: coif5 افزوده شد (Lo_R/sqrt(2)).")
    override("dwt", b_dwt, "گام ۱۳۸۷: coif5 افزوده شد.")
    override("idwt", b_idwt, "گام ۱۳۸۷: coif5 افزوده شد.")
    override("wavedec", b_wavedec,
             "گام ۱۳۸۷: coif5 افزوده شد.")
    override("waverec", b_waverec,
             "گام ۱۳۸۷: coif5 افزوده شد.")
    override("dwpt", b_dwpt, "گام ۱۳۸۷: coif5 افزوده شد.")
    return out
