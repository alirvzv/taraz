# -*- coding: utf-8 -*-
# Gholam: این فایل دو شکاف نام‌بردهٔ پایان گام ۱۴۷۷ را می‌بندد:
# بازسنجی عمق fitdist برای خانواده‌های makedist-only (خطای
# کهنهٔ «شناخته نیست» با فهرست هشت‌نامی برای Triangular و F و
# Hypergeometric) و سطح بعدی آمار، یعنی کنترل کیفیت و خط‌های
# مرجع: capafit و capaplot و refline و refcurve و polytool و
# manovacluster هر شش تعریف‌نشده بودند.
"""Step 1478 (Lane 2, vertical toolbox depth): capability
indices and reference-line family -- capafit, capaplot,
refline, refcurve, polytool, manovacluster -- plus explicit
fitdist/makedist errors for the makedist-only and generic-only
families.

Probe witness before this module (mr.run_source, tree at step
1477): all six names errored "undefined function";
fitdist(x,'Triangular'), fitdist(x,'F') and
fitdist(x,'Hypergeometric') fell through to the stale core
error claiming the distribution is unknown and listing only
the original eight fitdist names, although Triangular is a
documented makedist family and F/Hypergeometric are documented
generic pdf/cdf/icdf/random families with no distribution
object in MATLAB's Supported Distributions table (the same
table step 1474 recorded for Hypergeometric).  makedist('F')
and makedist('Hypergeometric') likewise errored with a stale
name list.  The fixed corpus was re-measured first on the
same tree: 144/144.  Guard:
tests/statistics/test_vertical1478.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1478 sorts after _stats1472, so this
module's call_named wrapper is the outermost statistics
wrapper and can intercept fitdist/makedist before the stale
core errors.  mr.py untouched.

Documented semantics (MathWorks reference pages; no MATLAB
code copied):
- capafit(data,specs): capability indices for normal data
  against specification limits specs=[LSL USL] (either limit
  may be infinite).  stats has mu (sample mean), sigma
  (sample standard deviation), p (normal probability outside
  the specs), Cp=(USL-LSL)/(6 sigma), Cpu=(USL-mu)/(3 sigma),
  Cpl=(mu-LSL)/(3 sigma) and Cpk=min(Cpu,Cpl).  NaN data are
  ignored.
- capaplot(data,specs): histogram of the data with the fitted
  normal density and the spec limits.  Correction at step
  1522: the documented output is the scalar p, the fitted
  probability that a new observation falls within specs
  (p = capaplot(x,specs), optional distname third argument);
  the step-1478 [h,stats] reading was wrong.
- refline(slope,intercept) / refline([slope intercept]) /
  refline: reference line y=slope*x+intercept (default
  slope 1, intercept 0).
- refcurve(p): polynomial curve with coefficients p in
  descending powers, as in polyval.
- polytool(x,y,n,alpha,xname,yname): polynomial fit of degree
  n (default 1) with 100*(1-alpha)% confidence bounds for the
  mean response (alpha default 0.05).
- manovacluster(stats): cluster tree of the group means from
  a manova1 stats structure, merging by Mahalanobis distance
  between group means (stats.gmdist).
- fitdist for Triangular raises a named makedist-only error;
  fitdist/makedist for F and Hypergeometric raise named
  generic-only errors pointing at pdf/cdf/icdf/random with
  the documented parameter order.

Taraz output convention (the qqplot/boxplot/probplot
precedent in this tree, stated in every help text): no
graphics handles or interactive figure exist, so the plotted
data is returned -- capaplot gives [p,h,stats,centers,counts]
with p the documented scalar within-specs probability first
(step 1522) and h=[xcurve ycurve] the fitted normal density
curve after it,
refline gives the 2-by-2 line endpoints, refcurve gives
[xcurve ycurve], polytool gives [p,xgrid,ygrid,ylo,yhi] and
manovacluster gives [Z,labels] with Z the linkage matrix in
MATLAB linkage convention (leaves 1..g, the k-th merge
creates cluster g+k, third column the merge distance).

Honest remainder (MATLAB is not on this machine): the
refline/refcurve x-range (the default axes [0,1] here, since
there is no current axes to inherit limits from; refcurve
accepts an optional [lo hi] second argument as a stated
extension), the capaplot histogram bin count
(ceil(sqrt(n)) bins over the data/spec range) and density
grid (101 points), the polytool grid (101 points) and that
its bounds are mean-response confidence bounds, the
manovacluster merge rule (average linkage over gmdist), and
exact error texts are stated assumptions, not verified
facts.  lsline and gline need a current axes scatter to fit
or pick from and rsmdemo is an interactive demo; all three
stay undefined rather than returning invented data.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]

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

    def numeric(v):
        if text_of(v) is not None or isinstance(
                v, (StructArray, CellArray)):
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def scalar(v):
        a = numeric(v)
        if a is None or a.size != 1:
            return None
        return float(a.ravel()[0])

    def text(v):
        t = v if isinstance(v, str) else text_of(v)
        return str(t).strip() if t is not None else None

    def vec(name, v, what):
        a = numeric(v)
        if a is None or a.size == 0 or 1 not in a.shape:
            err(name, f"{what} بردار عددی ناتهی باشد")
        return a.ravel(order="F")

    def fields_dict(s):
        if isinstance(s, StructArray) and s.size == 1:
            return dict(s.data[0][0])
        return {}

    # -------------------------------------------------- capability
    def capability(name, args):
        if len(args) != 2:
            err(name, "دو آرگومان می‌گیرد: data و specs")
        data = vec(name, args[0], "data")
        data = data[~np.isnan(data)]
        if data.size < 2:
            err(name, "دست‌کم دو مشاهدهٔ غیر NaN لازم است")
        specs = vec(name, args[1], "specs")
        if specs.size != 2:
            err(name, "specs باید [LSL USL] باشد")
        lsl, usl = float(specs[0]), float(specs[1])
        if math.isnan(lsl) or math.isnan(usl) or not lsl < usl:
            err(name, "LSL باید از USL کوچک‌تر باشد")
        mu = float(np.mean(data))
        sigma = float(np.std(data, ddof=1))
        if sigma <= 0:
            err(name, "پراکندگی داده صفر است؛ شاخص قابلیت تعریف "
                "نمی‌شود")
        # Gholam: احتمال بیرون مشخصات دقیق از erf است، نه تقریب.
        def phi(z):
            return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
        p = phi((lsl - mu) / sigma) + 1.0 - phi((usl - mu) / sigma)
        cpu = (usl - mu) / (3.0 * sigma)
        cpl = (mu - lsl) / (3.0 * sigma)
        cp = (usl - lsl) / (6.0 * sigma)
        fields = {"mu": np.array([[mu]]),
                  "sigma": np.array([[sigma]]),
                  "p": np.array([[p]]),
                  "Cp": np.array([[cp]]),
                  "Cpk": np.array([[min(cpu, cpl)]]),
                  "Cpu": np.array([[cpu]]),
                  "Cpl": np.array([[cpl]])}
        stats = StructArray(list(fields), [[fields]])
        return data, lsl, usl, mu, sigma, stats

    def h_capafit(it, args, requested):
        return capability("capafit", args)[5]

    def h_capaplot(it, args, requested):
        # Gholam (step 1522): documented p = capaplot(x,specs)
        # is the scalar fitted probability within specs; the
        # optional distname third argument accepts 'normal'
        # here and names any other family instead of guessing.
        if len(args) == 3:
            dist = text(args[2])
            if dist is None or dist.lower() != "normal":
                err("capaplot", "فقط توزیع 'normal' پشتیبانی "
                    "می‌شود")
            args = list(args[:2])
        data, lsl, usl, mu, sigma, stats = capability(
            "capaplot", args)
        lo = min(float(np.min(data)),
                 lsl if math.isfinite(lsl) else math.inf)
        hi = max(float(np.max(data)),
                 usl if math.isfinite(usl) else -math.inf)
        if hi <= lo:
            hi = lo + 1.0
        nbins = max(1, int(math.ceil(math.sqrt(data.size))))
        counts, edges = np.histogram(data, bins=nbins,
                                     range=(lo, hi))
        centers = 0.5 * (edges[:-1] + edges[1:])
        xcurve = np.linspace(lo, hi, 101)
        ycurve = np.exp(-0.5 * ((xcurve - mu) / sigma) ** 2) \
            / (sigma * math.sqrt(2.0 * math.pi))
        h = np.column_stack([xcurve, ycurve])
        # Gholam (step 1522): stats.p is the outside-specs
        # probability (capafit convention); the documented
        # capaplot p is its complement, within specs.
        p_within = 1.0 - float(
            np.asarray(stats.data[0][0]["p"], dtype=float)
            .ravel()[0])
        return multi_out(it, [np.array([[p_within]]), h, stats,
                              centers.reshape(1, -1),
                              counts.astype(float)
                              .reshape(1, -1)])

    # -------------------------------------------------- ref lines
    def h_refline(it, args, requested):
        if not args:
            slope, intercept = 1.0, 0.0
        elif len(args) == 1:
            coeffs = vec("refline", args[0], "ضرایب")
            if coeffs.size != 2:
                err("refline", "ضرایب [slope intercept] باشد")
            slope, intercept = float(coeffs[0]), float(coeffs[1])
        elif len(args) == 2:
            slope = scalar(args[0])
            intercept = scalar(args[1])
            if slope is None or intercept is None:
                err("refline", "slope و intercept اسکالر باشند")
        else:
            err("refline", "refline(slope,intercept) یا "
                "refline([slope intercept])")
        if not (math.isfinite(slope)
                and math.isfinite(intercept)):
            err("refline", "slope و intercept متناهی باشند")
        # Gholam: محوری در کار نیست؛ بازهٔ پیش‌فرض محور [0,1]
        # فرض ثبت‌شده است و در راهنما صریح آمده.
        return np.array([[0.0, intercept],
                         [1.0, slope + intercept]])

    def h_refcurve(it, args, requested):
        if not 1 <= len(args) <= 2:
            err("refcurve", "refcurve(p) یا refcurve(p,[lo hi])")
        p = vec("refcurve", args[0], "ضرایب چندجمله‌ای")
        if not np.all(np.isfinite(p)):
            err("refcurve", "ضرایب متناهی باشند")
        lo, hi = 0.0, 1.0
        if len(args) == 2:
            rng = vec("refcurve", args[1], "بازه")
            if rng.size != 2 or not rng[0] < rng[1]:
                err("refcurve", "بازه [lo hi] با lo<hi باشد")
            lo, hi = float(rng[0]), float(rng[1])
        xcurve = np.linspace(lo, hi, 101)
        ycurve = np.polyval(p, xcurve)
        return np.column_stack([xcurve, ycurve])

    def h_polytool(it, args, requested):
        if not 2 <= len(args) <= 6:
            err("polytool", "polytool(x,y[,n[,alpha[,xname"
                "[,yname]]]])")
        x = vec("polytool", args[0], "x")
        y = vec("polytool", args[1], "y")
        if x.size != y.size:
            err("polytool", "x و y هم‌اندازه باشند")
        keep = ~(np.isnan(x) | np.isnan(y))
        x, y = x[keep], y[keep]
        ndeg = 1
        if len(args) >= 3 and numeric(args[2]) is not None \
                and numeric(args[2]).size:
            v = scalar(args[2])
            if v is None or v != int(v) or v < 0:
                err("polytool", "درجهٔ چندجمله‌ای صحیح نامنفی "
                    "باشد")
            ndeg = int(v)
        alpha = 0.05
        if len(args) >= 4 and numeric(args[3]) is not None \
                and numeric(args[3]).size:
            alpha = scalar(args[3])
            if alpha is None or not 0 < alpha < 1:
                err("polytool", "alpha در بازهٔ (0,1) باشد")
        for extra in args[4:]:
            if text(extra) is None:
                err("polytool", "xname و yname رشته باشند")
        if x.size <= ndeg + 1:
            err("polytool", "مشاهده‌ها از درجه+۱ بیشتر باشند تا "
                "بازهٔ اطمینان تعریف شود")
        # Gholam: برازش با Vandermonde نزولی همان قرارداد
        # polyfit است؛ بازه، اطمینان پاسخ میانگین است.
        V = np.vander(x, ndeg + 1)
        p, *_ = np.linalg.lstsq(V, y, rcond=None)
        resid = y - V @ p
        dof = x.size - ndeg - 1
        s2 = float(resid @ resid) / dof
        cov = s2 * np.linalg.inv(V.T @ V)
        from scipy import stats as _st
        tcrit = float(_st.t.ppf(1.0 - alpha / 2.0, dof))
        xgrid = np.linspace(float(np.min(x)), float(np.max(x)),
                            101)
        Vg = np.vander(xgrid, ndeg + 1)
        ygrid = Vg @ p
        half = tcrit * np.sqrt(np.maximum(
            np.einsum("ij,jk,ik->i", Vg, cov, Vg), 0.0))
        return multi_out(it, [p.reshape(1, -1),
                              xgrid.reshape(1, -1),
                              ygrid.reshape(1, -1),
                              (ygrid - half).reshape(1, -1),
                              (ygrid + half).reshape(1, -1)])

    def h_manovacluster(it, args, requested):
        if len(args) != 1:
            err("manovacluster", "یک آرگومان می‌گیرد: stats "
                "ساختهٔ manova1")
        fields = fields_dict(args[0])
        if "gmdist" not in fields:
            err("manovacluster", "stats باید فیلد gmdist داشته "
                "باشد؛ خروجی سوم manova1 را بده")
        dist = numeric(fields["gmdist"])
        if dist is None or dist.shape[0] != dist.shape[1] \
                or dist.shape[0] < 2:
            err("manovacluster", "gmdist ماتریس مربعی فاصلهٔ "
                "دست‌کم دو گروه باشد")
        g = dist.shape[0]
        labels = fields.get("gnames")
        if not isinstance(labels, CellArray) \
                or len(labels.data) != g:
            labels = CellArray([[str(i + 1)] for i in range(g)])
        # Gholam: ادغام میانگین‌پیوند روی فاصلهٔ ماهالانوبیس
        # میانگین گروه‌ها؛ قرارداد شماره‌گذاری linkage متلب.
        clusters = {i + 1: [i] for i in range(g)}
        rows = []
        next_id = g + 1
        while len(clusters) > 1:
            ids = sorted(clusters)
            best = None
            for a in range(len(ids)):
                for b in range(a + 1, len(ids)):
                    ia, ib = ids[a], ids[b]
                    d = float(np.mean([
                        dist[i, j] for i in clusters[ia]
                        for j in clusters[ib]]))
                    if best is None or d < best[0]:
                        best = (d, ia, ib)
            d, ia, ib = best
            rows.append([float(ia), float(ib), d])
            clusters[next_id] = clusters.pop(ia) \
                + clusters.pop(ib)
            next_id += 1
        Z = np.asarray(rows, dtype=float).reshape(-1, 3)
        return multi_out(it, [Z, labels])

    # --------------------------------------- fitdist/makedist depth
    # Gholam: Triangular فقط makedist است و F و Hypergeometric
    # فقط صورت عمومی دارند؛ خطای کهنهٔ «شناخته نیست» با فهرست
    # هشت‌نامی دروغ بود و این‌جا صریح و نام‌دار می‌شود.
    MAKEDIST_ONLY = {"triangular": "Triangular"}
    GENERIC_ONLY = {
        "f": ("F", "pdf('F',x,nu1,nu2)"),
        "hypergeometric": ("Hypergeometric",
                           "pdf('Hypergeometric',x,M,K,N)"),
    }

    def dist_arg(args, index):
        if len(args) <= index:
            return None
        return text(args[index])

    def h_fitdist(it, args, requested):
        dist = dist_arg(args, 1)
        if dist is None:
            return None
        low = dist.lower()
        if low in MAKEDIST_ONLY:
            err("fitdist", f"{MAKEDIST_ONLY[low]} با fitdist "
                "برازش نمی‌شود؛ در MATLAB فقط با makedist "
                "ساخته می‌شود")
        if low in GENERIC_ONLY:
            canon, example = GENERIC_ONLY[low]
            err("fitdist", f"{canon} شیء توزیع ندارد و با "
                "fitdist برازش نمی‌شود؛ صورت عمومی را به کار "
                f"ببر: {example} و cdf و icdf و random")
        return None

    def h_makedist(it, args, requested):
        dist = dist_arg(args, 0)
        if dist is None:
            return None
        low = dist.lower()
        if low in GENERIC_ONLY:
            canon, example = GENERIC_ONLY[low]
            err("makedist", f"{canon} شیء توزیع ندارد و با "
                "makedist ساخته نمی‌شود؛ صورت عمومی را به کار "
                f"ببر: {example} و cdf و icdf و random")
        return None

    HANDLERS = {
        "capafit": h_capafit,
        "capaplot": h_capaplot,
        "refline": h_refline,
        "refcurve": h_refcurve,
        "polytool": h_polytool,
        "manovacluster": h_manovacluster,
        "fitdist": h_fitdist,
        "makedist": h_makedist,
    }

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1478_installed", False):
        _mr._statistics1478_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name in HANDLERS and guarded(self, name):
                out = HANDLERS[name](self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    def entry(name, fn, note=None, arity=None):
        help_text = HELP.get(name, name)
        if note:
            help_text = help_text + "\n" + note
        return (fn, help_text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "Statistics"))

    def reg(name):
        def fn(it, a):
            out = HANDLERS[name](it, list(a), 1)
            if out is not None:
                return out
            return ORIG[name](it, list(a))
        return fn

    out = {}
    notes = {
        "fitdist": "Triangular فقط با makedist ساخته می‌شود و "
                   "F و Hypergeometric فقط صورت عمومی دارند؛ "
                   "هر سه با fitdist خطای نام‌دار می‌دهند.",
        "makedist": "F و Hypergeometric شیء توزیع ندارند؛ "
                    "صورت عمومی pdf و cdf و icdf و random را "
                    "به کار ببر.",
    }
    for name in ("fitdist", "makedist"):
        if name in ORIG:
            arity = (0, 1) if name == "makedist" else None
            out[name] = entry(name, reg(name), notes.get(name),
                              arity=arity)
    out["capafit"] = (
        lambda it, a: h_capafit(it, list(a), 1),
        "stats = capafit(data, specs)\n"
        "شاخص‌های قابلیت فرایند برای دادهٔ نرمال در برابر حدود "
        "مشخصات specs=[LSL USL] (هر حد می‌تواند بی‌نهایت باشد): "
        "stats.mu میانگین و stats.sigma انحراف معیار نمونه‌ای و "
        "stats.p احتمال نرمال بیرون مشخصات و Cp و Cpu و Cpl و "
        "Cpk=min(Cpu,Cpl) است؛ NaN نادیده گرفته می‌شود.\n"
        "مثال: stats = capafit([1 2 3 4 5], [0 6])",
        (2, 1), "Statistics")
    out["capaplot"] = (
        lambda it, a: h_capaplot(it, list(a), 5),
        "p = capaplot(data, specs)\n"
        "احتمال برازش‌شدهٔ نرمالِ افتادن مشاهدهٔ تازه درون حدود "
        "مشخصات specs=[LSL USL]؛ خروجی‌های بعدی افزونهٔ داده‌ای "
        "تراز است: [p, h, stats, centers, counts] با h منحنی "
        "چگالی [x y] و stats همان capafit و centers و counts "
        "خانه‌های هیستوگرام. آرگومان سوم اختیاری distname فقط "
        "'normal' است.\n"
        "مثال: p = capaplot([1 2 3 4 5], [0 6])",
        (2, 5), "Statistics")
    out["refline"] = (
        lambda it, a: h_refline(it, list(a), 1),
        "pts = refline(slope, intercept)\n"
        "خط مرجع y=slope*x+intercept؛ refline([slope intercept]) "
        "و refline بی‌آرگومان (شیب ۱ و عرض از مبدأ صفر) هم هست. "
        "محوری در کار نیست، پس دو سر خط روی بازهٔ پیش‌فرض محور "
        "[0,1] برمی‌گردد.\n"
        "مثال: pts = refline(2, 1)",
        (0, 1), "Statistics")
    out["refcurve"] = (
        lambda it, a: h_refcurve(it, list(a), 1),
        "curve = refcurve(p)\n"
        "منحنی چندجمله‌ای با ضرایب p به ترتیب نزولی توان، مثل "
        "polyval؛ خروجی [x y] روی بازهٔ پیش‌فرض محور [0,1] است "
        "و refcurve(p,[lo hi]) بازه را عوض می‌کند.\n"
        "مثال: curve = refcurve([1 0 0])",
        (-1, 1), "Statistics")
    out["polytool"] = (
        lambda it, a: h_polytool(it, list(a), 5),
        "[p, xgrid, ygrid, ylo, yhi] = polytool(x, y [, n "
        "[, alpha [, xname [, yname]]]])\n"
        "برازش چندجمله‌ای درجهٔ n (پیش‌فرض ۱) با بازهٔ اطمینان "
        "پاسخ میانگین در سطح 100*(1-alpha) درصد (پیش‌فرض "
        "alpha=0.05)؛ شکل تعاملی در کار نیست و دادهٔ منحنی و "
        "کران‌ها برمی‌گردد.\n"
        "مثال: [p, xg, yg] = polytool([1 2 3 4], [1 4 9 16], 2)",
        (-1, 5), "Statistics")
    out["manovacluster"] = (
        lambda it, a: h_manovacluster(it, list(a), 2),
        "[Z, labels] = manovacluster(stats)\n"
        "درخت خوشهٔ میانگین گروه‌ها از stats ساختهٔ manova1، با "
        "ادغام میانگین‌پیوند روی فاصلهٔ ماهالانوبیس gmdist؛ Z "
        "ماتریس پیوند به قرارداد linkage است (برگ‌ها 1..g و "
        "ادغام kام خوشهٔ g+k می‌سازد) و labels نام گروه‌هاست.\n"
        "مثال: [d,p,st] = manova1([1 2;2 3;4 6;5 8],"
        "[1 1 2 2]); [Z,labels] = manovacluster(st)",
        (1, 2), "Statistics")
    return out
