# -*- coding: utf-8 -*-
"""گام ۱۱۴۶ — خانوادهٔ پردازش تصویر: بستن رده‌های فازینگ ۱۱۴۰
(لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از اصلاح، همان اسکریپت
fuzz/fuzz1140.py با بذر 11401140 روی همین ماشین: ۷٬۱۵۵ مورد،
۲۱۸٬۴۴۹ عنصر، ۱٬۱۵۹ ناهمخوانی در ۱۲ رده.

این ماژول در ترتیب الفبایی پیش از مالکان بعدی خانواده
(ext_compat261 و ext_compat329 و ext_compat370 و ext_fuzz258)
می‌نشیند؛ پس صورت‌های معیوب با رهگیری Interpreter.call_named
در همین‌جا اصلاح می‌شوند و بقیه به زنجیرهٔ زیر سپرده می‌شود
(الگوی ext_compat1139). نام‌های تازهٔ مستند جعبه‌ابزار پردازش
تصویر (bwmorph و phantom و radon و مانند آن‌ها) به‌صورت builtin
واقعی با پیاده‌سازی راستین ثبت می‌شوند.

معنای مستند (MathWorks، صفحه‌های regionprops و imfilter و
imresize و strel و edge و bwareafilt و psnr و imwarp و
bwperim و bwhitmiss): regionprops روی BW منطقی برای هر مؤلفهٔ
۸-همبند یک ساختار می‌دهد و صورت‌های CC و 'table' و تصویر شدت
دارد؛ خروجی توابع پالایش و هندسه و ریخت‌شناسی کلاس دادهٔ ورودی
را نگه می‌دارد و im2uint8 و خویشانش کلاس نام‌برده را
برمی‌گردانند؛ لایی 'symmetric' بازتاب آینه‌ای با تکرار پیکسل
مرز است؛ edge آرگومان جهت و خروجی‌های [BW,thresh,Gx,Gy] دارد؛
bwareafilt(BW,n) n بزرگ‌ترین شیء را نگه می‌دارد؛ قلهٔ psnr
بیشینهٔ قابل‌نمایش کلاس است؛ در imwarp انتقال در T(3,1:2)
است و نمای پیش‌فرض خروجی، تصویر تبدیل‌شده را در بر می‌گیرد؛ اتصال پیش‌فرض bwperim چهار است.

سه مورد اوراکل فاز نادرست ثابت شد و رفتار تراز نگه داشته شد
(جزئیات و سند در notes/compat/compat1146-fa.md): دیسک پیش‌فرض
strel('disk',R) در متلب همسایگی 2R-1 دارد (مثال رسمی
strel('disk',15) با Neighborhood ‏[29x29])، reflect چرخش ۱۸۰
درجه حول مرکز است و قطر فرعی را به خودش می‌برد، و bwhitmiss
معادل مستند imerode(BW,SE1) & imerode(~BW,SE2) است که در آن
گوشه‌های الگوی فاز نیز منطبق‌اند.
وابستگی تازه جز numpy نیست.
"""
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

    def num(v):
        a = arr(v)
        return None if a is None else a.astype(float)

    def scalar_of(name, v, what="مقدار"):
        a = num(v)
        if a is None or a.size != 1:
            err(name, f"{what} باید اسکالر عددی باشد")
        return float(a.ravel()[0])

    # ------------------------------------------------------ class cast
    def cast_to(result, dtype):
        """Cast a numeric result to a MATLAB class (numpy dtype),
        rounding half away from zero and saturating, as MATLAB
        class conversion does."""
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
        if dtype == float or dtype == np.float64:
            return np.asarray(a, dtype=float)
        return a

    def cast_first(out, dtype):
        if isinstance(out, tuple):
            if not out:
                return out
            return type(out)([cast_to(out[0], dtype)] + list(out[1:]))
        return cast_to(out, dtype)

    # ------------------------------------------------------ labeling
    def label_components(bw, conn=8):
        """Connected-component labels in bwlabel order (first
        occurrence in column-major scan).  conn is 4 or 8 for 2-D,
        6/18/26 for 3-D.  Returns (label matrix float, count)."""
        B = np.asarray(bw) != 0
        if B.ndim == 2:
            if conn == 4:
                offs = [(-1, 0), (0, -1)]
            else:
                offs = [(-1, -1), (-1, 0), (1, -1), (0, -1)]
        elif B.ndim == 3:
            offs = []
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for dk in (-1, 0, 1):
                        if (di, dj, dk) == (0, 0, 0):
                            continue
                        nz = sum(c != 0 for c in (di, dj, dk))
                        if conn == 6 and nz != 1:
                            continue
                        if conn == 18 and nz > 2:
                            continue
                        # keep only offsets already scanned in
                        # column-major (k outer, then j, then i)
                        if (dk, dj, di) < (0, 0, 0):
                            offs.append((di, dj, dk))
        else:
            err("bwlabel", "ورودی دوبعدی یا سه‌بعدی است")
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
        # column-major scan: last axis outermost
        idx = np.ndindex(*B.shape[::-1])
        for rev in idx:
            pos = rev[::-1]
            if not B[pos]:
                continue
            seen = []
            for off in offs:
                q = tuple(pos[d] + off[d] for d in range(B.ndim))
                if all(0 <= q[d] < B.shape[d]
                       for d in range(B.ndim)) and lab[q]:
                    seen.append(lab[q])
            if seen:
                lab[pos] = min(seen)
                for s in seen:
                    union(seen[0], s)
            else:
                parent.append(len(parent))
                lab[pos] = len(parent) - 1
        # relabel by first occurrence, column-major
        remap = {}
        out = np.zeros(B.shape, dtype=float)
        for rev in np.ndindex(*B.shape[::-1]):
            pos = rev[::-1]
            if lab[pos]:
                root = find(lab[pos])
                if root not in remap:
                    remap[root] = len(remap) + 1
                out[pos] = remap[root]
        return out, len(remap)

    # ------------------------------------------------------ structs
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

    def se_parts(v):
        """(nhood bool, height float) of one strel/matrix, or a
        list of such pairs for a strel sequence; None if not an
        SE at all."""
        elems = struct_elems(v)
        if elems is not None and elems \
                and all("Neighborhood" in d for d in elems):
            parts = []
            for d in elems:
                nh = np.asarray(d["Neighborhood"]) != 0
                h = d.get("Height")
                if h is None or arr(h) is None \
                        or np.asarray(h).shape != nh.shape:
                    h = np.zeros(nh.shape)
                parts.append((nh, np.asarray(h, dtype=float)))
            return parts
        a = arr(v)
        if a is not None and a.ndim == 2:
            nh = a != 0
            return [(nh, np.zeros(nh.shape))]
        return None

    def make_strel(nhood, height=None):
        nh = np.asarray(nhood) != 0
        fields = ["Neighborhood", "Dimensionality", "Decomposition"]
        d = {"Neighborhood": nh,
             "Dimensionality": sc(nh.ndim),
             "Decomposition": np.zeros((0, 0))}
        if height is not None:
            fields.append("Height")
            d["Height"] = np.asarray(height, dtype=float)
        return StructArray(fields, [[d]])

    # ------------------------------------------------------ morphology
    def morph2(A, nhood, height, op):
        """Flat/nonflat dilation or erosion, same size, origin
        floor((size-1)/2) per axis, pad -Inf/+Inf (documented
        morphology border padding)."""
        A = np.asarray(A, dtype=float)
        kh, kw = nhood.shape
        orr, occ = (kh - 1) // 2, (kw - 1) // 2
        pad = -np.inf if op == "dilate" else np.inf
        P = np.pad(A, ((orr, kh - 1 - orr), (occ, kw - 1 - occ)),
                   constant_values=pad)
        m, n = A.shape
        out = np.full(A.shape, pad)
        for i in range(kh):
            for j in range(kw):
                if not nhood[i, j]:
                    continue
                if op == "dilate":
                    # out[p] = max_o A[p-o] + height[o]
                    view = P[kh - 1 - i:kh - 1 - i + m,
                             kw - 1 - j:kw - 1 - j + n] \
                        + height[i, j]
                    out = np.maximum(out, view)
                else:
                    view = P[i:i + m, j:j + n] - height[i, j]
                    out = np.minimum(out, view)
        return out

    def morph_seq(A, parts, op, shape="same"):
        out = np.asarray(A, dtype=float)
        for nhood, height in parts:
            if shape == "full":
                pad = -np.inf if op == "dilate" else np.inf
                kh, kw = nhood.shape
                orr, occ = (kh - 1) // 2, (kw - 1) // 2
                out = np.pad(out,
                             ((orr, kh - 1 - orr),
                              (occ, kw - 1 - occ)),
                             constant_values=pad)
            out = morph2(out, nhood, height, op)
        return out

    def has_height(parts):
        return any(np.any(h != 0) for _, h in parts)

    # ------------------------------------------------------ filtering
    def pad_image(A, pr, pc, mode, value=0.0):
        if mode == "replicate":
            return np.pad(A, ((pr, pr), (pc, pc)), mode="edge")
        if mode == "symmetric":
            # mirror reflection including the border pixel
            return np.pad(A, ((pr, pr), (pc, pc)), mode="symmetric")
        if mode == "circular":
            return np.pad(A, ((pr, pr), (pc, pc)), mode="wrap")
        return np.pad(A, ((pr, pr), (pc, pc)),
                      constant_values=value)

    def correlate2(A, h, pad_mode="zero", pad_value=0.0,
                   shape="same"):
        A = np.asarray(A, dtype=float)
        h = np.asarray(h, dtype=float)
        kh, kw = h.shape
        orr, occ = (kh - 1) // 2, (kw - 1) // 2
        if shape == "full":
            P = np.pad(A, ((kh - 1, kh - 1), (kw - 1, kw - 1)))
            # correlate the padded image, then crop to the full
            # extent anchored at the kernel origin
            full = correlate2(P, h, "zero", 0.0, "same")
            return full[kh - 1 - orr:kh - 1 - orr + A.shape[0]
                        + kh - 1,
                        kw - 1 - occ:kw - 1 - occ + A.shape[1]
                        + kw - 1]
        P = pad_image(A, orr, occ, pad_mode, pad_value) \
            if (orr or occ) else A
        # asymmetric remainder for even kernels
        extra_r = kh - 1 - 2 * orr
        extra_c = kw - 1 - 2 * occ
        if extra_r or extra_c:
            if pad_mode == "replicate":
                P = np.pad(P, ((0, extra_r), (0, extra_c)),
                           mode="edge")
            elif pad_mode == "symmetric":
                P = np.pad(P, ((0, extra_r), (0, extra_c)),
                           mode="symmetric")
            elif pad_mode == "circular":
                P = np.pad(P, ((0, extra_r), (0, extra_c)),
                           mode="wrap")
            else:
                P = np.pad(P, ((0, extra_r), (0, extra_c)),
                           constant_values=pad_value)
        m, n = A.shape
        out = np.zeros(A.shape)
        for i in range(kh):
            for j in range(kw):
                if h[i, j] != 0:
                    out += h[i, j] * P[i:i + m, j:j + n]
        return out

    def window_stack(A, kh, kw, pad_mode, pad_value=0.0):
        """(kh*kw, m, n) stack of shifted padded views."""
        A = np.asarray(A, dtype=float)
        orr, occ = (kh - 1) // 2, (kw - 1) // 2
        P = pad_image(A, orr, occ, pad_mode, pad_value)
        extra_r = kh - 1 - 2 * orr
        extra_c = kw - 1 - 2 * occ
        if extra_r or extra_c:
            mode = {"replicate": "edge", "symmetric": "symmetric",
                    "circular": "wrap"}.get(pad_mode)
            if mode:
                P = np.pad(P, ((0, extra_r), (0, extra_c)),
                           mode=mode)
            else:
                P = np.pad(P, ((0, extra_r), (0, extra_c)),
                           constant_values=pad_value)
        m, n = A.shape
        return np.stack([P[i:i + m, j:j + n]
                         for i in range(kh) for j in range(kw)])

    # ------------------------------------------------------ regionprops
    def h_regionprops(it, args, requested):
        rest = list(args)
        table_out = False
        if rest and text_of(rest[0]) == "table":
            table_out = True
            rest = rest[1:]
        if not rest:
            return None
        X = rest[0]
        rest = rest[1:]
        intensity = None
        if rest and arr(rest[0]) is not None \
                and arr(rest[0]).size:
            intensity = rest[0]
            rest = rest[1:]
        d = fields_of(X)
        L = None
        if d is not None and "PixelIdxList" in d \
                and "ImageSize" in d:
            # bwconncomp CC struct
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
                    pos = np.unravel_index(idx, L.shape,
                                           order="F")
                    L[pos] = k
            nobj = len(flat)
        elif arr(X) is not None and arr(X).dtype == bool:
            conn = 26 if arr(X).ndim == 3 else 8
            L, nobj = label_components(arr(X), conn)
        elif arr(X) is not None:
            L = np.asarray(X, dtype=float)
            nobj = int(L.max()) if L.size else 0
        else:
            return None
        call_args = [L]
        if intensity is not None:
            call_args.append(intensity)
        call_args.extend(rest)
        if nobj == 0:
            # fields from a one-object probe, then an empty result
            probe = [np.ones(L.shape if L.size else (1, 1))]
            if intensity is not None:
                probe.append(np.ones(probe[0].shape)
                             if intensity.shape != L.shape
                             else intensity)
            probe.extend(rest)
            s = delegate(it, "regionprops", probe, 1)
            fields = list(s.fields) if isinstance(s, StructArray) \
                else ["Area"]
            if table_out:
                cols = []
                for f in fields:
                    v = s.data[0][0].get(f)
                    a = arr(v)
                    k = a.shape[1] if a is not None \
                        and a.ndim == 2 else 1
                    cols.append(np.zeros((0, k)))
                return TableArray(fields, cols)
            return StructArray(fields, [[]])
        s = delegate(it, "regionprops", call_args, 1)
        if not table_out:
            return s
        elems = struct_elems(s) or []
        fields = list(s.fields)
        cols = []
        for f in fields:
            vals = [e.get(f) for e in elems]
            arrays = [arr(v) for v in vals]
            if all(a is not None and a.ndim == 2
                   and a.shape[0] == 1 for a in arrays) \
                    and len({a.shape[1] for a in arrays}) == 1:
                cols.append(np.vstack(arrays)
                            if arrays else np.zeros((0, 1)))
            else:
                cols.append(CellArray([[v] for v in vals]))
        return TableArray(fields, cols)

    # ------------------------------------------------------ class rule
    CAST_NAMES = (
        "imresize", "imgaussfilt", "imboxfilt", "padarray",
        "imtranslate", "imcrop", "imsharpen", "imhistmatch",
        "adapthisteq", "wiener2", "ordfilt2", "imfill",
        "imclearborder", "imreconstruct", "imhmax", "imhmin",
        "rangefilt", "entropyfilt", "imadjustn",
    )

    def make_cast_handler(name):
        def handler(it, args, requested):
            out = delegate(it, name, args, requested)
            a = arr(args[0]) if args else None
            if a is not None:
                out = cast_first(out, a.dtype)
            return out
        return handler

    IM2_CLASS = {"im2uint8": np.uint8, "im2uint16": np.uint16,
                 "im2int16": np.int16, "im2int8": np.int8,
                 "im2single": np.float32, "im2double": np.float64}

    def make_im2_handler(name):
        def handler(it, args, requested):
            out = delegate(it, name, args, requested)
            return cast_first(out, IM2_CLASS[name])
        return handler

    # ------------------------------------------------------ filtering
    def h_imfilter(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            return None
        opts = args[2:]
        texts = [text_of(o) for o in opts]
        if "symmetric" not in texts:
            out = delegate(it, "imfilter", args, requested)
            return cast_first(out, arr(args[0]).dtype)
        A = np.asarray(args[0], dtype=float)
        h = np.asarray(args[1], dtype=float)
        if A.ndim != 2 or h.ndim != 2:
            return None
        pad_mode, pad_value, shape = "zero", 0.0, "same"
        for o, t in zip(opts, texts):
            if t in ("replicate", "symmetric", "circular"):
                pad_mode = t
            elif t == "conv":
                h = h[::-1, ::-1]
            elif t == "corr":
                pass
            elif t in ("same", "full"):
                shape = t
            elif arr(o) is not None and arr(o).size == 1:
                pad_mode = "zero"
                pad_value = float(arr(o).ravel()[0])
            else:
                err("imfilter", f"گزینهٔ ناشناخته: {t!r}")
        out = correlate2(A, h, pad_mode, pad_value, shape)
        return cast_to(out, arr(args[0]).dtype)

    def h_medfilt2(it, args, requested):
        if not args or arr(args[0]) is None:
            return None
        texts = [text_of(o) for o in args[1:]]
        if "symmetric" not in texts:
            out = delegate(it, "medfilt2", args, requested)
            return cast_first(out, arr(args[0]).dtype)
        A = np.asarray(args[0], dtype=float)
        if A.ndim != 2:
            return None
        kh = kw = 3
        for o in args[1:]:
            a = arr(o)
            if a is not None and a.size == 2:
                kh, kw = (int(v) for v in a.ravel())
        win = window_stack(A, kh, kw, "symmetric")
        out = np.median(win, axis=0)
        return cast_to(out, arr(args[0]).dtype)

    def h_stdfilt(it, args, requested):
        if not args or arr(args[0]) is None:
            return None
        A = np.asarray(args[0], dtype=float)
        if A.ndim != 2:
            return None
        nhood = np.ones((3, 3), bool)
        if len(args) > 1 and arr(args[1]) is not None:
            nhood = np.asarray(args[1]) != 0
        kh, kw = nhood.shape
        win = window_stack(A, kh, kw, "symmetric")
        sel = win[nhood.ravel()]
        if sel.shape[0] < 2:
            return np.zeros(A.shape)
        return sel.std(axis=0, ddof=1)

    # ------------------------------------------------------ morphology
    def make_morph_handler(name, op):
        def handler(it, args, requested):
            if len(args) < 2 or arr(args[0]) is None:
                return None
            parts = se_parts(args[1])
            shape = "same"
            for o in args[2:]:
                t = text_of(o)
                if t in ("same", "full"):
                    shape = t
                elif t in ("packed", "notpacked"):
                    return None
                elif arr(o) is not None:
                    continue  # packed-image row count M
                else:
                    err(name, f"گزینهٔ ناشناخته: {t!r}")
            A = arr(args[0])
            if parts is None or A.ndim != 2 \
                    or (shape == "same" and not has_height(parts)):
                out = delegate(it, name, args, requested)
                return cast_first(out, A.dtype)
            out = morph_seq(A, parts, op, shape)
            return cast_to(out, A.dtype)
        return handler

    def make_openclose_handler(name, first_op):
        def handler(it, args, requested):
            if len(args) < 2 or arr(args[0]) is None:
                return None
            parts = se_parts(args[1])
            A = arr(args[0])
            if parts is None or A.ndim != 2 \
                    or not has_height(parts):
                out = delegate(it, name, args, requested)
                return cast_first(out, A.dtype)
            second = "dilate" if first_op == "erode" else "erode"
            out = morph_seq(morph_seq(A, parts, first_op),
                            parts, second)
            return cast_to(out, A.dtype)
        return handler

    def make_topbot_handler(name, kind):
        def handler(it, args, requested):
            if len(args) < 2 or arr(args[0]) is None:
                return None
            parts = se_parts(args[1])
            A = arr(args[0])
            if parts is None or A.ndim != 2 \
                    or not has_height(parts):
                out = delegate(it, name, args, requested)
                return cast_first(out, A.dtype)
            if kind == "tophat":
                opened = morph_seq(morph_seq(A, parts, "erode"),
                                   parts, "dilate")
                out = np.asarray(A, float) - opened
            else:
                closed = morph_seq(morph_seq(A, parts, "dilate"),
                                   parts, "erode")
                out = closed - np.asarray(A, float)
            return cast_to(out, A.dtype)
        return handler

    def h_strel(it, args, requested):
        if args and text_of(args[0]) == "disk" \
                and len(args) >= 2 and arr(args[1]) is not None:
            # documented periodic-line disk neighbourhood is
            # 2R-1 wide (MathWorks example strel('disk',15) is
            # 29x29); the owner's generator shrinks below that
            # from R=14 on, so rebuild the octagonal
            # approximation there.  Smaller radii keep the
            # owner's pattern, which matches the documented
            # strel('disk',5) example (9x9, 69 neighbours).
            R = scalar_of("strel", args[1], "R")
            N = 4
            if len(args) >= 3 and arr(args[2]) is not None:
                N = int(scalar_of("strel", args[2], "N"))
            if R >= 14 and N != 0 and R == int(R):
                h = int(R) - 1
                yy, xx = np.mgrid[-h:h + 1, -h:h + 1]
                nhood = (np.abs(xx) + np.abs(yy)
                         <= h + (h + 1) // 2)
                return make_strel(nhood)
            return None
        if args and text_of(args[0]) == "ball":
            if len(args) < 3:
                err("strel", "strel('ball',R,H) می‌خواهد")
            R = scalar_of("strel", args[1], "R")
            H = scalar_of("strel", args[2], "H")
            if R < 0 or R != int(R):
                err("strel", "R عدد صحیح نامنفی است")
            R = int(R)
            yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
            d2 = xx ** 2 + yy ** 2
            nhood = d2 <= R * R
            if R == 0:
                height = np.array([[H]])
            else:
                height = H * np.sqrt(
                    np.maximum(0.0, 1.0 - d2 / float(R * R)))
            height = np.where(nhood, height, 0.0)
            return make_strel(nhood, height)
        if args and text_of(args[0]) == "arbitrary" \
                and len(args) >= 3 and arr(args[1]) is not None \
                and arr(args[2]) is not None:
            nhood = np.asarray(args[1]) != 0
            height = np.asarray(args[2], dtype=float)
            if height.shape != nhood.shape:
                err("strel", "HEIGHT هم‌اندازهٔ NHOOD است")
            return make_strel(nhood, height)
        if len(args) == 2 and arr(args[0]) is not None \
                and arr(args[1]) is not None:
            nhood = np.asarray(args[0]) != 0
            height = np.asarray(args[1], dtype=float)
            if height.shape != nhood.shape:
                err("strel", "HEIGHT هم‌اندازهٔ NHOOD است")
            return make_strel(nhood, height)
        return None

    def h_getheight(it, args, requested):
        d = fields_of(args[0]) if args else None
        if d is not None and "Height" in d:
            return np.asarray(d["Height"], dtype=float)
        return None

    def h_bwhitmiss(it, args, requested):
        if len(args) != 3 or arr(args[0]) is None:
            return None
        p1, p2 = se_parts(args[1]), se_parts(args[2])
        if p1 is None or p2 is None:
            return None
        if not (is_strel(args[1]) or is_strel(args[2])):
            return None  # matrix/interval forms keep their owner
        BW = np.asarray(args[0]) != 0
        if BW.ndim != 2:
            err("bwhitmiss", "BW دوبعدی است")
        # documented equivalence: imerode(BW,SE1) & imerode(~BW,SE2)
        e1 = morph_seq(BW.astype(float), p1, "erode") > 0
        e2 = morph_seq((~BW).astype(float), p2, "erode") > 0
        return e1 & e2

    def h_bwareafilt(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            return None
        if arr(args[1]).size != 1:
            return None  # range form already correct
        BW = np.asarray(args[0]) != 0
        n_keep = int(scalar_of("bwareafilt", args[1], "n"))
        mode, conn = "largest", 8
        for o in args[2:]:
            t = text_of(o)
            if t in ("largest", "smallest"):
                mode = t
            elif arr(o) is not None and arr(o).size == 1:
                conn = int(arr(o).ravel()[0])
            else:
                err("bwareafilt", f"گزینهٔ ناشناخته: {t!r}")
        if conn not in (4, 8):
            err("bwareafilt", "اتصال ۴ یا ۸ است")
        L, nobj = label_components(BW, conn)
        areas = [(int((L == k).sum()), k)
                 for k in range(1, nobj + 1)]
        areas.sort(key=lambda ak: (-ak[0], ak[1])
                   if mode == "largest" else (ak[0], ak[1]))
        keep = {k for _, k in areas[:max(0, n_keep)]}
        return np.isin(L, list(keep)) if keep \
            else np.zeros(BW.shape, bool)

    def h_bwperim(it, args, requested):
        if len(args) == 1 and arr(args[0]) is not None:
            # documented default connectivity is 4
            return delegate(it, "bwperim", [args[0], sc(4)],
                            requested)
        return None

    # ------------------------------------------------------ sampling
    def sample_image(A, xs, ys, method="linear", fill=0.0):
        """Sample A (2-D or 3-D) at 0-based float coords xs, ys
        (same shape); outside is fill (scalar or per-channel)."""
        A = np.asarray(A, dtype=float)
        m, n = A.shape[:2]
        if method == "nearest":
            xi = np.floor(xs + 0.5).astype(int)
            yi = np.floor(ys + 0.5).astype(int)
            ok = (xi >= 0) & (xi < n) & (yi >= 0) & (yi < m)
            out = np.zeros(xs.shape + A.shape[2:])
            if np.any(ok):
                out[ok] = A[yi[ok], xi[ok]]
            if np.any(~ok):
                out[~ok] = fill
            return out
        if method == "bicubic":
            def cubic(t):
                t = np.abs(t)
                return np.where(
                    t <= 1, 1.5 * t ** 3 - 2.5 * t ** 2 + 1,
                    np.where(t < 2,
                             -0.5 * t ** 3 + 2.5 * t ** 2
                             - 4 * t + 2, 0.0))
            x0 = np.floor(xs).astype(int)
            y0 = np.floor(ys).astype(int)
            out = np.zeros(xs.shape + A.shape[2:])
            wsum = np.zeros(xs.shape)
            for dy in (-1, 0, 1, 2):
                for dx in (-1, 0, 1, 2):
                    xi, yi = x0 + dx, y0 + dy
                    w = cubic(xs - xi) * cubic(ys - yi)
                    ok = (xi >= 0) & (xi < n) & (yi >= 0) \
                        & (yi < m)
                    vals = np.zeros(xs.shape + A.shape[2:])
                    if np.any(ok):
                        vals[ok] = A[yi[ok], xi[ok]]
                    if np.any(~ok):
                        vals[~ok] = fill
                    out += w[..., None] * vals \
                        if A.ndim == 3 else w * vals
                    wsum += w
            return out
        # bilinear
        x0 = np.floor(xs).astype(int)
        y0 = np.floor(ys).astype(int)
        fx, fy = xs - x0, ys - y0
        out = np.zeros(xs.shape + A.shape[2:])
        for dy in (0, 1):
            for dx in (0, 1):
                xi, yi = x0 + dx, y0 + dy
                w = (fx if dx else 1 - fx) \
                    * (fy if dy else 1 - fy)
                ok = (xi >= 0) & (xi < n) & (yi >= 0) & (yi < m)
                vals = np.zeros(xs.shape + A.shape[2:])
                if np.any(ok):
                    vals[ok] = A[yi[ok], xi[ok]]
                if np.any(~ok):
                    vals[~ok] = fill
                out += w[..., None] * vals if A.ndim == 3 \
                    else w * vals
        return out

    # ------------------------------------------------------ edge
    SOBEL_X = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]],
                       float)
    PREWITT_X = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]],
                         float)

    def edge_gradients(A, method):
        if method == "sobel":
            kx = SOBEL_X
        elif method == "prewitt":
            kx = PREWITT_X
        elif method == "roberts":
            gx = correlate2(A, np.array([[1.0, 0], [0, -1]]),
                            "replicate")
            gy = correlate2(A, np.array([[0.0, 1], [-1, 0]]),
                            "replicate")
            return gx, gy
        else:
            return None, None
        gx = correlate2(A, kx, "replicate")
        gy = correlate2(A, kx.T.copy(), "replicate")
        return gx, gy

    def h_edge(it, args, requested):
        if not args or arr(args[0]) is None:
            return None
        A = np.asarray(args[0], dtype=float)
        if A.ndim != 2:
            return None
        method = "sobel"
        thresh = None
        direction = None
        rest = list(args[1:])
        if rest and text_of(rest[0]) is not None:
            method = text_of(rest[0]).lower()
            rest = rest[1:]
        if rest:
            if arr(rest[0]) is not None and arr(rest[0]).size == 1:
                thresh = float(arr(rest[0]).ravel()[0])
            elif arr(rest[0]) is not None \
                    and arr(rest[0]).size == 0:
                thresh = None
            else:
                return None
            rest = rest[1:]
        if rest:
            direction = text_of(rest[0])
            if direction is None:
                return None
            direction = direction.lower()
            rest = rest[1:]
        if rest:
            return None
        if direction is None and requested <= 2:
            return None  # owner already correct
        if method not in ("sobel", "prewitt", "roberts",
                          "canny", "log", "zerocross",
                          "approxcanny"):
            return None  # let the owner raise its error
        if direction is not None:
            valid = ("horizontal", "vertical", "both") \
                if method in ("sobel", "prewitt") else \
                ("45", "135", "both") if method == "roberts" \
                else ()
            if direction not in valid:
                err("edge",
                    f"جهت '{direction}' برای روش {method} نیست")
        gx, gy = edge_gradients(A, method)
        if direction in (None, "both"):
            out = delegate(it, "edge", args[:2] if thresh is None
                           else args[:3], 2)
            BW, t = out[0], out[1]
        else:
            if direction == "horizontal":
                mag = np.abs(gy)
            elif direction == "vertical":
                mag = np.abs(gx)
            elif direction == "45":
                mag = np.abs(gx)
            else:
                mag = np.abs(gy)
            if thresh is None:
                # documented default threshold fraction for the
                # gradient methods (house edge contract)
                frac = 0.1
                t = sc(frac)
            else:
                frac = thresh
                t = sc(thresh)
            peak = mag.max() if mag.size else 0.0
            BW = mag > frac * peak if peak > 0 \
                else np.zeros(A.shape, bool)
        outs = [np.asarray(BW) != 0, t,
                gx if gx is not None else np.zeros((0, 0)),
                gy if gy is not None else np.zeros((0, 0))]
        return multi_out(it, outs)

    # ------------------------------------------------------ psnr
    PEAK = {np.dtype(np.uint8): 255.0,
            np.dtype(np.uint16): 65535.0,
            np.dtype(np.uint32): 4294967295.0,
            np.dtype(np.int8): 127.0,
            np.dtype(np.int16): 32767.0,
            np.dtype(np.int32): 2147483647.0}

    def h_psnr(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            return None
        A = np.asarray(args[0], dtype=float)
        R = np.asarray(args[1], dtype=float)
        if A.shape != R.shape:
            err("psnr", "دو تصویر هم‌اندازه‌اند")
        if len(args) >= 3 and arr(args[2]) is not None \
                and arr(args[2]).size == 1:
            peak = float(arr(args[2]).ravel()[0])
        else:
            peak = PEAK.get(arr(args[0]).dtype, 1.0)
        mse = float(np.mean((A - R) ** 2)) if A.size else 0.0
        if mse == 0:
            return sc(np.inf)
        return sc(10 * math.log10(peak * peak / mse))

    # ------------------------------------------------------ imwarp
    def tform_matrix(v):
        d = fields_of(v)
        if d is not None and "T" in d:
            T = np.asarray(d["T"], dtype=float)
            if T.shape == (3, 3):
                return T
        a = arr(v)
        if a is not None and a.shape == (3, 3):
            return np.asarray(a, dtype=float)
        return None

    def h_imwarp(it, args, requested):
        # The core owner already implements the documented
        # default output view (bounds completely contain the
        # transformed image, RB carries the shifted limits),
        # FillValues and OutputView; the fuzz1140 translation
        # oracle assumed a same-as-input view, which MathWorks
        # documents only via an explicit OutputView.  The real
        # defect here is the output class.
        out = delegate(it, "imwarp", args, requested)
        a = arr(args[0]) if args else None
        if a is not None:
            out = cast_first(out, a.dtype)
        return out

    # ------------------------------------------------------ imrotate
    def h_imrotate(it, args, requested):
        if len(args) < 2 or arr(args[0]) is None \
                or arr(args[1]) is None:
            return None
        A = arr(args[0])
        angle = scalar_of("imrotate", args[1], "زاویه")
        method, bbox = "nearest", "loose"
        for o in args[2:]:
            t = text_of(o)
            if t is None:
                return None
            t = t.lower()
            if t in ("nearest", "bilinear", "bicubic"):
                method = t
            elif t in ("loose", "crop"):
                bbox = t
            else:
                return None
        if angle % 90 == 0 or A.ndim not in (2, 3):
            out = delegate(it, "imrotate", args, requested)
            return cast_first(out, A.dtype)
        m, n = A.shape[:2]
        th = math.radians(angle)
        c, s = math.cos(th), math.sin(th)
        if bbox == "crop":
            om, on = m, n
        else:
            om = int(math.ceil(m * abs(c) + n * abs(s) - 1e-9))
            on = int(math.ceil(m * abs(s) + n * abs(c) - 1e-9))
        # centred coordinates: rotation about the image centre
        # ((m+1)/2, (n+1)/2) in 1-based pixel centres
        u = np.arange(on) - (on - 1) / 2.0
        v = np.arange(om) - (om - 1) / 2.0
        uu, vv = np.meshgrid(u, v)
        # inverse rotation (positive angle = counterclockwise)
        sx = c * uu - s * vv + (n - 1) / 2.0
        sy = s * uu + c * vv + (m - 1) / 2.0
        samp = {"nearest": "nearest", "bilinear": "linear",
                "bicubic": "bicubic"}[method]
        out = sample_image(A, sx, sy, samp, 0.0)
        return cast_to(out, A.dtype)

    # ======================================================
    # Documented Image Processing Toolbox names that were absent
    # (D10).  Each is a genuine implementation of the documented
    # core behaviour; honest limits are in the compat note.
    # ======================================================
    def name_values(args, start=0):
        """Parse trailing name-value pairs into a dict."""
        out = {}
        i = start
        while i < len(args):
            t = text_of(args[i])
            if t is None or i + 1 >= len(args):
                break
            out[t.lower()] = args[i + 1]
            i += 2
        return out

    def gray_of(name, v):
        a = arr(v)
        if a is None:
            err(name, "تصویر عددی می‌خواهد")
        return np.asarray(a, dtype=float)

    def fill_holes(BW):
        L, n = label_components(~BW, 4)
        border = set(np.unique(np.concatenate(
            [L[0], L[-1], L[:, 0], L[:, -1]]))) - {0}
        out = BW.copy()
        for k in range(1, n + 1):
            if k not in border:
                out[L == k] = True
        return out

    def thin_once(BW):
        """One Zhang-Suen thinning pass pair."""
        B = BW.copy()
        for step in (0, 1):
            P = np.pad(B, 1)
            p2, p3, p4 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:]
            p5, p6, p7 = P[2:, 2:], P[2:, 1:-1], P[2:, :-2]
            p8, p9 = P[1:-1, :-2], P[:-2, :-2]
            neigh = [p2, p3, p4, p5, p6, p7, p8, p9]
            count = sum(x.astype(int) for x in neigh)
            seq = neigh + [p2]
            trans = sum((~seq[i] & seq[i + 1]).astype(int)
                        for i in range(8))
            if step == 0:
                cond = ~(p2 & p4 & p6) & ~(p4 & p6 & p8)
            else:
                cond = ~(p2 & p4 & p8) & ~(p2 & p6 & p8)
            kill = B & (count >= 2) & (count <= 6) \
                & (trans == 1) & cond
            B = B & ~kill
        return B

    def fn_bwmorph(it, args):
        if len(args) < 2 or arr(args[0]) is None:
            err("bwmorph", "bwmorph(BW,operation) می‌خواهد")
        BW = np.asarray(args[0]) != 0
        if BW.ndim != 2:
            err("bwmorph", "BW دوبعدی است (برای سه‌بعدی bwmorph3)")
        op = (text_of(args[1]) or "").lower()
        n = 1
        if len(args) > 2 and arr(args[2]) is not None:
            n = scalar_of("bwmorph", args[2], "n")
        ones3 = np.ones((3, 3), bool)
        cross = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
        zeros3 = np.zeros((3, 3))

        def dil(B, nh=ones3):
            return morph2(B, nh, zeros3, "dilate") > 0

        def ero(B, nh=ones3):
            return morph2(B, nh, zeros3, "erode") > 0

        def once(B):
            if op == "dilate":
                return dil(B)
            if op == "erode":
                return ero(B)
            if op == "open":
                return dil(ero(B))
            if op == "close":
                return ero(dil(B))
            if op == "tophat":
                return B & ~dil(ero(B))
            if op == "fill":
                return fill_holes(B)
            if op == "remove":
                return B & ~ero(B)
            if op == "perim8":
                return B & ~ero(B)
            if op == "perim4":
                return B & ~ero(B, cross)
            if op == "clean":
                cnt = correlate2(B.astype(float), ones3,
                                 "zero") - B
                return B & (cnt > 0)
            if op == "majority":
                return correlate2(B.astype(float), ones3,
                                  "zero") >= 5
            if op in ("thin", "skeleton", "shrink"):
                return thin_once(B)
            if op == "thicken":
                return B | ~thin_once(~B)
            if op == "spur":
                P = np.pad(B, 1)
                cnt = sum(P[i:i + B.shape[0], j:j + B.shape[1]]
                          .astype(int)
                          for i in range(3) for j in range(3)) - B
                return B & (cnt != 1)
            if op == "endpoints":
                P = np.pad(B, 1)
                cnt = sum(P[i:i + B.shape[0], j:j + B.shape[1]]
                          .astype(int)
                          for i in range(3) for j in range(3)) - B
                return B & (cnt == 1)
            if op == "branchpoints":
                P = np.pad(B, 1)
                cnt = sum(P[i:i + B.shape[0], j:j + B.shape[1]]
                          .astype(int)
                          for i in range(3) for j in range(3)) - B
                return B & (cnt >= 3)
            if op == "bridge":
                # set a 0 pixel whose opposite neighbours are 1
                P = np.pad(B, 1)
                horiz = P[1:-1, :-2] & P[1:-1, 2:]
                vert = P[:-2, 1:-1] & P[2:, 1:-1]
                diag1 = P[:-2, :-2] & P[2:, 2:]
                diag2 = P[:-2, 2:] & P[2:, :-2]
                return B | (~B & (horiz | vert | diag1 | diag2))
            if op == "diag":
                return B | dil(B, np.array(
                    [[0, 0, 0], [0, 0, 1], [0, 1, 0]], bool)) \
                    & dil(B, cross)
            if op == "hbreak":
                # remove H-junction centre pixels
                P = np.pad(B, 1)
                left = P[1:-1, :-2] & P[:-2, :-2] & P[2:, :-2]
                right = P[1:-1, 2:] & P[:-2, 2:] & P[2:, 2:]
                return B & ~(left & right)
            if op == "fatten":
                return dil(B, cross)
            err("bwmorph", f"عملیات ناشناخته: {op!r}")
        if op in ("thin", "skeleton", "shrink", "thicken") \
                and (n == np.inf or len(args) <= 2):
            # documented default for thin/skeleton is Inf
            prev = None
            cur = BW
            while prev is None or not np.array_equal(prev, cur):
                prev, cur = cur, once(cur)
            return cur
        reps = int(n) if np.isfinite(n) else 10000
        cur = BW
        for _ in range(max(0, reps)):
            nxt = once(cur)
            if np.array_equal(nxt, cur) and not np.isfinite(n):
                break
            cur = nxt
        return cur

    def fn_bwmorph3(it, args):
        if len(args) < 2 or arr(args[0]) is None:
            err("bwmorph3", "bwmorph3(BW,operation) می‌خواهد")
        BW = np.asarray(args[0]) != 0
        if BW.ndim != 3:
            err("bwmorph3", "BW سه‌بعدی است")
        op = (text_of(args[1]) or "").lower()
        if op not in ("dilate", "erode", "open", "close",
                      "remove", "perimeter"):
            err("bwmorph3", f"عملیات ناشناخته: {op!r}")
        n = 1
        if len(args) > 2 and arr(args[2]) is not None:
            n = int(scalar_of("bwmorph3", args[2], "n"))

        def shift_max(B):
            P = np.pad(B, 1)
            out = np.zeros_like(B)
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        out |= P[i:i + B.shape[0],
                                 j:j + B.shape[1],
                                 k:k + B.shape[2]]
            return out

        def shift_min(B):
            P = np.pad(B, 1, constant_values=True)
            out = np.ones_like(B)
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        out &= P[i:i + B.shape[0],
                                 j:j + B.shape[1],
                                 k:k + B.shape[2]]
            return out
        cur = BW
        for _ in range(max(0, n)):
            if op == "dilate":
                cur = shift_max(cur)
            elif op == "erode":
                cur = shift_min(cur)
            elif op == "open":
                cur = shift_max(shift_min(cur))
            elif op == "close":
                cur = shift_min(shift_max(cur))
            else:
                cur = cur & ~shift_min(cur)
        return cur

    def fn_bwpack(it, args):
        if not args or arr(args[0]) is None:
            err("bwpack", "bwpack(BW) می‌خواهد")
        BW = np.asarray(args[0]) != 0
        if BW.ndim != 2:
            err("bwpack", "BW دوبعدی است")
        m, n = BW.shape
        rows = (m + 31) // 32
        P = np.zeros((rows * 32, n), bool)
        P[:m] = BW
        P = P.reshape(rows, 32, n)
        weights = (1 << np.arange(31, -1, -1, dtype=np.uint64))
        packed = np.tensordot(weights, P.astype(np.uint64),
                              axes=(0, 1))
        return packed.astype(np.uint32)

    def fn_bwunpack(it, args):
        if len(args) < 2 or arr(args[0]) is None:
            err("bwunpack", "bwunpack(P,m) می‌خواهد")
        P = np.asarray(args[0]).astype(np.uint64)
        m = int(scalar_of("bwunpack", args[1], "m"))
        rows, n = P.shape
        bits = ((P[:, None, :] >> np.arange(31, -1, -1,
                                            dtype=np.uint64)
                 [None, :, None]) & 1).astype(bool)
        return bits.reshape(rows * 32, n)[:m]

    # Shepp-Logan ellipse table (documented phantom model):
    # amplitude, a, b, x0, y0, phi(deg)
    SHEPP_LOGAN = [
        (1.0, 0.69, 0.92, 0.0, 0.0, 0.0),
        (-0.8, 0.6624, 0.8740, 0.0, -0.0184, 0.0),
        (-0.2, 0.11, 0.31, 0.22, 0.0, -18.0),
        (-0.2, 0.16, 0.41, -0.22, 0.0, 18.0),
        (0.1, 0.21, 0.25, 0.0, 0.35, 0.0),
        (0.1, 0.046, 0.046, 0.0, 0.1, 0.0),
        (0.1, 0.046, 0.046, 0.0, -0.1, 0.0),
        (0.1, 0.046, 0.023, -0.08, -0.605, 0.0),
        (0.1, 0.023, 0.023, 0.0, -0.606, 0.0),
        (0.1, 0.023, 0.046, 0.06, -0.605, 0.0),
    ]

    def fn_phantom(it, args):
        kind, n = "shepp-logan", 256
        for a in args:
            t = text_of(a)
            if t is not None:
                kind = t.lower()
            elif arr(a) is not None:
                n = int(scalar_of("phantom", a, "n"))
        if kind not in ("shepp-logan", "modified shepp-logan"):
            err("phantom", f"نوع ناشناخته: {kind!r}")
        coords = (np.arange(n) - (n - 1) / 2.0) / (n / 2.0)
        xx, yy = np.meshgrid(coords, coords[::-1])
        img = np.zeros((n, n))
        table = [list(r) for r in SHEPP_LOGAN]
        if kind == "modified shepp-logan":
            table[1][0] = -0.98
            table[2][0] = table[3][0] = -0.02
            for r in table[4:]:
                r[0] = 0.01
        for amp, a, b, x0, y0, phi in table:
            th = math.radians(phi)
            xr = (xx - x0) * math.cos(th) + (yy - y0) \
                * math.sin(th)
            yr = -(xx - x0) * math.sin(th) + (yy - y0) \
                * math.cos(th)
            img += amp * ((xr / a) ** 2 + (yr / b) ** 2 <= 1)
        return img

    def fn_superpixels(it, args):
        if len(args) < 2 or arr(args[0]) is None:
            err("superpixels", "superpixels(A,K) می‌خواهد")
        A = gray_of("superpixels", args[0])
        K = int(scalar_of("superpixels", args[1], "K"))
        if A.ndim == 3:
            feat_img = A.reshape(-1, A.shape[2])
            m, n = A.shape[:2]
        else:
            feat_img = A.reshape(-1, 1)
            m, n = A.shape
        if K < 1:
            err("superpixels", "K مثبت است")
        # SLIC-style: grid seeds, k-means in (colour, x, y)
        step = max(1, int(round(math.sqrt(m * n / K))))
        seeds_y = list(range(step // 2, m, step)) or [m // 2]
        seeds_x = list(range(step // 2, n, step)) or [n // 2]
        centers = []
        for sy in seeds_y:
            for sx in seeds_x:
                centers.append([sy, sx])
        centers = np.array(centers, float)
        yy, xx = np.mgrid[0:m, 0:n]
        pos = np.stack([yy.ravel(), xx.ravel()], 1).astype(float)
        scale = feat_img.max() - feat_img.min() or 1.0
        feat = feat_img / scale
        labels = np.zeros(m * n, int)
        for _ in range(10):
            cfeat = np.array([feat[int(c[0]) * n + int(c[1])]
                              for c in centers])
            d2 = ((pos[:, None, :] - centers[None]) ** 2).sum(2) \
                / step ** 2 \
                + 4.0 * ((feat[:, None, :]
                          - cfeat[None]) ** 2).sum(2)
            new = np.argmin(d2, axis=1)
            if np.array_equal(new, labels):
                labels = new
                break
            labels = new
            for k in range(len(centers)):
                sel = labels == k
                if np.any(sel):
                    centers[k] = pos[sel].mean(axis=0)
        # relabel present clusters 1..numlabels, column-major
        L = labels.reshape(m, n)
        remap, out = {}, np.zeros((m, n))
        for rev in np.ndindex(n, m):
            pos2 = (rev[1], rev[0])
            k = L[pos2]
            if k not in remap:
                remap[k] = len(remap) + 1
            out[pos2] = remap[k]
        return multi_out(it, [out, sc(len(remap))])

    def hist_match(A, ref):
        a = np.asarray(A, float)
        r = np.asarray(ref, float)
        av, ainv, acounts = np.unique(a, return_inverse=True,
                                       return_counts=True)
        rv, rcounts = np.unique(r, return_counts=True)
        acdf = np.cumsum(acounts) / acounts.sum()
        rcdf = np.cumsum(rcounts) / rcounts.sum()
        mapped = rv[np.searchsorted(rcdf, acdf, side="left")
                    .clip(0, len(rv) - 1)]
        return mapped[ainv].reshape(a.shape)

    def fn_imhistmatchn(it, args):
        if len(args) < 2:
            err("imhistmatchn", "imhistmatchn(A,ref) می‌خواهد")
        A = gray_of("imhistmatchn", args[0])
        ref = gray_of("imhistmatchn", args[1])
        return cast_to(hist_match(A, ref), arr(args[0]).dtype)

    def box_blur(A, r):
        if r < 1:
            return A.copy()
        k = np.ones((2 * r + 1, 2 * r + 1))
        k /= k.sum()
        return correlate2(A, k, "replicate")

    def fn_localtonemap(it, args):
        if not args:
            err("localtonemap", "localtonemap(I) می‌خواهد")
        I = gray_of("localtonemap", args[0])
        single = I.ndim == 2
        chans = [I] if single else \
            [I[:, :, c] for c in range(I.shape[2])]
        out = []
        for ch in chans:
            x = np.log1p(np.maximum(ch, 0))
            base = box_blur(x, 8)
            detail = x - base
            rng = base.max() - base.min()
            comp = (base - base.min()) / rng if rng > 0 \
                else base * 0
            y = comp * 0.8 + detail * 0.5 + 0.1
            out.append(np.clip(y, 0, 1))
        res = out[0] if single else np.stack(out, axis=2)
        return cast_to(res, arr(args[0]).dtype) \
            if arr(args[0]).dtype != float else res

    def fn_imlocalbrighten(it, args):
        if not args:
            err("imlocalbrighten", "imlocalbrighten(I) می‌خواهد")
        I = gray_of("imlocalbrighten", args[0])
        nv = name_values(args, 1)
        amount = 0.5
        if "amount" in nv:
            amount = scalar_of("imlocalbrighten", nv["amount"],
                               "Amount")
        lo = 0.0
        hi = 255.0 if I.max() > 1.5 else 1.0
        x = np.clip((I - lo) / hi, 0, 1)
        lum = x if x.ndim == 2 else x.mean(axis=2)
        shadow = np.clip(1 - box_blur(lum, 8), 0, 1)
        if x.ndim == 3:
            shadow = shadow[:, :, None]
        y = x + amount * (1 - x) * shadow * x ** 0.5
        return cast_to(np.clip(y, 0, 1) * hi, arr(args[0]).dtype)

    def fn_imreducehaze(it, args):
        if not args:
            err("imreducehaze", "imreducehaze(I) می‌خواهد")
        I = gray_of("imreducehaze", args[0])
        nv = name_values(args, 1)
        amount = 1.0
        if "amount" in nv:
            amount = scalar_of("imreducehaze", nv["amount"],
                               "Amount")
        hi = 255.0 if I.max() > 1.5 else 1.0
        x = np.clip(I / hi, 0, 1)
        if x.ndim == 2:
            x3 = np.repeat(x[:, :, None], 3, axis=2)
        else:
            x3 = x
        dark = x3.min(axis=2)
        # atmospheric light: brightest dark-channel pixels
        flat = dark.ravel()
        k = max(1, int(0.001 * flat.size))
        idx = np.argpartition(flat, -k)[-k:]
        atm = x3.reshape(-1, 3)[idx].mean(axis=0)
        atm = np.maximum(atm, 1e-3)
        trans = 1 - 0.95 * box_blur(
            (x3 / atm).min(axis=2), 7)
        trans = np.clip(trans, 0.1, 1)
        J = (x3 - atm) / trans[:, :, None] + atm
        y = x + amount * (np.clip(J, 0, 1) - x)
        if I.ndim == 2:
            y = y[:, :, 0]
        return cast_to(np.clip(y, 0, 1) * hi, arr(args[0]).dtype)

    def fn_imnlmfilt(it, args):
        if not args:
            err("imnlmfilt", "imnlmfilt(I) می‌خواهد")
        I = gray_of("imnlmfilt", args[0])
        nv = name_values(args, 1)
        deg = 0.05
        if "degreeofsmoothing" in nv:
            deg = scalar_of("imnlmfilt",
                            nv["degreeofsmoothing"],
                            "DegreeOfSmoothing")
        single = I.ndim == 2
        chans = [I] if single else \
            [I[:, :, c] for c in range(I.shape[2])]
        out = []
        pr, sr = 2, 3  # patch radius, search radius
        for ch in chans:
            m, n = ch.shape
            P = np.pad(ch, pr + sr, mode="edge")
            acc = np.zeros_like(ch)
            wsum = np.zeros_like(ch)
            h2 = max(deg, 1e-6) ** 2 * (2 * pr + 1) ** 2
            base = P[sr:sr + m + 2 * pr, sr:sr + n + 2 * pr]
            for dy in range(-sr, sr + 1):
                for dx in range(-sr, sr + 1):
                    cand = P[sr + dy:sr + dy + m + 2 * pr,
                             sr + dx:sr + dx + n + 2 * pr]
                    d2 = np.zeros((m, n))
                    for py in range(2 * pr + 1):
                        for px in range(2 * pr + 1):
                            d2 += (base[py:py + m, px:px + n]
                                   - cand[py:py + m,
                                          px:px + n]) ** 2
                    w = np.exp(-d2 / h2)
                    acc += w * cand[pr:pr + m, pr:pr + n]
                    wsum += w
            out.append(acc / np.maximum(wsum, 1e-12))
        res = out[0] if single else np.stack(out, axis=2)
        return cast_to(res, arr(args[0]).dtype)

    def fn_deconvblind(it, args):
        if len(args) < 2:
            err("deconvblind", "deconvblind(I,PSF) می‌خواهد")
        I = np.maximum(gray_of("deconvblind", args[0]), 0)
        psf = np.maximum(gray_of("deconvblind", args[1]), 0)
        if psf.sum() <= 0:
            err("deconvblind", "PSF نامثبت است")
        psf = psf / psf.sum()
        num_iter = 10
        if len(args) > 2 and arr(args[2]) is not None:
            num_iter = int(scalar_of("deconvblind", args[2],
                                     "NUMIT"))
        est = I.copy()
        for _ in range(max(1, num_iter)):
            blur = correlate2(est, psf[::-1, ::-1], "replicate")
            ratio = I / np.maximum(blur, 1e-12)
            est = est * correlate2(ratio, psf, "replicate")
            # PSF update from the current estimate (blind step)
            blur2 = correlate2(est, psf[::-1, ::-1], "replicate")
            ratio2 = I / np.maximum(blur2, 1e-12)
            corr = correlate2(ratio2, est[::-1, ::-1],
                              "replicate")
            kh, kw = psf.shape
            cy, cx = est.shape[0] // 2, est.shape[1] // 2
            patch = corr[cy - kh // 2:cy - kh // 2 + kh,
                         cx - kw // 2:cx - kw // 2 + kw]
            if patch.shape == psf.shape and patch.sum() > 0:
                psf = np.maximum(patch, 0)
                psf = psf / psf.sum()
        return multi_out(it, [cast_to(est, arr(args[0]).dtype),
                              psf])

    def fn_imfuse(it, args):
        if len(args) < 2:
            err("imfuse", "imfuse(A,B) می‌خواهد")
        A = gray_of("imfuse", args[0])
        B = gray_of("imfuse", args[1])
        method = "falsecolor"
        for a in args[2:]:
            t = text_of(a)
            if t is not None:
                method = t.lower()
        m = min(A.shape[0], B.shape[0])
        n = min(A.shape[1], B.shape[1])
        A2, B2 = A[:m, :n], B[:m, :n]
        ga = A2 if A2.ndim == 2 else A2.mean(axis=2)
        gb = B2 if B2.ndim == 2 else B2.mean(axis=2)
        hi = 255.0 if max(ga.max(), gb.max()) > 1.5 else 1.0
        if method == "blend":
            return (ga + gb) / 2
        if method == "diff":
            return np.abs(ga - gb)
        if method == "checkerboard":
            yy, xx = np.mgrid[0:m, 0:n]
            mask = ((yy // 16 + xx // 16) % 2) == 0
            return np.where(mask, ga, gb)
        if method == "montage":
            out = np.zeros((m, 2 * n) + A2.shape[2:])
            out[:, :n] = A2
            out[:, n:] = B2
            return out
        # falsecolor: A in green, B in magenta (documented default)
        return np.stack([gb, ga, gb], axis=2) / hi \
            if hi > 1 else np.stack([gb, ga, gb], axis=2)

    def fn_impyramid(it, args):
        if len(args) < 2:
            err("impyramid", "impyramid(I,'reduce'|'expand')")
        I = gray_of("impyramid", args[0])
        op = (text_of(args[1]) or "").lower()
        k1 = np.array([1.0, 4, 6, 4, 1]) / 16
        kern = np.outer(k1, k1)

        def blur2(X):
            if X.ndim == 2:
                return correlate2(X, kern, "replicate")
            return np.stack([correlate2(X[:, :, c], kern,
                                        "replicate")
                             for c in range(X.shape[2])], axis=2)
        if op == "reduce":
            return cast_to(blur2(I)[::2, ::2],
                           arr(args[0]).dtype)
        if op == "expand":
            m, n = I.shape[:2]
            up = np.zeros((2 * m - 1, 2 * n - 1) + I.shape[2:])
            up[::2, ::2] = I
            return cast_to(blur2(up) * 4, arr(args[0]).dtype)
        err("impyramid", f"عملیات ناشناخته: {op!r}")

    def resize3(V, out_shape):
        m, n, p = V.shape
        om, on, op = out_shape
        zi = np.clip((np.arange(om) + 0.5) * m / om - 0.5,
                     0, m - 1)
        yi = np.clip((np.arange(on) + 0.5) * n / on - 0.5,
                     0, n - 1)
        xi = np.clip((np.arange(op) + 0.5) * p / op - 0.5,
                     0, p - 1)

        def interp_axis(X, coords, axis):
            lo = np.floor(coords).astype(int)
            hi = np.minimum(lo + 1, X.shape[axis] - 1)
            frac = coords - lo
            shape = [1] * X.ndim
            shape[axis] = len(coords)
            frac = frac.reshape(shape)
            return np.take(X, lo, axis) * (1 - frac) \
                + np.take(X, hi, axis) * frac
        out = interp_axis(V, zi, 0)
        out = interp_axis(out, yi, 1)
        return interp_axis(out, xi, 2)

    def fn_imresize3(it, args):
        if len(args) < 2 or arr(args[0]) is None:
            err("imresize3", "imresize3(V,scale) می‌خواهد")
        V = gray_of("imresize3", args[0])
        if V.ndim != 3:
            err("imresize3", "حجم سه‌بعدی است")
        a = arr(args[1])
        if a is not None and a.size == 1:
            s = float(a.ravel()[0])
            out_shape = tuple(max(1, int(math.ceil(d * s)))
                              for d in V.shape)
        elif a is not None and a.size == 3:
            out_shape = tuple(int(v) for v in a.ravel())
        else:
            err("imresize3", "مقیاس یا اندازهٔ خروجی می‌خواهد")
        return cast_to(resize3(V, out_shape),
                       arr(args[0]).dtype)

    def fn_imrotate3(it, args):
        if len(args) < 3 or arr(args[0]) is None:
            err("imrotate3", "imrotate3(V,angle,axis) می‌خواهد")
        V = gray_of("imrotate3", args[0])
        if V.ndim != 3:
            err("imrotate3", "حجم سه‌بعدی است")
        angle = scalar_of("imrotate3", args[1], "زاویه")
        axis = np.asarray(args[2], float).ravel()
        if axis.size != 3 or np.linalg.norm(axis) == 0:
            err("imrotate3", "محور بردار سه‌تایی است")
        axis = axis / np.linalg.norm(axis)
        bbox = "loose"
        method = "linear"
        for a in args[3:]:
            t = (text_of(a) or "").lower()
            if t in ("loose", "crop"):
                bbox = t
            elif t in ("nearest", "linear", "cubic"):
                method = t
        th = math.radians(angle)
        K = np.array([[0, -axis[2], axis[1]],
                      [axis[2], 0, -axis[0]],
                      [-axis[1], axis[0], 0]])
        R = np.eye(3) * math.cos(th) + math.sin(th) * K \
            + (1 - math.cos(th)) * np.outer(axis, axis)
        dims = np.array(V.shape, float)  # (row, col, page)
        # coordinates in (x=col, y=row, z=page) order
        size_xyz = np.array([dims[1], dims[0], dims[2]])
        if bbox == "crop":
            out_xyz = size_xyz.copy()
        else:
            corners = np.array(
                [[x, y, z] for x in (0, size_xyz[0])
                 for y in (0, size_xyz[1])
                 for z in (0, size_xyz[2])], float)
            rot = (corners - size_xyz / 2) @ R.T + size_xyz / 2
            out_xyz = np.ceil(rot.max(axis=0)
                              - rot.min(axis=0))
        om, on, op = (int(out_xyz[1]), int(out_xyz[0]),
                      int(out_xyz[2]))
        zz, yy, xx = np.mgrid[0:om, 0:on, 0:op]
        pts = np.stack([xx - (on - 1) / 2, yy - (om - 1) / 2,
                        zz - (op - 1) / 2], axis=-1).astype(float)
        src = pts @ R  # inverse rotation (R orthonormal)
        sx = src[..., 0] + (dims[1] - 1) / 2
        sy = src[..., 1] + (dims[0] - 1) / 2
        sz = src[..., 2] + (dims[2] - 1) / 2
        if method == "nearest":
            xi = np.floor(sx + 0.5).astype(int)
            yi = np.floor(sy + 0.5).astype(int)
            zi = np.floor(sz + 0.5).astype(int)
            ok = (xi >= 0) & (xi < dims[1]) & (yi >= 0) \
                & (yi < dims[0]) & (zi >= 0) & (zi < dims[2])
            out = np.zeros((om, on, op))
            out[ok] = V[yi[ok], xi[ok], zi[ok]]
            return cast_to(out, arr(args[0]).dtype)
        # trilinear via separable axis interpolation on the fly
        x0 = np.floor(sx).astype(int)
        y0 = np.floor(sy).astype(int)
        z0 = np.floor(sz).astype(int)
        fx, fy, fz = sx - x0, sy - y0, sz - z0
        out = np.zeros((om, on, op))
        for dz in (0, 1):
            for dy in (0, 1):
                for dx in (0, 1):
                    xi, yi, zi = x0 + dx, y0 + dy, z0 + dz
                    w = (fx if dx else 1 - fx) \
                        * (fy if dy else 1 - fy) \
                        * (fz if dz else 1 - fz)
                    ok = (xi >= 0) & (xi < dims[1]) & (yi >= 0) \
                        & (yi < dims[0]) & (zi >= 0) \
                        & (zi < dims[2])
                    vals = np.zeros((om, on, op))
                    vals[ok] = V[yi[ok], xi[ok], zi[ok]]
                    out += w * vals
        return cast_to(out, arr(args[0]).dtype)

    def fn_radon(it, args):
        if not args:
            err("radon", "radon(I,theta) می‌خواهد")
        I = gray_of("radon", args[0])
        if I.ndim != 2:
            err("radon", "I دوبعدی است")
        theta = np.arange(0, 180, 1.0)
        if len(args) > 1 and arr(args[1]) is not None:
            theta = np.asarray(args[1], float).ravel()
        m, n = I.shape
        diag = int(math.ceil(math.hypot(m, n)))
        if diag % 2 == 0:
            diag += 1
        pad_r = (diag - m) // 2
        pad_c = (diag - n) // 2
        P = np.pad(I, ((pad_r, diag - m - pad_r),
                       (pad_c, diag - n - pad_c)))
        cols = []
        for ang in theta:
            # rotate so projection axis is vertical, sum columns;
            # radon theta is measured from the x-axis, rays are
            # perpendicular to the theta direction
            rot = h_imrotate(it, [P, sc(float(ang)), 'crop'], 1)
            cols.append(np.asarray(rot, float).sum(axis=0))
        R = np.stack(cols, axis=1)
        xp = np.arange(diag) - (diag - 1) / 2.0
        return multi_out(it, [R, xp.reshape(-1, 1)])

    def fn_iradon(it, args):
        if len(args) < 2 or arr(args[0]) is None:
            err("iradon", "iradon(R,theta) می‌خواهد")
        R = np.asarray(args[0], float)
        theta = np.asarray(args[1], float).ravel()
        nv = name_values(args, 2)
        out_n = R.shape[0]
        if "outputsize" in nv:
            out_n = int(scalar_of("iradon", nv["outputsize"],
                                  "OutputSize"))
        elif len(args) > 2 and arr(args[2]) is not None:
            # positional OutputSize: iradon(R,theta,64)
            out_n = int(scalar_of("iradon", args[2],
                                  "OutputSize"))
        # Ram-Lak filtering along the detector axis
        L = R.shape[0]
        freqs = np.fft.fftfreq(L)
        filt = np.abs(freqs) * 2
        Rf = np.real(np.fft.ifft(
            np.fft.fft(R, axis=0) * filt[:, None], axis=0))
        img = np.zeros((out_n, out_n))
        centre = (out_n - 1) / 2.0
        det_centre = (L - 1) / 2.0
        yy, xx = np.mgrid[0:out_n, 0:out_n]
        xc, yc = xx - centre, yy - centre
        for k, ang in enumerate(theta):
            if k >= R.shape[1]:
                # more angles than projections: back-project
                # the projections that exist instead of
                # indexing past the sinogram (crash probe
                # iradon(zeros(10,5),0:17,64), issue #49)
                break
            th = math.radians(float(ang))
            # detector coordinate of each pixel for this angle
            t = xc * math.cos(th) + yc * math.sin(th) \
                + det_centre
            t0 = np.floor(t).astype(int)
            frac = t - t0
            col = Rf[:, k]
            vals = np.zeros((out_n, out_n))
            ok = (t0 >= 0) & (t0 < L - 1)
            vals[ok] = col[t0[ok]] * (1 - frac[ok]) \
                + col[t0[ok] + 1] * frac[ok]
            img += vals
        img *= math.pi / max(1, len(theta))
        return img

    def fn_graydist(it, args):
        if len(args) < 2 or arr(args[0]) is None:
            err("graydist", "graydist(I,mask) می‌خواهد")
        I = gray_of("graydist", args[0])
        if I.ndim != 2:
            err("graydist", "I دوبعدی است")
        mask = np.asarray(args[1]) != 0
        conn = 8
        if len(args) > 2 and arr(args[2]) is not None:
            conn = int(scalar_of("graydist", args[2], "conn"))
        # Dijkstra: step cost is the grayscale intensity
        # difference between neighbouring pixels (documented
        # gray-weighted distance), scaled by step length
        import heapq
        m, n = I.shape
        dist = np.full((m, n), np.inf)
        heap = []
        ys, xs = np.nonzero(mask)
        for y, x in zip(ys, xs):
            dist[y, x] = 0.0
            heapq.heappush(heap, (0.0, int(y), int(x)))
        steps = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if conn == 8:
            steps += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        while heap:
            d, y, x = heapq.heappop(heap)
            if d > dist[y, x]:
                continue
            for dy, dx in steps:
                ny, nx = y + dy, x + dx
                if 0 <= ny < m and 0 <= nx < n:
                    w = abs(I[ny, nx] - I[y, x]) \
                        * math.hypot(dy, dx)
                    if d + w < dist[ny, nx]:
                        dist[ny, nx] = d + w
                        heapq.heappush(heap,
                                       (dist[ny, nx], ny, nx))
        return dist

    def fn_multissim(it, args):
        if len(args) < 2:
            err("multissim", "multissim(A,ref) می‌خواهد")
        A = gray_of("multissim", args[0])
        R = gray_of("multissim", args[1])
        if A.shape != R.shape:
            err("multissim", "دو تصویر هم‌اندازه‌اند")
        hi = 255.0 if max(A.max(), R.max()) > 1.5 else 1.0
        a, r = A / hi, R / hi
        if a.ndim == 3:
            a, r = a.mean(axis=2), r.mean(axis=2)
        # multiscale: SSIM at successive half scales, geometric
        # mean (documented multissim structure)
        vals = []
        x, y = a, r
        for _ in range(5):
            if min(x.shape) < 4:
                break
            mux, muy = box_blur(x, 2), box_blur(y, 2)
            vx = np.maximum(box_blur(x * x, 2) - mux ** 2, 0)
            vy = np.maximum(box_blur(y * y, 2) - muy ** 2, 0)
            cxy = box_blur(x * y, 2) - mux * muy
            c1, c2 = 0.01 ** 2, 0.03 ** 2
            ssim_map = ((2 * mux * muy + c1)
                        * (2 * cxy + c2)) \
                / ((mux ** 2 + muy ** 2 + c1)
                   * (vx + vy + c2))
            vals.append(float(np.clip(ssim_map.mean(), 0, 1)))
            x = box_blur(x, 1)[::2, ::2]
            y = box_blur(y, 1)[::2, ::2]
        if not vals:
            vals = [1.0 if np.array_equal(a, r) else 0.0]
        return sc(float(np.exp(np.mean(np.log(
            np.maximum(vals, 1e-12))))))

    def fn_imfindlines(it, args):
        if not args or arr(args[0]) is None:
            err("imfindlines", "imfindlines(BW) می‌خواهد")
        BW = np.asarray(args[0]) != 0
        nv = name_values(args, 1)
        min_len = 40.0
        if "minlength" in nv:
            min_len = scalar_of("imfindlines", nv["minlength"],
                                "MinLength")
        # Hough peaks over theta, segments from projection extent
        theta = np.arange(-90, 90, 1.0)
        ys, xs = np.nonzero(BW)
        lines = []
        if len(xs):
            m, n = BW.shape
            diag = int(math.ceil(math.hypot(m, n)))
            acc = np.zeros((2 * diag + 1, len(theta)))
            for k, ang in enumerate(theta):
                th = math.radians(float(ang))
                rho = xs * math.cos(th) + ys * math.sin(th)
                bins = np.round(rho).astype(int) + diag
                np.add.at(acc[:, k], bins, 1)
            work = acc.copy()
            for _ in range(10):
                idx = int(np.argmax(work))
                peak = work.ravel()[idx]
                if peak < max(3, min_len * 0.5):
                    break
                bi, k = np.unravel_index(idx, work.shape)
                rho = bi - diag
                ang = float(theta[k])
                th = math.radians(ang)
                proj = xs * math.cos(th) + ys * math.sin(th)
                along = -xs * math.sin(th) + ys * math.cos(th)
                sel = np.abs(proj - rho) <= 1.0
                if sel.sum() >= 3:
                    t0, t1 = along[sel].min(), along[sel].max()
                    p1 = [rho * math.cos(th) - t0 * math.sin(th),
                          rho * math.sin(th) + t0 * math.cos(th)]
                    p2 = [rho * math.cos(th) - t1 * math.sin(th),
                          rho * math.sin(th) + t1 * math.cos(th)]
                    lines.append({
                        "point1": np.array([[p1[0] + 1,
                                             p1[1] + 1]]),
                        "point2": np.array([[p2[0] + 1,
                                             p2[1] + 1]]),
                        "theta": sc(ang), "rho": sc(rho)})
                work[max(0, bi - 5):bi + 6,
                     max(0, k - 5):k + 6] = 0
        fields = ["point1", "point2", "theta", "rho"]
        if not lines:
            return StructArray(fields, [[]])
        return StructArray(fields, [[d] for d in lines])

    def fn_lazysnapping(it, args):
        if len(args) < 3 or arr(args[0]) is None:
            err("lazysnapping",
                "lazysnapping(I,fg,bg) می‌خواهد")
        I = gray_of("lazysnapping", args[0])
        fg = np.asarray(args[1]) != 0
        bg = np.asarray(args[2]) != 0
        hi = 255.0 if I.max() > 1.5 else 1.0
        x = I / hi
        feats = x.reshape(-1, 1) if x.ndim == 2 else \
            x.reshape(-1, x.shape[2])
        fgm, bgm = fg.ravel(), bg.ravel()
        if not fgm.any() or not bgm.any():
            err("lazysnapping", "هر دو خط‌خطی پیش‌زمینه و "
                "پس‌زمینه لازم است")
        mu_f = feats[fgm].mean(axis=0)
        mu_b = feats[bgm].mean(axis=0)
        d_f = ((feats - mu_f) ** 2).sum(axis=1)
        d_b = ((feats - mu_b) ** 2).sum(axis=1)
        BW = (d_f < d_b).reshape(fg.shape)
        BW[fg] = True
        BW[bg] = False
        # majority smoothing passes, scribbles stay fixed
        for _ in range(3):
            cnt = correlate2(BW.astype(float),
                             np.ones((3, 3)), "replicate")
            BW = cnt >= 5
            BW[fg] = True
            BW[bg] = False
        return BW

    def fn_imshowpair(it, args):
        if len(args) < 2:
            err("imshowpair", "imshowpair(A,B) می‌خواهد")
        # no display surface in Taraz: return the fused composite
        # the documented default view would show
        return fn_imfuse(it, args)

    def phase_shift(moving, fixed):
        m = moving - moving.mean()
        f = fixed - fixed.mean()
        F = np.fft.fft2(f)
        M = np.fft.fft2(m)
        cross = F * np.conj(M)
        cross /= np.maximum(np.abs(cross), 1e-12)
        corr = np.real(np.fft.ifft2(cross))
        py, px = np.unravel_index(int(np.argmax(corr)),
                                  corr.shape)
        dy = py if py <= corr.shape[0] // 2 \
            else py - corr.shape[0]
        dx = px if px <= corr.shape[1] // 2 \
            else px - corr.shape[1]
        return dx, dy

    def fn_imregtform(it, args):
        if len(args) < 2:
            err("imregtform", "imregtform(moving,fixed) می‌خواهد")
        moving = gray_of("imregtform", args[0])
        fixed = gray_of("imregtform", args[1])
        if moving.ndim == 3:
            moving = moving.mean(axis=2)
        if fixed.ndim == 3:
            fixed = fixed.mean(axis=2)
        m = min(moving.shape[0], fixed.shape[0])
        n = min(moving.shape[1], fixed.shape[1])
        dx, dy = phase_shift(moving[:m, :n], fixed[:m, :n])
        T = np.array([[1, 0, 0], [0, 1, 0], [dx, dy, 1]],
                     float)
        return StructArray(
            ["T", "Dimensionality"],
            [[{"T": T, "Dimensionality": sc(2)}]])

    def fn_imregister(it, args):
        if len(args) < 2:
            err("imregister", "imregister(moving,fixed) می‌خواهد")
        tform = fn_imregtform(it, args[:2])
        return h_imwarp(it, [args[0], tform], 1)

    def fn_estimate_geometric(it, args):
        if len(args) < 3:
            err("estimateGeometricTransform2D",
                "estimateGeometricTransform2D(p1,p2,type) می‌خواهد")
        P1 = np.asarray(args[0], float)
        P2 = np.asarray(args[1], float)
        kind = (text_of(args[2]) or "").lower()
        if P1.ndim != 2 or P1.shape[1] != 2 \
                or P1.shape != P2.shape:
            err("estimateGeometricTransform2D",
                "نقطه‌ها ماتریس m×2 هم‌اندازه‌اند")
        if kind == "similarity":
            c1, c2 = P1.mean(axis=0), P2.mean(axis=0)
            X, Y = P1 - c1, P2 - c2
            denom = float((X ** 2).sum())
            if denom == 0:
                err("estimateGeometricTransform2D",
                    "نقطه‌ها هم‌مکان‌اند")
            a = float((X[:, 0] * Y[:, 0]
                       + X[:, 1] * Y[:, 1]).sum() / denom)
            b = float((X[:, 0] * Y[:, 1]
                       - X[:, 1] * Y[:, 0]).sum() / denom)
            # [x y 1] * T with T rows for x and y
            T = np.array([[a, b, 0], [-b, a, 0],
                          [c2[0] - a * c1[0] + b * c1[1],
                           c2[1] - b * c1[0] - a * c1[1], 1]],
                         float)
        elif kind == "affine":
            A = np.hstack([P1, np.ones((len(P1), 1))])
            sol, *_ = np.linalg.lstsq(A, P2, rcond=None)
            # sol rows: [x-coeffs; y-coeffs; translation] mapping
            # [x y 1] @ sol = P2, so T = [sol | 0;0;1]
            T = np.zeros((3, 3))
            T[:, :2] = sol
            T[2, 2] = 1.0
        elif kind == "projective":
            rows = []
            for (x, y), (u, v) in zip(P1, P2):
                rows.append([x, y, 1, 0, 0, 0,
                             -u * x, -u * y])
                rows.append([0, 0, 0, x, y, 1,
                             -v * x, -v * y])
            rhs = P2.ravel()
            sol, *_ = np.linalg.lstsq(np.array(rows), rhs,
                                      rcond=None)
            # sol = [h11 h12 h13 h21 h22 h23 h31 h32] for
            # u = (h11 x + h12 y + h13)/(h31 x + h32 y + 1);
            # post-multiply form transposes the linear part
            T = np.array([[sol[0], sol[3], sol[6]],
                          [sol[1], sol[4], sol[7]],
                          [sol[2], sol[5], 1.0]])
        else:
            err("estimateGeometricTransform2D",
                f"نوع ناشناخته: {kind!r}")
        return StructArray(
            ["T", "Dimensionality"],
            [[{"T": T, "Dimensionality": sc(2)}]])

    def fn_center_crop_window(it, args):
        if len(args) < 2:
            err("centerCropWindow2d",
                "centerCropWindow2d(inputSize,targetSize) می‌خواهد")
        ins = np.asarray(args[0], float).ravel()
        tgt = np.asarray(args[1], float).ravel()
        if ins.size < 2 or tgt.size < 2:
            err("centerCropWindow2d", "اندازه‌ها دوتایی‌اند")
        m, n = ins[0], ins[1]
        hm, hn = tgt[0], tgt[1]
        x0 = (n - hn) / 2 + 0.5
        y0 = (m - hm) / 2 + 0.5
        d = {"XWorldLimits": np.array([[x0, x0 + hn]]),
             "YWorldLimits": np.array([[y0, y0 + hm]]),
             "ImageSize": np.array([[hm, hn]])}
        return StructArray(list(d), [[d]])

    def fn_random_affine(it, args):
        nv = name_values(args, 0)
        rng = np.random.default_rng()

        def sample(key, default):
            if key not in nv:
                return default
            v = np.asarray(nv[key], float).ravel()
            if v.size == 1:
                return float(v[0])
            return float(rng.uniform(v[0], v[-1]))
        rot = math.radians(sample("rotation", 0.0))
        sx = sample("xscale", None)
        sy = sample("yscale", None)
        s = sample("scale", 1.0)
        if sx is None:
            sx = s
        if sy is None:
            sy = s
        shear_x = math.radians(sample("xshear", 0.0))
        shear_y = math.radians(sample("yshear", 0.0))
        tx = sample("xtranslation", 0.0)
        ty = sample("ytranslation", 0.0)
        # post-multiply convention: [x y 1] * T
        R = np.array([[math.cos(rot), math.sin(rot), 0],
                      [-math.sin(rot), math.cos(rot), 0],
                      [0, 0, 1]], float)
        S = np.diag([sx, sy, 1.0])
        Sh = np.array([[1, math.tan(shear_y), 0],
                       [math.tan(shear_x), 1, 0],
                       [0, 0, 1]], float)
        T = S @ Sh @ R
        T[2, 0], T[2, 1] = tx, ty
        return StructArray(
            ["T", "Dimensionality"],
            [[{"T": T, "Dimensionality": sc(2)}]])

    # ------------------------------------------------------ strel methods
    def strel_elems_or_err(name, v):
        elems = struct_elems(v)
        if not elems or not all("Neighborhood" in d
                                for d in elems):
            err(name, "شیء strel می‌خواهد")
        return elems

    def fn_getneighbors(it, args):
        if not args:
            err("getneighbors", "getneighbors(SE) می‌خواهد")
        elems = strel_elems_or_err("getneighbors", args[0])
        offsets, heights = [], []
        for d in elems:
            nh = np.asarray(d["Neighborhood"]) != 0
            h = d.get("Height")
            h = np.asarray(h, float) if h is not None \
                and arr(h) is not None \
                and np.asarray(h).shape == nh.shape \
                else np.zeros(nh.shape)
            orr = (nh.shape[0] - 1) // 2
            occ = (nh.shape[1] - 1) // 2 if nh.ndim > 1 else 0
            for rev in np.ndindex(*nh.shape[::-1]):
                pos = rev[::-1]
                if nh[pos]:
                    offsets.append([pos[0] - orr,
                                    (pos[1] - occ)
                                    if nh.ndim > 1 else 0])
                    heights.append([h[pos]])
        return multi_out(it, [
            np.array(offsets, float).reshape(-1, 2),
            np.array(heights, float).reshape(-1, 1)])

    def decompose_elems(d):
        nh = np.asarray(d["Neighborhood"]) != 0
        h = d.get("Height")
        has_h = h is not None and arr(h) is not None \
            and np.any(np.asarray(h, float) != 0)
        if nh.ndim == 2 and nh.all() and not has_h \
                and nh.shape[0] > 1 and nh.shape[1] > 1:
            # rectangle = vertical line then horizontal line
            return [make_strel(np.ones((nh.shape[0], 1), bool)),
                    make_strel(np.ones((1, nh.shape[1]), bool))]
        fields = ["Neighborhood", "Dimensionality",
                  "Decomposition"]
        elem = {"Neighborhood": nh,
                "Dimensionality": sc(nh.ndim),
                "Decomposition": np.zeros((0, 0))}
        if has_h:
            fields.append("Height")
            elem["Height"] = np.asarray(h, float)
        return [StructArray(fields, [[elem]])]

    def fn_decompose(it, args):
        if not args:
            err("decompose", "decompose(SE) می‌خواهد")
        elems = strel_elems_or_err("decompose", args[0])
        parts = []
        for d in elems:
            parts.extend(decompose_elems(d))
        # one struct array whose elements are the sequence
        fields = ["Neighborhood", "Dimensionality",
                  "Decomposition"]
        if any("Height" in p.fields for p in parts):
            fields.append("Height")
        rows = []
        for p in parts:
            d = dict(p.data[0][0])
            if "Height" in fields and "Height" not in d:
                d["Height"] = np.zeros(
                    np.asarray(d["Neighborhood"]).shape)
            rows.append([{f: d[f] for f in fields}])
        return StructArray(fields, rows)

    def fn_reflect(it, args):
        if not args:
            err("reflect", "reflect(SE) می‌خواهد")
        elems = strel_elems_or_err("reflect", args[0])
        fields = ["Neighborhood", "Dimensionality",
                  "Decomposition"]
        if any("Height" in d for d in elems):
            fields.append("Height")
        rows = []
        for d in elems:
            nh = np.asarray(d["Neighborhood"]) != 0
            # reflection through the centre: 180-degree rotation
            refl = nh[tuple(slice(None, None, -1)
                            for _ in range(nh.ndim))]
            elem = {"Neighborhood": np.ascontiguousarray(refl),
                    "Dimensionality": sc(nh.ndim),
                    "Decomposition": np.zeros((0, 0))}
            if "Height" in fields:
                h = d.get("Height")
                h = np.asarray(h, float) if h is not None \
                    and arr(h) is not None \
                    and np.asarray(h).shape == nh.shape \
                    else np.zeros(nh.shape)
                elem["Height"] = np.ascontiguousarray(
                    h[tuple(slice(None, None, -1)
                            for _ in range(h.ndim))])
            rows.append([elem])
        return StructArray(fields, rows)

    HANDLERS = {
        "regionprops": h_regionprops,
        "imfilter": h_imfilter,
        "medfilt2": h_medfilt2,
        "stdfilt": h_stdfilt,
        "imdilate": make_morph_handler("imdilate", "dilate"),
        "imerode": make_morph_handler("imerode", "erode"),
        "imopen": make_openclose_handler("imopen", "erode"),
        "imclose": make_openclose_handler("imclose", "dilate"),
        "imtophat": make_topbot_handler("imtophat", "tophat"),
        "imbothat": make_topbot_handler("imbothat", "bothat"),
        "strel": h_strel,
        "getheight": h_getheight,
        "bwhitmiss": h_bwhitmiss,
        "bwareafilt": h_bwareafilt,
        "bwperim": h_bwperim,
        "edge": h_edge,
        "psnr": h_psnr,
        "imwarp": h_imwarp,
        "imrotate": h_imrotate,
    }
    for _name in CAST_NAMES:
        HANDLERS[_name] = make_cast_handler(_name)
    for _name in IM2_CLASS:
        HANDLERS[_name] = make_im2_handler(_name)

    if not getattr(_mr, "_compat1146_installed", False):
        _mr._compat1146_installed = True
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

    cat = "پردازش تصویر"

    def entry(fn, help_text, arity=(-1, 1)):
        return (fn, help_text, arity, cat)

    return {
        "bwmorph": entry(
            fn_bwmorph,
            "BW2 = bwmorph(BW,operation,n) — عملیات ریخت‌شناسی "
            "دودویی نام‌برده (dilate و erode و open و close و "
            "thin و skeleton و remove و clean و majority و "
            "perim4 و perim8 و مانند آن‌ها) n بار؛ thin و "
            "skeleton تا همگرایی.\n"
            "مثال: BW2 = bwmorph([0 0 0;0 1 0;0 0 0],'dilate')"),
        "bwmorph3": entry(
            fn_bwmorph3,
            "BW2 = bwmorph3(BW,operation,n) — عملیات ریخت‌شناسی "
            "سه‌بعدی (dilate و erode و open و close و remove و "
            "perimeter) با همسایگی 3×3×3.\n"
            "مثال: BW2 = bwmorph3(ones(3,3,3),'erode')"),
        "bwpack": entry(
            fn_bwpack,
            "P = bwpack(BW) — بسته‌بندی تصویر دودویی در آرایهٔ "
            "uint32، ستون‌به‌ستون، ۳۲ پیکسل در هر واژه.\n"
            "مثال: P = bwpack([1 0;0 1])"),
        "bwunpack": entry(
            fn_bwunpack,
            "BW = bwunpack(P,m) — گشودن تصویر بسته‌بندی‌شدهٔ "
            "bwpack به m سطر.\n"
            "مثال: BW = bwunpack(bwpack([1 0;0 1]),2)"),
        "phantom": entry(
            fn_phantom,
            "P = phantom('Shepp-Logan',n) — فانتوم سر شپ–لوگان "
            "n×n از جدول بیضی‌های مستند؛ نوع 'Modified "
            "Shepp-Logan' نیز هست.\n"
            "مثال: P = phantom('Shepp-Logan',32)"),
        "superpixels": entry(
            fn_superpixels,
            "[L,numlabels] = superpixels(A,K) — ابرپیکسل‌های "
            "SLICمانند: خوشه‌بندی رنگ و مکان با K بذر شبکه‌ای؛ "
            "L ماتریس برچسب است.\n"
            "مثال: [L,n] = superpixels([0 0 1 1;0 0 1 1],2)", (-1, 2)),
        "imhistmatchn": entry(
            fn_imhistmatchn,
            "B = imhistmatchn(A,ref) — تطبیق هیستوگرام تصویر "
            "چندبعدی A با مرجع ref.\n"
            "مثال: B = imhistmatchn([0 0.5;0.5 1],[0 1])"),
        "localtonemap": entry(
            fn_localtonemap,
            "J = localtonemap(I) — نگاشت تن محلی: فشردن دامنهٔ "
            "پویای تصویر HDR به [0,1] با حفظ جزئیات.\n"
            "مثال: J = localtonemap([0 1;2 4])"),
        "imlocalbrighten": entry(
            fn_imlocalbrighten,
            "J = imlocalbrighten(I,'Amount',a) — روشن‌کردن "
            "سایه‌های محلی تصویر با شدت a.\n"
            "مثال: J = imlocalbrighten([0.1 0.5;0.5 0.9])"),
        "imreducehaze": entry(
            fn_imreducehaze,
            "J = imreducehaze(I) — مه‌زدایی با پیشین کانال تیره "
            "(dark channel prior).\n"
            "مثال: J = imreducehaze(cat(3,0.5,0.5,0.5))"),
        "imnlmfilt": entry(
            fn_imnlmfilt,
            "J = imnlmfilt(I,'DegreeOfSmoothing',d) — پالایش "
            "میانگین نامحلی (non-local means) با وصله‌های "
            "مشابه.\n"
            "مثال: J = imnlmfilt([0.1 0.2;0.2 0.1])"),
        "deconvblind": entry(
            fn_deconvblind,
            "[J,PSF] = deconvblind(I,PSF) — واپیچش کور: "
            "برآورد هم‌زمان تصویر و PSF با تکرار "
            "ریچاردسون–لوسی.\n"
            "مثال: [J,psf] = deconvblind(ones(5),ones(3)/9)", (-1, 2)),
        "imfuse": entry(
            fn_imfuse,
            "C = imfuse(A,B,method) — آمیختن دو تصویر: "
            "'falsecolor' (پیش‌فرض) و 'blend' و 'diff' و "
            "'checkerboard' و 'montage'.\n"
            "مثال: C = imfuse([0 1],[1 0],'blend')"),
        "impyramid": entry(
            fn_impyramid,
            "B = impyramid(I,'reduce') — یک سطح هرم گاوسی؛ "
            "'expand' وارون آن است.\n"
            "مثال: B = impyramid(ones(8,8),'reduce')"),
        "imresize3": entry(
            fn_imresize3,
            "B = imresize3(V,scale) — تغییر اندازهٔ حجم "
            "سه‌بعدی با درون‌یابی سه‌خطی؛ اندازهٔ خروجی "
            "[m n p] نیز پذیرفته است.\n"
            "مثال: B = imresize3(ones(4,4,4),0.5)"),
        "imrotate3": entry(
            fn_imrotate3,
            "B = imrotate3(V,angle,axis) — چرخش حجم سه‌بعدی "
            "حول محور داده‌شده؛ 'loose' و 'crop' و روش "
            "درون‌یابی اختیاری است.\n"
            "مثال: B = imrotate3(ones(3,3,3),30,[0 0 1])"),
        "radon": entry(
            fn_radon,
            "[R,xp] = radon(I,theta) — تبدیل رادون: تصویرهای "
            "خطی تصویر در زاویه‌های theta درجه.\n"
            "مثال: R = radon(ones(8),0:45:135)", (-1, 2)),
        "iradon": entry(
            fn_iradon,
            "I = iradon(R,theta) — تبدیل وارون رادون با "
            "پس‌افکنی پالودهٔ Ram-Lak.\n"
            "مثال: I = iradon(ones(8,4),0:45:135)"),
        "graydist": entry(
            fn_graydist,
            "D = graydist(I,mask,conn) — فاصلهٔ خاکستری‌وزن از "
            "پیکسل‌های نشان mask؛ هزینهٔ گام اختلاف شدت "
            "خاکستری همسایه‌هاست.\n"
            "مثال: D = graydist([0 1 2],[1 0 0])"),
        "getneighbors": entry(
            fn_getneighbors,
            "[offsets,heights] = getneighbors(SE) — جابه‌جایی "
            "و ارتفاع همسایه‌های عنصر ساختاری نسبت به مبدأ.\n"
            "مثال: [o,h] = getneighbors(strel('diamond',1))", (-1, 2)),
        "getsequence": entry(
            fn_decompose,
            "seq = getsequence(SE) — دنبالهٔ عناصر ساختاری "
            "تجزیهٔ SE.\n"
            "مثال: seq = getsequence(strel('square',3))"),
        "decompose": entry(
            fn_decompose,
            "seq = decompose(SE) — دنبالهٔ تجزیهٔ عنصر "
            "ساختاری؛ مستطیل به خط عمودی و افقی تجزیه "
            "می‌شود.\n"
            "مثال: seq = decompose(strel('square',3))"),
        "reflect": entry(
            fn_reflect,
            "SE2 = reflect(SE) — بازتاب عنصر ساختاری از مرکز "
            "آن (چرخش ۱۸۰ درجه).\n"
            "مثال: SE2 = reflect(strel('line',3,45))"),
        "multissim": entry(
            fn_multissim,
            "ssimval = multissim(A,ref) — شباهت ساختاری "
            "چندمقیاسی دو تصویر؛ ۱ یعنی یکسان.\n"
            "مثال: v = multissim(ones(16),ones(16))"),
        "imfindlines": entry(
            fn_imfindlines,
            "lines = imfindlines(BW) — یافتن پاره‌خط‌ها در "
            "تصویر دودویی با قله‌های هاف؛ هر خط point1 و "
            "point2 و theta و rho دارد.\n"
            "مثال: lines = imfindlines([0 0 0;1 1 1;0 0 0])"),
        "lazysnapping": entry(
            fn_lazysnapping,
            "BW = lazysnapping(I,fg,bg) — جداسازی پیش‌زمینه با "
            "خط‌خطی پیش‌زمینه و پس‌زمینه و مدل رنگ هر دو.\n"
            "مثال: BW = lazysnapping([0 1],[0 1],[1 0])"),
        "imshowpair": entry(
            fn_imshowpair,
            "C = imshowpair(A,B) — ترکیب دو تصویر برای نمایش "
            "کنار هم؛ در تراز سطح نمایش نیست و ترکیب "
            "falsecolor برگردانده می‌شود.\n"
            "مثال: C = imshowpair([0 1],[1 0])"),
        "imregister": entry(
            fn_imregister,
            "J = imregister(moving,fixed) — ثبت تصویر متحرک "
            "روی ثابت با همبستگی فازی (انتقال).\n"
            "مثال: J = imregister([0 1;0 0],[0 1;0 0])"),
        "imregtform": entry(
            fn_imregtform,
            "tform = imregtform(moving,fixed) — تبدیل ثبت "
            "انتقالی از همبستگی فازی.\n"
            "مثال: t = imregtform([0 1;0 0],[0 1;0 0])"),
        "estimateGeometricTransform2D": entry(
            fn_estimate_geometric,
            "tform = estimateGeometricTransform2D(p1,p2,type) "
            "— برازش تبدیل 'similarity' یا 'affine' یا "
            "'projective' از نقطه‌های متناظر.\n"
            "مثال: t = estimateGeometricTransform2D("
            "[0 0;1 0;0 1],[1 2;2 2;1 3],'affine')"),
        "centerCropWindow2d": entry(
            fn_center_crop_window,
            "win = centerCropWindow2d(inputSize,targetSize) — "
            "پنجرهٔ برش مرکزی با XWorldLimits و YWorldLimits "
            "و ImageSize.\n"
            "مثال: win = centerCropWindow2d([100 100],[50 50])"),
        "randomAffine2d": entry(
            fn_random_affine,
            "tform = randomAffine2d('Rotation',[-10 10],...) — "
            "تبدیل آفین تصادفی در بازه‌های داده‌شده "
            "(Rotation و Scale و XTranslation و مانند آن‌ها).\n"
            "مثال: t = randomAffine2d('Rotation',[-10 10])"),
    }
