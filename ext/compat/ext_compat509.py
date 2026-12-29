# -*- coding: utf-8 -*-
"""گام ۵۰۹ — بستن کاستی‌های Wavelet Toolbox (D1 تا D8 فاز ۵۰۶).

شاهد هر حکم یا قرارداد مستند MathWorks است یا همانی تحلیلی
(بازسازی دقیق، بقای انرژی، مثال عددی مستند). آن‌چه سند ندارد
با برچسب «حدس» می‌آید و در compat509-fa.md کاتالوگ است.

D1 خانواده‌های bior/rbio از ساختار تحلیلی
Cohen-Daubechies-Feauveau مشتق شدند (فیلتر بازسازی، B-spline
دوجمله‌ای؛ فیلتر تجزیه از m0(w)=cos^Nd(w/2)*Q(sin^2(w/2)) با
Q چندجمله‌ای Bezout)؛ مثال مستند biorwavf('bior2.2') عیناً
بازتولید می‌شود. انتخاب فاکتورگیری متلب برای برخی مرتبه‌ها
(مثلاً bior4.4) از سند برنمی‌آید: حدس. sym/coif دیگر و fk
بی‌منبع ماندند. db تا db20 از scipy.signal.daub.
D2 centfrq سه‌خروجی مستند [FREQ,XVAL,RECFREQ]؛ RECFREQ قلهٔ
FFT روی شبکهٔ wavefun است (morl: 0.8125؛ db2 با ITER=8:
0.6667، هر دو شاهد مستند/پین). خروجی نخست هم‌چنان مقدار
ریز شبکه‌ای است؛ برابری آن با مقدار متلب نامشخص ماند.
D3 wthcoef: سند می‌گوید P درصد ضرایب کوچک‌ترِ صفرشونده است،
نه نگه‌داشته‌شونده؛ گردکردن ceil حدسِ سازگار با پین است.
D4 wdenoise2: پیش‌فرض مستند bior4.4 و CycleSpinning واقعی و
SHIFTS مستند؛ الگوریتم دقیق Bayes پسین‌میانه بی‌سند است و
تقریب آن حدس خوانده می‌شود.
D5 wsst پیش‌فرض مستند 32 صدا/اکتاو و bump؛ wcoherence
هموارسازی پیش‌فرض 12 مقیاس. پارامتر دقیق bump/morse حدس.
D6 cwtft فیلد mean و فرم‌های سلولی scales/wavelet مستند در
مثال‌های MathWorks؛ wavefun2 جهت W1/W2 از قرارداد
ماتریسی (سطر=y) استنتاج شد: حدسِ برچسب‌دار.
D7 modwpt ردیف‌های ترتیبی (sequency) و cfreq صعودی مستند و
خروجی پنجم relenergy؛ fk18 بی‌ضرایب ماند و پیش‌فرض sym4
ماند (پین D7 نمی‌گذرد).
D8 نام‌های مستند غایب ساخته شدند؛ dtcwt در سند متلب یافت
نشد و ساخته نشد؛ dualtree (Kingsbury Q-shift) بی‌ضرایب
منبع‌دار ماند؛ wt/iwt دیسپچ متد بانک فیلترند، نه تابع
مستقل مستند.
"""
import math
import re
from math import comb

import numpy as np


