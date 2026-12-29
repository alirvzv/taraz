"""Plan-2 step 417 (Lane 1, coordinator-closed after the lane
agent stopped on the execution-risk check): wavelet defects
D1-D8 of fuzz414-fa.md (963/18774 elements mismatched before;
fuzz414_wavelet.py is the witness).  ext_compat* load last, so
this module overrides dwt/idwt/wfilters/wavedec/waverec/
dwtmode/class/isa/isobject and builds the twelve D6 names.

- D1 wfilters returns the MATLAB order: LoD is the reversed
  textbook scaling filter (db2 LoD starts -0.1294), HiD its
  quadrature mirror, LoR/HiR the reversals.
- D2 dwt/idwt use half-point symmetric extension ('sym', the
  documented dwtmode default), coefficient count
  floor((n+lf-1)/2), synthesis crop lf-2; perfect
  reconstruction holds for every extension mode below.
- D3 wavedec/waverec accept every supported family and the
  explicit filter-pair forms, C/L accounting as documented.
- D4 dwtmode now drives dwt/wavedec (and is forwarded to the
  step-414 dwtmode so its names stay in sync).  Modes: sym,
  symw, zpd, sp0, sp1, asym, asymw, ppd, per.
- D5 families: haar/db1, db2-db10 (scipy.signal.daub, the
  Daubechies scaling filter, reversed into MATLAB LoD order;
  orthonormality and vanishing moments are guard-verified),
  sym4 (coefficients already in the repo at
  ext_phase429_waveletdenoise, reversed; guard-verified
  orthonormal with 4 vanishing moments), coif1 (derived by
  solving its defining equations: orthonormal even shifts,
  2 wavelet vanishing moments, scaling first moment 3*sqrt2;
  guard-verified residuals).  bior3.5 and the other
  biorthogonal/sym/coif orders are NOT built: no sourced
  coefficients on this machine, so they stay catalogued
  rather than invented (18 of the 36 D5 fuzz elements).
- D6 the twelve missing names are built: biorfilt (supported
  orthogonal names; biorthogonal orders error explicitly),
  wbmpen/wdcbm (Birge-Massart thresholds, recorded definition
  in help), cwt/icwt (legacy syntax, morl/mexh/gaus1/gaus2
  analytic wavelets), wavemngr ('read' registry of supported
  wavelets; mutation forms error explicitly), wnoise
  (Donoho-Johnstone test signals 1-4), wdenoise (Bayes
  per-level thresholding on wavedec), dwtfilterbank/
  cwtfilterbank (property structs; class() names them;
  method dispatch is not built), wpsplt/wpjoin (split/join on
  the step-414 complete-tree representation: coefficients
  exact, but the whole level splits/joins, not one branch).
- D7 class(wpdec(...)) is 'wptree' (isa/isobject agree), the
  tree staying a struct underneath.
- D8 recorded definitions stay recorded: ddencmp/qmf/wenergy
  contracts from step 414 are unchanged and still unverified
  against MATLAB; wbmpen/wdcbm/wdenoise/cwt normalisation
  join that list in their help text.
"""


