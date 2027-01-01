# -*- coding: utf-8 -*-
# Gholam: این فایل خانوادهٔ نمودارهای اکتشافی آمار را می‌بندد که
# پس از نمودارهای تشخیصی توزیع (گام ۱۴۷۶) سطح بی‌پوشش بعدی بود:
# hist3 و gscatter و scatterhist و andrewsplot و glyphplot و
# gplotmatrix و normspec هر هفت تعریف‌نشده بودند. قرارداد خروجی
# مثل qqplot و boxplot و probplot همین درخت داده‌ای است، نه
# دستگیرهٔ گرافیکی: داده‌ای که نمودار می‌کشد برمی‌گردد تا
# اسکریپت رویش حساب کند. معناشناسی از مستند MathWorks است و
# هیچ کد MATLAB کپی نشده.
"""Step 1477 (Lane 2, vertical toolbox depth): exploratory
statistical plots -- hist3, gscatter, scatterhist, andrewsplot,
glyphplot, gplotmatrix and normspec.

Probe witness before this module (mr.run_source, tree at step
1476): all seven names errored "undefined function".  The fixed
corpus was re-measured first on the same tree: 144/144.
Guard: tests/statistics/test_vertical1477.py.

Documented semantics (MathWorks reference pages; no MATLAB code
copied):
- hist3(X[,nbins|ctrs|'Nbins',v|'Ctrs',v|'Edges',v]): X is
  m-by-2, default 10-by-10 equally spaced bins, [N,c] counts
  and the two centre vectors in a cell.  Ctrs clamps rows
  outside the centre grid into the outer bins; Edges drops
  rows outside the edge grid (half-open bins, last bin closed).
  NaN rows are ignored; Inf is ignored unless an edge is Inf.
- gscatter(x,y,g[,clr,sym,siz[,doleg[,xnam,ynam]]][,'filled']):
  grouped scatter; g may be a cell of several grouping
  variables.  clr/sym/siz/doleg accept [] for defaults.
- scatterhist(x,y,Name,Value): scatter plus marginal
  histograms; NBins default from Scott's rule; Group,
  PlotGroup, Style, Kernel ('off'/'on'/'overlay'), Bandwidth,
  Location, Direction, Legend, Color, Marker, MarkerSize,
  LineStyle, LineWidth.  NaN handling is asymmetric: a row
  leaves the scatter if either coordinate is NaN, but each
  marginal drops only its own NaNs.
- andrewsplot(X,Name,Value): f_i(t) = x_i1/sqrt(2) +
  x_i2 sin(2 pi t) + x_i3 cos(2 pi t) + x_i4 sin(4 pi t) + ...
  over t in [0,1]; rows with NaN ignored; Group, Quantile
  (median and alpha/1-alpha curves per group), Standardize
  ('off'/'on'/'pca'/'pcastd').
- glyphplot(X,Name,Value): star glyphs by default, columns
  min-max standardised onto [0,1] ('column'; also 'matrix',
  'pca', 'off'); Glyph 'face' with Features in [0,17] (0 omits
  the variable); Grid/Page/Centers/Radius/ObsLabels/VarLabels.
  Observations with NaN in a plotted variable are not shown.
- gplotmatrix(X,Y,group[,clr,sym,siz[,doleg[,dispopt
  [,xnam[,ynam]]]]]): Y=[] is X against itself with diagonal
  'stairs' (default, >1 group) / 'hist' / 'grpbars' / 'none' /
  'variable'; diagonal histograms are pdf-normalised.
- normspec(specs[,mu,sigma[,region]]): p is the normal
  probability inside [lb ub] (or outside with 'outside');
  defaults mu=0, sigma=1; at least one limit finite.

Taraz output convention (the qqplot/boxplot/probplot precedent
in this tree, stated in every help text): no graphics handles
exist, so the plotted data is returned --
[N,c] for hist3 (the documented outputs),
[xg,yg,gidx,labels] for gscatter (points grouped contiguously),
[xs,ys,xhist,xedges,yhist,yedges] for scatterhist (marginal
counts, one row per group when grouped marginals are plotted;
density at bin centres when Kernel is 'on'),
[t,curves,gidx,labels] for andrewsplot,
[vals,angles,centers,kept] for glyphplot (vals are the
standardised spoke lengths, or the face feature values with
angles replaced by the feature ids),
[gidx,labels,diagcounts,diagedges] for gplotmatrix (diagonal
histogram cells, empty when Y is given or dispopt hides them),
and [p,xcurve,ycurve] for normspec.

Honest remainder (MATLAB is not on this machine): the Andrews
t grid (101 points on [0,1]), the glyph spoke angles (first
spoke up, then clockwise), constant-column standardisation in
glyphplot (0.5), the gplotmatrix diagonal bin count
(ceil(sqrt(n)) bins over the data range), the scatterhist
Scott bin count rounding, the kernel bandwidth default
(Silverman normal rule), marker-size defaults, and exact error
texts are stated assumptions, not verified facts.  Axes/figure/
panel parent forms are not added: there is no such object to
add to, and a fake one would be a silent wrong answer; a
'Parent' option raises a named error instead.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StringArray = H.get("StringArray")

    MARKERS = set("o+*.xsd^v><ph")
    COLORS = set("rgbcmykw")

    def err(fname, msg):
        raise EvalError(f"{fname}: {msg}")

    def numeric(v):
        if text_of(v) is not None:
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def is_empty(v):
        a = numeric(v)
        return a is not None and a.size == 0

    def vec(fname, v, what):
        a = numeric(v)
        if a is None or a.size == 0 or 1 not in a.shape:
            err(fname, f"{what} بردار عددی ناتهی باشد")
        return a.ravel(order="F")

    def matrix(fname, v, what):
        a = numeric(v)
        if a is None or a.size == 0:
            err(fname, f"{what} ماتریس عددی ناتهی باشد")
        return a

    def scalar(fname, v, what):
        a = numeric(v)
        if a is None or a.size != 1:
            err(fname, f"{what} اسکالر عددی باشد")
        return float(a.ravel()[0])

    def cell_items(v):
        # Gholam: سل‌آرایه به فهرست تخت ستونی (ترتیب MATLAB)
        if not isinstance(v, CellArray):
            return None
        rows = v.data
        if not rows:
            return []
        return [rows[i][j] for j in range(len(rows[0]))
                for i in range(len(rows))]

    def text_list(v):
        # Gholam: سل‌رشته یا آرایهٔ رشته‌ای به فهرست رشته
        items = cell_items(v)
        if items is not None:
            out = [text_of(c) for c in items]
            return out if all(t is not None for t in out) else None
        if StringArray is not None and isinstance(v, StringArray):
            return [str(t) for row in v.data for t in row] \
                if v.data else []
        t = text_of(v)
        return [t] if t is not None else None

    def fmt_num(v):
        # Gholam: برچسب عددی گروه مثل grp2idx همین درخت
        return str(int(v)) if float(v) == int(v) else repr(float(v))

    def group_of(fname, g, n):
        """(idx, labels): idx float per row, NaN when ungrouped."""
        if g is None or is_empty(g):
            return np.ones(n), ["1"]
        # Gholam: سلِ چند متغیر گروه‌بندی: ترکیب مقدارها گروه است
        items = cell_items(g)
        if items is not None and items and not all(
                text_of(c) is not None for c in items):
            parts = []
            for c in items:
                sub_idx, sub_labels = group_of(fname, c, n)
                parts.append((sub_idx, sub_labels))
            keys = []
            for i in range(n):
                if any(np.isnan(p[0][i]) for p in parts):
                    keys.append(None)
                else:
                    keys.append(tuple(p[1][int(p[0][i]) - 1]
                                      for p in parts))
            uniq = sorted({k for k in keys if k is not None})
            pos = {k: i + 1 for i, k in enumerate(uniq)}
            idx = np.array([pos[k] if k is not None else np.nan
                            for k in keys], dtype=float)
            return idx, [",".join(k) for k in uniq]
        a = numeric(g)
        if a is not None:
            if a.size != n:
                err(fname, "گروه هم‌طول داده باشد")
            vals = a.ravel(order="F")
            uniq = sorted({float(v) for v in vals
                           if not np.isnan(v)})
            pos = {v: i + 1 for i, v in enumerate(uniq)}
            idx = np.array([pos[float(v)] if not np.isnan(v)
                            else np.nan for v in vals], dtype=float)
            return idx, [fmt_num(v) for v in uniq]
        labels_in = text_list(g)
        if labels_in is not None:
            if len(labels_in) != n:
                err(fname, "گروه هم‌طول داده باشد")
            uniq = sorted(set(labels_in))
            pos = {v: i + 1 for i, v in enumerate(uniq)}
            return (np.array([pos[v] for v in labels_in],
                             dtype=float), uniq)
        err(fname, "گروه عددی یا رشته‌ای یا سلِ متغیرهای گروه باشد")

    def labels_cell(labels):
        return CellArray([[lab] for lab in labels])

    def name_values(fname, args, allowed):
        if len(args) % 2:
            err(fname, "گزینه‌ها جفت نام-مقدار باشند")
        out = {}
        for i in range(0, len(args), 2):
            name = text_of(args[i])
            if name is None or name.strip().lower() not in allowed:
                err(fname, f"گزینهٔ «{name}» شناخته نیست؛ یکی از "
                           + " و ".join(sorted(allowed)))
            out[name.strip().lower()] = args[i + 1]
        return out

    def opt_text(fname, opts, key, choices, default):
        if key not in opts:
            return default
        t = text_of(opts[key])
        if t is None or t.strip().lower() not in choices:
            err(fname, f"'{key}' یکی از "
                       + " و ".join(choices) + " باشد")
        return t.strip().lower()

    def check_clr_sym_siz(fname, clr, sym, siz):
        # Gholam: رنگ و نشان و اندازه اعتبارسنجی می‌شوند؛ چهرهٔ
        # گرافیکی نیست که رویش بنشینند، ولی مقدار غلط خطاست.
        if clr is not None and not is_empty(clr):
            t = text_of(clr)
            if t is not None:
                if not t or any(c not in COLORS for c in t):
                    err(fname, "clr حروف رنگ rgbcmykw باشد")
            else:
                a = numeric(clr)
                if a is None or a.shape[1] != 3 \
                        or np.any(a < 0) or np.any(a > 1):
                    err(fname, "clr ماتریس RGB با ستون‌های [0,1] باشد")
        if sym is not None and not is_empty(sym):
            t = text_of(sym)
            if t is None or not t or (
                    t.strip().lower() != "none" and any(
                        c not in MARKERS and c != "n" for c in t)):
                err(fname, "sym نشان‌های معتبر plot باشد")
        if siz is not None and not is_empty(siz):
            a = numeric(siz)
            if a is None or a.size == 0 or 1 not in a.shape \
                    or np.any(~np.isfinite(a)) or np.any(a <= 0):
                err(fname, "siz اندازه‌های مثبت باشد")

    def check_doleg(fname, doleg):
        if doleg is None or is_empty(doleg):
            return
        t = text_of(doleg)
        if t is None or t.strip().lower() not in ("on", "off"):
            err(fname, "doleg برابر 'on' یا 'off' باشد")

    def scott_nbins(vals):
        # Gholam: قاعدهٔ Scott مستند scatterhist
        vals = vals[np.isfinite(vals)]
        if vals.size < 2:
            return 1
        sd = float(vals.std(ddof=1))
        span = float(vals.max() - vals.min())
        if sd <= 0 or span <= 0:
            return 1
        width = 3.5 * sd * vals.size ** (-1.0 / 3.0)
        return max(1, int(math.ceil(span / width)))

    def hist_counts(vals, edges):
        counts, _ = np.histogram(vals[np.isfinite(vals)], bins=edges)
        return counts.astype(float)

    def kde_at(vals, points, bw):
        # Gholam: چگالی هستهٔ گاوسی؛ پهنای باند پیش‌فرض Silverman
        vals = vals[np.isfinite(vals)]
        if bw is None:
            sd = float(vals.std(ddof=1)) if vals.size > 1 else 0.0
            q1, q3 = np.percentile(vals, [25, 75]) \
                if vals.size else (0.0, 0.0)
            scale = min(sd, (q3 - q1) / 1.34) if q3 > q1 else sd
            if scale <= 0:
                scale = sd if sd > 0 else 1.0
            bw = 0.9 * scale * max(vals.size, 1) ** (-0.2)
        z = (points[:, None] - vals[None, :]) / bw
        return np.exp(-0.5 * z ** 2).sum(axis=1) / (
            vals.size * bw * math.sqrt(2 * math.pi))

    # ------------------------------------------------------ hist3
    def bin_index(vals, edges, clamp):
        # Gholam: خانهٔ نیم‌باز، خانهٔ آخر بسته؛ clamp یعنی بیرون
        # شبکه به خانهٔ لبه‌ای می‌چسبد (Ctrs) وگرنه حذف (Edges).
        idx = np.searchsorted(edges, vals, side="right") - 1
        last = len(edges) - 2
        if clamp:
            idx = np.clip(idx, 0, last)
        else:
            idx = np.where((idx < 0) | (idx > last), -1, idx)
            idx = np.where(vals == edges[-1], last, idx)
        return idx

    def hist3(it, a):
        if not 1 <= len(a) <= 7:
            err("hist3", "hist3(X[,nbins|ctrs|Name,Value])")
        X = matrix("hist3", a[0], "X")
        if X.shape[1] != 2:
            err("hist3", "X ماتریس m-by-2 باشد")
        rest = list(a[1:])
        mode, spec = "nbins", None
        if rest and text_of(rest[0]) is not None:
            opts = name_values("hist3", rest,
                               {"nbins", "ctrs", "edges",
                                "cdatamode", "edgecolor", "facealpha",
                                "facecolor", "linestyle", "linewidth"})
            for key in ("nbins", "ctrs", "edges"):
                if key in opts:
                    mode, spec = key, opts[key]
        elif rest:
            if len(rest) > 1:
                err("hist3", "فقط یک آرگومان nbins یا ctrs")
            if isinstance(rest[0], CellArray):
                mode, spec = "ctrs", rest[0]
            else:
                mode, spec = "nbins", rest[0]
        keep = ~np.isnan(X).any(axis=1)
        data = X[keep]
        if mode == "nbins":
            if spec is None:
                nb = [10, 10]
            else:
                v = vec("hist3", spec, "nbins")
                if v.size != 2 or np.any(v < 1) \
                        or np.any(v != np.round(v)):
                    err("hist3", "nbins بردار دوتایی صحیح مثبت باشد")
                nb = [int(v[0]), int(v[1])]
            edges, centers = [], []
            for d in range(2):
                col = data[:, d]
                col = col[np.isfinite(col)]
                lo = float(col.min()) if col.size else 0.0
                hi = float(col.max()) if col.size else 1.0
                if hi == lo:
                    lo, hi = lo - 0.5, hi + 0.5
                e = np.linspace(lo, hi, nb[d] + 1)
                edges.append(e)
                centers.append(0.5 * (e[:-1] + e[1:]))
            clamp = False
        else:
            items = cell_items(spec)
            if items is None or len(items) != 2:
                err("hist3", f"'{mode}' سل دوتایی بردارها باشد")
            vecs = [vec("hist3", items[d], f"{mode}{{{d + 1}}}")
                    for d in range(2)]
            for v in vecs:
                if np.any(np.diff(v) < 0) or np.any(np.isnan(v)):
                    err("hist3", "بردارهای ctrs/edges ناکاهشی باشند")
            if mode == "ctrs":
                centers = vecs
                edges = []
                for c in vecs:
                    if c.size == 1:
                        edges.append(np.array([-np.inf, np.inf]))
                    else:
                        mid = 0.5 * (c[:-1] + c[1:])
                        edges.append(np.concatenate(
                            ([-np.inf], mid, [np.inf])))
                clamp = True
            else:
                edges = vecs
                if any(e.size < 2 for e in edges):
                    err("hist3", "هر بردار edges دست‌کم دو لبه داشته باشد")
                centers = [0.5 * (e[:-1] + e[1:]) for e in edges]
                clamp = False
        N = np.zeros((len(centers[0]), len(centers[1])))
        if data.shape[0]:
            i1 = bin_index(data[:, 0], edges[0], clamp)
            i2 = bin_index(data[:, 1], edges[1], clamp)
            ok = (i1 >= 0) & (i2 >= 0)
            np.add.at(N, (i1[ok], i2[ok]), 1.0)
        c = CellArray([[centers[0].reshape(1, -1),
                        centers[1].reshape(1, -1)]])
        return multi_out(it, [N, c])

    # --------------------------------------------------- gscatter
    def gscatter(it, a):
        args = list(a)
        if args:
            tail = text_of(args[-1])
            if tail is not None and tail.strip().lower() == "filled":
                args = args[:-1]
        if not 3 <= len(args) <= 9:
            err("gscatter", "gscatter(x,y,g[,clr,sym,siz"
                            "[,doleg[,xnam,ynam]]])")
        x = vec("gscatter", args[0], "x")
        y = vec("gscatter", args[1], "y")
        if x.size != y.size:
            err("gscatter", "x و y هم‌طول باشند")
        gidx, labels = group_of("gscatter", args[2], x.size)
        rest = args[3:] + [None] * (6 - len(args[3:]))
        check_clr_sym_siz("gscatter", rest[0], rest[1], rest[2])
        check_doleg("gscatter", rest[3])
        for nm in rest[4:6]:
            if nm is not None and text_of(nm) is None \
                    and not is_empty(nm):
                err("gscatter", "xnam و ynam رشته باشند")
        keep = np.isfinite(x) & np.isfinite(y) & ~np.isnan(gidx)
        order = np.lexsort((np.arange(x.size), gidx))
        order = np.array([i for i in order if keep[i]], dtype=int)
        return multi_out(it, [
            x[order].reshape(-1, 1), y[order].reshape(-1, 1),
            gidx[order].reshape(-1, 1), labels_cell(labels)])

    # ------------------------------------------------ scatterhist
    def scatterhist(it, a):
        if len(a) < 2:
            err("scatterhist", "scatterhist(x,y[,Name,Value])")
        x = vec("scatterhist", a[0], "x")
        y = vec("scatterhist", a[1], "y")
        if x.size != y.size:
            err("scatterhist", "x و y هم‌طول باشند")
        opts = name_values("scatterhist", list(a[2:]), {
            "nbins", "location", "direction", "group", "plotgroup",
            "style", "kernel", "bandwidth", "legend", "parent",
            "color", "marker", "markersize", "linestyle",
            "linewidth"})
        if "parent" in opts:
            err("scatterhist", "'Parent' نیست؛ شیء panel/figure در "
                               "این درخت وجود ندارد")
        opt_text("scatterhist", opts, "location",
                 ("southwest", "southeast", "northeast",
                  "northwest"), "southwest")
        opt_text("scatterhist", opts, "direction", ("in", "out"),
                 "in")
        opt_text("scatterhist", opts, "style", ("stairs", "bar"),
                 "bar")
        kernel = opt_text("scatterhist", opts, "kernel",
                          ("off", "on", "overlay"), "off")
        for key in ("legend",):
            opt_text("scatterhist", opts, key, ("on", "off"), "off")
        if "color" in opts:
            check_clr_sym_siz("scatterhist", opts["color"],
                              None, None)
        if "marker" in opts:
            check_clr_sym_siz("scatterhist", None,
                              opts["marker"], None)
        if "markersize" in opts:
            ms = numeric(opts["markersize"])
            if ms is None or np.any(ms < 0):
                err("scatterhist", "'MarkerSize' نامنفی باشد")
        if "linewidth" in opts:
            lw = numeric(opts["linewidth"])
            if lw is None or np.any(lw <= 0):
                err("scatterhist", "'LineWidth' مثبت باشد")
        if "group" in opts:
            gidx, labels = group_of("scatterhist", opts["group"],
                                    x.size)
        else:
            gidx, labels = np.ones(x.size), ["1"]
        plotgroup = opt_text(
            "scatterhist", opts, "plotgroup", ("on", "off"),
            "on" if "group" in opts else "off")
        grouped = plotgroup == "on" and len(labels) > 0
        nb = [scott_nbins(x), scott_nbins(y)]
        if "nbins" in opts:
            v = vec("scatterhist", opts["nbins"], "NBins")
            if v.size == 1:
                v = np.array([v[0], v[0]])
            if v.size != 2 or np.any(v < 2) \
                    or np.any(v != np.round(v)):
                err("scatterhist", "'NBins' صحیح دست‌کم ۲ باشد")
            nb = [int(v[0]), int(v[1])]
        bw = None
        if "bandwidth" in opts:
            bw = matrix("scatterhist", opts["bandwidth"],
                        "Bandwidth")
            if bw.shape[0] != 2 or np.any(bw <= 0) \
                    or np.any(~np.isfinite(bw)):
                err("scatterhist", "'Bandwidth' ماتریس 2-by-K مثبت باشد")

        def marginal(vals, nbins, row):
            finite = vals[np.isfinite(vals)]
            lo = float(finite.min()) if finite.size else 0.0
            hi = float(finite.max()) if finite.size else 1.0
            if hi == lo:
                lo, hi = lo - 0.5, hi + 0.5
            edges = np.linspace(lo, hi, nbins + 1)
            centers = 0.5 * (edges[:-1] + edges[1:])
            if grouped:
                rows = []
                for k in range(1, len(labels) + 1):
                    sel = vals[gidx == k]
                    if kernel == "on":
                        b = None
                        if bw is not None:
                            b = float(bw[row, min(k - 1,
                                                  bw.shape[1] - 1)])
                        rows.append(kde_at(sel, centers, b)
                                    if np.isfinite(sel).any()
                                    else np.zeros_like(centers))
                    else:
                        rows.append(hist_counts(sel, edges))
                return np.array(rows), edges
            if kernel == "on":
                b = float(bw[row, 0]) if bw is not None else None
                return kde_at(vals, centers, b).reshape(1, -1), edges
            return hist_counts(vals, edges).reshape(1, -1), edges

        xhist, xedges = marginal(x, nb[0], 0)
        yhist, yedges = marginal(y, nb[1], 1)
        keep = np.isfinite(x) & np.isfinite(y)
        return multi_out(it, [
            x[keep].reshape(-1, 1), y[keep].reshape(-1, 1),
            xhist, xedges.reshape(1, -1),
            yhist, yedges.reshape(1, -1)])

    # ----------------------------------------------- andrewsplot
    def pca_scores(X):
        # Gholam: نمرهٔ مؤلفه‌های اصلی با SVD؛ علامت هر مؤلفه با
        # بزرگ‌ترین بار مثبت ثابت می‌شود تا خروجی قطعی باشد.
        Xc = X - X.mean(axis=0)
        if X.shape[0] < 2:
            return Xc
        _u, _s, vt = np.linalg.svd(Xc, full_matrices=False)
        scores = Xc @ vt.T
        for j in range(vt.shape[0]):
            k = int(np.argmax(np.abs(vt[j])))
            if vt[j, k] < 0:
                scores[:, j] = -scores[:, j]
        if scores.shape[1] < X.shape[1]:
            pad = np.zeros((X.shape[0],
                            X.shape[1] - scores.shape[1]))
            scores = np.hstack([scores, pad])
        return scores

    def andrews_curves(X, t):
        # Gholam: سری فوریهٔ مستند Andrews
        basis = [np.full_like(t, 1.0 / math.sqrt(2.0))]
        for j in range(2, X.shape[1] + 1):
            freq = 2 * math.pi * ((j) // 2)
            basis.append(np.sin(freq * t) if j % 2 == 0
                         else np.cos(freq * t))
        return X @ np.array(basis)

    def andrewsplot(it, a):
        if len(a) < 1:
            err("andrewsplot", "andrewsplot(X[,Name,Value])")
        X = matrix("andrewsplot", a[0], "X")
        opts = name_values("andrewsplot", list(a[1:]), {
            "group", "quantile", "standardize", "linewidth",
            "color", "linestyle", "marker", "markersize"})
        standardize = opt_text("andrewsplot", opts, "standardize",
                               ("off", "on", "pca", "pcastd"), "off")
        keep = ~np.isnan(X).any(axis=1)
        Xk = X[keep]
        if Xk.shape[0] == 0:
            err("andrewsplot", "سطری بدون NaN نماند")
        if "group" in opts:
            gidx_all, labels = group_of("andrewsplot",
                                        opts["group"], X.shape[0])
            gidx = gidx_all[keep]
        else:
            gidx, labels = np.ones(Xk.shape[0]), ["1"]
        if standardize == "on":
            sd = Xk.std(axis=0, ddof=1) if Xk.shape[0] > 1 \
                else np.ones(Xk.shape[1])
            sd = np.where(sd > 0, sd, 1.0)
            Xk = (Xk - Xk.mean(axis=0)) / sd
        elif standardize in ("pca", "pcastd"):
            Xk = pca_scores(Xk)
            if standardize == "pcastd":
                sd = Xk.std(axis=0, ddof=1) if Xk.shape[0] > 1 \
                    else np.ones(Xk.shape[1])
                Xk = Xk / np.where(sd > 0, sd, 1.0)
        t = np.linspace(0.0, 1.0, 101)
        curves = andrews_curves(Xk, t)
        if "quantile" in opts:
            alpha = scalar("andrewsplot", opts["quantile"],
                           "Quantile")
            if not 0 < alpha < 1:
                err("andrewsplot", "'Quantile' بین صفر و یک باشد")
            rows, g_rows = [], []
            for k in range(1, len(labels) + 1):
                sel = curves[gidx == k]
                if sel.shape[0] == 0:
                    continue
                rows.append(np.median(sel, axis=0))
                rows.append(np.quantile(sel, alpha, axis=0))
                rows.append(np.quantile(sel, 1 - alpha, axis=0))
                g_rows.extend([k, k, k])
            curves = np.array(rows)
            gidx = np.array(g_rows, dtype=float)
        return multi_out(it, [
            t.reshape(1, -1), curves,
            gidx.reshape(-1, 1), labels_cell(labels)])

    # ------------------------------------------------- glyphplot
    def glyphplot(it, a):
        if len(a) < 1:
            err("glyphplot", "glyphplot(X[,Name,Value])")
        X = matrix("glyphplot", a[0], "X")
        opts = name_values("glyphplot", list(a[1:]), {
            "glyph", "features", "grid", "page", "centers",
            "radius", "obslabels", "standardize", "varlabels",
            "color", "linewidth", "linestyle"})
        glyph = opt_text("glyphplot", opts, "glyph",
                         ("star", "face"), "star")
        standardize = opt_text("glyphplot", opts, "standardize",
                               ("column", "matrix", "pca", "off"),
                               "column")
        n, p = X.shape
        features = None
        if "features" in opts:
            fv = vec("glyphplot", opts["features"], "Features")
            if fv.size != p or np.any(fv < 0) or np.any(fv > 17) \
                    or np.any(fv != np.round(fv)):
                err("glyphplot", "'Features' صحیح در [0,17] "
                                 "هم‌طول ستون‌ها باشد")
            features = fv.astype(int)
        if glyph == "face" and features is None:
            if p > 17:
                err("glyphplot", "بیش از ۱۷ ستون برای face به "
                                 "'Features' نیاز دارد")
            features = np.arange(1, p + 1)
        if "grid" in opts and "centers" in opts:
            err("glyphplot", "'Grid' و 'Centers' با هم نمی‌آیند")
        if "radius" in opts:
            r = scalar("glyphplot", opts["radius"], "Radius")
            if r <= 0 or not math.isfinite(r):
                err("glyphplot", "'Radius' مثبت باشد")
        if "page" in opts:
            t = text_of(opts["page"])
            if t is not None and t.strip().lower() not in (
                    "all", "scroll"):
                err("glyphplot", "'Page' برابر 'all' یا 'scroll' "
                                 "یا بردار عددی باشد")
            if t is None:
                vec("glyphplot", opts["page"], "Page")
        if "obslabels" in opts:
            labs = text_list(opts["obslabels"])
            if labs is None or len(labs) != n:
                err("glyphplot", "'ObsLabels' هم‌طول مشاهده‌ها باشد")
        if "varlabels" in opts:
            labs = text_list(opts["varlabels"])
            if labs is None or len(labs) != p:
                err("glyphplot", "'VarLabels' هم‌طول متغیرها باشد")
        keep = ~np.isnan(X).any(axis=1)
        Xk = X[keep]
        if Xk.shape[0] == 0:
            err("glyphplot", "مشاهده‌ای بدون NaN نماند")
        if standardize == "off":
            vals = Xk.copy()
        elif standardize == "matrix":
            lo, hi = float(Xk.min()), float(Xk.max())
            vals = (Xk - lo) / (hi - lo) if hi > lo \
                else np.full_like(Xk, 0.5)
        else:
            base = pca_scores(Xk) if standardize == "pca" else Xk
            lo = base.min(axis=0)
            span = base.max(axis=0) - lo
            vals = np.where(span > 0, (base - lo)
                            / np.where(span > 0, span, 1.0), 0.5)
        if glyph == "face":
            # Gholam: ستون حذف‌شده (Features=0) NaN می‌گیرد
            vals = np.where(features[None, :] == 0, np.nan, vals)
            angles = features.astype(float).reshape(1, -1)
        else:
            angles = (math.pi / 2
                      - 2 * math.pi * np.arange(p) / max(p, 1)
                      ).reshape(1, -1)
        m = Xk.shape[0]
        if "centers" in opts:
            C = matrix("glyphplot", opts["centers"], "Centers")
            if C.shape != (n, 2):
                err("glyphplot", "'Centers' ماتریس n-by-2 باشد")
            centers = C[keep]
        else:
            if "grid" in opts:
                gv = vec("glyphplot", opts["grid"], "Grid")
                if gv.size != 2 or np.any(gv < 1) \
                        or np.any(gv != np.round(gv)):
                    err("glyphplot", "'Grid' برابر [rows cols] باشد")
                rows_g, cols_g = int(gv[0]), int(gv[1])
            else:
                cols_g = int(math.ceil(math.sqrt(m)))
                rows_g = int(math.ceil(m / cols_g))
            centers = np.array(
                [[i % cols_g, rows_g - 1 - i // cols_g]
                 for i in range(m)], dtype=float)
        kept = np.nonzero(keep)[0].astype(float) + 1
        return multi_out(it, [vals, angles, centers,
                              kept.reshape(-1, 1)])

    # ---------------------------------------------- gplotmatrix
    def gplotmatrix(it, a):
        if not 3 <= len(a) <= 10:
            err("gplotmatrix", "gplotmatrix(X,Y,group[,clr,sym,siz"
                               "[,doleg[,dispopt[,xnam[,ynam]]]]])")
        X = matrix("gplotmatrix", a[0], "X")
        n, p = X.shape
        Y = None
        if not is_empty(a[1]):
            Y = matrix("gplotmatrix", a[1], "Y")
            if Y.shape[0] != n:
                err("gplotmatrix", "X و Y هم‌سطر باشند")
        gidx, labels = group_of("gplotmatrix", a[2], n)
        # Gholam: rest یعنی clr و sym و siz و doleg و dispopt و
        # xnam و ynam به همین ترتیب مستند
        rest = list(a[3:]) + [None] * (7 - len(a[3:]))
        check_clr_sym_siz("gplotmatrix", rest[0], rest[1], rest[2])
        check_doleg("gplotmatrix", rest[3])
        dispopt = None
        if rest[4] is not None and not is_empty(rest[4]):
            t = text_of(rest[4])
            if t is None or t.strip().lower() not in (
                    "stairs", "hist", "grpbars", "none", "variable"):
                err("gplotmatrix", "dispopt یکی از stairs و hist و "
                                   "grpbars و none و variable باشد")
            dispopt = t.strip().lower()
        xnam = ynam = None
        if rest[5] is not None and not is_empty(rest[5]):
            xnam = text_list(rest[5])
            if xnam is None or len(xnam) != p:
                err("gplotmatrix", "xnam هم‌طول ستون‌های X باشد")
        if rest[6] is not None and not is_empty(rest[6]):
            ynam = text_list(rest[6])
            q = Y.shape[1] if Y is not None else p
            if ynam is None or len(ynam) != q:
                err("gplotmatrix", "ynam هم‌طول ستون‌های Y باشد")
        if dispopt is None:
            dispopt = "stairs" if len(labels) > 1 else "hist"
        if dispopt == "variable" and xnam is None:
            err("gplotmatrix", "dispopt='variable' به xnam نیاز دارد")
        diag_counts, diag_edges = [], []
        if Y is None and dispopt in ("stairs", "hist", "grpbars"):
            nbins = max(1, int(math.ceil(math.sqrt(n))))
            for j in range(p):
                col = X[:, j]
                finite = col[np.isfinite(col)]
                lo = float(finite.min()) if finite.size else 0.0
                hi = float(finite.max()) if finite.size else 1.0
                if hi == lo:
                    lo, hi = lo - 0.5, hi + 0.5
                edges = np.linspace(lo, hi, nbins + 1)
                width = edges[1] - edges[0]
                rows = []
                for k in range(1, len(labels) + 1):
                    sel = col[gidx == k]
                    counts = hist_counts(sel, edges)
                    total = counts.sum()
                    # Gholam: نرمال‌سازی pdf مستند قطر
                    rows.append(counts / (total * width)
                                if total > 0 else counts)
                diag_counts.append(np.array(rows))
                diag_edges.append(edges.reshape(1, -1))
            counts_cell = CellArray([[c] for c in diag_counts])
            edges_cell = CellArray([[e] for e in diag_edges])
        else:
            counts_cell = CellArray([])
            edges_cell = CellArray([])
        return multi_out(it, [gidx.reshape(-1, 1),
                              labels_cell(labels),
                              counts_cell, edges_cell])

    # -------------------------------------------------- normspec
    def normspec(it, a):
        if not 1 <= len(a) <= 4:
            err("normspec", "normspec(specs[,mu,sigma[,region]])")
        specs = vec("normspec", a[0], "specs")
        if specs.size != 2 or np.any(np.isnan(specs)):
            err("normspec", "specs بردار [lb ub] باشد")
        lb, ub = float(specs[0]), float(specs[1])
        if lb > ub:
            err("normspec", "lb از ub بزرگ‌تر نباشد")
        if not (math.isfinite(lb) or math.isfinite(ub)):
            err("normspec", "دست‌کم یک حد مشخصات متناهی باشد")
        mu = scalar("normspec", a[1], "mu") if len(a) >= 2 else 0.0
        sigma = scalar("normspec", a[2], "sigma") \
            if len(a) >= 3 else 1.0
        if not math.isfinite(mu):
            err("normspec", "mu متناهی باشد")
        if sigma <= 0 or not math.isfinite(sigma):
            err("normspec", "sigma مثبت باشد")
        region = "inside"
        if len(a) == 4:
            t = text_of(a[3])
            if t is None or t.strip().lower() not in (
                    "inside", "outside"):
                err("normspec", "region برابر 'inside' یا "
                                "'outside' باشد")
            region = t.strip().lower()
        # Gholam: احتمال دقیق از erf، نه انتگرال عددی منحنی
        def Phi(z):
            if z == -math.inf:
                return 0.0
            if z == math.inf:
                return 1.0
            return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

        p = Phi((ub - mu) / sigma) - Phi((lb - mu) / sigma)
        if region == "outside":
            p = 1.0 - p
        lo = mu - 4 * sigma
        hi = mu + 4 * sigma
        if math.isfinite(lb):
            lo = min(lo, lb)
        if math.isfinite(ub):
            hi = max(hi, ub)
        xcurve = np.linspace(lo, hi, 200)
        ycurve = np.exp(-0.5 * ((xcurve - mu) / sigma) ** 2) / (
            sigma * math.sqrt(2 * math.pi))
        return multi_out(it, [
            np.array([[p]]), xcurve.reshape(1, -1),
            ycurve.reshape(1, -1)])

    return {
        "hist3": (
            hist3,
            "[N, c] = hist3(X [, nbins | ctrs | 'Nbins',v | "
            "'Ctrs',v | 'Edges',v])\n"
            "هیستوگرام دوبعدی ماتریس m-by-2 ‏X (پیش‌فرض 10-by-10): "
            "N شمارش خانه‌ها و c سل دو بردار مرکز است؛ ctrs بیرون "
            "شبکه را به خانهٔ لبه‌ای می‌چسباند و edges بیرون شبکه "
            "را حذف می‌کند؛ سطر NaN نادیده گرفته می‌شود.\n"
            "مثال: [N, c] = hist3(randn(1000,2), [5 5])",
            (-1, 2), "Statistics"),
        "gscatter": (
            gscatter,
            "[xg, yg, gidx, labels] = gscatter(x, y, g [, clr, "
            "sym, siz [, doleg [, xnam, ynam]]] [, 'filled'])\n"
            "اسکتر گروهی: نقطه‌ها پیوسته برحسب گروه مرتب و gidx "
            "شمارهٔ گروه هر نقطه و labels برچسب گروه‌هاست؛ g "
            "می‌تواند سل چند متغیر گروه‌بندی باشد و [] یعنی "
            "پیش‌فرض؛ خروجی داده‌ای است، دستگیرهٔ گرافیکی نیست.\n"
            "مثال: [xg, yg, gidx] = gscatter([1 2 3], [4 5 6], [1 2 1])",
            (-1, 4), "Statistics"),
        "scatterhist": (
            scatterhist,
            "[xs, ys, xhist, xedges, yhist, yedges] = "
            "scatterhist(x, y [, Name,Value])\n"
            "اسکتر با هیستوگرام حاشیه‌ای: NBins پیش‌فرض با قاعدهٔ "
            "Scott و گزینه‌های Group و PlotGroup و Kernel و "
            "Bandwidth و Location و Direction؛ حاشیهٔ گروهی هر "
            "گروه یک سطر است و با Kernel='on' چگالی هسته در مرکز "
            "خانه‌ها برمی‌گردد؛ NaN هر حاشیه فقط از خودش حذف "
            "می‌شود ولی سطر اسکتر با NaN هر مختصات می‌رود.\n"
            "مثال: [xs, ys, xh, xe] = scatterhist([1 2 3 4], [1 4 9 16], 'NBins', 2)",
            (-1, 6), "Statistics"),
        "andrewsplot": (
            andrewsplot,
            "[t, curves, gidx, labels] = andrewsplot(X "
            "[, Name,Value])\n"
            "نمودار Andrews: منحنی هر مشاهده سری فوریهٔ "
            "x1/sqrt(2)+x2*sin(2*pi*t)+x3*cos(2*pi*t)+... روی "
            "t در [0,1] است؛ گزینه‌های Group و Quantile (میانه و "
            "چندک‌های alpha و 1-alpha هر گروه) و Standardize "
            "('off'/'on'/'pca'/'pcastd')؛ سطر NaN نادیده گرفته "
            "می‌شود.\n"
            "مثال: [t, curves] = andrewsplot([1 2 3; 4 5 6], 'Group', [1 2])",
            (-1, 4), "Statistics"),
        "glyphplot": (
            glyphplot,
            "[vals, angles, centers, kept] = glyphplot(X "
            "[, Name,Value])\n"
            "نمودار گلیف ستاره‌ای (پیش‌فرض) یا چهره‌ای "
            "(Glyph='face' با Features در [0,17]): vals مقدارهای "
            "استانداردشدهٔ هر مشاهده (ستون‌ها روی [0,1]، گزینهٔ "
            "Standardize) و angles زاویهٔ پره‌ها یا شمارهٔ ویژگی "
            "چهره و centers مرکز هر گلیف و kept شمارهٔ مشاهده‌های "
            "نمایش‌داده‌شده است؛ مشاهدهٔ NaN‌دار حذف می‌شود.\n"
            "مثال: [vals, angles] = glyphplot([1 10; 2 20; 3 30])",
            (-1, 4), "Statistics"),
        "gplotmatrix": (
            gplotmatrix,
            "[gidx, labels, diagcounts, diagedges] = "
            "gplotmatrix(X, Y, group [, clr, sym, siz [, doleg "
            "[, dispopt [, xnam [, ynam]]]]])\n"
            "ماتریس اسکتر گروهی ستون‌های X در برابر Y؛ با Y=[] "
            "قطر هیستوگرام گروهی pdfنرمال‌شده است (dispopt برابر "
            "'stairs'/'hist'/'grpbars'/'none'/'variable') و "
            "diagcounts و diagedges سل آن‌هاست؛ group می‌تواند سل "
            "چند متغیر باشد؛ خروجی داده‌ای است، دستگیره نیست.\n"
            "مثال: [gidx, labels, dc, de] = gplotmatrix([1 2; 3 4; 5 6], [], [1 1 2])",
            (-1, 4), "Statistics"),
        "normspec": (
            normspec,
            "[p, xcurve, ycurve] = normspec(specs [, mu, sigma "
            "[, region]])\n"
            "احتمال نرمال داخل حدود مشخصات [lb ub] (پیش‌فرض "
            "mu=0 و sigma=1؛ region='outside' بیرون بازه است و "
            "حد نامتناهی یعنی بی‌حد) با منحنی چگالی؛ p دقیق از "
            "تابع خطاست.\n"
            "مثال: p = normspec([-1 1])",
            (-1, 3), "Statistics"),
    }
