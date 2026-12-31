"""گام ۵۸۱ — بستن کاتالوگ D1 تا D8 موجک (لاین ۱).

خانواده‌های فیلتر از تعریف ساخته می‌شوند، نه از جدول
ضریب: db از scipy.signal.daub، sym از تجزیهٔ طیفی با
گزینش کمینهٔ انحراف تأخیر گروهی وزن‌دار، coif1 تا
coif3 از حل دستگاه گشتاورها و تعامد، و bior/rbio از
ساختار تحلیلی Cohen-Daubechies-Feauveau. فیلترهای
Q-shift و سطح نخست درخت دوگانه طراحی‌شده‌اند و ضریب
دقیق Kingsbury و nearsym در پین می‌ماند. fk و dmey و
bl و sym بزرگ‌تر از ۱۰ و db بزرگ‌تر از ۲۰ و coif4 و
coif5 بی‌منبعِ راستی‌آزمایی‌پذیر ماندند و خطای نام‌دار
می‌دهند. ثبت با glob خودکار ext_compat*.py در mr.py
است و این ماژول پس از ext_fuzz578.py بار می‌شود.
"""

import itertools
import math
import re
from math import comb


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    multi_out = H["multi_out"]
    name_value = H["name_value"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    TableArray = H["TableArray"]
    cat = "سیگنال و FFT"
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _n in _ns:
            ORIG_CAT[_n] = _t

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def struct_of(pairs):
        if isinstance(pairs, dict):
            pairs = list(pairs.items())
        return StructArray([k for k, _ in pairs],
                           [[dict(pairs)]])

    def fields_of(v):
        if isinstance(v, StructArray) and v.shape == (1, 1):
            return v.data[0][0]
        return None

    def cell_of(items, shape=None):
        items = list(items)
        if shape is None:
            shape = (1, len(items))
        if len(shape) == 2:
            r, c = shape
            rows = [[items[j * r + i] for j in range(c)]
                    for i in range(r)]
            return CellArray(rows)
        r, c = shape[0], shape[1]
        page = [[items[j * r + i] for j in range(c)]
                for i in range(r)]
        return CellArray(page, nd_shape=tuple(shape),
                         nd_flat=list(items))

    def cell_items(v):
        if not isinstance(v, CellArray):
            return None
        if getattr(v, "_nd_flat", None) is not None:
            return list(v._nd_flat)
        r, c = v.shape
        return [v.data[i][j] for j in range(c)
                for i in range(r)]

    def arr(name, v, what="ورودی", complex_ok=False):
        if text_of(v) is not None or isinstance(
                v, (StructArray, CellArray, TableArray)):
            err(name, f"{what} آرایهٔ عددی باشد")
        a = as_array(v)
        if not isinstance(a, np.ndarray) or a.ndim < 2:
            err(name, f"{what} آرایهٔ عددی باشد")
        if np.iscomplexobj(a) and not complex_ok:
            if np.any(a.imag != 0):
                err(name, f"{what} حقیقی باشد")
            a = a.real
        return a.astype(complex if complex_ok else float)

    def scalar(name, v, what):
        a = arr(name, v, what)
        if a.size != 1:
            err(name, f"{what} اسکالر باشد")
        return float(a.ravel()[0])

    def vec(name, v, what, n=None):
        a = arr(name, v, what)
        if min(a.shape) != 1:
            err(name, f"{what} بردار باشد")
        a = a.ravel(order="F")
        if n is not None and a.size != n:
            err(name, f"{what} بردار {n}تایی باشد")
        return a

    def text_arg(name, v, what, allowed=None):
        t = v if isinstance(v, str) else text_of(v)
        if t is None or not str(t).strip():
            err(name, f"{what} رشتهٔ ناتهی باشد")
        t = str(t).strip()
        if allowed is not None:
            for x in allowed:
                if t.lower() == x.lower():
                    return x
            err(name, f"{what} یکی از "
                + " و ".join(allowed) + " باشد")
        return t

    def int_of(name, v, what, lo=None, hi=None):
        x = scalar(name, v, what)
        if x != int(x) or not math.isfinite(x):
            err(name, f"{what} عدد صحیح باشد")
        if lo is not None and x < lo:
            err(name, f"{what} دست‌کم {lo} باشد")
        if hi is not None and x > hi:
            err(name, f"{what} حداکثر {hi} باشد")
        return int(x)

    def need(name, a, lo, hi=None):
        if len(a) < lo or (hi is not None and len(a) > hi):
            err(name, "شمار ورودی‌ها نادرست است")

    def row(v):
        return np.asarray(v, dtype=float).reshape(1, -1)

    def col(v):
        a = np.asarray(v)
        if not np.iscomplexobj(a):
            a = a.astype(float)
        return a.reshape(-1, 1)

    def opts_of(name, a, keys):
        return name_value(name, list(a), keys) if a else {}

    # ---------- filter families (D1) ----------
    _fcache = {}
    BIOR_PAIRS = {(1, 1), (1, 3), (1, 5), (2, 2), (2, 4),
                  (2, 6), (2, 8), (3, 1), (3, 3), (3, 5),
                  (3, 7), (3, 9), (4, 4), (5, 5), (6, 8)}

    def orth_hid(lod):
        lf = len(lod)
        return np.array([-((-1.0) ** k) * lod[lf - 1 - k]
                         for k in range(lf)])

    def orth_quad(lod):
        hid = orth_hid(lod)
        return lod, hid, lod[::-1].copy(), hid[::-1].copy()

    def gd_dev(h, target=None):
        L = len(h)
        if target is None:
            target = (L - 1) / 2.0
        w = np.linspace(0, np.pi, 2001)
        k = np.arange(L)
        E = np.exp(-1j * np.outer(w, k))
        Hv = E @ h
        D = E @ (k * h)
        gd = np.real(D / np.where(np.abs(Hv) < 1e-10,
                                  1e-10 + 0j, Hv))
        return float((getattr(np, "trapezoid", None) or np.trapz)(
            np.abs(Hv) ** 2 * np.abs(gd - target), w))

    def sym_lod(N):
        key = ("sym", N)
        if key in _fcache:
            return _fcache[key]
        coeff = np.array([comb(N - 1 + k, k)
                          for k in range(N)], float)
        roots = np.roots(coeff[::-1])
        opts = []
        for y in roots:
            b = 2 - 4 * y
            d = np.sqrt(b * b - 4)
            opts.append([(b + d) / 2, (b - d) / 2])
        cands = []
        for ch in itertools.product([0, 1], repeat=N - 1):
            rs = np.array([opts[i][ch[i]]
                           for i in range(N - 1)])
            Q = np.array([1 + 0j])
            for r in rs:
                Q = np.convolve(Q, [1, -r])
            if np.max(np.abs(Q.imag)) > 1e-7:
                continue
            Q = Q.real
            Q = Q / Q.sum()
            base = np.array([comb(N, k)
                             for k in range(N + 1)],
                            float) / 2.0 ** N
            h = np.sqrt(2.0) * np.convolve(base, Q)
            if not any(np.max(np.abs(h - y)) < 1e-9
                       for y in cands):
                cands.append(h)
        vals = [gd_dev(h) for h in cands]
        best = min(vals)
        pair = [h for h, v in zip(cands, vals)
                if v < best + 1e-7]
        signs = {2: 1, 3: -1, 4: -1, 5: -1, 6: -1, 7: -1,
                 8: -1, 9: 1, 10: -1}
        chosen = pair[0]
        for h in pair:
            k = np.arange(len(h))
            dev = k @ h / h.sum() - (len(h) - 1) / 2.0
            if np.sign(dev) == signs[N]:
                chosen = h
        _fcache[key] = chosen
        return chosen

    def coif_lod(N):
        key = ("coif", N)
        if key in _fcache:
            return _fcache[key]
        from scipy.optimize import least_squares
        from mr import daub_coeffs as daub
        L = 6 * N
        k = np.arange(L, dtype=float)
        c = 3 if N == 1 else 2 * N
        rows, rhs = [], []
        for p in range(2 * N):
            v = ((-1.0) ** k) * (k - c) ** p
            rows.append(v / np.linalg.norm(v))
            rhs.append(0.0)
        for p in range(1, 2 * N):
            v = (k - c) ** p
            rows.append(v / np.linalg.norm(v))
            rhs.append(0.0)
        rows.append(np.ones(L) / np.sqrt(L))
        rhs.append(np.sqrt(2.0 / L))
        A = np.array(rows)
        b = np.array(rhs)
        _U, S, Vt = np.linalg.svd(A)
        rank = int(np.sum(S > 1e-10))
        B = Vt[rank:].T
        h0 = np.linalg.lstsq(A, b, rcond=None)[0]

        def resid(u):
            h = h0 + B @ u
            return np.array(
                [h[:L - lag] @ h[lag:] - (lag == 0)
                 for lag in range(0, L, 2)])

        def jac(u):
            h = h0 + B @ u
            J = []
            for lag in range(0, L, 2):
                r = np.zeros(L)
                if lag == 0:
                    r = 2 * h
                else:
                    r[:L - lag] += h[lag:]
                    r[lag:] += h[:L - lag]
                J.append(r @ B)
            return np.array(J)

        rng = np.random.default_rng(581 + N)
        inits = []
        for x in [np.exp(-(k - c) ** 2 / (2 * (N + 1) ** 2)),
                  daub(3 * N)[::-1], daub(3 * N)]:
            x = np.asarray(x, float)
            inits.append(B.T @ (x * np.sqrt(2.0) / x.sum()
                                - h0))
        for _s in range(60):
            center = c + rng.normal(0, 1.5)
            width = N * rng.uniform(0.6, 1.8)
            x = np.exp(-(k - center) ** 2
                       / (2 * width ** 2)) * (
                           1 + rng.normal(0, 0.8, L))
            x = x * np.sqrt(2.0) / x.sum()
            inits.append(B.T @ (x - h0))
        sols = []
        for u0 in inits:
            sol = least_squares(
                resid, u0, method="lm", jac=jac,
                xtol=1e-15, ftol=1e-15, gtol=1e-15,
                max_nfev=3000)
            h = h0 + B @ sol.x
            if np.max(np.abs(resid(sol.x))) < 1e-12 and \
                    not any(np.max(np.abs(h - y)) < 1e-7
                            for y in sols):
                sols.append(h)
        sols.sort(key=lambda h: (-h.max(),
                                 abs(np.argmax(h) - c)))
        chosen = sols[0]
        # غلام (گام ۱۳۹۵): دستگاه گشتاور با مرکز c=2N برای
        # N>=2 شاخهٔ برعکس را می‌دهد؛ Lo_D حاصل دقیقاً rec_lo
        # منتشرشده بود (coif2/coif3، اختلاف با dec_lo اوراکل
        # PyWavelets ‏0.87/0.78 و با مثال مستند coifwavf
        # نمی‌خواند). جهت مستند مرکز جرم 4N-1 دارد (coif1 و
        # coif5 همان‌اند)، پس خروجی N>=2 برعکس می‌شود تا همهٔ
        # مصرف‌کننده‌های filters_of یک جهت ببینند.
        if N >= 2:
            chosen = chosen[::-1].copy()
        _fcache[key] = chosen
        return chosen

    def laurent_mul(a, b):
        out = {}
        for ea, ca in a.items():
            for eb, cb in b.items():
                out[ea + eb] = out.get(ea + eb, 0.0) + ca * cb
        return out

    def bior_raw(nr, nd):
        rf = np.array([comb(nr, k) for k in range(nr + 1)],
                      float) / 2.0 ** nr
        m = (nr + nd) // 2 - 1
        y = {0: 0.5, 1: -0.25, -1: -0.25}
        q = {0: 1.0}
        term = {0: 1.0}
        for k in range(1, m + 1):
            term = laurent_mul(term, y)
            for e, c in term.items():
                q[e] = q.get(e, 0.0) + comb(m + k, k) * c
        base = {k: comb(nd, k) / 2.0 ** nd
                for k in range(nd + 1)}
        dfd = laurent_mul(base, q)
        exps = sorted(dfd)
        return rf, np.array([dfd[e] for e in exps])

    def pad_center(w, length):
        left = (length - len(w)) // 2
        return np.concatenate(
            [np.zeros(left), w,
             np.zeros(length - len(w) - left)])

    def qmf(w):
        return np.array([((-1.0) ** k) * w[len(w) - 1 - k]
                         for k in range(len(w))])

    def filters_of(name, wname):
        key = str(wname).strip().lower()
        if key in _fcache:
            return _fcache[key]
        got = None
        m = re.fullmatch(r"(bior|rbio)(\d+)\.(\d+)", key)
        if m:
            nr, nd = int(m.group(2)), int(m.group(3))
            if (nr, nd) not in BIOR_PAIRS:
                err(name, f"جفت مرتبهٔ '{key}' در فهرست "
                    "مستند bior نیست")
            rf, df = bior_raw(nr, nd)
            if m.group(1) == "rbio":
                rf, df = df, rf
            length = max(len(rf), len(df))
            length += length % 2
            lod = math.sqrt(2.0) * pad_center(df, length)
            lor = math.sqrt(2.0) * \
                pad_center(rf, length)[::-1].copy()
            hid = qmf(lor[::-1])
            hir = qmf(lod)[::-1].copy()
            got = (key, lod, hid, lor, hir)
        elif key in ("haar", "db1"):
            lod = np.array([1.0, 1.0]) / math.sqrt(2.0)
            got = (key,) + orth_quad(lod)
        elif re.fullmatch(r"db([2-9]|1[0-9]|20)", key):
            from mr import daub_coeffs as daub
            lod = np.asarray(daub(int(key[2:])), float) \
                [::-1].copy()
            got = (key,) + orth_quad(lod)
        elif re.fullmatch(r"sym([2-9]|10)", key):
            got = (key,) + orth_quad(sym_lod(int(key[3:])))
        elif re.fullmatch(r"coif[1-3]", key):
            got = (key,) + orth_quad(coif_lod(int(key[4:])))
        if got is None:
            err(name, f"موجک '{wname}' پشتیبانی نمی‌شود؛ "
                "haar و db1 تا db20 و sym2 تا sym10 و "
                "coif1 تا coif3 و bior/rbio مستند "
                "(fk و dmey و bl و مرتبه‌های بزرگ‌تر "
                "بی‌منبعِ راستی‌آزمایی‌پذیر ماندند)")
        _fcache[key] = got
        return got

    # ---------- 1-D core ----------
    def ext_idx(idx, n, mode):
        idx = np.asarray(idx)
        if mode in ("per", "ppd"):
            return np.mod(idx, n)
        if mode == "zpd":
            return idx
        p = 2 * n
        j = np.mod(idx, p)
        return np.where(j >= n, p - 1 - j, j)

    def dwt1(x, lod, hid, mode="sym"):
        x = np.asarray(x, dtype=float).ravel()
        n, lf = len(x), len(lod)
        if mode == "per" and n % 2 == 1:
            x = np.append(x, x[-1])
            n += 1
            mode = "ppd"
        m = (n + lf - 1) // 2 if mode not in ("per", "ppd") \
            else n // 2
        out = []
        for f in (lod, hid):
            c = np.zeros(m)
            for k in range(m):
                idx = 2 * k + 1 - np.arange(len(f))
                if mode == "zpd":
                    vals = np.where(
                        (idx >= 0) & (idx < n),
                        x[np.clip(idx, 0, n - 1)], 0.0)
                else:
                    vals = x[ext_idx(idx, n, mode)]
                c[k] = np.dot(f, vals)
            out.append(c)
        return out[0], out[1]

    def idwt1(ca, cd, lor, hir, n_out=None, mode="sym"):
        ca = np.asarray(ca, dtype=float).ravel()
        cd = np.asarray(cd, dtype=float).ravel()
        lf = len(lor)
        m = len(ca)
        up_a = np.zeros(2 * m)
        up_d = np.zeros(2 * m)
        up_a[0::2] = ca
        up_d[0::2] = cd
        if mode in ("per", "ppd"):
            y = np.zeros(2 * m)
            for f, u in ((lor, up_a), (hir, up_d)):
                for k in range(len(f)):
                    y = y + f[k] * np.roll(u, k)
            y = np.roll(y, -(lf - 2))
        else:
            y = np.convolve(up_a, lor) + \
                np.convolve(up_d, hir)
            y = y[lf - 2: lf - 2 + 2 * m] if lf >= 2 else y
        if n_out is not None:
            if len(y) >= n_out:
                y = y[:n_out]
            else:
                y = np.pad(y, (0, n_out - len(y)))
        return y

    def dwt_axis(a, axis, lod, hid, mode="sym"):
        a = np.moveaxis(np.asarray(a, dtype=float), axis, 0)
        shp = a.shape
        flat = a.reshape(shp[0], -1)
        cas, cds = [], []
        for j in range(flat.shape[1]):
            ca, cd = dwt1(flat[:, j], lod, hid, mode)
            cas.append(ca)
            cds.append(cd)
        m = len(cas[0]) if cas else 0
        ca = np.array(cas).T.reshape((m,) + shp[1:])
        cd = np.array(cds).T.reshape((m,) + shp[1:])
        return (np.moveaxis(ca, 0, axis),
                np.moveaxis(cd, 0, axis))

    def idwt_axis(ca, cd, axis, lor, hir, n_out, mode="sym"):
        ca = np.moveaxis(np.asarray(ca, dtype=float), axis, 0)
        cd = np.moveaxis(np.asarray(cd, dtype=float), axis, 0)
        shp = ca.shape
        fa = ca.reshape(shp[0], -1)
        fd = cd.reshape(shp[0], -1)
        cols = [idwt1(fa[:, j], fd[:, j], lor, hir, n_out,
                      mode) for j in range(fa.shape[1])]
        y = np.array(cols).T.reshape((n_out,) + shp[1:])
        return np.moveaxis(y, 0, axis)

    def parse_wname_mode(name, a, i, default="db1"):
        mode = "sym"
        wnames = [default] * 3
        filts = None
        if i < len(a):
            t = text_of(a[i]) if not isinstance(
                a[i], (CellArray, StructArray)) else None
            if t is not None and t.lower() not in ("mode",):
                wnames = [t] * 3
                i += 1
            elif isinstance(a[i], CellArray):
                items = cell_items(a[i])
                texts = [text_of(x) for x in items]
                if all(x is not None for x in texts) \
                        and len(items) == 3:
                    wnames = texts
                elif len(items) in (4, 12):
                    filts = [vec(name, x, "فیلتر")
                             for x in items]
                else:
                    err(name, "سلول موجک‌ها سه‌تایی یا "
                        "فیلترها چهارتایی باشد")
                i += 1
            elif isinstance(a[i], StructArray):
                f = fields_of(a[i])
                if f is None:
                    err(name, "ساختار موجک/فیلتر نادرست است")
                if "w1" in f:
                    wnames = [text_arg(name, f[k], k)
                              for k in ("w1", "w2", "w3")]
                elif "LoD" in f:
                    filts = []
                    for k in ("LoD", "HiD", "LoR", "HiR"):
                        v = f[k]
                        if isinstance(v, CellArray):
                            filts.append(
                                [vec(name, x, k)
                                 for x in cell_items(v)])
                        else:
                            filts.append(vec(name, v, k))
                    norm = []
                    for k in range(3):
                        quad = []
                        for part in filts:
                            quad.append(
                                part[k] if isinstance(
                                    part, list) else part)
                        norm.append(quad)
                    return norm, mode, i + 1
                else:
                    err(name, "ساختار w1/w2/w3 یا "
                        "LoD/HiD/LoR/HiR باشد")
                i += 1
        if i < len(a):
            o = opts_of(name, a[i:], ["mode"])
            if "mode" in o:
                mode = text_arg(
                    name, o["mode"], "mode",
                    ["zpd", "sp0", "sp1", "spd", "sym",
                     "symh", "symw", "asym", "asymh",
                     "asymw", "ppd", "per"])
                if mode == "symh":
                    mode = "sym"
                if mode not in ("sym", "per", "ppd", "zpd"):
                    err(name, f"mode '{mode}' پشتیبانی "
                        "نمی‌شود؛ sym یا per یا zpd")
        if filts is not None:
            if len(filts) == 4:
                quads = [[filts[0], filts[1], filts[2],
                          filts[3]]] * 3
            else:
                quads = [filts[k * 4:(k + 1) * 4]
                         for k in range(3)]
            return quads, mode, i
        quads = []
        for w in wnames:
            _, lod, hid, lor, hir = filters_of(name, w)
            quads.append([lod, hid, lor, hir])
        return quads, mode, i

    def filters_struct(quads):
        parts = []
        for idx, key in enumerate(
                ("LoD", "HiD", "LoR", "HiR")):
            parts.append((key, cell_of(
                [row(q[idx]) for q in quads], (1, 3))))
        return struct_of(parts)

    def quads_of_filters(name, fstruct):
        f = fields_of(fstruct)
        if f is None or "LoD" not in f:
            err(name, "filters ساختار LoD/HiD/LoR/HiR باشد")
        cols = []
        for k in ("LoD", "HiD", "LoR", "HiR"):
            v = f[k]
            if isinstance(v, CellArray):
                cols.append([vec(name, x, k)
                             for x in cell_items(v)])
            else:
                cols.append([vec(name, v, k)] * 3)
        return [[cols[p][d] for p in range(4)]
                for d in range(3)]

    # ---------- 3-D (D1, D8) ----------
    BANDS3 = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0),
              (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]

    def dwt3_core(x, quads, mode):
        cur = {(0, 0, 0): x}
        for axis in range(3):
            lod, hid = quads[axis][0], quads[axis][1]
            nxt = {}
            for band, a in cur.items():
                ca, cd = dwt_axis(a, axis, lod, hid, mode)
                b0 = list(band)
                b0[axis] = 0
                b1 = list(band)
                b1[axis] = 1
                nxt[tuple(b0)] = ca
                nxt[tuple(b1)] = cd
            cur = nxt
        return cur

    def idwt3_core(bands, quads, size_ini, mode):
        cur = dict(bands)
        sizes = list(size_ini)
        for axis in (2, 1, 0):
            lor, hir = quads[axis][2], quads[axis][3]
            nxt = {}
            done = set()
            for band, a in cur.items():
                key = list(band)
                key[axis] = 0
                key = tuple(key)
                if key in done:
                    continue
                done.add(key)
                b1 = list(key)
                b1[axis] = 1
                nxt[key] = idwt_axis(
                    cur[key], cur[tuple(b1)], axis, lor, hir,
                    sizes[axis], mode)
            cur = nxt
        return cur[(0, 0, 0)]

    def sizes3(size_ini, quads, mode, level):
        sizes = [tuple(size_ini)]
        cur = tuple(size_ini)
        for _ in range(level):
            nxt = []
            for axis in range(3):
                lf = len(quads[axis][0])
                n = cur[axis]
                if mode in ("per", "ppd"):
                    nxt.append((n + 1) // 2)
                else:
                    nxt.append((n + lf - 1) // 2)
            cur = tuple(nxt)
            sizes.append(cur)
        return sizes

    def b_dwt3(it, a):
        name = "dwt3"
        need(name, a, 2)
        x = arr(name, a[0], "x")
        if x.ndim != 3:
            err(name, "x آرایهٔ سه‌بعدی باشد")
        quads, mode, _ = parse_wname_mode(name, a, 1)
        bands = dwt3_core(x, quads, mode)
        flat = [None] * 8
        for band, v in bands.items():
            flat[band[0] + 2 * band[1] + 4 * band[2]] = v
        return struct_of([
            ("sizeINI", row(x.shape)),
            ("filters", filters_struct(quads)),
            ("mode", mode),
            ("dec", cell_of(flat, (2, 2, 2))),
        ])

    def b_idwt3(it, a):
        name = "idwt3"
        need(name, a, 1, 1)
        f = fields_of(a[0])
        if f is None or "dec" not in f or "sizeINI" not in f:
            err(name, "wt ساختار dwt3 باشد")
        items = cell_items(f["dec"])
        if items is None or len(items) != 8:
            err(name, "dec سلول 2x2x2 باشد")
        bands = {}
        for idx, v in enumerate(items):
            band = (idx % 2, (idx // 2) % 2, idx // 4)
            bands[band] = arr(name, v, "dec")
        quads = quads_of_filters(name, f["filters"])
        size_ini = [int(round(z)) for z in
                    vec(name, f["sizeINI"], "sizeINI", 3)]
        mode = text_arg(name, f.get("mode", "sym"), "mode")
        return idwt3_core(bands, quads, size_ini, mode)

    def b_wavedec3(it, a):
        name = "wavedec3"
        need(name, a, 3)
        x = arr(name, a[0], "x")
        if x.ndim != 3:
            err(name, "x آرایهٔ سه‌بعدی باشد")
        level = int_of(name, a[1], "level", 1, 20)
        quads, mode, _ = parse_wname_mode(name, a, 2)
        details = []
        cur = x
        for _lev in range(level):
            bands = dwt3_core(cur, quads, mode)
            details.append([bands[b] for b in BANDS3[1:]])
            cur = bands[(0, 0, 0)]
        dec = [cur]
        for lev in range(level, 0, -1):
            dec.extend(details[lev - 1])
        return struct_of([
            ("sizeINI", row(x.shape)),
            ("level", np.array([[float(level)]])),
            ("mode", mode),
            ("filters", filters_struct(quads)),
            ("dec", cell_of(dec, (len(dec), 1))),
        ])

    def b_waverec3(it, a):
        name = "waverec3"
        need(name, a, 1, 3)
        f = fields_of(a[0])
        if f is None or "dec" not in f or "level" not in f:
            err(name, "wdec ساختار wavedec3 باشد")
        level = int(round(scalar(name, f["level"], "level")))
        items = cell_items(f["dec"])
        if items is None or len(items) != 7 * level + 1:
            err(name, "dec شمار 7*level+1 داشته باشد")
        quads = quads_of_filters(name, f["filters"])
        mode = text_arg(name, f.get("mode", "sym"), "mode")
        size_ini = [int(round(z)) for z in
                    vec(name, f["sizeINI"], "sizeINI", 3)]
        sizes = sizes3(size_ini, quads, mode, level)
        typ = None
        nlev = level
        if len(a) >= 2:
            typ = text_arg(name, a[1], "type")
            if len(a) >= 3:
                nlev = int_of(name, a[2], "n", 0, level)
        if typ is not None and typ.lower() in ("a", "ca"):
            if nlev != 0:
                err(name, "برای 'a' سطح صفر باشد")
            typ = None
        cur = arr(name, items[0], "dec{1}")
        for lev in range(level, 0, -1):
            base = 1 + 7 * (level - lev)
            bands = {(0, 0, 0): cur}
            for j, b in enumerate(BANDS3[1:]):
                bands[b] = arr(name, items[base + j], "dec")
            target = list(sizes[lev - 1])
            if typ is not None and lev == nlev:
                t = typ.lower()
                if len(t) != 3 or any(
                        ch not in "adlh" for ch in t):
                    err(name, "type سه حرف از a/d/l/h باشد")
                want = tuple(1 if ch in "dh" else 0
                             for ch in t)
                for b in list(bands):
                    if b != want:
                        bands[b] = np.zeros_like(bands[b])
                cur = idwt3_core(bands, quads, target, mode)
                for lev2 in range(lev - 1, 0, -1):
                    bands2 = {(0, 0, 0): cur}
                    for b in BANDS3[1:]:
                        bands2[b] = np.zeros(cur.shape)
                    cur = idwt3_core(
                        bands2, quads,
                        list(sizes[lev2 - 1]), mode)
                return cur
            cur = idwt3_core(bands, quads, target, mode)
        return cur

    # ---------- MODWT statistics (D5) ----------
    def modwt_coeffs(x, lod, hid, level):
        n = len(x)
        g = hid / np.sqrt(2.0)
        h = lod / np.sqrt(2.0)
        v = x.astype(float).copy()
        rows = []
        for lev in range(1, level + 1):
            step = 2 ** (lev - 1)
            w = np.zeros(n)
            vv = np.zeros(n)
            for k in range(len(lod)):
                shift = k * step
                w += g[k] * np.roll(v, shift)
                vv += h[k] * np.roll(v, shift)
            rows.append(w)
            v = vv
        rows.append(v)
        return np.array(rows)

    def gamma_p(a_, x):
        if x <= 0:
            return 0.0
        if x < a_ + 1:
            term = 1.0 / a_
            s = term
            n = 1
            while n < 1000:
                term *= x / (a_ + n)
                s += term
                if abs(term) < abs(s) * 1e-15:
                    break
                n += 1
            return s * math.exp(-x + a_ * math.log(x)
                                - math.lgamma(a_))
        tiny = 1e-300
        b = x + 1 - a_
        c = 1.0 / tiny
        d = 1.0 / b
        h = d
        for i in range(1, 1000):
            an = -i * (i - a_)
            b += 2
            d = an * d + b
            if abs(d) < tiny:
                d = tiny
            c = b + an / c
            if abs(c) < tiny:
                c = tiny
            d = 1.0 / d
            delta = d * c
            h *= delta
            if abs(delta - 1) < 1e-15:
                break
        q = math.exp(-x + a_ * math.log(x)
                     - math.lgamma(a_)) * h
        return 1.0 - q

    def chi2_ppf(p, df):
        lo, hi = 1e-12, max(10.0, df * 4 + 40)
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if gamma_p(df / 2.0, mid / 2.0) < p:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    def norm_ppf(p):
        a_ = [-3.969683028665376e+01, 2.209460984245205e+02,
              -2.759285984469534e+02, 1.383577518672690e+02,
              -3.066479806614716e+01, 2.506628277459239e+00]
        b_ = [-5.447609879822406e+01, 1.615858368580409e+02,
              -1.556989798598866e+02, 6.680131188771972e+01,
              -1.328068155288572e+01]
        c_ = [-7.784894002430293e-03, -3.223964580411365e-01,
              -2.400758277161838e+00, -2.549732539343734e+00,
              4.374664141464968e+00, 2.938163982698783e+00]
        d_ = [7.784695709041462e-03, 3.224671290700398e-01,
              2.445134137142996e+00, 3.754408661907416e+00]
        plow, phigh = 0.02425, 1 - 0.02425
        if p < plow:
            q = math.sqrt(-2 * math.log(p))
            x = (((((c_[0] * q + c_[1]) * q + c_[2]) * q
                   + c_[3]) * q + c_[4]) * q + c_[5]) / \
                ((((d_[0] * q + d_[1]) * q + d_[2]) * q
                  + d_[3]) * q + 1)
        elif p <= phigh:
            q = p - 0.5
            r = q * q
            x = (((((a_[0] * r + a_[1]) * r + a_[2]) * r
                   + a_[3]) * r + a_[4]) * r + a_[5]) * q / \
                (((((b_[0] * r + b_[1]) * r + b_[2]) * r
                   + b_[3]) * r + b_[4]) * r + 1)
        else:
            q = math.sqrt(-2 * math.log(1 - p))
            x = -(((((c_[0] * q + c_[1]) * q + c_[2]) * q
                    + c_[3]) * q + c_[4]) * q + c_[5]) / \
                ((((d_[0] * q + d_[1]) * q + d_[2]) * q
                  + d_[3]) * q + 1)
        cdf = 0.5 * (1 + math.erf(x / math.sqrt(2)))
        pdf = math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
        return x - (cdf - p) / pdf

    def boundary_count(level, lf):
        return (2 ** level - 1) * (lf - 1)

    MODWT_KEYS = ["ConfidenceLevel", "Level", "Wavelet",
                  "EstimatorType", "ConfidenceMethod",
                  "conflevel", "Boundary"]

    def parse_modwt(name, a, i, nx, coeff_rows=None):
        """Returns (wname, level, conf, estimator, method,
        boundary, table_flag).  Positional: wname, level,
        conflevel in any documented order; 'table' flag."""
        wname, level, conf = "db1", None, 0.95
        estimator, method, boundary = "unbiased", \
            "chi-square", "periodic"
        table = False
        rest = []
        j = i
        while j < len(a):
            t = text_of(a[j]) if not isinstance(
                a[j], (CellArray, StructArray)) else None
            if t is not None and t.lower() == "table":
                table = True
                j += 1
                continue
            if t is not None and t.lower() in (
                    k.lower() for k in MODWT_KEYS):
                rest.extend(a[j:])
                break
            if t is not None:
                wname = t
                j += 1
                continue
            try:
                v = scalar(name, a[j], "level/conflevel")
            except EvalError:
                rest.extend(a[j:])
                break
            if v == int(v) and v >= 1:
                level = int(v)
            elif 0 < v < 1:
                conf = v
            else:
                err(name, "level صحیح یا conflevel میان "
                    "صفر و یک باشد")
            j += 1
        if rest:
            o = opts_of(name, rest, MODWT_KEYS)
            if "ConfidenceLevel" in o:
                conf = scalar(name, o["ConfidenceLevel"],
                              "ConfidenceLevel")
            if "conflevel" in o:
                conf = scalar(name, o["conflevel"],
                              "conflevel")
            if "Level" in o:
                level = int_of(name, o["Level"], "Level",
                               1, 30)
            if "Wavelet" in o:
                wname = text_arg(name, o["Wavelet"],
                                 "Wavelet")
            if "EstimatorType" in o:
                estimator = text_arg(
                    name, o["EstimatorType"], "EstimatorType",
                    ["biased", "unbiased"]).lower()
            if "ConfidenceMethod" in o:
                method = text_arg(
                    name, o["ConfidenceMethod"],
                    "ConfidenceMethod",
                    ["chi-square", "gaussian"]).lower()
            if "Boundary" in o:
                boundary = text_arg(
                    name, o["Boundary"], "Boundary",
                    ["periodic", "reflection"]).lower()
        if coeff_rows is not None:
            level = coeff_rows - 1
        if level is None:
            level = max(1, int(math.floor(math.log2(nx))))
        if not (0 < conf < 1):
            err(name, "ConfidenceLevel میان صفر و یک باشد")
        return (wname, level, conf, estimator, method,
                boundary, table)

    def modwt_input(name, v, wname, level, boundary):
        """Signal vector or coefficient matrix (rows =
        levels + scaling row, as modwt returns).  Returns
        (W, lf, from_coeffs)."""
        A = arr(name, v, "x")
        if min(A.shape) == 1:
            x = A.ravel(order="F")
            if len(x) < 4:
                err(name, "x دست‌کم چهار نمونه داشته باشد")
            _, lod, hid, _, _ = filters_of(name, wname)
            if boundary == "reflection":
                # symmetric extension, circular MODWT on
                # the doubled signal, first half kept
                xe = np.concatenate([x, x[::-1]])
                W = modwt_coeffs(xe, lod, hid, level)
                W = W[:, :len(x)]
            else:
                W = modwt_coeffs(x, lod, hid, level)
            return W, len(lod), False
        # coefficient matrix: level+1 rows
        _, lod, _hid, _, _ = filters_of(name, wname) \
            if wname else (None, np.zeros(2), None, None,
                           None)
        return A, len(lod), True

    def use_slice(rowc, lev, level, lf, estimator):
        n = len(rowc)
        if estimator == "biased":
            return rowc
        nb = boundary_count(min(lev, level), lf)
        return rowc[nb:] if nb < n else rowc

    def var_ci(est, m, lev, level, conf, method):
        alpha = 1 - conf
        eta = max(1.0, m / (2 ** min(lev, level)))
        if est <= 0:
            return 0.0, 0.0
        if method == "gaussian":
            z = norm_ppf(0.5 + conf / 2)
            half = z * est * math.sqrt(2.0 / eta)
            return max(0.0, est - half), est + half
        lo = eta * est / chi2_ppf(1 - alpha / 2, eta)
        hi = eta * est / chi2_ppf(alpha / 2, eta)
        return lo, hi

    def b_modwtvar(it, a):
        name = "modwtvar"
        need(name, a, 1)
        A0 = arr(name, a[0], "x")
        coeff_rows = A0.shape[0] if min(A0.shape) > 1 \
            else None
        nx = A0.shape[1] if coeff_rows else A0.size
        (wname, level, conf, estimator, method,
         boundary, table) = parse_modwt(
             name, a, 1, nx, coeff_rows)
        W, lf, _fc = modwt_input(name, a[0], wname, level,
                                 boundary)
        wvar = np.zeros(level + 1)
        ci = np.zeros((level + 1, 2))
        for lev in range(1, level + 2):
            use = use_slice(W[lev - 1], lev, level, lf,
                            estimator)
            est = float(np.mean(use ** 2))
            wvar[lev - 1] = est
            ci[lev - 1] = var_ci(est, len(use), lev, level,
                                 conf, method)
        if table:
            scales = np.array(
                [2.0 ** (lev - 1) for lev in
                 range(1, level + 1)] + [2.0 ** level])
            T = TableArray(
                ["Scale", "WaveletVariance",
                 "ConfidenceInterval"],
                [col(scales), col(wvar), ci])
            return multi_out(it, [T, ci])
        return multi_out(it, [col(wvar), ci])

    def b_modwtcorr(it, a):
        name = "modwtcorr"
        need(name, a, 2)
        A0 = arr(name, a[0], "x")
        coeff_rows = A0.shape[0] if min(A0.shape) > 1 \
            else None
        nx = A0.shape[1] if coeff_rows else A0.size
        (wname, level, conf, estimator, method,
         boundary, table) = parse_modwt(
             name, a, 2, nx, coeff_rows)
        Wx, lf, _ = modwt_input(name, a[0], wname, level,
                                boundary)
        Wy, _lf, _ = modwt_input(name, a[1], wname, level,
                                 boundary)
        if Wx.shape != Wy.shape:
            err(name, "x و y هم‌اندازه باشند")
        wcorr = np.zeros(level + 1)
        ci = np.zeros((level + 1, 2))
        zcrit = norm_ppf(0.5 + conf / 2)
        for lev in range(1, level + 2):
            ux = use_slice(Wx[lev - 1], lev, level, lf,
                           estimator)
            uy = use_slice(Wy[lev - 1], lev, level, lf,
                           estimator)
            denom = math.sqrt(float(np.mean(ux ** 2)
                                    * np.mean(uy ** 2)))
            r = float(np.mean(ux * uy) / denom) \
                if denom > 0 else 0.0
            r = max(-1.0, min(1.0, r))
            wcorr[lev - 1] = r
            eta = max(4.0, len(ux) / (2 ** min(lev, level)))
            if abs(r) >= 1:
                ci[lev - 1] = [r, r]
            else:
                z = math.atanh(r)
                se = 1.0 / math.sqrt(max(eta - 3, 1.0))
                ci[lev - 1] = [math.tanh(z - zcrit * se),
                               math.tanh(z + zcrit * se)]
        if table:
            scales = np.array(
                [2.0 ** (lev - 1) for lev in
                 range(1, level + 1)] + [2.0 ** level])
            T = TableArray(
                ["Scale", "WaveletCorrelation",
                 "ConfidenceInterval"],
                [col(scales), col(wcorr), ci])
            return multi_out(it, [T, ci])
        return multi_out(it, [col(wcorr), ci])

    def b_modwtxcorr(it, a):
        name = "modwtxcorr"
        need(name, a, 2)
        A0 = arr(name, a[0], "x")
        coeff_rows = A0.shape[0] if min(A0.shape) > 1 \
            else None
        nx = A0.shape[1] if coeff_rows else A0.size
        (wname, level, conf, estimator, method,
         boundary, table) = parse_modwt(
             name, a, 2, nx, coeff_rows)
        Wx, lf, _ = modwt_input(name, a[0], wname, level,
                                boundary)
        Wy, _lf, _ = modwt_input(name, a[1], wname, level,
                                 boundary)
        if Wx.shape != Wy.shape:
            err(name, "x و y هم‌اندازه باشند")
        n = Wx.shape[1]
        maxlag = n - 1
        lags = np.arange(-maxlag, maxlag + 1)
        cells = []
        for lev in range(1, level + 2):
            ux = Wx[lev - 1]
            uy = Wy[lev - 1]
            fx = np.fft.fft(ux)
            fy = np.fft.fft(uy)
            cc = np.fft.ifft(np.conj(fx) * fy).real / n
            seq = np.concatenate([cc[-maxlag:], cc[:n]]) \
                if maxlag else cc
            cells.append(col(seq[:2 * n - 1]))
        return multi_out(it, [cell_of(cells, (level + 1, 1)),
                              col(lags.astype(float))])

    # ---------- designed Q-shift / first-level (D2) ----------
    def qshift_lod(L):
        key = ("qshift", L)
        if key in _fcache:
            return _fcache[key]
        from scipy.optimize import least_squares
        from mr import daub_coeffs as daub
        k = np.arange(L, dtype=float)
        target = (L - 1) / 2.0 - 0.25
        M = L // 2 - 1

        def resid(h):
            r = [h[:L - lag] @ h[lag:] - (lag == 0)
                 for lag in range(0, L, 2)]
            r.append(h.sum() - np.sqrt(2.0))
            for p in range(M):
                v = ((-1.0) ** k) * (k - target) ** p
                r.append(v @ h / np.linalg.norm(v))
            r.append(k @ h / h.sum() - target)
            return np.array(r)

        sols = []
        s = sym_lod(L // 2)
        for x0 in [s, s[::-1], daub(L // 2)[::-1],
                   np.exp(-(k - target) ** 2
                          / (2 * (L / 4.0) ** 2))]:
            x0 = np.array(x0, float)
            x0 = x0 * np.sqrt(2.0) / x0.sum()
            sol = least_squares(
                resid, x0, method="lm", xtol=1e-15,
                ftol=1e-15, gtol=1e-15, max_nfev=5000)
            h = sol.x
            if np.max(np.abs(resid(h))) < 1e-11 and \
                    not any(np.max(np.abs(h - y)) < 1e-7
                            for y in sols):
                sols.append(h)
        sols.sort(key=lambda h: gd_dev(h, target))
        chosen = sols[0]
        _fcache[key] = chosen
        return chosen

    def design_bior(Ld, Lr, vm):
        """Symmetric biorthogonal pair (lod, lor), sums
        sqrt(2), PR convolution odd offsets zero."""
        key = ("qbior", Ld, Lr)
        if key in _fcache:
            return _fcache[key]
        from scipy.optimize import least_squares
        nd = (Ld + 1) // 2
        nr = (Lr + 1) // 2

        def expand(u, L):
            h = np.zeros(L)
            for i, v in enumerate(u):
                h[i] = v
                h[L - 1 - i] = v
            return h

        def unpack(u):
            return expand(u[:nd], Ld), expand(u[nd:], Lr)

        def resid(u):
            lod, lor = unpack(u)
            c = np.convolve(lod, lor[::-1])
            centre = (len(c) - 1) // 2
            r = []
            for off in range(-centre + 1, centre + 1, 2):
                r.append(c[centre + off] - (off == 0))
            r.append(lod.sum() - np.sqrt(2.0))
            r.append(lor.sum() - np.sqrt(2.0))
            for h, L in [(lod, Ld), (lor, Lr)]:
                k = np.arange(L, dtype=float)
                cen = (L - 1) / 2.0
                for p in range(vm):
                    v = ((-1.0) ** k) * (k - cen) ** p
                    r.append(v @ h / np.linalg.norm(v))
            return np.array(r)

        rng = np.random.default_rng(581 + Ld * 10 + Lr)
        inits = []
        kd = np.arange(Ld, dtype=float)
        kr = np.arange(Lr, dtype=float)
        for wd in [Ld / 4, Ld / 3, Ld / 2]:
            for wr in [Lr / 4, Lr / 3, Lr / 2]:
                lod = np.exp(-(kd - (Ld - 1) / 2) ** 2
                             / (2 * wd ** 2))
                lor = np.exp(-(kr - (Lr - 1) / 2) ** 2
                             / (2 * wr ** 2))
                lod = lod * np.sqrt(2.0) / lod.sum()
                lor = lor * np.sqrt(2.0) / lor.sum()
                inits.append(np.concatenate(
                    [lod[:nd], lor[:nr]]))
        for _s in range(40):
            lod = np.exp(
                -(kd - (Ld - 1) / 2) ** 2
                / (2 * (Ld / 4 * rng.uniform(0.6, 1.6)) ** 2)
            ) * (1 + rng.normal(0, 0.6, Ld))
            lod = (lod + lod[::-1]) / 2
            lor = np.exp(
                -(kr - (Lr - 1) / 2) ** 2
                / (2 * (Lr / 4 * rng.uniform(0.6, 1.6)) ** 2)
            ) * (1 + rng.normal(0, 0.6, Lr))
            lor = (lor + lor[::-1]) / 2
            if abs(lod.sum()) < 0.1 or abs(lor.sum()) < 0.1:
                continue
            lod = lod * np.sqrt(2.0) / lod.sum()
            lor = lor * np.sqrt(2.0) / lor.sum()
            inits.append(np.concatenate([lod[:nd], lor[:nr]]))
        sols = []
        for u0 in inits:
            sol = least_squares(
                resid, u0, method="lm", xtol=1e-15,
                ftol=1e-15, gtol=1e-15, max_nfev=5000)
            lod, lor = unpack(sol.x)
            if np.max(np.abs(resid(sol.x))) < 1e-11 and \
                    not any(
                        np.max(np.abs(lod - a1)) < 1e-7
                        and np.max(np.abs(lor - b1)) < 1e-7
                        for a1, b1 in sols):
                sols.append((lod, lor))

        def score(s):
            lod, lor = s
            Lp = max(Ld, Lr) + 1

            def pad(f):
                return np.concatenate(
                    [[0.0], f, np.zeros(Lp - len(f) - 1)])
            return float(np.sum((pad(lod) - pad(lor)) ** 2)
                         + 0.01 * (np.sum(np.diff(lod) ** 2)
                                   + np.sum(
                                       np.diff(lor) ** 2)))
        sols.sort(key=score)
        chosen = sols[0]
        _fcache[key] = chosen
        return chosen

    QB_NAMES = {"legall": (5, 3, 2), "nearsym5_7": (5, 7, 2),
                "antonini": (9, 7, 4),
                "nearsym13_19": (13, 19, 4)}

    def qbiorth_quad(name):
        """Unpadded (lod, hid, lor, hir); hid length
        len(lor), hir length len(lod)."""
        Ld, Lr, vm = QB_NAMES[name]
        lod, lor = design_bior(Ld, Lr, vm)
        hid = np.array([((-1.0) ** k) * lor[Lr - 1 - k]
                        for k in range(Lr)])
        hir = np.array([-((-1.0) ** k) * lod[Ld - 1 - k]
                        for k in range(Ld)])[::-1].copy()
        return lod, hid, lor, hir

    def pad_quad(lod, lor):
        """Padded equal-length quad for dwt1/idwt1."""
        Ld, Lr = len(lod), len(lor)
        Lp = max(Ld, Lr) + 1
        ar = 1
        ad = 1 + max(0, (Lr - Ld - 2) // 2)
        if ad + Ld > Lp:
            Lp += 2

        def pad(f, left):
            return np.concatenate(
                [np.zeros(left), f,
                 np.zeros(Lp - len(f) - left)])
        lodp, lorp = pad(lod, ad), pad(lor, ar)
        hidp = np.array([((-1.0) ** k) * lorp[k]
                         for k in range(Lp)])
        hirp = np.array([-((-1.0) ** k) * lodp[k]
                         for k in range(Lp)])
        return lodp, hidp, lorp, hirp

    def qshift_quad(L):
        return orth_quad(qshift_lod(L))

    def rev_quad(quad):
        return tuple(np.asarray(f)[::-1].copy()
                     for f in quad)

    def b_qorthwavf(it, a):
        name = "qorthwavf"
        need(name, a, 1, 1)
        t = text_of(a[0])
        if t is not None:
            m = re.fullmatch(r"qshift(\d+)", t.strip().lower())
            if not m:
                err(name, "نام 'qshiftN' باشد؛ N یکی از "
                    "6 و 10 و 14 و 16 و 18")
            L = int(m.group(1))
        else:
            L = int_of(name, a[0], "FilterLength")
        if L not in (6, 10, 14, 16, 18):
            err(name, "طول یکی از 6 و 10 و 14 و 16 و 18 باشد")
        lod, hid, lor, hir = qshift_quad(L)
        return multi_out(it, [row(lod), row(hid), row(lor),
                              row(hir)])

    def b_qbiorthfilt(it, a):
        name = "qbiorthfilt"
        need(name, a, 1, 1)
        t = text_arg(name, a[0], "name",
                     list(QB_NAMES)).lower()
        lod, hid, lor, hir = qbiorth_quad(t)
        return multi_out(it, [row(lod), row(hid), row(lor),
                              row(hir)])

    # ---------- dualtree (D2) ----------
    def parse_dual_opts(name, a, i, n, for_inverse=False,
                        level_hint=None):
        level = level_hint
        lof, flen = "nearsym5_7", 10
        o = {}
        rest = list(a[i:])
        if rest and text_of(rest[0]) is None and \
                not isinstance(rest[0],
                               (CellArray, StructArray)):
            try:
                level = int_of(name, rest[0], "level", 1, 30)
                rest = rest[1:]
            except EvalError:
                pass
        if rest:
            o = opts_of(name, rest,
                        ["Level", "LevelOneFilter",
                         "FilterLength", "DetailGain",
                         "LowpassGain", "OriginalDataSize"])
        if "Level" in o:
            level = int_of(name, o["Level"], "Level", 1, 30)
        if "FilterLength" in o:
            flen = int_of(name, o["FilterLength"],
                          "FilterLength")
            if flen not in (6, 10, 14, 16, 18):
                err(name, "FilterLength یکی از "
                    "6 و 10 و 14 و 16 و 18 باشد")
        if "LevelOneFilter" in o:
            lof = text_arg(name, o["LevelOneFilter"],
                           "LevelOneFilter",
                           list(QB_NAMES)).lower()
        if level is None:
            level = max(1, int(math.floor(math.log2(n))))
        if not for_inverse and n >= 2 and \
                level > int(math.floor(math.log2(n))):
            err(name, "level از floor(log2(n)) بزرگ‌تر است")
        return level, lof, flen, o

    def dual_quads(lof, flen):
        lod, _hid, lor, _hir = qbiorth_quad(lof)
        first = pad_quad(lod, lor)
        later = qshift_quad(flen)
        return first, later

    def b_dualtree(it, a):
        name = "dualtree"
        need(name, a, 1)
        x = vec(name, a[0], "x")
        if len(x) < 2 or len(x) % 2:
            err(name, "x طول زوج داشته باشد")
        level, lof, flen, _o = parse_dual_opts(
            name, a, 1, len(x))
        if len(x) % (2 ** level):
            err(name, "طول x بر 2^level بخش‌پذیر باشد")
        first, later = dual_quads(lof, flen)
        later_b = rev_quad(later)
        cur_a, cur_b = x.copy(), np.roll(x, 1)
        details, ascales = [], []
        for lev in range(1, level + 1):
            if lev == 1:
                qa = qb = first
            else:
                qa, qb = later, later_b
            cur_a, da = dwt1(cur_a, qa[0], qa[1], "per")
            cur_b, db = dwt1(cur_b, qb[0], qb[1], "per")
            details.append(col(da + 1j * db))
            ascales.append(col(cur_a))
        return multi_out(it, [col(cur_a),
                              cell_of(details, (level, 1)),
                              cell_of(ascales, (level, 1))])

    def b_idualtree(it, a):
        name = "idualtree"
        need(name, a, 2)
        afin = vec(name, a[0], "a")
        items = cell_items(a[1])
        if items is None or not items:
            err(name, "d سلول ضرایب باشد")
        level = len(items)
        _lvl, lof, flen, o = parse_dual_opts(
            name, a, 2, 2 ** (level + 1),
            for_inverse=True, level_hint=level)
        dgain = np.ones(level)
        lgain = 1.0
        if "DetailGain" in o:
            dgain = vec(name, o["DetailGain"], "DetailGain",
                        level)
        if "LowpassGain" in o:
            lgain = scalar(name, o["LowpassGain"],
                           "LowpassGain")
        first, later = dual_quads(lof, flen)
        cur = afin * lgain
        for lev in range(level, 0, -1):
            quad = first if lev == 1 else later
            c = arr(name, items[lev - 1], "d",
                    complex_ok=True).ravel(order="F")
            d = np.real(c) * dgain[lev - 1]
            cur = idwt1(cur, d, quad[2], quad[3],
                        2 * len(cur), "per")
        if "OriginalDataSize" in o:
            od = vec(name, o["OriginalDataSize"],
                     "OriginalDataSize")
            n_out = int(round(od[0]))
            cur = cur[:n_out] if len(cur) >= n_out else \
                np.pad(cur, (0, n_out - len(cur)))
        return col(cur)

    # ---------- dddtree / dtfilters / dddtreecfs (D3) ----------
    def quad_matrix(quad, synth=False):
        lod, hid, lor, hir = quad
        f0, f1 = (lor, hir) if synth else (lod, hid)
        L = max(len(f0), len(f1))
        M = np.zeros((L, 2))
        M[:len(f0), 0] = f0
        M[:len(f1), 1] = f1
        return M

    def dd_matrix(quad, synth=False):
        lod, hid, lor, hir = quad
        f0, f1 = (lor, hir) if synth else (lod, hid)
        f2 = f1[::-1]
        M = np.zeros((len(f0), 3))
        M[:, 0] = f0
        M[:, 1] = f1
        M[:, 2] = f2
        return M

    def fs_quad():
        return orth_quad(sym_lod(5))

    def dt_stage(name, fname, typ):
        """(first_spec, later_spec, FDf, Df, FRf, Rf).
        Spec = list of trees; tree = list of quads sharing
        lod/lor (1 quad, or 2 for double-density)."""
        key = fname.strip().lower()

        def one(quad):
            return [[quad]]

        def two(qa, qb):
            return [[qa], [qb]]

        def dd(quad):
            lod, hid, lor, hir = quad
            return [[quad, (lod, hid[::-1].copy(), lor,
                            hir[::-1].copy())]]

        def dd_two(qa, qb):
            return [dd(qa)[0], dd(qb)[0]]

        def mats(spec):
            # analysis/synthesis matrix or cell per spec
            if len(spec) == 1:
                tree = spec[0]
                if len(tree) == 1:
                    return (quad_matrix(tree[0]),
                            quad_matrix(tree[0], True))
                return (dd_matrix(tree[0]),
                        dd_matrix(tree[0], True))
            df_items, rf_items = [], []
            for tree in spec:
                if len(tree) == 1:
                    df_items.append(quad_matrix(tree[0]))
                    rf_items.append(
                        quad_matrix(tree[0], True))
                else:
                    df_items.append(dd_matrix(tree[0]))
                    rf_items.append(
                        dd_matrix(tree[0], True))
            return (cell_of(df_items, (1, 2)),
                    cell_of(rf_items, (1, 2)))

        first = later = None
        if key == "farras":
            first = later = one(fs_quad())
        elif key == "fsfarras":
            first = two(fs_quad(), rev_quad(fs_quad()))
            later = two(qshift_quad(10),
                        rev_quad(qshift_quad(10)))
        elif re.fullmatch(r"qshift(6|10|14|16|18)", key):
            L = int(key[6:])
            first = two(fs_quad(), rev_quad(fs_quad()))
            later = two(qshift_quad(L),
                        rev_quad(qshift_quad(L)))
            if L == 6:
                # documented dtfilters('qshift6') is 10x2
                pass
        elif re.fullmatch(r"dtf[1-5]", key):
            L = {1: 6, 2: 10, 3: 14, 4: 16, 5: 18}[
                int(key[3])]
            first = two(fs_quad(), rev_quad(fs_quad()))
            later = two(qshift_quad(L),
                        rev_quad(qshift_quad(L)))
        elif key == "filters1":
            first = later = dd(orth_quad(sym_lod(3)))
        elif key == "filters2":
            _c, lod, hid, lor, hir = filters_of(name, "db3")
            first = later = dd((lod, hid, lor, hir))
        elif key == "doubledualfilt":
            first = dd(fs_quad())
            later = dd(qshift_quad(10))
        elif key in ("dddtf1", "self1", "self2"):
            base = fs_quad() if key == "dddtf1" else \
                orth_quad(sym_lod(4)) if key == "self1" \
                else filters_of(name, "db4")[1:]
            first = dd_two(base, rev_quad(base))
            later = dd_two(qshift_quad(10),
                           rev_quad(qshift_quad(10)))
        else:
            # wavelet name
            _c, lod, hid, lor, hir = filters_of(name, fname)
            quad = (lod, hid, lor, hir)
            if typ == "cplxdt":
                first = two(quad, rev_quad(quad))
                later = two(qshift_quad(10),
                            rev_quad(qshift_quad(10)))
            elif typ == "cplxdddt":
                first = dd_two(quad, rev_quad(quad))
                later = dd_two(qshift_quad(10),
                               rev_quad(qshift_quad(10)))
            elif typ == "ddt":
                first = later = dd(quad)
            else:
                first = later = one(quad)
        FDf, FRf = mats(first)
        Df, Rf = mats(later)
        if key == "qshift6" or key == "dtf1":
            def pad10(v):
                if isinstance(v, CellArray):
                    items = []
                    for M in cell_items(v):
                        P = np.zeros((10, M.shape[1]))
                        P[2:2 + M.shape[0]] = M
                        items.append(P)
                    return cell_of(items, (1, 2))
                P = np.zeros((10, v.shape[1]))
                P[2:2 + v.shape[0]] = v
                return P
            Df, Rf = pad10(Df), pad10(Rf)
        return first, later, FDf, Df, FRf, Rf

    def spec_from_matrix(name, M, typ):
        """Parse an analysis (or synthesis) filter matrix /
        cell into a stage spec.  Columns: scaling,
        wavelet[, wavelet2]."""
        if isinstance(M, CellArray):
            items = cell_items(M)
            if len(items) != 2:
                err(name, "سلول فیلتر دو درخت داشته باشد")
            trees = []
            for it_ in items:
                sub = cell_items(it_)
                if sub is not None:
                    # dtf form: {first, later} handled by
                    # caller; here take first cell
                    it_ = sub[0]
                trees.append(
                    spec_from_matrix(name, it_, typ)[0])
            return trees
        A = arr(name, M, "filters")
        nz = np.nonzero(np.any(np.abs(A) > 0, axis=1))[0]
        if len(nz):
            A = A[nz[0]:nz[-1] + 1]
        if A.shape[1] not in (2, 3):
            err(name, "ماتریس فیلتر دو یا سه ستون داشته باشد")
        lod = A[:, 0].copy()
        hid = A[:, 1].copy()
        # synthesis partners by reversal (exact for the
        # orthogonal designs used here)
        lor = lod[::-1].copy()
        hir = hid[::-1].copy()
        quad = (lod, hid, lor, hir)
        if A.shape[1] == 3:
            hid2 = A[:, 2].copy()
            return [[quad, (lod, hid2, lor,
                            hid2[::-1].copy())]]
        return [[quad]]

    def spec_from_synth_matrix(name, M):
        if isinstance(M, CellArray):
            items = cell_items(M)
            trees = []
            for it_ in items:
                sub = cell_items(it_)
                if sub is not None:
                    it_ = sub[0]
                trees.append(
                    spec_from_synth_matrix(name, it_)[0])
            return trees
        A = arr(name, M, "filters")
        nz = np.nonzero(np.any(np.abs(A) > 0, axis=1))[0]
        if len(nz):
            A = A[nz[0]:nz[-1] + 1]
        lor = A[:, 0].copy()
        hir = A[:, 1].copy()
        lod = lor[::-1].copy()
        hid = hir[::-1].copy()
        quad = (lod, hid, lor, hir)
        if A.shape[1] == 3:
            hir2 = A[:, 2].copy()
            return [[quad, (lod, hir2[::-1].copy(), lor,
                            hir2)]]
        return [[quad]]

    def b_dtfilters(it, a):
        name = "dtfilters"
        need(name, a, 1, 1)
        fname = text_arg(name, a[0], "name")
        key = fname.strip().lower()
        if key in ("filters1", "filters2",
                   "doubledualfilt"):
            typ = "ddt"
        elif key in ("dddtf1", "self1", "self2"):
            typ = "cplxdddt"
        elif key == "farras":
            typ = "dwt"
        else:
            typ = "cplxdt"
        special = ("filters1", "filters2",
                   "doubledualfilt", "dddtf1", "self1",
                   "self2", "farras", "fsfarras")
        if key not in special and not re.fullmatch(
                r"(qshift\d+|dtf[1-5])", key):
            _c, lod, hid, lor, hir = filters_of(name, fname)
            quad = (lod, hid, lor, hir)
            return multi_out(it, [quad_matrix(quad),
                                  quad_matrix(quad, True)])
        _f, _l, FDf, Df, FRf, Rf = dt_stage(name, fname, typ)
        if key.startswith("dtf"):
            # documented: 1x2 cell of 1x2 cells
            df = cell_of([FDf, Df], (1, 2))
            rf = cell_of([FRf, Rf], (1, 2))
            return multi_out(it, [df, rf])
        if key in ("doubledualfilt", "dddtf1", "self1",
                   "self2"):
            df = cell_of([FDf, Df], (1, 2)) \
                if not isinstance(FDf, CellArray) else FDf
            rf = cell_of([FRf, Rf], (1, 2)) \
                if not isinstance(FRf, CellArray) else FRf
            if key == "doubledualfilt":
                return multi_out(it, [
                    cell_of([FDf, Df], (1, 2)),
                    cell_of([FRf, Rf], (1, 2))])
            return multi_out(it, [df, rf])
        if key in ("fsfarras",) or \
                re.fullmatch(r"qshift\d+", key):
            return multi_out(it, [Df if key.startswith(
                "qshift") else FDf,
                Rf if key.startswith("qshift") else FRf])
        return multi_out(it, [FDf, FRf])

    def ddd_analyse(x, first, later, level, typ):
        curs = [x.copy() for _ in first]
        details = []
        for lev in range(1, level + 1):
            spec = first if lev == 1 else later
            nxt = []
            lev_details = []
            for ti, tree in enumerate(spec):
                quad = tree[0]
                ca, cd = dwt1(curs[ti], quad[0], quad[1],
                              "per")
                nxt.append(ca)
                if len(tree) > 1:
                    _ca2, cd2 = dwt1(curs[ti], tree[1][0],
                                     tree[1][1], "per")
                    lev_details.append((cd, cd2))
                else:
                    lev_details.append((cd,))
            details.append(lev_details)
            curs = nxt
        return curs, details

    def b_dddtree(it, a):
        name = "dddtree"
        need(name, a, 3)
        typ = text_arg(name, a[0], "typetree",
                       ["dwt", "ddt", "realdt", "cplxdt",
                        "realdddt", "cplxdddt"])
        if typ in ("realdt", "realdddt"):
            err(name, f"'{typ}' فقط دوبعدی است؛ برای "
                "یک‌بعدی 'cplxdt' یا 'cplxdddt'")
        x = vec(name, a[1], "x")
        if len(x) < 2 or len(x) % 2:
            err(name, "x طول زوج داشته باشد")
        level = int_of(name, a[2], "level", 1, 30)
        if level > int(math.floor(math.log2(len(x)))):
            err(name, "level بیش از حد است")
        if len(x) % (2 ** level):
            err(name, "طول x بر 2^level بخش‌پذیر باشد")
        if len(a) >= 4 and text_of(a[3]) is not None:
            first, later, FDf, Df, FRf, Rf = dt_stage(
                name, text_of(a[3]), typ)
        elif len(a) >= 4:
            first = spec_from_matrix(name, a[3], typ)
            if len(a) >= 5:
                later = spec_from_matrix(name, a[4], typ)
            else:
                later = first
            # matrices for the filters struct
            def mats(spec):
                if len(spec) == 1:
                    tree = spec[0]
                    if len(tree) == 1:
                        return (quad_matrix(tree[0]),
                                quad_matrix(tree[0], True))
                    return (dd_matrix(tree[0]),
                            dd_matrix(tree[0], True))
                return (cell_of(
                    [quad_matrix(t[0]) if len(t) == 1
                     else dd_matrix(t[0]) for t in spec],
                    (1, 2)),
                    cell_of(
                    [quad_matrix(t[0], True) if len(t) == 1
                     else dd_matrix(t[0], True)
                     for t in spec], (1, 2)))
            FDf, FRf = mats(first)
            Df, Rf = mats(later)
        else:
            first, later, FDf, Df, FRf, Rf = dt_stage(
                name, "db2", typ)
        approx, details = ddd_analyse(
            x, first, later, level, typ)
        cfs = []
        for lev in range(level):
            ld = details[lev]
            m = len(ld[0][0])
            if typ == "dwt":
                cfs.append(ld[0][0].reshape(1, -1))
            elif typ == "ddt":
                A = np.zeros((1, m, 2))
                A[0, :, 0] = ld[0][0]
                A[0, :, 1] = ld[0][1]
                cfs.append(A)
            elif typ == "cplxdt":
                A = np.zeros((1, m, 2))
                A[0, :, 0] = ld[0][0]
                A[0, :, 1] = ld[1][0]
                cfs.append(A)
            else:  # cplxdddt
                A = np.zeros((1, m, 2, 2))
                A[0, :, 0, 0] = ld[0][0]
                A[0, :, 1, 0] = ld[0][1]
                A[0, :, 0, 1] = ld[1][0]
                A[0, :, 1, 1] = ld[1][1]
                cfs.append(A)
        if typ == "dwt":
            cfs.append(approx[0].reshape(1, -1))
        elif typ == "ddt":
            cfs.append(approx[0].reshape(1, -1))
        else:
            m = len(approx[0])
            A = np.zeros((1, m, 2))
            A[0, :, 0] = approx[0]
            A[0, :, 1] = approx[1]
            cfs.append(A)
        filt = struct_of([("FDf", FDf), ("Df", Df),
                          ("FRf", FRf), ("Rf", Rf)])
        return struct_of([
            ("type", typ),
            ("level", np.array([[float(level)]])),
            ("filters", filt),
            ("cfs", cell_of(cfs, (1, len(cfs)))),
        ])

    def ddd_specs_of(name, f):
        ff = fields_of(f["filters"])
        if ff is None:
            err(name, "filters ساختار باشد")
        if "LoD" in ff:  # legacy step-578 struct
            lor = vec(name, ff["LoR"], "LoR")
            hir = vec(name, ff["HiR"], "HiR")
            quad = (lor[::-1].copy(), hir[::-1].copy(),
                    lor, hir)
            return [[quad]], [[quad]]
        first = spec_from_synth_matrix(name, ff["FRf"])
        later = spec_from_synth_matrix(name, ff["Rf"])
        return first, later

    def ddd_synthesise(name, typ, level, items, first,
                       later, keep=None):
        """keep: optional set of (lev, tree, sub) detail
        slots and ('a', tree) approx slots to retain;
        others zeroed (dddtreecfs 'r')."""
        last = np.asarray(items[-1], dtype=float)
        if typ in ("dwt", "ddt"):
            approx = [last.ravel(order="F")]
            if keep is not None and ("a", 0) not in keep:
                approx = [np.zeros_like(approx[0])]
        else:
            approx = [last[0, :, 0], last[0, :, 1]]
            if keep is not None:
                approx = [av if ("a", ti) in keep
                          else np.zeros_like(av)
                          for ti, av in enumerate(approx)]
        curs = approx
        for lev in range(level, 0, -1):
            spec = first if lev == 1 else later
            item = np.asarray(items[lev - 1], dtype=float)
            nxt = []
            for ti, tree in enumerate(spec):
                quad = tree[0]
                if typ == "dwt":
                    d = item.ravel(order="F")
                elif typ == "ddt":
                    d = item[0, :, 0]
                elif typ == "cplxdt":
                    d = item[0, :, ti]
                else:
                    d = item[0, :, 0, ti]
                if keep is not None and \
                        (lev, ti, 0) not in keep:
                    d = np.zeros_like(d)
                nxt.append(idwt1(curs[ti], d, quad[2],
                                 quad[3], 2 * len(curs[ti]),
                                 "per"))
            curs = nxt
        return np.mean(curs, axis=0)

    def b_idddtree(it, a):
        name = "idddtree"
        need(name, a, 1, 1)
        f = fields_of(a[0])
        if f is None or "cfs" not in f or "type" not in f:
            err(name, "wt ساختار dddtree باشد")
        typ = text_arg(name, f["type"], "type")
        level = int(round(scalar(name, f["level"], "level")))
        items = cell_items(f["cfs"])
        if items is None or len(items) != level + 1:
            err(name, "cfs شمار level+1 داشته باشد")
        first, later = ddd_specs_of(name, f)
        # legacy cfs were columns / two-column matrices
        norm = []
        for k, v in enumerate(items):
            A = np.asarray(v, dtype=float)
            if A.ndim == 2 and A.shape[0] > 1:
                # legacy step-578 column layout
                if k < level and typ != "dwt":
                    if typ == "cplxdddt":
                        B = np.zeros((1, A.shape[0], 2, 2))
                        B[0, :, 0, 0] = A[:, 0]
                        B[0, :, 0, 1] = A[:, 1]
                    else:
                        B = np.zeros((1, A.shape[0], 2))
                        B[0] = A
                    norm.append(B)
                elif k == level and A.shape[1] > 1:
                    B = np.zeros((1, A.shape[0], 2))
                    B[0] = A
                    norm.append(B)
                else:
                    norm.append(A.T)
            else:
                norm.append(A)
        # double-density legacy spec has one quad; widen
        if typ in ("ddt", "cplxdddt") and \
                len(first[0]) == 1 and "LoD" in (
                    fields_of(f["filters"]) or {}):
            pass
        x = ddd_synthesise(name, typ, level, norm, first,
                           later)
        return col(x)

    def b_dddtreecfs(it, a):
        name = "dddtreecfs"
        need(name, a, 3)
        out_type = text_arg(name, a[0], "outputtype",
                            ["e", "r"]).lower()
        f = fields_of(a[1])
        if f is None or "cfs" not in f:
            err(name, "wt ساختار dddtree باشد")
        typ = text_arg(name, f["type"], "type")
        level = int(round(scalar(name, f["level"], "level")))
        items = cell_items(f["cfs"])
        spec = text_arg(name, a[2], "outputspec",
                        ["ind", "cumind", "scale"]).lower()
        rest = list(a[3:])
        plot = False
        rest2 = []
        for v in rest:
            if text_of(v) is not None and \
                    text_of(v).lower() == "plot":
                plot = True
            else:
                rest2.append(v)
        if plot:
            err(name, "'plot' پشتیبانی نمی‌شود")
        if not rest2:
            err(name, "outputindices لازم است")
        idx_items = cell_items(rest2[0])
        if idx_items is None:
            idx_items = [rest2[0]]
        slots = []  # (lev or 'a', tree, sub)
        for v in idx_items:
            iv = vec(name, v, "outputindices")
            if spec == "scale":
                lev = int(round(iv[0]))
                if lev < 1 or lev > level + 1:
                    err(name, "scale میان 1 و level+1 باشد")
                if lev == level + 1:
                    ntree = 1 if typ in ("dwt", "ddt") else 2
                    slots.extend([("a", ti, 0)
                                  for ti in range(ntree)])
                else:
                    ntree = 1 if typ in ("dwt", "ddt") else 2
                    nsub = 2 if typ in ("ddt", "cplxdddt") \
                        else 1
                    slots.extend([(lev, ti, si)
                                  for ti in range(ntree)
                                  for si in range(nsub)])
            else:
                if len(iv) < 2:
                    err(name, "شاخص [level tree] باشد")
                lev, tree = int(round(iv[0])), \
                    int(round(iv[1]))
                sub = int(round(iv[2])) if len(iv) > 2 else 1
                if spec == "cumind":
                    for L in range(1, lev + 1):
                        slots.append((L, tree - 1, sub - 1))
                    if lev >= level:
                        slots.append(("a", tree - 1, 0))
                elif lev > level:
                    slots.append(("a", tree - 1, 0))
                else:
                    slots.append((lev, tree - 1, sub - 1))
        if out_type == "e":
            outs = []
            for lev, ti, si in slots:
                if lev == "a":
                    A = np.asarray(items[-1], dtype=float)
                    v = A.ravel(order="F") if typ in (
                        "dwt", "ddt") else A[0, :, ti]
                else:
                    A = np.asarray(items[lev - 1],
                                   dtype=float)
                    if typ == "dwt":
                        v = A.ravel(order="F")
                    elif typ == "ddt":
                        v = A[0, :, si]
                    elif typ == "cplxdt":
                        v = A[0, :, ti]
                    else:
                        v = A[0, :, si, ti]
                outs.append(col(v))
            return cell_of(outs, (1, len(outs)))
        first, later = ddd_specs_of(name, f)
        keep = set()
        for lev, ti, si in slots:
            if lev == "a":
                keep.add(("a", ti))
            else:
                keep.add((lev, ti, si))
        x = ddd_synthesise(name, typ, level, items, first,
                           later, keep=keep)
        return col(x)

    # ---------- dwpt / idwpt (D4) ----------
    def sequency_order(level):
        n = 2 ** level
        inv = [0] * n
        for seq in range(n):
            inv[seq ^ (seq >> 1)] = seq
        return inv

    def packet_nodes(x, lod, hid, level, mode):
        nodes = [x.astype(float)]
        sizes = [len(x)]
        for _ in range(level):
            nxt = []
            for nd in nodes:
                ca, cd = dwt1(nd, lod, hid, mode)
                nxt.extend([ca, cd])
            nodes = nxt
            sizes.append(len(nodes[0]))
        return nodes, sizes

    def parse_dwpt(name, a, i, ns, inverse=False):
        wname, level, boundary, full = "db2", None, \
            "reflection", False
        filts = None
        rest = list(a[i:])
        if rest:
            t = text_of(rest[0])
            if t is not None and t.lower() not in (
                    "level", "boundary", "fulltree"):
                wname = t
                rest = rest[1:]
            elif t is None and len(rest) >= 2 and \
                    text_of(rest[1]) is None:
                filts = (vec(name, rest[0], "LoD"),
                         vec(name, rest[1], "HiD"))
                rest = rest[2:]
        if rest:
            o = opts_of(name, rest,
                        ["Level", "Boundary", "FullTree"])
            if "Level" in o:
                level = int_of(name, o["Level"], "Level",
                               1, 30)
            if "Boundary" in o:
                boundary = text_arg(
                    name, o["Boundary"], "Boundary",
                    ["periodic", "reflection"]).lower()
            if "FullTree" in o:
                v = o["FullTree"]
                tv = text_of(v)
                if tv is not None:
                    full = tv.lower() in ("true", "1")
                else:
                    full = bool(scalar(name, v, "FullTree"))
        if level is None and not inverse:
            level = max(1, int(math.floor(math.log2(ns))))
        if level is not None and ns >= 2 and \
                level > int(math.floor(math.log2(ns))):
            err(name, "Level از floor(log2(Ns)) بزرگ‌تر است")
        return wname, level, boundary, full, filts

    def b_dwpt(it, a):
        name = "dwpt"
        need(name, a, 1)
        X = arr(name, a[0], "X")
        if X.ndim != 2:
            err(name, "X بردار یا ماتریس باشد")
        if min(X.shape) == 1:
            sigs = [X.ravel(order="F")]
            multi = False
        else:
            sigs = [X[:, j] for j in range(X.shape[1])]
            multi = True
        ns = len(sigs[0])
        wname, level, boundary, full, filts = parse_dwpt(
            name, a, 1, ns)
        if filts is not None:
            lod, hid = filts
        else:
            _, lod, hid, _, _ = filters_of(name, wname)
        mode = "per" if boundary == "periodic" else "sym"
        # nodes by level, sequency order within level
        per_level = []  # list per level of per-sig node lists
        sizes = [ns]
        for lev in range(1, level + 1):
            inv = sequency_order(lev)
            lev_nodes = []
            for x in sigs:
                nodes, sz = packet_nodes(
                    x, lod, hid, lev, mode)
                seq = [None] * len(nodes)
                for nat, nd in enumerate(nodes):
                    seq[inv[nat]] = nd
                lev_nodes.append(seq)
            per_level.append(lev_nodes)
            sizes.append(len(lev_nodes[0][0]))
        if full:
            chosen = [(lev, k) for lev in range(1, level + 1)
                      for k in range(2 ** lev)]
        else:
            chosen = [(level, k) for k in range(2 ** level)]
        cells, plevels, freqs, rel = [], [], [], []
        for lev, k in chosen:
            lev_nodes = per_level[lev - 1]
            if multi:
                cells.append(np.array(
                    [lev_nodes[s][k]
                     for s in range(len(sigs))]))
            else:
                cells.append(row(lev_nodes[0][k]))
            plevels.append(lev)
            freqs.append((k + 0.5) / (2 * 2 ** lev))
            energy = np.array([
                float(np.sum(lev_nodes[s][k] ** 2))
                for s in range(len(sigs))])
            rel.append(energy)
        # relative energy normalised within each level
        rel_cells = []
        for idx, (lev, k) in enumerate(chosen):
            tot = sum(rel[j] for j, (l2, _k2)
                      in enumerate(chosen) if l2 == lev)
            tot = np.where(tot == 0, 1.0, tot)
            v = rel[idx] / tot
            rel_cells.append(col(v) if multi
                             else np.array([[v[0]]]))
        bk = row([ns] + sizes[1:])
        return multi_out(it, [
            cell_of(cells, (1, len(cells))), bk,
            row(plevels), row(freqs),
            cell_of(rel_cells, (1, len(rel_cells)))])

    def b_idwpt(it, a):
        name = "idwpt"
        need(name, a, 2)
        items = cell_items(a[0])
        if items is None or not items:
            err(name, "wpt سلول گره‌ها باشد")
        bk = vec(name, a[1], "l")
        if len(bk) < 2:
            err(name, "l بردار bookkeeping باشد")
        ns = int(round(bk[0]))
        sizes = [ns] + [int(round(z)) for z in bk[1:]]
        level = len(sizes) - 1
        wname, _lv, boundary, _full, filts = parse_dwpt(
            name, a, 2, ns, inverse=True)
        if filts is not None:
            lor, hir = filts
        else:
            _, _, _, lor, hir = filters_of(name, wname)
        mode = "per" if boundary == "periodic" else "sym"
        if len(items) == 2 ** level:
            terminal = items
        elif len(items) == 2 ** (level + 1) - 2:
            terminal = items[-2 ** level:]
        else:
            err(name, "شمار گره‌ها با bookkeeping نمی‌خواند")
        inv = sequency_order(level)
        first = np.asarray(terminal[0], dtype=float)
        multi = first.ndim == 2 and first.shape[0] > 1 and \
            first.shape[1] == sizes[-1]
        sig_nodes = []
        if multi:
            for s in range(first.shape[0]):
                nat = [None] * len(terminal)
                for nat_idx in range(len(terminal)):
                    m = np.asarray(
                        terminal[inv[nat_idx]], dtype=float)
                    nat[nat_idx] = m[s, :]
                sig_nodes.append(nat)
        else:
            nat = [None] * len(terminal)
            for nat_idx in range(len(terminal)):
                nat[nat_idx] = vec(
                    name, terminal[inv[nat_idx]], "wpt")
            sig_nodes = [nat]
        outs = []
        for nodes in sig_nodes:
            cur = nodes
            for lev in range(level, 0, -1):
                nxt = []
                for k in range(0, len(cur), 2):
                    nxt.append(idwt1(
                        cur[k], cur[k + 1], lor, hir,
                        sizes[lev - 1], mode))
                cur = nxt
            outs.append(cur[0])
        if multi:
            return np.column_stack(outs)
        return row(outs[0])

    # ---------- wmpdictionary (D6) ----------
    def dct_atoms(n):
        k = np.arange(n)[:, None]
        m = np.arange(n)[None, :]
        A = np.cos(np.pi * (2 * k + 1) * m / (2 * n))
        A[:, 0] *= 1.0 / np.sqrt(2.0)
        A *= np.sqrt(2.0 / n)
        return A

    def sin_atoms(n):
        k = np.arange(1, n + 1)[:, None]
        m = np.arange(1, n + 1)[None, :]
        return np.sqrt(2.0 / (n + 1)) * np.sin(
            np.pi * k * m / (n + 1))

    def cos_atoms(n):
        k = np.arange(1, n + 1)[:, None]
        m = np.arange(1, n + 1)[None, :]
        A = np.sqrt(2.0 / (n + 1)) * np.cos(
            np.pi * (k - 0.5) * (m - 0.5) / n)
        norms = np.linalg.norm(A, axis=0)
        norms[norms == 0] = 1.0
        return A / norms

    def poly_atoms(n):
        t = np.linspace(-1, 1, n)
        A = np.column_stack([t ** k for k in range(n)])
        Q, _R = np.linalg.qr(A)
        return Q

    def idwt1_matrix(Ca, Cd, lor, hir, n_out):
        """Periodic synthesis applied to columns."""
        m = Ca.shape[0]
        up_a = np.zeros((2 * m, Ca.shape[1]))
        up_d = np.zeros((2 * m, Cd.shape[1]))
        up_a[0::2] = Ca
        up_d[0::2] = Cd
        y = np.zeros((2 * m, Ca.shape[1]))
        for f, u in ((lor, up_a), (hir, up_d)):
            for k in range(len(f)):
                y = y + f[k] * np.roll(u, k, axis=0)
        y = np.roll(y, -(len(lor) - 2), axis=0)
        if y.shape[0] >= n_out:
            return y[:n_out]
        return np.pad(y, ((0, n_out - y.shape[0]), (0, 0)))

    def dwt_atoms(n, quad, level):
        _lod, _hid, lor, hir = quad
        sizes = [n]
        cur = n
        for _ in range(level):
            cur = (cur + 1) // 2
            sizes.append(cur)
        total = sizes[-1] + sum(sizes[1:])
        # coefficient matrix: approx, details coarse->fine
        C = np.eye(total)
        approx = C[:sizes[-1]]
        details = {}
        pos = sizes[-1]
        for lev in range(level, 0, -1):
            details[lev] = C[pos:pos + sizes[lev]]
            pos += sizes[lev]
        cur_m = approx
        for lev in range(level, 0, -1):
            cur_m = idwt1_matrix(cur_m, details[lev], lor,
                                 hir, sizes[lev - 1])
        A = cur_m[:n]
        norms = np.linalg.norm(A, axis=0)
        norms[norms == 0] = 1.0
        return A / norms, sizes

    def wp_atoms(n, quad, level):
        _lod, _hid, lor, hir = quad
        sizes = [n]
        cur = n
        for _ in range(level):
            cur = (cur + 1) // 2
            sizes.append(cur)
        nn = 2 ** level
        total = nn * sizes[-1]
        C = np.eye(total)
        nodes = [C[k * sizes[-1]:(k + 1) * sizes[-1]]
                 for k in range(nn)]
        # natural order: node pairs are (low, high) children
        for lev in range(level, 0, -1):
            nxt = []
            for k in range(0, len(nodes), 2):
                nxt.append(idwt1_matrix(
                    nodes[k], nodes[k + 1], lor, hir,
                    sizes[lev - 1]))
            nodes = nxt
        A = nodes[0][:n]
        norms = np.linalg.norm(A, axis=0)
        norms[norms == 0] = 1.0
        return A / norms, sizes

    def parse_lstcpt(name, v):
        items = cell_items(v)
        if items is None:
            t = text_of(v)
            if t is not None:
                return [t]
            err(name, "lstcpt سلول باشد")
        out = []
        for it_ in items:
            sub = cell_items(it_)
            out.append(sub if sub is not None else it_)
        return out

    def b_wmpdictionary(it, a):
        name = "wmpdictionary"
        need(name, a, 1)
        n = int_of(name, a[0], "N", 2, 4096)
        lstcpt = None
        addbeg = addend = None
        if len(a) > 1:
            o = opts_of(name, a[1:],
                        ["lstcpt", "LstCpt", "addbeg",
                         "addend", "addbegdict",
                         "addenddict"])
            for k in ("lstcpt", "LstCpt"):
                if k in o:
                    lstcpt = parse_lstcpt(name, o[k])
            for k in ("addbeg", "addbegdict"):
                if k in o:
                    addbeg = arr(name, o[k], k)
            for k in ("addend", "addenddict"):
                if k in o:
                    addend = arr(name, o[k], k)
        if lstcpt is None:
            lstcpt = [["sym4", 5], ["wpsym4", 5],
                      "dct", "sin"]
        blocks, nbvect, lst, longs = [], [], [], []

        def add_block(A, lst_entry, longs_entry):
            blocks.append(A)
            nbvect.append(A.shape[1])
            lst.append(lst_entry)
            longs.append(longs_entry)

        if addbeg is not None:
            if addbeg.shape[0] != n:
                err(name, "addbeg سطر N داشته باشد")
            add_block(addbeg, "AddBeg", np.zeros((0, 0)))
        for spec in lstcpt:
            if isinstance(spec, list):
                wname = text_arg(name, spec[0], "subdict")
                if len(spec) > 1:
                    lev = int(round(spec[1])) if isinstance(
                        spec[1], (int, float)) else int(
                        round(scalar(name, spec[1],
                                     "level")))
                else:
                    lev = 5
            else:
                wname = text_arg(name, spec, "subdict")
                lev = 5
            key = wname.strip().lower()
            if key == "dct":
                add_block(dct_atoms(n), "dct",
                          np.zeros((0, 0)))
            elif key == "sin":
                add_block(sin_atoms(n), "sin",
                          np.zeros((0, 0)))
            elif key == "cos":
                add_block(cos_atoms(n), "cos",
                          np.zeros((0, 0)))
            elif key == "poly":
                add_block(poly_atoms(n), "poly",
                          np.zeros((0, 0)))
            elif key == "rnident":
                add_block(np.eye(n), "RnIdent",
                          np.zeros((0, 0)))
            else:
                is_wp = key.startswith("wp")
                base = key[2:] if is_wp else key
                lev_c = max(1, min(
                    lev, int(math.floor(math.log2(n)))
                    if n >= 2 else 1))
                _c, lod, hid, lor, hir = filters_of(
                    name, base)
                quad = (lod, hid, lor, hir)
                if is_wp:
                    A, sizes = wp_atoms(n, quad, lev_c)
                    longs_entry = row(
                        [sizes[-1]] * (2 ** lev_c))
                else:
                    A, sizes = dwt_atoms(n, quad, lev_c)
                    longs_entry = row(
                        [sizes[-1]] + [sizes[lev2]
                                       for lev2 in
                                       range(lev_c, 0, -1)])
                lst_entry = cell_of(
                    [wname, np.array([[float(lev)]])],
                    (1, 2))
                add_block(A, lst_entry, longs_entry)
        if addend is not None:
            if addend.shape[0] != n:
                err(name, "addend سطر N داشته باشد")
            add_block(addend, "AddEnd", np.zeros((0, 0)))
        D = np.column_stack(blocks) if blocks else \
            np.zeros((n, 0))
        return multi_out(it, [
            D, row(nbvect),
            cell_of(lst, (1, len(lst))),
            cell_of(longs, (1, len(longs)))])

    # ---------- fusion / utilities / PCA (D1, D8) ----------
    def fuse_pair(name, A, B, meth):
        if isinstance(meth, StructArray):
            f = fields_of(meth)
            nm = text_arg(name, f["name"], "name",
                          ["linear", "UD_fusion",
                           "DU_fusion", "LR_fusion",
                           "RL_fusion", "UserDEF"])
            param = scalar(name, f["param"], "param") \
                if "param" in f else 0.5
            if nm == "linear":
                return param * A + (1 - param) * B
            if nm == "UserDEF":
                err(name, "UserDEF پشتیبانی نمی‌شود")
            r, c = A.shape[:2]
            if nm in ("UD_fusion", "DU_fusion"):
                w = np.linspace(0, 1, r)[:, None]
                if nm == "DU_fusion":
                    w = 1 - w
                w = np.broadcast_to(w, A.shape[:2])
            else:
                w = np.linspace(0, 1, c)[None, :]
                if nm == "RL_fusion":
                    w = 1 - w
                w = np.broadcast_to(w, A.shape[:2])
            if A.ndim == 3:
                w = w[:, :, None]
            return w * A + (1 - w) * B
        m = text_arg(name, meth, "fusmeth",
                     ["max", "min", "mean", "img1", "img2",
                      "rand"])
        if m == "max":
            return np.maximum(A, B)
        if m == "min":
            return np.minimum(A, B)
        if m == "mean":
            return 0.5 * (A + B)
        if m == "img1":
            return A.copy()
        if m == "img2":
            return B.copy()
        mask = np.random.random(A.shape) < 0.5
        return np.where(mask, A, B)

    def wavedec2_core(X, lod, hid, level):
        details = []
        cur = X
        sizes = [X.shape]
        for _ in range(level):
            ca, cd = dwt_axis(cur, 0, lod, hid, "sym")
            caa, cad = dwt_axis(ca, 1, lod, hid, "sym")
            cda, cdd = dwt_axis(cd, 1, lod, hid, "sym")
            details.append((cad, cda, cdd))
            cur = caa
            sizes.append(cur.shape)
        return cur, details, sizes

    def waverec2_core(approx, details, lor, hir, sizes):
        cur = approx
        level = len(details)
        for lev in range(level, 0, -1):
            ch, cv, cd = details[lev - 1]
            target = sizes[lev - 1]
            ca = idwt_axis(cur, ch, 1, lor, hir,
                           target[1], "sym")
            cd_ = idwt_axis(cv, cd, 1, lor, hir,
                            target[1], "sym")
            cur = idwt_axis(ca, cd_, 0, lor, hir,
                            target[0], "sym")
        return cur

    def b_wfusimg(it, a):
        name = "wfusimg"
        need(name, a, 6, 7)
        X1 = arr(name, a[0], "X1")
        X2 = arr(name, a[1], "X2")
        if X1.shape != X2.shape or X1.ndim not in (2, 3):
            err(name, "X1 و X2 هم‌اندازه و دوبعدی باشند")
        wname = text_arg(name, a[2], "wname")
        level = int_of(name, a[3], "level", 1, 20)
        _, lod, hid, lor, hir = filters_of(name, wname)
        channels = [X1] if X1.ndim == 2 else \
            [X1[:, :, k] for k in range(X1.shape[2])]
        channels2 = [X2] if X2.ndim == 2 else \
            [X2[:, :, k] for k in range(X2.shape[2])]
        outs, trees = [], []
        for c1, c2 in zip(channels, channels2):
            ap1, det1, sizes = wavedec2_core(
                c1, lod, hid, level)
            ap2, det2, _ = wavedec2_core(
                c2, lod, hid, level)
            apf = fuse_pair(name, ap1, ap2, a[4])
            detf = []
            for (h1, v1, d1), (h2, v2, d2) in zip(
                    det1, det2):
                detf.append((
                    fuse_pair(name, h1, h2, a[5]),
                    fuse_pair(name, v1, v2, a[5]),
                    fuse_pair(name, d1, d2, a[5])))
            outs.append(waverec2_core(
                apf, detf, lor, hir, sizes))
            trees.append(((apf, detf), (ap1, det1),
                          (ap2, det2)))
        xf = outs[0] if X1.ndim == 2 else np.stack(
            outs, axis=2)

        def tree_struct(ap, det):
            cells = [ap]
            for h, v, d in det:
                cells.extend([h, v, d])
            return struct_of([
                ("wname", wname),
                ("level", np.array([[float(level)]])),
                ("dec", cell_of(cells, (1, len(cells)))),
            ])
        return multi_out(it, [
            xf, tree_struct(*trees[0][0]),
            tree_struct(*trees[0][1]),
            tree_struct(*trees[0][2])])

    CENTFRQ = {"haar": 0.7421875, "db1": 0.7421875,
               "db2": 0.71875}

    def centfrq_of(name, wname):
        key = wname.strip().lower()
        if key in CENTFRQ:
            return CENTFRQ[key]
        _c, lod, hid, lor, hir = filters_of(name, wname)
        # cascade psi on a fine grid, FFT peak
        cur = np.array([1.0])
        for _ in range(10):
            up = np.zeros(2 * len(cur))
            up[0::2] = cur
            cur = np.convolve(up, lor)
        up = np.zeros(2 * len(cur))
        up[0::2] = cur
        psi = np.convolve(up, hir)
        mag = np.abs(np.fft.rfft(psi, 1 << 19))
        k = int(np.argmax(mag))
        dx = (len(lod) - 1) / max(len(psi) - 1, 1)
        return k / ((1 << 19) * dx) if dx > 0 else 0.0

    def b_frq2scal(it, a):
        name = "frq2scal"
        need(name, a, 2, 3)
        f = arr(name, a[0], "f")
        if np.any(f <= 0):
            err(name, "f مثبت باشد")
        wname = text_arg(name, a[1], "wname")
        delta = scalar(name, a[2], "delta") \
            if len(a) >= 3 else 1.0
        if delta <= 0:
            err(name, "delta مثبت باشد")
        return centfrq_of(name, wname) / (f * delta)

    def b_dwtleader(it, a):
        name = "dwtleader"
        need(name, a, 1)
        x = vec(name, a[0], "x")
        if len(x) < 8:
            err(name, "x دست‌کم هشت نمونه داشته باشد")
        wname, level = "db2", None
        rest = list(a[1:])
        if rest and text_of(rest[0]) is not None and \
                text_of(rest[0]).lower() not in (
                    "level", "q"):
            wname = text_of(rest[0])
            rest = rest[1:]
        qvals = np.array([-2., -1., 0., 1., 2.])
        if rest:
            o = opts_of(name, rest, ["Level", "Q"])
            if "Level" in o:
                level = int_of(name, o["Level"], "Level",
                               1, 30)
            if "Q" in o:
                qvals = vec(name, o["Q"], "Q")
        if level is None:
            level = max(2, int(math.floor(math.log2(
                len(x)))) - 1)
        _, lod, hid, _, _ = filters_of(name, wname)
        details = []
        cur = x.copy()
        for _ in range(level):
            ca, cd = dwt1(cur, lod, hid, "per")
            details.append(cd)
            cur = ca
        leaders = []
        for lev in range(1, level + 1):
            d = np.abs(details[lev - 1]) \
                / (2 ** (lev / 2.0))
            lead = d.copy()
            for finer in range(lev + 1, level + 1):
                df = np.abs(details[finer - 1]) \
                    / (2 ** (finer / 2.0))
                ratio = 2 ** (finer - lev)
                m = len(d)
                cand = np.zeros(m)
                for k in range(m):
                    seg = df[k * ratio:(k + 1) * ratio]
                    if len(seg):
                        cand[k] = seg.max()
                lead = np.maximum(lead, cand)
            nb = lead.copy()
            nb[1:] = np.maximum(nb[1:], lead[:-1])
            nb[:-1] = np.maximum(nb[:-1], lead[1:])
            leaders.append(nb)
        S = np.zeros((len(qvals), level))
        for qi, q in enumerate(qvals):
            for lev in range(level):
                lead = leaders[lev]
                lead = lead[lead > 0]
                if len(lead) == 0:
                    S[qi, lev] = 0.0
                elif q == 0:
                    S[qi, lev] = float(np.exp(
                        np.mean(np.log(lead))))
                else:
                    S[qi, lev] = float(np.mean(lead ** q))
        js = np.arange(1, level + 1, dtype=float)
        zeta = np.zeros(len(qvals))
        for qi in range(len(qvals)):
            yv = np.log2(np.maximum(S[qi], 1e-300))
            if level >= 2:
                zeta[qi] = np.polyfit(js, yv, 1)[0]
        if len(qvals) >= 3 and np.any(qvals != 0):
            A = np.column_stack([qvals, qvals ** 2 / 2])
            coef, *_ = np.linalg.lstsq(A, zeta, rcond=None)
            c1, c2 = float(coef[0]), float(coef[1])
        else:
            c1, c2 = 0.0, 0.0
        out = struct_of([
            ("q", row(qvals)),
            ("zeta", row(zeta)),
            ("c1", np.array([[c1]])),
            ("c2", np.array([[c2]])),
            ("level", np.array([[float(level)]])),
            ("leaders", cell_of(
                [row(v) for v in leaders], (1, level))),
            ("S", S),
        ])
        return multi_out(it, [out, row(zeta)])

    def b_wvarchg(it, a):
        name = "wvarchg"
        need(name, a, 1)
        x = vec(name, a[0], "x")
        if len(x) < 8:
            err(name, "x دست‌کم هشت نمونه داشته باشد")
        level, wname = None, "db2"
        rest = list(a[1:])
        if rest and text_of(rest[0]) is None:
            try:
                level = int_of(name, rest[0], "level", 1, 30)
                rest = rest[1:]
            except EvalError:
                pass
        thresh = None
        if rest:
            o = opts_of(name, rest,
                        ["Level", "Threshold", "Wavelet"])
            if "Level" in o:
                level = int_of(name, o["Level"], "Level",
                               1, 30)
            if "Threshold" in o:
                thresh = scalar(name, o["Threshold"],
                                "Threshold")
            if "Wavelet" in o:
                wname = text_arg(name, o["Wavelet"],
                                 "Wavelet")
        if level is None:
            level = max(1, int(math.floor(math.log2(
                len(x)))) - 2)
        _, lod, hid, _, _ = filters_of(name, wname)
        W = modwt_coeffs(x, lod, hid, level)
        d = W[0] ** 2
        n = len(x)
        win = max(4, n // 16)
        loc = np.convolve(d, np.ones(win) / win,
                          mode="same")
        med = np.quantile(loc[loc > 0], 0.25) \
            if np.any(loc > 0) else 1.0
        if thresh is None:
            thresh = 4.0
        above = loc > thresh * med
        pts = []
        i = 0
        while i < n:
            if above[i]:
                j = i
                while j < n and above[j]:
                    j += 1
                pts.append(i + 1)
                i = j
            else:
                i += 1
        bounds = [0] + [p - 1 for p in pts] + [n]
        segvar = []
        for s in range(len(bounds) - 1):
            seg = x[bounds[s]:bounds[s + 1]]
            segvar.append(float(np.var(seg))
                          if len(seg) else 0.0)
        return multi_out(it, [row(pts), row(segvar)])

    def b_wmspca(it, a):
        name = "wmspca"
        need(name, a, 1)
        X = arr(name, a[0], "X")
        if X.ndim != 2 or min(X.shape) < 2:
            err(name, "X ماتریس چندسیگناله باشد")
        wname, level, thresh = "db2", None, 0.9
        nbcomp = None
        rest = list(a[1:])
        if rest and text_of(rest[0]) is not None and \
                text_of(rest[0]).lower() not in (
                    "level", "threshold", "wavelet",
                    "nbcomp"):
            wname = text_of(rest[0])
            rest = rest[1:]
        if rest and text_of(rest[0]) is None:
            try:
                level = int_of(name, rest[0], "level",
                               1, 30)
                rest = rest[1:]
            except EvalError:
                pass
        if rest:
            o = opts_of(name, rest,
                        ["Level", "Threshold", "Wavelet",
                         "NbComp"])
            if "Level" in o:
                level = int_of(name, o["Level"], "Level",
                               1, 30)
            if "Threshold" in o:
                thresh = scalar(name, o["Threshold"],
                                "Threshold")
            if "Wavelet" in o:
                wname = text_arg(name, o["Wavelet"],
                                 "Wavelet")
            if "NbComp" in o:
                nbcomp = int_of(name, o["NbComp"], "NbComp",
                                1, 10000)
        if not (0 < thresh <= 1):
            err(name, "Threshold میان صفر و یک باشد")
        n_sig, ns = X.shape
        if level is None:
            level = max(1, int(math.floor(
                math.log2(ns))) - 1)
        _, lod, hid, lor, hir = filters_of(name, wname)
        coeffs, sizes = [], None
        for s in range(n_sig):
            cur = X[s].copy()
            ds = []
            sz = [ns]
            for _ in range(level):
                ca, cd = dwt1(cur, lod, hid, "per")
                ds.append(cd)
                cur = ca
                sz.append(len(cur))
            sizes = sz
            coeffs.append(np.concatenate([cur] + ds[::-1]))
        C = np.array(coeffs)
        mu = C.mean(axis=0)
        Cc = C - mu
        U, S, Vt = np.linalg.svd(Cc, full_matrices=False)
        var = S ** 2
        ratio = var / var.sum() if var.sum() > 0 else \
            np.zeros_like(var)
        if nbcomp is not None:
            k = min(nbcomp, len(S))
        else:
            cum = np.cumsum(ratio)
            k = int(np.searchsorted(cum, thresh) + 1)
            k = max(1, min(k, len(S)))
        Crec = mu + (U[:, :k] * S[:k]) @ Vt[:k]
        Xrec = np.zeros_like(X)
        for s in range(n_sig):
            approx = Crec[s, :sizes[-1]]
            pos = sizes[-1]
            details = {}
            for lev in range(level, 0, -1):
                ln = sizes[lev]
                details[lev] = Crec[s, pos:pos + ln]
                pos += ln
            cur = approx
            for lev in range(level, 0, -1):
                cur = idwt1(cur, details[lev], lor, hir,
                            sizes[lev - 1], "per")
            Xrec[s] = cur[:ns]
        out = struct_of([
            ("wname", wname),
            ("level", np.array([[float(level)]])),
            ("nbcomp", np.array([[float(k)]])),
            ("explained", row(ratio * 100)),
            ("coeff", C),
            ("scores", U * S),
            ("loadings", Vt.T),
            ("mean", row(mu)),
        ])
        return multi_out(it, [Xrec, out])

    # ---------- haart2 / ihaart2 (D7 neighbour) ----------
    def haar2_level_default(shape):
        r, c = shape[0], shape[1]
        m = min(r, c)
        if r & (r - 1) == 0 and c & (c - 1) == 0:
            return int(math.log2(m))
        return int(math.floor(math.log2(m / 2)))

    def haar_step_axis(A, axis, integer, inverse=False):
        A = np.moveaxis(A, axis, 0)
        if not inverse:
            e, o = A[0::2], A[1::2]
            if integer:
                av = np.floor((e + o) / 2.0)
                dv = o - e
            else:
                av = (e + o) / np.sqrt(2.0)
                dv = (e - o) / np.sqrt(2.0)
            return (np.moveaxis(av, 0, axis),
                    np.moveaxis(dv, 0, axis))
        raise AssertionError

    def haar2_forward(X, level, integer):
        cur = X.astype(float)
        hs, vs, ds = [], [], []
        for _ in range(level):
            ca, cd = haar_step_axis(cur, 0, integer)
            caa, cah = haar_step_axis(ca, 1, integer)
            cda, cdd = haar_step_axis(cd, 1, integer)
            hs.append(cah)
            vs.append(cda)
            ds.append(cdd)
            cur = caa
        return cur, hs, vs, ds

    def haar2_inverse(approx, hs, vs, ds, integer):
        cur = approx.astype(float)
        level = len(hs)
        for lev in range(level, 0, -1):
            h, v, d = hs[lev - 1], vs[lev - 1], ds[lev - 1]

            def inv_axis(A, D, axis):
                A = np.moveaxis(A, axis, 0)
                D = np.moveaxis(D, axis, 0)
                out = np.zeros((2 * A.shape[0],) + A.shape[1:])
                if integer:
                    e = A - np.floor(D / 2.0)
                    o = e + D
                else:
                    e = (A + D) / np.sqrt(2.0)
                    o = (A - D) / np.sqrt(2.0)
                out[0::2] = e
                out[1::2] = o
                return np.moveaxis(out, 0, axis)
            ca = inv_axis(cur, h, 1)
            cd = inv_axis(v, d, 1)
            cur = inv_axis(ca, cd, 0)
        return cur

    def parse_haar2_args(name, a, i, shape):
        level, integer = None, False
        for v in a[i:]:
            t = text_of(v)
            if t is not None:
                integer = text_arg(
                    name, v, "integerflag",
                    ["integer", "noninteger"]) == "integer"
            else:
                level = int_of(name, v, "level", 1, 30)
        maxlev = haar2_level_default(shape)
        if level is None:
            level = maxlev
        if level > maxlev:
            err(name, "level بیش از حد مجاز است")
        return level, integer

    def b_haart2(it, a):
        name = "haart2"
        need(name, a, 1, 3)
        X = arr(name, a[0], "x")
        if X.ndim not in (2, 3, 4):
            err(name, "x آرایهٔ دوبعدی تا چهاردعدی باشد")
        if X.shape[0] % 2 or X.shape[1] % 2:
            err(name, "ابعاد سطر و ستون زوج باشند")
        level, integer = parse_haar2_args(
            name, a, 1, X.shape)
        if integer and not np.all(
                np.equal(X, np.round(X))):
            integer = False
        if X.ndim == 2:
            approx, hs, vs, ds = haar2_forward(
                X, level, integer)
            if level == 1:
                return multi_out(it, [approx, hs[0], vs[0],
                                      ds[0]])
            return multi_out(it, [
                approx,
                cell_of(hs, (level, 1)),
                cell_of(vs, (level, 1)),
                cell_of(ds, (level, 1))])
        # trailing dimensions: page by page
        pages = X.reshape(X.shape[0], X.shape[1], -1)
        outs = [haar2_forward(pages[:, :, k], level,
                              integer)
                for k in range(pages.shape[2])]
        approx = np.stack([o[0] for o in outs], axis=2)
        approx = approx.reshape(
            approx.shape[:2] + X.shape[2:])
        def pack(idx):
            if level == 1:
                A = np.stack([o[idx][0] for o in outs],
                             axis=2)
                return A.reshape(A.shape[:2] + X.shape[2:])
            cells = []
            for lev in range(level):
                A = np.stack(
                    [o[idx][lev] for o in outs], axis=2)
                cells.append(A.reshape(
                    A.shape[:2] + X.shape[2:]))
            return cell_of(cells, (level, 1))
        return multi_out(it, [approx, pack(1), pack(2),
                              pack(3)])

    def b_ihaart2(it, a):
        name = "ihaart2"
        need(name, a, 4, 6)
        A = arr(name, a[0], "a")
        level = None
        integer = False
        for v in a[4:]:
            t = text_of(v)
            if t is not None:
                integer = text_arg(
                    name, v, "integerflag",
                    ["integer", "noninteger"]) == "integer"
            else:
                level = int_of(name, v, "level", 1, 30)

        def details_of(v):
            items = cell_items(v)
            if items is not None:
                return [arr(name, x, "d") for x in items]
            return [arr(name, v, "d")]
        hs, vs, ds = (details_of(a[1]), details_of(a[2]),
                      details_of(a[3]))
        if level is None:
            level = len(hs)
        if not (len(hs) == len(vs) == len(ds) == level):
            err(name, "level با شمار جزئیات نمی‌خواند")
        if A.ndim == 2:
            return haar2_inverse(A, hs, vs, ds, integer)
        pages = A.reshape(A.shape[0], A.shape[1], -1)
        outs = []
        for k in range(pages.shape[2]):
            def page(lst):
                return [d.reshape(
                    d.shape[0], d.shape[1], -1)[:, :, k]
                    for d in lst]
            outs.append(haar2_inverse(
                pages[:, :, k], page(hs), page(vs),
                page(ds), integer))
        Y = np.stack(outs, axis=2)
        return Y.reshape(Y.shape[:2] + A.shape[2:])

    # ---------- core filter names (D1) ----------
    def b_wfilters(it, a):
        name = "wfilters"
        need(name, a, 1, 2)
        wname = text_arg(name, a[0], "نام موجک")
        _, lod, hid, lor, hir = filters_of(name, wname)
        rows = [row(f) for f in (lod, hid, lor, hir)]
        if len(a) == 2:
            t = text_arg(name, a[1], "نوع").lower()
            if t not in ("d", "r"):
                err(name, "ورودی دوم 'd' یا 'r' است")
            rows = rows[:2] if t == "d" else rows[2:]
        return multi_out(it, rows)

    def trim(v):
        v = np.asarray(v, dtype=float)
        nz = np.nonzero(np.abs(v) > 1e-14)[0]
        if len(nz) == 0:
            return v
        return v[nz[0]:nz[-1] + 1]

    def wavf_of(name, wname):
        _, _, _, lor, _ = filters_of(name, wname)
        return row(trim(lor) / math.sqrt(2.0))

    def b_symwavf(it, a):
        name = "symwavf"
        need(name, a, 1, 1)
        wname = text_arg(name, a[0], "نام موجک").lower()
        if not re.fullmatch(r"sym\d+", wname):
            err(name, "نام 'symN' باشد")
        return wavf_of(name, wname)

    def b_coifwavf(it, a):
        name = "coifwavf"
        need(name, a, 1, 1)
        wname = text_arg(name, a[0], "نام موجک").lower()
        if not re.fullmatch(r"coif\d+", wname):
            err(name, "نام 'coifN' باشد")
        return wavf_of(name, wname)

    # ---------- registration ----------
    S = {}

    def reg(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, cat)

    def override(name, fn, note, arity=None):
        note = "\nگام ۵۸۱: " + note
        help_text = ORIG_HELP.get(name, name)
        if "مثال:" in help_text:
            head, tail = help_text.split("مثال:", 1)
            help_text = head.rstrip() + note \
                + "\nمثال:" + tail
        else:
            help_text = help_text + note
        S[name] = (fn, help_text,
                   arity or ORIG_ARITY.get(name, (-1, 1)),
                   ORIG_CAT.get(name, cat))

    override("dwt3", b_dwt3,
             "خانواده‌های db تا db20 و sym2 تا sym10 و "
             "coif1 تا coif3 و bior/rbio مستند واقعی‌اند.")
    override("idwt3", b_idwt3,
             "بازسازی با همان خانواده‌های واقعی.")
    override("wavedec3", b_wavedec3,
             "ساختار فقط sizeINI و level و mode و filters "
             "و dec دارد؛ sizes اضافی برداشته شد.")
    override("waverec3", b_waverec3,
             "اندازه‌های میانی از sizeINI و طول فیلتر و "
             "mode بازسازی می‌شود.")
    override("modwtvar", b_modwtvar,
             "ورودی ماتریس ضرایب MODWT و EstimatorType و "
             "ConfidenceMethod و Boundary و conflevel و "
             "'table' پذیرفته می‌شود؛ بازه با درجهٔ آزادی "
             "معادل Percival-Walden است.")
    override("modwtcorr", b_modwtcorr,
             "ورودی ماتریس ضرایب و گزینه‌های modwtvar "
             "پذیرفته می‌شود.")
    override("modwtxcorr", b_modwtxcorr,
             "خانواده‌های واقعی و ورودی ماتریس ضرایب.")
    override("dualtree", b_dualtree,
             "سطح نخست biorthogonal و سطح‌های بالاتر "
             "Q-shift طراحی‌شده‌اند؛ FilterLength بر "
             "سطح‌های ۲ به بالا و LevelOneFilter بر سطح "
             "نخست اثر می‌گذارد و خروجی سوم ascale است. "
             "ضریب دقیق Kingsbury در پین است.", (-1, 3))
    override("idualtree", b_idualtree,
             "وارون با همان فیلترهای dualtree و "
             "DetailGain و LowpassGain و "
             "OriginalDataSize.")
    override("dddtree", b_dddtree,
             "cfs به صورت مستند 1xm و 1xmx2 و 1xmx2x2 "
             "حقیقی و filters با FDf و Df و FRf و Rf "
             "است؛ realdt و realdddt فقط دوبعدی‌اند.")
    override("idddtree", b_idddtree,
             "وارون از filters مستند و cfs حقیقی.")
    override("dwpt", b_dwpt,
             "خانواده‌های واقعی، Boundary reflection "
             "پیش‌فرض و اجراشده، FullTree و bookkeeping "
             "به صورت [Ns, طول گره‌ها به تفکیک سطح]؛ "
             "پیش‌فرض db2 است و fk18 در پین می‌ماند.")
    override("idwpt", b_idwpt,
             "وارون با Boundary و درخت کامل نیز پذیرفته "
             "می‌شود.")
    override("dwtleader", b_dwtleader,
             "خانواده‌های واقعی فیلتر.")
    override("wvarchg", b_wvarchg,
             "گزینهٔ Wavelet با خانواده‌های واقعی.")
    override("wmpdictionary", b_wmpdictionary,
             "پیش‌فرض مستند sym4 و wpsym4 و dct و sin "
             "واقعی است؛ lst و longs به صورت سلولی مستند "
             "و addbeg و addend پذیرفته می‌شود.")
    override("wfusimg", b_wfusimg,
             "خانواده‌های واقعی فیلتر؛ درخت‌ها struct "
             "می‌مانند و کلاس WDECTREE در پین است.")
    override("frq2scal", b_frq2scal,
             "خانواده‌های واقعی؛ db1 و db2 با جدول "
             "پیشین و دیگر خانواده‌ها با قلهٔ FFT "
             "تابع موجک آبشاری.")
    override("wmspca", b_wmspca,
             "خانواده‌های واقعی فیلتر.")
    override("wfilters", b_wfilters,
             "sym2 تا sym10 و coif1 تا coif3 افزوده شد؛ "
             "fk و dmey و bl و مرتبه‌های بزرگ‌تر خطای "
             "نام‌دار می‌دهند.")
    override("symwavf", b_symwavf,
             "sym2 تا sym10 از تجزیهٔ طیفی ساخته می‌شود.")
    override("coifwavf", b_coifwavf,
             "coif1 تا coif3 از دستگاه گشتاورها ساخته "
             "می‌شود؛ coif4 و coif5 در پین‌اند.")
    reg("qorthwavf", b_qorthwavf,
        "[LoD,HiD,LoR,HiR] = qorthwavf('qshift10')\n"
        "فیلترهای Q-shift طراحی‌شده با تأخیر ربع‌نمونه؛ "
        "ضریب دقیق Kingsbury در پین است.\n"
        "مثال: [a,b,c,d]=qorthwavf('qshift10'); "
        "s=numel(a)", (-1, 4))
    reg("qbiorthfilt", b_qbiorthfilt,
        "[LoD,HiD,LoR,HiR] = qbiorthfilt(name)\n"
        "فیلترهای biorthogonal سطح نخست درخت دوگانه با "
        "طول‌های مستند؛ ضریب دقیق nearsym در پین است.\n"
        "مثال: [a,b,c,d]=qbiorthfilt('nearsym5_7'); "
        "s=numel(a)", (-1, 4))
    reg("dtfilters", b_dtfilters,
        "[df,rf] = dtfilters(name)\n"
        "ماتریس‌های فیلتر dddtree با شکل‌های مستند.\n"
        "مثال: [df,rf]=dtfilters('db4'); s=size(df,1)",
        (-1, 2))
    reg("dddtreecfs", b_dddtreecfs,
        "cfs = dddtreecfs('e',wt,'ind',indices)\n"
        "استخراج ضرایب یا تصویر زیرفضا از dddtree.\n"
        "مثال: wt=dddtree('cplxdt',1:32,3,'db2'); "
        "c=dddtreecfs('e',wt,'ind',{[1 1]}); "
        "s=numel(c{1})")
    reg("haart2", b_haart2,
        "[a,h,v,d] = haart2(x[,level][,integerflag])\n"
        "تبدیل Haar دوبعدی جدایی‌پذیر.\n"
        "مثال: [a,h,v,d]=haart2(magic(8),1); s=a(1,1)",
        (-1, 4))
    reg("ihaart2", b_ihaart2,
        "x = ihaart2(a,h,v,d[,level][,integerflag])\n"
        "وارون تبدیل Haar دوبعدی.\n"
        "مثال: [a,h,v,d]=haart2(magic(8),1); "
        "y=ihaart2(a,h,v,d); s=y(1,1)")
    return S
