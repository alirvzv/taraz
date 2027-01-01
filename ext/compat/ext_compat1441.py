"""Gap-fill batch (issues #9, #11-adjacent, #24, #48 subset):
imfinfo, vecnorm, sylvester, onenormest, findchangepts.

- imfinfo(file): metadata struct for the formats imread reads
  (PNG/BMP/PNM/TIFF) by sniffing the header bytes; bare names
  resolve cwd -> addpath -> bundled demo data, like imread.
- vecnorm(A[, p[, dim]]): vector/matrix norm along a dimension,
  p = 1, 2 (default), Inf, -Inf, a general finite scalar, or
  'frobenius' for a matrix.
- sylvester(a, b, c): solves a*X + X*b = c (SciPy, lazily).
- onenormest(A): for an explicit matrix the exact 1-norm (the
  largest absolute column sum), which bounds the estimate
  MATLAB returns for operator inputs.
- findchangepts(A[, Name, Value]): change-point indices by
  binary segmentation.  Reported indices are 1-based positions
  of the LAST sample before each change (the break is between
  the reported index and the next).  Methods: 'mean' (default),
  'std', 'slope'/'linear' (segment likelihood costs), and
  'threshold' (first differences beyond MinThreshold).  The
  splitting penalty defaults to a BIC-style 2*sigma^2*log(n)
  (2*log(n) on the std log-likelihood scale); 'MinThreshold'
  overrides it, 'MaxNumChanges' caps the count and
  'MinDistance' is the minimum segment length.
- mpoles(p[, tol]): group near-equal poles (within tol of a
  running cluster mean) and replace each member by its
  cluster mean; equal poles are unchanged (issue #46 D03).
- lowpass/highpass/bandpass(x, fpass[, fs]): FIR designs
  (scipy firwin) applied forward-backward (filtfilt, zero
  phase) like MATLAB's one-liners; defaults are a documented
  approximation of MATLAB's equiripple designs (issue #14).
- pspectrum(x[, fs]): Welch power spectral density (SciPy);
  [pxx, f] returns frequencies as a column.
"""
import math
import os
import re
import struct as _struct


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    StructArray = H["StructArray"]

    import mr as _mr

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def unwrap(v):
        if isinstance(v, _mr.SparseArray):
            return v.full()
        if isinstance(v, _mr.GpuArray):
            return v.data
        return v

    def num_array(name, v, what="A"):
        v = unwrap(v)
        if type(v) is not np.ndarray:
            err(name, f"{what} عددی است")
        return v

    # ------------------------------------------------------ imfinfo
    def _resolve(it, filename):
        if os.path.dirname(filename) or os.path.isfile(filename):
            return filename
        cands = [os.path.join(d, filename)
                 for d in (getattr(it, "_path", None) or [])]
        here = os.path.dirname(os.path.abspath(_mr.__file__))
        cands += [os.path.join(here, sub, "data", filename)
                  for sub in ("ext", "taraz_ext")]
        for cand in cands:
            if os.path.isfile(cand):
                return cand
        return filename

    def _png_info(data):
        if len(data) < 29 or data[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        width, height = _struct.unpack(">II", data[16:24])
        depth, ctype = data[24], data[25]
        names = {0: "grayscale", 2: "truecolor", 3: "indexed",
                 4: "grayscale alpha", 6: "truecolor alpha"}
        return ("png", width, height, depth, names.get(ctype, "unknown"))

    def _bmp_info(data):
        if len(data) < 30 or data[:2] != b"BM":
            return None
        width = _struct.unpack("<i", data[18:22])[0]
        height = abs(_struct.unpack("<i", data[22:26])[0])
        bitcount = _struct.unpack("<H", data[28:30])[0]
        ctype = ("indexed" if bitcount <= 8 else "truecolor")
        return ("bmp", width, height, bitcount, ctype)

    def _pnm_info(data):
        clean = re.sub(rb"#[^\n]*", b" ", data)
        parts = clean.split(None, 4)
        if len(parts) < 4 or parts[0] not in (b"P2", b"P3", b"P5", b"P6"):
            return None
        fmt = "pgm" if parts[0] in (b"P2", b"P5") else "ppm"
        try:
            width, height, maxval = (int(parts[1]), int(parts[2]),
                                     int(parts[3]))
        except ValueError:
            return None
        depth = 8 if maxval < 256 else 16
        ctype = "grayscale" if fmt == "pgm" else "truecolor"
        return (fmt, width, height, depth, ctype)

    def _tiff_info(data):
        if len(data) < 8 or data[:2] not in (b"II", b"MM"):
            return None
        bo = "<" if data[:2] == b"II" else ">"

        def u16(off):
            return _struct.unpack(bo + "H", data[off:off + 2])[0]

        def u32(off):
            return _struct.unpack(bo + "I", data[off:off + 4])[0]

        if u16(2) != 42:
            return None
        sizes = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2,
                 9: 4, 10: 8, 11: 4, 12: 8}
        vals = {}
        try:
            off = u32(4)
            for i in range(u16(off)):
                base = off + 2 + 12 * i
                tag, typ, count = u16(base), u16(base + 2), u32(base + 4)
                size = sizes.get(typ, 1) * count
                src = base + 8 if size <= 4 else u32(base + 8)
                if typ == 3:
                    vals[tag] = u16(src)
                elif typ == 4:
                    vals[tag] = u32(src)
                elif typ in (1, 6, 7):
                    vals[tag] = data[src]
        except (_struct.error, IndexError):
            return None
        if 256 not in vals or 257 not in vals:
            return None
        photo = vals.get(262, 1)
        samples = vals.get(277, 1)
        if photo == 3:
            ctype = "indexed"
        elif samples == 1:
            ctype = "grayscale"
        elif samples == 2:
            ctype = "grayscale alpha"
        elif samples == 3:
            ctype = "truecolor"
        else:
            ctype = "truecolor alpha"
        return ("tiff", vals[256], vals[257], vals.get(258, 8), ctype)

    def _jpeg_info(data):
        # Gholam (step 1506): imread learned baseline JPEG, so
        # imfinfo reads its SOF segment too (any SOF type: the
        # metadata is valid even for progressive files imread
        # refuses to decode).
        if len(data) < 4 or data[:2] != b"\xff\xd8":
            return None
        pos = 2
        while pos + 4 <= len(data):
            if data[pos] != 0xFF:
                return None
            marker = data[pos + 1]
            if marker == 0xFF:
                pos += 1
                continue
            if marker in (0xD9, 0xDA):
                return None
            if 0xD0 <= marker <= 0xD7 or marker == 0x01:
                pos += 2
                continue
            seg_len = _struct.unpack_from(">H", data, pos + 2)[0]
            seg = data[pos + 4:pos + 2 + seg_len]
            if seg_len < 2 or len(seg) != seg_len - 2:
                return None
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8,
                                                        0xCC):
                if len(seg) < 6:
                    return None
                depth = seg[0]
                height = _struct.unpack_from(">H", seg, 1)[0]
                width = _struct.unpack_from(">H", seg, 3)[0]
                ncomp = seg[5]
                ctype = ("grayscale" if ncomp == 1 else
                         "truecolor" if ncomp == 3 else "CMYK")
                return ("jpg", width, height, depth, ctype)
            pos += 2 + seg_len
        return None

    def imfinfo(it, a):
        name = "imfinfo"
        if len(a) != 1 or text_of(a[0]) is None:
            err(name, "imfinfo('file')")
        filename = text_of(a[0])
        path = _resolve(it, filename)
        try:
            with open(path, "rb") as fh:
                data = fh.read()
        except OSError:
            err(name, f"{filename!r} یافت نشد")
        info = (_png_info(data) or _bmp_info(data) or _pnm_info(data)
                or _tiff_info(data) or _jpeg_info(data))
        if info is None:
            err(name, "قالب فایل شناخته نشد؛ PNG و BMP و PNM و TIFF و JPEG")
        fmt, width, height, depth, ctype = info
        fields = ["Filename", "Format", "Width", "Height",
                  "BitDepth", "ColorType"]
        row = {"Filename": os.path.abspath(path), "Format": fmt,
               "Width": np.array([[float(width)]]),
               "Height": np.array([[float(height)]]),
               "BitDepth": np.array([[float(depth)]]),
               "ColorType": ctype}
        return StructArray(fields, [[row]])

    # ------------------------------------------------------ vecnorm
    def vecnorm(it, a):
        name = "vecnorm"
        if not 1 <= len(a) <= 3:
            err(name, "vecnorm(A) یا vecnorm(A, p) یا vecnorm(A, p, dim)")
        arr = num_array(name, a[0])
        if np.iscomplexobj(arr):
            work = np.abs(arr)
        else:
            work = np.abs(arr.astype(float)) \
                if arr.dtype.kind not in "fiu" else np.abs(arr)
        p = 2.0
        dim_arg = None
        rest = list(a[1:])
        if rest and text_of(rest[0]) is not None:
            t = text_of(rest[0]).strip().lower()
            if t != "frobenius":
                err(name, "p عدد، Inf، -Inf یا 'frobenius' است")
            if arr.ndim != 2:
                err(name, "'frobenius' فقط برای ماتریس است")
            return np.array([[float(np.sqrt(np.sum(work ** 2)))]])
        if rest:
            pval = unwrap(rest.pop(0))
            if type(pval) is not np.ndarray or pval.size != 1:
                err(name, "p اسکالر است")
            p = float(np.abs(pval.ravel()[0])
                      if np.iscomplexobj(pval) else pval.ravel()[0]) \
                if False else float(pval.ravel()[0])
            if np.isnan(p) and not np.isinf(p):
                err(name, "p نمی‌تواند NaN باشد")
        if rest:
            dval = unwrap(rest.pop(0))
            if type(dval) is not np.ndarray or dval.size != 1:
                err(name, "dim اسکالر است")
            dim_arg = int(dval.ravel()[0])
        if rest:
            err(name, "vecnorm(A, p, dim)")
        if arr.ndim == 0 or arr.size == 0:
            return np.array([[0.0]])
        if dim_arg is None:
            dim = next((i for i, s in enumerate(arr.shape) if s != 1), 0)
        else:
            dim = dim_arg - 1
            if not 0 <= dim < arr.ndim:
                err(name, f"dim میان 1 و {arr.ndim} است")
        if np.isinf(p):
            out = work.max(axis=dim, keepdims=True) if p > 0 \
                else work.min(axis=dim, keepdims=True)
        elif p == 0:
            err(name, "p صفر نیست")
        else:
            total = np.sum(work ** p, axis=dim, keepdims=True)
            out = total ** (1.0 / p) if p > 0 else total ** (1.0 / p)
        return np.asarray(out, dtype=float).reshape(
            [1 if i == dim else s for i, s in enumerate(arr.shape)]
            if arr.ndim > 1 else (1, 1))

    # --------------------------------------------------- sylvester
    def sylvester(it, a):
        name = "sylvester"
        if len(a) != 3:
            err(name, "sylvester(a, b, c)")
        mats = []
        for i, what in enumerate(("a", "b", "c")):
            m = unwrap(a[i])
            if type(m) is not np.ndarray or m.ndim != 2:
                err(name, f"{what} ماتریس است")
            mats.append(m)
        amat, bmat, cmat = mats
        n, m = amat.shape[0], bmat.shape[0]
        if amat.shape[0] != amat.shape[1] or bmat.shape[0] != bmat.shape[1]:
            err(name, "a و b مربعی‌اند")
        if cmat.shape != (n, m):
            err(name, f"c باید {n}x{m} باشد")
        from scipy.linalg import solve_sylvester

        try:
            out = solve_sylvester(amat, bmat, cmat)
        except Exception as exc:
            err(name, f"حل نشد ({exc})")
        return np.asarray(out)

    # ------------------------------------------------- onenormest
    def onenormest(it, a):
        name = "onenormest"
        if len(a) != 1:
            err(name, "onenormest(A)")
        arr = num_array(name, a[0])
        if arr.ndim != 2:
            err(name, "A ماتریس است")
        if arr.size == 0:
            return np.array([[0.0]])
        return np.array([[float(np.abs(arr).sum(axis=0).max())]])

    # ----------------------------------------------- findchangepts
    def _seg_cost(x, method):
        n = len(x)
        if n == 0:
            return 0.0
        if method == "mean":
            d = x - x.mean()
            return float(d @ d)
        if method == "std":
            var = float(np.var(x))
            return n * math.log(max(var, 1e-300))
        # slope / linear: least-squares line per segment
        t = np.arange(n, dtype=float)
        design = np.vstack([t, np.ones(n)]).T
        coef, *_ = np.linalg.lstsq(design, x, rcond=None)
        r = x - design @ coef
        return float(r @ r)

    def findchangepts(it, a):
        name = "findchangepts"
        if not a:
            err(name, "findchangepts(A)")
        arr = num_array(name, a[0])
        if arr.ndim > 2 or np.iscomplexobj(arr):
            err(name, "A بردار حقیقی است")
        x = np.asarray(arr, dtype=float).ravel(order="F")
        method = "mean"
        min_threshold = None
        max_changes = None
        min_distance = 1
        rest = list(a[1:])
        while rest:
            key = text_of(rest.pop(0))
            if key is None or not rest:
                err(name, "گزینه‌ها Name,Value جفتی‌اند")
            key = key.strip().lower()
            val = rest.pop(0)
            if key == "method":
                method = text_of(val)
                if method is None or method.strip().lower() not in (
                        "mean", "std", "slope", "linear", "threshold"):
                    err(name, "Method یکی از 'mean'، 'std'، 'slope'، "
                              "'linear' یا 'threshold' است")
                method = method.strip().lower()
            elif key == "minthreshold":
                min_threshold = float(H["scalar"](val))
            elif key == "maxnumchanges":
                max_changes = int(H["scalar"](val))
            elif key == "mindistance":
                min_distance = int(H["scalar"](val))
            else:
                err(name, f"گزینهٔ {key!r} شناخته نیست")
        if min_distance < 1:
            err(name, "MinDistance دست‌کم 1 است")
        n = len(x)
        if n < 2:
            return np.empty((1, 0))
        if method == "threshold":
            if min_threshold is None:
                d = np.diff(x)
                min_threshold = 3.0 * float(np.std(d)) if n > 2 else 0.0
            hits = [i for i in range(n - 1)
                    if abs(x[i + 1] - x[i]) > min_threshold]
            picked = []
            for i in hits:
                if all(abs(i - j) >= min_distance for j in picked):
                    picked.append(i)
                if max_changes is not None and len(picked) >= max_changes:
                    break
            return np.array([[float(i + 1) for i in picked]]) \
                if picked else np.empty((1, 0))
        if method == "slope":
            method = "linear"
        md = max(2, min_distance) if method == "std" else min_distance
        if method == "std":
            penalty = 2.0 * math.log(max(n, 3))
        else:
            # Noise scale from first differences (MAD), not the
            # global variance: the changes themselves inflate the
            # global estimate enough to hide the second change.
            diffs = np.diff(x)
            mad = float(np.median(np.abs(diffs - np.median(diffs)))) \
                * 1.4826
            sigma2 = mad * mad / 2.0
            if sigma2 == 0.0 and diffs.size:
                kept = np.sort(diffs * diffs)[
                    :max(1, int(0.9 * diffs.size))]
                sigma2 = float(kept.mean()) / 2.0
            penalty = 2.0 * sigma2 * math.log(max(n, 3))
        if min_threshold is not None:
            penalty = min_threshold
        cap = max_changes if max_changes is not None else n
        segments = [(0, n)]
        points = []
        while len(points) < cap:
            best = None
            for lo, hi in segments:
                if hi - lo < 2 * md:
                    continue
                parent = _seg_cost(x[lo:hi], method)
                for k in range(lo + md, hi - md + 1):
                    gain = parent - _seg_cost(x[lo:k], method) \
                        - _seg_cost(x[k:hi], method)
                    if best is None or gain > best[0]:
                        best = (gain, lo, k, hi)
            if best is None or best[0] <= penalty:
                break
            _, lo, k, hi = best
            points.append(k)
            segments.remove((lo, hi))
            segments += [(lo, k), (k, hi)]
        points.sort()
        return np.array([[float(k) for k in points]]) \
            if points else np.empty((1, 0))


    # ------------------------------------------------------ mpoles
    def mpoles(it, a):
        if not 1 <= len(a) <= 2:
            err("mpoles",
                "یک یا دو ورودی می‌خواهد: mpoles(p) یا mpoles(p, tol)")
        v = num_array("mpoles", a[0], "p")
        if v.ndim != 2 or min(v.shape) != 1:
            err("mpoles", "p باید بردار باشد")
        flat = v.ravel()
        is_c = np.iscomplexobj(flat)
        z = flat.astype(complex) if is_c else \
            np.asarray(flat, dtype=float)
        if len(a) == 2:
            tol = float(H["scalar"](a[1]))
            if not np.isfinite(tol) or tol < 0:
                err("mpoles", "tol باید عدد نامنفی باشد")
        else:
            scale = float(np.max(np.abs(z))) if z.size else 1.0
            tol = math.sqrt(np.finfo(float).eps) * max(1.0, scale)
        # group poles within tol of a running cluster mean; the
        # members are replaced by the cluster mean afterwards, so
        # exactly equal poles come back unchanged
        means = []
        counts = []
        assign = []
        for val in z:
            placed = -1
            for ci, mu in enumerate(means):
                if abs(val - mu) <= tol:
                    placed = ci
                    break
            if placed < 0:
                means.append(val)
                counts.append(1)
                assign.append(len(means) - 1)
            else:
                counts[placed] += 1
                means[placed] += (val - means[placed]) / counts[placed]
                assign.append(placed)
        out = np.array([means[c] for c in assign], dtype=z.dtype)
        if is_c and np.all(out.imag == 0):
            out = out.real
        return out.reshape(v.shape)

    # ------------------------------------------- signal one-liners
    def _filter_axis(x):
        # first non-singleton dimension (MATLAB convention)
        if x.ndim == 1 or x.shape[0] > 1 or x.shape[1] == 1:
            return 0
        return 1

    def _apply_fir(name, it, a, kind):
        usages = {
            "lowpass": "lowpass(x, fpass) یا lowpass(x, fpass, fs)",
            "highpass": "highpass(x, fpass) یا highpass(x, fpass, fs)",
            "bandpass": "bandpass(x, [flo fhi]) یا "
                        "bandpass(x, [flo fhi], fs)",
        }
        if len(a) not in (2, 3):
            err(name, "دو یا سه ورودی می‌خواهد: " + usages[kind])
        x = num_array(name, a[0], "X")
        if x.ndim > 2:
            err(name, "X باید بردار یا ماتریس باشد")
        if np.iscomplexobj(x):
            xf = x.astype(complex)
        elif x.dtype == bool or np.issubdtype(x.dtype, np.number):
            xf = x.astype(float)
        else:
            err(name, "X باید عددی باشد")
        fs = float(H["scalar"](a[2])) if len(a) == 3 else 1.0
        if not np.isfinite(fs) or fs <= 0:
            err(name, "Fs باید عدد مثبت باشد")
        fpass = np.asarray(unwrap(a[1]), dtype=float).ravel()
        nyq = fs / 2.0
        if kind == "bandpass":
            if fpass.size != 2 or not (0 < fpass[0] < fpass[1] < nyq):
                err(name, "باند باید 0 < flo < fhi < Fs/2 باشد")
            cutoff = [fpass[0] / nyq, fpass[1] / nyq]
            pass_zero = False  # scipy: bandpass (pass between)
            ref = fpass[1] - fpass[0]
        else:
            if fpass.size != 1 or not (0 < fpass[0] < nyq):
                err(name, "Fpass باید میان 0 و Fs/2 باشد")
            cutoff = fpass[0] / nyq
            pass_zero = kind == "lowpass"
            ref = float(fpass[0])
        axis = _filter_axis(xf)
        n = xf.shape[axis]
        if n < 5:
            err(name, "سیگنال برای فیلتر خیلی کوتاه است")
        from scipy.signal import firwin, filtfilt
        import warnings as _w
        taps = int(math.ceil(8.0 * fs / max(ref, 1e-12 * fs))) + 1
        if taps % 2 == 0:
            taps += 1
        taps = max(5, min(taps, 2001))
        # filtfilt pads by ~3 taps; keep the signal longer
        while taps > 5 and 3 * taps >= n:
            taps -= 2
        with _w.catch_warnings():
            _w.simplefilter("ignore")
            b = firwin(taps, cutoff, pass_zero=pass_zero)
            y = filtfilt(b, [1.0], xf, axis=axis,
                         padlen=min(3 * taps, n - 2))
        return y

    def lowpass(it, a):
        return _apply_fir("lowpass", it, a, "lowpass")

    def highpass(it, a):
        return _apply_fir("highpass", it, a, "highpass")

    def bandpass(it, a):
        return _apply_fir("bandpass", it, a, "bandpass")

    def pspectrum(it, a):
        if not 1 <= len(a) <= 2:
            err("pspectrum",
                "یک یا دو ورودی می‌خواهد: pspectrum(x, fs)")
        x = num_array("pspectrum", a[0], "x")
        if x.ndim > 2:
            err("pspectrum", "x باید بردار یا ماتریس باشد")
        fs = float(H["scalar"](a[1])) if len(a) == 2 else 1.0
        if not np.isfinite(fs) or fs <= 0:
            err("pspectrum", "fs باید عدد مثبت باشد")
        from scipy.signal import welch
        import warnings as _w
        with _w.catch_warnings():
            _w.simplefilter("ignore")
            f, pxx = welch(x, fs=fs, axis=_filter_axis(x))
        if x.ndim == 1 or min(x.shape) == 1:
            pxx = np.asarray(pxx).reshape(-1, 1)
            f = np.asarray(f).reshape(-1, 1)
        return H["multi_out"](it, [pxx, f])

    return {
        "imfinfo": (
            imfinfo,
            "info = imfinfo(file)\n"
            "فرادادهٔ فایل تصویر (PNG/BMP/PNM/TIFF): Filename، "
            "Format، Width، Height، BitDepth و ColorType؛ نام "
            "برهنه در پوشهٔ جاری، مسیر addpath و دادهٔ نمایشی "
            "همراه جست‌وجو می‌شود.\n"
            "مثال: f = [tempdir 'imfinfo_demo.png'];"
            " imwrite(ones(4, 5), f); i = imfinfo(f); s = i.Width",
            (1, 1), "پردازش تصویر"),
        "vecnorm": (
            vecnorm,
            "N = vecnorm(A) یا N = vecnorm(A, p) یا "
            "N = vecnorm(A, p, dim)\n"
            "نرم برداری در امتداد dim (پیش‌فرض: نخستین بعد "
            "ناتکی، با p پیش‌فرض 2)؛ p می‌تواند 1، Inf، -Inf، "
            "عدد متناهی دیگر یا 'frobenius' برای ماتریس باشد.\n"
            "مثال: s = vecnorm([3 4]);",
            (-1, 1), "جبر خطی"),
        "sylvester": (
            sylvester,
            "X = sylvester(a, b, c)\n"
            "حل معادلهٔ ماتریسی a*X + X*b = c با a و b مربعی و "
            "c به اندازهٔ مناسب.\n"
            "مثال: X = sylvester([1 0; 0 2], [1 0; 0 1],"
            " [1 2; 3 4]); s = X(1, 1);",
            (3, 1), "جبر خطی"),
        "onenormest": (
            onenormest,
            "n = onenormest(A)\n"
            "برآورد نرم یک ماتریس؛ برای ماتریس صریح همان مقدار "
            "دقیک (بزرگ‌ترین مجموع ستونی قدرمطلق‌ها) است.\n"
            "مثال: s = onenormest([1 -2; 3 4]);",
            (1, 1), "جبر خطی"),
        "findchangepts": (
            findchangepts,
            "pt = findchangepts(A)\n"
            "نقطه‌های تغییر سیگنال؛ خروجی بردار سطری اندیس‌های "
            "۱مبنایی آخرین نمونهٔ پیش از هر تغییر است (شکست "
            "میان اندیس گزارش‌شده و بعدی است). گزینه‌ها: "
            "'Method' ('mean' پیش‌فرض، 'std'، 'slope'، 'linear'، "
            "'threshold')، 'MinThreshold'، 'MaxNumChanges' و "
            "'MinDistance'.\n"
            "مثال: s = findchangepts([1 1 1 1 10 10 10 10]);",
            (-1, 1), "پردازش سیگنال"),
        "mpoles": (
            mpoles,
            "m = mpoles(p)  یا  m = mpoles(p, tol)\n"
            "قطب‌های نزدیک (در فاصلهٔ tol از میانگین خوشه؛ "
            "پیش‌فرض sqrt(eps) مقیاس‌شده) را گروه‌بندی می‌کند و "
            "هر عضو را با میانگین خوشه‌اش جایگزین می‌کند؛ قطب‌های "
            "دقیقاً برابر بی‌تغییر برمی‌گردند.\n"
            "مثال: m = mpoles([-1; -1; 2]);",
            (-1, 1), "پردازش سیگنال"),
        "lowpass": (
            lowpass,
            "y = lowpass(x, fpass, fs)  یا  y = lowpass(x, fpass)\n"
            "پایین‌گذر FIR (طراحی firwin) با اعمال رفت‌وبرگشتی "
            "filtfilt (فاز صفر)؛ Fs پیش‌فرض 1 و تقریب مستند از "
            "طرح اکویی‌ریپل متلب است.\n"
            "مثال: y = lowpass(sin(2*pi*10*(0:999)/1000), 20, 1000);",
            (-1, 1), "پردازش سیگنال"),
        "highpass": (
            highpass,
            "y = highpass(x, fpass, fs)  یا  y = highpass(x, fpass)\n"
            "بالاگذر FIR (طراحی firwin) با اعمال رفت‌وبرگشتی "
            "filtfilt (فاز صفر)؛ Fs پیش‌فرض 1 و تقریب مستند از "
            "طرح اکویی‌ریپل متلب است.\n"
            "مثال: y = highpass(sin(2*pi*100*(0:999)/1000), 20, 1000);",
            (-1, 1), "پردازش سیگنال"),
        "bandpass": (
            bandpass,
            "y = bandpass(x, [flo fhi], fs)  یا  "
            "y = bandpass(x, [flo fhi])\n"
            "میان‌گذر FIR (طراحی firwin) با اعمال رفت‌وبرگشتی "
            "filtfilt (فاز صفر)؛ Fs پیش‌فرض 1 و تقریب مستند از "
            "طرح اکویی‌ریپل متلب است.\n"
            "مثال: x = sin(2*pi*0.1*(1:400)); "
            "y = bandpass(x, [0.05 0.2], 1);",
            (-1, 1), "پردازش سیگنال"),
        "pspectrum": (
            pspectrum,
            "pxx = pspectrum(x, fs)  یا  [pxx, f] = pspectrum(x, fs)\n"
            "چگالی طیف توان با روش Welch؛ خروجی تکی pxx است و با "
            "دو خروجی f ستونی فرکانس‌هاست (Fs پیش‌فرض 1).\n"
            "مثال: [pxx, f] = pspectrum(sin(2*pi*0.1*(1:256)), 1);",
            (-1, 2), "پردازش سیگنال"),
    }
