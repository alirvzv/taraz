"""Plan-2 step 301 (Lane 1): interpolation defects D1-D2.

Witness: fuzz298_scratch.py (seeds 298298/2718/42, SciPy
reference adapted to the documented MathWorks contract)
recorded 15 mismatches / 5,154 elements after ext_fuzz298,
exactly the two classes catalogued in fuzz298-fa.md and
pinned as expectedFailure in test_fuzz298.py:

D1  griddedInterpolant non-2-D forms were rejected: the
    documented 1-D griddedInterpolant(x, v[, method[,
    extrapolation]]), the V-only default-grid form
    griddedInterpolant(V[, method[, extrapolation]]), and
    the N-D cell form griddedInterpolant({x, y, z, ...}, V).
    Also accepted here, consistently with the existing
    (x, y, V) form: separate grid vectors / full grids
    griddedInterpolant(x, y, z, ..., V) for three or more
    dimensions, and evaluation F({xq, yq, zq, ...}) and
    F(P) with P an N-by-ndim point matrix.
D2  scatteredInterpolant was 2-D only: the documented
    scatteredInterpolant(x, y, z, v[, method[,
    extrapolation]]) and the N-by-3 point-matrix form
    scatteredInterpolant(P, v, ...) now work, with
    F(xq, yq, zq) and F(P) evaluation.

Methods (documented): gridded 'linear' (default),
'nearest', 'cubic', 'spline', 'makima' in any dimension
and 'pchip', 'next', 'previous' in 1-D only; scattered
'linear' (default), 'nearest', 'natural'.  Extrapolation
vocabulary is the one the existing 2-D forms support:
gridded 'linear' (default; the method extended outside),
'nearest' and 'clip' (query clamped to the grid, then the
method evaluated, exactly as core _eval_grid), 'none'
(NaN outside); scattered 'linear' (default unless the
method is 'nearest'; nearest boundary tetrahedron's
affine extension, the 3-D analogue of the core 2-D rule),
'nearest', 'none'.

Conventions: descending grid vectors are flipped.  The
separate-vector form (x, y, z, ..., V) keeps the meshgrid
order of the existing 2-D form -- query dimensions (x, y)
against Values axes (y, x, z, ...), axis_order (1, 0, 2,
...).  Step 1066 (D1 of fuzz1062) corrected the cell form
griddedInterpolant({x, y, ...}, V) and the V-only form to
the documented ndgrid orientation -- size(V) is
[numel(x) numel(y) ...], the V-only grid is 1:size(V, i)
per dimension, axis_order is the identity and Values is
stored exactly as given; before that both read meshgrid,
so real MATLAB code either errored or was silently
transposed.  The 2-D separate-vector form still delegates
to the captured core builtin; the 2-D cell form is built
here (core _gridded_builtin agrees) and evaluated by core
_call_interpolant, which transposes ndgrid Values for
_eval_grid and answers F({xq, yq}) as [numel(xq) numel(yq)].

Registration: ext_compat* modules load after ext_phase*
and may override a builtin (mr.py _load_extensions, step
181).  Evaluation dispatch is core machinery
(mr._call_interpolant), so this module wraps it -- the
ext_compat293 _mldivide precedent -- and handles only
gridded objects whose grid_vecs length is not 2 and
scattered objects with N-by-3 points; everything else
delegates to the captured original.  The ND object state
(grid_vecs/axis_order storage, copy, GridVectors get/set,
1-D Method setter, display, save/load) lives in mr.py,
where the property machinery is; constructors and ND
evaluation live here.

Stated gaps (documented but not in the D1/D2 catalogue):
empty griddedInterpolant()/scatteredInterpolant(),
multi-valued Values (extra dimensions / matrix v), and
ExtrapolationMethod values beyond the existing vocabulary
(MathWorks also accepts any method name there).
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title
    InterpolantObject = _mr.InterpolantObject
    numeric_arg = _mr._numeric_arg

    GRID_METHODS = ("linear", "nearest", "cubic", "spline",
                    "makima")
    GRID_METHODS_1D = GRID_METHODS + ("pchip", "next",
                                      "previous")
    GRID_EXTRAP = ("linear", "nearest", "clip", "none")
    SCAT_METHODS = ("linear", "nearest", "natural")
    SCAT_EXTRAP = ("linear", "nearest", "none")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def axis_order(ndim, ndgrid=False):
        if ndim == 1 or ndgrid:
            return tuple(range(ndim))
        return (1, 0) + tuple(range(2, ndim))

    def strip_texts(name, a):
        rest = list(a)
        texts = []
        while rest and text_of(rest[-1]) is not None:
            texts.insert(0, text_of(rest.pop()).strip().lower())
        if len(texts) > 2:
            err(name, "فقط method و extrapolation متنی اند")
        return rest, texts

    # ---- gridded construction helpers ----

    def grid_vector(name, arg):
        m = numeric_arg(name, arg)
        if np.iscomplexobj(m) or m.ndim > 2 or m.size < 2 \
                or min(m.shape) != 1:
            err(name, "بردار شبکه بردار حقیقی دست‌کم "
                "دونقطه‌ای است")
        vec = m.ravel().astype(float)
        if not np.all(np.isfinite(vec)):
            err(name, "بردار شبکه متناهی است")
        return vec

    def make_gridded(name, vecs_query, V, method, extrap,
                     ndgrid=False):
        """vecs_query in query order; V in Values-axis order
        (axis_order; identity for the ndgrid cell/V-only
        forms).  Descending vectors flip V, as core."""
        ndim = len(vecs_query)
        order = axis_order(ndim, ndgrid)
        if method not in GRID_METHODS_1D:
            err(name, "روش یکی از 'linear'، 'nearest'، "
                "'cubic'، 'spline'، 'makima'، 'pchip'، "
                "'next' یا 'previous' است")
        if method in ("pchip", "next", "previous") \
                and ndim != 1:
            err(name, f"روش '{method}' فقط یک‌بعدی است")
        if extrap not in GRID_EXTRAP:
            err(name, "برون‌یابی یکی از 'linear'، 'nearest'، "
                "'clip' یا 'none' است")
        V = np.array(V)
        if V.size == 0:
            err(name, "V آرایهٔ ناتهی مقدارهاست")
        if ndim == 1:
            if min(V.shape) != 1 or V.size != len(vecs_query[0]):
                err(name, "v برداری هم‌طول x است")
            work = V.ravel()
        else:
            # want[axis] = length of the query dim on that axis
            want = [None] * ndim
            for q in range(ndim):
                want[order[q]] = len(vecs_query[q])
            if tuple(V.shape) != tuple(want):
                err(name, "اندازهٔ V با بردارهای شبکه "
                    f"نمی‌خواند (V {tuple(V.shape)} است)")
            work = V
        vecs_axis = [None] * ndim
        for q in range(ndim):
            ax = order[q]
            vec = vecs_query[q]
            if np.all(np.diff(vec) < 0):
                vec = vec[::-1].copy()
                work = np.flip(work, axis=ax)
            elif not np.all(np.diff(vec) > 0):
                err(name, "بردار شبکه یکنواخت و بی‌تکرار است")
            vecs_axis[ax] = vec
        if ndim == 1:
            # keep the caller's row/column shape for Values
            stored = work.reshape(V.shape)
        else:
            stored = np.array(work)
        return InterpolantObject(
            "gridded", method, extrap,
            x=vecs_axis[order[0]],
            y=vecs_axis[order[1]] if ndim > 1
            else vecs_axis[0],
            grid_values=stored, grid_vecs=vecs_axis,
            axis_order=order)

    def gridded(it, a):
        name = "griddedInterpolant"
        if not a:
            err(name, "دست‌کم یک ورودی می‌خواهد: "
                "F = griddedInterpolant(x, v) یا "
                "griddedInterpolant(V) یا "
                "griddedInterpolant({x, y, z}, V)")
        rest, texts = strip_texts(name, a)
        method = texts[0] if texts else "linear"
        extrap = texts[1] if len(texts) > 1 else "linear"
        if len(rest) == 1:
            # V-only on the default grid 1:size(V, i)
            V = numeric_arg(name, rest[0])
            if V.size == 0:
                err(name, "V آرایهٔ ناتهی مقدارهاست")
            if V.ndim == 2 and min(V.shape) == 1:
                if V.size < 2:
                    err(name, "V دست‌کم دو مقدار می‌خواهد")
                vec = np.arange(1, V.size + 1, dtype=float)
                return make_gridded(name, [vec], V, method,
                                    extrap)
            if min(V.shape) < 2:
                err(name, "هر بُعد V دست‌کم دو نقطه می‌خواهد")
            # ndgrid default grid: dimension i runs
            # 1:size(V, i), V(i, j, ...) at (i, j, ...)
            ndim = V.ndim
            vecs_query = [np.arange(1, V.shape[q] + 1,
                                    dtype=float)
                          for q in range(ndim)]
            return make_gridded(name, vecs_query, V, method,
                                extrap, ndgrid=True)
        if len(rest) == 2 and isinstance(rest[0], CellArray):
            vec_args = rest[0].flat_column_major()
            if not vec_args:
                err(name, "سلول بردارهای شبکه تهی نیست")
            vecs_query = [grid_vector(name, v)
                          for v in vec_args]
            V = numeric_arg(name, rest[1])
            return make_gridded(name, vecs_query, V, method,
                                extrap, ndgrid=True)
        if len(rest) == 2:
            # 1-D: griddedInterpolant(x, v)
            x = grid_vector(name, rest[0])
            v = numeric_arg(name, rest[1])
            if v.ndim > 2 or min(v.shape) != 1:
                err(name, "در صورت یک‌بعدی v بردار است")
            return make_gridded(name, [x], v, method, extrap)
        if len(rest) == 3:
            return ORIG[name](it, list(a))
        if len(rest) >= 4:
            # separate grid vectors / full grids, ndim >= 3
            ndim = len(rest) - 1
            order = axis_order(ndim)
            V = numeric_arg(name, rest[-1])
            if V.ndim != ndim:
                err(name, f"V آرایهٔ {ndim}-بعدی مقدارهاست")
            vecs_query = []
            for q in range(ndim):
                ax = order[q]
                m = numeric_arg(name, rest[q])
                if np.iscomplexobj(m):
                    err(name, "مختصات شبکه حقیقی‌اند")
                if m.size and m.ndim <= 2 \
                        and min(m.shape) == 1:
                    vecs_query.append(grid_vector(name, rest[q]))
                elif m.shape == V.shape:
                    sl = [0] * ndim
                    sl[ax] = slice(None)
                    vec = m[tuple(sl)].ravel().astype(float)
                    shape = [1] * ndim
                    shape[ax] = len(vec)
                    if not np.all(m == vec.reshape(shape)):
                        err(name, "مختصات کامل باید شبکهٔ "
                            "plaid باشند")
                    vecs_query.append(vec)
                else:
                    err(name, "هر مختصات بردار شبکه یا آرایهٔ "
                        "هم‌اندازهٔ V است")
            return make_gridded(name, vecs_query, V, method,
                                extrap)
        err(name, "صورت‌ها (x, v)، (V)، ({x, y, z, ...}, V)، "
            "(x, y, V) و (x, y, z, ..., V) اند")

    # ---- scattered construction helpers ----

    def scattered_data3(name, cols, v):
        mats = [numeric_arg(name, c) for c in cols]
        vm = numeric_arg(name, v)
        for mat in mats + [vm]:
            if mat.ndim > 2 or mat.size == 0 \
                    or min(mat.shape) != 1:
                err(name, "x و y و z و v بردار ناتهی اند")
        if len({m.size for m in mats + [vm]}) != 1:
            err(name, "x و y و z و v هم‌طول می‌خواهند")
        if any(np.iscomplexobj(m) for m in mats):
            err(name, "x و y و z باید حقیقی باشند")
        pts = np.column_stack(
            [m.ravel().astype(float) for m in mats])
        vals = vm.ravel()
        keep = np.all(np.isfinite(pts), axis=1)
        pts, vals = pts[keep], vals[keep]
        if len(pts) == 0:
            err(name, "نقطهٔ متناهی نیست")
        uniq, inverse = np.unique(pts, axis=0,
                                  return_inverse=True)
        if len(uniq) < len(pts):
            summed = np.zeros(len(uniq),
                              dtype=np.result_type(vals, float))
            np.add.at(summed, inverse, vals)
            vals = summed / np.bincount(inverse)
            pts = uniq
        return pts, vals

    def scattered(it, a):
        name = "scatteredInterpolant"
        if not a:
            err(name, "دست‌کم دو ورودی می‌خواهد: "
                "F = scatteredInterpolant(x, y, z, v) یا "
                "scatteredInterpolant(P, v)")
        rest, texts = strip_texts(name, a)
        if len(rest) == 3:
            return ORIG[name](it, list(a))
        if len(rest) == 2:
            pm = numeric_arg(name, rest[0])
            if pm.ndim <= 2 and pm.shape[1] == 2 \
                    and pm.size:
                return ORIG[name](it, list(a))
            if pm.ndim > 2 or pm.shape[1] != 3 or pm.size == 0:
                err(name, "points ماتریس N×2 یا N×3 است")
            pts, vals = scattered_data3(
                name, [pm[:, [0]], pm[:, [1]], pm[:, [2]]],
                rest[1])
        elif len(rest) == 4:
            pts, vals = scattered_data3(name, rest[:3],
                                        rest[3])
        else:
            err(name, "صورت‌ها (x, y, v)، (x, y, z, v) و "
                "(points, v) اند")
        method = texts[0] if texts else "linear"
        if method not in SCAT_METHODS:
            err(name, "روش یکی از 'linear'، 'nearest' یا "
                "'natural' است")
        extrap = texts[1] if len(texts) > 1 else (
            "nearest" if method == "nearest" else "linear")
        if extrap not in SCAT_EXTRAP:
            err(name, "برون‌یابی یکی از 'linear'، 'nearest' "
                "یا 'none' است")
        return InterpolantObject("scattered", method, extrap,
                                 points=pts, values=vals)

    # ---- ND gridded evaluation ----

    def slopes_for(method, coords, values, axis):
        if method == "cubic":
            return _mr._quad_deriv(coords, values, axis)
        if method == "spline":
            return _mr._spline_deriv(coords, values, axis)
        if method == "makima":
            if np.iscomplexobj(values):
                return slopes_for(method, coords,
                                  values.real, axis) \
                    + 1j * slopes_for(method, coords,
                                      values.imag, axis)
            return _mr._makima_slopes(coords, values, axis)
        # pchip (1-D only, enforced at construction/setter)
        if np.iscomplexobj(values):
            return slopes_for(method, coords, values.real,
                              axis) \
                + 1j * slopes_for(method, coords,
                                  values.imag, axis)
        from scipy.interpolate import PchipInterpolator
        return PchipInterpolator(
            coords, values, axis=axis).derivative()(coords)

    def eval_grid_nd(vecs, V, queries, method, extrap):
        """vecs/queries in Values-axis order, queries flat.
        extrap: 'linear' extend the method, 'nearest'/'clip'
        clamp then evaluate (core _eval_grid rule), 'none'
        NaN outside."""
        from itertools import product as iproduct
        n = len(vecs)
        queries = [np.array(q, dtype=float) for q in queries]
        inside = np.ones(queries[0].shape, dtype=bool)
        finite = np.ones(queries[0].shape, dtype=bool)
        for d, c in enumerate(vecs):
            inside &= (queries[d] >= c[0]) \
                & (queries[d] <= c[-1])
            finite &= np.isfinite(queries[d])
        if extrap in ("nearest", "clip"):
            queries = [np.clip(queries[d], vecs[d][0],
                               vecs[d][-1]) for d in range(n)]
            inside = np.ones(queries[0].shape, dtype=bool)
        dtype = np.result_type(V, float)
        out = np.full(queries[0].shape, np.nan, dtype=dtype)
        if method == "nearest":
            node = []
            for d, c in enumerate(vecs):
                i = np.clip(np.searchsorted(c, queries[d]), 1,
                            len(c) - 1)
                pick = np.where(
                    queries[d] - c[i - 1] < c[i] - queries[d],
                    i - 1, i)  # ties take the larger sample
                pick = np.where(queries[d] <= c[0], 0, pick)
                pick = np.where(queries[d] >= c[-1],
                                len(c) - 1, pick)
                node.append(pick)
            vals = V[tuple(node)]
        elif method in ("next", "previous"):
            c = vecs[0]
            if method == "next":
                idx = np.clip(
                    np.searchsorted(c, queries[0], side="left"),
                    0, len(c) - 1)
            else:
                idx = np.clip(
                    np.searchsorted(c, queries[0],
                                    side="right") - 1,
                    0, len(c) - 1)
            vals = V[idx]
        elif method == "linear":
            idx, t = [], []
            for d, c in enumerate(vecs):
                i = np.clip(np.searchsorted(c, queries[d]) - 1,
                            0, len(c) - 2)
                idx.append(i)
                t.append((queries[d] - c[i])
                         / (c[i + 1] - c[i]))
            vals = np.zeros(queries[0].shape, dtype=dtype)
            for corner in iproduct([0, 1], repeat=n):
                node = tuple(idx[d] + corner[d]
                             for d in range(n))
                w = np.ones(queries[0].shape)
                for d in range(n):
                    w = w * (t[d] if corner[d] else 1 - t[d])
                vals = vals + w * V[node]
        else:  # tensor Hermite patch
            derivs = {tuple([0] * n): V}
            for r in range(1, n + 1):
                for subset in iproduct([0, 1], repeat=n):
                    if sum(subset) != r:
                        continue
                    ax = max(j for j in range(n) if subset[j])
                    prev = tuple(0 if i == ax else subset[i]
                                 for i in range(n))
                    derivs[subset] = slopes_for(
                        method, vecs[ax], derivs[prev], ax)
            idx, t, h = [], [], []
            for d, c in enumerate(vecs):
                i = np.clip(np.searchsorted(c, queries[d]) - 1,
                            0, len(c) - 2)
                idx.append(i)
                h.append(c[i + 1] - c[i])
                t.append((queries[d] - c[i]) / h[d])

            def basis(tt):
                return (2 * tt ** 3 - 3 * tt ** 2 + 1,
                        tt ** 3 - 2 * tt ** 2 + tt,
                        -2 * tt ** 3 + 3 * tt ** 2,
                        tt ** 3 - tt ** 2)

            vals = np.zeros(queries[0].shape, dtype=dtype)
            for corner in iproduct([0, 1], repeat=n):
                node = tuple(idx[d] + corner[d]
                             for d in range(n))
                for subset in iproduct([0, 1], repeat=n):
                    coef = derivs[subset][node].astype(dtype)
                    for d in range(n):
                        b = basis(t[d])
                        if subset[d]:
                            coef = coef * h[d] * b[
                                1 if corner[d] == 0 else 3]
                        else:
                            coef = coef * b[
                                0 if corner[d] == 0 else 2]
                    vals = vals + coef
        # an exact grid-point query returns the sample even
        # beside a NaN neighbour (core _eval_grid rule)
        knot = finite.copy()
        knode = []
        for d, c in enumerate(vecs):
            i = np.clip(np.searchsorted(c, queries[d]), 0,
                        len(c) - 1)
            knot &= c[i] == queries[d]
            knode.append(i)
        if np.any(knot):
            vals = np.array(vals, dtype=dtype)
            vals[knot] = V[tuple(knode)][knot] \
                if vals.shape == knot.shape else vals[knot]
        if extrap == "none":
            out[inside & finite] = vals[inside & finite]
        else:
            out[finite] = vals[finite]
        return out

    def query_arrays(name, args):
        qs = []
        for arg in args:
            m = numeric_arg(name, arg)
            if np.iscomplexobj(m):
                err(name, "پرسش‌ها باید حقیقی باشند")
            qs.append(m.astype(float))
        try:
            return list(np.broadcast_arrays(*qs))
        except ValueError:
            err(name, "پرسش‌ها هم‌اندازه یا پخش‌پذیر می‌خواهند")

    def call_gridded_nd(obj, args):
        name = "griddedInterpolant"
        vecs = obj.grid_vecs
        ndim = len(vecs)
        order = obj.axis_order
        V = obj.grid_values
        if ndim == 1:
            V = V.ravel()
        if len(args) == 1 and isinstance(args[0], CellArray):
            qargs = args[0].flat_column_major()
            if len(qargs) != ndim:
                err(name, f"پرسش سلولی {ndim} بردار می‌خواهد")
            qvecs_query = []
            for arg in qargs:
                m = numeric_arg(name, arg)
                if np.iscomplexobj(m) or m.ndim > 2 \
                        or min(m.shape) != 1 or m.size == 0:
                    err(name, "بردار پرسش بردار حقیقی ناتهی است")
                qvecs_query.append(m.ravel().astype(float))
            qvecs_axis = [None] * ndim
            for q in range(ndim):
                qvecs_axis[order[q]] = qvecs_query[q]
            grids = np.meshgrid(*qvecs_axis, indexing="ij")
            out = eval_grid_nd(
                vecs, V, [g.ravel() for g in grids],
                obj.method, obj.extrapolation)
            shape = tuple(len(v) for v in qvecs_axis)
            return out.reshape(shape + (1,) * (2 - len(shape))
                               if len(shape) == 1 else shape)
        if len(args) == 1 and ndim == 1:
            qs = query_arrays(name, args)
            out = eval_grid_nd(vecs, V, [qs[0].ravel()],
                               obj.method, obj.extrapolation)
            return out.reshape(qs[0].shape)
        if len(args) == 1 and ndim >= 3:
            pm = numeric_arg(name, args[0])
            if np.iscomplexobj(pm) or pm.ndim > 2 \
                    or pm.shape[1] != ndim or pm.size == 0:
                err(name, f"فراخوانی F(P) با P ماتریس "
                    f"N×{ndim} است")
            queries = [None] * ndim
            for q in range(ndim):
                queries[order[q]] = pm[:, q].astype(float)
            out = eval_grid_nd(vecs, V, queries, obj.method,
                               obj.extrapolation)
            return out.reshape(-1, 1)
        if len(args) == ndim:
            qs = query_arrays(name, args)
            queries = [None] * ndim
            for q in range(ndim):
                queries[order[q]] = qs[q].ravel()
            out = eval_grid_nd(vecs, V, queries, obj.method,
                               obj.extrapolation)
            return out.reshape(qs[0].shape)
        err(name, "فراخوانی F(xq, yq, zq, ...) یا "
            "F({xq, yq, zq, ...}) یا F(P) است")

    # ---- 3-D scattered evaluation ----

    def point_triangle_dist(q, a, b, c):
        """Distance from q to triangle abc (closest point)."""
        ab, ac, aq = b - a, c - a, q - a
        d1, d2 = ab @ aq, ac @ aq
        if d1 <= 0 and d2 <= 0:
            return np.linalg.norm(aq)
        bq = q - b
        d3, d4 = ab @ bq, ac @ bq
        if d3 >= 0 and d4 <= d3:
            return np.linalg.norm(bq)
        vc = d1 * d4 - d3 * d2
        if vc <= 0 and d1 >= 0 and d3 <= 0:
            t = d1 / (d1 - d3)
            return np.linalg.norm(q - (a + t * ab))
        cq = q - c
        d5, d6 = ab @ cq, ac @ cq
        if d6 >= 0 and d5 <= d6:
            return np.linalg.norm(cq)
        vb = d5 * d2 - d1 * d6
        if vb <= 0 and d2 >= 0 and d6 <= 0:
            t = d2 / (d2 - d6)
            return np.linalg.norm(q - (a + t * ac))
        va = d3 * d6 - d5 * d4
        if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
            t = (d4 - d3) / ((d4 - d3) + (d5 - d6))
            return np.linalg.norm(q - (b + t * (c - b)))
        denom = 1.0 / (va + vb + vc)
        closest = a + ab * (vb * denom) + ac * (vc * denom)
        return np.linalg.norm(q - closest)

    def eval_scattered3(pts, vals, query, method, extrap):
        from scipy.spatial import Delaunay, QhullError, cKDTree
        name = "scatteredInterpolant"
        query = np.asarray(query, dtype=float).reshape(-1, 3)
        dtype = np.result_type(vals, float)
        out = np.full(len(query), np.nan, dtype=dtype)
        finite = np.all(np.isfinite(query), axis=1)
        if not np.any(finite):
            return out
        qf = query[finite]
        if method == "nearest":
            _dist, idx = cKDTree(pts).query(qf)
            out[finite] = vals[idx]
            return out
        if np.iscomplexobj(vals):
            return eval_scattered3(
                pts, vals.real, query, method, extrap) \
                + 1j * eval_scattered3(
                    pts, vals.imag, query, method, extrap)
        try:
            tri = Delaunay(pts)
        except QhullError:
            err(name, "نقطه‌ها هم‌صفحه‌اند و مثلث‌بندی "
                "نمی‌شوند؛ روش 'nearest' را به کار ببر")
        if method == "linear":
            from scipy.interpolate import LinearNDInterpolator
            vals_q = LinearNDInterpolator(tri, vals)(qf)
        elif method == "natural":
            fn = _mr.BUILTINS.get("griddatan")
            if fn is None:
                err(name, "روش 'natural' در دسترس نیست")
            # griddatan reads no interpreter env; a fresh
            # one satisfies its (it, args) builtin shape
            vals_q = fn(_mr.Interpreter(),
                        [pts, vals.reshape(-1, 1), qf,
                         "natural"]).ravel()
        else:
            err(name, f"روش {method!r} ناشناخته است")
        outside = tri.find_simplex(qf) < 0
        if np.any(outside) and extrap == "nearest":
            _dist, idx = cKDTree(pts).query(qf[outside])
            vals_q[outside] = vals[idx]
        elif np.any(outside) and extrap == "linear":
            # extend the affine plane of the nearest
            # boundary tetrahedron (core 2-D rule, in 3-D)
            simplices = tri.simplices
            corners = pts[simplices]      # (ntet, 4, 3)
            faces = ((0, 1, 2), (0, 1, 3), (0, 2, 3),
                     (1, 2, 3))
            for qi in np.where(outside)[0]:
                q = qf[qi]
                best, best_d = None, np.inf
                for ti in range(len(simplices)):
                    tet = corners[ti]
                    d = min(point_triangle_dist(
                        q, tet[f[0]], tet[f[1]], tet[f[2]])
                        for f in faces)
                    if d < best_d:
                        best, best_d = ti, d
                tet = corners[best]
                mat = np.column_stack(
                    [tet[1] - tet[0], tet[2] - tet[0],
                     tet[3] - tet[0]])
                try:
                    bary = np.linalg.solve(mat, q - tet[0])
                except np.linalg.LinAlgError:
                    continue
                tet_vals = vals[simplices[best]]
                vals_q[qi] = tet_vals[0] + float(
                    bary @ (tet_vals[1:] - tet_vals[0]))
        out[finite] = vals_q
        return out

    def call_scattered3(obj, args):
        name = "scatteredInterpolant"
        if len(args) == 1:
            pm = numeric_arg(name, args[0])
            if np.iscomplexobj(pm) or pm.ndim > 2 \
                    or pm.shape[1] != 3 or pm.size == 0:
                err(name, "فراخوانی F(xq, yq, zq) یا F(P) با "
                    "P ماتریس N×3 است")
            out = eval_scattered3(
                obj.points, obj.values, pm.astype(float),
                obj.method, obj.extrapolation)
            return out.reshape(-1, 1)
        if len(args) == 3:
            qs = query_arrays(name, args)
            query = np.column_stack(
                [q.ravel() for q in qs])
            out = eval_scattered3(
                obj.points, obj.values, query,
                obj.method, obj.extrapolation)
            return out.reshape(qs[0].shape)
        err(name, "فراخوانی F(xq, yq, zq) یا F(P) است")

    # ---- dispatch wrap (ext_compat293 precedent) ----
    orig_call = _mr._call_interpolant

    def call_interpolant(obj, args, requested=1):
        if isinstance(obj, InterpolantObject) \
                and not isinstance(obj, _mr.ChebfunObject):
            if obj.kind == "gridded" \
                    and obj.grid_vecs is not None \
                    and len(obj.grid_vecs) != 2:
                if requested > 1:
                    err("griddedInterpolant",
                        "فقط یک خروجی دارد")
                return call_gridded_nd(obj, args)
            if obj.kind == "scattered" \
                    and obj.points is not None \
                    and obj.points.shape[1] == 3:
                if requested > 1:
                    err("scatteredInterpolant",
                        "فقط یک خروجی دارد")
                return call_scattered3(obj, args)
        return orig_call(obj, args, requested)

    _mr._call_interpolant = call_interpolant

    def entry(name, fn, help_text):
        return (fn, help_text, ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "درون‌یابی و برازش"))

    return {
        "griddedInterpolant": entry(
            "griddedInterpolant", gridded,
            "F = griddedInterpolant(x, v) یا "
            "griddedInterpolant(V) یا "
            "griddedInterpolant({x, y, z}, V, 'spline', "
            "'none') یا griddedInterpolant(x, y, V)\n"
            "درون‌یاب صدازدنی روی شبکهٔ یک‌بعدی تا N-بعدی؛ "
            "روش 'linear' (پیش‌فرض)، 'nearest'، 'cubic'، "
            "'spline'، 'makima' و در یک‌بعدی 'pchip'، "
            "'next'، 'previous'؛ برون‌یابی 'linear' "
            "(پیش‌فرض)، 'nearest'، 'clip' یا 'none'. "
            "GridVectors و Values و Method و "
            "ExtrapolationMethod ویژگی‌های آن‌اند.\n"
            "مثال: F = griddedInterpolant([0 1 2], [0 1 4]); "
            "vq = F(0.5)"),
        "scatteredInterpolant": entry(
            "scatteredInterpolant", scattered,
            "F = scatteredInterpolant(x, y, v) یا "
            "scatteredInterpolant(x, y, z, v) یا "
            "scatteredInterpolant(P, v, 'natural', 'none')\n"
            "درون‌یاب صدازدنی دادهٔ پراکندهٔ دوبعدی و "
            "سه‌بعدی: F(xq, yq) یا F(xq, yq, zq) یا F(P) "
            "ارزیابی می‌کند؛ روش 'linear' (پیش‌فرض)، "
            "'nearest' یا 'natural' و برون‌یابی 'linear' "
            "(پیش‌فرض)، 'nearest' یا 'none' است. "
            "ویژگی‌های Points و Values و Method و "
            "ExtrapolationMethod خواندنی و نوشتنی‌اند.\n"
            "مثال: F = scatteredInterpolant([0;1;0;0], "
            "[0;0;1;0], [0;0;0;1], [1;2;3;4]); "
            "vq = F(0.1, 0.1, 0.1)"),
    }