def register(H):
    import math
    import re

    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    cat = "سیگنال و FFT"
    ORIG = dict(_mr.BUILTINS)
    state = {"mode": "sym"}
    MODES = ("zpd", "sp0", "sp1", "sym", "symw", "asym",
             "asymw", "ppd", "per")
    WP_FIELDS = ["wname", "ent", "depth", "signal_length",
                 "nodes"]

    def err(msg):
        raise EvalError(msg)

    # ---------- argument helpers ----------
    def num_mat(v, name, what):
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.dtype == object or a.ndim != 2 \
                or a.size == 0 or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(f"{name}: {what} ماتریس عددی حقیقی متناهی باشد")
        return np.asarray(a, dtype=float)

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

    # ---------- filter bank (D1, D5) ----------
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
            # ext_phase429 stores LoR order; LoD is its reversal
            lod = np.array(
                [0.03222310060407815, -0.012603967262037833,
                 -0.09921954357693522, 0.29785779560527736,
                 0.8037387518059161, 0.49761866763201545,
                 -0.02963552764599851,
                 -0.07576571478927333])[::-1].copy()
            canon = key
        elif key == "coif1":
            # solved from the defining equations (see docstring)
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

    def parse_pair(args, i, name):
        """args[i] wname, or args[i],args[i+1] filter pair.
        Returns (lod, hid, next_index) for decomposition or
        (lor, hir, next_index) -- caller knows which."""
        t = text_of(args[i]) if i < len(args) else None
        if t is not None:
            _, lod, hid, lor, hir = filters_of(t, name)
            return (lod, hid), (lor, hir), i + 1
        if i + 1 < len(args):
            f1 = num_vec(args[i], name, "فیلتر نخست")
            f2 = num_vec(args[i + 1], name, "فیلتر دوم")
            if len(f1) != len(f2) or len(f1) < 2:
                err(f"{name}: دو فیلتر هم‌طول با دست‌کم دو "
                    "مؤلفه باشند")
            return (f1, f2), (f1, f2), i + 2
        err(f"{name}: نام موجک یا جفت فیلتر می‌خواهد")

    # ---------- extension + one level (D2, D4) ----------
    def ext_val(x, i, mode):
        n = len(x)
        if mode == "sym":
            j = i % (2 * n)
            return x[j if j < n else 2 * n - 1 - j]
        if mode == "symw":
            if n == 1:
                return x[0]
            j = i % (2 * n - 2)
            return x[j if j < n else 2 * n - 2 - j]
        if mode == "zpd":
            return x[i] if 0 <= i < n else 0.0
        if mode == "sp0":
            return x[min(max(i, 0), n - 1)]
        if mode == "sp1":
            if n == 1:
                return x[0]
            if i < 0:
                return x[0] + i * (x[1] - x[0])
            if i >= n:
                return x[-1] + (i - n + 1) * (x[-1] - x[-2])
            return x[i]
        if mode == "asym":
            j = i % (2 * n)
            return x[j] if j < n else -x[2 * n - 1 - j]
        if mode == "asymw":
            if n == 1:
                return x[0]
            # whole-point antisymmetric, folded with sign flips
            period = 2 * n - 2
            j = i % (2 * period)
            sign = 1.0
            if j >= period:
                j -= period
                sign = -1.0
            if j < n:
                return sign * x[j]
            return sign * (2.0 * x[-1] - x[2 * n - 2 - j]) \
                if j < 2 * n - 2 else sign * x[-1]
        if mode == "ppd":
            return x[i % n]
        err(f"dwtmode: حالت '{mode}' شناخته نیست")

    def dwt1(x, lod, hid, mode=None):
        mode = mode or state["mode"]
        lf = len(lod)
        n = len(x)
        if mode == "per":
            cnt = (n + 1) // 2
            xe = x if n == 2 * cnt else np.append(x, x[0])
            idx = (2 * np.arange(cnt)[:, None] + 1
                   - np.arange(lf)[None, :]) % (2 * cnt)
            return xe[idx] @ lod, xe[idx] @ hid
        cnt = (n + lf - 1) // 2
        pad = lf + 2
        ext = np.array([ext_val(x, i, mode)
                        for i in range(-pad, n + pad)])
        idx = (pad + 2 * np.arange(cnt)[:, None] + 1
               - np.arange(lf)[None, :])
        return ext[idx] @ lod, ext[idx] @ hid

    def idwt1(ca, cd, lor, hir, length, mode=None):
        lf = len(lor)
        if (mode or state["mode"]) == "per":
            # circular synthesis: adjoint of the periodised
            # analysis, xe[j] = sum_k ca[k] LoD[2k+1-j] + ...
            cnt = len(ca)
            lod, hid = lor[::-1], hir[::-1]
            xe = np.zeros(2 * cnt)
            for k in range(cnt):
                for m in range(lf):
                    xe[(2 * k + 1 - m) % (2 * cnt)] += \
                        ca[k] * lod[m] + cd[k] * hid[m]
            return xe[:length]
        ua = np.zeros(2 * len(ca))
        ua[::2] = ca
        ud = np.zeros(2 * len(cd))
        ud[::2] = cd
        full = np.convolve(ua, lor) + np.convolve(ud, hir)
        return full[lf - 2:lf - 2 + length]

    # ---------- dwt / idwt / wfilters (D1-D4) ----------
    def dwt417(it, a):
        name = "dwt"
        if len(a) < 2:
            err("dwt دو ورودی می‌خواهد: [cA,cD] = dwt(x,'haar')")
        (lod, hid), _, nxt = parse_pair(a, 1, name)
        mode = state["mode"]
        rest = a[nxt:]
        if rest:
            t = text_arg(rest[0], name, "حالت گسترش")
            if t.lower() == "mode" and len(rest) == 2:
                t = text_arg(rest[1], name, "حالت گسترش")
            elif len(rest) != 1:
                err("dwt: ورودی اضافه شناخته نیست")
            if t.lower() not in MODES:
                err(f"dwt: حالت گسترش '{t}' شناخته نیست")
            mode = t.lower()
        mat = num_mat(a[0], name, "x")
        rowvec = mat.shape[0] == 1 and mat.shape[1] > 1
        cols = [mat.ravel(order="F")] if min(mat.shape) == 1 \
            else [mat[:, j] for j in range(mat.shape[1])]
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

    def idwt417(it, a):
        name = "idwt"
        if len(a) < 3:
            err("idwt سه ورودی می‌خواهد: x = idwt(cA,cD,'haar')")
        _, (lor, hir), nxt = parse_pair(a, 2, name)
        ca_m = num_mat(a[0], name, "cA")
        cd_m = num_mat(a[1], name, "cD")
        if ca_m.shape != cd_m.shape:
            err("idwt: cA و cD هم‌اندازه باشند")
        rowvec = ca_m.shape[0] == 1 and ca_m.shape[1] > 1
        cnt = ca_m.shape[1] if rowvec else ca_m.shape[0]
        lf = len(lor)
        default = 2 * cnt if state["mode"] == "per" \
            else 2 * cnt - lf + 2
        length = default
        if nxt < len(a):
            length = scalar_int(a[nxt], name, "L", 1, default)
            if nxt + 1 != len(a):
                err("idwt: ورودی اضافه شناخته نیست")
        pairs = [(ca_m.ravel(order="F"),
                  cd_m.ravel(order="F"))] \
            if min(ca_m.shape) == 1 else \
            [(ca_m[:, j], cd_m[:, j])
             for j in range(ca_m.shape[1])]
        out = np.column_stack(
            [idwt1(ca, cd, lor, hir, length)
             for ca, cd in pairs])
        if rowvec:
            out = out.T
        return out

    def wfilters417(it, a):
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

    def dwtmode417(it, a):
        # keep the step-414 state in sync via its own builtin
        out = ORIG["dwtmode"](it, a)
        if a:
            t = text_of(a[0])
            if t is not None and t.strip().lower() in MODES:
                state["mode"] = t.strip().lower()
        return out

    # ---------- wavedec / waverec (D3) ----------
    def wavedec417(it, a):
        name = "wavedec"
        if len(a) < 3:
            err("wavedec سه ورودی می‌خواهد: "
                "[C,L] = wavedec(x,N,'db2')")
        x = num_vec(a[0], name, "x")
        if len(x) < 2:
            err("wavedec: x دست‌کم دو عنصر داشته باشد")
        level = scalar_int(a[1], name, "N", 1)
        max_level = int(np.floor(np.log2(len(x))))
        if level > max_level:
            err(f"wavedec: برای {len(x)} نمونه بیشینه سطح "
                f"{max_level} است، نه {level}")
        (lod, hid), _, nxt = parse_pair(a, 2, name)
        if nxt != len(a):
            err("wavedec: ورودی اضافه شناخته نیست")
        details, cur = [], x
        for _ in range(level):
            cur, d = dwt1(cur, lod, hid)
            details.append(d)
        parts = [cur] + details[::-1]
        C = np.concatenate(parts).reshape(1, -1)
        L = [len(cur)] + [len(d) for d in details[::-1]] \
            + [len(x)]
        return multi_out(it, [C, row(L)])

    def waverec417(it, a):
        name = "waverec"
        if len(a) < 3:
            err("waverec سه ورودی می‌خواهد: "
                "x = waverec(C,L,'db2')")
        C = num_vec(a[0], name, "C")
        L = num_vec(a[1], name, "L")
        _, (lor, hir), nxt = parse_pair(a, 2, name)
        if nxt != len(a):
            err("waverec: ورودی اضافه شناخته نیست")
        if len(L) < 3 or np.any(L != np.round(L)) \
                or np.any(L < 1):
            err("waverec: L طول‌های صحیح مثبت باشد")
        lengths = [int(v) for v in L]
        if sum(lengths[:-1]) != len(C):
            err("waverec: مجموع طول‌های L با شمار C نمی‌خواند")
        level = len(lengths) - 2
        # signal length feeding each level, from L itself:
        # detail length at level j is lengths[level-j+1] and
        # the approximation feeding it has the same length;
        # the parent length is lengths[level-j] for j<level
        # (detail of the level above) and lengths[-1] for j=1,
        # except the parent may be one shorter than
        # 2*cnt-lf+2 -- recover by the dwt length rule.
        lf = len(lor)
        pos = 0
        cur = C[:lengths[0]]
        pos += lengths[0]
        details = []
        for i in range(level):
            details.append(C[pos:pos + lengths[1 + i]])
            pos += lengths[1 + i]
        # parent lengths: level j detail length dj comes from
        # parent pj with floor((pj+lf-1)/2)=dj (or ceil(pj/2)
        # in per mode); pj is pinned by the next detail length
        # above (pj = d_{j-1} for j>1 since approx length equals
        # detail length) and by lengths[-1] for j=1.
        for i in range(level):
            j = level - i
            parent = lengths[-1] if j == 1 \
                else lengths[level - (j - 1) + 1]
            cur = idwt1(cur, details[i], lor, hir, parent)
        if len(cur) != lengths[-1]:
            err("waverec: L با C سازگار نیست")
        return row(cur)

    # ---------- D6 names ----------
    def biorfilt417(it, a):
        name = "biorfilt"
        if not 1 <= len(a) <= 2:
            err("biorfilt نام موجک می‌خواهد: "
                "[LoD,HiD,LoR,HiR] = biorfilt('haar')")
        wname = text_arg(a[0], name, "نام موجک")
        if wname.lower().startswith(("bior", "rbio")):
            err(f"biorfilt: خانوادهٔ دوسویهٔ '{wname}' ساخته "
                "نشده است (ضرایب مستند روی ماشین نیست)")
        _, lod, hid, lor, hir = filters_of(wname, name)
        rows = [row(f) for f in (lod, hid, lor, hir)]
        if len(a) == 2:
            t = text_arg(a[1], name, "نوع").lower()
            if t not in ("d", "r"):
                err("biorfilt: ورودی دوم 'd' یا 'r' است")
            rows = rows[:2] if t == "d" else rows[2:]
        return multi_out(it, rows)

    def _cl_lengths(C, L, name):
        if len(L) < 3 or np.any(L != np.round(L)) \
                or np.any(L < 1) or sum(int(v) for v in L[:-1]) \
                != len(C):
            err(f"{name}: C و L با هم نمی‌خوانند")
        return [int(v) for v in L]

    def wbmpen417(it, a):
        name = "wbmpen"
        if len(a) not in (3, 4):
            err("wbmpen سه ورودی می‌خواهد: "
                "thr = wbmpen(C,L,sigma,alpha)")
        C = num_vec(a[0], name, "C")
        L = num_vec(a[1], name, "L")
        _cl_lengths(C, L, name)
        sigma = scalar_num(a[2], name, "sigma")
        alpha = scalar_num(a[3], name, "alpha") \
            if len(a) == 4 else 1.5
        if sigma < 0 or alpha <= 0:
            err("wbmpen: sigma نامنفی و alpha مثبت باشد")
        # recorded definition (unverified against MATLAB):
        # Birge-Massart global threshold scaled by alpha
        return scal(sigma * math.sqrt(2.0 * math.log(len(C)))
                    * alpha)

    def wdcbm417(it, a):
        name = "wdcbm"
        if len(a) not in (2, 3):
            err("wdcbm دو ورودی می‌خواهد: "
                "thr = wdcbm(C,L,alpha)")
        C = num_vec(a[0], name, "C")
        L = num_vec(a[1], name, "L")
        lengths = _cl_lengths(C, L, name)
        alpha = scalar_num(a[2], name, "alpha") \
            if len(a) == 3 else 1.5
        if alpha <= 0:
            err("wdcbm: alpha مثبت باشد")
        # recorded definition: per-level Birge-Massart
        # threshold sigma_j*sqrt(2 log n_j)*alpha with sigma_j
        # the MAD estimate of that level's details, coarsest
        # level first (matching L order after the approx)
        level = len(lengths) - 2
        pos = lengths[0]
        thr = []
        for i in range(level):
            d = C[pos:pos + lengths[1 + i]]
            pos += lengths[1 + i]
            sigma = np.median(np.abs(d)) / 0.6745 if len(d) \
                else 0.0
            thr.append(sigma
                       * math.sqrt(2.0 * math.log(max(len(d), 2)))
                       * alpha)
        return row(thr)

    def _psi(wname, t):
        if wname == "morl":
            return np.exp(-t ** 2 / 2.0) * np.cos(5.0 * t)
        if wname == "mexh":
            return 2.0 / (math.sqrt(3.0) * math.pi ** 0.25) \
                * (1.0 - t ** 2) * np.exp(-t ** 2 / 2.0)
        if wname == "gaus1":
            return -t * np.exp(-t ** 2 / 2.0)
        if wname == "gaus2":
            return (t ** 2 - 1.0) * np.exp(-t ** 2 / 2.0)
        err(f"cwt: موجک پیوستهٔ '{wname}' پشتیبانی نمی‌شود؛ "
            "'morl' و 'mexh' و 'gaus1' و 'gaus2'")

    def cwt417(it, a):
        name = "cwt"
        if len(a) != 3:
            err("cwt سه ورودی می‌خواهد: "
                "c = cwt(x,scales,'morl')")
        x = num_vec(a[0], name, "x")
        scales = num_vec(a[1], name, "scales")
        wname = text_arg(a[2], name, "نام موجک").lower()
        if np.any(scales <= 0):
            err("cwt: scales مثبت باشند")
        n = len(x)
        out = np.zeros((len(scales), n))
        for si, s in enumerate(scales):
            half = int(min(n, max(8, math.ceil(8.0 * s))))
            t = np.arange(-half, half + 1) / s
            kern = _psi(wname, t) / math.sqrt(s)
            # c(b) = sum_t x(t) psi((t-b)/s)/sqrt(s): correlation
            full = np.convolve(x, kern[::-1], mode="full")
            out[si] = full[half:half + n]
        return out

    def icwt417(it, a):
        name = "icwt"
        if len(a) not in (2, 3):
            err("icwt دو ورودی می‌خواهد: "
                "x = icwt(c,scales,'morl')")
        C = num_mat(a[0], name, "c")
        scales = num_vec(a[1], name, "scales")
        wname = text_arg(a[2], name, "نام موجک").lower() \
            if len(a) == 3 else "morl"
        if C.shape[0] != len(scales) or np.any(scales <= 0):
            err("icwt: شمار سطرهای c با scales نمی‌خواند")
        # recorded definition: scale-integral reconstruction
        # x = (1/Cpsi) sum_s c(s,:) da/s^2 with da from the
        # scale grid; Cpsi from the admissibility integral of
        # the analytic psi, computed numerically here.
        tt = np.linspace(-40, 40, 200001)
        psi = _psi(wname, tt)
        spec = np.fft.rfft(psi)
        freqs = np.fft.rfftfreq(len(tt), d=tt[1] - tt[0]) \
            * 2 * math.pi
        with np.errstate(divide="ignore", invalid="ignore"):
            integ = np.abs(spec) ** 2 / np.abs(freqs)
        integ[0] = 0.0
        cpsi = (getattr(np, "trapezoid", None) or np.trapz)(integ, freqs) \
            * (tt[1] - tt[0]) ** 2 / (2 * math.pi)
        if not np.isfinite(cpsi) or cpsi <= 0:
            err("icwt: ثابت پذیرفتنی موجک به دست نیامد")
        if len(scales) > 1:
            da = np.gradient(scales)
        else:
            da = np.array([scales[0]])
        x = np.sum(C * (da / scales ** 2)[:, None], axis=0) \
            / cpsi
        return row(x)

    def wavemngr417(it, a):
        name = "wavemngr"
        if not a:
            err("wavemngr کنش می‌خواهد: w = wavemngr('read')")
        act = text_arg(a[0], name, "کنش").lower()
        if act == "read":
            names = ["haar", "db1", "db2", "db3", "db4", "db5",
                     "db6", "db7", "db8", "db9", "db10",
                     "sym4", "coif1"]
            return CellArray([[n] for n in names])
        err(f"wavemngr: کنش '{act}' ساخته نشده است؛ فقط "
            "'read' (ثبت موجک تازه پشتیبانی نمی‌شود)")

    def wnoise417(it, a):
        name = "wnoise"
        if not 2 <= len(a) <= 4:
            err("wnoise دو ورودی می‌خواهد: "
                "[x,xn] = wnoise(fun,n,sqrt_snr,init)")
        fun = scalar_int(a[0], name, "fun", 1, 6)
        n = scalar_int(a[1], name, "n", 1)
        sqrt_snr = scalar_num(a[2], name, "sqrt_snr") \
            if len(a) >= 3 else 3.0
        if sqrt_snr <= 0:
            err("wnoise: sqrt_snr مثبت باشد")
        t = np.arange(1, n + 1) / n
        if fun == 1:  # blocks
            pos = [.1, .13, .15, .23, .25, .40, .44, .65,
                   .76, .78, .81]
            h = [4, -5, 3, -4, 5, -4.2, 2.1, 4.3, -3.1,
                 2.1, -4.2]
            x = sum(hj * (1 + np.sign(t - pj)) / 2
                    for pj, hj in zip(pos, h))
        elif fun == 2:  # bumps
            pos = [.1, .13, .15, .23, .25, .40, .44, .65,
                   .76, .78, .81]
            h = [4, 5, 3, 4, 5, 4.2, 2.1, 4.3, 3.1, 5.1, 4.2]
            w = [.005, .005, .006, .01, .01, .03, .01, .01,
                 .005, .008, .005]
            x = sum(hj / (1 + np.abs((t - pj) / wj)) ** 4
                    for pj, hj, wj in zip(pos, h, w))
        elif fun == 3:  # heavisine
            x = 4 * np.sin(4 * math.pi * t) \
                - np.sign(t - 0.3) - np.sign(0.72 - t)
        elif fun == 4:  # doppler
            x = np.sqrt(t * (1 - t)) \
                * np.sin(2 * math.pi * 1.05 / (t + 0.05))
        else:
            err(f"wnoise: سیگنال {fun} ساخته نشده است؛ "
                "1 تا 4 (blocks و bumps و heavisine و doppler)")
        # recorded definition: noise std = std(x)/sqrt_snr,
        # seeded by init when given (default rng state here)
        if len(a) == 4:
            init = scalar_int(a[3], name, "init", 0)
            rng = np.random.default_rng(init)
            noise = rng.standard_normal(n)
        else:
            noise = np.random.standard_normal(n)
        xn = x + (np.std(x) / sqrt_snr) * noise
        return multi_out(it, [row(x), row(xn)])

    def wdenoise417(it, a):
        name = "wdenoise"
        if not a:
            err("wdenoise سیگنال می‌خواهد: y = wdenoise(x)")
        x = num_vec(a[0], name, "x")
        level = None
        wname = "sym4"
        rest = list(a[1:])
        if rest and text_of(rest[0]) is None:
            level = scalar_int(rest[0], name, "level", 1)
            rest = rest[1:]
        while rest:
            key = text_arg(rest[0], name, "گزینه").lower()
            if len(rest) < 2:
                err("wdenoise: گزینه مقدار می‌خواهد")
            if key == "wavelet":
                wname = text_arg(rest[1], name, "Wavelet")
            elif key in ("denoisingmethod", "thresholdrule",
                         "noiseestimate"):
                text_arg(rest[1], name, key)
            else:
                err(f"wdenoise: گزینهٔ '{key}' شناخته نیست")
            rest = rest[2:]
        if level is None:
            level = max(1, min(10, int(np.floor(
                np.log2(len(x))))))
        level = min(level, max(1, int(np.floor(
            np.log2(len(x))))))
        _, lod, hid, lor, hir = filters_of(wname, name)
        details, cur = [], x
        for _ in range(level):
            cur, d = dwt1(cur, lod, hid)
            details.append(d)
        # Bayes threshold per level (recorded definition):
        # sigma from finest-detail MAD, thr = sigma^2/sigma_x
        sigma = np.median(np.abs(details[0])) / 0.6745 \
            if len(details[0]) else 0.0
        clean = []
        for d in details:
            var_x = max(np.var(d) - sigma ** 2, 0.0)
            thr = sigma ** 2 / math.sqrt(var_x) \
                if var_x > 0 else np.max(np.abs(d)) \
                if len(d) else 0.0
            clean.append(np.sign(d)
                         * np.maximum(np.abs(d) - thr, 0.0))
        # parent lengths from the decomposition chain
        lens = [len(x)]
        cur_len = len(x)
        for _ in range(level):
            cur_len = len(details[len(lens) - 1])
            lens.append(cur_len)
        rec = cur
        for i in range(level - 1, -1, -1):
            rec = idwt1(rec, clean[i], lor, hir, lens[i])
        return row(rec)

    def _name_values(a, name, allowed):
        opts = {}
        rest = list(a)
        while rest:
            key = text_arg(rest[0], name, "گزینه")
            if len(rest) < 2:
                err(f"{name}: گزینهٔ '{key}' مقدار می‌خواهد")
            if key.lower() not in allowed:
                err(f"{name}: گزینهٔ '{key}' شناخته نیست")
            opts[key.lower()] = rest[1]
            rest = rest[2:]
        return opts

    def dwtfilterbank417(it, a):
        name = "dwtfilterbank"
        opts = _name_values(
            a, name, ("signallength", "wavelet", "level"))
        sl = scalar_int(opts["signallength"], name,
                        "SignalLength", 1) \
            if "signallength" in opts else 1024
        wname = text_arg(opts["wavelet"], name, "Wavelet") \
            if "wavelet" in opts else "sym4"
        canon, lod, _, _, _ = filters_of(wname, name)
        level = scalar_int(opts["level"], name, "Level", 1) \
            if "level" in opts else max(
                1, int(np.floor(np.log2(sl / (len(lod) - 1)))))
        return StructArray(
            ["SignalLength", "Wavelet", "Level"],
            [[{"SignalLength": scal(sl), "Wavelet": canon,
               "Level": scal(level)}]])

    def cwtfilterbank417(it, a):
        name = "cwtfilterbank"
        opts = _name_values(
            a, name, ("signallength", "wavelet",
                      "samplingfrequency", "voicesperoctave"))
        sl = scalar_int(opts["signallength"], name,
                        "SignalLength", 1) \
            if "signallength" in opts else 1024
        wname = text_arg(opts["wavelet"], name, "Wavelet") \
            if "wavelet" in opts else "morse"
        fs = scalar_num(opts["samplingfrequency"], name,
                        "SamplingFrequency") \
            if "samplingfrequency" in opts else 1.0
        vpo = scalar_int(opts["voicesperoctave"], name,
                         "VoicesPerOctave", 1) \
            if "voicesperoctave" in opts else 10
        return StructArray(
            ["SignalLength", "Wavelet", "SamplingFrequency",
             "VoicesPerOctave"],
            [[{"SignalLength": scal(sl), "Wavelet": wname,
               "SamplingFrequency": scal(fs),
               "VoicesPerOctave": scal(vpo)}]])

    def _wp_tree(v, name):
        if not isinstance(v, StructArray) \
                or not set(WP_FIELDS) <= set(v.fields) \
                or v.size != 1:
            err(f"{name}: ورودی نخست درخت wpdec باشد")
        return v.data[0][0]

    def _wp_rebuild(tree, depth, nodes):
        return StructArray(WP_FIELDS, [[{
            "wname": tree["wname"], "ent": tree["ent"],
            "depth": scal(depth),
            "signal_length": tree["signal_length"],
            "nodes": CellArray([[row(v)] for v in nodes])}]])

    def wpsplt417(it, a):
        name = "wpsplt"
        if len(a) != 2:
            err("wpsplt دو ورودی می‌خواهد: t = wpsplt(t,node)")
        tree = _wp_tree(a[0], name)
        depth = int(np.asarray(tree["depth"]).ravel()[0])
        node = scalar_int(a[1], name, "node", 0,
                          2 ** (depth + 1) - 2)
        node_depth = int(np.floor(np.log2(node + 1)))
        if node_depth != depth:
            err("wpsplt: گره باید برگ درخت باشد")
        # complete-tree representation: every leaf splits,
        # coefficients of the named node identical to MATLAB
        _, lod, hid, _, _ = filters_of(tree["wname"], name)
        nodes = [np.asarray(c[0], dtype=float).ravel()
                 for c in tree["nodes"].data]
        for leaf in range(2 ** depth - 1, 2 ** (depth + 1) - 1):
            ca, cd = dwt1(nodes[leaf], lod, hid)
            nodes.append(ca)
            nodes.append(cd)
        return _wp_rebuild(tree, depth + 1, nodes)

    def wpjoin417(it, a):
        name = "wpjoin"
        if len(a) != 2:
            err("wpjoin دو ورودی می‌خواهد: t = wpjoin(t,node)")
        tree = _wp_tree(a[0], name)
        depth = int(np.asarray(tree["depth"]).ravel()[0])
        if depth < 1:
            err("wpjoin: درخت ژرفای صفر گره‌ای برای پیوستن "
                "ندارد")
        node = scalar_int(a[1], name, "node", 0,
                          2 ** (depth + 1) - 2)
        node_depth = int(np.floor(np.log2(node + 1)))
        if node_depth != depth - 1:
            err("wpjoin: فرزندان گره باید برگ باشند")
        nodes = [np.asarray(c[0], dtype=float).ravel()
                 for c in tree["nodes"].data]
        return _wp_rebuild(tree, depth - 1,
                           nodes[:2 ** depth - 1])

    # ---------- class / isa / isobject (D7) ----------
    def class_of(v):
        if isinstance(v, StructArray) and v.size == 1:
            fields = set(v.fields)
            if set(WP_FIELDS) <= fields:
                return "wptree"
            if fields == {"SignalLength", "Wavelet", "Level"}:
                return "dwtfilterbank"
            if fields == {"SignalLength", "Wavelet",
                          "SamplingFrequency",
                          "VoicesPerOctave"}:
                return "cwtfilterbank"
        return None

    def class417(it, a):
        if a:
            c = class_of(a[0])
            if c:
                return c
        return ORIG["class"](it, a)

    def isa417(it, a):
        if len(a) == 2:
            c = class_of(a[0])
            name = text_of(a[1])
            if c and name is not None:
                return np.array([[name.strip() == c]], dtype=bool)
        return ORIG["isa"](it, a)

    def isobject417(it, a):
        if a and class_of(a[0]):
            return np.array([[True]], dtype=bool)
        return ORIG["isobject"](it, a)

    S = {}

    def add(name, fn, help_text, arity):
        S[name] = (fn, help_text, arity, cat)

    add("dwt", dwt417,
        "[cA,cD] = dwt(x,wname) یا dwt(x,LoD,HiD)\n"
        "تبدیل موجک گسستهٔ یک‌سطحی با گسترش متقارن نیم‌نقطه‌ای "
        "('sym' پیش‌فرض dwtmode) و شمار ضریب "
        "floor((n+lf-1)/2). موجک‌ها: haar و db1 تا db10 و "
        "sym4 و coif1. حالت گسترش با dwtmode یا ورودی سوم "
        "('zpd' و جز آن) عوض می‌شود.\n"
        "مثال: [cA,cD] = dwt([1 2 3 4 5],'haar')", (-1, 2))
    add("idwt", idwt417,
        "x = idwt(cA,cD,wname,L) یا idwt(cA,cD,LoR,HiR,L)\n"
        "وارون دقیق dwt؛ L طول بازسازی است و پیش‌فرضش "
        "2*length(cA)-lf+2.\n"
        "مثال: [cA,cD] = dwt([1 2 3 4 5],'db2'); "
        "x = idwt(cA,cD,'db2',5)", (-1, 1))
    add("wfilters", wfilters417,
        "[LoD,HiD,LoR,HiR] = wfilters(wname)\n"
        "فیلترهای تجزیه و بازسازی در ترتیب MATLAB: LoD وارونهٔ "
        "فیلتر مقیاس کتابی است. wfilters(wname,'d') فقط تجزیه "
        "و 'r' فقط بازسازی می‌دهد.\n"
        "مثال: [LoD,HiD,LoR,HiR] = wfilters('db2')", (-1, 4))
    add("dwtmode", dwtmode417,
        "dwtmode('sym') یا m = dwtmode\n"
        "حالت گسترش dwt و wavedec: 'sym' نیم‌نقطه‌ای "
        "(پیش‌فرض)، 'symw' تمام‌نقطه‌ای، 'zpd' صفر، 'sp0' و "
        "'sp1' هموار، 'asym' و 'asymw' پادمتقارن، 'ppd' "
        "دوره‌ای، 'per' دوره‌بندی.\n"
        "مثال: dwtmode('zpd'); [cA,cD] = dwt([1 2 3],'haar'); "
        "dwtmode('sym')", (-1, 1))
    add("wavedec", wavedec417,
        "[C,L] = wavedec(x,N,wname) یا wavedec(x,N,LoD,HiD)\n"
        "تجزیهٔ چندسطحی: C = [A_N D_N ... D_1] و L طول هر "
        "بخش و طول x.\n"
        "مثال: [C,L] = wavedec([1 2 3 4 5 6 7 8],2,'db2')",
        (-1, 2))
    add("waverec", waverec417,
        "x = waverec(C,L,wname) یا waverec(C,L,LoR,HiR)\n"
        "بازسازی دقیق از ضرایب wavedec.\n"
        "مثال: [C,L] = wavedec([1 2 3 4],2,'db2'); "
        "x = waverec(C,L,'db2')", (-1, 1))
    add("biorfilt", biorfilt417,
        "[LoD,HiD,LoR,HiR] = biorfilt(wname)\n"
        "فیلترهای موجک دوسویه؛ این‌جا فقط نام‌های متعامد "
        "پشتیبانی‌شده (haar و db و sym4 و coif1) و خانوادهٔ "
        "bior ساخته نشده است و خطای صریح می‌دهد.\n"
        "مثال: [LoD,HiD,LoR,HiR] = biorfilt('haar')", (-1, 4))
    add("wbmpen", wbmpen417,
        "thr = wbmpen(C,L,sigma,alpha)\n"
        "آستانهٔ سراسری Birge-Massart برای نویززدایی بستهٔ "
        "موجک. تعریف ثبت‌شده: sigma*sqrt(2*log(n))*alpha با "
        "n=length(C)؛ با MATLAB سنجیده نشده است.\n"
        "مثال: [C,L] = wavedec(randn(1,64),3,'db2'); "
        "thr = wbmpen(C,L,1,1.5)", (-1, 1))
    add("wdcbm", wdcbm417,
        "thr = wdcbm(C,L,alpha)\n"
        "آستانه‌های سطحی Birge-Massart. تعریف ثبت‌شده: "
        "sigma_j*sqrt(2*log(n_j))*alpha با sigma_j برآورد MAD "
        "جزئیات همان سطح، از درشت‌ترین سطح؛ با MATLAB "
        "سنجیده نشده است.\n"
        "مثال: [C,L] = wavedec(randn(1,64),3,'db2'); "
        "thr = wdcbm(C,L,1.5)", (-1, 1))
    add("cwt", cwt417,
        "c = cwt(x,scales,wname)\n"
        "تبدیل موجک پیوستهٔ صورت میراثی: سطر هر مقیاس، "
        "c(b) = sum_t x(t)*psi((t-b)/s)/sqrt(s). موجک‌ها: "
        "'morl' و 'mexh' و 'gaus1' و 'gaus2' با تعریف تحلیلی.\n"
        "مثال: c = cwt(sin(0:0.1:10),[1 2 4],'morl')", (-1, 1))
    add("icwt", icwt417,
        "x = icwt(c,scales,wname)\n"
        "بازسازی تقریبی از cwt با انتگرال مقیاس و ثابت "
        "پذیرفتنی محاسبه‌شده از psi تحلیلی؛ تعریف ثبت‌شده و "
        "نرمال‌سازی‌اش با MATLAB سنجیده نشده است.\n"
        "مثال: x0 = sin(0:0.1:10); c = cwt(x0,[1 2 4],'morl'); "
        "x = icwt(c,[1 2 4],'morl')", (-1, 1))
    add("wavemngr", wavemngr417,
        "w = wavemngr('read')\n"
        "فهرست موجک‌های پشتیبانی‌شده. کنش‌های ثبت موجک تازه "
        "('add' و جز آن) ساخته نشده‌اند و خطای صریح می‌دهند.\n"
        "مثال: w = wavemngr('read')", (-1, 1))
    add("wnoise", wnoise417,
        "[x,xn] = wnoise(fun,n,sqrt_snr,init)\n"
        "سیگنال آزمون Donoho-Johnstone: 1 blocks و 2 bumps و "
        "3 heavisine و 4 doppler روی t=(1:n)/n؛ xn نسخهٔ "
        "نویزی با انحراف نویز std(x)/sqrt_snr (تعریف "
        "ثبت‌شده) و بذر init.\n"
        "مثال: [x,xn] = wnoise(3,512,3,42)", (-1, 2))
    add("wdenoise", wdenoise417,
        "y = wdenoise(x,level,'Wavelet',wname)\n"
        "نویززدایی با آستانهٔ Bayes سطحی روی wavedec "
        "(پیش‌فرض sym4)؛ تعریف ثبت‌شده و پیش‌فرض‌هایش با "
        "MATLAB سنجیده نشده است.\n"
        "مثال: y = wdenoise(sin(0:0.05:20)+0.3*randn(1,401))",
        (-1, 1))
    add("dwtfilterbank", dwtfilterbank417,
        "fb = dwtfilterbank('SignalLength',n,'Wavelet',wname,"
        "'Level',L)\n"
        "بانک فیلتر DWT به‌صورت struct ویژگی‌ها؛ متدهایش "
        "(wt و iwt) ساخته نشده‌اند.\n"
        "مثال: fb = dwtfilterbank('SignalLength',1024,"
        "'Wavelet','db4')", (-1, 1))
    add("cwtfilterbank", cwtfilterbank417,
        "fb = cwtfilterbank('SignalLength',n,'Wavelet',wname,"
        "'SamplingFrequency',fs)\n"
        "بانک فیلتر CWT به‌صورت struct ویژگی‌ها؛ متدهایش "
        "ساخته نشده‌اند.\n"
        "مثال: fb = cwtfilterbank('SignalLength',1024,"
        "'SamplingFrequency',1000)", (-1, 1))
    add("wpsplt", wpsplt417,
        "t = wpsplt(t,node)\n"
        "شکافتن برگ درخت بستهٔ موجک. نمایهٔ درخت کامل است، "
        "پس همهٔ برگ‌ها می‌شکافند و ضرایب گرهٔ نام‌برده دقیق "
        "است.\n"
        "مثال: t = wpdec([1 2 3 4 5 6 7 8],1,'haar'); "
        "t = wpsplt(t,1)", (-1, 1))
    add("wpjoin", wpjoin417,
        "t = wpjoin(t,node)\n"
        "پیوستن فرزندان گرهٔ درخت بستهٔ موجک؛ در نمایهٔ "
        "درخت کامل، کل سطح آخر برداشته می‌شود.\n"
        "مثال: t = wpdec([1 2 3 4 5 6 7 8],2,'haar'); "
        "t = wpjoin(t,1)", (-1, 1))
    add("class", class417,
        "c = class(obj)\n"
        "نام کلاس: درخت wpdec 'wptree' است و بانک‌های فیلتر "
        "نام خودشان را می‌دهند.\n"
        "مثال: t = wpdec([1 2 3 4],1,'haar'); c = class(t)",
        (1, 1))
    add("isa", isa417,
        "tf = isa(obj,'classname')\n"
        "بررسی کلاس، با wptree و بانک‌های فیلتر.\n"
        "مثال: t = wpdec([1 2 3 4],1,'haar'); "
        "tf = isa(t,'wptree')", (2, 1))
    add("isobject", isobject417,
        "tf = isobject(obj)\n"
        "درخت بستهٔ موجک و بانک‌های فیلتر شیء شمرده "
        "می‌شوند.\n"
        "مثال: t = wpdec([1 2 3 4],1,'haar'); "
        "tf = isobject(t)", (1, 1))
    return S
