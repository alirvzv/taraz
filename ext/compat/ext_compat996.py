# -*- coding: utf-8 -*-
"""گام ۹۹۶ — پایه‌های غایب لایهٔ دوم اسکریپت واقعی (لاین ۱):
rref و semilogx و semilogy و loglog و imshow.

شاهد اندازه‌گیری (notes/COMPETITOR-COMPAT-2026-12-29-fa.md):
پس از دروازهٔ پارسر گام ۹۹۴، در لایهٔ دوم ۴۸ اسکریپت واقعی
دست‌نخورده، تک‌موردهای rref و semilogx غایب بودند و imshow
تنها نام غایب مجموعهٔ نمایندهٔ Image Processing بود
(۴۱/۴۲)؛ هر پنج نام پیش از ساخت در mr.BUILTINS غایب
راستی‌آزمایی شدند. دادهٔ نمایشی MathWorks (cameraman.tif و
coins.png و مانندشان) حق نشر دارد و ساخته یا همراه نمی‌شود؛
imshow('coins.png') بی‌فایل خطای روشن «یافت نشد» می‌دهد.

قراردادها:
- rref(A) و rref(A,tol) و [R,p]=rref(...): فرم پلکانی کاهش‌یافته
  با محورگیری جزئی؛ tol پیش‌فرض eps*max(size(A))*norm(A,inf)
  (قرارداد مستند Octave و MATLAB) و p ستون‌های محوری ۱-مبنا.
  اوراکل: Octave 8.4.0 روی همین ماشین (عددها در
  notes/compat/compat996-fa.md).
- semilogx/semilogy/loglog: همان تجزیهٔ آرگومان plot هسته
  (جفت‌ها، سبک خط، Y ماتریسی) روی حالت axes موجود؛ محور
  لگاریتمی واقعاً با log10 بدل می‌شود تا رندر ASCII شکل
  لگاریتمی داشته باشد، مقدار نامثبت روی محور لگاریتمی گسست
  (NaN) می‌شود، مقیاس در دیکشنری axes (xscale/yscale) و در
  ویژگی‌های شیء gca (XScale/YScale) می‌نشیند و حدهای axis()
  در واحد اصلی داده بازخوانده می‌شود. محدودیت صادقانه:
  رندر ASCII هسته برچسب تیک لگاریتمی ندارد، پس عددهای کنار
  محور لگاریتمی توان‌های ۱۰‌اند (۰ تا ۲ برای ۱ تا ۱۰۰)، نه
  خود داده؛ و plot سادهٔ بعدی ویژگی XScale شیء gca را به
  linear برنمی‌گرداند، چون شیء gca (ext_compat405) از
  دیکشنری رسم جداست و این لاین mr.py را دست نمی‌زند.
- imshow(I) و imshow(I,[low high]) و imshow(I,[]) و
  imshow(I,map) و imshow(filename) و جفت‌های نام‌مقدار
  InitialMagnification و DisplayRange و Parent و Border:
  تصویر خاکستری/RGB/شاخص‌دار/منطقی/uint8/uint16/double در
  [0,1] با رمپ ASCII روی خروجی می‌نشیند، حالت axes
  (xlim/ylim برابر [0.5 W+0.5] و [0.5 H+0.5] و axis_mode
  برابر image) ست می‌شود و دستگیرهٔ image با CData و
  DisplayRange و XData و YData بازمی‌گردد. double بیرون از
  [0,1] چون MATLAB بریده (clip) می‌شود؛ NaN سیاه است.
  فایل با imread موجود خوانده می‌شود و چون imread تراز
  double در بازهٔ ۰ تا ۲۵۵ می‌دهد، بازهٔ نمایش فایل بر ۲۵۵
  مقیاس می‌شود (قرارداد همین‌جا، نه MATLAB).
mr.py دست نخورد؛ وابستگی تازه‌ای نیست.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    StringArray = H["StringArray"]
    SparseArray = H["SparseArray"]
    ORIG = dict(_mr.BUILTINS)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def numeric(name, v, what="ورودی"):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StructArray, StringArray)):
            err(name, f"{what} ماتریس عددی می‌خواهد")
        try:
            a = as_array(v)
        except EvalError:
            raise
        except Exception:
            err(name, f"{what} ماتریس عددی می‌خواهد")
        if isinstance(a, str) or a.dtype == object:
            err(name, f"{what} ماتریس عددی می‌خواهد")
        return a

    # ------------------------------------------------------ rref
    def rref(it, a):
        if len(a) not in (1, 2):
            err("rref", "rref(A) یا rref(A,tol) یا [R,p]=rref(A)")
        A = numeric("rref", a[0], "A")
        if A.ndim != 2:
            err("rref", "A ماتریس دوبعدی می‌خواهد")
        # step 1371: class/storage preserved like Octave --
        # single stays single, sparse stays sparse
        sparse_in = isinstance(a[0], SparseArray)
        out_dtype = (np.complex64 if A.dtype == np.complex64
                     else complex if np.iscomplexobj(A)
                     else np.float32 if A.dtype == np.float32
                     else float)
        dtype = complex if np.iscomplexobj(A) else float
        R = np.array(A, dtype=dtype)
        m, n = R.shape
        if len(a) == 2:
            t = numeric("rref", a[1], "tol")
            if t.size != 1 or np.iscomplexobj(t) \
                    or np.isnan(float(np.asarray(t, dtype=float)
                                         .ravel()[0])):
                err("rref", "tol اسکالر حقیقی می‌خواهد")
            tol = float(np.asarray(t, dtype=float).ravel()[0])
        elif m and n:
            tol = float(np.finfo(float).eps * max(m, n)
                        * np.max(np.sum(np.abs(R), axis=1)))
        else:
            tol = 0.0
        pivots = []
        row = 0
        for col in range(n):
            if row >= m:
                break
            cand = np.abs(R[row:, col])
            k = int(np.argmax(cand)) if cand.size else 0
            if cand.size == 0 or cand[k] <= tol:
                R[row:, col] = 0  # negligible column, cleaned
                continue
            piv = row + k
            if piv != row:
                R[[row, piv]] = R[[piv, row]]
            R[row] = R[row] / R[row, col]
            for i in range(m):
                if i != row and R[i, col] != 0:
                    R[i] = R[i] - R[i, col] * R[row]
            pivots.append(col + 1)
            row += 1
        # No blanket |R|<=tol cleanup (step 1371): with tol>1 it
        # zeroed the pivot 1 itself (rref(2,1.5) gave 0, Octave
        # gives 1), and small non-pivot entries survive in
        # Octave (rref([2 0.001],0.01) keeps 5e-4).
        R = R.astype(out_dtype)
        if sparse_in:
            R = SparseArray(R)
        p = np.array([pivots], dtype=float) if pivots \
            else np.empty((1, 0), dtype=float)
        return multi_out(it, [R, p])

    # ------------------------------------------- semilog / loglog
    def _log_plot(name, xlog, ylog):
        def fn(it, a):
            if not a:
                err(name, f"{name}(x,y) یا {name}(y) داده می‌خواهد")
            fig = _mr._ensure_figure(it)
            ax = fig["axes"][fig["current"]]
            offset = len(ax["series"]) if ax["hold"] else 0
            try:
                series = _mr._plot_series(a, offset)
            except EvalError as e:
                raise EvalError(
                    str(e).replace("plot", name, 1)) from None
            out = []
            xext, yext = [], []
            for xs, ys, marker, line in series:
                xs = np.array(xs, dtype=float)
                ys = np.array(ys, dtype=float)
                if xlog:
                    good = np.isfinite(xs) & (xs > 0)
                    if not good.any():
                        err(name, "x مثبت لازم است؛ همهٔ xها "
                                  "نامثبت یا نامتناهی‌اند")
                    xext.extend(xs[good].tolist())
                    xs = np.where(good, np.log10(
                        np.where(good, xs, 1.0)), np.nan)
                if ylog:
                    good = np.isfinite(ys) & (ys > 0)
                    if not good.any():
                        err(name, "y مثبت لازم است؛ همهٔ yها "
                                  "نامثبت یا نامتناهی‌اند")
                    yext.extend(ys[good].tolist())
                    ys = np.where(good, np.log10(
                        np.where(good, ys, 1.0)), np.nan)
                out.append((xs, ys, marker, line))
            if ax["series"] and not ax["hold"]:
                if fig["rows"] * fig["cols"] == 1 \
                        and len(it.figures) == 1:
                    _mr._flush_figure(it)
                    fig = _mr._ensure_figure(it)
                    ax = fig["axes"][0]
                else:
                    ax = _mr._new_axes()
                    fig["axes"][fig["current"]] = ax
            ax["series"].extend(out)
            ax["xscale"] = "log" if xlog else "linear"
            ax["yscale"] = "log" if ylog else "linear"
            if xlog:
                ax["xlim"] = [min(xext), max(xext)] \
                    if min(xext) < max(xext) else \
                    [min(xext) / 10.0, max(xext) * 10.0]
            if ylog:
                ax["ylim"] = [min(yext), max(yext)] \
                    if min(yext) < max(yext) else \
                    [min(yext) / 10.0, max(yext) * 10.0]
            gca = ORIG["gca"](it, [])
            gca.props["XScale"] = ax["xscale"]
            gca.props["YScale"] = ax["yscale"]
            return None
        return fn

    # ----------------------------------------------------- imshow
    _RAMP = " .:-=+*#%@"
    _IMSHOW_KEYS = ("initialmagnification", "displayrange",
                    "parent", "border")

    def _gray(name, img):
        """(intensity in [0,1] before display range, colormap)."""
        if img.dtype == bool:
            return img.astype(float), None
        if img.ndim == 3:
            if img.shape[2] != 3:
                err(name, "تصویر RGB سه کانال می‌خواهد: MxNx3")
            rgb = img.astype(float)
            if img.dtype == np.uint8:
                rgb = rgb / 255.0
            elif img.dtype == np.uint16:
                rgb = rgb / 65535.0
            lum = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1]
                   + 0.114 * rgb[:, :, 2])
            return lum, None
        if img.ndim != 2:
            err(name, "تصویر ماتریس دوبعدی یا MxNx3 می‌خواهد")
        if img.dtype == np.uint8:
            return img.astype(float) / 255.0, None
        if img.dtype == np.uint16:
            return img.astype(float) / 65535.0, None
        if np.issubdtype(img.dtype, np.integer):
            info = np.iinfo(img.dtype)
            return img.astype(float) / float(info.max), None
        return img.astype(float), None

    def imshow(it, a):
        if not a:
            err("imshow", "imshow(I) یا imshow(filename) می‌خواهد")
        args = list(a)
        from_file = False
        filename = text_of(args[0])
        if filename is not None:
            try:
                img = ORIG["imread"](it, [args[0]])
            except EvalError as e:
                err("imshow", f"فایل تصویر خوانده نشد: {filename} "
                              f"({e})؛ از دادهٔ نمایشی فقط "
                              "cameraman.tif و coins.png و "
                              "pout.tif همراه تراز است، آن هم "
                              "جایگزین مصنوعی خود تراز")
            from_file = True
            args = args[1:]
        else:
            img = numeric("imshow", args[0], "I")
            args = args[1:]
        if np.iscomplexobj(img):
            err("imshow", "تصویر حقیقی می‌خواهد، نه مختلط")
        if img.size == 0:
            err("imshow", "تصویر خالی نمایش داده نمی‌شود")
        disp = None        # [low high] in intensity units
        cmap = None
        parent = None
        # positional display range / colormap
        if args and text_of(args[0]) is None:
            spec = numeric("imshow", args[0], "بازهٔ نمایش")
            if spec.size == 0:
                disp = "auto"
            elif spec.ndim == 2 and spec.shape[1] == 3 \
                    and spec.shape[0] > 1:
                cmap = np.asarray(spec, dtype=float)
                if not np.isfinite(cmap).all() \
                        or (cmap < 0).any() or (cmap > 1).any():
                    err("imshow", "نقشهٔ رنگ شدت در [0,1] می‌خواهد")
            elif spec.size == 2:
                lo, hi = np.asarray(spec, dtype=float).ravel()
                if not np.isfinite([lo, hi]).all() or lo >= hi:
                    err("imshow", "بازهٔ نمایش [low high] با "
                                  "low<high می‌خواهد")
                disp = [float(lo), float(hi)]
            else:
                err("imshow", "ورودی دوم [low high] یا [] یا "
                              "نقشهٔ رنگ Mx3 است")
            args = args[1:]
        while args:
            key = text_of(args[0])
            if key is None or key.strip().lower() \
                    not in _IMSHOW_KEYS or len(args) < 2:
                err("imshow", "جفت نام‌مقدار پشتیبانی‌شده: "
                              "'InitialMagnification'، "
                              "'DisplayRange'، 'Parent'، 'Border'")
            k = key.strip().lower()
            val = args[1]
            if k == "displayrange":
                spec = numeric("imshow", val, "DisplayRange")
                if spec.size == 0:
                    disp = "auto"
                elif spec.size == 2:
                    lo, hi = np.asarray(spec, dtype=float).ravel()
                    if not np.isfinite([lo, hi]).all() or lo >= hi:
                        err("imshow", "DisplayRange برابر "
                                      "[low high] با low<high است")
                    disp = [float(lo), float(hi)]
                else:
                    err("imshow", "DisplayRange برابر [low high] "
                                  "یا [] است")
            elif k == "parent":
                if not isinstance(val, _mr.UIObject) \
                        or val.kind != "axes":
                    err("imshow", "Parent یک axes می‌خواهد: "
                                  "imshow(I,'Parent',gca)")
                parent = val
            elif k == "border":
                if (text_of(val) or "").strip().lower() \
                        not in ("tight", "loose"):
                    err("imshow", "Border یکی از 'tight' و "
                                  "'loose' است")
            else:  # InitialMagnification: display-only here
                t = text_of(val)
                if t is not None:
                    if t.strip().lower() != "fit":
                        err("imshow", "InitialMagnification عدد "
                                      "مثبت یا 'fit' است")
                else:
                    v = numeric("imshow", val,
                                "InitialMagnification")
                    if v.size != 1 or not np.isfinite(v).all() \
                            or float(np.asarray(v, dtype=float)
                                     .ravel()[0]) <= 0:
                        err("imshow", "InitialMagnification عدد "
                                      "مثبت یا 'fit' است")
            args = args[2:]

        if cmap is not None:
            if img.ndim != 2:
                err("imshow", "تصویر شاخص‌دار ماتریس دوبعدی است")
            idx = np.asarray(img, dtype=float)
            base = 0 if img.dtype in (np.uint8, np.uint16) else 1
            pos = np.clip(np.nan_to_num(idx, nan=base) - base,
                          0, len(cmap) - 1).astype(int)
            rgb = cmap[pos]
            gray = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1]
                    + 0.114 * rgb[:, :, 2])
            lo_hi = [0.0, 1.0]
            disp_prop = [1.0, float(len(cmap))]
        else:
            gray, _ = _gray("imshow", img)
            if from_file and gray.size and np.nanmax(gray) > 1:
                gray = gray / 255.0
            if disp == "auto":
                finite = gray[np.isfinite(gray)]
                lo_hi = [float(finite.min()), float(finite.max())] \
                    if finite.size else [0.0, 1.0]
                if lo_hi[0] >= lo_hi[1]:
                    lo_hi = [lo_hi[0], lo_hi[0] + 1.0]
            elif disp is not None:
                # MATLAB range is in image units; uint8/uint16
                # were scaled above, so scale the range too
                scale = 255.0 if img.dtype == np.uint8 else \
                    65535.0 if img.dtype == np.uint16 else 1.0
                lo_hi = [disp[0] / scale, disp[1] / scale]
            else:
                lo_hi = [0.0, 1.0]
            scale = 255.0 if img.dtype == np.uint8 else \
                65535.0 if img.dtype == np.uint16 else 1.0
            if from_file and scale == 1.0 and gray.size \
                    and np.nanmax(gray) <= 1:
                scale = 255.0
            disp_prop = list(disp) if isinstance(disp, list) \
                else [lo_hi[0] * scale, lo_hi[1] * scale]
        hgt, wid = gray.shape
        inten = (np.nan_to_num(gray, nan=lo_hi[0])
                 - lo_hi[0]) / (lo_hi[1] - lo_hi[0])
        inten = np.clip(inten, 0.0, 1.0)
        # ASCII render, block-mean downsampled, char aspect ~2:1
        cols = min(wid, 61)
        rows = hgt if hgt <= 31 and wid <= 61 else \
            max(1, min(31, round(cols * hgt / wid * 0.5)))
        small = np.zeros((rows, cols))
        for r in range(rows):
            r0, r1 = r * hgt // rows, max(r + 1, (r + 1) * hgt
                                          // rows)
            for c in range(cols):
                c0, c1 = c * wid // cols, max(c + 1, (c + 1)
                                              * wid // cols)
                small[r, c] = inten[r0:r1, c0:c1].mean()
        lines = ["".join(_RAMP[min(len(_RAMP) - 1,
                                    int(v * len(_RAMP)))]
                         for v in row).rstrip()
                 for row in small]
        it.output.extend(lines)
        # axes state, MATLAB imshow shape
        fig = _mr._ensure_figure(it)
        ax = fig["axes"][fig["current"]]
        if not ax["hold"]:
            ax["series"] = []
        ax["image"] = {"size": [int(hgt), int(wid)],
                       "display_range": list(lo_hi),
                       "filename": filename if from_file else ""}
        ax["xlim"] = [0.5, wid + 0.5]
        ax["ylim"] = [0.5, hgt + 0.5]
        ax["axis_mode"] = "image"
        ax["xscale"] = ax["yscale"] = "linear"
        props = {"CData": img,
                 "DisplayRange": np.array([disp_prop], dtype=float),
                 "XData": np.array([[1.0, float(wid)]]),
                 "YData": np.array([[1.0, float(hgt)]]),
                 "Tag": "", "Visible": "on"}
        if cmap is not None:
            props["Colormap"] = cmap
        handle = _mr.UIObject("image", props)
        if parent is not None:
            parent.props["Image"] = handle
            parent.props["XLim"] = np.array([ax["xlim"]],
                                            dtype=float)
            parent.props["YLim"] = np.array([ax["ylim"]],
                                            dtype=float)
        return handle

    cat_matrix = "ماتریس و عدد"
    cat_plot = "نمودار متنی"
    return {
        "rref": (
            rref,
            "R = rref(A)  یا  [R,p] = rref(A,tol)\n"
            "فرم پلکانی کاهش‌یافتهٔ سطری A با محورگیری جزئی؛ p "
            "ستون‌های محوری است. tol پیش‌فرض "
            "eps*max(size(A))*norm(A,inf) است.\n"
            "مثال: R = rref([1 2 3; 4 5 6; 7 8 10])",
            (-1, 2), cat_matrix),
        "semilogx": (
            _log_plot("semilogx", True, False),
            "semilogx(x,y)  یا  semilogx(y)\n"
            "نمودار با محور x لگاریتمی (پایهٔ ۱۰) و y خطی، روی "
            "همان حالت plot؛ مقدار نامثبت x گسست می‌شود و "
            "XScale شیء gca برابر 'log' می‌نشیند. عددهای کنار "
            "محور لگاریتمی در رندر متنی توان‌های ۱۰‌اند.\n"
            "مثال: semilogx([1 10 100], [1 2 3])",
            (-1, 0), cat_plot),
        "semilogy": (
            _log_plot("semilogy", False, True),
            "semilogy(x,y)  یا  semilogy(y)\n"
            "نمودار با محور y لگاریتمی (پایهٔ ۱۰) و x خطی، روی "
            "همان حالت plot؛ مقدار نامثبت y گسست می‌شود و "
            "YScale شیء gca برابر 'log' می‌نشیند. عددهای کنار "
            "محور لگاریتمی در رندر متنی توان‌های ۱۰‌اند.\n"
            "مثال: semilogy([1 2 3], [1 10 100])",
            (-1, 0), cat_plot),
        "loglog": (
            _log_plot("loglog", True, True),
            "loglog(x,y)  یا  loglog(y)\n"
            "نمودار با هر دو محور لگاریتمی (پایهٔ ۱۰)، روی همان "
            "حالت plot؛ مقدار نامثبت گسست می‌شود و XScale و "
            "YScale شیء gca برابر 'log' می‌نشینند. عددهای کنار "
            "محورها در رندر متنی توان‌های ۱۰‌اند.\n"
            "مثال: loglog([1 10 100], [1 100 10000])",
            (-1, 0), cat_plot),
        "imshow": (
            imshow,
            "imshow(I)  یا  imshow(I,[low high])  یا  "
            "imshow(filename)\n"
            "نمایش تصویر خاکستری/RGB/شاخص‌دار/uint8/double در "
            "[0,1] با رمپ متنی ASCII؛ حدهای axes برابر "
            "[0.5 W+0.5] و [0.5 H+0.5] می‌نشیند و دستگیرهٔ "
            "image با CData بازمی‌گردد. imshow('coins.png') و "
            "خویشانش جایگزین مصنوعی همراه تراز را نشان "
            "می‌دهد، نه فایل MathWorks را.\n"
            "مثال: imshow([0 0.5; 0.5 1])",
            (-1, 1), cat_plot),
    }
