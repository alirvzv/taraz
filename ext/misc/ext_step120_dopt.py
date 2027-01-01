"""Plan-2 step 120: x2fx, candgen, cordexch, rowexch, candexch
and dcovary -- the documented D-optimal design family that was
missing beside ff2n/fracfact/ccdesign/bbdesign, so the documented
optimal-design workflow (candidate set, coordinate/row exchange,
coefficient covariance) died at the first call.

Semantics follow the MathWorks contracts:
- x2fx(X, model): model matrix for 'linear' (default),
  'interaction', 'quadratic', 'purequadratic', or a term matrix
  whose rows hold the exponent of each factor in one term.
  Column order: constant, linear, two-factor interactions,
  squares.
- candgen(nfactors, model): candidate points in [-1, 1]^n --
  the 2^n factorial corners for linear/interaction models, plus
  the 2n axial points and the centre for quadratic models.
  'bounds' (2 x nfactors) rescales each factor.
- cordexch(nfactors, nruns, model): D-optimal design by
  coordinate exchange over [-1, 1]^n, maximising det(X'*X);
  [dCE, X] also returns the model matrix. Options: 'tries',
  'maxiter', 'init', 'bounds', 'display' ('off' only).
- rowexch(nfactors, nruns, model): D-optimal design by row
  exchange over candgen(nfactors, model).
- candexch(C, nrows): row exchange over candidate model matrix
  C (N-by-P model terms); rlist is the chosen row indices.
- dcovary(nfactors, fixed, model): D-optimal design with fixed
  covariates; [dCV, X], dCV=[settings fixed].

Exchange starts are deterministic (fixed-seed), so a design is
reproducible run to run; 'tries' raises the number of starts.
"""
import itertools


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    MODELS = ("linear", "interaction", "quadratic",
              "purequadratic")

    def dense(name, v):
        arr = H["as_array"](v)
        if isinstance(arr, str) or not isinstance(arr, np.ndarray) \
                or arr.ndim != 2:
            err(f"{name}: ماتریس عددی دوبعدی می‌خواهد")
        if arr.dtype == bool:
            arr = arr.astype(float)
        if np.iscomplexobj(arr):
            err(f"{name}: ورودی حقیقی می‌خواهد")
        return np.asarray(arr, dtype=float)

    def pos_int(name, v, what):
        arr = dense(name, v)
        if arr.size != 1 or not np.isfinite(arr.ravel()[0]) \
                or arr.ravel()[0] != int(arr.ravel()[0]) \
                or arr.ravel()[0] < 1:
            err(f"{name}: {what} عدد صحیح مثبت است")
        return int(arr.ravel()[0])

    def model_of(name, v, nfactors):
        """Return term list: tuples of exponents per factor."""
        if v is None:
            text = "linear"
        else:
            text = H["text_of"](v)
        if text is None:
            terms_mat = dense(name, v)
            if terms_mat.shape[1] != nfactors \
                    or terms_mat.shape[0] == 0:
                err(f"{name}: ماتریس جمله‌ها باید "
                    f"nterms x {nfactors} باشد")
            if np.any(terms_mat < 0) or np.any(
                    terms_mat != np.round(terms_mat)):
                err(f"{name}: توان‌های ماتریس جمله‌ها "
                    "عدد صحیح نامنفی‌اند")
            return [tuple(int(e) for e in row)
                    for row in terms_mat]
        text = text.strip().lower()
        if text not in MODELS:
            err(f"{name}: مدل '{text}' شناخته نیست؛ یکی از "
                "linear و interaction و quadratic و "
                "purequadratic یا ماتریس جمله‌ها")
        terms = [tuple(0 for _ in range(nfactors))]
        for i in range(nfactors):
            t = [0] * nfactors
            t[i] = 1
            terms.append(tuple(t))
        if text in ("interaction", "quadratic"):
            for i, j in itertools.combinations(
                    range(nfactors), 2):
                t = [0] * nfactors
                t[i] = t[j] = 1
                terms.append(tuple(t))
        if text in ("quadratic", "purequadratic"):
            for i in range(nfactors):
                t = [0] * nfactors
                t[i] = 2
                terms.append(tuple(t))
        return terms

    def model_matrix(design, terms):
        cols = []
        for term in terms:
            col = np.ones(len(design))
            for i, e in enumerate(term):
                if e:
                    col = col * design[:, i] ** e
            cols.append(col)
        return np.column_stack(cols)

    def logdet_xtx(x):
        sign, ld = np.linalg.slogdet(x.T @ x)
        return ld if sign > 0 else -np.inf

    def options(name, rest, allowed):
        if len(rest) % 2:
            err(f"{name}: گزینه‌ها جفت نام و مقدارند")
        opts = {}
        for i in range(0, len(rest), 2):
            key = H["text_of"](rest[i])
            if key is None or key.strip().lower() not in allowed:
                err(f"{name}: گزینهٔ '{key}' شناخته نیست؛ "
                    f"مجاز: {', '.join(sorted(allowed))}")
            opts[key.strip().lower()] = rest[i + 1]
        return opts

    def bounds_of(name, opts, nfactors):
        if "bounds" not in opts:
            return np.tile(np.array([[-1.0], [1.0]]),
                           (1, nfactors))
        b = dense(name, opts["bounds"])
        if b.shape != (2, nfactors) or np.any(b[0] >= b[1]):
            err(f"{name}: bounds ماتریس 2 x {nfactors} با "
                "سطر نخست کمتر از سطر دوم است")
        return b

    def scale(design, bounds):
        lo, hi = bounds[0], bounds[1]
        return lo + (design + 1.0) / 2.0 * (hi - lo)

    def check_runs(name, nruns, terms):
        if nruns < len(terms):
            err(f"{name}: nruns ({nruns}) از شمار جمله‌های "
                f"مدل ({len(terms)}) کمتر است و det(X'*X) "
                "صفر می‌شود")

    # ---------------- x2fx ----------------
    def x2fx_fn(it, a):
        if not 1 <= len(a) <= 2:
            err("x2fx یک یا دو ورودی می‌خواهد: "
                "FX = x2fx(X, model)")
        x = dense("x2fx", a[0])
        if x.shape[0] == 0 or x.shape[1] == 0:
            err("x2fx: X ناتهی است")
        terms = model_of("x2fx", a[1] if len(a) > 1 else None,
                         x.shape[1])
        return model_matrix(x, terms)

    # ---------------- candgen ----------------
    def candidates(nfactors, terms, model_text):
        corners = np.array(
            list(itertools.product((-1.0, 1.0),
                                   repeat=nfactors)))
        has_square = any(max(t) >= 2 for t in terms)
        if not has_square:
            return corners
        axial = []
        for i in range(nfactors):
            for s in (-1.0, 1.0):
                row = np.zeros(nfactors)
                row[i] = s
                axial.append(row)
        return np.vstack([corners, axial,
                          np.zeros((1, nfactors))])

    def candgen_fn(it, a):
        if len(a) < 1:
            err("candgen دست‌کم یک ورودی می‌خواهد: "
                "C = candgen(nfactors, model)")
        nfactors = pos_int("candgen", a[0], "nfactors")
        rest = list(a[1:])
        model_v = None
        if rest and H["text_of"](rest[0]) is not None \
                and H["text_of"](rest[0]).strip().lower() \
                in MODELS:
            model_v = rest.pop(0)
        elif rest and H["text_of"](rest[0]) is None:
            model_v = rest.pop(0)
        terms = model_of("candgen", model_v, nfactors)
        opts = options("candgen", rest, {"bounds"})
        bounds = bounds_of("candgen", opts, nfactors)
        xc = scale(candidates(nfactors, terms, model_v), bounds)
        return multi_out(it, [xc, model_matrix(xc, terms)])

    # ---------------- exchange engines ----------------
    def row_exchange(cand, nruns, terms, tries, maxiter,
                     fixed=None, init_idx=None, avoid_dup=False):
        # cand rows are factor settings when terms given, else model rows
        xc = model_matrix(cand, terms) if terms is not None else cand
        fx = fixed if fixed is not None else np.zeros((0, xc.shape[1]))
        def score(idx):
            x = np.vstack([fx, xc[idx]]) if len(fx) else xc[idx]
            return logdet_xtx(x)
        rng = np.random.RandomState(120)
        best = None
        starts = []
        if init_idx is not None:
            starts.append(list(init_idx))
        for _ in range(tries):
            starts.append(list(rng.choice(
                len(cand), size=nruns,
                replace=nruns > len(cand) and not avoid_dup)))
        for idx in starts:
            cur = score(idx)
            for _sweep in range(maxiter):
                improved = False
                for r in range(nruns):
                    base = idx[r]
                    for c in range(len(cand)):
                        if c == base:
                            continue
                        if avoid_dup and c in idx:
                            continue
                        idx[r] = c
                        val = score(idx)
                        if val > cur + 1e-12:
                            cur, base, improved = val, c, True
                    idx[r] = base
                if not improved:
                    break
            if best is None or cur > best[0]:
                best = (cur, list(idx))
        return best[1]

    def coord_exchange(nruns, nfactors, terms, tries, maxiter,
                       init, fixed=None):
        grid = np.linspace(-1.0, 1.0, 21)
        rng = np.random.RandomState(120)
        best = None
        starts = []
        if init is not None:
            starts.append(np.clip(init, -1.0, 1.0))
        for _ in range(tries):
            starts.append(rng.uniform(-1.0, 1.0,
                                      (nruns, nfactors)))
        for start in starts:
            design = start.copy()
            def _score(d):
                x = model_matrix(d, terms)
                if fixed is not None:
                    x = np.hstack([x, fixed])
                return logdet_xtx(x)
            cur = _score(design)
            for _sweep in range(maxiter):
                improved = False
                for r in range(nruns):
                    for j in range(nfactors):
                        old = design[r, j]
                        for val in grid:
                            if val == old:
                                continue
                            design[r, j] = val
                            v = _score(design)
                            if v > cur + 1e-12:
                                cur, old, improved = v, val, True
                        design[r, j] = old
                if not improved:
                    break
            if best is None or cur > best[0]:
                best = (cur, design.copy())
        return best[1]

    def exchange_opts(name, rest):
        opts = options(name, rest,
                       {"tries", "numtries", "maxiter",
                        "maxiterations", "init", "initialdesign",
                        "bounds", "display", "fixedrows",
                        "avoidduplicates", "options"})
        # Gholam: normalise modern name-value spellings
        for new, old in (("numtries", "tries"),
                         ("maxiterations", "maxiter"),
                         ("initialdesign", "init")):
            if new in opts and old not in opts:
                opts[old] = opts[new]
        tries = pos_int(name, opts["tries"], "tries") \
            if "tries" in opts else 10
        maxiter = pos_int(name, opts["maxiter"], "maxiter") \
            if "maxiter" in opts else 100
        if "display" in opts:
            disp = H["text_of"](opts["display"])
            if disp is None or disp.strip().lower() \
                    not in ("off", "on", "iter"):
                err(f"{name}: display فقط 'on' یا 'off' است")
        return opts, tries, maxiter

    # ---------------- cordexch / rowexch ----------------
    def make_exch(name, coordinate):
        def fn(it, a):
            if len(a) < 2:
                err(f"{name} دست‌کم دو ورودی می‌خواهد: "
                    f"[dCE, X] = {name}(nruns, nfactors, model)")
            nfactors = pos_int(name, a[0], "nfactors")
            nruns = pos_int(name, a[1], "nruns")
            rest = list(a[2:])
            model_v = None
            if rest and (H["text_of"](rest[0]) is None
                         or H["text_of"](rest[0]).strip().lower()
                         in MODELS):
                model_v = rest.pop(0)
            terms = model_of(name, model_v, nfactors)
            check_runs(name, nruns, terms)
            opts, tries, maxiter = exchange_opts(name, rest)
            bounds = bounds_of(name, opts, nfactors)
            if coordinate:
                init = None
                if "init" in opts:
                    init = dense(name, opts["init"])
                    if init.shape != (nruns, nfactors):
                        err(f"{name}: init باید "
                            f"{nruns} x {nfactors} باشد")
                design = coord_exchange(nruns, nfactors, terms,
                                        tries, maxiter, init)
            else:
                cand = candidates(nfactors, terms, model_v)
                idx = row_exchange(cand, nruns, terms, tries,
                                   maxiter)
                design = cand[idx]
            design = scale(design, bounds)
            return multi_out(it, [design,
                                  model_matrix(design, terms)])
        return fn

    # ---------------- candexch ----------------
    def candexch_fn(it, a):
        # Gholam step1518: documented rlist=candexch(C,nrows), C is
        # already the N-by-P model-term matrix (not factor settings).
        if len(a) < 2:
            err("candexch دست‌کم دو ورودی می‌خواهد: "
                "rlist = candexch(C, nrows)")
        cand = dense("candexch", a[0])
        if cand.shape[0] == 0 or cand.shape[1] == 0:
            err("candexch: مجموعهٔ نامزد C ناتهی است")
        nrows = pos_int("candexch", a[1], "nrows")
        rest = list(a[2:])
        if rest and H["text_of"](rest[0]) is not None and \
                H["text_of"](rest[0]).strip().lower() in MODELS:
            err("candexch مدل نمی‌گیرد؛ C خودش ماتریس جمله‌های "
                "مدل است: rlist = candexch(C, nrows)")
        opts, tries, maxiter = exchange_opts("candexch", rest)
        fixed = None
        if "fixedrows" in opts:
            fixed = dense("candexch", opts["fixedrows"])
            if fixed.shape[1] != cand.shape[1]:
                err("candexch: FixedRows باید هم‌ستون C باشد")
        avoid = False
        if "avoidduplicates" in opts:
            av = dense("candexch", opts["avoidduplicates"])
            avoid = bool(av.size and av.ravel()[0])
        if avoid and nrows > cand.shape[0]:
            err("candexch: با AvoidDuplicates شمار ردیف از "
                "نامزدها بیشتر نمی‌شود")
        init_idx = None
        if "init" in opts:
            init = dense("candexch", opts["init"])
            if init.shape != (nrows, cand.shape[1]):
                err(f"candexch: Init باید {nrows} x "
                    f"{cand.shape[1]} باشد")
            init_idx = [int(np.argmin(
                np.sum((cand - row) ** 2, axis=1)))
                for row in init]
        idx = row_exchange(cand, nrows, None, tries, maxiter,
                           fixed=fixed, init_idx=init_idx,
                           avoid_dup=avoid)
        return np.array(idx, dtype=float).reshape(-1, 1) + 1.0

    # ---------------- dcovary ----------------
    def dcovary_fn(it, a):
        # Gholam step1518: documented [dCV,X]=dcovary(nfactors,
        # fixed, model); fixed covariates stay, controlled factor
        # settings are chosen D-optimally. dCV=[settings fixed],
        # X=[x2fx(settings,model) fixed] (fixed columns last).
        if len(a) < 2:
            err("dcovary دست‌کم دو ورودی می‌خواهد: "
                "[dCV, X] = dcovary(nfactors, fixed, model)")
        nfactors = pos_int("dcovary", a[0], "nfactors")
        fixed = dense("dcovary", a[1])
        if fixed.shape[0] == 0:
            err("dcovary: fixed ناتهی است")
        nruns = fixed.shape[0]
        rest = list(a[2:])
        model_v = None
        if rest and (H["text_of"](rest[0]) is None
                     or H["text_of"](rest[0]).strip().lower()
                     in MODELS):
            model_v = rest.pop(0)
        terms = model_of("dcovary", model_v, nfactors)
        if nruns < len(terms) + fixed.shape[1]:
            err("dcovary: شمار ردیف fixed از شمار جمله‌ها و "
                "کوواریت‌ها کمتر است")
        opts, tries, maxiter = exchange_opts("dcovary", rest)
        bounds = bounds_of("dcovary", opts, nfactors)
        init = None
        if "init" in opts:
            init = dense("dcovary", opts["init"])
            if init.shape != (nruns, nfactors):
                err(f"dcovary: init باید {nruns} x {nfactors} باشد")
        design = coord_exchange(nruns, nfactors, terms, tries,
                                maxiter, init, fixed=fixed)
        design = scale(design, bounds)
        dcv = np.hstack([design, fixed])
        x = np.hstack([model_matrix(design, terms), fixed])
        return multi_out(it, [dcv, x])

    cat = "آمار و احتمال"
    return {
        "x2fx": (x2fx_fn,
                 "FX = x2fx(X)  یا  FX = x2fx(X, model)\n"
                 "ماتریس مدل طرح آزمایش: model یکی از 'linear' "
                 "(پیش‌فرض) و 'interaction' و 'quadratic' و "
                 "'purequadratic' یا ماتریس جمله‌ها با توان هر "
                 "عامل در هر سطر است. ترتیب ستون‌ها: ثابت، خطی، "
                 "برهم‌کنش‌های دوتایی، مربع‌ها.\n"
                 "مثال: FX = x2fx([-1 -1; 1 1], 'quadratic');",
                 (-1, 1), cat),
        "candgen": (candgen_fn,
                    "[xcand, fxcand] = candgen(nfactors, model)\n"
                    "مجموعهٔ نامزد طرح بهینه در [-1,1]^n: گوشه‌های "
                    "فاکتوریل 2^n و برای مدل درجهٔ دوم نقطه‌های "
                    "محوری و مرکز هم. گزینهٔ 'bounds' بازهٔ هر "
                    "عامل را عوض می‌کند.\n"
                    "مثال: C = candgen(2, 'quadratic');",
                    (-1, 2), cat),
        "cordexch": (make_exch("cordexch", True),
                     "[dCE, X] = cordexch(nfactors, nruns, model)\n"
                     "طرح D-بهینه با تبادل مختصاتی روی [-1,1]^n: "
                     "det(X'*X) بیشینه می‌شود و X ماتریس مدل طرح "
                     "است. گزینه‌ها: 'tries' و 'maxiter' و 'init' "
                     "و 'bounds'. شروع‌ها قطعی‌اند تا طرح "
                     "تکرارپذیر بماند.\n"
                     "مثال: [d, X] = cordexch(2, 4, 'linear');",
                     (-1, 2), cat),
        "rowexch": (make_exch("rowexch", False),
                    "[dRE, X] = rowexch(nfactors, nruns, model)\n"
                    "طرح D-بهینه با تبادل سطری روی مجموعهٔ نامزد "
                    "candgen: det(X'*X) بیشینه می‌شود و X ماتریس "
                    "مدل طرح است. گزینه‌ها: 'tries' و 'maxiter' و "
                    "'bounds'.\n"
                    "مثال: [d, X] = rowexch(2, 4, 'interaction');",
                    (-1, 2), cat),
        "candexch": (candexch_fn,
                     "rlist = candexch(C, nrows)\n"
                     "طرح D-بهینه با تبادل سطری: C ماتریس N در P "
                     "جمله‌های مدل است و rlist اندیس سطرهای "
                     "برگزیده. گزینه‌ها: 'tries' و 'maxiter' و "
                     "'init' و 'fixedrows' و 'avoidduplicates'.\n"
                     "مثال: [xc, fxc] = candgen(2, 'quadratic'); "
                     "r = candexch(fxc, 6);",
                     (-1, 1), cat),
        "dcovary": (dcovary_fn,
                    "[dCV, X] = dcovary(nfactors, fixed, model)\n"
                    "طرح D-بهینه با کوواریت ثابت: ستون‌های fixed "
                    "ثابت می‌مانند و تنظیم عامل‌های کنترل‌شده "
                    "بهینه می‌شود؛ dCV = [settings fixed] و X "
                    "ماتریس مدل با ستون‌های fixed در انتهاست.\n"
                    "مثال: t = linspace(-1,1,8)'; "
                    "[d, X] = dcovary(3, t, 'linear');",
                    (-1, 2), cat),
    }
