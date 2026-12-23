"""Rectangle intersection area (rectint) and polyline
intersection points (polyxpoly).

Both were undefined although polyarea/inpolygon/convhull exist, so
the documented overlap workflow died at the first call.  Witnesses:
the documented rectint example (rectint([0 0 3 3],[2 2 3 3]) = 1;
matrix form, one area per pair), analytic geometry, and independent
NumPy recomputation in test_rectpoly.py.

rectint(A, B): A is m-by-4 and B n-by-4, rows [x y width height];
result is m-by-n intersection areas.  Negative width/height is a
named error, never silently reinterpreted; NaN propagates to the
affected pair.  Edge/corner contact is zero area.

polyxpoly(x1, y1, x2, y2): intersection points of two polylines
(NaN separates parts; polygons are not auto-closed, matching
MATLAB).  [xi, yi, ii] also returns the 1-based segment indices
into the inputs as given.  Endpoint touches count once; collinear
overlap returns the two overlap endpoints.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def mat(name, v, allow_nan=False):
        if H["text_of"](v) is not None:
            err(f"{name}: ورودی باید ماتریس عددی باشد، نه رشته")
        try:
            a = H["as_array"](v)
        except EvalError:
            err(f"{name}: ورودی باید ماتریس عددی باشد")
        if not isinstance(a, np.ndarray) or a.ndim != 2 or a.size == 0:
            err(f"{name}: ورودی باید ماتریس عددی ناتهی باشد")
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(f"{name}: مختصات باید حقیقی باشند")
            a = a.real
        a = np.asarray(a, dtype=float)
        if np.any(np.isinf(a)):
            err(f"{name}: مختصات نامتناهی پذیرفته نیست")
        if not allow_nan and np.any(np.isnan(a)):
            err(f"{name}: مختصات NaN پذیرفته نیست")
        return a

    # ----------------------------------------------------- rectint
    def rects(name, v, what):
        a = mat(name, v, allow_nan=True)
        if a.shape[1] != 4:
            err(f"{name}: {what} باید چهار ستون داشته باشد "
                "[x y width height]")
        if np.any(a[:, 2:] < 0):
            err(f"{name}: عرض و ارتفاع {what} منفی نیست")
        return a

    def rectint(it, a):
        if len(a) != 2:
            err("rectint دو ورودی می‌خواهد: area = rectint(A, B) "
                "با سطرهای [x y width height]")
        A = rects("rectint", a[0], "A")
        B = rects("rectint", a[1], "B")
        # Interval overlap on each axis, broadcast m-by-n; NaN in
        # either rectangle propagates through the arithmetic.
        w = (np.minimum(A[:, [0]] + A[:, [2]], B[None, :, 0]
                        + B[None, :, 2])
             - np.maximum(A[:, [0]], B[None, :, 0]))
        h = (np.minimum(A[:, [1]] + A[:, [3]], B[None, :, 1]
                        + B[None, :, 3])
             - np.maximum(A[:, [1]], B[None, :, 1]))
        return np.maximum(w, 0.0) * np.maximum(h, 0.0)

    # --------------------------------------------------- polyxpoly
    def segments(name, xv, yv, what):
        x = mat(name, xv, allow_nan=True).ravel()
        y = mat(name, yv, allow_nan=True).ravel()
        if len(x) != len(y):
            err(f"{name}: طول x و y در {what} برابر نیست")
        segs = []
        for i in range(len(x) - 1):
            p, q = (x[i], y[i]), (x[i + 1], y[i + 1])
            if any(math.isnan(c) for c in p + q):
                continue
            segs.append((i + 1, p, q))  # 1-based, as given
        return segs

    def cross(u, v):
        return u[0] * v[1] - u[1] * v[0]

    def seg_hits(p, q, r, s):
        """Intersection points of segments pq and rs (0, 1 or 2)."""
        d1 = (q[0] - p[0], q[1] - p[1])
        d2 = (s[0] - r[0], s[1] - r[1])
        den = cross(d1, d2)
        rp = (r[0] - p[0], r[1] - p[1])
        scale = max(1.0, math.hypot(*d1) * math.hypot(*d2))
        if abs(den) > 1e-12 * scale:
            t = cross(rp, d2) / den
            u = cross(rp, d1) / den
            if -1e-12 <= t <= 1 + 1e-12 and -1e-12 <= u <= 1 + 1e-12:
                t = min(1.0, max(0.0, t))
                return [(p[0] + t * d1[0], p[1] + t * d1[1])]
            return []
        # Parallel: distinct lines never meet.
        if abs(cross(rp, d1)) > 1e-12 * max(1.0, math.hypot(*d1)):
            return []
        # Collinear (or degenerate): overlap interval on the
        # dominant axis of pq; a point segment reduces to a test.
        if d1 == (0.0, 0.0) and d2 == (0.0, 0.0):
            return [p] if p == r else []
        if d1 == (0.0, 0.0):
            return seg_hits(r, s, p, q)
        ax = 0 if abs(d1[0]) >= abs(d1[1]) else 1
        lo = max(min(p[ax], q[ax]), min(r[ax], s[ax]))
        hi = min(max(p[ax], q[ax]), max(r[ax], s[ax]))
        if lo > hi + 1e-12:
            return []
        def at(v):
            t = (v - p[ax]) / d1[ax]
            return (p[0] + t * d1[0], p[1] + t * d1[1])
        if hi - lo <= 1e-12:
            return [at(lo)]
        return [at(lo), at(hi)]

    def polyxpoly(it, a):
        if len(a) != 4:
            err("polyxpoly چهار ورودی می‌خواهد: "
                "[xi, yi, ii] = polyxpoly(x1, y1, x2, y2)")
        S1 = segments("polyxpoly", a[0], a[1], "خط نخست")
        S2 = segments("polyxpoly", a[2], a[3], "خط دوم")
        pts, idx = [], []
        for i, p, q in S1:
            for j, r, s in S2:
                for hit in seg_hits(p, q, r, s):
                    # A shared vertex is one intersection, not two.
                    if any(abs(hit[0] - e[0]) <= 1e-10
                           and abs(hit[1] - e[1]) <= 1e-10
                           for e in pts):
                        continue
                    pts.append(hit)
                    idx.append([i, j])
        xi = np.array([[p[0]] for p in pts], dtype=float) \
            .reshape(-1, 1)
        yi = np.array([[p[1]] for p in pts], dtype=float) \
            .reshape(-1, 1)
        ii = np.array(idx, dtype=float).reshape(-1, 2)
        return multi_out(it, [xi, yi, ii])

    cat = "هندسهٔ محاسباتی"
    return {
        "rectint": (rectint,
                    "area = rectint(A, B)\n"
                    "مساحت اشتراک مستطیل‌ها: A ماتریس m×4 و B "
                    "ماتریس n×4 با سطرهای [x y width height] و "
                    "خروجی m×n، یک مساحت برای هر جفت. تماس لبه یا "
                    "گوشه مساحت صفر است، NaN به همان جفت سرایت "
                    "می‌کند و عرض یا ارتفاع منفی خطاست.\n"
                    "مثال: a = rectint([0 0 3 3], [2 2 3 3])",
                    (-1, 1), cat),
        "polyxpoly": (polyxpoly,
                      "[xi, yi, ii] = polyxpoly(x1, y1, x2, y2)\n"
                      "نقاط تقاطع دو خط شکسته؛ NaN بخش‌ها را جدا "
                      "می‌کند و چندضلعی خودکار بسته نمی‌شود. ii "
                      "اندیس 1-مبنای قطعه‌ها در ورودی‌هاست. تماس "
                      "در رأس مشترک یک بار شمرده می‌شود و هم‌پوشانی "
                      "هم‌خط دو سر بازهٔ مشترک را می‌دهد.\n"
                      "مثال: [xi, yi] = polyxpoly([0 1], [0 1], "
                      "[0 1], [1 0])",
                      (-1, 3), cat),
    }
