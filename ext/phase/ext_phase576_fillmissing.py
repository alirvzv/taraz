"""Phase 576: fillmissing -- fill missing values (MATLAB semantics).

Step 142 (Plan-2 lane 2): rewritten against the MathWorks contract
after seeded differential fuzzing vs SciPy (PchipInterpolator /
CubicSpline not-a-knot) and the documented EndValues/MaxGap rules
found the previous implementation diverging in most regimes:

- 'EndValues' defaults to 'extrap' for every method (linear/spline/
  pchip/makima ends are extrapolated, previous leaves a leading gap,
  next leaves a trailing gap); it also accepts 'previous'/'next'
  and any non-moving method, not only none/nearest/extrap/scalar.
- 'MaxGap' is a distance in SamplePoints units: interior gap size
  is the sample-point distance between the surrounding non-missing
  values (y=[25 NaN NaN 100], default points: gap 3, not 2); an
  end cluster's size is measured from the data edge to the nearest
  non-missing sample point, and a single end value has gap 0.
  Non-integer MaxGap is legal.
- 'nearest' ties go to the next value (equidistant defaults next).
- 'spline' is the not-a-knot cubic spline (as interp1 'spline'),
  not a natural spline; 'pchip' uses the shape-preserving
  Fritsch-Carlson derivatives including the one-sided endpoint
  formula (SciPy PchipInterpolator, same algorithm as MATLAB).
- 'makima' (modified Akima) is a documented method and now works.
- Moving windows: scalar window w covers sample points in
  [t-w/2, t+w/2) (backward inclusive, forward exclusive), so an
  even window is centred on the current and previous elements and
  contains w points, not w+1; a two-element [b f] window covers
  [t-b, t+f] in SamplePoints units.
- A positional dim (1 or 2) is accepted; default is the first
  non-singleton dimension. 'constant' accepts a per-column (per
  operating-slice) vector. 'MissingLocations' logical mask is
  accepted and cannot combine with 'MaxGap'.

Taraz extension kept: the second output is an info struct
(method/filled/remaining/missingBefore) instead of MATLAB's
logical TF array; existing Taraz scripts rely on it.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    CAT = "آمار و احتمال"
    METHODS = ("constant", "previous", "next", "nearest", "linear",
               "spline", "pchip", "makima", "movmean", "movmedian")
    END_METHODS = ("previous", "next", "nearest", "linear",
                   "spline", "pchip", "makima", "constant")
    PchipInterpolator = H["lazy_attr"](
        "scipy.interpolate", "PchipInterpolator")
    CubicSpline = H["lazy_attr"]("scipy.interpolate", "CubicSpline")
    CubicHermiteSpline = H["lazy_attr"](
        "scipy.interpolate", "CubicHermiteSpline")

    def num(x):
        return np.array([[float(x)]])

    def interp_vals(method, xk, yk, xq):
        """Evaluate an interpolation method at xq, extrapolating
        with the method's own end behaviour (fillmissing ends and
        interior gaps share this)."""
        if len(xk) == 1:
            return np.full(len(xq), yk[0], dtype=float)
        if method == "linear" or len(xk) == 2 and method in (
                "spline", "makima"):
            out = np.interp(xq, xk, yk)
            sl = (yk[1] - yk[0]) / (xk[1] - xk[0])
            sr = (yk[-1] - yk[-2]) / (xk[-1] - xk[-2])
            out = np.where(xq < xk[0], yk[0] + sl * (xq - xk[0]), out)
            out = np.where(xq > xk[-1],
                           yk[-1] + sr * (xq - xk[-1]), out)
            return out
        if not np.all(np.isfinite(yk)):
            # A non-finite known value poisons the cubic family;
            # leave the gap unfilled rather than fabricate.
            return np.full(len(xq), np.nan)
        if method == "pchip":
            return PchipInterpolator(xk, yk, extrapolate=True)(xq)
        if method == "spline":
            return CubicSpline(xk, yk, bc_type="not-a-knot",
                               extrapolate=True)(xq)
        # makima: modified Akima derivatives, Hermite cubic
        m = np.diff(yk) / np.diff(xk)
        if len(m) > 1:
            me = np.concatenate(
                ([3 * m[0] - 2 * m[1], 2 * m[0] - m[1]], m,
                 [2 * m[-1] - m[-2], 3 * m[-1] - 2 * m[-2]]))
        else:
            me = np.concatenate(([m[0], m[0]], m, [m[0], m[0]]))
        w1 = np.abs(me[3:] - me[2:-1]) + np.abs(me[3:] + me[2:-1]) / 2
        w2 = np.abs(me[1:-2] - me[:-3]) + np.abs(me[1:-2] + me[:-3]) / 2
        den = w1 + w2
        deriv = np.where(
            den == 0, (me[1:-2] + me[2:-1]) / 2,
            (w1 * me[1:-2] + w2 * me[2:-1])
            / np.where(den == 0, 1, den))
        return CubicHermiteSpline(xk, yk, deriv, extrapolate=True)(xq)

    def fill_col(y, miss, xs, method, const, window, end_values,
                 max_gap):
        y = y.astype(float).copy()
        n = len(y)
        if not miss.any():
            return y
        known = np.where(~miss)[0]
        if len(known) == 0:
            if method == "constant":
                y[:] = const
            elif isinstance(end_values, float):
                y[:] = end_values
            return y
        runs = []
        i = 0
        while i < n:
            if miss[i]:
                j = i
                while j < n and miss[j]:
                    j += 1
                runs.append((i, j))
                i = j
            else:
                i += 1
        orig = np.where(miss, np.nan, y)
        for s, e in runs:
            if max_gap is not None:
                if s == 0:
                    gap = 0.0 if e - s == 1 else xs[known[0]] - xs[0]
                elif e == n:
                    gap = 0.0 if e - s == 1 \
                        else xs[-1] - xs[known[-1]]
                else:
                    gap = xs[e] - xs[s - 1]
                if gap > max_gap:
                    continue
            idx = np.arange(s, e)
            m = method
            if s == 0 or e == n:            # end gap
                if end_values == "none":
                    continue
                if isinstance(end_values, float):
                    y[idx] = end_values
                    continue
                if end_values != "extrap":
                    m = end_values
            if m == "constant":
                y[idx] = const
            elif m == "previous":
                if s > 0:
                    y[idx] = orig[s - 1]
            elif m == "next":
                if e < n:
                    y[idx] = orig[e]
            elif m == "nearest":
                for k in idx:
                    left = known[known < k]
                    right = known[known > k]
                    if len(left) and len(right):
                        # equidistant defaults to next
                        y[k] = orig[left[-1]] \
                            if xs[k] - xs[left[-1]] \
                            < xs[right[0]] - xs[k] \
                            else orig[right[0]]
                    elif len(left):
                        y[k] = orig[left[-1]]
                    else:
                        y[k] = orig[right[0]]
            elif m in ("linear", "spline", "pchip", "makima"):
                y[idx] = interp_vals(m, xs[known], orig[known],
                                     xs[idx])
            else:                           # movmean / movmedian
                for k in idx:
                    if np.isscalar(window):
                        sel = (xs >= xs[k] - window / 2) \
                            & (xs < xs[k] + window / 2)
                    else:
                        sel = (xs >= xs[k] - window[0]) \
                            & (xs <= xs[k] + window[1])
                    seg = orig[sel]
                    seg = seg[np.isfinite(seg)]
                    if seg.size:
                        y[k] = seg.mean() if m == "movmean" \
                            else np.median(seg)
        return y

    def fillmissing(it, a):
        if len(a) < 2:
            raise EvalError("fillmissing: [y, info] = fillmissing(x, "
                            "'linear')")
        # step 1276 (fuzz1271 D08): datetime/duration arrays fill
        # on their serial/day values and wrap back into the same
        # kind (Format/unit/TimeZone ride the operand's _spawn);
        # a constant or EndValues of the same kind is its scalar
        # serial/day value
        proto = a[0] if isinstance(
            a[0], (H["DateTimeArray"], H["DurationArray"])) else None
        if proto is not None:
            a = list(a)
            a[0] = np.array([[float(x) for x in row]
                             for row in proto.data], dtype=float) \
                .reshape(proto.shape) if proto.size else \
                np.empty(proto.shape)
            for k in range(1, len(a)):
                if isinstance(a[k], type(proto)) and a[k].size == 1:
                    a[k] = np.array([[float(a[k].data[0][0])]])
        X = H["as_array"](a[0])
        if isinstance(X, str) or not isinstance(X, np.ndarray) \
                or X.ndim > 2:
            raise EvalError("fillmissing: x بردار یا ماتریس عددی است")
        if np.iscomplexobj(X):
            raise EvalError("fillmissing: x حقیقی است")
        X = X.astype(float)
        t = H["text_of"](a[1])
        method = t.strip().lower() if t is not None else None
        if method not in METHODS:
            raise EvalError("fillmissing: روش یکی از " +
                            " و ".join(METHODS) + " است")
        rest = list(a[2:])
        const = None
        window = None
        if method == "constant":
            if not rest or H["text_of"](rest[0]) is not None:
                raise EvalError("fillmissing: 'constant' مقدار "
                                "پرکردن می‌خواهد")
            carr = H["as_array"](rest[0])
            if isinstance(carr, str) or np.iscomplexobj(carr):
                raise EvalError("fillmissing: مقدار constant عددی "
                                "است")
            const = np.asarray(carr, dtype=float).ravel(order="F")
            rest = rest[1:]
        elif method in ("movmean", "movmedian"):
            if not rest or H["text_of"](rest[0]) is not None:
                raise EvalError("fillmissing: روش متحرک پنجره "
                                "می‌خواهد")
            warr = np.asarray(H["as_array"](rest[0]), dtype=float) \
                .ravel(order="F")
            if warr.size == 1:
                window = float(warr[0])
            elif warr.size == 2:
                window = (float(warr[0]), float(warr[1]))
            else:
                raise EvalError("fillmissing: پنجره اسکالر مثبت یا "
                                "[b f] است")
            if not np.all(np.isfinite(warr)) or np.any(warr < 0) \
                    or (np.isscalar(window) and window <= 0):
                raise EvalError("fillmissing: پنجره مثبت است")
            rest = rest[1:]
        dim = None
        if rest and H["text_of"](rest[0]) is None:
            try:
                dim = float(H["scalar"](rest[0]))
            except EvalError:
                raise EvalError("fillmissing: dim ۱ یا ۲ است") \
                    from None
            if dim not in (1.0, 2.0):
                raise EvalError("fillmissing: dim ۱ یا ۲ است")
            dim = int(dim)
            rest = rest[1:]
        if dim is None:
            dim = 1 if X.shape[0] != 1 else 2
        opts = H["name_value"](
            "fillmissing", rest,
            ["SamplePoints", "EndValues", "MaxGap",
             "MissingLocations"])
        # operate along dim: work on columns of M
        M = X if dim == 1 else X.T
        n = M.shape[0]
        if "SamplePoints" in opts:
            xs = np.asarray(H["as_array"](opts["SamplePoints"]),
                            dtype=float).ravel(order="F")
            if xs.size != n or np.any(np.diff(xs) <= 0) \
                    or not np.all(np.isfinite(xs)):
                raise EvalError("fillmissing: SamplePoints صعودی و "
                                "هم‌طول بُعد عملکرد است")
        else:
            xs = np.arange(1, n + 1, dtype=float)
        end_values = "extrap"
        if "EndValues" in opts:
            v = opts["EndValues"]
            tv = H["text_of"](v)
            if tv is not None:
                ev = tv.strip().lower()
                if ev not in ("none", "extrap") + END_METHODS:
                    raise EvalError(
                        "fillmissing: EndValues یکی از 'extrap'، "
                        "'none'، روش‌های پرکردن یا عدد است")
                end_values = ev
            else:
                try:
                    end_values = float(H["scalar"](v))
                except EvalError:
                    raise EvalError("fillmissing: EndValues متن یا "
                                    "عدد است") from None
        max_gap = None
        if "MaxGap" in opts:
            try:
                max_gap = float(H["scalar"](opts["MaxGap"]))
            except EvalError:
                raise EvalError("fillmissing: MaxGap عدد نامنفی "
                                "است") from None
            if max_gap < 0 or not np.isfinite(max_gap):
                raise EvalError("fillmissing: MaxGap عدد نامنفی "
                                "است")
        if "MissingLocations" in opts:
            if max_gap is not None:
                raise EvalError("fillmissing: MissingLocations با "
                                "MaxGap جمع نمی‌شود")
            loc = H["as_array"](opts["MissingLocations"])
            if not isinstance(loc, np.ndarray) \
                    or loc.shape != X.shape:
                raise EvalError("fillmissing: MissingLocations "
                                "هم‌اندازهٔ x است")
            miss_all = loc.astype(bool)
        else:
            miss_all = np.isnan(X)
        miss_M = miss_all if dim == 1 else miss_all.T
        if const is not None and const.size not in (1, M.shape[1]):
            raise EvalError("fillmissing: مقدار constant اسکالر یا "
                            "به شمار ستون‌هاست")
        before = int(miss_M.sum())
        cols = []
        for c in range(M.shape[1]):
            cc = float(const[0] if const.size == 1 else const[c]) \
                if const is not None else 0.0
            cols.append(fill_col(M[:, c], miss_M[:, c], xs, method,
                                 cc, window, end_values, max_gap))
        Y = np.column_stack(cols) if M.shape[1] else M
        out = Y if dim == 1 else Y.T
        after = int(np.isnan(out).sum())
        fields = ["method", "filled", "remaining", "missingBefore"]
        row = {"method": method,
               "filled": num(before - int(
                   (miss_M & np.isnan(Y)).sum())),
               "remaining": num(after),
               "missingBefore": num(before)}
        if proto is not None:
            out = proto._spawn(
                [[float(x) for x in row] for row in out],
                ncols=out.shape[1])
        return H["multi_out"](it, [out, StructArray(fields, [[row]])])

    return {"fillmissing": (
        fillmissing,
        "[y, info] = fillmissing(x, 'linear')\n"
        "پرکردن مقدارهای گمشده (NaN) در بُعد نخست غیرتکین (یا dim "
        "داده‌شده): روش constant با مقدار اسکالر یا بردار ستونی، "
        "previous و next و nearest (تساوی فاصله با next)، درون‌یابی "
        "linear و spline (مکعبی not-a-knot) و pchip (مکعبی یکنوا) و "
        "makima، و movmean و movmedian با پنجرهٔ اسکالر یا [b f] در "
        "واحد SamplePoints. 'SamplePoints' مختصات x، 'EndValues' "
        "رفتار شکاف‌های ابتدا/انتها (پیش‌فرض 'extrap'؛ یا 'none'، "
        "روش پرکردن، یا عدد)، 'MaxGap' بیشینهٔ فاصلهٔ نمونه‌ای "
        "شکاف پرشونده و 'MissingLocations' ماسک منطقی گمشدگی است.\n"
        "مثال: [y, info] = fillmissing([1 NaN 3 NaN 5], 'linear')",
        (-1, 2), CAT)}
