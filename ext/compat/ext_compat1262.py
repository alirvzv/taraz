# -*- coding: utf-8 -*-
"""گام ۱۲۶۲ — خانوادهٔ پردازش تصویر: بستن رده‌های فازینگ ۱۲۵۷
(لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از اصلاح، همان اسکریپت
fuzz/fuzz1257.py با بذر 12571257: ۳٬۹۹۶ مورد، ۶۶۴ ناهمخوانی در
۱۵ ردهٔ D01 تا D15 و ۹۸ اوراکل‌نامطمئن جدا.

این ماژول در ترتیب الفبایی پیش از مالکان بعدی خانواده
(ext_compat261 و ext_compat329) می‌نشیند؛ پس صورت‌های معیوب با
رهگیری Interpreter.call_named در همین‌جا اصلاح و بقیه به زنجیرهٔ
زیر سپرده می‌شود (الگوی ext_compat1146). نام‌های تازهٔ مستند
به‌صورت builtin واقعی با پیاده‌سازی راستین ثبت می‌شوند.

داوری مستند (MathWorks): graydist زمان زمین‌شناختی خاکستری‌وزن
است و هزینهٔ گام میانگین شدت دو سر گام در وزن چمفر است؛ هستهٔ
دو مکعبی imresize همان کانولوشن مکعبی با a=-0.5 است و در
کوچک‌نمایی ضدپلکانی هسته پهن و شاخص لبه بریده و وزن‌ها
نرمال می‌شوند؛ bwmorph عملیات 'skel' و 'bothat' دارد و
'branchpoints' نقاط شاخهٔ اسکلت است و 'fill' پیکسل منزوی
درونی را پر می‌کند (در bwmorph3 صریحاً ۶-همبند، پس در دوبعدی
۴-همبند و دوگان 'remove' که مستندش ۴-همبند است؛ اوراکل فاز
که هر هشت همسایه را می‌خواست نادرست داوری شد)؛
strel('periodicline',P,V) دارای 2P+1 عضو در kV است و روش‌های
isflat و translate مستندند؛ edge با آستانهٔ خالی [] آستانه را
خودکار می‌گیرد و سیگما پس از آن می‌آید؛ rgb2ind(RGB,Q) حداکثر
Q رنگ و rgb2ind(RGB,tol) کوانتش یکنواخت با حداکثر
(floor(1/tol)+1)^3 رنگ می‌دهد و X برای نقشهٔ تا ۲۵۶ رنگ uint8
و صفرمبناست؛ تصویر شاخصی صحیح‌کلاس صفرمبنا و double یک‌مبناست؛
centerCropWindow2d شیء Rectangle با XLimits و YLimits می‌دهد و
imcrop آن را می‌پذیرد؛ regionprops ویژگی‌های MaxFeretProperties
و MinFeretProperties و Circularity دارد و Circularity از
R2023a با ضریب اصلاح (1-0.5/r_eq)^2 و سقف ۱ حساب می‌شود؛
iradon آرگومان outputSize دارد؛ entropyfilt خروجی double و
لایی symmetric دارد و لایی symmetric بازتاب از مرز با تکرار
پیکسل مرز است؛ bwboundaries مرز بیرونی و مرز حفره‌ها را
می‌کشد. نام bwgeodesic تابع متلب نیست (نام مستند
bwdistgeodesic است) و افزوده نشد؛ exist(name,'file') برای
builtin در قرارداد تراز صفر است و انتظار ۲ فاز اوراکل نادرست
داوری شد.
وابستگی تازه جز numpy نیست.
"""
import heapq
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    TableArray = H["TableArray"]

    import mr as _mr

    _ORIG = {}

    def delegate(it, name, args, requested=1):
        return _ORIG["call_named"](it, name, list(args), requested)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    def arr(v):
        return v if isinstance(v, np.ndarray) else None

    def scalar_of(name, v, what="مقدار"):
        a = arr(v)
        if a is None or a.size != 1:
            err(name, f"{what} باید اسکالر عددی باشد")
        return float(a.ravel()[0])

    def cast_to(result, dtype):
        a = arr(result)
        if a is None or dtype is None:
            return result
        if a.dtype == dtype:
            return a
        if dtype == bool:
            return np.asarray(a) != 0
        if np.issubdtype(dtype, np.integer):
            x = np.asarray(a, dtype=float)
            x = np.sign(x) * np.floor(np.abs(x) + 0.5)
            info = np.iinfo(dtype)
            return np.clip(x, info.min, info.max).astype(dtype)
        if dtype == np.float32:
            return np.asarray(a, dtype=float).astype(np.float32)
        if dtype in (float, np.float64):
            return np.asarray(a, dtype=float)
        return a

    def fields_of(v):
        if isinstance(v, StructArray) and v.size == 1 \
                and v.data and v.data[0]:
            row = v.data[0][0]
            if isinstance(row, dict):
                return row
        return None

    def struct_elems(v):
        if not isinstance(v, StructArray):
            return None
        return [d for row in v.data for d in row
                if isinstance(d, dict)]

    def is_strel(v):
        d = fields_of(v)
        return d is not None and "Neighborhood" in d

    def make_strel(nhood, height=None):
        nh = np.asarray(nhood) != 0
        d = {"Neighborhood": nh,
             "Dimensionality": sc(nh.ndim),
             "Decomposition": np.zeros((0, 0))}
        if height is not None:
            d["Height"] = np.asarray(height, dtype=float)
        return StructArray(list(d), [[d]])

    def name_values(args, start=0):
        out = {}
        i = start
        while i + 1 < len(args):
            t = text_of(args[i])
            if t is None:
                break
            out[t.lower()] = args[i + 1]
            i += 2
        return out

    def label_components(bw, conn=8):
        """Component labels in bwlabel order (column-major first
        occurrence); conn 4/8 in 2-D.  Returns (labels, count)."""
        B = np.asarray(bw) != 0
        if B.ndim != 2:
            err("bwlabel", "ورودی دوبعدی است")
        offs = [(-1, 0), (0, -1)] if conn == 4 else \
            [(-1, -1), (-1, 0), (1, -1), (0, -1)]
        parent = [0]

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x, y):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[max(rx, ry)] = min(rx, ry)

        lab = np.zeros(B.shape, dtype=int)
        for c in range(B.shape[1]):
            for r in range(B.shape[0]):
                if not B[r, c]:
                    continue
                seen = []
                for dr, dc in offs:
                    q = (r + dr, c + dc)
                    if 0 <= q[0] < B.shape[0] \
                            and 0 <= q[1] < B.shape[1] and lab[q]:
                        seen.append(lab[q])
                if seen:
                    lab[r, c] = min(seen)
                    for s in seen:
                        union(seen[0], s)
                else:
                    parent.append(len(parent))
                    lab[r, c] = len(parent) - 1
        remap = {}
        out = np.zeros(B.shape, dtype=float)
        for c in range(B.shape[1]):
            for r in range(B.shape[0]):
                if lab[r, c]:
                    root = find(lab[r, c])
                    if root not in remap:
                        remap[root] = len(remap) + 1
                    out[r, c] = remap[root]
        return out, len(remap)

    def pad_image(A, pr, pc, mode, value=0.0):
        A = np.asarray(A)
        pads = [(pr, pr), (pc, pc)] + [(0, 0)] * (A.ndim - 2)
        if mode == "replicate":
            return np.pad(A, pads, mode="edge")
        if mode == "symmetric":
            # mirror across the border: border pixel repeated
            return np.pad(A, pads, mode="symmetric")
        if mode == "circular":
            return np.pad(A, pads, mode="wrap")
        return np.pad(A, pads, constant_values=value)

    # ------------------------------------------------------ D01 graydist
    def h_graydist(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None:
            return None
        I = np.asarray(args[0], dtype=float)
        if I.ndim != 2:
            err("graydist", "I دوبعدی است")
        m, n = I.shape
        rest = list(args[1:])
        method = "chessboard"
        if rest and text_of(rest[-1]) is not None:
            method = text_of(rest[-1]).lower()
            rest = rest[:-1]
        if method not in ("chessboard", "cityblock",
                          "quasi-euclidean"):
            err("graydist", f"روش ناشناخته: {method!r}")
        seeds = []
        if len(rest) == 1 and arr(rest[0]) is not None:
            a = arr(rest[0])
            if a.shape == I.shape and a.dtype == bool:
                seeds = [(int(r), int(c))
                         for r, c in np.argwhere(a)]
            elif a.shape == I.shape and set(
                    np.unique(a).tolist()) <= {0.0, 1.0} \
                    and a.size > 1:
                # a same-size 0/1 mask (documented mask form)
                seeds = [(int(r), int(c))
                         for r, c in np.argwhere(a != 0)]
            else:
                for v in np.asarray(a, float).ravel():
                    idx = int(v) - 1
                    if 0 <= idx < m * n:
                        seeds.append((idx % m, idx // m))
        elif len(rest) == 2 and arr(rest[0]) is not None \
                and arr(rest[1]) is not None:
            cols = np.asarray(rest[0], float).ravel()
            rows = np.asarray(rest[1], float).ravel()
            seeds = [(int(r) - 1, int(c) - 1)
                     for c, r in zip(cols, rows)]
        else:
            return None
        if method == "cityblock":
            steps = [(-1, 0, 1.0), (1, 0, 1.0),
                     (0, -1, 1.0), (0, 1, 1.0)]
        elif method == "quasi-euclidean":
            steps = [(dr, dc, math.hypot(dr, dc))
                     for dr in (-1, 0, 1) for dc in (-1, 0, 1)
                     if dr or dc]
        else:
            steps = [(dr, dc, 1.0)
                     for dr in (-1, 0, 1) for dc in (-1, 0, 1)
                     if dr or dc]
        dist = np.full((m, n), np.inf)
        heap = []
        for r, c in seeds:
            if 0 <= r < m and 0 <= c < n and dist[r, c] > 0:
                dist[r, c] = 0.0
                heapq.heappush(heap, (0.0, r, c))
        while heap:
            d, r, c = heapq.heappop(heap)
            if d > dist[r, c]:
                continue
            for dr, dc, cham in steps:
                r2, c2 = r + dr, c + dc
                if 0 <= r2 < m and 0 <= c2 < n:
                    nd = d + 0.5 * (I[r, c] + I[r2, c2]) * cham
                    if nd < dist[r2, c2] - 1e-12:
                        dist[r2, c2] = nd
                        heapq.heappush(heap, (nd, r2, c2))
        if arr(args[0]).dtype != np.float64:
            dist = dist.astype(np.float32)
        return dist

    # ------------------------------------------------------ D02 imresize
    def _kernel(name):
        if name in ("bilinear", "triangle", "linear"):
            return (lambda x: np.maximum(0.0, 1.0 - np.abs(x))), 1.0
        if name == "box":
            return (lambda x: (np.abs(x) < 0.5).astype(float)), 0.5
        if name in ("bicubic", "cubic"):
            def cubic(x):
                a = -0.5
                x = np.abs(x)
                return np.where(
                    x <= 1,
                    (a + 2) * x ** 3 - (a + 3) * x ** 2 + 1,
                    np.where(x < 2,
                             a * x ** 3 - 5 * a * x ** 2
                             + 8 * a * x - 4 * a, 0.0))
            return cubic, 2.0
        if name in ("lanczos2", "lanczos3"):
            a = 2.0 if name == "lanczos2" else 3.0
            return (lambda x, a=a: np.where(
                np.abs(x) < a, np.sinc(x) * np.sinc(x / a),
                0.0)), a
        return None, None

    def _resize_weights(n_in, n_out, kernel, support, antialias):
        scale = n_out / n_in
        W = np.zeros((n_out, n_in))
        for i in range(n_out):
            u = (i + 0.5) / scale - 0.5
            if scale < 1 and antialias:
                width = support / scale
                js = np.arange(math.floor(u - width),
                               math.ceil(u + width) + 1)
                w = kernel((js - u) * scale)
            else:
                width = support
                js = np.arange(math.floor(u - width),
                               math.ceil(u + width) + 1)
                w = kernel(js - u)
            keep = w != 0
            js, w = js[keep], w[keep]
            if len(js) == 0:
                js = np.array([math.ceil(u)])
                w = np.array([1.0])
            for j, wj in zip(js, w):
                W[i, min(max(int(j), 0), n_in - 1)] += wj
            s = W[i].sum()
            if s != 0:
                W[i] /= s
        return W

    def h_imresize(it, args, requested):
        if not args or arr(args[0]) is None:
            return None
        A = arr(args[0])
        if A.ndim not in (2, 3) or A.dtype == bool:
            return None
        rest = list(args[1:])
        # indexed form imresize(X,map,...) keeps its owner
        if rest and arr(rest[0]) is not None \
                and arr(rest[0]).ndim == 2 \
                and arr(rest[0]).shape[1] == 3 \
                and arr(rest[0]).size > 3 \
                and len(rest) > 1 and text_of(rest[0]) is None \
                and arr(rest[1]) is not None:
            return None
        out_shape = None
        method = "bicubic"
        antialias = True
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            if t is not None:
                tl = t.lower()
                if tl in ("nearest", "bilinear", "bicubic", "box",
                           "triangle", "linear", "cubic",
                           "lanczos2", "lanczos3"):
                    method = tl
                    i += 1
                elif tl == "antialiasing" and i + 1 < len(rest):
                    v = arr(rest[i + 1])
                    antialias = bool(v.ravel()[0]) \
                        if v is not None and v.size else True
                    i += 2
                elif tl == "outputsize" and i + 1 < len(rest) \
                        and arr(rest[i + 1]) is not None:
                    v = np.asarray(rest[i + 1], float).ravel()
                    if v.size >= 2:
                        out_shape = (int(v[0]), int(v[1]))
                    i += 2
                elif tl == "method" and i + 1 < len(rest):
                    mt = text_of(rest[i + 1])
                    if mt is None:
                        return None
                    method = mt.lower()
                    i += 2
                else:
                    return None
            elif arr(rest[i]) is not None:
                v = np.asarray(rest[i], float).ravel()
                if v.size == 1:
                    out_shape = (
                        max(1, int(math.ceil(A.shape[0] * v[0]))),
                        max(1, int(math.ceil(A.shape[1] * v[0]))))
                elif v.size >= 2:
                    rows, cols = v[0], v[1]
                    if np.isnan(rows) and np.isnan(cols):
                        return None
                    if np.isnan(rows):
                        rows = round(A.shape[0] * cols / A.shape[1])
                    if np.isnan(cols):
                        cols = round(A.shape[1] * rows / A.shape[0])
                    out_shape = (int(rows), int(cols))
                else:
                    return None
                i += 1
            else:
                return None
        if out_shape is None or method == "nearest":
            return None
        kernel, support = _kernel(method)
        if kernel is None:
            return None
        Wr = _resize_weights(A.shape[0], out_shape[0], kernel,
                             support, antialias)
        Wc = _resize_weights(A.shape[1], out_shape[1], kernel,
                             support, antialias)
        X = np.asarray(A, dtype=float)
        if X.ndim == 2:
            out = Wr @ X @ Wc.T
        else:
            out = np.stack([Wr @ X[:, :, k] @ Wc.T
                            for k in range(X.shape[2])], axis=2)
        return cast_to(out, A.dtype)

    # ------------------------------------------------------ D03 bwmorph
    def _thin_once(B):
        B = B.copy()
        for step in (0, 1):
            P = np.pad(B, 1)
            p2, p3, p4 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:]
            p5, p6, p7 = P[2:, 2:], P[2:, 1:-1], P[2:, :-2]
            p8, p9 = P[1:-1, :-2], P[:-2, :-2]
            neigh = [p2, p3, p4, p5, p6, p7, p8, p9]
            count = sum(x.astype(int) for x in neigh)
            seq = neigh + [p2]
            trans = sum((~seq[k] & seq[k + 1]).astype(int)
                        for k in range(8))
            if step == 0:
                cond = ~(p2 & p4 & p6) & ~(p4 & p6 & p8)
            else:
                cond = ~(p2 & p4 & p8) & ~(p2 & p6 & p8)
            kill = B & (count >= 2) & (count <= 6) \
                & (trans == 1) & cond
            B = B & ~kill
        return B

    def _morph3x3(B, op):
        P = np.pad(B.astype(float), 1,
                   constant_values=1.0 if op == "erode" else 0.0)
        views = [P[i:i + B.shape[0], j:j + B.shape[1]]
                 for i in range(3) for j in range(3)]
        if op == "dilate":
            return np.maximum.reduce(views) > 0
        return np.minimum.reduce(views) > 0

    def h_bwmorph(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None:
            return None
        op = (text_of(args[1]) or "").lower()
        if op not in ("skel", "bothat", "branchpoints", "fill"):
            return None
        BW = np.asarray(args[0]) != 0
        if BW.ndim != 2:
            err("bwmorph", "BW دوبعدی است (برای سه‌بعدی bwmorph3)")
        n = 1.0
        if len(args) > 2 and arr(args[2]) is not None:
            n = scalar_of("bwmorph", args[2], "n")

        def once(B):
            if op == "skel":
                return _thin_once(B)
            if op == "bothat":
                closed = _morph3x3(_morph3x3(B, "dilate"),
                                   "erode")
                return closed & ~B
            if op == "branchpoints":
                P = np.pad(B.astype(int), 1)
                ring = [P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:],
                        P[2:, 2:], P[2:, 1:-1], P[2:, :-2],
                        P[1:-1, :-2], P[:-2, :-2]]
                trans = sum((ring[k] == 0)
                            & (ring[(k + 1) % 8] == 1)
                            for k in range(8))
                return B & (trans >= 3)
            # fill: isolated interior pixel, 4-connected
            # (dual of 'remove'; bwmorph3 documents 6-connected)
            P = np.pad(B, 1)
            return B | (~B & P[:-2, 1:-1] & P[2:, 1:-1]
                        & P[1:-1, :-2] & P[1:-1, 2:])

        if op == "skel" and (n == np.inf or len(args) <= 2):
            cur = BW
            while True:
                nxt = once(cur)
                if np.array_equal(nxt, cur):
                    return cur
                cur = nxt
        reps = int(n) if np.isfinite(n) else 10000
        cur = BW
        for _ in range(max(0, reps)):
            nxt = once(cur)
            if np.array_equal(nxt, cur) and not np.isfinite(n):
                break
            cur = nxt
        return cur

    # ------------------------------------------------------ D04 strel
    def h_strel(it, args, requested):
        if not args or text_of(args[0]) != "periodicline":
            return None
        if len(args) < 3 or arr(args[1]) is None \
                or arr(args[2]) is None:
            err("strel", "strel('periodicline',P,V) می‌خواهد")
        P = int(scalar_of("strel", args[1], "P"))
        V = np.asarray(args[2], float).ravel()
        if V.size < 2 or P < 0:
            err("strel", "P نامنفی و V دو عضوی است")
        vr, vc = int(V[0]), int(V[1])
        nh = np.zeros((2 * P * abs(vr) + 1,
                       2 * P * abs(vc) + 1), bool)
        for k in range(-P, P + 1):
            nh[P * abs(vr) + k * vr, P * abs(vc) + k * vc] = True
        return make_strel(nh)

    def fn_isflat(it, args):
        if not args:
            err("isflat", "isflat(SE) می‌خواهد")
        d = fields_of(args[0])
        if d is None or "Neighborhood" not in d:
            err("isflat", "شیء strel می‌خواهد")
        h = d.get("Height")
        flat = h is None or arr(h) is None \
            or not np.any(np.asarray(h, float) != 0)
        return np.array([[bool(flat)]])

    def h_translate(it, args, requested):
        if len(args) < 2 or not is_strel(args[0]):
            return None
        d = fields_of(args[0])
        off = np.asarray(args[1], float).ravel()
        if off.size < 2:
            err("translate", "translate(SE,[row col]) می‌خواهد")
        dr, dc = int(off[0]), int(off[1])
        nh = np.asarray(d["Neighborhood"]) != 0
        h = d.get("Height")
        height = np.asarray(h, float) \
            if h is not None and arr(h) is not None \
            and np.asarray(h).shape == nh.shape else None
        rows, cols = nh.shape
        out_nh = np.zeros((rows + abs(dr), cols + abs(dc)), bool)
        r0, c0 = max(dr, 0), max(dc, 0)
        out_nh[r0:r0 + rows, c0:c0 + cols] = nh
        if height is None:
            return make_strel(out_nh)
        out_h = np.zeros(out_nh.shape)
        out_h[r0:r0 + rows, c0:c0 + cols] = height
        return make_strel(out_nh, out_h)

    # ------------------------------------------------------ D07 bwboundaries
    _DIRS8 = [(-1, 0), (-1, 1), (0, 1), (1, 1),
              (1, 0), (1, -1), (0, -1), (-1, -1)]

    def _trace_exterior(mask):
        pts = sorted(np.argwhere(mask).tolist())
        if not pts:
            return []
        start = tuple(pts[0])
        path = []
        cur, back = start, 6  # backtrack pixel to the west
        seen = set()
        while (cur, back) not in seen:
            seen.add((cur, back))
            path.append(cur)
            found = None
            last_bg = back
            for k in range(1, 9):
                d = (back + k) % 8
                q = (cur[0] + _DIRS8[d][0], cur[1] + _DIRS8[d][1])
                if 0 <= q[0] < mask.shape[0] \
                        and 0 <= q[1] < mask.shape[1] \
                        and mask[q]:
                    found = q
                    break
                last_bg = d
            if found is None:
                break
            bg = (cur[0] + _DIRS8[last_bg][0],
                  cur[1] + _DIRS8[last_bg][1])
            back = _DIRS8.index((bg[0] - found[0],
                                 bg[1] - found[1]))
            cur = found
        # a thin object re-enters its start pixel at the end;
        # MATLAB boundary lists do not repeat the start
        if len(path) > 1 and path[-1] == path[0]:
            path = path[:-1]
        return path

    def _trace_hole(hole, BW):
        """Foreground pixels around a hole, clockwise, corners
        included: crack-follow the hole contour and insert the
        diagonal foreground pixel at convex vertices."""
        m, n = hole.shape
        # directed edges with the hole on the right; each edge
        # carries the foreground pixel across it
        edges = {}
        for r, c in np.argwhere(hole):
            if r == 0 or not hole[r - 1, c]:
                edges.setdefault((r, c), []).append(
                    ((r, c + 1), (r - 1, c), 0))       # east
            if c + 1 >= n or not hole[r, c + 1]:
                edges.setdefault((r, c + 1), []).append(
                    ((r + 1, c + 1), (r, c + 1), 1))   # south
            if r + 1 >= m or not hole[r + 1, c]:
                edges.setdefault((r + 1, c + 1), []).append(
                    ((r + 1, c), (r + 1, c), 2))       # west
            if c == 0 or not hole[r, c - 1]:
                edges.setdefault((r + 1, c), []).append(
                    ((r, c), (r, c - 1), 3))           # north
        if not edges:
            return []
        r0, c0 = sorted(np.argwhere(hole).tolist())[0]
        start_v = (int(r0), int(c0))
        seq = []
        v = start_v
        prev_dir = None
        for _ in range(8 * int(hole.sum()) + 16):
            cands = edges.get(v, [])
            if not cands:
                break
            if prev_dir is None:
                nxt = next((e for e in cands if e[2] == 0),
                           cands[0])
            else:
                # prefer right turn, then straight, then left
                order = [(prev_dir + 1) % 4, prev_dir,
                         (prev_dir + 3) % 4, (prev_dir + 2) % 4]
                nxt = next((e for d in order for e in cands
                            if e[2] == d), cands[0])
            end_v, fg, direction = nxt
            if 0 <= fg[0] < m and 0 <= fg[1] < n and BW[fg]:
                if not seq or seq[-1] != fg:
                    seq.append(fg)
            # diagonal foreground pixel at a convex vertex
            vr, vc = end_v
            quad = {(vr - 1, vc - 1): (0, 0), (vr - 1, vc): (0, 1),
                    (vr, vc - 1): (1, 0), (vr, vc): (1, 1)}
            hole_q = [q for q in quad
                      if 0 <= q[0] < m and 0 <= q[1] < n
                      and hole[q]]
            if len(hole_q) == 1:
                hr, hc = quad[hole_q[0]]
                diag = [q for q, pos in quad.items()
                        if pos == (1 - hr, 1 - hc)][0]
                if 0 <= diag[0] < m and 0 <= diag[1] < n \
                        and BW[diag] and diag != fg \
                        and (not seq or seq[-1] != diag):
                    seq.append(diag)
            v, prev_dir = end_v, direction
            if v == start_v:
                break
        if len(seq) > 1 and seq[-1] == seq[0]:
            seq = seq[:-1]
        if seq:
            k = min(range(len(seq)), key=lambda i: seq[i])
            seq = seq[k:] + seq[:k]
        return seq

    def h_bwboundaries(it, args, requested):
        if not args or arr(args[0]) is None:
            return None
        BW = np.asarray(args[0]) != 0
        if BW.ndim != 2:
            return None
        conn = 8
        holes_opt = "holes"
        for o in args[1:]:
            t = text_of(o)
            if t is not None:
                if t.lower() in ("holes", "noholes"):
                    holes_opt = t.lower()
                else:
                    return None
            elif arr(o) is not None and arr(o).size == 1:
                conn = int(arr(o).ravel()[0])
            else:
                return None
        if conn not in (4, 8):
            err("bwboundaries", "اتصال ۴ یا ۸ است")
        bg_conn = 4 if conn == 8 else 8
        fg_lab, n_fg = label_components(BW, conn)
        bg_lab, n_bg = label_components(~BW, bg_conn)
        # region tree by adjacency, BFS from exterior background
        border_bg = set(np.unique(np.concatenate(
            [bg_lab[0], bg_lab[-1], bg_lab[:, 0],
             bg_lab[:, -1]])).tolist()) - {0}
        # adjacency between fg component k and bg component j
        adj = {}
        pairs = set()
        for lab_a, lab_b in ((fg_lab, bg_lab),):
            for A, B in ((lab_a[:, :-1], lab_b[:, 1:]),
                         (lab_a[:, 1:], lab_b[:, :-1]),
                         (lab_a[:-1, :], lab_b[1:, :]),
                         (lab_a[1:, :], lab_b[:-1, :])):
                sel = (A > 0) & (B > 0)
                for k, j in zip(A[sel].tolist(), B[sel].tolist()):
                    pairs.add((int(k), int(j)))
        for k, j in pairs:
            adj.setdefault(("fg", k), set()).add(("bg", j))
            adj.setdefault(("bg", j), set()).add(("fg", k))
        # virtual exterior node: adjacent to every region that
        # touches the image border (a frame object may leave no
        # exterior background pixel at all)
        border_fg = set(np.unique(np.concatenate(
            [fg_lab[0], fg_lab[-1], fg_lab[:, 0],
             fg_lab[:, -1]])).tolist()) - {0}
        for k in border_fg:
            adj.setdefault(("bg", 0), set()).add(("fg", int(k)))
            adj.setdefault(("fg", int(k)), set()).add(("bg", 0))
        for j in border_bg:
            adj.setdefault(("bg", 0), set()).add(("bg", int(j)))
            adj.setdefault(("bg", int(j)), set()).add(("bg", 0))

        def first_key(mask):
            pts = np.argwhere(mask)
            if len(pts) == 0:
                return (10 ** 9, 10 ** 9)
            # column-major first occurrence
            return min((int(c), int(r)) for r, c in pts)

        boundaries = []   # (path, kind, label_id, parent_index)
        label_img = np.zeros(BW.shape, dtype=float)
        visited = {("bg", 0)}
        queue = [("bg", 0)]
        # breadth-first region tree; record parent of each region
        parent = {node: None for node in queue}
        order = list(queue)
        head = 0
        while head < len(order):
            node = order[head]
            head += 1
            kids = [k for k in adj.get(node, ())
                    if k not in visited]
            def kid_key(k):
                lab = fg_lab if k[0] == "fg" else bg_lab
                return first_key(lab == k[1])
            for k in sorted(kids, key=kid_key):
                visited.add(k)
                parent[k] = node
                order.append(k)
        # any region not reached (isolated by connectivity
        # mismatch) becomes a root
        for k in range(1, n_fg + 1):
            if ("fg", k) not in visited:
                parent[("fg", k)] = None
                visited.add(("fg", k))
                order.append(("fg", k))
        children = {}
        for node, par in parent.items():
            if par is not None:
                children.setdefault(par, []).append(node)
        for par in children:
            def ckey(k):
                lab = fg_lab if k[0] == "fg" else bg_lab
                return first_key(lab == k[1])
            children[par].sort(key=ckey)

        def emit_fg(k, parent_idx):
            mask = fg_lab == k
            path = _trace_exterior(mask)
            idx = len(boundaries)
            boundaries.append((path, "fg", k, parent_idx))
            label_img[mask] = idx + 1
            for child in children.get(("fg", k), []):
                if child[0] == "bg":
                    emit_hole(child[1], idx)
            return idx

        def emit_hole(j, parent_idx):
            mask = bg_lab == j
            if holes_opt == "holes":
                path = _trace_hole(mask, BW)
                idx = len(boundaries)
                boundaries.append((path, "hole", j, parent_idx))
                label_img[mask] = idx + 1
            else:
                idx = parent_idx
            for child in children.get(("bg", j), []):
                if child[0] == "fg":
                    emit_fg(child[1], idx)

        roots = [k for k in range(1, n_fg + 1)
                 if parent.get(("fg", k)) is None
                 or parent[("fg", k)] == ("bg", 0)
                 or parent[("fg", k)][0] == "bg"
                 and parent[("fg", k)][1] in border_bg]
        roots.sort(key=lambda k: first_key(fg_lab == k))
        for k in roots:
            emit_fg(k, None)
        # safety: emit anything the tree walk missed
        emitted = {(kind, lid) for _, kind, lid, _ in boundaries}
        for k in range(1, n_fg + 1):
            if ("fg", k) not in emitted:
                emit_fg(k, None)
        # documented order: the first n cells are object
        # boundaries, the remaining cells are hole boundaries
        def bound_key(item):
            _, kind, lid, _ = item
            lab = fg_lab if kind == "fg" else bg_lab
            return (0 if kind == "fg" else 1,
                    first_key(lab == lid))

        order = sorted(range(len(boundaries)),
                       key=lambda i: bound_key(boundaries[i]))
        remap = {old: new for new, old in enumerate(order)}
        boundaries = [
            (boundaries[old][0], boundaries[old][1],
             boundaries[old][2],
             remap[boundaries[old][3]]
             if boundaries[old][3] is not None else None)
            for old in order]
        label_img = np.zeros(BW.shape, dtype=float)
        for i, (_, kind, lid, _) in enumerate(boundaries):
            lab = fg_lab if kind == "fg" else bg_lab
            label_img[lab == lid] = i + 1
        B = CellArray([[np.array([[r + 1, c + 1]
                                   for r, c in path], dtype=float)
                        if path else np.zeros((0, 2))]
                       for path, _, _, _ in boundaries])
        nb = len(boundaries)
        A = np.zeros((nb, nb))
        for i, (_, _, _, par) in enumerate(boundaries):
            if par is not None:
                A[i, par] = 1.0
        return multi_out(it, [B, label_img, sc(n_fg), A])

    # ------------------------------------------------------ D08 edge
    def h_edge(it, args, requested):
        if len(args) < 3 or arr(args[0]) is None:
            return None
        method = text_of(args[1])
        if method is None:
            return None
        thresh = arr(args[2])
        if thresh is None or thresh.size != 0:
            return None
        # documented empty threshold: automatic choice
        rest = list(args[3:])
        if not rest:
            return delegate(it, "edge", [args[0], args[1]],
                            requested)
        if len(rest) == 1 and text_of(rest[0]) is not None:
            # direction after []: chain already handles it
            return None
        if len(rest) == 1 and arr(rest[0]) is not None \
                and arr(rest[0]).size == 1 \
                and method.lower() in ("canny", "log"):
            # sigma after []: take the automatic threshold from
            # the no-sigma call, then apply it with sigma
            auto = delegate(it, "edge", [args[0], args[1]], 2)
            t = auto[1] if isinstance(auto, tuple) else None
            if t is None or arr(t) is None:
                return delegate(it, "edge", [args[0], args[1]],
                                requested)
            return delegate(it, "edge",
                            [args[0], args[1], t, rest[0]],
                            requested)
        return None

    # ------------------------------------------------------ D09/D14 indexed
    def _rgb_double(RGB):
        a = np.asarray(RGB)
        x = np.asarray(a, dtype=float)
        if a.dtype == np.uint8:
            x = x / 255.0
        elif a.dtype == np.uint16:
            x = x / 65535.0
        elif a.dtype == bool:
            x = x.astype(float)
        return np.clip(x, 0.0, 1.0)

    def _dither_to_palette(X, palette):
        """Floyd-Steinberg dithering to the nearest palette
        colour (documented rgb2ind default)."""
        m, n, _ = X.shape
        work = X.copy()
        idx = np.zeros((m, n), dtype=int)
        for r in range(m):
            for c in range(n):
                old = work[r, c]
                d = np.sum((palette - old) ** 2, axis=1)
                k = int(np.argmin(d))
                idx[r, c] = k
                errv = old - palette[k]
                if c + 1 < n:
                    work[r, c + 1] += errv * 7 / 16
                if r + 1 < m:
                    if c > 0:
                        work[r + 1, c - 1] += errv * 3 / 16
                    work[r + 1, c] += errv * 5 / 16
                    if c + 1 < n:
                        work[r + 1, c + 1] += errv * 1 / 16
        return idx

    def _nearest_palette(X, palette):
        flat = X.reshape(-1, 3)
        d = np.sum((flat[:, None, :] - palette[None, :, :]) ** 2,
                   axis=2)
        return np.argmin(d, axis=1).reshape(X.shape[:2])

    def _median_cut_palette(flat, q):
        boxes = [flat]
        while len(boxes) < q:
            # split the box with the largest colour variance
            best, best_var = None, -1.0
            for i, box in enumerate(boxes):
                if len(box) < 2:
                    continue
                var = float(np.sum(np.var(box, axis=0)))
                if var > best_var:
                    best, best_var = i, var
            if best is None or best_var <= 0:
                break
            box = boxes.pop(best)
            ch = int(np.argmax(np.ptp(box, axis=0)))
            order = np.argsort(box[:, ch], kind="stable")
            box = box[order]
            mid = len(box) // 2
            boxes.append(box[:mid])
            boxes.append(box[mid:])
        return np.array([box.mean(axis=0) for box in boxes
                         if len(box)])

    def h_rgb2ind(it, args, requested):
        if not args or arr(args[0]) is None:
            return None
        RGB = arr(args[0])
        if RGB.ndim != 3 or RGB.shape[2] != 3:
            return None
        X = _rgb_double(RGB)
        dither = True
        spec = None
        for o in args[1:]:
            t = text_of(o)
            if t is not None:
                if t.lower() == "dither":
                    dither = True
                elif t.lower() == "nodither":
                    dither = False
                else:
                    err("rgb2ind", f"گزینهٔ ناشناخته: {t!r}")
            elif arr(o) is not None and spec is None:
                spec = o
            else:
                return None
        if spec is None:
            # documented default: uniform quantization, tol 0.1
            spec = sc(0.1)
        a = arr(spec)
        if a.ndim == 2 and a.shape[1] == 3 and a.size > 3:
            palette = np.clip(np.asarray(a, float), 0, 1)
            idx = _dither_to_palette(X, palette) if dither \
                else _nearest_palette(X, palette)
            out_idx = idx.astype(
                np.uint8 if len(palette) <= 256 else np.uint16)
            return multi_out(it, [out_idx, palette])
        if a.size != 1:
            return None
        v = float(a.ravel()[0])
        if v > 1 or (v == int(v) and v >= 1):
            q = int(v)
            if q < 1 or q > 65536:
                err("rgb2ind", "Q میان ۱ و ۶۵۵۳۶ است")
            flat = X.reshape(-1, 3)
            uniq = np.unique(flat, axis=0)
            palette = uniq if len(uniq) <= q else \
                _median_cut_palette(flat, q)
        elif 0 < v <= 1:
            tol = v
            nb = int(math.floor(1.0 / tol)) + 1
            bins = np.minimum((X / tol).astype(int), nb - 1)
            centres = np.minimum((bins + 0.5) * tol, 1.0)
            flat_c = centres.reshape(-1, 3)
            palette, inverse = np.unique(
                flat_c, axis=0, return_inverse=True)
            idx = inverse.reshape(X.shape[:2])
            if dither:
                idx = _dither_to_palette(X, palette)
            out_idx = idx.astype(
                np.uint8 if len(palette) <= 256 else np.uint16)
            return multi_out(it, [out_idx, palette])
        else:
            err("rgb2ind", "Q یا tol نامعتبر است")
        idx = _dither_to_palette(X, palette) if dither \
            else _nearest_palette(X, palette)
        out_idx = idx.astype(
            np.uint8 if len(palette) <= 256 else np.uint16)
        return multi_out(it, [out_idx, palette])

    def h_gray2ind(it, args, requested):
        out = delegate(it, "gray2ind", args, max(requested, 2))
        if isinstance(out, tuple) and out:
            first, rest = out[0], list(out[1:])
        else:
            first, rest = out, []
        a = arr(first)
        if a is None:
            return out
        n = 64
        if len(args) > 1 and arr(args[1]) is not None \
                and arr(args[1]).size == 1:
            n = int(arr(args[1]).ravel()[0])
        dtype = np.uint8 if n <= 256 else np.uint16
        first = np.clip(np.asarray(a, float), 0,
                        np.iinfo(dtype).max).astype(dtype)
        return multi_out(it, [first] + rest)

    def h_ind2rgb(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            return None
        X = arr(args[0])
        cmap = np.asarray(args[1], dtype=float)
        if cmap.ndim != 2 or cmap.shape[1] != 3 or X.ndim != 2:
            return None
        c = cmap.shape[0]
        if X.dtype in (np.float64, np.float32):
            idx = np.clip(np.floor(np.asarray(X, float)),
                          1, c).astype(int) - 1
        else:
            # integer/logical indexed images are 0-based
            idx = np.clip(np.asarray(X, float),
                          0, c - 1).astype(int)
        RGB = cmap[idx]
        if requested >= 3:
            return multi_out(it, [RGB[:, :, 0], RGB[:, :, 1],
                                  RGB[:, :, 2]])
        return RGB

    # ------------------------------------------------------ D10 crop window
    def _rectangle(xlim, ylim):
        d = {"XLimits": np.array([[xlim[0], xlim[1]]], float),
             "YLimits": np.array([[ylim[0], ylim[1]]], float)}
        return StructArray(list(d), [[d]])

    def h_center_crop(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            return None
        ins = np.asarray(args[0], float).ravel()
        tgt = np.asarray(args[1], float).ravel()
        if ins.size < 2 or tgt.size < 2:
            err("centerCropWindow2d", "اندازه‌ها دوتایی‌اند")
        m, n = ins[0], ins[1]
        hm, hn = tgt[0], tgt[1]
        x0 = (n - hn) / 2 + 0.5
        y0 = (m - hm) / 2 + 0.5
        return _rectangle((x0, x0 + hn - 1), (y0, y0 + hm - 1))

    def h_imcrop(it, args, requested):
        # imcrop(I,window) and imcrop(X,map,window)
        win = None
        img = None
        if len(args) == 2 and arr(args[0]) is not None:
            img, win = args[0], fields_of(args[1])
        elif len(args) == 3 and arr(args[0]) is not None \
                and arr(args[1]) is not None:
            img, win = args[0], fields_of(args[2])
        if win is None or "XLimits" not in win \
                or "YLimits" not in win:
            return None
        A = arr(img)
        xl = np.asarray(win["XLimits"], float).ravel()
        yl = np.asarray(win["YLimits"], float).ravel()
        c0 = int(math.floor(xl[0] + 0.5))
        r0 = int(math.floor(yl[0] + 0.5))
        w = int(round(xl[1] - xl[0] + 1))
        h = int(round(yl[1] - yl[0] + 1))
        r1, c1 = r0 + h - 1, c0 + w - 1
        # clip to the image, as imcrop does
        rr0, cc0 = max(r0, 1), max(c0, 1)
        rr1 = min(r1, A.shape[0])
        cc1 = min(c1, A.shape[1])
        if rr1 < rr0 or cc1 < cc0:
            return np.zeros((0, 0), dtype=A.dtype)
        return A[rr0 - 1:rr1, cc0 - 1:cc1]

    # ------------------------------------------------------ D11 regionprops
    def _convex_hull(points):
        pts = sorted(set(map(tuple, points)))
        if len(pts) <= 1:
            return pts

        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) \
                - (a[1] - o[1]) * (b[0] - o[0])

        lower = []
        for p in pts:
            while len(lower) >= 2 \
                    and cross(lower[-2], lower[-1], p) <= 0:
                lower.pop()
            lower.append(p)
        upper = []
        for p in reversed(pts):
            while len(upper) >= 2 \
                    and cross(upper[-2], upper[-1], p) <= 0:
                upper.pop()
            upper.append(p)
        return lower[:-1] + upper[:-1]

    def _feret(mask):
        """(max_d, max_angle, max_coords, min_d, min_angle,
        min_coords) from the convex hull of pixel squares."""
        ys, xs = np.nonzero(mask)
        if len(xs) == 0:
            z = np.zeros((2, 2))
            return 0.0, 0.0, z, 0.0, 0.0, z
        corners = []
        for x, y in zip(xs + 1.0, ys + 1.0):
            corners += [(x - 0.5, y - 0.5), (x + 0.5, y - 0.5),
                        (x + 0.5, y + 0.5), (x - 0.5, y + 0.5)]
        hull = _convex_hull(corners)
        H = np.array(hull, float)
        # maximum Feret: farthest hull vertex pair
        best = (0.0, H[0], H[0])
        for i in range(len(H)):
            d = np.hypot(H[:, 0] - H[i, 0], H[:, 1] - H[i, 1])
            j = int(np.argmax(d))
            if d[j] > best[0]:
                best = (float(d[j]), H[i], H[j])
        max_d, p1, p2 = best
        max_ang = math.degrees(math.atan2(-(p2[1] - p1[1]),
                                          p2[0] - p1[0]))
        # minimum Feret: narrowest width over hull edge normals
        min_d, min_ang, min_coords = None, 0.0, np.zeros((2, 2))
        if len(H) == 1:
            min_d = 0.0
            min_coords = np.array([H[0], H[0]])
        else:
            for i in range(len(H)):
                a = H[i]
                b = H[(i + 1) % len(H)]
                edge = b - a
                norm = math.hypot(edge[0], edge[1])
                if norm == 0:
                    continue
                normal = np.array([-edge[1], edge[0]]) / norm
                proj = H @ normal
                width = float(proj.max() - proj.min())
                if min_d is None or width < min_d - 1e-12:
                    min_d = width
                    # angle of the width direction
                    min_ang = math.degrees(math.atan2(
                        -normal[1], normal[0]))
                    lo = H[int(np.argmin(proj))]
                    hi = H[int(np.argmax(proj))]
                    min_coords = np.array([lo, hi])
        return (max_d, max_ang, np.array([p1, p2]),
                float(min_d), min_ang, min_coords)

    def _label_image_of(X):
        d = fields_of(X)
        if d is not None and "PixelIdxList" in d \
                and "ImageSize" in d:
            size = [int(v) for v in
                    np.asarray(d["ImageSize"], float).ravel()]
            L = np.zeros(size)
            cells = d["PixelIdxList"]
            rows = cells.data if isinstance(cells, CellArray) \
                else []
            flat = [c for row in rows for c in row]
            for k, c in enumerate(flat, 1):
                idx = np.asarray(c, float).ravel().astype(int) - 1
                if idx.size:
                    L[np.unravel_index(idx, L.shape,
                                       order="F")] = k
            return L, len(flat)
        a = arr(X)
        if a is None:
            return None, 0
        if a.dtype == bool:
            return label_components(a, 8)
        L = np.asarray(a, float)
        return L, int(L.max()) if L.size else 0

    def h_regionprops(it, args, requested):
        # find property strings; intercept only when a Feret or
        # Circularity property (or 'all') is requested
        props = []
        prop_positions = []
        for i, o in enumerate(args):
            t = text_of(o)
            if t is not None:
                props.append(t)
                prop_positions.append(i)
            elif isinstance(o, CellArray):
                for row in o.data:
                    for c in row:
                        tc = text_of(c)
                        if tc is not None:
                            props.append(tc)
        wanted = {p.lower() for p in props}
        feret_props = {"maxferetproperties", "minferetproperties",
                       "circularity"}
        if not (wanted & feret_props) and "all" not in wanted:
            return None
        if not args:
            return None
        # label image: first non-'table' argument
        first = 1 if props and props[0].lower() == "table" \
            and prop_positions and prop_positions[0] == 0 else 0
        if first >= len(args):
            return None
        L, nobj = _label_image_of(args[first])
        if L is None:
            return None
        # delegate with the new properties stripped; make sure
        # Area/Perimeter exist for Circularity
        new_args = []
        for i, o in enumerate(args):
            t = text_of(o)
            if t is not None and t.lower() in feret_props:
                continue
            if isinstance(o, CellArray):
                cells = [c for row in o.data for c in row
                         if (text_of(c) or "").lower()
                         not in feret_props]
                if len(cells) != sum(len(r) for r in o.data):
                    if cells:
                        new_args.append(
                            CellArray([[c] for c in cells]))
                    continue
            new_args.append(o)
        have = {p.lower() for p in props}
        extra = []
        if "all" not in have:
            if "area" not in have:
                extra.append("Area")
            if "perimeter" not in have:
                extra.append("Perimeter")
            if not any(p.lower() not in feret_props
                       and p.lower() != "table" for p in props):
                pass
        s = delegate(it, "regionprops", new_args + extra, 1)
        elems = struct_elems(s)
        if elems is None:
            return s
        fields = list(s.fields)
        add_max = "maxferetproperties" in wanted \
            or "all" in wanted
        add_min = "minferetproperties" in wanted \
            or "all" in wanted
        add_circ = "circularity" in wanted or "all" in wanted
        for k, e in enumerate(elems, 1):
            mask = L == k
            if add_max or add_min:
                (max_d, max_ang, max_c,
                 min_d, min_ang, min_c) = _feret(mask)
                if add_max:
                    e["MaxFeretDiameter"] = sc(max_d)
                    e["MaxFeretAngle"] = sc(max_ang)
                    e["MaxFeretCoordinates"] = max_c
                if add_min:
                    e["MinFeretDiameter"] = sc(min_d)
                    e["MinFeretAngle"] = sc(min_ang)
                    e["MinFeretCoordinates"] = min_c
            if add_circ:
                area = float(np.asarray(e.get("Area", sc(0)),
                                        float).ravel()[0]) \
                    if arr(e.get("Area")) is not None \
                    else float(mask.sum())
                per = float(np.asarray(
                    e.get("Perimeter", sc(0)), float).ravel()[0]) \
                    if arr(e.get("Perimeter")) is not None else 0.0
                if per > 0:
                    c = 4 * math.pi * area / per ** 2
                    r_eq = per / (2 * math.pi) + 0.5
                    c = min(c * (1 - 0.5 / r_eq) ** 2, 1.0)
                else:
                    c = 0.0
                e["Circularity"] = sc(c)
        for f in ("MaxFeretDiameter", "MaxFeretAngle",
                  "MaxFeretCoordinates", "MinFeretDiameter",
                  "MinFeretAngle", "MinFeretCoordinates",
                  "Circularity"):
            if elems and f in elems[0] and f not in fields:
                fields.append(f)
        # drop helper fields the caller did not ask for
        drop = [f for f in extra if f not in fields[:0]
                and f.lower() not in have]
        if drop:
            fields = [f for f in fields if f not in drop]
            for e in elems:
                for f in drop:
                    e.pop(f, None)
        rows = [[e] for e in elems]
        return StructArray(fields, rows)

    # ------------------------------------------------------ D12 iradon
    def h_iradon(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            return None
        # positional: R,theta,interp,filter,frequencyScaling,
        # outputSize ; name-values may follow
        interp, filt, freq_scale, out_n = "linear", "ram-lak", 1.0, None
        pos = []
        nv = {}
        i = 2
        while i < len(args):
            t = text_of(args[i])
            if t is not None and t.lower() in (
                    "outputsize", "frequencyscaling") \
                    and i + 1 < len(args):
                nv[t.lower()] = args[i + 1]
                i += 2
            else:
                pos.append(args[i])
                i += 1
        if not pos and not nv:
            return None
        # two MATLAB positional forms: (interp, filter, D,
        # freqScaling[, OutputSize]) after R,theta, or with a
        # numeric OutputSize third: (OutputSize[, filter, D,
        # freqScaling])
        numeric_first = bool(pos) and text_of(pos[0]) is None \
            and arr(pos[0]) is not None
        for k, o in enumerate(pos):
            t = text_of(o)
            if numeric_first:
                if k == 0 and arr(o) is not None:
                    out_n = int(scalar_of("iradon", o,
                                          "outputSize"))
                elif k == 1 and t is not None:
                    filt = t.lower()
                elif k == 2 and arr(o) is not None:
                    pass  # D: interpolation factor, unused
                elif k == 3 and arr(o) is not None:
                    freq_scale = scalar_of(
                        "iradon", o, "frequencyScaling")
                else:
                    return None
            elif k == 0 and t is not None:
                interp = t.lower()
            elif k == 1 and t is not None:
                filt = t.lower()
            elif k == 2 and arr(o) is not None:
                freq_scale = scalar_of("iradon", o,
                                       "frequencyScaling")
            elif k == 3 and arr(o) is not None:
                out_n = int(scalar_of("iradon", o, "outputSize"))
            else:
                return None
        if "outputsize" in nv:
            out_n = int(scalar_of("iradon", nv["outputsize"],
                                  "OutputSize"))
        if "frequencyscaling" in nv:
            freq_scale = scalar_of("iradon",
                                   nv["frequencyscaling"],
                                   "FrequencyScaling")
        R = np.asarray(args[0], float)
        theta = np.asarray(args[1], float).ravel()
        if R.ndim != 2:
            return None
        L = R.shape[0]
        if out_n is None:
            out_n = L
        # frequency-domain filter (documented filter names)
        freqs = np.fft.fftfreq(L)
        ramp = np.abs(freqs) * 2
        x = np.abs(freqs) * 2  # 0..1 at Nyquist
        if filt in ("ram-lak", "ramlak"):
            shape = np.ones(L)
        elif filt in ("shepp-logan", "shepplogan"):
            shape = np.sinc(x / 2)
        elif filt == "cosine":
            shape = np.cos(np.pi * x / 2)
        elif filt == "hamming":
            shape = 0.54 + 0.46 * np.cos(np.pi * x)
        elif filt == "hann":
            shape = 0.5 + 0.5 * np.cos(np.pi * x)
        elif filt == "none":
            shape = None
        else:
            err("iradon", f"پالایهٔ ناشناخته: {filt!r}")
        if shape is None:
            Rf = R.copy()
        else:
            if freq_scale < 1:
                shape = np.where(x <= freq_scale, shape, 0.0)
            Rf = np.real(np.fft.ifft(
                np.fft.fft(R, axis=0)
                * (ramp * shape)[:, None], axis=0))
        img = np.zeros((out_n, out_n))
        centre = (out_n - 1) / 2.0
        det_centre = (L - 1) / 2.0
        yy, xx = np.mgrid[0:out_n, 0:out_n]
        xc, yc = xx - centre, yy - centre
        for k, ang in enumerate(theta):
            if k >= R.shape[1]:
                break
            th = math.radians(float(ang))
            t = xc * math.cos(th) + yc * math.sin(th) \
                + det_centre
            col = Rf[:, k]
            if interp == "nearest":
                ti = np.clip(np.round(t).astype(int), 0, L - 1)
                img += col[ti]
            else:
                t0 = np.floor(t).astype(int)
                frac = t - t0
                vals = np.zeros((out_n, out_n))
                ok = (t0 >= 0) & (t0 < L - 1)
                vals[ok] = col[t0[ok]] * (1 - frac[ok]) \
                    + col[t0[ok] + 1] * frac[ok]
                edge = (t0 == L - 1)
                vals[edge] = col[L - 1]
                img += vals
        img *= math.pi / max(1, len(theta))
        return img

    # ------------------------------------------------------ D13/D15 filters
    def h_entropyfilt(it, args, requested):
        if not args or arr(args[0]) is None:
            return None
        A = arr(args[0])
        if A.ndim != 2:
            return None
        nhood = np.ones((9, 9), bool)
        if len(args) > 1 and arr(args[1]) is not None:
            nhood = np.asarray(args[1]) != 0
        kh, kw = nhood.shape
        # documented: non-logical input is converted to uint8
        # for the histogram count; output is double
        if A.dtype == bool:
            vals = A.astype(np.uint8)
        elif A.dtype == np.uint8:
            vals = A
        elif A.dtype == np.uint16:
            vals = np.round(np.asarray(A, float) / 257) \
                .astype(np.uint8)
        elif np.issubdtype(A.dtype, np.integer):
            info = np.iinfo(A.dtype)
            vals = np.round((np.asarray(A, float) - info.min)
                            / (info.max - info.min) * 255) \
                .astype(np.uint8)
        else:
            vals = np.clip(np.round(
                np.asarray(A, float) * 255), 0, 255) \
                .astype(np.uint8)
        pr, pc = kh // 2, kw // 2
        P = pad_image(vals, pr, pc, "symmetric")
        extra_r = kh - 1 - 2 * pr
        extra_c = kw - 1 - 2 * pc
        if extra_r or extra_c:
            P = np.pad(P, ((0, extra_r), (0, extra_c)),
                       mode="symmetric")
        m, n = vals.shape
        windows = np.stack(
            [P[i:i + m, j:j + n] for i in range(kh)
             for j in range(kw) if nhood[i, j]], axis=-1)
        # entropy of each window from its histogram
        flat = windows.reshape(-1, windows.shape[-1])
        out = np.zeros(flat.shape[0])
        for i, row in enumerate(flat):
            _, counts = np.unique(row, return_counts=True)
            p = counts / counts.sum()
            out[i] = -np.sum(p * np.log2(p))
        return out.reshape(m, n)

    def _filter_args(name, args, default_size=None):
        """Parse (I, size/sigma, name-values) shared by
        imboxfilt/imgaussfilt.  Returns (A, size_arg, padding,
        norm) or None to delegate."""
        if not args or arr(args[0]) is None:
            return None
        A = arr(args[0])
        if A.ndim not in (2, 3):
            return None
        size_arg = default_size
        padding = None
        norm = None
        rest = list(args[1:])
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            if t is not None:
                tl = t.lower()
                if i + 1 >= len(rest):
                    return None
                v = rest[i + 1]
                if tl == "padding":
                    vt = text_of(v)
                    if vt is not None:
                        padding = vt.lower()
                    elif arr(v) is not None \
                            and arr(v).size == 1:
                        padding = float(arr(v).ravel()[0])
                    else:
                        return None
                elif tl == "normalizationfactor":
                    norm = scalar_of(name, v,
                                     "NormalizationFactor")
                elif tl == "filtersize":
                    size_arg = v
                elif tl == "filterdomain":
                    if (text_of(v) or "").lower() != "spatial":
                        return None
                else:
                    return None
                i += 2
            elif arr(rest[i]) is not None and size_arg is None:
                size_arg = rest[i]
                i += 1
            elif arr(rest[i]) is not None:
                return None
            else:
                return None
        return A, size_arg, padding, norm

    def _pad_mode_value(padding, default):
        if padding is None:
            return default, 0.0
        if isinstance(padding, float):
            return "constant", padding
        if padding in ("replicate", "symmetric", "circular"):
            return padding, 0.0
        return None, 0.0

    def h_imboxfilt(it, args, requested):
        parsed = _filter_args("imboxfilt", args)
        if parsed is None:
            return None
        A, size_arg, padding, norm = parsed
        if size_arg is None:
            kh = kw = 3
        else:
            v = np.asarray(size_arg, float).ravel()
            if v.size == 1:
                kh = kw = int(v[0])
            elif v.size >= 2:
                kh, kw = int(v[0]), int(v[1])
            else:
                return None
        mode, value = _pad_mode_value(padding, "replicate")
        if mode is None:
            return None
        X = np.asarray(A, float)
        pr, pc = kh // 2, kw // 2
        P = pad_image(X, pr, pc, mode, value)
        extra_r = kh - 1 - 2 * pr
        extra_c = kw - 1 - 2 * pc
        if extra_r or extra_c:
            P = pad_image(P, 0, 0, mode, value) \
                if False else np.pad(
                    P, [(0, extra_r), (0, extra_c)]
                    + [(0, 0)] * (P.ndim - 2),
                    mode={"replicate": "edge",
                          "symmetric": "symmetric",
                          "circular": "wrap"}.get(mode,
                                                  "constant"),
                    **({} if mode != "constant"
                       else {"constant_values": value}))
        m, n = X.shape[:2]
        out = np.zeros_like(X)
        for i in range(kh):
            for j in range(kw):
                out += P[i:i + m, j:j + n]
        factor = norm if norm is not None else 1.0 / (kh * kw)
        return cast_to(out * factor, A.dtype)

    def h_imgaussfilt(it, args, requested):
        parsed = _filter_args("imgaussfilt", args)
        if parsed is None:
            return None
        A, size_arg, padding, _norm = parsed
        # here size_arg is sigma unless FilterSize was given;
        # _filter_args cannot tell them apart, so re-scan:
        sigma = 0.5
        filter_size = None
        rest = list(args[1:])
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            if t is not None and i + 1 < len(rest):
                if t.lower() == "filtersize":
                    filter_size = rest[i + 1]
                i += 2
            elif arr(rest[i]) is not None:
                v = np.asarray(rest[i], float).ravel()
                sigma = v
                i += 1
            else:
                i += 1
        s = np.asarray(sigma, float).ravel()
        if s.size == 1:
            sr = sc_ = float(s[0])
        elif s.size >= 2:
            sc_, sr = float(s[0]), float(s[1])
        else:
            return None
        if filter_size is not None:
            fv = np.asarray(filter_size, float).ravel()
            if fv.size == 1:
                kh = kw = int(fv[0])
            else:
                kh, kw = int(fv[0]), int(fv[1])
        else:
            kh = 2 * int(math.ceil(2 * sr)) + 1
            kw = 2 * int(math.ceil(2 * sc_)) + 1
        mode, value = _pad_mode_value(padding, "replicate")
        if mode is None:
            return None

        def gauss(sigma_v, k):
            x = np.arange(k) - (k - 1) / 2.0
            g = np.exp(-x ** 2 / (2 * sigma_v ** 2))
            return g / g.sum()

        gr, gc = gauss(sr, kh), gauss(sc_, kw)
        X = np.asarray(A, float)
        m, n = X.shape[:2]
        pr, pc = kh // 2, kw // 2
        P = pad_image(X, pr, pc, mode, value)
        tmp = np.zeros((m,) + P.shape[1:])
        for i in range(kh):
            tmp += gr[i] * P[i:i + m]
        out = np.zeros_like(X)
        for j in range(kw):
            out += gc[j] * tmp[:, j:j + n]
        return cast_to(out, A.dtype)

    # ------------------------------------------------------ D06 imhistmatch
    def h_imhistmatch(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            return None
        A, ref = arr(args[0]), arr(args[1])
        if not (np.issubdtype(A.dtype, np.integer)
                or np.issubdtype(ref.dtype, np.integer)):
            return None  # double form already correct
        n_bins = 64
        if len(args) > 2 and arr(args[2]) is not None \
                and arr(args[2]).size == 1:
            n_bins = int(arr(args[2]).ravel()[0])

        def class_range(dtype):
            if dtype == bool:
                return 0.0, 1.0
            if np.issubdtype(dtype, np.integer):
                info = np.iinfo(dtype)
                return float(info.min), float(info.max)
            return 0.0, 1.0

        def to_bins(X, lo, hi):
            x = (np.asarray(X, float) - lo) / (hi - lo)
            return np.clip((x * n_bins).astype(int),
                           0, n_bins - 1)

        lo_a, hi_a = class_range(A.dtype)
        lo_r, hi_r = class_range(ref.dtype)
        bins_a = to_bins(A, lo_a, hi_a)
        bins_r = to_bins(ref, lo_r, hi_r)
        hist_a = np.bincount(bins_a.ravel(),
                             minlength=n_bins).astype(float)
        hist_r = np.bincount(bins_r.ravel(),
                             minlength=n_bins).astype(float)
        cdf_a = np.cumsum(hist_a) / max(hist_a.sum(), 1)
        cdf_r = np.cumsum(hist_r) / max(hist_r.sum(), 1)
        # smallest reference bin whose CDF reaches each CDF level
        mapping = np.searchsorted(cdf_r, cdf_a, side="left")
        mapping = np.clip(mapping, 0, n_bins - 1)
        out_bins = mapping[bins_a]
        out = lo_a + out_bins * (hi_a - lo_a + 1) / n_bins \
            if np.issubdtype(A.dtype, np.integer) else \
            lo_a + out_bins / n_bins
        out = cast_to(np.clip(out, lo_a, hi_a), A.dtype)
        if requested >= 2:
            return multi_out(it, [out, hist_r.reshape(-1, 1)])
        return out

    # ------------------------------------------------------ D05 new names
    def _nv_pairs(name, rest):
        nv = {}
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            if t is None or i + 1 >= len(rest):
                err(name, "جفت نام-مقدار می‌خواهد")
            nv[t.lower()] = rest[i + 1]
            i += 2
        return nv

    def fn_graycomatrix(it, args):
        if not args or arr(args[0]) is None:
            err("graycomatrix", "graycomatrix(I) می‌خواهد")
        I = arr(args[0])
        nv = _nv_pairs("graycomatrix", args[1:])
        offset = np.array([[0.0, 1.0]])
        if "offset" in nv:
            offset = np.asarray(nv["offset"], float)
            if offset.ndim == 1:
                offset = offset.reshape(1, -1)
        num_levels = 8
        if "numlevels" in nv:
            num_levels = int(scalar_of("graycomatrix",
                                       nv["numlevels"],
                                       "NumLevels"))
        gray_limits = None
        if "graylimits" in nv and arr(nv["graylimits"]) is not None \
                and arr(nv["graylimits"]).size >= 2:
            gray_limits = np.asarray(nv["graylimits"],
                                     float).ravel()[:2]
        symmetric = False
        if "symmetric" in nv:
            symmetric = bool(np.asarray(nv["symmetric"])
                             .ravel()[0])
        if gray_limits is None:
            if I.dtype == bool:
                gray_limits = np.array([0.0, 1.0])
            elif np.issubdtype(I.dtype, np.integer):
                info = np.iinfo(I.dtype)
                gray_limits = np.array([float(info.min),
                                        float(info.max)])
            else:
                gray_limits = np.array([0.0, 1.0])
        lo, hi = gray_limits
        scaled = np.clip(((np.asarray(I, float) - lo)
                          / (hi - lo) * num_levels).astype(int),
                         0, num_levels - 1)
        m, n = scaled.shape
        glcms = []
        for dr, dc in offset:
            dr, dc = int(dr), int(dc)
            r_src = slice(max(0, -dr), m - max(0, dr))
            r_dst = slice(max(0, dr), m - max(0, -dr))
            c_src = slice(max(0, -dc), n - max(0, dc))
            c_dst = slice(max(0, dc), n - max(0, -dc))
            a = scaled[r_src, c_src].ravel()
            b = scaled[r_dst, c_dst].ravel()
            glcm = np.zeros((num_levels, num_levels))
            np.add.at(glcm, (a, b), 1)
            if symmetric:
                glcm = glcm + glcm.T
            glcms.append(glcm)
        if len(glcms) == 1:
            return glcms[0]
        return np.stack(glcms, axis=2)

    def fn_graycoprops(it, args):
        if not args or arr(args[0]) is None:
            err("graycoprops", "graycoprops(glcm) می‌خواهد")
        G = np.asarray(args[0], float)
        if G.ndim == 2:
            G = G[:, :, None]
        props = ["contrast", "correlation", "energy",
                 "homogeneity"]
        if len(args) > 1:
            t = text_of(args[1])
            if t is not None:
                props = [] if t.lower() == "all" else [t.lower()]
            elif isinstance(args[1], CellArray):
                props = [(text_of(c) or "").lower()
                         for row in args[1].data for c in row]
            if not props:
                props = ["contrast", "correlation", "energy",
                         "homogeneity"]
        names = {"contrast": "Contrast",
                 "correlation": "Correlation",
                 "energy": "Energy",
                 "homogeneity": "Homogeneity"}
        out = {}
        for prop in props:
            if prop not in names:
                err("graycoprops", f"ویژگی ناشناخته: {prop!r}")
            vals = []
            for k in range(G.shape[2]):
                g = G[:, :, k]
                total = g.sum()
                p = g / total if total > 0 else g
                ii, jj = np.mgrid[0:p.shape[0], 0:p.shape[1]]
                if prop == "contrast":
                    vals.append(float(np.sum((ii - jj) ** 2 * p)))
                elif prop == "energy":
                    vals.append(float(np.sum(p ** 2)))
                elif prop == "homogeneity":
                    vals.append(float(np.sum(
                        p / (1 + np.abs(ii - jj)))))
                else:
                    mu_i = float(np.sum(ii * p))
                    mu_j = float(np.sum(jj * p))
                    sd_i = math.sqrt(float(
                        np.sum((ii - mu_i) ** 2 * p)))
                    sd_j = math.sqrt(float(
                        np.sum((jj - mu_j) ** 2 * p)))
                    if sd_i == 0 or sd_j == 0:
                        vals.append(0.0)
                    else:
                        vals.append(float(np.sum(
                            (ii - mu_i) * (jj - mu_j) * p)
                            / (sd_i * sd_j)))
            out[names[prop]] = np.array([vals], float)
        return StructArray(list(out), [[out]])

    def fn_isgray(it, args):
        if not args:
            err("isgray", "isgray(A) می‌خواهد")
        a = arr(args[0])
        ok = a is not None and a.ndim == 2 and (
            a.dtype in (np.uint8, np.uint16, np.int16)
            or (a.dtype in (np.float64, np.float32)
                and a.size > 0 and np.all(a >= 0)
                and np.all(a <= 1)))
        return np.array([[bool(ok)]])

    def fn_isrgb(it, args):
        if not args:
            err("isrgb", "isrgb(A) می‌خواهد")
        a = arr(args[0])
        ok = a is not None and a.ndim == 3 and a.shape[2] == 3 \
            and (a.dtype in (np.uint8, np.uint16, np.int16)
                 or a.dtype in (np.float64, np.float32))
        if ok and a.dtype in (np.float64, np.float32):
            ok = bool(np.all(a >= 0) and np.all(a <= 1))
        return np.array([[bool(ok)]])

    def fn_isind(it, args):
        if not args:
            err("isind", "isind(X) یا isind(X,map) می‌خواهد")
        a = arr(args[0])
        ok = a is not None and a.ndim == 2
        if ok:
            if np.issubdtype(a.dtype, np.integer) \
                    or a.dtype == bool:
                ok = True
            elif a.dtype in (np.float64, np.float32):
                ok = bool(np.all(a >= 1)
                          and np.all(a == np.floor(a)))
            else:
                ok = False
        if ok and len(args) > 1:
            cmap = arr(args[1])
            ok = cmap is not None and cmap.ndim == 2 \
                and cmap.shape[1] == 3
            if ok and a.dtype in (np.float64, np.float32):
                ok = bool(a.size == 0
                          or a.max() <= cmap.shape[0])
        return np.array([[bool(ok)]])

    def fn_isbw(it, args):
        if not args:
            err("isbw", "isbw(A) می‌خواهد")
        a = arr(args[0])
        ok = a is not None and a.ndim == 2 and (
            a.dtype == bool
            or bool(np.all((a == 0) | (a == 1))))
        return np.array([[bool(ok)]])

    def fn_makecform(it, args):
        if not args or text_of(args[0]) is None:
            err("makecform", "makecform(type) می‌خواهد")
        ctype = text_of(args[0]).lower()
        known = {
            "srgb2lab": ("srgb", "lab"), "lab2srgb": ("lab", "srgb"),
            "srgb2xyz": ("srgb", "xyz"), "xyz2srgb": ("xyz", "srgb"),
            "xyz2lab": ("xyz", "lab"), "lab2xyz": ("lab", "xyz"),
            "lab2lch": ("lab", "lch"), "lch2lab": ("lch", "lab"),
            "srgb2cmyk": ("srgb", "cmyk"),
            "cmyk2srgb": ("cmyk", "srgb"),
            "xyz2xyl": ("xyz", "xyl"), "xyl2xyz": ("xyl", "xyz"),
            "xyz2uvl": ("xyz", "uvl"), "uvl2xyz": ("uvl", "xyz"),
            "xyz2upvpl": ("xyz", "upvpl"),
            "upvpl2xyz": ("upvpl", "xyz"),
        }
        if ctype not in known:
            err("makecform", f"نوع ناشناخته: {ctype!r}")
        src, dst = known[ctype]
        encoding = "double"
        if len(args) > 1:
            t = text_of(args[1])
            if t is not None:
                encoding = t.lower()
        cdata = StructArray(["type"], [[{"type": ctype}]])
        d = {"ColorSpace_in": src, "ColorSpace_out": dst,
             "encoding": encoding, "cdata": cdata}
        return StructArray(list(d), [[d]])

    def _srgb_to_xyz(rgb):
        lin = np.where(rgb <= 0.04045, rgb / 12.92,
                       ((rgb + 0.055) / 1.055) ** 2.4)
        M = np.array([[0.4124, 0.3576, 0.1805],
                      [0.2126, 0.7152, 0.0722],
                      [0.0193, 0.1192, 0.9505]])
        return lin @ M.T

    def _xyz_to_srgb(xyz):
        Minv = np.array([[3.2406, -1.5372, -0.4986],
                         [-0.9689, 1.8758, 0.0415],
                         [0.0557, -0.2040, 1.0570]])
        lin = xyz @ Minv.T
        return np.where(lin <= 0.0031308, 12.92 * lin,
                        1.055 * np.clip(lin, 0, None) ** (1 / 2.4)
                        - 0.055)

    _WHITE = np.array([0.95047, 1.0, 1.08883])

    def _xyz_to_lab(xyz):
        t = xyz / _WHITE
        f = np.where(t > 0.008856, np.cbrt(np.clip(t, 0, None)),
                     7.787 * t + 16 / 116)
        L = 116 * f[..., 1] - 16
        a = 500 * (f[..., 0] - f[..., 1])
        b = 200 * (f[..., 1] - f[..., 2])
        return np.stack([L, a, b], axis=-1)

    def _lab_to_xyz(lab):
        fy = (lab[..., 0] + 16) / 116
        fx = fy + lab[..., 1] / 500
        fz = fy - lab[..., 2] / 200
        f = np.stack([fx, fy, fz], axis=-1)
        t = np.where(f ** 3 > 0.008856, f ** 3,
                     (f - 16 / 116) / 7.787)
        return t * _WHITE

    def fn_applycform(it, args):
        if len(args) < 2 or arr(args[0]) is None:
            err("applycform", "applycform(I,cform) می‌خواهد")
        d = fields_of(args[1])
        if d is None or "cdata" not in d:
            err("applycform", "ساختار makecform می‌خواهد")
        cd = d["cdata"]
        if isinstance(cd, StructArray):
            cd = fields_of(cd) or {}
        ctype = (cd or {}).get("type", "")
        A = arr(args[0])
        was_uint8 = A.dtype == np.uint8
        X = np.asarray(A, float)
        if was_uint8 and ctype.startswith("srgb"):
            X = X / 255.0
        if ctype == "srgb2lab":
            lab = _xyz_to_lab(_srgb_to_xyz(np.clip(X, 0, 1)))
            if was_uint8:
                enc = np.empty_like(lab)
                enc[..., 0] = lab[..., 0] * 255 / 100
                enc[..., 1] = lab[..., 1] + 128
                enc[..., 2] = lab[..., 2] + 128
                return np.clip(np.round(enc), 0, 255) \
                    .astype(np.uint8)
            return lab
        if ctype == "lab2srgb":
            lab = X.copy()
            if was_uint8:
                lab = lab.astype(float)
                lab[..., 0] = lab[..., 0] * 100 / 255
                lab[..., 1] -= 128
                lab[..., 2] -= 128
            rgb = np.clip(_xyz_to_srgb(_lab_to_xyz(lab)), 0, 1)
            if was_uint8:
                return np.round(rgb * 255).astype(np.uint8)
            return rgb
        if ctype == "srgb2xyz":
            return _srgb_to_xyz(np.clip(X, 0, 1))
        if ctype == "xyz2srgb":
            rgb = np.clip(_xyz_to_srgb(X), 0, 1)
            if was_uint8:
                return np.round(rgb * 255).astype(np.uint8)
            return rgb
        if ctype == "xyz2lab":
            return _xyz_to_lab(X)
        if ctype == "lab2xyz":
            return _lab_to_xyz(X)
        if ctype == "lab2lch":
            C = np.hypot(X[..., 1], X[..., 2])
            h = np.degrees(np.arctan2(X[..., 2], X[..., 1])) % 360
            return np.stack([X[..., 0], C, h], axis=-1)
        if ctype == "lch2lab":
            a = X[..., 1] * np.cos(np.radians(X[..., 2]))
            b = X[..., 1] * np.sin(np.radians(X[..., 2]))
            return np.stack([X[..., 0], a, b], axis=-1)
        err("applycform", f"تبدیل پشتیبانی‌نشده: {ctype!r}")

    def fn_imcontour(it, args):
        if not args or arr(args[0]) is None:
            err("imcontour", "imcontour(I) می‌خواهد")
        I = np.asarray(args[0], float)
        if I.ndim != 2:
            err("imcontour", "I دوبعدی است")
        levels = None
        n_levels = 10
        for o in args[1:]:
            if arr(o) is not None:
                v = np.asarray(o, float).ravel()
                if v.size == 1:
                    n_levels = int(v[0])
                elif v.size > 1:
                    levels = v
        if levels is None:
            lo, hi = float(I.min()), float(I.max())
            if hi <= lo:
                return np.zeros((2, 0))
            levels = np.linspace(lo, hi, n_levels + 2)[1:-1]
        cols = []
        m, n = I.shape
        for lev in levels:
            segments = []
            for r in range(m - 1):
                for c in range(n - 1):
                    corners = [(r, c), (r, c + 1),
                               (r + 1, c + 1), (r + 1, c)]
                    vals = [I[p] for p in corners]
                    pts = []
                    for k in range(4):
                        p, q = corners[k], corners[(k + 1) % 4]
                        vp, vq = vals[k], vals[(k + 1) % 4]
                        if (vp - lev) * (vq - lev) < 0:
                            t = (lev - vp) / (vq - vp)
                            pts.append((p[1] + t * (q[1] - p[1]) + 1,
                                        p[0] + t * (q[0] - p[0]) + 1))
                    if len(pts) >= 2:
                        segments.append(pts[:2])
            # chain segments into polylines by shared endpoints
            used = [False] * len(segments)
            for si, seg in enumerate(segments):
                if used[si]:
                    continue
                used[si] = True
                line = [seg[0], seg[1]]
                grew = True
                while grew:
                    grew = False
                    for sj, other in enumerate(segments):
                        if used[sj]:
                            continue
                        for end, pt in ((0, line[0]),
                                        (-1, line[-1])):
                            for oi in (0, 1):
                                if abs(other[oi][0] - pt[0]) < 1e-9 \
                                        and abs(other[oi][1]
                                                - pt[1]) < 1e-9:
                                    new_pt = other[1 - oi]
                                    if end == 0:
                                        line.insert(0, new_pt)
                                    else:
                                        line.append(new_pt)
                                    used[sj] = True
                                    grew = True
                                    break
                            if used[sj]:
                                break
                cols.append(np.array([[lev, len(line)]] + [
                    [x, y] for x, y in line], float).T)
        if not cols:
            return np.zeros((2, 0))
        return np.hstack(cols)

    def fn_bwferet(it, args):
        if not args or arr(args[0]) is None:
            err("bwferet", "bwferet(BW) می‌خواهد")
        BW = np.asarray(args[0]) != 0
        props = []
        for o in args[1:]:
            t = text_of(o)
            if t is not None:
                props.append(t.lower())
            elif isinstance(o, CellArray):
                props += [(text_of(c) or "").lower()
                          for row in o.data for c in row]
        if not props or "all" in props:
            props = ["maxferetproperties", "minferetproperties"]
        L, nobj = label_components(BW, 8)
        elems = []
        fields = []
        for k in range(1, nobj + 1):
            (max_d, max_ang, max_c,
             min_d, min_ang, min_c) = _feret(L == k)
            e = {}
            if "maxferetproperties" in props:
                e["MaxDiameter"] = sc(max_d)
                e["MaxAngle"] = sc(max_ang)
                e["MaxCoordinates"] = max_c
            if "minferetproperties" in props:
                e["MinDiameter"] = sc(min_d)
                e["MinAngle"] = sc(min_ang)
                e["MinCoordinates"] = min_c
            elems.append(e)
            for f in e:
                if f not in fields:
                    fields.append(f)
        return StructArray(fields, [[e] for e in elems])

    def _edt_1d(f):
        """Felzenszwalb 1-D squared distance transform."""
        n = len(f)
        d = np.zeros(n)
        v = np.zeros(n, dtype=int)
        z = np.zeros(n + 1)
        k = 0
        v[0] = 0
        z[0] = -1e20
        z[1] = 1e20
        for q in range(1, n):
            s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) \
                / (2 * q - 2 * v[k])
            while s <= z[k]:
                k -= 1
                s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) \
                    / (2 * q - 2 * v[k])
            k += 1
            v[k] = q
            z[k] = s
            z[k + 1] = 1e20
        k = 0
        for q in range(n):
            while z[k + 1] < q:
                k += 1
            d[q] = (q - v[k]) ** 2 + f[v[k]]
        return d

    def fn_bwulterode(it, args):
        if not args or arr(args[0]) is None:
            err("bwulterode", "bwulterode(BW) می‌خواهد")
        BW = np.asarray(args[0]) != 0
        method = "euclidean"
        conn = 8
        for o in args[1:]:
            t = text_of(o)
            if t is not None:
                method = t.lower()
            elif arr(o) is not None and arr(o).size == 1:
                conn = int(arr(o).ravel()[0])
        if not BW.any():
            return np.zeros(BW.shape, bool)
        big = 1e9
        if method == "euclidean":
            f = np.where(BW, big, 0.0)
            tmp = np.apply_along_axis(_edt_1d, 0, f)
            dist = np.sqrt(np.apply_along_axis(_edt_1d, 1, tmp))
        elif method in ("cityblock", "chessboard",
                        "quasi-euclidean"):
            diag = {"cityblock": None, "chessboard": 1.0,
                    "quasi-euclidean": math.sqrt(2)}[method]
            dist = np.where(BW, np.inf, 0.0)
            m, n = BW.shape
            heap = [(0.0, int(r), int(c))
                    for r, c in np.argwhere(~BW)]
            heapq.heapify(heap)
            steps = [(-1, 0, 1.0), (1, 0, 1.0),
                     (0, -1, 1.0), (0, 1, 1.0)]
            if diag is not None:
                steps += [(-1, -1, diag), (-1, 1, diag),
                          (1, -1, diag), (1, 1, diag)]
            while heap:
                dcur, r, c = heapq.heappop(heap)
                if dcur > dist[r, c]:
                    continue
                for dr, dc, w in steps:
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < m and 0 <= cc < n \
                            and dcur + w < dist[rr, cc]:
                        dist[rr, cc] = dcur + w
                        heapq.heappush(heap,
                                       (dcur + w, rr, cc))
        else:
            err("bwulterode", f"روش ناشناخته: {method!r}")
        # ultimate erosion: regional maxima of the distance
        # transform inside BW (plateaus with no higher neighbour)
        out = np.zeros(BW.shape, bool)
        seen = np.zeros(BW.shape, bool)
        m, n = BW.shape
        neigh = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if conn == 8:
            neigh += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for r in range(m):
            for c in range(n):
                if not BW[r, c] or seen[r, c]:
                    continue
                # flood the equal-distance plateau
                plateau = [(r, c)]
                seen[r, c] = True
                head = 0
                higher = False
                while head < len(plateau):
                    pr, pc = plateau[head]
                    head += 1
                    for dr, dc in neigh:
                        rr, cc = pr + dr, pc + dc
                        if 0 <= rr < m and 0 <= cc < n \
                                and BW[rr, cc]:
                            if dist[rr, cc] > dist[r, c] + 1e-9:
                                higher = True
                            elif abs(dist[rr, cc]
                                     - dist[r, c]) <= 1e-9 \
                                    and not seen[rr, cc]:
                                seen[rr, cc] = True
                                plateau.append((rr, cc))
                if not higher:
                    for pr, pc in plateau:
                        out[pr, pc] = True
        return out

    def fn_imdistline(it, args):
        x = y = None
        rest = [o for o in args if arr(o) is not None]
        if len(rest) >= 2:
            x = np.asarray(rest[-2], float).ravel()
            y = np.asarray(rest[-1], float).ravel()
        if x is None or x.size < 2 or y.size < 2:
            x = np.array([10.0, 100.0])
            y = np.array([10.0, 100.0])
        pos = np.array([[x[0], y[0]], [x[1], y[1]]], float)
        d = {"Position": pos,
             "Distance": sc(float(np.hypot(x[1] - x[0],
                                           y[1] - y[0])))}
        return StructArray(list(d), [[d]])

    def _window_limits(ins, tgt, offsets=None):
        m, n = ins[0], ins[1]
        hm, hn = tgt[0], tgt[1]
        if offsets is None:
            c0 = int(np.random.default_rng().integers(
                0, max(1, int(n - hn) + 1)))
            r0 = int(np.random.default_rng().integers(
                0, max(1, int(m - hm) + 1)))
        else:
            r0, c0 = offsets
        x0 = c0 + 0.5
        y0 = r0 + 0.5
        return _rectangle((x0, x0 + hn - 1), (y0, y0 + hm - 1))

    def fn_random_crop_window(it, args):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            err("randomCropWindow2d",
                "randomCropWindow2d(inputSize,targetSize) می‌خواهد")
        ins = np.asarray(args[0], float).ravel()
        tgt = np.asarray(args[1], float).ravel()
        if tgt[0] > ins[0] or tgt[1] > ins[1]:
            err("randomCropWindow2d",
                "اندازهٔ هدف از ورودی بزرگ‌تر است")
        return _window_limits(ins, tgt)

    def fn_random_window(it, args):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            err("randomWindow2d",
                "randomWindow2d(inputSize,windowSize) می‌خواهد")
        ins = np.asarray(args[0], float).ravel()
        tgt = np.asarray(args[1], float).ravel()
        if tgt[0] > ins[0] or tgt[1] > ins[1]:
            err("randomWindow2d",
                "اندازهٔ پنجره از ورودی بزرگ‌تر است")
        return _window_limits(ins, tgt)

    def fn_center_crop_3d(it, args):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            err("centerCropWindow3d",
                "centerCropWindow3d(inputSize,targetSize) می‌خواهد")
        ins = np.asarray(args[0], float).ravel()
        tgt = np.asarray(args[1], float).ravel()
        if ins.size < 3 or tgt.size < 3:
            err("centerCropWindow3d", "اندازه‌ها سه‌تایی‌اند")
        lims = []
        for axis in range(3):
            start = (ins[axis] - tgt[axis]) / 2 + 0.5
            lims.append(np.array([[start, start + tgt[axis] - 1]],
                                 float))
        d = {"XLimits": lims[1], "YLimits": lims[0],
             "ZLimits": lims[2]}
        return StructArray(list(d), [[d]])

    # ------------------------------------------------------ wiring
    HANDLERS = {
        "graydist": h_graydist,
        "imresize": h_imresize,
        "bwmorph": h_bwmorph,
        "strel": h_strel,
        "translate": h_translate,
        "bwboundaries": h_bwboundaries,
        "edge": h_edge,
        "rgb2ind": h_rgb2ind,
        "gray2ind": h_gray2ind,
        "ind2rgb": h_ind2rgb,
        "centerCropWindow2d": h_center_crop,
        "imcrop": h_imcrop,
        "regionprops": h_regionprops,
        "iradon": h_iradon,
        "entropyfilt": h_entropyfilt,
        "imboxfilt": h_imboxfilt,
        "imgaussfilt": h_imgaussfilt,
        "imhistmatch": h_imhistmatch,
    }

    if not getattr(_mr, "_compat1262_installed", False):
        _mr._compat1262_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            handler = HANDLERS.get(name)
            if handler is not None and guarded(self, name):
                out = handler(self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    def entry(help_text, fn, max_args=1, n_out=1):
        return (fn, help_text, (max_args, n_out), "پردازش تصویر")

    return {
        "isflat": entry(
            "تخت‌بودن عنصر ساختاری: isflat(SE) — درست اگر SE تخت باشد\nمثال: isflat(strel('square',3))",
            fn_isflat),
        "graycomatrix": entry(
            "ماتریس هم‌رخدادی سطح خاکستری: graycomatrix(I,'Offset',"
            "[0 1],'NumLevels',8) — شمار جفت‌های پیکسلی\nمثال: graycomatrix([0 1;1 0],'NumLevels',2)",
            fn_graycomatrix, 9),
        "graycoprops": entry(
            "ویژگی‌های ماتریس هم‌رخدادی: graycoprops(glcm) — "
            "Contrast, Correlation, Energy, Homogeneity\nمثال: graycoprops(graycomatrix([0 1;1 0],'NumLevels',2))",
            fn_graycoprops, 2),
        "isgray": entry(
            "آیا ورودی تصویر خاکستری است؟ isgray(A) — منطقی\nمثال: isgray([0 0.5;1 0])", fn_isgray),
        "isrgb": entry(
            "آیا ورودی تصویر رنگی RGB است؟ isrgb(A) — منطقی\nمثال: isrgb(zeros(2,2,3))", fn_isrgb),
        "isind": entry(
            "تصویر نمایه‌ای است؟ isind(X) یا isind(X,map)\nمثال: isind(uint8([0 1]),[0 0 0;1 1 1])",
            fn_isind, 2),
        "isbw": entry(
            "آیا ورودی تصویر دودویی است؟ isbw(A) — منطقی\nمثال: isbw(logical([1 0;0 1]))", fn_isbw),
        "makecform": entry(
            "ساختار تبدیل رنگ: makecform('srgb2lab')\nمثال: makecform('srgb2lab')",
            fn_makecform, 3),
        "applycform": entry(
            "اعمال تبدیل رنگ: applycform(I,cform)\nمثال: applycform(zeros(1,1,3),makecform('srgb2lab'))",
            fn_applycform, 2),
        "imcontour": entry(
            "خطوط تراز تصویر: C = imcontour(I,n) — ماتریس تراز\nمثال: imcontour([0 1;1 0],1)",
            fn_imcontour, 3),
        "bwferet": entry(
            "قطرهای فرهٔ اشیا: bwferet(BW) — بیشینه و کمینهٔ قطر "
            "فره با زاویه و مختصات\nمثال: bwferet(logical([1 1;1 1]))", fn_bwferet, 3),
        "bwulterode": entry(
            "فرسایش نهایی: bwulterode(BW) — بیشینه‌های منطقه‌ای "
            "تبدیل فاصله\nمثال: bwulterode(logical(ones(3)))", fn_bwulterode, 3),
        "imdistline": entry(
            "ابزار اندازه‌گیری فاصله: imdistline(x,y) — ساختار "
            "Position و Distance\nمثال: imdistline([0 3],[0 4])", fn_imdistline, 3),
        "randomCropWindow2d": entry(
            "پنجرهٔ برش تصادفی: randomCropWindow2d(inputSize,"
            "targetSize) — Rectangle با XLimits و YLimits\nمثال: randomCropWindow2d([10 10],[4 4])",
            fn_random_crop_window, 2),
        "randomWindow2d": entry(
            "پنجرهٔ تصادفی: randomWindow2d(inputSize,windowSize)\nمثال: randomWindow2d([10 10],[4 4])",
            fn_random_window, 2),
        "centerCropWindow3d": entry(
            "پنجرهٔ برش مرکزی سه‌بعدی: centerCropWindow3d("
            "inputSize,targetSize) — Cuboid با XLimits، YLimits، "
            "ZLimits\nمثال: centerCropWindow3d([10 10 10],[4 4 4])",
            fn_center_crop_3d, 2),
    }