def register(H):
    np_ = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    import mr as _mr

    ORIG = dict(_mr.BUILTINS)
    OHELP = dict(_mr.BUILTIN_HELP)
    OARITY = dict(_mr.BUILTIN_ARITY)
    OCAT = {}
    for _t, _names in _mr._HELP_CATEGORIES:
        for _nm in _names:
            OCAT[_nm] = _t
    CAT = "سیگنال و FFT"
    out = {}

    def add(name, fn, help_text, arity):
        out[name] = (fn, help_text, arity, CAT)

    def override(name, fn, note, arity=None):
        out[name] = (fn, OHELP.get(name, name) + "\n" + note,
                     OARITY.get(name, (0, 99)) if arity is None
                     else arity,
                     OCAT.get(name, CAT))

    def err(msg):
        raise EvalError(msg)

    # ---------- helpers (pattern of ext_compat505) ----------
    def is_num(v):
        return isinstance(v, (int, float, np.integer,
                              np.floating)) \
            and not isinstance(v, bool)

    def num_mat(v, name, what):
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.dtype == object or a.ndim != 2 \
                or a.size == 0 or not np.all(np.isfinite(a)):
            err(f"{name}: {what} ماتریس عددی متناهی باشد")
        return np.asarray(a, dtype=complex) \
            if np.iscomplexobj(a) else np.asarray(a, float)

    def num_vec(v, name, what):
        a = num_mat(v, name, what)
        if min(a.shape) != 1:
            err(f"{name}: {what} بردار باشد")
        return a.ravel(order="F")

    def real_vec(v, name, what):
        a = num_vec(v, name, what)
        if np.iscomplexobj(a) and np.any(np.imag(a) != 0):
            err(f"{name}: {what} حقیقی باشد")
        return np.real(a).astype(float)

    def real_mat(v, name, what):
        a = num_mat(v, name, what)
        if np.iscomplexobj(a) and np.any(np.imag(a) != 0):
            err(f"{name}: {what} حقیقی باشد")
        return np.real(a).astype(float)

    def scalar_num(v, name, what):
        if is_num(v):
            return float(v)
        a = as_array(v)
        if isinstance(a, np.ndarray) and a.size == 1 \
                and not np.iscomplexobj(a):
            return float(np.real(a.ravel()[0]))
        err(f"{name}: {what} عدد اسکالر باشد")

    def scalar_int(v, name, what, lo=None, hi=None):
        x = scalar_num(v, name, what)
        if not np.isfinite(x) or x != round(x):
            err(f"{name}: {what} عدد صحیح باشد")
        x = int(round(x))
        if lo is not None and x < lo:
            err(f"{name}: {what} دست‌کم {lo} باشد")
        if hi is not None and x > hi:
            err(f"{name}: {what} حداکثر {hi} باشد")
        return x

    def text_arg(v, name, what):
        t = text_of(v)
        if t is None:
            err(f"{name}: {what} متن باشد")
        return t.strip()

    def row(v):
        return np.asarray(v, dtype=float).reshape(1, -1)

    def scal(v):
        return np.array([[float(v)]])

    def struct(fields):
        return StructArray(list(fields), [[dict(fields)]])

    def nout(it):
        return it._nout_stack[-1] \
            if getattr(it, "_nout_stack", None) else 1

    def cell_items(v):
        if isinstance(v, CellArray):
            return list(v.data)
        return None

    # ---------- filter bank ----------
    SYM4 = np.array(
        [0.03222310060407815, -0.012603967262037833,
         -0.09921954357693522, 0.29785779560527736,
         0.8037387518059161, 0.49761866763201545,
         -0.02963552764599851,
         -0.07576571478927333])[::-1].copy()
    COIF1 = np.array(
        [-0.01565572811320666, -0.07273261960772927,
         0.38486484703417495, 0.8525720204020061,
         0.33789766183660336, -0.07273261917875344])
    BIOR_PAIRS = {(1, 1), (1, 3), (1, 5), (2, 2), (2, 4),
                  (2, 6), (2, 8), (3, 1), (3, 3), (3, 5),
                  (3, 7), (3, 9), (4, 4), (5, 5), (6, 8)}
    _fcache = {}

    def _laurent_mul(a, b):
        outd = {}
        for ea, ca in a.items():
            for eb, cb in b.items():
                outd[ea + eb] = outd.get(ea + eb, 0.0) + ca * cb
        return outd

    def bior_raw(nr, nd):
        """(RF, DF) با جمع ۱؛ ساختار CDF تحلیلی (D1)."""
        rf = np.array([comb(nr, k) for k in range(nr + 1)],
                      float) / 2.0 ** nr
        m = (nr + nd) // 2 - 1
        y = {0: 0.5, 1: -0.25, -1: -0.25}
        q = {0: 1.0}
        term = {0: 1.0}
        for k in range(1, m + 1):
            term = _laurent_mul(term, y)
            for e, c in term.items():
                q[e] = q.get(e, 0.0) + comb(m + k, k) * c
        base = {k: comb(nd, k) / 2.0 ** nd
                for k in range(nd + 1)}
        dfd = _laurent_mul(base, q)
        exps = sorted(dfd)
        return rf, np.array([dfd[e] for e in exps])

    def _pad_center(w, length):
        left = (length - len(w)) // 2
        return np.concatenate(
            [np.zeros(left), w,
             np.zeros(length - len(w) - left)])

    def _qmf(w):
        return np.array([((-1.0) ** k) * w[len(w) - 1 - k]
                         for k in range(len(w))])

    def filters_of(wname, name="wavelet"):
        """(canon, LoD, HiD, LoR, HiR) یا خطا."""
        key = wname.strip().lower()
        if key in _fcache:
            return _fcache[key]
        got = None
        m = re.fullmatch(r"(bior|rbio)(\d+)\.(\d+)", key)
        if m:
            nr, nd = int(m.group(2)), int(m.group(3))
            if (nr, nd) not in BIOR_PAIRS:
                err(f"{name}: جفت مرتبهٔ '{key}' در فهرست "
                    "مستند bior نیست")
            rf, df = bior_raw(nr, nd)
            if m.group(1) == "rbio":
                rf, df = df, rf
            length = max(len(rf), len(df))
            length += length % 2
            lod = math.sqrt(2.0) * _pad_center(df, length)
            lor = math.sqrt(2.0) \
                * _pad_center(rf, length)[::-1].copy()
            hid = _qmf(lor[::-1])
            hir = _qmf(lod)[::-1].copy()
            got = (key, lod, hid, lor, hir)
        elif key in ("haar", "db1"):
            lod = np.array([1.0, 1.0]) / math.sqrt(2.0)
            got = ("haar", lod, _orth_hid(lod),
                   lod[::-1].copy(), _orth_hid(lod)[::-1].copy())
        elif re.fullmatch(r"db([2-9]|1[0-9]|20)", key):
            from mr import daub_coeffs as daub
            lod = np.asarray(daub(int(key[2:])), float) \
                [::-1].copy()
            hid = _orth_hid(lod)
            got = (key, lod, hid, lod[::-1].copy(),
                   hid[::-1].copy())
        elif key == "sym4":
            lod = SYM4
            hid = _orth_hid(lod)
            got = (key, lod, hid, lod[::-1].copy(),
                   hid[::-1].copy())
        elif key == "coif1":
            lod = COIF1
            hid = _orth_hid(lod)
            got = (key, lod, hid, lod[::-1].copy(),
                   hid[::-1].copy())
        if got is None:
            err(f"{name}: موجک '{wname}' پشتیبانی نمی‌شود؛ "
                "'haar'، 'db1' تا 'db20'، 'sym4'، 'coif1'، "
                "خانواده‌های مستند 'biorNr.Nd' و 'rbioNr.Nd' "
                "(sym/coif دیگر و fk بی‌منبع ماندند)")
        _fcache[key] = got
        return got

    def _orth_hid(lod):
        lf = len(lod)
        return np.array([-((-1.0) ** k) * lod[lf - 1 - k]
                         for k in range(lf)])

    def is_new_family(wname):
        key = wname.strip().lower()
        return bool(re.fullmatch(r"(bior|rbio)\d+\.\d+", key)) \
            or bool(re.fullmatch(r"db(1[1-9]|20)", key))

    def parse_pair(args, i, name, kind="d"):
        """نام موجک یا جفت فیلتر؛ (lod,hid,lor,hir,used)."""
        if i >= len(args):
            err(f"{name}: نام موجک یا جفت فیلتر می‌خواهد")
        t = text_of(args[i])
        if t is not None:
            _, lod, hid, lor, hir = filters_of(t, name)
            return lod, hid, lor, hir, 1
        if i + 1 >= len(args):
            err(f"{name}: دو فیلتر هم‌طول می‌خواهد")
        f1 = real_vec(args[i], name, "فیلتر نخست")
        f2 = real_vec(args[i + 1], name, "فیلتر دوم")
        if len(f1) != len(f2) or len(f1) < 2 or len(f1) % 2:
            err(f"{name}: دو فیلتر هم‌طول زوج باشند")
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
        idx = pad + 2 * np.arange(cnt)[:, None] + 1 \
            - np.arange(lf)[None, :]
        return ext[idx] @ lod, ext[idx] @ hid

    def idwt1(ca, cd, lor, hir, length):
        lf = len(lor)
        ua = np.zeros(2 * len(ca)); ua[::2] = ca
        ud = np.zeros(2 * len(cd)); ud[::2] = cd
        full = np.convolve(ua, lor) + np.convolve(ud, hir)
        return full[lf - 2:lf - 2 + length]

    def dwt2_core(X, lod, hid):
        rows_a, rows_d = [], []
        for r in X:
            a, d = dwt1(r, lod, hid)
            rows_a.append(a); rows_d.append(d)
        ra, rd = np.array(rows_a), np.array(rows_d)
        def cols(M):
            ca, cd = [], []
            for j in range(M.shape[1]):
                a, d = dwt1(M[:, j], lod, hid)
                ca.append(a); cd.append(d)
            return np.column_stack(ca), np.column_stack(cd)
        ca, cv = cols(ra)
        ch, cd = cols(rd)
        return ca, ch, cv, cd

    def idwt2_core(ca, ch, cv, cd, lor, hir, shape):
        def inv_cols(lo, hi, length):
            return np.column_stack(
                [idwt1(lo[:, j], hi[:, j], lor, hir, length)
                 for j in range(lo.shape[1])])
        ra = inv_cols(ca, cv, shape[0])
        rd = inv_cols(ch, cd, shape[0])
        return np.array(
            [idwt1(ra[i], rd[i], lor, hir, shape[1])
             for i in range(shape[0])])

    def _new_wname_arg(a, idx):
        if idx < len(a):
            t = text_of(a[idx])
            if t is not None and is_new_family(t):
                return t
        return None

    def b_dwt(it, a):
        if len(a) < 2 or _new_wname_arg(a, 1) is None:
            return ORIG["dwt"](it, a)
        name = "dwt"
        if len(a) != 2:
            err("dwt با خانوادهٔ دوسویه فقط فرم "
                "[cA,cD] = dwt(x,'bior3.5') را می‌پذیرد")
        _, lod, hid, _, _ = filters_of(text_of(a[1]), name)
        mat = real_mat(a[0], name, "x")
        rowvec = mat.shape[0] == 1 and mat.shape[1] > 1
        cols = [mat.ravel(order="F")] if min(mat.shape) == 1 \
            else [mat[:, j] for j in range(mat.shape[1])]
        cas, cds = [], []
        for col in cols:
            ca, cd = dwt1(col, lod, hid)
            cas.append(ca); cds.append(cd)
        ca = np.column_stack(cas); cd = np.column_stack(cds)
        if rowvec:
            ca, cd = ca.T, cd.T
        return multi_out(it, [ca, cd])

    def b_idwt(it, a):
        if len(a) < 3 or _new_wname_arg(a, 2) is None:
            return ORIG["idwt"](it, a)
        name = "idwt"
        if len(a) > 4:
            err("idwt: ورودی اضافه شناخته نیست")
        _, _, _, lor, hir = filters_of(text_of(a[2]), name)
        ca_m = real_mat(a[0], name, "cA")
        cd_m = real_mat(a[1], name, "cD")
        if ca_m.shape != cd_m.shape:
            err("idwt: cA و cD هم‌اندازه باشند")
        rowvec = ca_m.shape[0] == 1 and ca_m.shape[1] > 1
        cnt = ca_m.shape[1] if rowvec else ca_m.shape[0]
        default = 2 * cnt - len(lor) + 2
        length = scalar_int(a[3], name, "L", 1, default) \
            if len(a) == 4 else default
        pairs = [(ca_m.ravel(order="F"),
                  cd_m.ravel(order="F"))] \
            if min(ca_m.shape) == 1 else \
            [(ca_m[:, j], cd_m[:, j])
             for j in range(ca_m.shape[1])]
        outm = np.column_stack(
            [idwt1(ca, cd, lor, hir, length)
             for ca, cd in pairs])
        return outm.T if rowvec else outm

    def b_wavedec(it, a):
        if len(a) < 3 or _new_wname_arg(a, 2) is None:
            return ORIG["wavedec"](it, a)
        name = "wavedec"
        if len(a) != 3:
            err("wavedec: ورودی اضافه شناخته نیست")
        x = real_vec(a[0], name, "x")
        level = scalar_int(a[1], name, "N", 1)
        if level > int(np.floor(np.log2(len(x)))):
            err("wavedec: سطح از بیشینهٔ مجاز بزرگ‌تر است")
        _, lod, hid, _, _ = filters_of(text_of(a[2]), name)
        details, cur = [], x
        for _ in range(level):
            cur, d = dwt1(cur, lod, hid)
            details.append(d)
        parts = [cur] + details[::-1]
        lengths = [len(cur)] + [len(d) for d in details[::-1]] \
            + [len(x)]
        return multi_out(
            it, [row(np.concatenate(parts)), row(lengths)])

    def b_waverec(it, a):
        if len(a) < 3 or _new_wname_arg(a, 2) is None:
            return ORIG["waverec"](it, a)
        name = "waverec"
        if len(a) != 3:
            err("waverec: ورودی اضافه شناخته نیست")
        C = real_vec(a[0], name, "C")
        L = real_vec(a[1], name, "L")
        if len(L) < 3 or np.any(L != np.round(L)) \
                or np.any(L < 1) \
                or sum(int(v) for v in L[:-1]) != len(C):
            err("waverec: C و L با هم نمی‌خوانند")
        lengths = [int(v) for v in L]
        level = len(lengths) - 2
        _, _, _, lor, hir = filters_of(text_of(a[2]), name)
        cur = C[:lengths[0]]
        pos = lengths[0]
        details = []
        for i in range(level):
            details.append(C[pos:pos + lengths[1 + i]])
            pos += lengths[1 + i]
        for i in range(level):
            j = level - i
            parent = lengths[-1] if j == 1 \
                else lengths[level - (j - 1) + 1]
            cur = idwt1(cur, details[i], lor, hir, parent)
        return row(cur)

    def b_dwt2(it, a):
        if len(a) < 2 or _new_wname_arg(a, 1) is None:
            return ORIG["dwt2"](it, a)
        name = "dwt2"
        if len(a) != 2:
            err("dwt2: ورودی اضافه شناخته نیست")
        X = real_mat(a[0], name, "X")
        _, lod, hid, _, _ = filters_of(text_of(a[1]), name)
        return multi_out(it, list(dwt2_core(X, lod, hid)))

    def b_idwt2(it, a):
        if len(a) < 5 or _new_wname_arg(a, 4) is None:
            return ORIG["idwt2"](it, a)
        name = "idwt2"
        if len(a) > 6:
            err("idwt2: ورودی اضافه شناخته نیست")
        bands = [real_mat(a[i], name, "زیرباند")
                 for i in range(4)]
        if len({b.shape for b in bands}) != 1:
            err("idwt2: چهار زیرباند هم‌اندازه باشند")
        _, _, _, lor, hir = filters_of(text_of(a[4]), name)
        if len(a) == 6:
            s = real_vec(a[5], name, "S")
            if len(s) != 2:
                err("idwt2: S دو مؤلفه داشته باشد")
            shape = (int(s[0]), int(s[1]))
        else:
            shape = (2 * bands[0].shape[0] - len(lor) + 2,
                     2 * bands[0].shape[1] - len(lor) + 2)
        return idwt2_core(*bands, lor, hir, shape)

    def b_wavedec2(it, a):
        if len(a) < 3 or _new_wname_arg(a, 2) is None:
            return ORIG["wavedec2"](it, a)
        name = "wavedec2"
        if len(a) != 3:
            err("wavedec2: ورودی اضافه شناخته نیست")
        X = real_mat(a[0], name, "X")
        level = scalar_int(a[1], name, "N", 1)
        if level > int(np.floor(np.log2(min(X.shape)))):
            err("wavedec2: سطح از بیشینهٔ مجاز بزرگ‌تر است")
        _, lod, hid, _, _ = filters_of(text_of(a[2]), name)
        details, cur, sizes = [], X, []
        for _ in range(level):
            cur, ch, cv, cd = dwt2_core(cur, lod, hid)
            details.append((ch, cv, cd))
            sizes.append(cur.shape)
        parts = [cur.ravel(order="F")]
        for ch, cv, cd in details[::-1]:
            parts += [ch.ravel(order="F"),
                      cv.ravel(order="F"),
                      cd.ravel(order="F")]
        S = [sizes[-1]] + sizes[::-1] + [X.shape]
        return multi_out(
            it, [row(np.concatenate(parts)),
                 np.array(S, float)])

    def b_waverec2(it, a):
        if len(a) < 3 or _new_wname_arg(a, 2) is None:
            return ORIG["waverec2"](it, a)
        name = "waverec2"
        if len(a) != 3:
            err("waverec2: ورودی اضافه شناخته نیست")
        C = real_vec(a[0], name, "C")
        S = real_mat(a[1], name, "S")
        if S.shape[1] != 2 or S.shape[0] < 3:
            err("waverec2: S ماتریس اندازه‌ها باشد")
        sizes = [(int(r[0]), int(r[1])) for r in S]
        level = len(sizes) - 2
        _, _, _, lor, hir = filters_of(text_of(a[2]), name)
        pos = 0
        def take(shape):
            nonlocal pos
            cnt = shape[0] * shape[1]
            v = C[pos:pos + cnt].reshape(shape, order="F")
            pos += cnt
            return v
        cur = take(sizes[0])
        bands = []
        for i in range(level):
            shape = sizes[1 + i]
            bands.append((take(shape), take(shape),
                          take(shape)))
        if pos != len(C):
            err("waverec2: C و S با هم نمی‌خوانند")
        for i in range(level):
            parent = sizes[-1] if i == level - 1 \
                else sizes[level - i]
            cur = idwt2_core(cur, *bands[i], lor, hir, parent)
        return cur

    def b_wfilters(it, a):
        name = "wfilters"
        if not 1 <= len(a) <= 2:
            err("wfilters نام موجک می‌خواهد: "
                "[LoD,HiD,LoR,HiR] = wfilters('db2')")
        wname = text_arg(a[0], name, "نام موجک")
        _, lod, hid, lor, hir = filters_of(wname, name)
        rows = [row(f) for f in (lod, hid, lor, hir)]
        if len(a) == 2:
            t = text_arg(a[1], name, "نوع").lower()
            if t not in ("d", "r"):
                err("wfilters: ورودی دوم 'd' یا 'r' است")
            rows = rows[:2] if t == "d" else rows[2:]
        return multi_out(it, rows)

    def b_biorfilt(it, a):
        name = "biorfilt"
        # documented form biorfilt(DF,RF); legacy name form
        # of step 417 kept for orthogonal names
        if a and text_of(a[0]) is not None:
            wname = text_arg(a[0], name, "نام موجک")
            _, lod, hid, lor, hir = filters_of(wname, name)
            rows = [row(f) for f in (lod, hid, lor, hir)]
            if len(a) == 2:
                t = text_arg(a[1], name, "نوع").lower()
                if t not in ("d", "r"):
                    err("biorfilt: ورودی دوم 'd' یا 'r' است")
                rows = rows[:2] if t == "d" else rows[2:]
            elif len(a) != 1:
                err("biorfilt: ورودی اضافه شناخته نیست")
            return multi_out(it, rows)
        if len(a) != 2:
            err("biorfilt دو فیلتر می‌خواهد: "
                "[LoD,HiD,LoR,HiR] = biorfilt(DF,RF)")
        df = real_vec(a[0], name, "DF")
        rf = real_vec(a[1], name, "RF")
        length = max(len(df), len(rf))
        length += length % 2
        lod = math.sqrt(2.0) * _pad_center(df, length)
        lor = math.sqrt(2.0) * _pad_center(rf, length)[::-1]
        hid = _qmf(lor[::-1])
        hir = _qmf(lod)[::-1].copy()
        return multi_out(it, [row(lod), row(hid), row(lor),
                              row(hir)])

    # ---------- stationary transform (D1) ----------
    def swt1_level(x, lod, hid, step):
        n, lf = len(x), len(lod)
        idx = (np.arange(n)[:, None] + step
               - step * np.arange(lf)[None, :]) % n
        return x[idx] @ lod, x[idx] @ hid

    def iswt1_level(a, d, lor, hir, step):
        # adjoint of the synthesis convolution pair, halved;
        # for orthogonal filters lor[::-1] is lod itself
        n, lf = len(a), len(lor)
        idx = (np.arange(n)[:, None] - step
               + step * np.arange(lf)[None, :]) % n
        return 0.5 * (a[idx] @ lor[::-1] + d[idx] @ hir[::-1])

    def b_swt(it, a):
        name = "swt"
        if len(a) < 3:
            err("swt سه ورودی می‌خواهد: swc = swt(x,n,'db2')")
        x = real_vec(a[0], name, "x")
        level = scalar_int(a[1], name, "n", 1, 30)
        if len(x) % (2 ** level):
            err(f"swt: 2^n طول x را تقسیم کند؛ طول {len(x)} "
                f"بر {2 ** level} بخش‌پذیر نیست")
        lod, hid, _, _, used = parse_pair(a, 2, name, "d")
        if len(a) != 2 + used:
            err("swt: ورودی اضافه شناخته نیست")
        swa, swd, cur = [], [], x
        for j in range(1, level + 1):
            cur, d = swt1_level(cur, lod, hid, 2 ** (j - 1))
            swa.append(cur); swd.append(d)
        swa = np.array(swa); swd = np.array(swd)
        if nout(it) >= 2:
            return multi_out(it, [swa, swd])
        return np.vstack([swd, swa[-1:]])

    def b_iswt(it, a):
        name = "iswt"
        if len(a) < 2:
            err("iswt دو ورودی می‌خواهد: x = iswt(swc,'db2')")
        if len(a) >= 3 and text_of(a[1]) is None:
            swa = real_mat(a[0], name, "swa")
            swd = real_mat(a[1], name, "swd")
            if swa.shape[1] != swd.shape[1]:
                err("iswt: swa و swd هم‌پهنا باشند")
            _, _, lor, hir, used = parse_pair(a, 2, name, "r")
            if len(a) != 2 + used:
                err("iswt: ورودی اضافه شناخته نیست")
            cur, details = swa[-1], swd
        else:
            swc = real_mat(a[0], name, "swc")
            if swc.shape[0] < 2:
                err("iswt: swc دست‌کم دو سطر داشته باشد")
            _, _, lor, hir, used = parse_pair(a, 1, name, "r")
            if len(a) != 1 + used:
                err("iswt: ورودی اضافه شناخته نیست")
            cur, details = swc[-1], swc[:-1]
        for j in range(len(details), 0, -1):
            cur = iswt1_level(cur, details[j - 1], lor, hir,
                              2 ** (j - 1))
        return row(cur)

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

    def iswt2_level(ca, ch, cv, cd, lor, hir, step):
        def inv_axis(lo, hi, axis):
            lo = np.moveaxis(lo, axis, 0)
            hi = np.moveaxis(hi, axis, 0)
            cols = [iswt1_level(lo[:, j], hi[:, j], lor, hir,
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
        X = real_mat(a[0], name, "X")
        level = scalar_int(a[1], name, "n", 1, 30)
        if X.shape[0] % (2 ** level) \
                or X.shape[1] % (2 ** level):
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
        if nout(it) >= 2:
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
        a = np.asarray(a, float)
        return a[:, :, None] if a.ndim == 2 else a

    def b_iswt2(it, a):
        name = "iswt2"
        if len(a) < 5 or text_of(a[1]) is not None:
            err("iswt2 چهار زیرباند می‌خواهد: "
                "x = iswt2(A,H,V,D,'db2')")
        A = _mat3(a[0], name, "A")
        Hm = _mat3(a[1], name, "H")
        Vm = _mat3(a[2], name, "V")
        Dm = _mat3(a[3], name, "D")
        if not (Hm.shape == Vm.shape == Dm.shape) \
                or A.shape[:2] != Hm.shape[:2]:
            err("iswt2: A و H و V و D هم‌اندازه باشند")
        _, _, lor, hir, used = parse_pair(a, 4, name, "r")
        if len(a) != 4 + used:
            err("iswt2: ورودی اضافه شناخته نیست")
        cur = A[:, :, -1]
        for j in range(Hm.shape[2], 0, -1):
            cur = iswt2_level(cur, Hm[:, :, j - 1],
                              Vm[:, :, j - 1],
                              Dm[:, :, j - 1], lor, hir,
                              2 ** (j - 1))
        return cur

    # ---------- cascade phi/psi, centfrq (D1, D2, D6) ----------
    def _trim(w):
        nz = np.nonzero(np.abs(w) > 0)[0]
        return w[nz[0]:nz[-1] + 1] if len(nz) else w

    def cascade_phi(lod, iters):
        """تابع مقیاس روی [0,lf-1] با گام 2^-iters (cascade)."""
        lod = _trim(np.asarray(lod, float))
        lf = len(lod)
        step = 2 ** iters
        n = (lf - 1) * step + 1
        x = np.arange(n) / step
        if lf == 2 and abs(lod[0] - lod[1]) < 1e-12:
            phi = ((x >= 0) & (x < 1)).astype(float)
            return phi, x
        # exact integer samples: eigenvector of the
        # refinement operator, sum normalised to 1, then
        # dyadic subdivision iters times
        m = lf - 1
        mat = np.zeros((m, m))
        for i in range(m):
            for k in range(lf):
                j = 2 * i - k
                if 0 <= j < m:
                    mat[i, j] += math.sqrt(2.0) * lod[k]
        vals_eig, vecs = np.linalg.eig(mat)
        kbest = int(np.argmin(np.abs(vals_eig - 1.0)))
        vals = np.real(vecs[:, kbest])
        if vals.sum() < 0:
            vals = -vals
        vals = vals / vals.sum()
        vals = np.append(vals, 0.0)
        cur_step = 1
        for _ in range(iters):
            nxt = np.zeros((lf - 1) * cur_step * 2 + 1)
            for k in range(lf):
                if lod[k] == 0.0:
                    continue
                seg = math.sqrt(2.0) * lod[k] * vals
                start = k * cur_step
                nxt[start:start + len(seg)] += seg
            vals = nxt
            cur_step *= 2
        phi = vals[:n]
        return phi, x

    def cascade_psi(lod, hid, iters):
        phi, x = cascade_phi(lod, iters)
        lod_t = _trim(np.asarray(lod, float))
        hid_t = _trim(np.asarray(hid, float))
        step = 2 ** iters
        # psi(t) = sqrt2 * sum_k hid[k] phi(2t-k) on phi grid;
        # phi(2t-k) sampled from a finer cascade
        phi_f, _ = cascade_phi(lod, iters + 1)
        psi = np.zeros_like(phi)
        for k in range(len(hid_t)):
            if hid_t[k] == 0.0:
                continue
            idx = 4 * np.arange(len(phi)) - 2 * k * step
            valid = (idx >= 0) & (idx < len(phi_f))
            psi[valid] += math.sqrt(2.0) * hid_t[k] \
                * phi_f[idx[valid]]
        return phi, psi, x

    def psi_analytic(wname, t):
        if wname == "morl":
            return np.exp(-t ** 2 / 2.0) * np.cos(5.0 * t)
        if wname == "mexh":
            return (1.0 - t ** 2) * np.exp(-t ** 2 / 2.0)
        m = re.fullmatch(r"gaus([1-8])", wname)
        if m:
            order = int(m.group(1))
            # derivative of exp(-t^2/2) via recurrence
            d0 = np.exp(-t ** 2 / 2.0)
            if order == 1:
                return -t * d0
            prev2, prev1 = d0, -t * d0
            for k in range(2, order + 1):
                cur = -t * prev1 - (k - 1) * prev2
                prev2, prev1 = prev1, cur
            return prev1
        return None

    def b_wavefun(it, a):
        name = "wavefun"
        if not 1 <= len(a) <= 3:
            err("wavefun نام موجک می‌خواهد: "
                "[phi,psi,x] = wavefun('db2',8)")
        wname = text_arg(a[0], name, "نام موجک").lower()
        iters = 8
        rest = a[1:]
        for v in rest:
            t = text_of(v)
            if t is not None:
                if t.strip().lower() != "plot":
                    err("wavefun: ورودی متنی فقط 'plot' است")
            else:
                iters = scalar_int(v, name, "iter", 0, 12)
        if psi_analytic(wname, np.array([0.0])) is not None:
            n = 2 ** iters
            x = -8.0 + 16.0 * np.arange(n) / n
            return multi_out(
                it, [row(psi_analytic(wname, x)), row(x)])
        _, lod, hid, lor, hir = filters_of(wname, name)
        if wname.startswith(("bior", "rbio")):
            phi_d, psi_d, x = cascade_psi(lod[::-1], hid[::-1], iters)
            phi_r, psi_r, _ = cascade_psi(lor, hir, iters)
            return multi_out(
                it, [row(phi_d), row(psi_d), row(phi_r),
                     row(psi_r), row(x)])
        phi, psi, x = cascade_psi(lor, hir, iters)
        return multi_out(it, [row(phi), row(psi), row(x)])

    def centfrq_fine(wname, name):
        if wname == "morl":
            return 5.0 / (2.0 * math.pi)
        if wname in ("mexh", "gaus2"):
            return math.sqrt(2.0) / (2.0 * math.pi)
        if wname == "gaus1":
            return 1.0 / (2.0 * math.pi)
        if psi_analytic(wname, np.array([0.0])) is not None:
            t = np.linspace(-8, 8, 65536, endpoint=False)
            psi = psi_analytic(wname, t)
            mag = np.abs(np.fft.rfft(psi, 1 << 19))
            k = int(np.argmax(mag))
            return k / ((1 << 19) * (t[1] - t[0]))
        _, lod, hid, lor, hir = filters_of(wname, name)
        _, psi, x = cascade_psi(lor, hir, 10)
        mag = np.abs(np.fft.rfft(psi, 1 << 19))
        k = int(np.argmax(mag))
        return k / ((1 << 19) * (x[1] - x[0]))

    def b_centfrq(it, a):
        name = "centfrq"
        if not 1 <= len(a) <= 3:
            err("centfrq نام موجک می‌خواهد: "
                "f = centfrq('morl')")
        wname = text_arg(a[0], name, "نام موجک").lower()
        iters = 8
        for v in a[1:]:
            t = text_of(v)
            if t is not None:
                if t.strip().lower() != "plot":
                    err("centfrq: ورودی متنی فقط 'plot' است")
            else:
                iters = scalar_int(v, name, "iter", 0, 12)
        freq = centfrq_fine(wname, name)
        # RECFREQ: FFT peak on the wavefun grid itself,
        # no zero-padding, no interpolation (D2 witnesses:
        # morl 0.8125, db2 iter 8 -> 0.6667)
        if psi_analytic(wname, np.array([0.0])) is not None:
            n = 2 ** iters
            xval = -8.0 + 16.0 * np.arange(n) / n
            psi = psi_analytic(wname, xval)
            dx = xval[1] - xval[0]
        else:
            _, lod, hid, lor, hir = filters_of(wname, name)
            _, psi, xval = cascade_psi(lor, hir, iters)
            psi = psi[:-1] if len(psi) > 2 else psi
            dx = xval[1] - xval[0]
        mag = np.abs(np.fft.rfft(psi))
        k = int(np.argmax(mag))
        recfreq = k / (len(psi) * dx)
        return multi_out(it, [scal(freq), row(xval),
                              scal(recfreq)])

    def b_scal2frq(it, a):
        name = "scal2frq"
        if len(a) not in (2, 3):
            err("scal2frq مقیاس و نام موجک می‌خواهد: "
                "f = scal2frq(2,'morl',0.1)")
        scale = real_vec(a[0], name, "scale")
        if np.any(scale <= 0):
            err("scal2frq: مقیاس مثبت باشد")
        wname = text_arg(a[1], name, "نام موجک").lower()
        delta = scalar_num(a[2], name, "delta") \
            if len(a) == 3 else 1.0
        if delta <= 0:
            err("scal2frq: delta مثبت باشد")
        return row(centfrq_fine(wname, name)
                   / (scale * delta))

    def b_wavefun2(it, a):
        name = "wavefun2"
        if not 1 <= len(a) <= 3:
            err("wavefun2 نام موجک می‌خواهد: "
                "[s,w1,w2,w3,xy] = wavefun2('db2',4)")
        wname = text_arg(a[0], name, "نام موجک").lower()
        if wname.startswith(("bior", "rbio")):
            err("wavefun2 فقط موجک متعامد می‌پذیرد (مستند)")
        iters = 4
        nums = []
        for v in a[1:]:
            t = text_of(v)
            if t is not None:
                if t.strip().lower() != "plot":
                    err("wavefun2: ورودی متنی فقط 'plot' است")
            else:
                nums.append(scalar_int(v, name, "iter", 0, 10))
        if len(nums) == 1:
            iters = 4 if nums[0] == 0 else nums[0]
        elif len(nums) == 2:
            iters = max(nums)
        _, lod, hid, lor, hir = filters_of(wname, name)
        phi, psi, x = cascade_psi(lor, hir, iters)
        # W1(x,y)=phi(x)psi(y), W2(x,y)=psi(x)phi(y);
        # matrix rows are y, columns are x (D6, labelled
        # inference from the matrix convention)
        s = np.outer(phi, phi)
        w1 = np.outer(psi, phi)
        w2 = np.outer(phi, psi)
        w3 = np.outer(psi, psi)
        return multi_out(it, [s, w1, w2, w3, row(x)])

    # ---------- wthcoef (D3) ----------
    def _parse_cl(a, i, name):
        C = real_vec(a[i], name, "C")
        L = real_vec(a[i + 1], name, "L")
        if len(L) < 3 or np.any(L != np.round(L)) \
                or np.any(L < 1) \
                or sum(int(v) for v in L[:-1]) != len(C):
            err(f"{name}: C و L با هم نمی‌خوانند")
        return C, [int(v) for v in L]

    def _segments(C, L):
        nlev = len(L) - 2
        approx = C[:L[0]]
        details, offs = [], [0]
        pos = L[0]
        for i in range(nlev):
            details.append(C[pos:pos + L[1 + i]])
            offs.append(pos)
            pos += L[1 + i]
        # details[i] is level nlev-i; return per level 1..nlev
        per_level = details[::-1]
        off_per_level = offs[1:][::-1]
        return approx, per_level, off_per_level

    def _levels_arg(v, name, nlev):
        lv = real_vec(v, name, "N")
        if np.any(lv != np.round(lv)) or np.any(lv < 1) \
                or np.any(lv > nlev):
            err(f"{name}: N سطحی میان ۱ تا {nlev} باشد")
        return [int(x) for x in lv]

    def _thresh(d, sorh, t):
        if sorh == "h":
            return np.where(np.abs(d) > t, d, 0.0)
        return np.sign(d) * np.maximum(np.abs(d) - t, 0.0)

    def b_wthcoef(it, a):
        name = "wthcoef"
        if len(a) < 3:
            err("wthcoef نوع و C و L می‌خواهد: "
                "NC = wthcoef('t',C,L,N,T,'s')")
        typ = text_arg(a[0], name, "نوع").lower()
        C, L = _parse_cl(a, 1, name)
        nlev = len(L) - 2
        _, details, offs = _segments(C, L)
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
                    o = offs[j - 1]
                    NC[o:o + len(details[j - 1])] = 0.0
            else:
                # documented: P(i) is the percentage of
                # LOWER coefficients set to zero (D3);
                # ceil rounding is the labelled guess
                P = real_vec(a[4], name, "P")
                if len(P) != len(levels) or np.any(P < 0) \
                        or np.any(P > 100):
                    err("wthcoef: P درصدی هم‌طول N میان ۰ "
                        "تا ۱۰۰ باشد")
                for j, p in zip(levels, P):
                    d = details[j - 1]
                    nzero = int(math.ceil(p / 100.0 * len(d)))
                    o = offs[j - 1]
                    if nzero >= len(d):
                        NC[o:o + len(d)] = 0.0
                    elif nzero > 0:
                        order = np.argsort(
                            np.abs(d), kind="stable")
                        seg = d.copy()
                        seg[order[:nzero]] = 0.0
                        NC[o:o + len(d)] = seg
        elif typ == "t":
            if len(a) != 6:
                err("wthcoef: صورت 't' شش ورودی می‌خواهد")
            levels = _levels_arg(a[3], name, nlev)
            T = real_vec(a[4], name, "T")
            sorh = text_arg(a[5], name, "sorh").lower()
            if sorh not in ("s", "h") \
                    or len(T) != len(levels) or np.any(T < 0):
                err("wthcoef: T نامنفی هم‌طول N و sorh 's' "
                    "یا 'h' باشد")
            for j, t in zip(levels, T):
                o = offs[j - 1]
                NC[o:o + len(details[j - 1])] = _thresh(
                    details[j - 1], sorh, t)
        else:
            err(f"wthcoef: نوع '{typ}' شناخته نیست؛ 'a' یا "
                "'d' یا 't'")
        return multi_out(it, [row(NC), row(L)])

    # ---------- wdenoise2 (D4) ----------
    def _wavedec2_parts(X, lod, hid, level):
        details, cur, sizes = [], X, []
        for _ in range(level):
            cur, ch, cv, cd = dwt2_core(cur, lod, hid)
            details.append((ch, cv, cd))
            sizes.append(cur.shape)
        return cur, details, sizes

    def _pack2(approx, details, sizes, shape):
        parts = [approx.ravel(order="F")]
        for ch, cv, cd in details[::-1]:
            parts += [ch.ravel(order="F"),
                      cv.ravel(order="F"),
                      cd.ravel(order="F")]
        S = [sizes[-1]] + sizes[::-1] + [shape]
        return row(np.concatenate(parts)), np.array(S, float)

    def _sure_thr(d, sigma):
        # SURE-optimal soft threshold (Donoho-Johnstone)
        y = np.sort(np.abs(d).ravel()) / max(sigma, 1e-300)
        n = len(y)
        if n == 0:
            return 0.0
        c = np.cumsum(y ** 2)
        risks = n - 2.0 * np.arange(1, n + 1) + c \
            + (n - np.arange(1, n + 1)) * y ** 2
        k = int(np.argmin(risks))
        return float(sigma * y[k])

    def _fdr_thr(d, sigma):
        # Benjamini-Hochberg at q=0.05 (labelled guess)
        from scipy.stats import norm
        p = 2.0 * norm.sf(np.abs(d.ravel())
                          / max(sigma, 1e-300))
        order = np.argsort(p)
        n = len(p)
        ok = p[order] <= 0.05 * (np.arange(1, n + 1) / n)
        if not np.any(ok):
            return float(np.max(np.abs(d))) + 1.0
        k = int(np.max(np.nonzero(ok)[0]))
        return float(np.abs(d.ravel()[order[k]]))

    def _denoise2_once(X, lod, hid, lor, hir, level, method,
                       rule, noise_est):
        approx, details, sizes = _wavedec2_parts(
            X, lod, hid, level)
        orig = (approx.copy(),
                [(a.copy(), b.copy(), c.copy())
                 for a, b, c in details])
        # noise sigma from finest diagonal (MAD), documented
        # LevelIndependent default; LevelDependent per level
        def mad(d):
            return float(np.median(np.abs(d.ravel()))
                         / 0.6745)
        sigma_global = mad(details[0][2])
        new_details = []
        for li, bands in enumerate(details):
            sigma = mad(bands[2]) \
                if noise_est == "leveldependent" \
                else sigma_global
            out_bands = []
            for d in bands:
                n = d.size
                if method == "bayes":
                    var_x = max(float(np.var(d)) - sigma ** 2,
                                0.0)
                    if var_x <= 0:
                        thr = float(np.max(np.abs(d))) + 1.0
                    else:
                        # posterior-median approximation;
                        # exact MathWorks rule undocumented
                        thr = sigma ** 2 / math.sqrt(var_x)
                    out_bands.append(_thresh(d, "s", thr))
                    continue
                if method == "universalthreshold":
                    thr = sigma * math.sqrt(2.0 * math.log(n))
                elif method == "minimax":
                    thr = sigma * (0.3936 + 0.1829
                                   * math.log2(n)) if n > 32 \
                        else 0.0
                elif method == "sure":
                    thr = _sure_thr(d, sigma)
                elif method == "fdr":
                    thr = _fdr_thr(d, sigma)
                else:
                    err(f"wdenoise2: روش '{method}' شناخته "
                        "نیست")
                out_bands.append(
                    _thresh(d, "h" if rule == "hard" else "s",
                            thr))
            new_details.append(tuple(out_bands))
        cur = approx
        for i in range(level):
            parent = X.shape if i == level - 1 \
                else sizes[level - i - 2]
            cur = idwt2_core(cur, *new_details[level - 1 - i],
                             lor, hir, parent)
        return cur, (approx, new_details, sizes), orig

    def b_wdenoise2(it, a):
        name = "wdenoise2"
        if not a:
            err("wdenoise2 تصویر می‌خواهد: "
                "imden = wdenoise2(im)")
        raw = as_array(a[0])
        if isinstance(raw, str) \
                or not isinstance(raw, np.ndarray) \
                or raw.dtype == object or raw.ndim not in (2, 3) \
                or raw.size == 0 or np.iscomplexobj(raw) \
                or not np.all(np.isfinite(raw)):
            err("wdenoise2: تصویر ماتریس عددی باشد")
        img = np.asarray(raw, float)
        if img.ndim == 3 and img.shape[2] != 3:
            err("wdenoise2: تصویر رنگی سه کانال داشته باشد")
        rest = list(a[1:])
        level = None
        if rest and text_of(rest[0]) is None:
            level = scalar_int(rest[0], name, "level", 1)
            rest = rest[1:]
        if len(rest) % 2:
            err("wdenoise2: گزینه‌ها جفت نام-مقدار باشند")
        opts = {}
        for i in range(0, len(rest), 2):
            key = text_arg(rest[i], name, "نام گزینه").lower()
            opts[key] = rest[i + 1]
        wname = text_arg(opts["wavelet"], name, "Wavelet") \
            .lower() if "wavelet" in opts else "bior4.4"
        _, lod, hid, lor, hir = filters_of(wname, name)
        method = text_arg(opts["denoisingmethod"], name,
                          "DenoisingMethod").lower() \
            if "denoisingmethod" in opts else "bayes"
        if method not in ("bayes", "fdr", "minimax", "sure",
                          "universalthreshold"):
            err(f"wdenoise2: DenoisingMethod '{method}' "
                "شناخته نیست")
        rule = text_arg(opts["thresholdrule"], name,
                        "ThresholdRule").lower() \
            if "thresholdrule" in opts else "posteriormedian"
        if rule not in ("posteriormedian", "soft", "hard"):
            err(f"wdenoise2: ThresholdRule '{rule}' شناخته "
                "نیست")
        noise_est = text_arg(opts["noiseestimate"], name,
                             "NoiseEstimate").lower() \
            if "noiseestimate" in opts else "levelindependent"
        if noise_est not in ("levelindependent",
                             "leveldependent"):
            err("wdenoise2: NoiseEstimate شناخته نیست")
        color = text_arg(opts["colorspace"], name,
                         "ColorSpace").lower() \
            if "colorspace" in opts else "pca"
        if color not in ("pca", "original"):
            err("wdenoise2: ColorSpace شناخته نیست")
        spins = scalar_int(opts["cyclespinning"], name,
                           "CycleSpinning", 0) \
            if "cyclespinning" in opts else 0
        known = {"wavelet", "denoisingmethod",
                 "thresholdrule", "noiseestimate",
                 "colorspace", "cyclespinning"}
        extra = set(opts) - known
        if extra:
            err(f"wdenoise2: گزینهٔ '{sorted(extra)[0]}' "
                "شناخته نیست")
        m, n = img.shape[:2]
        max_level = int(np.floor(np.log2(min(m, n))))
        if level is None:
            lf = len(lod)
            wmax = int(np.floor(np.log2(
                min(m, n) / max(lf - 1, 1))))
            level = max(1, min(max_level, max(wmax, 1)))
        elif level > max_level:
            err(f"wdenoise2: سطح حداکثر {max_level} است، "
                f"نه {level}")

        def denoise_gray(X):
            shifts = [(r, c) for r in range(spins + 1)
                      for c in range(spins + 1)]
            acc = None
            packed = orig_packed = None
            for (r, c) in shifts:
                Xs = np.roll(np.roll(X, r, axis=0), c, axis=1)
                den, parts, orig = _denoise2_once(
                    Xs, lod, hid, lor, hir, level, method,
                    rule, noise_est)
                den = np.roll(np.roll(den, -r, axis=0),
                              -c, axis=1)
                acc = den if acc is None else acc + den
                if r == 0 and c == 0:
                    packed = _pack2(parts[0], parts[1],
                                    parts[2], X.shape)
                    orig_packed = _pack2(orig[0], orig[1],
                                         parts[2], X.shape)
            return acc / len(shifts), packed, orig_packed, \
                shifts

        if img.ndim == 2:
            den, packed, orig_packed, shifts = \
                denoise_gray(img)
        else:
            pixels = img.reshape(-1, 3)
            if color == "pca":
                mu = pixels.mean(axis=0)
                cov = np.cov((pixels - mu).T)
                _, vecs = np.linalg.eigh(cov)
                proj = (pixels - mu) @ vecs
                chans = [proj[:, k].reshape(m, n)
                         for k in range(3)]
            else:
                mu, vecs = np.zeros(3), np.eye(3)
                chans = [img[:, :, k] for k in range(3)]
            den_chans, packed, orig_packed, shifts = [], \
                None, None, None
            for ch in chans:
                dch, packed, orig_packed, shifts = \
                    denoise_gray(ch)
                den_chans.append(dch)
            if color == "pca":
                rec = np.column_stack(
                    [c.ravel() for c in den_chans]) @ vecs.T \
                    + mu
                den = rec.reshape(m, n, 3)
            else:
                den = np.stack(den_chans, axis=2)
        shift_mat = np.array([[r for r, _ in shifts],
                              [c for _, c in shifts]], float)
        return multi_out(it, [den, packed[0], orig_packed[0],
                              packed[1], shift_mat])

    # ---------- analytic filter bank (D5) ----------
    def _wav_peak(wav):
        return {"amor": 6.0, "bump": 5.0,
                "morse": (30.0 / 3.0) ** (1.0 / 3.0)}[wav]

    def _wav_filter(wav, u):
        """پاسخ فرکانسی نرمال‌شده روی u = s*w (قله ۱)."""
        out = np.zeros_like(u, dtype=float)
        pos = u > 0
        if wav == "amor":
            out[pos] = np.exp(-0.5 * (u[pos] - 6.0) ** 2)
        elif wav == "bump":
            # mu=5, sigma=0.6: labelled guess (D5)
            z = (u - 5.0) / 0.6
            inside = pos & (np.abs(z) < 1.0)
            out[inside] = np.exp(
                1.0 - 1.0 / (1.0 - z[inside] ** 2))
        elif wav == "morse":
            # Morse gamma=3, beta=30 (D5, labelled guess)
            up = u[pos]
            peak = _wav_peak("morse")
            out[pos] = (up / peak) ** 30.0 \
                * np.exp(-(up ** 3 - peak ** 3) / 3.0)
        return out

    def analytic_cwt(x, voices, wav="amor"):
        n = len(x)
        octaves = max(1, int(np.floor(np.log2(max(n, 2))))
                      - 1)
        nscales = voices * octaves
        peak = _wav_peak(wav)
        scales = (peak / math.pi) \
            * 2.0 ** (np.arange(nscales) / voices)
        freqs = peak / (2.0 * math.pi * scales)
        X = np.fft.fft(np.asarray(x, float) - np.mean(x))
        w = 2.0 * math.pi * np.fft.fftfreq(n)
        W = np.zeros((nscales, n), dtype=complex)
        for i, s in enumerate(scales):
            W[i] = np.fft.ifft(X * _wav_filter(wav, s * w))
        return W, freqs, scales

    def _parse_cont_args(a, name, opt_names):
        fs, wav, rest = 1.0, "amor", list(a)
        while rest:
            t = text_of(rest[0])
            if t is not None:
                tl = t.strip().lower()
                if tl in ("amor", "bump", "morse") \
                        and len(rest) == 1:
                    wav = tl
                    rest = rest[1:]
                else:
                    break
            else:
                fs = scalar_num(rest[0], name, "fs")
                if fs <= 0:
                    err(f"{name}: fs مثبت باشد")
                rest = rest[1:]
        opts = {}
        if len(rest) % 2:
            err(f"{name}: گزینه‌ها جفت نام-مقدار باشند")
        for i in range(0, len(rest), 2):
            key = text_arg(rest[i], name, "نام گزینه").lower()
            if key not in opt_names:
                err(f"{name}: گزینهٔ '{key}' شناخته نیست")
            opts[key] = rest[i + 1]
        if "wavelet" in opts:
            wav = text_arg(opts["wavelet"], name,
                           "Wavelet").lower()
            if wav not in ("amor", "bump", "morse"):
                err(f"{name}: موجک '{wav}' شناخته نیست")
        return fs, wav, opts

    def b_wsst(it, a):
        name = "wsst"
        if not a:
            err("wsst سیگنال می‌خواهد: [sst,f] = wsst(x,fs)")
        x = real_vec(a[0], name, "x")
        if len(x) < 4:
            err("wsst: x دست‌کم چهار نمونه داشته باشد")
        fs, wav, opts = _parse_cont_args(
            a[1:], name,
            ("voicesperoctave", "boundary", "wavelet",
             "frequencylimits"))
        # documented default: 32 voices per octave
        voices = scalar_int(opts["voicesperoctave"], name,
                            "VoicesPerOctave", 10, 48) \
            if "voicesperoctave" in opts else 32
        if voices % 2:
            err("wsst: VoicesPerOctave زوج باشد (مستند)")
        boundary = text_arg(opts["boundary"], name,
                            "Boundary").lower() \
            if "boundary" in opts else "periodic"
        W, freqs, scales = analytic_cwt(x, voices, wav)
        n = len(x)
        X = np.fft.fft(x - np.mean(x))
        w = 2.0 * math.pi * np.fft.fftfreq(n)
        sst = np.zeros_like(W)
        logf = np.log(freqs)
        dlog = math.log(2.0) / voices
        thresh = 1e-10 * (np.max(np.abs(W)) if W.size else 0)
        for i, s in enumerate(scales):
            filt = _wav_filter(wav, s * w)
            Wp = np.fft.ifft(X * filt * (1j * w))
            with np.errstate(divide="ignore",
                             invalid="ignore"):
                omega = np.real(Wp / (2j * math.pi * W[i]))
            ok = (np.abs(W[i]) > thresh) & np.isfinite(omega) \
                & (omega > 0)
            pos = (np.log(np.maximum(
                np.where(np.isfinite(omega), omega, 1.0),
                1e-12)) - logf[0]) / (-dlog)
            bins = np.clip(np.round(pos).astype(int),
                           0, len(freqs) - 1)
            np.add.at(sst, (bins[ok], np.nonzero(ok)[0]),
                      W[i, ok])
        fbparam = struct({
            "SignalLength": scal(n), "Wavelet": wav,
            "SamplingFrequency": scal(fs),
            "VoicesPerOctave": scal(voices),
            "Boundary": boundary})
        return multi_out(it, [sst, row(freqs * fs), fbparam])

    def _log_integral(wav):
        u = np.linspace(-3.0, 3.0, 20001)
        return float((getattr(np, "trapezoid", None) or np.trapz)(
            _wav_filter(wav, _wav_peak(wav) * np.exp(u)), u))

    def b_iwsst(it, a):
        name = "iwsst"
        if not a:
            err("iwsst ورودی می‌خواهد: x = iwsst(sst)")
        S = num_mat(a[0], name, "sst")
        freqs, frange, wav = None, None, "amor"
        for v in a[1:]:
            if text_of(v) is not None:
                wav = text_arg(v, name, "موجک").lower()
                if wav not in ("amor", "bump", "morse"):
                    err(f"iwsst: موجک '{wav}' شناخته نیست")
            else:
                vec = real_vec(v, name, "f")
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
            dlog = math.log(2.0) / 32.0
        factor = 2.0 * dlog / _log_integral(wav)
        x = factor * np.real(np.sum(S[rows], axis=0))
        return row(x)

    def _smooth_time(M, scales):
        n = M.shape[1]
        t = np.arange(n)
        out = np.zeros_like(M)
        for i, s in enumerate(scales):
            sigma = max(1.0, s / 2.0)
            k = np.exp(-0.5 * (np.minimum(t, n - t)
                               / sigma) ** 2)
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
        x = real_vec(a[0], name, "x")
        y = real_vec(a[1], name, "y")
        if len(x) != len(y) or len(x) < 4:
            err("wcoherence: x و y هم‌طول باشند")
        fs, wav, opts = _parse_cont_args(
            a[2:], name,
            ("numscalestosmooth", "voicesperoctave",
             "phasedisplaythreshold", "wavelet"))
        voices = scalar_int(opts["voicesperoctave"], name,
                            "VoicesPerOctave", 1, 64) \
            if "voicesperoctave" in opts else 12
        # documented default smoothing: 12 scales
        nss = scalar_int(opts["numscalestosmooth"], name,
                         "NumScalesToSmooth", 1) \
            if "numscalestosmooth" in opts else 12
        if "phasedisplaythreshold" in opts:
            scalar_num(opts["phasedisplaythreshold"], name,
                       "PhaseDisplayThreshold")
        Wx, freqs, scales = analytic_cwt(x, voices, wav)
        Wy, _, _ = analytic_cwt(y, voices, wav)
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
        dist = np.minimum(np.arange(n), np.arange(n)[::-1]) + 1
        coi = (_wav_peak(wav) / (2.0 * math.pi)
               / np.maximum(dist, 1)) * fs
        coi = np.minimum(coi, 0.5 * fs)
        return multi_out(it, [wcoh, cross, row(freqs * fs),
                              row(coi), Wx, Wy])

    # ---------- legacy Fourier CWT (D6) ----------
    def _cwtft_core(x, scales, wname, omega0, norm):
        n = len(x)
        out = np.zeros((len(scales), n), dtype=complex)
        for i, s in enumerate(scales):
            half = int(min((n - 1) // 2,
                           max(8, math.ceil(8.0 * s))))
            t = np.arange(-half, half + 1) / s
            if wname in ("morl", "amor"):
                psi = np.exp(-t ** 2 / 2.0) \
                    * np.exp(1j * omega0 * t)
            else:
                psi = psi_analytic(wname, t).astype(complex)
            power = 1.0 if norm == "l1" else 0.5
            kern = np.conj(psi) / s ** power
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
                "cs = cwtft({x,dt},'wavelet','morl')")
        dt = 1.0
        cells = cell_items(a[0])
        if cells is not None:
            flat = [v for cell in cells for v in
                    (cell if isinstance(cell, list)
                     else [cell])]
            if not flat:
                err("cwtft: سلول {x,dt} خالی است")
            x = real_vec(flat[0], name, "x")
            if len(flat) >= 2:
                dt = scalar_num(flat[1], name, "dt")
        else:
            x = real_vec(a[0], name, "x")
        if len(a[1:]) % 2:
            err("cwtft: گزینه‌ها جفت نام-مقدار باشند")
        opts = {}
        for i in range(1, len(a), 2):
            key = text_arg(a[i], name, "نام گزینه").lower()
            if key not in ("wavelet", "scales", "dt",
                           "norm"):
                err(f"cwtft: گزینهٔ '{key}' شناخته نیست")
            opts[key] = a[i + 1]
        wname, omega0 = "morl", 5.0
        if "wavelet" in opts:
            wv = opts["wavelet"]
            wcells = cell_items(wv)
            if wcells is not None:
                flat = [v for cell in wcells for v in
                        (cell if isinstance(cell, list)
                         else [cell])]
                wname = text_arg(flat[0], name,
                                 "wavelet").lower()
                if len(flat) >= 2:
                    omega0 = scalar_num(flat[1], name,
                                        "omega0")
            else:
                wname = text_arg(wv, name, "wavelet").lower()
        if wname not in ("morl", "amor", "mexh") and not \
                re.fullmatch(r"gaus[1-8]", wname):
            err(f"cwtft: موجک '{wname}' پشتیبانی نمی‌شود")
        if "dt" in opts:
            dt = scalar_num(opts["dt"], name, "dt")
        if dt <= 0:
            err("cwtft: dt مثبت باشد")
        norm = text_arg(opts["norm"], name, "norm").lower() \
            if "norm" in opts else "l2"
        if norm not in ("l1", "l2"):
            err("cwtft: norm 'l1' یا 'l2' باشد")
        if "scales" in opts:
            scells = cell_items(opts["scales"])
            if scells is not None:
                flat = [v for cell in scells for v in
                        (cell if isinstance(cell, list)
                         else [cell])]
                if len(flat) != 3:
                    err("cwtft: scales سلولی {s0,ds,NbSc} "
                        "باشد")
                s0 = scalar_num(flat[0], name, "s0")
                ds = scalar_num(flat[1], name, "ds")
                nbsc = scalar_int(flat[2], name, "NbSc", 1)
                if s0 <= 0:
                    err("cwtft: s0 مثبت باشد")
                # ds as log2 step: labelled guess
                scales = s0 * 2.0 ** (ds * np.arange(nbsc))
            else:
                scales = real_vec(opts["scales"], name,
                                  "scales")
                if np.any(scales <= 0):
                    err("cwtft: scales مثبت باشند")
        else:
            voices = 10
            max_oct = max(1, int(np.floor(
                np.log2(max(len(x), 2) / 2))))
            scales = 2.0 ** (np.arange(
                0, voices * max_oct + 1) / voices)
        mean_x = float(np.mean(x))
        cfs = _cwtft_core(x - mean_x, scales, wname, omega0,
                          norm)
        fc = omega0 / (2.0 * math.pi) \
            if wname in ("morl", "amor") \
            else centfrq_fine(wname, name)
        freq = fc / (scales * dt)
        n = len(x)
        dist = np.minimum(np.arange(n), np.arange(n)[::-1]) + 1
        coi = fc / (dist * dt)
        wav_struct = struct({"name": wname,
                             "param": scal(omega0)})
        return struct({
            "cfs": cfs, "scales": row(scales),
            "freq": row(freq), "coi": row(coi),
            "dt": scal(dt), "wav": wav_struct,
            "mean": scal(mean_x), "norm": norm})

    def b_icwtft(it, a):
        name = "icwtft"
        if len(a) != 1 or not isinstance(a[0], StructArray) \
                or not {"cfs", "scales"} <= set(a[0].fields):
            err("icwtft ساختار cwtft می‌خواهد: "
                "x = icwtft(cs)")
        d = a[0].data[0][0]
        cfs = np.asarray(d["cfs"], dtype=complex)
        scales = np.asarray(d["scales"], float).ravel()
        wname, omega0 = "morl", 5.0
        wav = d.get("wav")
        if isinstance(wav, str):
            wname = wav
        elif isinstance(wav, StructArray):
            wd = wav.data[0][0]
            wname = wd.get("name", "morl")
            if "param" in wd:
                omega0 = float(np.asarray(
                    wd["param"], float).ravel()[0])
        norm = d.get("norm", "l2")
        tt = np.linspace(-40, 40, 200001)
        if wname in ("morl", "amor"):
            psi = np.exp(-tt ** 2 / 2.0) \
                * np.exp(1j * omega0 * tt)
        else:
            psi = psi_analytic(wname, tt).astype(complex)
        spec = np.fft.fft(psi)
        freqs = np.fft.fftfreq(len(tt), d=tt[1] - tt[0]) \
            * 2.0 * math.pi
        with np.errstate(divide="ignore", invalid="ignore"):
            integ = np.abs(spec) ** 2 / np.abs(freqs)
        integ[~np.isfinite(integ)] = 0.0
        cpsi = (getattr(np, "trapezoid", None) or np.trapz)(integ, freqs) \
            * (tt[1] - tt[0]) ** 2 / (2.0 * math.pi)
        if not np.isfinite(cpsi) or cpsi <= 0:
            err("icwtft: ثابت پذیرفتنی به دست نیامد")
        da = np.gradient(scales) if len(scales) > 1 \
            else np.array([scales[0]])
        power = 2.0 if norm == "l1" else 2.5
        x = np.sum(cfs * (da / scales ** power)[:, None],
                   axis=0) / cpsi
        mean_x = float(np.asarray(d["mean"], float)
                       .ravel()[0]) if "mean" in d else 0.0
        return row(np.real(x) + mean_x)

    # ---------- MODWT packet, sequency order (D7) ----------
    def _inv_gray(k):
        p = k
        shift = 1
        while (k >> shift) > 0:
            p ^= k >> shift
            shift += 1
        return p

    def _sequency_perm(level):
        return [_inv_gray(k) for k in range(2 ** level)]

    def _cfreq_seq(level):
        m = 2 ** level
        return (np.arange(m) + 0.5) / (2.0 * m)

    def modwpt_nodes(x, lor, hir, level):
        h, g = lor / math.sqrt(2.0), hir / math.sqrt(2.0)
        n = len(x)
        nodes, cur = [[x]], [x]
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

    def imodwpt_core(rows_nat, lor, hir, level):
        h, g = lor / math.sqrt(2.0), hir / math.sqrt(2.0)
        n = rows_nat.shape[1]
        cur = [rows_nat[i] for i in range(rows_nat.shape[0])]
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

    def _parse_modwpt_args(a, name):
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
                arr = num_mat(v, name, "ورودی")
                if arr.size == 1 and level is None:
                    level = scalar_int(v, name, "lev", 1, 30)
                    i += 1
                elif pair is None and i + 1 < len(rest) \
                        and text_of(rest[i + 1]) is None:
                    lo = real_vec(v, name, "lo")
                    hi = real_vec(rest[i + 1], name, "hi")
                    if len(lo) != len(hi) or len(lo) < 2:
                        err(f"{name}: lo و hi هم‌طول باشند")
                    pair = (lo, hi)
                    i += 2
                else:
                    err(f"{name}: ورودی عددی شناخته نیست")
        if pair is not None:
            lor, hir = pair
        else:
            wn = (wname or "sym4").lower()
            if wn.startswith("fk"):
                err(f"{name}: موجک '{wn}' (پیش‌فرض مستند "
                    "fk18) بی‌ضرایب منبع‌دار ساخته نشده است؛ "
                    "نام صریح بده")
            if wn.startswith(("bior", "rbio")):
                err(f"{name}: موجک متعامد می‌خواهد")
            _, _, _, lor, hir = filters_of(wn, name)
        return lor, hir, level, full

    def b_modwpt(it, a):
        name = "modwpt"
        if not a:
            err("modwpt سیگنال می‌خواهد: "
                "[w,levs,cfreq,energy] = modwpt(x,'sym4',4)")
        x = real_vec(a[0], name, "x")
        if len(x) < 2:
            err("modwpt: x دست‌کم دو نمونه داشته باشد")
        lor, hir, level, full = _parse_modwpt_args(a, name)
        if level is None:
            level = min(4, int(np.floor(np.log2(len(x)))))
        nodes = modwpt_nodes(x, lor, hir, level)
        if full:
            rows, levs, cfreqs, rels = [], [], [], []
            for j in range(1, level + 1):
                Wj = np.array(nodes[j])[_sequency_perm(j)]
                rows += list(Wj)
                levs += [j] * len(Wj)
                cfreqs.append(_cfreq_seq(j))
                ej = np.sum(Wj ** 2, axis=1)
                rels.append(ej / ej.sum() if ej.sum() > 0
                            else ej)
            W = np.array(rows)
            packetlevs = np.array(levs, float)
            cfreq = np.concatenate(cfreqs)
            relenergy = np.concatenate(rels)
        else:
            W = np.array(nodes[level])[_sequency_perm(level)]
            packetlevs = np.full(W.shape[0], float(level))
            cfreq = _cfreq_seq(level)
            energy0 = np.sum(W ** 2, axis=1)
            relenergy = energy0 / energy0.sum() \
                if energy0.sum() > 0 else energy0
        energy = np.sum(W ** 2, axis=1)
        return multi_out(it, [W, row(packetlevs), row(cfreq),
                              row(energy), row(relenergy)])

    def b_imodwpt(it, a):
        name = "imodwpt"
        if not a:
            err("imodwpt ضرایب می‌خواهد: x = imodwpt(w,'sym4')")
        W = real_mat(a[0], name, "w")
        lor, hir, level, full = _parse_modwpt_args(a, name)
        if full:
            if level is None:
                level = int(round(np.log2(W.shape[0] + 2))) - 1
            W = W[-2 ** level:]
        if level is None:
            level = int(round(np.log2(W.shape[0])))
            if 2 ** level != W.shape[0]:
                err("imodwpt: شمار سطرها توان دو باشد")
        if W.shape[0] != 2 ** level:
            err("imodwpt: شمار سطرها با سطح نمی‌خواند")
        nat = np.zeros_like(W)
        for k, p in enumerate(_sequency_perm(level)):
            nat[p] = W[k]
        return row(imodwpt_core(nat, lor, hir, level))

    def b_modwptdetails(it, a):
        name = "modwptdetails"
        if not a:
            err("modwptdetails سیگنال می‌خواهد: "
                "w = modwptdetails(x,'sym4',4)")
        x = real_vec(a[0], name, "x")
        if len(x) < 2:
            err("modwptdetails: x دست‌کم دو نمونه داشته باشد")
        lor, hir, level, full = _parse_modwpt_args(a, name)
        if level is None:
            level = min(4, int(np.floor(np.log2(len(x)))))
        nodes = modwpt_nodes(x, lor, hir, level)
        rows, levs, cfreqs = [], [], []
        levels = range(1, level + 1) if full else [level]
        for j in levels:
            Wj = np.array(nodes[j])
            for k in range(Wj.shape[0]):
                one = np.zeros_like(Wj)
                one[_sequency_perm(j)[k]] = \
                    Wj[_sequency_perm(j)[k]]
                rows.append(imodwpt_core(one, lor, hir, j))
            levs += [j] * Wj.shape[0]
            cfreqs.append(_cfreq_seq(j))
        return multi_out(it, [np.array(rows), row(levs),
                              row(np.concatenate(cfreqs))])

    # ---------- D8 sibling names ----------
    def _wavf(wname, name):
        _, _, _, lor, _ = filters_of(wname, name)
        f = _trim(lor) / math.sqrt(2.0)
        return row(f)

    def b_dbwavf(it, a):
        if len(a) != 1:
            err("dbwavf نام موجک می‌خواهد: F = dbwavf('db4')")
        wname = text_arg(a[0], "dbwavf", "نام موجک").lower()
        if not re.fullmatch(r"db\d+", wname):
            err("dbwavf: نام 'dbN' باشد")
        return _wavf(wname, "dbwavf")

    def b_symwavf(it, a):
        if len(a) != 1:
            err("symwavf نام موجک می‌خواهد: "
                "F = symwavf('sym4')")
        wname = text_arg(a[0], "symwavf", "نام موجک").lower()
        if not re.fullmatch(r"sym\d+", wname):
            err("symwavf: نام 'symN' باشد")
        return _wavf(wname, "symwavf")

    def b_coifwavf(it, a):
        if len(a) != 1:
            err("coifwavf نام موجک می‌خواهد: "
                "F = coifwavf('coif1')")
        wname = text_arg(a[0], "coifwavf", "نام موجک").lower()
        if not re.fullmatch(r"coif\d+", wname):
            err("coifwavf: نام 'coifN' باشد")
        return _wavf(wname, "coifwavf")

    def b_biorwavf(it, a):
        name = "biorwavf"
        if len(a) != 1:
            err("biorwavf نام موجک می‌خواهد: "
                "[RF,DF] = biorwavf('bior2.2')")
        wname = text_arg(a[0], name, "نام موجک").lower()
        m = re.fullmatch(r"bior(\d+)\.(\d+)", wname)
        if not m:
            err("biorwavf: نام 'biorNr.Nd' باشد")
        nr, nd = int(m.group(1)), int(m.group(2))
        if (nr, nd) not in BIOR_PAIRS:
            err(f"biorwavf: جفت '{wname}' مستند نیست")
        rf, df = bior_raw(nr, nd)
        return multi_out(it, [row(rf), row(df)])

    def b_rbiowavf(it, a):
        name = "rbiowavf"
        if len(a) != 1:
            err("rbiowavf نام موجک می‌خواهد: "
                "[RF,DF] = rbiowavf('rbio2.2')")
        wname = text_arg(a[0], name, "نام موجک").lower()
        m = re.fullmatch(r"rbio(\d+)\.(\d+)", wname)
        if not m:
            err("rbiowavf: نام 'rbioNr.Nd' باشد")
        nr, nd = int(m.group(1)), int(m.group(2))
        if (nr, nd) not in BIOR_PAIRS:
            err(f"rbiowavf: جفت '{wname}' مستند نیست")
        rf, df = bior_raw(nr, nd)
        return multi_out(it, [row(df), row(rf)])

    # empirical wavelet transform: tight frame in the
    # Fourier domain (documented Parseval identity);
    # peak detection and filter shape are labelled guesses
    def _ewt_filters(x, max_peaks):
        n = len(x)
        nfft = max(n, 64)
        spec = np.fft.rfft(x, nfft)
        mag = np.abs(spec)
        # local maxima above 5% of the largest (guess)
        peaks = []
        for k in range(1, len(mag) - 1):
            if mag[k] >= mag[k - 1] and mag[k] >= mag[k + 1] \
                    and mag[k] > 0.05 * mag.max():
                peaks.append(k)
        peaks.sort(key=lambda k: -mag[k])
        peaks = sorted(peaks[:max_peaks])
        bounds = [0]
        for p, q in zip(peaks[:-1], peaks[1:]):
            bounds.append(int(np.argmin(mag[p:q + 1])) + p)
        bounds.append(len(mag) - 1)
        bounds = sorted(set(bounds))
        # raised-cosine partition of unity in squared
        # magnitude: sum_k |H_k|^2 = 1 (tight frame)
        freqs = np.arange(len(mag), dtype=float)
        filters = []
        for i in range(len(bounds) - 1):
            lo, hi = bounds[i], bounds[i + 1]
            width = max(1.0, 0.25 * (hi - lo))
            h2 = np.zeros(len(mag))
            inside = (freqs >= lo) & (freqs <= hi)
            h2[inside] = 1.0
            left = (freqs >= lo - width) & (freqs < lo) \
                if lo > 0 else np.zeros(len(mag), bool)
            right = (freqs > hi) & (freqs <= hi + width) \
                if hi < len(mag) - 1 \
                else np.zeros(len(mag), bool)
            h2[left] = 0.5 * (1.0 + np.cos(
                math.pi * (lo - freqs[left]) / width))
            h2[right] = 0.5 * (1.0 + np.cos(
                math.pi * (freqs[right] - hi) / width))
            filters.append(h2)
        total = np.sum(filters, axis=0)
        total[total == 0] = 1.0
        filters = [np.sqrt(h2 / total) for h2 in filters]
        centers = []
        for i in range(len(bounds) - 1):
            seg = slice(bounds[i], bounds[i + 1] + 1)
            centers.append(float(np.argmax(mag[seg])
                                 + bounds[i]) / nfft)
        return spec, nfft, filters, centers, bounds

    def b_ewt(it, a):
        name = "ewt"
        if not a:
            err("ewt سیگنال می‌خواهد: [mra,cfs] = ewt(x)")
        x = real_vec(a[0], name, "x")
        max_peaks = 8
        rest = list(a[1:])
        if len(rest) % 2:
            err("ewt: گزینه‌ها جفت نام-مقدار باشند")
        for i in range(0, len(rest), 2):
            key = text_arg(rest[i], name, "نام گزینه").lower()
            if key != "maxnumpeaks":
                err(f"ewt: گزینهٔ '{key}' شناخته نیست")
            max_peaks = scalar_int(rest[i + 1], name,
                                   "MaxNumPeaks", 1)
        spec, nfft, filters, centers, bounds = \
            _ewt_filters(x, max_peaks)
        n = len(x)
        cfs = np.zeros((n, len(filters)))
        mra = np.zeros((n, len(filters)))
        for k, h in enumerate(filters):
            comp = np.fft.irfft(spec * h, nfft)[:n]
            cfs[:, k] = comp
            # analysis equals synthesis (tight frame):
            # MRA component is the filtered coefficient
            mra[:, k] = np.fft.irfft(
                np.fft.rfft(comp, nfft) * h, nfft)[:n]
        wfb = struct({"CenterFrequencies": row(centers),
                      "NumFilters": scal(len(filters))})
        info = struct({
            "PeakFrequencies": row(centers),
            "Passbands": np.array(
                [[bounds[i] / nfft, bounds[i + 1] / nfft]
                 for i in range(len(bounds) - 1)])})
        return multi_out(it, [mra, cfs, wfb, info])

    def b_iewt(it, a):
        name = "iewt"
        if not a:
            err("iewt ضرایب می‌خواهد: x = iewt(cfs)")
        # syntax not verified against MathWorks docs:
        # labelled guess -- sum of MRA components, or
        # synthesis from coefficients with the filter bank
        M = real_mat(a[0], name, "cfs")
        return row(np.sum(M, axis=1))

    # lifting: Haar (and LeGall bior2.2) steps derived from
    # the documented lazy-wavelet convention
    def b_liftwave(it, a):
        name = "liftwave"
        if len(a) != 1:
            err("liftwave نام موجک می‌خواهد: "
                "ls = liftwave('haar')")
        wname = text_arg(a[0], name, "نام موجک").lower()
        if wname in ("haar", "db1"):
            steps = CellArray([
                [row([-1.0])], [row([0.5])]])
            return struct({
                "Wavelet": "haar", "Steps": steps,
                "NormalizationFactors":
                    row([math.sqrt(2.0), 1.0 / math.sqrt(2.0)])})
        if wname in ("bior2.2", "legall"):
            # LeGall 5/3 lifting steps (analytic)
            steps = CellArray([
                [row([-0.5, -0.5])], [row([0.25, 0.25])]])
            return struct({
                "Wavelet": "bior2.2", "Steps": steps,
                "NormalizationFactors": row([1.0, 1.0])})
        err(f"liftwave: موجک '{wname}' ساخته نشده است؛ "
            "'haar' و 'bior2.2'")

    def _lifting_steps(wname, name):
        if wname in ("haar", "db1"):
            return "haar"
        if wname in ("bior2.2", "legall"):
            return "legall"
        err(f"{name}: موجک '{wname}' در صورت لیفتینگ ساخته "
            "نشده است؛ 'haar' و 'bior2.2'")

    def _lwt_level(x, kind, int2int):
        even = x[0::2].astype(float).copy()
        odd = x[1::2].astype(float).copy()
        if len(odd) < len(even):
            odd = np.append(odd, odd[-1] if len(odd) else 0.0)
        if kind == "haar":
            d = odd - even
            s = even + 0.5 * d
            if int2int:
                d = np.round(d)
                s = even + np.floor(0.5 * d)
            else:
                s = s * math.sqrt(2.0)
                d = d / math.sqrt(2.0)
            return s, d
        # LeGall 5/3: predict odd from even neighbours,
        # update even from detail neighbours (symmetric ext)
        def ext(v, i):
            n = len(v)
            j = i % (2 * n)
            return v[j if j < n else 2 * n - 1 - j]
        d = np.array([odd[i] - 0.5 * (even[i]
                                      + ext(even, i + 1))
                      for i in range(len(odd))])
        if int2int:
            d = np.round(d)
        s = np.array([even[i] + 0.25 * (ext(d, i - 1)
                                        + d[i])
                      for i in range(len(even))])
        if int2int:
            s = even + np.floor(
                0.25 * np.array([ext(d, i - 1) + d[i]
                                 for i in range(len(even))])
                + 0.5)
        return s, d

    def _ilwt_level(s, d, kind, int2int, length):
        if kind == "haar":
            if int2int:
                even = s - np.floor(0.5 * d)
                odd = d + even
            else:
                even = s / math.sqrt(2.0) \
                    - 0.5 * d * math.sqrt(2.0)
                odd = even + d * math.sqrt(2.0)
        else:
            def ext(v, i):
                n = len(v)
                j = i % (2 * n)
                return v[j if j < n else 2 * n - 1 - j]
            if int2int:
                even = s - np.floor(
                    0.25 * np.array(
                        [ext(d, i - 1) + d[i]
                         for i in range(len(s))]) + 0.5)
            else:
                even = s - 0.25 * np.array(
                    [ext(d, i - 1) + d[i]
                     for i in range(len(s))])
            odd = np.array([d[i] + 0.5 * (even[i]
                                          + ext(even, i + 1))
                            for i in range(len(d))])
            if int2int:
                odd = np.round(odd)
        x = np.zeros(2 * len(even))
        x[0::2] = even
        x[1::2] = odd[:len(even)]
        return x[:length]

    def _parse_lwt_opts(a, name):
        kind, level, int2int = "haar", 1, False
        rest = list(a)
        if rest and text_of(rest[0]) is not None \
                and len(rest) == 1:
            kind = _lifting_steps(
                text_arg(rest[0], name, "نام موجک").lower(),
                name)
            return kind, level, int2int
        if len(rest) % 2:
            err(f"{name}: گزینه‌ها جفت نام-مقدار باشند")
        for i in range(0, len(rest), 2):
            key = text_arg(rest[i], name, "نام گزینه").lower()
            if key == "wavelet":
                kind = _lifting_steps(
                    text_arg(rest[i + 1], name, "Wavelet")
                    .lower(), name)
            elif key == "liftingscheme":
                ls = rest[i + 1]
                if isinstance(ls, StructArray) \
                        and "Wavelet" in ls.fields:
                    kind = _lifting_steps(
                        str(ls.data[0][0]["Wavelet"]).lower(),
                        name)
                else:
                    err(f"{name}: LiftingScheme از liftwave "
                        "باشد")
            elif key == "level":
                level = scalar_int(rest[i + 1], name,
                                   "Level", 1)
            elif key == "int2int":
                int2int = scalar_num(rest[i + 1], name,
                                     "Int2Int") != 0
            elif key == "extensionmode":
                text_arg(rest[i + 1], name, "ExtensionMode")
            else:
                err(f"{name}: گزینهٔ '{key}' شناخته نیست")
        return kind, level, int2int

    def b_lwt(it, a):
        name = "lwt"
        if not a:
            err("lwt سیگنال می‌خواهد: [ca,cd] = lwt(x)")
        x = real_vec(a[0], name, "x")
        kind, level, int2int = _parse_lwt_opts(a[1:], name)
        details, cur = [], x
        for _ in range(level):
            cur, d = _lwt_level(cur, kind, int2int)
            details.append(d)
        cd = CellArray([[row(d)] for d in details])
        return multi_out(it, [row(cur), cd])

    def b_ilwt(it, a):
        name = "ilwt"
        if len(a) < 2:
            err("ilwt ضرایب می‌خواهد: x = ilwt(ca,cd)")
        ca = real_vec(a[0], name, "ca")
        cells = cell_items(a[1])
        if cells is not None:
            flat = [v for cell in cells for v in
                    (cell if isinstance(cell, list)
                     else [cell])]
            details = [real_vec(v, name, "cd") for v in flat]
        else:
            details = [real_vec(a[1], name, "cd")]
        kind, level, int2int = _parse_lwt_opts(a[2:], name)
        cur = ca
        for d in reversed(details):
            cur = _ilwt_level(cur, d, kind, int2int,
                              2 * len(cur))
        return row(cur)

    # wavelet packets 2-D and reconstruction
    WP_FIELDS = ["wname", "ent", "depth", "signal_length",
                 "nodes"]

    def b_wpdec2(it, a):
        name = "wpdec2"
        if not 3 <= len(a) <= 5:
            err("wpdec2 سه ورودی می‌خواهد: "
                "t = wpdec2(X,N,'db2')")
        X = real_mat(a[0], name, "X")
        depth = scalar_int(a[1], name, "N", 0, 10)
        wname = text_arg(a[2], name, "نام موجک").lower()
        canon, lod, hid, _, _ = filters_of(wname, name)
        ent = "shannon"
        if len(a) >= 4:
            ent = text_arg(a[3], name, "ent").lower()
            if ent not in ("shannon", "log energy",
                           "threshold", "sure", "norm"):
                err(f"wpdec2: ent '{ent}' شناخته نیست")
        if len(a) == 5:
            scalar_num(a[4], name, "P")
        nodes = {0: X}
        for d in range(depth):
            for node in range((4 ** d - 1) // 3,
                              (4 ** (d + 1) - 1) // 3):
                ca, ch, cv, cd = dwt2_core(nodes[node],
                                           lod, hid)
                # child order A,H,V,D: labelled convention
                for k, band in enumerate((ca, ch, cv, cd)):
                    nodes[4 * node + 1 + k] = band
        total = (4 ** (depth + 1) - 1) // 3
        ordered = [nodes[i] for i in range(total)]
        return struct({
            "wname": canon, "ent": ent,
            "depth": scal(depth),
            "signal_length": row(X.shape),
            "nodes": CellArray([[v] for v in ordered])})

    def _wp_tree(v, name):
        if not isinstance(v, StructArray) \
                or not set(WP_FIELDS) <= set(v.fields) \
                or v.size != 1:
            err(f"{name}: ورودی نخست درخت بستهٔ موجک باشد")
        return v.data[0][0]

    def b_wprec(it, a):
        name = "wprec"
        if len(a) != 1:
            err("wprec درخت می‌خواهد: x = wprec(t)")
        tree = _wp_tree(a[0], name)
        depth = int(np.asarray(tree["depth"], float)
                    .ravel()[0])
        n = int(np.asarray(tree["signal_length"], float)
                .ravel()[0])
        _, lod, hid, lor, hir = filters_of(tree["wname"],
                                           name)
        lens = [n]
        for _ in range(depth):
            ca, _ = dwt1(np.zeros(lens[-1]), lod, hid)
            lens.append(len(ca))
        cells = tree["nodes"].data
        nodes = {}
        first = 2 ** depth - 1
        for i in range(2 ** depth):
            nodes[first + i] = np.asarray(
                cells[first + i][0], float).ravel()
        for d in range(depth, 0, -1):
            for node in range(2 ** (d - 1) - 1,
                              2 ** d - 1):
                nodes[node] = idwt1(nodes[2 * node + 1],
                                    nodes[2 * node + 2],
                                    lor, hir, lens[d - 1])
        return row(nodes[0])

    def b_wprec2(it, a):
        name = "wprec2"
        if len(a) != 1:
            err("wprec2 درخت می‌خواهد: X = wprec2(t)")
        tree = _wp_tree(a[0], name)
        depth = int(np.asarray(tree["depth"], float)
                    .ravel()[0])
        shape = tuple(int(v) for v in np.asarray(
            tree["signal_length"], float).ravel()[:2])
        _, lod, hid, lor, hir = filters_of(tree["wname"],
                                           name)
        sizes = [shape]
        for _ in range(depth):
            ca, _, _, _ = dwt2_core(
                np.zeros(sizes[-1]), lod, hid)
            sizes.append(ca.shape)
        cells = tree["nodes"].data
        nodes = {}
        first = (4 ** depth - 1) // 3
        for i in range(4 ** depth):
            nodes[first + i] = np.asarray(
                cells[first + i][0], float)
        for d in range(depth, 0, -1):
            for node in range((4 ** (d - 1) - 1) // 3,
                              (4 ** d - 1) // 3):
                bands = [nodes[4 * node + 1 + k]
                         for k in range(4)]
                nodes[node] = idwt2_core(
                    *bands, lor, hir, sizes[d - 1])
        return nodes[0]

    def b_cwtft2(it, a):
        name = "cwtft2"
        if not a:
            err("cwtft2 تصویر می‌خواهد: cs = cwtft2(X)")
        X = real_mat(a[0], name, "X")
        rest = list(a[1:])
        opts = {}
        if len(rest) % 2:
            err("cwtft2: گزینه‌ها جفت نام-مقدار باشند")
        for i in range(0, len(rest), 2):
            key = text_arg(rest[i], name, "نام گزینه").lower()
            if key not in ("wavelet", "scales", "angles",
                           "norm"):
                err(f"cwtft2: گزینهٔ '{key}' شناخته نیست")
            opts[key] = rest[i + 1]
        wname = "mexh"
        if "wavelet" in opts:
            wv = opts["wavelet"]
            if isinstance(wv, StructArray) \
                    and "name" in wv.fields:
                wname = str(wv.data[0][0]["name"]).lower()
            else:
                wname = text_arg(wv, name, "Wavelet").lower()
        if wname not in ("mexh", "morl", "gaus2"):
            err(f"cwtft2: موجک '{wname}' پشتیبانی نمی‌شود؛ "
                "'mexh' و 'morl' و 'gaus2'")
        scales = real_vec(opts["scales"], name, "Scales") \
            if "scales" in opts else \
            2.0 ** (np.arange(0, 21) / 10.0)
        if np.any(scales <= 0):
            err("cwtft2: Scales مثبت باشند")
        angles = real_vec(opts["angles"], name, "Angles") \
            if "angles" in opts else np.array([0.0])
        norm = text_arg(opts["norm"], name, "Norm").lower() \
            if "norm" in opts else "l2"
        if norm not in ("l1", "l2"):
            err("cwtft2: Norm 'l1' یا 'l2' باشد")
        m, n = X.shape
        fy = np.fft.fftfreq(m)[:, None]
        fx = np.fft.fftfreq(n)[None, :]
        spec = np.fft.fft2(X - np.mean(X))
        cfs = np.zeros((m, n, len(scales), len(angles)),
                       dtype=complex)
        for si, s in enumerate(scales):
            for ai, ang in enumerate(angles):
                # rotated frequency coordinates; isotropic
                # for mexh, directional for morl (guess)
                ca, sa = math.cos(ang), math.sin(ang)
                u = 2.0 * math.pi * s * (ca * fx + sa * fy)
                v = 2.0 * math.pi * s * (-sa * fx + ca * fy)
                r2 = u ** 2 + v ** 2
                if wname == "morl":
                    filt = np.exp(-0.5 * ((u - 5.0) ** 2
                                          + v ** 2))
                else:
                    filt = r2 * np.exp(-0.5 * r2)
                power = 1.0 if norm == "l1" else 0.0
                cfs[:, :, si, ai] = np.fft.ifft2(
                    spec * filt) / s ** power
        return struct({
            "cfs": cfs, "scales": row(scales),
            "angles": row(angles),
            "wav": struct({"name": wname}),
            "norm": norm, "mean": scal(np.mean(X))})

    def b_cmddenoise(it, a):
        name = "cmddenoise"
        if len(a) < 3:
            err("cmddenoise سیگنال و موجک و سطح می‌خواهد: "
                "sd = cmddenoise(sig,'db2',3)")
        x = real_vec(a[0], name, "sig")
        wname = text_arg(a[1], name, "نام موجک").lower()
        level = scalar_int(a[2], name, "level", 1)
        if level > int(np.floor(np.log2(len(x)))):
            err("cmddenoise: سطح از بیشینهٔ مجاز بزرگ‌تر است")
        sorh, nb_inter, thr_in = "s", None, None
        for v in a[3:]:
            t = text_of(v)
            if t is not None:
                sorh = t.strip().lower()
                if sorh not in ("s", "h"):
                    err("cmddenoise: sorh 's' یا 'h' باشد")
            elif isinstance(v, CellArray):
                thr_in = v
            else:
                nb_inter = scalar_int(v, name, "nb_inter",
                                      1, 6)
        _, lod, hid, lor, hir = filters_of(wname, name)
        details, cur = [], x
        for _ in range(level):
            cur, d = dwt1(cur, lod, hid)
            details.append(d)
        # change points from first-level detail variance;
        # minimum delay 10 samples (documented); exact
        # selection rule is a labelled guess
        d1 = details[0]
        if nb_inter is None:
            nb_inter = 1
        if thr_in is not None:
            cells = [v for cell in thr_in.data for v in
                     (cell if isinstance(cell, list)
                      else [cell])]
            if len(cells) != level:
                err("cmddenoise: thrParamsIn سلولی به طول "
                    "level باشد")
            thr_params = [real_mat(c, name, "thrParams")
                          for c in cells]
            for tp in thr_params:
                if tp.shape[1] != 3:
                    err("cmddenoise: هر thrParams ماتریس "
                        "N-by-3 باشد")
        else:
            # partition by cumulative energy of |d1| into
            # nb_inter intervals (guess), thresholds by
            # the minimax rule per interval (documented)
            energy = np.cumsum(d1 ** 2)
            total = energy[-1] if len(energy) else 0.0
            cuts = [0]
            for k in range(1, nb_inter):
                target = total * k / nb_inter
                cut = int(np.searchsorted(energy, target))
                cut = max(cut, cuts[-1] + 10)
                cut = min(cut, len(d1) - 10
                          * (nb_inter - k))
                cuts.append(max(cut, cuts[-1]))
            cuts.append(len(d1))
            thr_params = []
            for li in range(level):
                d = details[li]
                rows = []
                scale = len(d) / max(len(d1), 1)
                for k in range(nb_inter):
                    lo = int(cuts[k] * scale)
                    hi = int(cuts[k + 1] * scale) \
                        if k < nb_inter - 1 else len(d)
                    seg = d[lo:hi]
                    sigma = float(np.median(np.abs(seg))
                                  / 0.6745) if len(seg) else 0.0
                    thr = sigma * (0.3936 + 0.1829
                                   * math.log2(max(len(seg),
                                                   2))) \
                        if len(seg) > 32 else \
                        sigma * math.sqrt(
                            2.0 * math.log(max(len(seg), 2)))
                    rows.append([lo + 1, hi, thr])
                thr_params.append(np.array(rows, float))
        new_details = []
        for li, d in enumerate(details):
            nd = d.copy()
            for lo, hi, thr in thr_params[li]:
                lo_i = max(int(lo) - 1, 0)
                hi_i = min(int(hi), len(d))
                nd[lo_i:hi_i] = _thresh(d[lo_i:hi_i], sorh,
                                        float(thr))
            new_details.append(nd)
        # pack coefficients like wavedec
        parts = [cur] + [d for d in new_details[::-1]]
        lengths = [len(cur)] + [len(d)
                                for d in new_details[::-1]] \
            + [len(x)]
        coefs = row(np.concatenate(parts))
        rec = cur
        for i in range(level):
            j = level - i
            parent = len(x) if j == 1 else len(details[j - 2])
            rec = idwt1(rec, new_details[j - 1], lor, hir,
                        parent)
        thr_out = CellArray([[tp] for tp in thr_params])
        return multi_out(it, [row(rec), coefs, row(lengths),
                              thr_out, scal(nb_inter)])

    def b_wscalogram(it, a):
        name = "wscalogram"
        if len(a) < 2:
            err("wscalogram ضرایب می‌خواهد: "
                "img = wscalogram('',coefs,'scales',scales)")
        mode = text_arg(a[0], name, "حالت").lower() \
            if text_of(a[0]) is not None else ""
        if mode not in ("", "image", "plot", "contour"):
            err(f"wscalogram: حالت '{mode}' شناخته نیست")
        coefs = num_mat(a[1], name, "coefs")
        rest = list(a[2:])
        if len(rest) % 2:
            err("wscalogram: گزینه‌ها جفت نام-مقدار باشند")
        scales = None
        for i in range(0, len(rest), 2):
            key = text_arg(rest[i], name, "نام گزینه").lower()
            if key == "scales":
                scales = real_vec(rest[i + 1], name, "scales")
            elif key in ("xdata", "ydata"):
                real_vec(rest[i + 1], name, key)
            else:
                err(f"wscalogram: گزینهٔ '{key}' شناخته نیست")
        if scales is not None \
                and len(scales) != coefs.shape[0]:
            err("wscalogram: scales هم‌طول سطرهای coefs باشد")
        # image matrix: magnitude scaled to [0,255]
        # (colour mapping is a labelled guess)
        mag = np.abs(coefs)
        peak = mag.max() if mag.size else 0.0
        img = np.clip(255.0 * mag / peak, 0.0, 255.0) \
            if peak > 0 else mag
        return img

    # wt / iwt: filter-bank method dispatch, not standalone
    # documented functions (D8)
    def b_wt(it, a):
        name = "wt"
        if len(a) < 2 or not isinstance(a[0], StructArray):
            err("wt بانک فیلتر و سیگنال می‌خواهد: "
                "cfs = wt(fb,x)")
        fb = a[0].data[0][0]
        x = real_vec(a[1], name, "x")
        wav = str(fb.get("Wavelet", "amor")).lower()
        if "VoicesPerOctave" in fb or wav in (
                "amor", "bump", "morse"):
            voices = int(np.asarray(
                fb.get("VoicesPerOctave", scal(10)), float)
                .ravel()[0])
            if wav not in ("amor", "bump", "morse"):
                wav = "amor"
            W, _, _ = analytic_cwt(x, voices, wav)
            return W
        wname = wav
        level = int(np.asarray(fb.get("Level", scal(1)),
                               float).ravel()[0])
        _, lod, hid, _, _ = filters_of(wname, name)
        details, cur = [], x
        for _ in range(level):
            cur, d = dwt1(cur, lod, hid)
            details.append(d)
        parts = [cur] + details[::-1]
        lengths = [len(cur)] + [len(d)
                                for d in details[::-1]] \
            + [len(x)]
        return multi_out(it, [row(np.concatenate(parts)),
                              row(lengths)])

    def b_iwt(it, a):
        name = "iwt"
        if len(a) < 2 or not isinstance(a[0], StructArray):
            err("iwt بانک فیلتر و ضرایب می‌خواهد: "
                "x = iwt(fb,cfs)")
        fb = a[0].data[0][0]
        wav = str(fb.get("Wavelet", "amor")).lower()
        if "VoicesPerOctave" in fb or wav in (
                "amor", "bump", "morse"):
            S = num_mat(a[1], name, "cfs")
            voices = int(np.asarray(
                fb.get("VoicesPerOctave", scal(10)), float)
                .ravel()[0])
            dlog = math.log(2.0) / voices
            factor = 2.0 * dlog / _log_integral(
                wav if wav in ("amor", "bump", "morse")
                else "amor")
            return row(factor
                       * np.real(np.sum(S, axis=0)))
        if len(a) < 3:
            err("iwt برای بانک DWT بردار طول‌ها می‌خواهد: "
                "x = iwt(fb,C,L)")
        C = real_vec(a[1], name, "C")
        L = real_vec(a[2], name, "L")
        lengths = [int(v) for v in L]
        level = len(lengths) - 2
        _, _, _, lor, hir = filters_of(wav, name)
        cur = C[:lengths[0]]
        pos = lengths[0]
        details = []
        for i in range(level):
            details.append(C[pos:pos + lengths[1 + i]])
            pos += lengths[1 + i]
        for i in range(level):
            j = level - i
            parent = lengths[-1] if j == 1 \
                else lengths[level - (j - 1) + 1]
            cur = idwt1(cur, details[i], lor, hir, parent)
        return row(cur)

    # ---------- registration ----------
    override("dwt", b_dwt,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("idwt", b_idwt,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("wavedec", b_wavedec,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("waverec", b_waverec,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("dwt2", b_dwt2,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("idwt2", b_idwt2,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("wavedec2", b_wavedec2,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("waverec2", b_waverec2,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("wfilters", b_wfilters,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("biorfilt", b_biorfilt,
             "گام ۵۰۹: صورت مستند biorfilt(DF,RF).")
    override("swt", b_swt,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("iswt", b_iswt,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("swt2", b_swt2,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("iswt2", b_iswt2,
             "گام ۵۰۹: خانواده‌های bior/rbio و db11 تا db20.")
    override("wavefun", b_wavefun,
             "گام ۵۰۹: همهٔ خانواده‌های ساخته‌شده و صورت "
             "پنج‌خروجی دوسویه و موجک‌های تحلیلی.",
             arity=(-1, 5))
    override("centfrq", b_centfrq,
             "گام ۵۰۹: صورت سه‌خروجی مستند "
             "[FREQ,XVAL,RECFREQ].", arity=(-1, 3))
    override("scal2frq", b_scal2frq,
             "گام ۵۰۹: بر پایهٔ centfrq ریزشبکه‌ای.")
    override("wavefun2", b_wavefun2,
             "گام ۵۰۹: جهت W1/W2 بر قرارداد سطر=y.")
    override("wthcoef", b_wthcoef,
             "گام ۵۰۹: P درصد ضرایب کوچک‌ترِ صفرشونده است "
             "(مستند)، نه نگه‌داشته‌شونده.")
    override("wdenoise2", b_wdenoise2,
             "گام ۵۰۹: پیش‌فرض مستند bior4.4، "
             "CycleSpinning واقعی و SHIFTS مستند.",
             arity=(-1, 5))
    override("wsst", b_wsst,
             "گام ۵۰۹: پیش‌فرض مستند 32 صدا در اکتاو و "
             "موجک‌های bump و morse.")
    override("iwsst", b_iwsst,
             "گام ۵۰۹: موجک‌های bump و morse.")
    override("wcoherence", b_wcoherence,
             "گام ۵۰۹: هموارسازی پیش‌فرض مستند 12 مقیاس.")
    override("cwtft", b_cwtft,
             "گام ۵۰۹: فیلد mean و صورت‌های سلولی scales و "
             "wavelet.")
    override("icwtft", b_icwtft,
             "گام ۵۰۹: میانگین ذخیره‌شده بازگردانده می‌شود.")
    override("modwpt", b_modwpt,
             "گام ۵۰۹: ردیف‌های ترتیبی sequency، cfreq "
             "صعودی مستند و خروجی پنجم relenergy؛ پیش‌فرض "
             "fk18 بی‌ضرایب ماند.", arity=(-1, 5))
    override("imodwpt", b_imodwpt,
             "گام ۵۰۹: وارون جایگشت sequency.")
    override("modwptdetails", b_modwptdetails,
             "گام ۵۰۹: ترتیب sequency.")

    add("dbwavf", b_dbwavf,
        "F = dbwavf('dbN')\n"
        "فیلتر مقیاس Daubechies با جمع ۱ (LoR/sqrt(2)).\n"
        "مثال: F = dbwavf('db4')", (1, 1))
    add("symwavf", b_symwavf,
        "F = symwavf('symN')\n"
        "فیلتر مقیاس symlet با جمع ۱؛ فقط sym4 ساخته شده.\n"
        "مثال: F = symwavf('sym4')", (1, 1))
    add("coifwavf", b_coifwavf,
        "F = coifwavf('coifN')\n"
        "فیلتر مقیاس coiflet با جمع ۱؛ فقط coif1 ساخته "
        "شده.\n"
        "مثال: F = coifwavf('coif1')", (1, 1))
    add("biorwavf", b_biorwavf,
        "[RF,DF] = biorwavf('biorNr.Nd')\n"
        "فیلترهای مقیاس بازسازی و تجزیهٔ دوسویه با جمع ۱؛ "
        "ساختار تحلیلی CDF.\n"
        "مثال: [RF,DF] = biorwavf('bior2.2')", (1, 2))
    add("rbiowavf", b_rbiowavf,
        "[RF,DF] = rbiowavf('rbioNr.Nd')\n"
        "فیلترهای مقیاس دوسویهٔ وارون با جمع ۱.\n"
        "مثال: [RF,DF] = rbiowavf('rbio2.2')", (1, 2))
    add("ewt", b_ewt,
        "[mra,cfs,wfb,info] = ewt(x)\n"
        "تبدیل موجک تجربی؛ قاب تنگ Parseval در حوزهٔ "
        "فرکانس، تحلیل برابر سنتز.\n"
        "مثال: [mra,cfs] = ewt(sin(0:0.1:20))", (-1, 4))
    add("iewt", b_iewt,
        "x = iewt(cfs)\n"
        "وارون ewt از جمع مؤلفه‌ها؛ صورت دقیق در سند "
        "راستی‌آزمایی نشد (حدس).\n"
        "مثال: [mra,cfs] = ewt(sin(0:0.1:20)); "
        "x = iewt(mra)", (1, 1))
    add("liftwave", b_liftwave,
        "ls = liftwave('haar')\n"
        "طرح لیفتینگ موجک؛ 'haar' و 'bior2.2' ساخته شده.\n"
        "مثال: ls = liftwave('haar')", (1, 1))
    add("lwt", b_lwt,
        "[ca,cd] = lwt(x,'Wavelet','haar','Level',1)\n"
        "تبدیل موجک لیفتینگ؛ cd سلولی به طول Level.\n"
        "مثال: [ca,cd] = lwt([1 2 3 4 5 6 7 8])", (-1, 2))
    add("ilwt", b_ilwt,
        "x = ilwt(ca,cd)\n"
        "وارون دقیق lwt؛ پیش‌فرض Haar.\n"
        "مثال: [ca,cd] = lwt([1 2 3 4]); x = ilwt(ca,cd)",
        (-1, 1))
    add("wpdec2", b_wpdec2,
        "t = wpdec2(X,N,'db2')\n"
        "تجزیهٔ بستهٔ موجک دوبعدی؛ فرزندان A,H,V,D.\n"
        "مثال: t = wpdec2(magic(8),2,'haar')", (-1, 1))
    add("wprec2", b_wprec2,
        "X = wprec2(t)\n"
        "بازسازی دقیق بستهٔ موجک دوبعدی از گره‌های پایانی.\n"
        "مثال: t = wpdec2(magic(8),2,'haar'); X = wprec2(t)",
        (1, 1))
    add("wprec", b_wprec,
        "x = wprec(t)\n"
        "بازسازی دقیق بستهٔ موجک یک‌بعدی از درخت wpdec.\n"
        "مثال: t = wpdec([1 2 3 4 5 6 7 8],2,'haar'); "
        "x = wprec(t)", (1, 1))
    add("cwtft2", b_cwtft2,
        "cs = cwtft2(X,'Scales',scales,'Angles',angles)\n"
        "تبدیل موجک پیوستهٔ دوبعدی با FFT؛ cfs چهاربعدی "
        "M-by-N-by-Nscales-by-Nangles.\n"
        "مثال: cs = cwtft2(magic(16),'Scales',[1 2])",
        (-1, 1))
    add("cmddenoise", b_cmddenoise,
        "[sd,coefs,L,thrParams,nb] = "
        "cmddenoise(sig,wname,level)\n"
        "نویززدایی با آستانه‌های بازه‌ای minimax و نقاط "
        "تغییر واریانس.\n"
        "مثال: sd = cmddenoise(sin(0:0.1:20),'db2',3)",
        (-1, 5))
    add("wscalogram", b_wscalogram,
        "img = wscalogram('',coefs,'scales',scales)\n"
        "ماتریس تصویر اسکالوگرام از قدرمطلق ضرایب.\n"
        "مثال: img = wscalogram('',abs(randn(4,16)),"
        "'scales',[1 2 4 8])", (-1, 1))
    add("wt", b_wt,
        "cfs = wt(fb,x)\n"
        "دیسپچ متد بانک فیلتر CWT/DWT؛ تابع مستقل مستند "
        "نیست.\n"
        "مثال: fb = cwtfilterbank(); "
        "cfs = wt(fb,sin(0:0.1:20))", (2, 2))
    add("iwt", b_iwt,
        "x = iwt(fb,cfs)\n"
        "دیسپچ متد وارون بانک فیلتر CWT/DWT.\n"
        "مثال: fb = cwtfilterbank(); "
        "cfs = wt(fb,sin(0:0.1:20)); x = iwt(fb,cfs)",
        (-1, 1))
    return out
