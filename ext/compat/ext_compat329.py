"""Plan-2 step 329 (Lane 1): image defects D1-D11 from
fuzz326-fa.md (77142 mismatches / 787861 elements after
ext_fuzz326).  Every form already exact delegates to the
captured original; witnesses are the documented MathWorks
contracts catalogued there, checked against closed forms and
scipy.ndimage references in test_compat329.py.

D1  Integer image classes rescale and saturate: im2double /
    im2single normalise by the class range, im2uint8 /
    im2uint16 / im2int16 rescale between classes,
    imcomplement / imadd / imsubtract / immultiply /
    imabsdiff saturate in the integer class, rgb2gray keeps
    the class, and stretchlim / imadjust / imnoise work on
    the normalised image and map back.
D2  edge on a constant image returns no edges for every
    method (the automatic threshold no longer captures the
    whole image at gradient maximum zero), and the
    documented 'approxcanny' method is accepted as a
    Sobel-magnitude two-threshold hysteresis approximation
    (step localisation is the witness; the exact MathWorks
    approximate algorithm is not claimed).
D3  fspecial 'gaussian'/'log' with an even size centres the
    kernel between pixels; 'unsharp' alpha is the closed
    interval [0, 1].
D4  strel gains 'cube', 'cuboid', 'sphere' and the matrix
    form strel(nhood); disk n in {4, 6, 8} (default 4) is
    honoured as a polygonal approximation to the disk
    (r=5, n=4: 69 neighbours in 9x9, as in the MathWorks
    decomposition example) instead of silently returning
    the exact n=0 disk.  The exact periodic-line
    decomposition sequence is not claimed.
D5  imresize gains the documented kernel names 'box',
    'triangle', 'linear', 'lanczos2', 'lanczos3' on the
    separable kernel-weighting machine, and antialiasing
    is on by default when shrinking (nearest excepted).
D6  imrotate defaults to 'nearest' as documented and
    gains 'bicubic' (Catmull-Rom separable sampling on
    the same loose/crop geometry).
D7  imtranslate accepts the positional method form and
    'cubic' sampling.
D8  REJECTED, not implemented: the catalogue claimed the
    default imwarp view must grow to include the origin,
    but MathWorks documents the opposite -- the output is
    just large enough to contain the transformed image
    and RB carries the shifted limits, so a pure
    translation keeps its size.  The original already
    does this; test_compat329 pins it as preserved.
D9  medfilt2 accepts even neighbourhoods (median is the
    mean of the two middle values, window anchored as in
    the fuzz reference) and the 'indexed' padding form.
D10 checkerboard() takes the documented defaults
    (tile 10, 8x8 tiles, 80x80, top-left white).
D11 strel('square', even), strel('disk', r, n not in
    {0,4,6,8}), wiener2 with negative noise and imboxfilt
    with an even filter size are rejected with EvalError
    instead of being accepted or leaking a raw error.

No new builtin names; mr.py untouched (ext_compat modules
load after ext_phase/ext_fuzz and may override).
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    import math

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def arr(v):
        if text_of(v) is not None:
            return None
        try:
            a = H["as_array"](v)
        except EvalError:
            return None
        return a if isinstance(a, np.ndarray) else None

    def raw_arr(v):
        return v if isinstance(v, np.ndarray) else arr(v)

    def is_int(v):
        a = raw_arr(v)
        return a is not None and a.dtype.kind in "iu"

    def class_range(dtype):
        info = np.iinfo(dtype)
        return float(info.min), float(info.max)

    def normalised(a):
        lo, hi = class_range(a.dtype)
        return (a.astype(float) - lo) / (hi - lo)

    def to_class(vals, dtype):
        lo, hi = class_range(dtype)
        v = np.asarray(vals, dtype=float)
        v = np.sign(v) * np.floor(np.abs(v) + 0.5)
        return np.clip(v, lo, hi).astype(dtype)

    def scalar(v):
        a = arr(v)
        if a is None or a.size != 1 or np.iscomplexobj(a):
            return None
        return float(np.real(a.ravel()[0]))

    def delegate(name, it, a):
        return ORIG[name](it, list(a))

    # ------------------------------------------------------ D1
    def make_convert(name, fn):
        def convert(it, a):
            a = list(a)
            if len(a) == 1 and is_int(a[0]):
                return fn(raw_arr(a[0]))
            return delegate(name, it, a)
        return convert

    im2double = make_convert("im2double", normalised)
    im2single = make_convert(
        "im2single", lambda a: normalised(a).astype(np.float32))
    im2uint8 = make_convert(
        "im2uint8",
        lambda a: to_class(normalised(a) * 255, np.uint8))
    im2uint16 = make_convert(
        "im2uint16",
        lambda a: to_class(normalised(a) * 65535, np.uint16))
    # documented (step 1350): [0,1] -> [-32768,32767], the
    # full int16 range; the step-258 house convention
    # [0,1] -> [0,32767] broke the im2double round trip
    im2int16 = make_convert(
        "im2int16",
        lambda a: to_class(normalised(a) * 65535 - 32768,
                           np.int16))

    def imcomplement(it, a):
        a = list(a)
        if len(a) == 1 and is_int(a[0]):
            x = raw_arr(a[0])
            lo, hi = class_range(x.dtype)
            return (lo + hi - x.astype(np.int64)).astype(x.dtype)
        return delegate("imcomplement", it, a)

    _CLASSES = {"uint8": np.uint8, "uint16": np.uint16,
                "uint32": np.uint32, "int8": np.int8,
                "int16": np.int16, "int32": np.int32}

    def make_arith(name, op):
        def arith(it, a):
            a = list(a)
            if len(a) not in (2, 3):
                return delegate(name, it, a)
            out_dtype = None
            if len(a) == 3:
                t = text_of(a[2])
                if t is None or t.strip().lower() not in _CLASSES:
                    return delegate(name, it, a)
                out_dtype = _CLASSES[t.strip().lower()]
            ints = [raw_arr(v) for v in a[:2] if is_int(v)]
            if not ints:
                return delegate(name, it, a)
            if len(ints) == 2 and ints[0].dtype != ints[1].dtype \
                    and out_dtype is None:
                return delegate(name, it, a)
            # a nonscalar float operand with an integer image
            # keeps the original behaviour
            for v in a[:2]:
                x = arr(v)
                if x is None or (not is_int(v) and x.size > 1):
                    return delegate(name, it, a)
            dtype = out_dtype or ints[0].dtype
            try:
                vals = op(arr(a[0]).astype(float),
                          arr(a[1]).astype(float))
            except ValueError:
                return delegate(name, it, a)
            return to_class(vals, dtype)
        return arith

    imadd = make_arith("imadd", lambda x, y: x + y)
    imsubtract = make_arith("imsubtract", lambda x, y: x - y)
    immultiply = make_arith("immultiply", lambda x, y: x * y)
    imabsdiff = make_arith("imabsdiff",
                           lambda x, y: np.abs(x - y))

    def rgb2gray(it, a):
        a = list(a)
        if len(a) == 1 and is_int(a[0]):
            x = raw_arr(a[0])
            w = np.array([0.2989, 0.5870, 0.1140])
            if x.ndim == 3 and x.shape[2] == 3:
                return to_class(x.astype(float) @ w, x.dtype)
            if x.ndim == 2 and x.shape[1] == 3:
                g = to_class(x.astype(float) @ w, x.dtype)
                return np.tile(g[:, None], 3)
        return delegate("rgb2gray", it, a)

    def stretchlim(it, a):
        a = list(a)
        if a and is_int(a[0]):
            return delegate(
                "stretchlim", it,
                [normalised(raw_arr(a[0]))] + a[1:])
        return delegate("stretchlim", it, a)

    def make_normalised_roundtrip(name):
        def wrapped(it, a):
            a = list(a)
            if a and is_int(a[0]):
                x = raw_arr(a[0])
                lo, hi = class_range(x.dtype)
                out = delegate(name, it, [normalised(x)] + a[1:])
                out = np.asarray(out, dtype=float)
                return to_class(lo + out * (hi - lo), x.dtype)
            return delegate(name, it, a)
        return wrapped

    imadjust = make_normalised_roundtrip("imadjust")
    imnoise = make_normalised_roundtrip("imnoise")

    # ------------------------------------------------------ D2
    _EDGE_METHODS = ("sobel", "prewitt", "roberts", "canny",
                     "log", "zerocross", "approxcanny")

    def edge(it, a):
        a = list(a)
        if not a:
            return delegate("edge", it, a)
        method = "sobel"
        if len(a) > 1:
            t = text_of(a[1])
            if t is None:
                return delegate("edge", it, a)
            method = t.strip().lower()
            if method not in _EDGE_METHODS:
                err("edge", "روش یکی از 'sobel' و 'prewitt' و "
                            "'roberts' و 'canny' و 'log' و "
                            "'zerocross' و 'approxcanny' است")
        img = arr(a[0])
        if img is not None and img.size and img.ndim == 2 \
                and not np.iscomplexobj(img) \
                and np.all(np.isfinite(img)) \
                and np.all(img == img.ravel()[0]):
            # validate threshold/sigma before answering, so an
            # invalid call still errors
            thresh = None
            if len(a) > 2:
                tarr = arr(a[2])
                if tarr is not None and tarr.size:
                    if tarr.size > 2 or np.iscomplexobj(tarr) \
                            or not np.all(np.isfinite(tarr)) \
                            or np.any(tarr < 0) \
                            or np.any(tarr > 1):
                        err("edge", "آستانه میان 0 و 1 است")
                    thresh = tarr.astype(float).reshape(1, -1)
            if len(a) > 3:
                sigma = scalar(a[3])
                if sigma is None or sigma <= 0:
                    err("edge", "sigma مثبت است")
            bw = np.zeros(img.shape, dtype=bool)
            if thresh is None:
                thresh = np.array([[0.04, 0.10]]) \
                    if method in ("canny", "approxcanny") \
                    else np.array([[0.1]])
            return multi_out(it, [bw, thresh])
        if method == "approxcanny":
            return approxcanny(it, a)
        return delegate("edge", it, a)

    def approxcanny(it, a):
        # Approximate Canny: Sobel gradient magnitude with
        # two-threshold hysteresis, thresholds as fractions
        # of the maximum magnitude (house edge convention).
        img = arr(a[0])
        if img is None or img.ndim != 2 or img.size == 0 \
                or np.iscomplexobj(img):
            return delegate("edge", it, [a[0], "canny"] + a[2:])
        low, high = 0.04, 0.10
        if len(a) > 2:
            tarr = arr(a[2])
            if tarr is not None and tarr.size:
                vals = [float(v) for v in tarr.ravel()]
                if len(vals) > 2 or any(
                        v < 0 or v > 1 for v in vals):
                    err("edge", "آستانه میان 0 و 1 است")
                if len(vals) == 1:
                    high, low = vals[0], 0.4 * vals[0]
                else:
                    low, high = vals
                    if low > high:
                        err("edge", "آستانهٔ پایین از بالا "
                                    "بزرگ‌تر نیست")
        x = img.astype(float)
        if len(a) > 3:
            sigma = scalar(a[3])
            if sigma is None or sigma <= 0:
                err("edge", "sigma مثبت است")
            radius = max(1, int(math.ceil(3 * sigma)))
            t = np.arange(-radius, radius + 1, dtype=float)
            k = np.exp(-t ** 2 / (2 * sigma ** 2))
            k /= k.sum()
            for ax in (0, 1):
                pad = [(0, 0), (0, 0)]
                pad[ax] = (radius, radius)
                p = np.pad(x, pad, mode="edge")
                x = np.apply_along_axis(
                    lambda v: np.convolve(v, k, mode="valid"),
                    ax, p)
        p = np.pad(x, 1, mode="edge")
        gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]
              - p[:-2, :-2] - 2 * p[1:-1, :-2] - p[2:, :-2])
        gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]
              - p[:-2, :-2] - 2 * p[:-2, 1:-1] - p[:-2, 2:])
        mag = np.hypot(gx, gy)
        peak = mag.max()
        if peak == 0:
            bw = np.zeros(img.shape, dtype=bool)
        else:
            strong = mag > high * peak
            weak = mag > low * peak
            bw = strong.copy()
            frontier = strong.copy()
            while frontier.any():
                grown = np.zeros_like(bw)
                grown[1:, :] |= frontier[:-1, :]
                grown[:-1, :] |= frontier[1:, :]
                grown[:, 1:] |= frontier[:, :-1]
                grown[:, :-1] |= frontier[:, 1:]
                grown[1:, 1:] |= frontier[:-1, :-1]
                grown[1:, :-1] |= frontier[:-1, 1:]
                grown[:-1, 1:] |= frontier[1:, :-1]
                grown[:-1, :-1] |= frontier[1:, 1:]
                frontier = grown & weak & ~bw
                bw |= frontier
        return multi_out(
            it, [bw, np.array([[low, high]], dtype=float)])

    # ------------------------------------------------------ D3
    def fspecial(it, a):
        a = list(a)
        if not a:
            return delegate("fspecial", it, a)
        kind = (text_of(a[0]) or "").strip().lower()
        if kind in ("gaussian", "log") and len(a) >= 2:
            size = arr(a[1])
            if size is not None and size.size in (1, 2) \
                    and not np.iscomplexobj(size):
                dims = [float(v) for v in size.ravel()]
                if len(dims) == 1:
                    dims = dims * 2
                if all(d == int(d) and d > 0 for d in dims) \
                        and any(int(d) % 2 == 0 for d in dims):
                    sigma = scalar(a[2]) if len(a) > 2 else 0.5
                    if sigma is None or sigma <= 0:
                        return delegate("fspecial", it, a)
                    rows, cols = int(dims[0]), int(dims[1])
                    ys = np.arange(rows) - (rows - 1) / 2.0
                    xs = np.arange(cols) - (cols - 1) / 2.0
                    x, y = np.meshgrid(xs, ys)
                    if kind == "gaussian":
                        h = np.exp(-(x ** 2 + y ** 2)
                                   / (2 * sigma ** 2))
                        h[h < np.finfo(float).eps * h.max()] = 0
                        return h / h.sum()
                    arg = (x ** 2 + y ** 2) / (2 * sigma ** 2)
                    h = -np.exp(-arg) * (1 - arg) \
                        / (np.pi * sigma ** 4)
                    h[np.exp(-arg) < np.finfo(float).eps] = 0
                    return h - h.sum() / h.size
        if kind == "unsharp" and len(a) == 2:
            alpha = scalar(a[1])
            if alpha is not None and alpha in (0.0, 1.0):
                return (1.0 / (alpha + 1)) * np.array(
                    [[-alpha, alpha - 1, -alpha],
                     [alpha - 1, alpha + 5, alpha - 1],
                     [-alpha, alpha - 1, -alpha]])
        return delegate("fspecial", it, a)

    # ------------------------------------------------- D4 + D11
    def se_struct(nhood, dim):
        return StructArray(
            ["Neighborhood", "Dimensionality", "Decomposition"],
            [[{"Neighborhood": np.asarray(nhood, dtype=bool),
               "Dimensionality": np.array([[float(dim)]]),
               "Decomposition": np.zeros((0, 0))}]])

    def positive_ints(v, count):
        a = arr(v)
        if a is None or a.size != count or np.iscomplexobj(a):
            return None
        vals = [float(t) for t in a.ravel()]
        if any(t != int(t) or t <= 0 for t in vals):
            return None
        return [int(t) for t in vals]

    def disk_approx(r, n):
        if r == 0:
            return np.ones((1, 1), dtype=bool)
        apothem = r * math.cos(math.pi / (2 * n))
        ys, xs = np.mgrid[-r:r + 1, -r:r + 1]
        mask = np.ones(xs.shape, dtype=bool)
        for k in range(n):
            theta = k * math.pi / n
            mask &= np.abs(xs * math.cos(theta)
                           + ys * math.sin(theta)) \
                <= apothem + 1e-9
        rows = np.where(mask.any(axis=1))[0]
        cols = np.where(mask.any(axis=0))[0]
        return mask[rows[0]:rows[-1] + 1,
                    cols[0]:cols[-1] + 1]

    def strel(it, a):
        a = list(a)
        if not a:
            return delegate("strel", it, a)
        shape = text_of(a[0])
        if shape is None:
            # documented matrix form strel(nhood)
            if arr(a[0]) is not None:
                return delegate("strel", it, ["arbitrary"] + a)
            return delegate("strel", it, a)
        shape = shape.strip().lower()
        if shape == "square" and len(a) == 2:
            w = scalar(a[1])
            if w is not None and w == int(w) and w > 0 \
                    and int(w) % 2 == 0:
                err("strel", "پهنای 'square' عدد صحیح فرد "
                             "مثبت است")
            return delegate("strel", it, a)
        if shape == "disk" and len(a) in (2, 3):
            r = scalar(a[1])
            n = scalar(a[2]) if len(a) == 3 else 4.0
            if n is None or n not in (0.0, 4.0, 6.0, 8.0):
                err("strel", "n در strel('disk', r, n) یکی از "
                             "0 و 4 و 6 و 8 است")
            if r is None or r != int(r) or r < 0:
                return delegate("strel", it, a)
            if n == 0:
                return delegate("strel", it, a)
            return se_struct(disk_approx(int(r), int(n)), 2)
        if shape == "cube" and len(a) == 2:
            w = positive_ints(a[1], 1)
            if w is None:
                err("strel", "پهنای 'cube' عدد صحیح مثبت است")
            return se_struct(np.ones((w[0], w[0], w[0]), bool), 3)
        if shape == "cuboid" and len(a) == 2:
            dims = positive_ints(a[1], 3)
            if dims is None:
                err("strel", "'cuboid' اندازهٔ [m n p] صحیح "
                             "مثبت می‌خواهد")
            return se_struct(np.ones(tuple(dims), bool), 3)
        if shape == "sphere" and len(a) == 2:
            r = scalar(a[1])
            if r is None or r != int(r) or r < 0:
                err("strel", "شعاع 'sphere' عدد صحیح "
                             "نامنفی است")
            r = int(r)
            zz, yy, xx = np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1]
            return se_struct(xx ** 2 + yy ** 2 + zz ** 2
                             <= r * r, 3)
        return delegate("strel", it, a)

    def getnhood(it, a):
        a = list(a)
        if len(a) == 1 and isinstance(a[0], StructArray) \
                and "Neighborhood" in a[0].fields:
            nhood = a[0].data[0][0]["Neighborhood"]
            if isinstance(nhood, np.ndarray) and nhood.ndim == 3:
                return nhood
        return delegate("getnhood", it, a)

    # ------------------------------------------------------ D5
    _RESIZE_KERNELS = ("bilinear", "linear", "triangle",
                       "bicubic", "cubic", "box",
                       "lanczos2", "lanczos3")

    def kernel_weights(u, scale, method, aa):
        if method in ("bilinear", "linear", "triangle"):
            width = 1.0
            kern = lambda t: np.maximum(0, 1 - np.abs(t))  # noqa: E731
        elif method in ("bicubic", "cubic"):
            width = 2.0

            def kern(t):
                c = -0.5
                t = np.abs(t)
                return np.where(
                    t <= 1,
                    (c + 2) * t ** 3 - (c + 3) * t ** 2 + 1,
                    np.where(t < 2,
                             c * t ** 3 - 5 * c * t ** 2
                             + 8 * c * t - 4 * c, 0))
        elif method == "box":
            width = 0.5
            kern = lambda t: (np.abs(t) < 0.5).astype(float) \
                + 0.5 * (np.abs(t) == 0.5)  # noqa: E731
        else:
            width = 2.0 if method == "lanczos2" else 3.0

            def kern(t, w=width):
                t = np.asarray(t, float)
                out = np.sinc(t) * np.sinc(t / w)
                out[np.abs(t) >= w] = 0
                return out
        if scale < 1 and aa:
            wdt = width / scale
            idx = np.arange(math.floor(u - wdt) + 1,
                            math.floor(u + wdt) + 1).astype(int)
            w = kern((u - idx) * scale)
        else:
            idx = np.arange(math.floor(u - width) + 1,
                            math.floor(u + width) + 1).astype(int)
            w = kern(u - idx)
        if w.sum() == 0:
            w = np.ones_like(w)
        return idx, w / w.sum()

    def mirror_idx(i, n):
        if n == 1:
            return 0
        p = 2 * n - 2
        j = i % p
        return j if j < n else p - j

    def resize_axis(m, out_n, ax, method, aa):
        in_n = m.shape[ax]
        scale = out_n / in_n
        m = np.moveaxis(m, ax, 0)
        rest = m.shape[1:]
        m2 = m.reshape(in_n, -1)
        out = np.zeros((out_n, m2.shape[1]))
        for j in range(out_n):
            u = (j + 0.5) / scale - 0.5
            idx, w = kernel_weights(u, scale, method, aa)
            ii = np.array([mirror_idx(int(k), in_n) for k in idx])
            out[j] = w @ m2[ii]
        return np.moveaxis(out.reshape((out_n,) + rest), 0, ax)

    def truthy(v):
        a = arr(v)
        if a is not None and a.size == 1:
            return bool(a.ravel()[0])
        t = text_of(v)
        if t is not None:
            return t.strip().lower() in ("true", "on", "yes")
        return None

    def imresize(it, a):
        a = list(a)
        if len(a) < 2:
            return delegate("imresize", it, a)
        img = arr(a[0])
        if img is None or img.ndim not in (2, 3) \
                or img.size == 0 or np.iscomplexobj(img):
            return delegate("imresize", it, a)
        # colormap form imresize(X, map, ...) stays original
        second = arr(a[1])
        if second is not None and second.ndim == 2 \
                and second.shape[1] == 3 and second.shape[0] > 1 \
                and len(a) > 2 and arr(a[2]) is not None:
            return delegate("imresize", it, a)
        method = "bilinear"   # house default, step 258
        aa = True             # documented default
        scale = None
        out_size = None
        rest = a[1:]
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            if t is not None:
                key = t.strip().lower()
                if key in _RESIZE_KERNELS or key == "nearest":
                    method = key
                    i += 1
                elif key in ("method", "antialiasing",
                             "outputsize", "scale") \
                        and i + 1 < len(rest):
                    value = rest[i + 1]
                    if key == "method":
                        mt = text_of(value)
                        if mt is None:
                            return delegate("imresize", it, a)
                        method = mt.strip().lower()
                    elif key == "antialiasing":
                        aa = truthy(value)
                        if aa is None:
                            return delegate("imresize", it, a)
                    elif key == "outputsize":
                        out_size = arr(value)
                    else:
                        scale = scalar(value)
                    i += 2
                else:
                    err("imresize",
                        "روش یکی از 'nearest' و 'bilinear' و "
                        "'bicubic' و 'box' و 'triangle' و "
                        "'linear' و 'cubic' و 'lanczos2' و "
                        "'lanczos3' است")
                continue
            v = arr(rest[i])
            if v is None:
                return delegate("imresize", it, a)
            if v.size == 1:
                scale = float(v.ravel()[0])
            elif v.size == 2:
                out_size = v
            else:
                return delegate("imresize", it, a)
            i += 1
        if method == "nearest":
            return delegate("imresize", it, a)
        if method not in _RESIZE_KERNELS:
            err("imresize", "روش یکی از 'nearest' و 'bilinear' "
                            "و 'bicubic' و 'box' و 'triangle' و "
                            "'linear' و 'cubic' و 'lanczos2' و "
                            "'lanczos3' است")
        rows, cols = img.shape[0], img.shape[1]
        if out_size is not None:
            vals = [float(v) for v in
                    np.asarray(out_size, dtype=float).ravel()]
            if len(vals) != 2:
                return delegate("imresize", it, a)
            if math.isnan(vals[0]) and math.isnan(vals[1]):
                return delegate("imresize", it, a)
            if math.isnan(vals[0]):
                vals[0] = max(1, round(rows * vals[1] / cols))
            if math.isnan(vals[1]):
                vals[1] = max(1, round(cols * vals[0] / rows))
            if any(v != int(v) or v <= 0 for v in vals):
                return delegate("imresize", it, a)
            out_shape = (int(vals[0]), int(vals[1]))
        elif scale is not None:
            if not math.isfinite(scale) or scale <= 0:
                return delegate("imresize", it, a)
            out_shape = (max(1, math.ceil(rows * scale)),
                         max(1, math.ceil(cols * scale)))
        else:
            return delegate("imresize", it, a)
        shrinking = out_shape[0] < rows or out_shape[1] < cols
        if method in ("bilinear", "bicubic", "cubic") \
                and not shrinking:
            # upscale forms were already exact; preserve them
            return delegate("imresize", it, a)
        out = img.astype(float)
        out = resize_axis(out, out_shape[0], 0, method, aa)
        out = resize_axis(out, out_shape[1], 1, method, aa)
        return out

    # ------------------------------------------------- D6 + D7
    def cubic_kern(t):
        c = -0.5
        t = abs(t)
        if t <= 1:
            return (c + 2) * t ** 3 - (c + 3) * t ** 2 + 1
        if t < 2:
            return c * t ** 3 - 5 * c * t ** 2 + 8 * c * t \
                - 4 * c
        return 0.0

    def sample_cubic(img, y, x, fill=0.0):
        h, w = img.shape[0], img.shape[1]
        channels = img.shape[2] if img.ndim == 3 else 1
        acc = np.zeros(channels)
        for ii in range(math.floor(y) - 1, math.floor(y) + 3):
            for jj in range(math.floor(x) - 1,
                            math.floor(x) + 3):
                weight = cubic_kern(y - ii) * cubic_kern(x - jj)
                if 0 <= ii < h and 0 <= jj < w:
                    v = img[ii, jj]
                else:
                    v = fill
                acc = acc + weight * np.asarray(v, dtype=float) \
                    .reshape(channels)
        return acc

    def imrotate(it, a):
        a = list(a)
        if len(a) < 2:
            return delegate("imrotate", it, a)
        texts = [(text_of(v) or "").strip().lower()
                 for v in a[2:]]
        if not texts or texts[0] in ("crop", "loose"):
            # documented default method is nearest
            return delegate("imrotate", it,
                            a[:2] + ["nearest"] + a[2:])
        if texts[0] != "bicubic":
            return delegate("imrotate", it, a)
        img = arr(a[0])
        angle = scalar(a[1])
        bbox = texts[1] if len(texts) > 1 else "loose"
        if img is None or img.ndim != 2 or img.size == 0 \
                or angle is None or bbox not in ("crop", "loose") \
                or len(texts) > 2:
            return delegate("imrotate", it,
                            a[:2] + ["bilinear"] + a[3:])
        if angle % 90 == 0:
            return delegate("imrotate", it,
                            a[:2] + ["nearest"] + a[3:])
        img = img.astype(float)
        th = math.radians(angle)
        h, w = img.shape
        corners = np.array([[0.5, 0.5], [w + 0.5, 0.5],
                            [0.5, h + 0.5], [w + 0.5, h + 0.5]])
        c_in = np.array([(w + 1) / 2.0, (h + 1) / 2.0])
        rot_m = np.array([[math.cos(th), math.sin(th)],
                          [-math.sin(th), math.cos(th)]])
        rot = (corners - c_in) @ rot_m.T + c_in
        ow = int(math.ceil(rot[:, 0].max() - rot[:, 0].min()))
        oh = int(math.ceil(rot[:, 1].max() - rot[:, 1].min()))
        c_out = np.array([(ow + 1) / 2.0, (oh + 1) / 2.0])
        out = np.zeros((oh, ow))
        for i in range(oh):
            for j in range(ow):
                p = np.array([j + 1.0, i + 1.0]) - c_out
                q = rot_m.T @ p + c_in
                out[i, j] = sample_cubic(img, q[1] - 1,
                                         q[0] - 1)[0]
        if bbox == "crop":
            r0 = (oh - h) // 2
            c0 = (ow - w) // 2
            cropped = np.zeros((h, w))
            for i in range(h):
                for j in range(w):
                    li, lj = i + r0, j + c0
                    if 0 <= li < oh and 0 <= lj < ow:
                        cropped[i, j] = out[li, lj]
            return cropped
        return out

    def imtranslate(it, a):
        a = list(a)
        if len(a) < 2:
            return delegate("imtranslate", it, a)
        rest = a[2:]
        method = None
        pairs = []
        if rest and text_of(rest[0]) is not None \
                and (text_of(rest[0]) or "").strip().lower() \
                in ("nearest", "linear", "cubic"):
            method = (text_of(rest[0]) or "").strip().lower()
            rest = rest[1:]
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            if t is None or i + 1 >= len(rest):
                return delegate("imtranslate", it, a)
            key = t.strip().lower()
            if key == "method":
                mt = text_of(rest[i + 1])
                if mt is None:
                    return delegate("imtranslate", it, a)
                method = mt.strip().lower()
            else:
                pairs.append((rest[i], rest[i + 1]))
            i += 2
        if method is not None and method not in (
                "nearest", "linear", "cubic"):
            err("imtranslate", "روش یکی از 'nearest' و "
                               "'linear' و 'cubic' است")
        if method != "cubic":
            if method is None:
                return delegate("imtranslate", it, a)
            rebuilt = a[:2] + ["Method", method]
            for k, v in pairs:
                rebuilt += [k, v]
            return delegate("imtranslate", it, rebuilt)
        img = arr(a[0])
        shift = arr(a[1])
        if img is None or img.ndim not in (2, 3) \
                or shift is None or shift.size != 2:
            return delegate("imtranslate", it, a)
        dx, dy = (float(v) for v in shift.ravel())
        fill = 0.0
        view = "same"
        for k, v in pairs:
            key = (text_of(k) or "").strip().lower()
            if key == "fillvalues":
                fv = arr(v)
                if fv is None:
                    return delegate("imtranslate", it, a)
                fill = fv.astype(float).ravel()
                fill = fill[0] if fill.size == 1 else fill
            elif key == "outputview":
                vt = (text_of(v) or "").strip().lower()
                if vt not in ("same", "full"):
                    return delegate("imtranslate", it, a)
                view = vt
            else:
                return delegate("imtranslate", it, a)
        img = img.astype(float)
        h, w = img.shape[0], img.shape[1]
        if view == "full":
            pad_left = max(0, math.floor(dx))
            pad_top = max(0, math.floor(dy))
            pad_right = max(0, math.ceil(-dx))
            pad_bottom = max(0, math.ceil(-dy))
            oh = h + pad_top + pad_bottom
            ow = w + pad_left + pad_right
            off_x, off_y = -pad_left, -pad_top
        else:
            oh, ow, off_x, off_y = h, w, 0, 0
        channels = img.shape[2] if img.ndim == 3 else 1
        out = np.zeros((oh, ow, channels))
        for i in range(oh):
            for j in range(ow):
                out[i, j] = sample_cubic(
                    img, i + off_y - dy, j + off_x - dx, fill)
        return out[:, :, 0] if img.ndim == 2 else out

    # ------------------------------------------------------ D9
    def medfilt2(it, a):
        a = list(a)
        if not a:
            return delegate("medfilt2", it, a)
        size = (3, 3)
        pad = "zeros"
        rest = a[1:]
        if rest and text_of(rest[0]) is not None:
            pad = (text_of(rest[0]) or "").strip().lower()
            rest = rest[1:]
        elif rest:
            sz = arr(rest[0])
            if sz is None or sz.size not in (1, 2):
                return delegate("medfilt2", it, a)
            vals = [float(v) for v in sz.ravel()]
            if len(vals) == 1:
                vals = vals * 2
            if any(v != int(v) or v <= 0 for v in vals):
                err("medfilt2", "اندازهٔ همسایگی صحیح مثبت "
                                "است، مانند [3 3]")
            size = (int(vals[0]), int(vals[1]))
            rest = rest[1:]
            if rest and text_of(rest[0]) is not None:
                pad = (text_of(rest[0]) or "").strip().lower()
                rest = rest[1:]
        if rest:
            return delegate("medfilt2", it, a)
        if pad not in ("zeros", "symmetric", "replicate",
                       "indexed"):
            err("medfilt2", "پد یکی از 'zeros' و 'symmetric' "
                            "و 'replicate' و 'indexed' است")
        if size[0] % 2 and size[1] % 2 and pad != "indexed":
            return delegate("medfilt2", it, a)
        img = arr(a[0])
        if img is None or img.ndim != 2 or img.size == 0:
            return delegate("medfilt2", it, a)
        m, n = size
        pads = (((m + 1) // 2 - 1, m - (m + 1) // 2),
                ((n + 1) // 2 - 1, n - (n + 1) // 2))
        x = img.astype(float)
        if pad == "zeros":
            p = np.pad(x, pads, mode="constant")
        elif pad == "indexed":
            # documented: ones for double, zeros otherwise
            cval = 1.0 if img.dtype.kind == "f" else 0.0
            p = np.pad(x, pads, mode="constant",
                       constant_values=cval)
        elif pad == "replicate":
            p = np.pad(x, pads, mode="edge")
        else:
            mode = "reflect" if min(x.shape) > 1 else "edge"
            p = np.pad(x, pads, mode=mode)
        windows = np.stack(
            [p[i:i + x.shape[0], j:j + x.shape[1]]
             for i in range(m) for j in range(n)])
        return np.median(windows, axis=0)

    # ----------------------------------------------- D10 + D11
    def checkerboard(it, a):
        a = list(a)
        if not a:
            return delegate("checkerboard", it,
                            [np.array([[10.0]]),
                             np.array([[8.0]]),
                             np.array([[8.0]])])
        return delegate("checkerboard", it, a)

    def wiener2(it, a):
        a = list(a)
        if len(a) >= 3:
            noise = scalar(a[2])
            if noise is not None and noise < 0:
                err("wiener2", "واریانس نویز نامنفی است")
        return delegate("wiener2", it, a)

    def imboxfilt(it, a):
        a = list(a)
        if len(a) >= 2 and text_of(a[1]) is None:
            size = arr(a[1])
            if size is not None and size.size in (1, 2) \
                    and not np.iscomplexobj(size):
                vals = [float(v) for v in size.ravel()]
                if any(v != int(v) or v <= 0 or int(v) % 2 == 0
                       for v in vals):
                    err("imboxfilt", "اندازهٔ پالایه عدد صحیح "
                                     "فرد مثبت است")
        return delegate("imboxfilt", it, a)

    def entry(name, fn, note=None, help_text=None):
        text = help_text if help_text is not None \
            else HELP.get(name, name)
        if note:
            text = text + "\n" + note
        return (fn, text, ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "پردازش تصویر"))

    return {
        "im2double": entry("im2double", im2double, help_text=(
            "I = im2double(A)\n"
            "تصویر را double در [0,1] می‌کند: کلاس صحیح با "
            "بازهٔ کلاسش مقیاس می‌شود (uint8 بر 255 و int16 "
            "با جابه‌جایی 32768 بر 65535)، منطقی 0 و 1 "
            "می‌شود و double دست‌نخورده می‌ماند.\n"
            "مثال: I = im2double(uint8([0 128 255]))")),
        "im2single": entry("im2single", im2single, help_text=(
            "I = im2single(A)\n"
            "تصویر را single در [0,1] می‌کند: کلاس صحیح با "
            "بازهٔ کلاسش مقیاس می‌شود.\n"
            "مثال: I = im2single(uint8([0 255]))")),
        "im2uint8": entry("im2uint8", im2uint8, help_text=(
            "I = im2uint8(A)\n"
            "تصویر را به uint8 می‌برد: double در [0,1] بر "
            "255 مقیاس و کلاس صحیح دیگر از راه بازهٔ "
            "کلاسش بازمقیاس می‌شود، با گردکردن نیم به بالا "
            "و اشباع.\n"
            "مثال: I = im2uint8([0 0.5 1])")),
        "im2uint16": entry("im2uint16", im2uint16, help_text=(
            "I = im2uint16(A)\n"
            "تصویر را به uint16 می‌برد: double در [0,1] بر "
            "65535 مقیاس و کلاس صحیح دیگر از راه بازهٔ "
            "کلاسش بازمقیاس می‌شود، با گردکردن نیم به بالا "
            "و اشباع.\n"
            "مثال: I = im2uint16([0 0.5 1])")),
        "im2int16": entry(
            "im2int16", im2int16,
            "ورودی کلاس صحیح نخست با بازهٔ کلاسش نرمال "
            "می‌شود و سپس به بازهٔ 0 تا 32767 می‌رود."),
        "imcomplement": entry(
            "imcomplement", imcomplement,
            "برای کلاس صحیح مکمل در همان کلاس است: "
            "imcomplement(uint8([0 255])) برابر [255 0] است."),
        "imadd": entry(
            "imadd", imadd,
            "جمع با کلاس صحیح در همان کلاس اشباع می‌شود: "
            "imadd(uint8(200),uint8(100)) برابر 255 است."),
        "imsubtract": entry(
            "imsubtract", imsubtract,
            "تفریق با کلاس صحیح در همان کلاس اشباع می‌شود."),
        "immultiply": entry(
            "immultiply", immultiply,
            "ضرب با کلاس صحیح در همان کلاس اشباع می‌شود."),
        "imabsdiff": entry(
            "imabsdiff", imabsdiff,
            "تفاضل مطلق با کلاس صحیح در همان کلاس می‌ماند."),
        "rgb2gray": entry(
            "rgb2gray", rgb2gray,
            "ورودی uint8 خروجی uint8 گرد‌شده می‌دهد: قرمز "
            "خالص 255 برابر 76 می‌شود."),
        "stretchlim": entry(
            "stretchlim", stretchlim,
            "برای کلاس صحیح حدها در مقیاس [0,1] برمی‌گردند."),
        "imadjust": entry(
            "imadjust", imadjust,
            "ورودی کلاس صحیح در مقیاس [0,1] تنظیم و در "
            "همان کلاس برگردانده می‌شود."),
        "imnoise": entry(
            "imnoise", imnoise,
            "ورودی کلاس صحیح در مقیاس [0,1] نویز می‌گیرد و "
            "در همان کلاس اشباع‌شده برمی‌گردد."),
        "edge": entry("edge", edge, help_text=(
            "[BW, thresh] = edge(I, method, thresh, sigma)\n"
            "تشخیص لبهٔ تصویر خاکستری: method یکی از "
            "'sobel' (پیش‌فرض) و 'prewitt' و 'roberts' و "
            "'canny' و 'approxcanny' و 'log' و 'zerocross' "
            "است. تصویر ثابت هیچ لبه‌ای ندارد. آستانه‌ها "
            "کسرهایی از بیشینهٔ اندازهٔ گرادیان‌اند و "
            "آستانهٔ به‌کاررفته در خروجی دوم برمی‌گردد؛ BW "
            "منطقی است.\n"
            "مثال: BW = edge([zeros(8,4) ones(8,4)], "
            "'approxcanny')")),
        "fspecial": entry(
            "fspecial", fspecial,
            "اندازهٔ زوج 'gaussian' و 'log' میان پیکسل‌ها "
            "مرکز می‌شود و alpha در 'unsharp' بازهٔ بستهٔ "
            "[0,1] است."),
        "strel": entry("strel", strel, help_text=(
            "SE = strel(shape, params)  یا  SE = strel(nhood)\n"
            "عنصر ساختاری ریخت‌شناسی: 'disk' با شعاع r و "
            "n یکی از 0 (دقیق) و 4 (پیش‌فرض) و 6 و 8 "
            "(تقریب چندضلعی)، 'diamond' و 'octagon' و "
            "'square' با پهنای فرد و 'rectangle' و 'line' "
            "و 'pair' و 'arbitrary' و 'cube' و 'cuboid' و "
            "'sphere' سه‌بعدی و فرم ماتریسی strel(nhood). "
            "خروجی ساختاری با فیلد Neighborhood منطقی و "
            "Dimensionality است.\n"
            "مثال: SE = strel('disk', 5, 0)")),
        "getnhood": entry(
            "getnhood", getnhood,
            "همسایگی سه‌بعدی 'cube' و 'sphere' هم برمی‌گردد."),
        "imresize": entry("imresize", imresize, help_text=(
            "J = imresize(I, scale, method, "
            "'Antialiasing', tf)\n"
            "تغییر اندازه با نگاشت مرکز پیکسل: روش "
            "'nearest' یا 'bilinear' (پیش‌فرض تراز) یا "
            "'bicubic' و نام‌های هستهٔ مستند 'box' و "
            "'triangle' و 'linear' و 'cubic' و 'lanczos2' "
            "و 'lanczos3'؛ ضدپلکانی هنگام کوچک‌کردن "
            "پیش‌فرض روشن است (جز nearest) و گزینه‌های "
            "Method و Antialiasing و OutputSize و Scale "
            "هم هست.\n"
            "مثال: J = imresize([1 2 3 4 5 6], 0.5, "
            "'bilinear')")),
        "imrotate": entry("imrotate", imrotate, help_text=(
            "J = imrotate(I, angle, method, 'crop')\n"
            "چرخش پادساعتگرد با روش پیش‌فرض 'nearest' "
            "مستند؛ 'bilinear' و 'bicubic' هم هست. "
            "'loose' پیش‌فرض بوم را بزرگ می‌کند و 'crop' "
            "برش مرکزی به اندازهٔ ورودی است و جای خالی "
            "صفر می‌شود.\n"
            "مثال: J = imrotate([0 1 2; 3 4 5], 90)")),
        "imtranslate": entry(
            "imtranslate", imtranslate,
            "روش جایگاهی هم می‌شود: imtranslate(I,[x y],"
            "'nearest') و روش 'cubic' هم هست."),
        "medfilt2": entry("medfilt2", medfilt2, help_text=(
            "J = medfilt2(I, [m n], padopt)\n"
            "پالایش میانهٔ دوبعدی با همسایگی [m n] "
            "(پیش‌فرض [3 3]، اندازهٔ زوج هم مجاز و میانه "
            "میانگین دو مقدار میانی است)؛ پد 'zeros' "
            "پیش‌فرض و 'symmetric' و 'replicate' و "
            "'indexed' (برای double لایی یک و برای کلاس "
            "صحیح صفر) است.\n"
            "مثال: J = medfilt2([1 2; 3 4], [2 2])")),
        "checkerboard": entry(
            "checkerboard", checkerboard,
            "checkerboard() پیش‌فرض مستند است: کاشی 10، "
            "شبکهٔ 8x8، خروجی 80x80 و گوشهٔ بالا-چپ سفید."),
        "wiener2": entry(
            "wiener2", wiener2,
            "واریانس نویز منفی خطاست."),
        "imboxfilt": entry(
            "imboxfilt", imboxfilt,
            "اندازهٔ پالایه عدد صحیح فرد مثبت است؛ اندازهٔ "
            "زوج خطاست."),
    }
