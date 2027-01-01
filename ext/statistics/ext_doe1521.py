# -*- coding: utf-8 -*-
# Gholam: daugment حلقهٔ گمشدهٔ خانوادهٔ D-optimal بود؛
# cordexch/rowexch/candexch/dcovary از step120/1518 هستن ولی
# افزودن ران به طرح موجود تعریف‌نشده بود (اسکاوت step1520).
# این فایل فقط daugment را اضافه می‌کند و mr.py دست نمی‌خورد.
"""Step 1521 lane 3 (DOE depth): daugment, D-optimal
augmentation of an existing design.

Before this module (tree at step1520):
daugment([-1 -1;1 -1;-1 1;1 1],2) errored as an undefined
function, although cordexch/rowexch/candexch/dcovary (the
designs daugment augments) exist since step120/1518.
Guard: tests/statistics/test_doe1521.py.

Documented semantics (MathWorks daugment reference page,
R2026b, read 2027-01-01; no MATLAB code copied):
- dCE2 = daugment(dCE, mruns): D-optimally adds mruns runs
  (nonnegative integer) to design dCE by coordinate exchange
  with a linear additive model (constant included). Original
  rows come first, unchanged; output has size(dCE,1)+mruns
  rows. It is coordinate exchange over discrete factor
  levels, NOT a candidate-set row exchange.
- daugment(dCE, mruns, modelspec): modelspec is 'linear' or
  'additive' (default), 'interactions', 'quadratic',
  'purequadratic', or a term matrix (one column per factor,
  one row per term, entries are exponents, all-zero row is
  the constant). The family aliases 'interaction' and the
  legacy single letters 'l'/'i'/'q'/'p' are also accepted.
  X column order: constant, linear, interactions (1,2),
  (1,3), ..., squares -- the x2fx order of step120.
- [dCE2, X] = daugment(...): X is the model matrix of the
  full augmented design.
- Name-value options (modern and legacy spellings):
  AvoidDuplicates (default false; added rows unique among
  themselves, may still duplicate dCE rows; more levels are
  added for noncategorical factors as needed),
  Bounds (2-by-nfactors [lower;upper], default [-1;1] per
  factor, or a cell array of allowable values per factor,
  which makes NumLevels ignored),
  CategoricalVariables (indices; two levels 1 and 2 by
  default), Display ('on'/'off' or logical; accepted, no
  window here), ExcludeFcn (handle f(S) -> logical vector,
  true rows are excluded), InitialDesign (mruns-by-nfactors
  start for the added runs), NumLevels (scalar or
  1-by-nfactors, integers > 1; default 2 for
  linear/interactions, 3 for quadratic/purequadratic, and
  1+max exponent per factor for a term matrix),
  MaxIterations, NumTries, Options (statset struct;
  accepted, parallel fields have no effect here).
  Legacy names 'categorical', 'exclude', 'init', 'tries',
  'maxiter' map to the modern ones.

Method here: coordinate exchange on the discrete level grid,
maximising log det(X'*X) of the whole augmented design with
the original rows fixed; deterministic fixed-seed starts
(like the step120 family) so a design is reproducible;
'NumTries' raises the number of starts and InitialDesign is
one extra start. Excluded/duplicate rows carry a heavy
penalty so exchange can walk out of an infeasible start.

Honest remainder (MATLAB is not on this machine): exact
error texts; the added rows MATLAB picks among tied optima
(its RNG stream differs, as everywhere here -- the witness
is the determinant, which matches exhaustive search);
categorical factors enter X numerically (dummy coding in
X is unverified); an off-grid InitialDesign coordinate is
moved onto the level grid by exchange, as in cordexch here.
"""
import itertools


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]

    def err(msg):
        raise EvalError(msg)

    MODELS = {"linear": "linear", "additive": "linear",
              "l": "linear", "interactions": "interaction",
              "interaction": "interaction", "i": "interaction",
              "quadratic": "quadratic", "q": "quadratic",
              "purequadratic": "purequadratic",
              "p": "purequadratic"}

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

    def int_scalar(name, v, what, lo):
        arr = dense(name, v)
        if arr.size != 1 or not np.isfinite(arr.ravel()[0]) \
                or arr.ravel()[0] != int(arr.ravel()[0]) \
                or arr.ravel()[0] < lo:
            err(f"{name}: {what} عدد صحیح "
                f"{'نامنفی' if lo == 0 else 'مثبت'} است")
        return int(arr.ravel()[0])

    def terms_of(model_v, nfactors):
        """Return (term exponent tuples, default NumLevels)."""
        if model_v is None:
            text = "linear"
        else:
            text = H["text_of"](model_v)
        if text is None:
            tm = dense("daugment", model_v)
            if tm.shape[1] != nfactors or tm.shape[0] == 0:
                err("daugment: ماتریس جمله‌ها باید "
                    f"nterms x {nfactors} باشد")
            if np.any(tm < 0) or np.any(tm != np.round(tm)):
                err("daugment: توان‌های ماتریس جمله‌ها "
                    "عدد صحیح نامنفی‌اند")
            terms = [tuple(int(e) for e in row) for row in tm]
            levels = [1 + int(tm[:, j].max())
                      for j in range(nfactors)]
            return terms, levels
        key = text.strip().lower()
        if key not in MODELS:
            err(f"daugment: مدل '{text}' شناخته نیست؛ یکی از "
                "linear و additive و interactions و quadratic "
                "و purequadratic یا ماتریس جمله‌ها")
        kind = MODELS[key]
        terms = [tuple(0 for _ in range(nfactors))]
        for i in range(nfactors):
            t = [0] * nfactors
            t[i] = 1
            terms.append(tuple(t))
        if kind in ("interaction", "quadratic"):
            for i, j in itertools.combinations(
                    range(nfactors), 2):
                t = [0] * nfactors
                t[i] = t[j] = 1
                terms.append(tuple(t))
        if kind in ("quadratic", "purequadratic"):
            for i in range(nfactors):
                t = [0] * nfactors
                t[i] = 2
                terms.append(tuple(t))
        default_levels = 3 if kind in ("quadratic",
                                      "purequadratic") else 2
        return terms, [default_levels] * nfactors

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

    ALIASES = {"categorical": "categoricalvariables",
               "exclude": "excludefcn",
               "init": "initialdesign",
               "tries": "numtries",
               "maxiter": "maxiterations"}
    ALLOWED = {"avoidduplicates", "bounds",
               "categoricalvariables", "display",
               "excludefcn", "initialdesign", "numlevels",
               "maxiterations", "numtries", "options"}

    def options(rest):
        if len(rest) % 2:
            err("daugment: گزینه‌ها جفت نام و مقدارند")
        opts = {}
        for i in range(0, len(rest), 2):
            key = H["text_of"](rest[i])
            if key is None:
                err("daugment: نام گزینه رشته است")
            key = ALIASES.get(key.strip().lower(),
                              key.strip().lower())
            if key not in ALLOWED:
                err(f"daugment: گزینهٔ '{key}' شناخته نیست؛ "
                    f"مجاز: {', '.join(sorted(ALLOWED))}")
            opts[key] = rest[i + 1]
        return opts

    def flag(name, v):
        arr = dense(name, v)
        if arr.size != 1:
            err(f"daugment: {name} اسکالر منطقی است")
        return bool(arr.ravel()[0])

    def daugment_fn(it, a):
        if len(a) < 2:
            err("daugment دست‌کم دو ورودی می‌خواهد: "
                "dCE2 = daugment(dCE, mruns, modelspec)")
        start = dense("daugment", a[0])
        if start.shape[0] == 0 or start.shape[1] == 0:
            err("daugment: dCE ناتهی است")
        if not np.all(np.isfinite(start)):
            err("daugment: dCE متناهی است")
        nfactors = start.shape[1]
        mruns = int_scalar("daugment", a[1], "mruns", 0)
        rest = list(a[2:])
        model_v = None
        if rest:
            t = H["text_of"](rest[0])
            if t is None:
                model_v = rest.pop(0)  # term matrix
            elif t.strip().lower() in MODELS:
                model_v = rest.pop(0)
            elif t.strip().lower() not in ALLOWED \
                    and t.strip().lower() not in ALIASES:
                err(f"daugment: مدل یا گزینهٔ '{t}' شناخته "
                    "نیست؛ مدل یکی از linear و interactions "
                    "و quadratic و purequadratic است")
        terms, default_levels = terms_of(model_v, nfactors)
        if start.shape[0] + mruns < len(terms):
            err(f"daugment: شمار کل ران‌ها "
                f"({start.shape[0] + mruns}) از شمار "
                f"جمله‌های مدل ({len(terms)}) کمتر است و "
                "det(X'*X) صفر می‌شود")
        opts = options(rest)

        tries = int_scalar("daugment", opts["numtries"],
                           "NumTries", 1) \
            if "numtries" in opts else 10
        maxiter = int_scalar("daugment",
                             opts["maxiterations"],
                             "MaxIterations", 1) \
            if "maxiterations" in opts else 100
        avoid_dup = flag("AvoidDuplicates",
                         opts["avoidduplicates"]) \
            if "avoidduplicates" in opts else False
        if "display" in opts:
            disp = H["text_of"](opts["display"])
            if disp is not None:
                if disp.strip().lower() not in ("on", "off"):
                    err("daugment: Display فقط 'on' یا "
                        "'off' است")
            else:
                flag("Display", opts["display"])

        categorical = set()
        if "categoricalvariables" in opts:
            cv = dense("daugment",
                       opts["categoricalvariables"]).ravel()
            for v in cv:
                if v != int(v) or not 1 <= int(v) <= nfactors:
                    err("daugment: CategoricalVariables "
                        f"اندیس‌های 1 تا {nfactors} است")
                categorical.add(int(v) - 1)

        num_levels = list(default_levels)
        if "numlevels" in opts:
            nl = dense("daugment", opts["numlevels"]).ravel()
            if nl.size == 1:
                nl = np.repeat(nl, nfactors)
            if nl.size != nfactors or np.any(nl < 2) \
                    or np.any(nl != np.round(nl)):
                err("daugment: NumLevels اسکالر یا بردار "
                    f"1 x {nfactors} از عددهای صحیح بزرگ‌تر "
                    "از 1 است")
            num_levels = [int(v) for v in nl]

        # Level grid per factor.
        bounds_cell = None
        bounds = np.tile(np.array([[-1.0], [1.0]]),
                         (1, nfactors))
        if "bounds" in opts:
            bv = opts["bounds"]
            if isinstance(bv, CellArray):
                flat = [c for row in bv.data for c in row]
                if len(flat) != nfactors:
                    err("daugment: Bounds سلولی باید "
                        f"{nfactors} عنصر داشته باشد")
                bounds_cell = []
                for c in flat:
                    vals = np.unique(
                        dense("daugment", c).ravel())
                    if vals.size == 0 \
                            or not np.all(np.isfinite(vals)):
                        err("daugment: هر عنصر Bounds "
                            "سلولی بردار متناهی ناتهی است")
                    bounds_cell.append(vals)
            else:
                bounds = dense("daugment", bv)
                if bounds.shape != (2, nfactors) \
                        or np.any(bounds[0] >= bounds[1]):
                    err("daugment: Bounds ماتریس "
                        f"2 x {nfactors} با سطر نخست کمتر "
                        "از سطر دوم است")

        def level_grid(levels):
            grid = []
            for j in range(nfactors):
                if bounds_cell is not None:
                    grid.append(bounds_cell[j])
                elif j in categorical \
                        and "bounds" not in opts:
                    grid.append(np.arange(
                        1.0, levels[j] + 1.0))
                else:
                    grid.append(np.linspace(
                        bounds[0, j], bounds[1, j], levels[j]))
            return grid

        grid = level_grid(num_levels)
        if avoid_dup and mruns > 0:
            # Documented: add levels as needed so the added
            # rows can be unique (noncategorical factors,
            # matrix bounds only -- a cell fixes the values).
            combos = 1
            for g in grid:
                combos *= len(g)
            j = 0
            while combos < mruns and bounds_cell is None \
                    and max(num_levels) < 100:
                if j not in categorical:
                    num_levels[j] += 1
                    grid = level_grid(num_levels)
                    combos = 1
                    for g in grid:
                        combos *= len(g)
                j = (j + 1) % nfactors
                if all(k in categorical
                       for k in range(nfactors)):
                    break

        exclude_fcn = opts.get("excludefcn")
        if exclude_fcn is not None:
            import mr as _mr
            if not isinstance(exclude_fcn,
                              _mr.FunctionHandle):
                err("daugment: ExcludeFcn هندل تابع است")

        def n_excluded(rows):
            if exclude_fcn is None or len(rows) == 0:
                return 0
            out = it.call_handle(exclude_fcn, [rows.copy()], 1)
            arr = dense("daugment", out).ravel()
            if arr.size != len(rows):
                err("daugment: ExcludeFcn باید برای هر سطر "
                    "یک مقدار منطقی برگرداند")
            return int(np.sum(arr != 0))

        def score(added):
            full = np.vstack([start, added]) \
                if mruns else start
            ld = logdet_xtx(model_matrix(full, terms))
            val = ld if np.isfinite(ld) else -1e9
            if mruns:
                val -= 1e6 * n_excluded(added)
                if avoid_dup:
                    uniq = len({tuple(r) for r in added})
                    val -= 1e6 * (mruns - uniq)
            return val

        if mruns == 0:
            added = np.zeros((0, nfactors))
        else:
            rng = np.random.RandomState(1521)
            starts = []
            if "initialdesign" in opts:
                init = dense("daugment",
                             opts["initialdesign"])
                if init.shape != (mruns, nfactors):
                    err("daugment: InitialDesign باید "
                        f"{mruns} x {nfactors} باشد")
                starts.append(init.copy())
            for _ in range(tries):
                starts.append(np.array(
                    [[rng.choice(grid[j])
                      for j in range(nfactors)]
                     for _ in range(mruns)]))
            best = None
            for st in starts:
                design = st.copy()
                cur = score(design)
                for _sweep in range(maxiter):
                    improved = False
                    for r in range(mruns):
                        for j in range(nfactors):
                            old = design[r, j]
                            for val in grid[j]:
                                if val == old:
                                    continue
                                design[r, j] = val
                                v = score(design)
                                if v > cur + 1e-12:
                                    cur, old, improved = \
                                        v, val, True
                            design[r, j] = old
                    if not improved:
                        break
                if best is None or cur > best[0]:
                    best = (cur, design.copy())
            added = best[1]

        full = np.vstack([start, added]) if mruns else start
        return multi_out(it, [full,
                              model_matrix(full, terms)])

    cat = "آمار و احتمال"
    return {
        "daugment": (daugment_fn,
                     "[dCE2, X] = daugment(dCE, mruns, "
                     "modelspec)\n"
                     "افزودن D-بهینهٔ mruns ران به طرح موجود "
                     "dCE با تبادل مختصاتی روی سطوح گسستهٔ "
                     "عامل‌ها؛ سطرهای اصلی اول و دست‌نخورده "
                     "می‌مانند و X ماتریس مدل کل طرح است. "
                     "modelspec یکی از 'linear' (پیش‌فرض) و "
                     "'interactions' و 'quadratic' و "
                     "'purequadratic' یا ماتریس جمله‌هاست. "
                     "گزینه‌ها: 'Bounds' و 'NumLevels' و "
                     "'CategoricalVariables' و "
                     "'AvoidDuplicates' و 'ExcludeFcn' و "
                     "'InitialDesign' و 'NumTries' و "
                     "'MaxIterations'.\n"
                     "مثال: d = cordexch(2,6); "
                     "d2 = daugment(d,3);",
                     (-1, 2), cat),
    }
