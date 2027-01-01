# -*- coding: utf-8 -*-
"""گام ۱۱۵۲ — خانوادهٔ حل‌گرهای بهینه‌سازی: بستن رده‌های فازینگ
۱۱۴۷ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از اصلاح، همان
اسکریپت fuzz/fuzz1147.py با بذر 11471147 روی همین ماشین:
۲٬۶۰۰ مورد، ۸٬۰۶۸ عنصر، ۳۸۴ ناهمخوانی در ۱۲ رده (D01 تا
D12). mr.py دست نخورد؛ اصلاح‌ها رهگیری Interpreter.call_named
در همین فایل‌اند، چون ext_compat1152 در ترتیب الفبایی
بارگذاری پس از ext_compat1124 می‌نشیند و صورت‌های معیوب را
پیش از زنجیرهٔ زیر اصلاح می‌کند و بقیه را به همان زنجیره
می‌سپارد (الگوی ext_compat1124 و ۱۱۴۶). نام‌های تازهٔ
prob2struct و optimconstr با register ثبت می‌شوند.

علت ریشه‌ای D01 و D02: خروجی‌های builtinها با
it._nout_stack[-1] بریده می‌شوند (شمار خروجی محیطی فراخوان
بیرونی)، و h_run گام ۱۱۲۴ حل‌گر محلی را با requested=3
صدا می‌زد بی‌آن‌که آن شمار را روی پشته بنشاند؛ پس با دو
خروجی بیرونی، پاسخ حل‌گر محلی دوتایی برمی‌گشت و هر اجرا
رد می‌شد. این‌جا run از نو پیاده است و هر فراخوان داخلی
شمار خروجی خودش را روی پشته می‌نشاند.

دو رده اوراکل‌غلط‌اند و با سند MathWorks رد شدند، نه بسته
(جزئیات در notes/compat/compat1152-fa.md):
- D07 coneprog: معنای مستند secondordercone(A,b,d,gamma)
  برابر ||A*x-b|| <= d'*x-gamma است؛ صورت نرم خالص فاز با
  d=0 و gamma مثبت نشدنی است و پاسخ مستند x=[] و
  exitflag=-2 است، همان که تراز می‌دهد.
- بخشی از D11: exist برای نام تابع هرگز ۱ نیست؛ ۱ یعنی
  متغیر فضای کاری و تابع builtin پنج است.

بسته‌شده: D01 و D02 اجرای MultiStart و GlobalSearch با هر
شمار خروجی؛ D03 سقف MaxIterations در fminunc و fsolve و
lsqnonlin؛ D04 نام‌های مستند گزینه در optimoptions؛ D05
توقف OutputFcn با پرچم ‎-1‎ در fminunc و fmincon؛ D06
تمام‌شدن MaxFunctionEvaluations با پرچم صفر بی‌خطا؛ D08
نام‌های قدیمی optimset؛ D09 سطری‌بودن x در particleswarm؛
D10 میدان‌های rngstate و funccount و maxconstraint؛ D11
صورت ماتریسی optimvar و evaluate و prob2struct و
optimconstr؛ D12 صورت ساختار مسئله در ga و خویشان سراسری.
محدودیت‌های صادقانه (گزینه‌های پذیرفته ولی به‌کارنرفته و
مانند آن‌ها) در یادداشت گام ثبت‌اند.
وابستگی تازه جز numpy و scipy نیست.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    import mr as _mr

    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for nm in names:
            CATEGORY[nm] = title
    CAT = CATEGORY.get("fmincon", "بهینه‌سازی")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # -------------------------------------------------- values
    def is_empty(v):
        return isinstance(v, np.ndarray) and v.size == 0

    def arr(v):
        if isinstance(v, np.ndarray) and v.dtype.kind in "fciub":
            return v
        return None

    def num_arr(v):
        a = arr(v)
        if a is None or np.iscomplexobj(a) and np.any(a.imag != 0):
            return None
        return np.asarray(np.real(a), dtype=float)

    def empty():
        return np.empty((0, 0))

    def scalar_arr(x):
        return np.array([[float(x)]])

    def outs(requested, values):
        if requested <= 1:
            return values[0]
        return _mr.MultiOut(values[:requested])

    def struct_of(d):
        return StructArray(list(d), [[dict(d)]])

    def struct_copy(s, updates=None, drop=()):
        d = {k: v for k, v in s.data[0][0].items()
             if k not in drop}
        if updates:
            d.update(updates)
        return StructArray(list(d), [[d]])

    _ORIG = {}

    def delegate(it, name, args, requested):
        return _ORIG["call_named"](it, name, list(args), requested)

    def delegate_nout(it, name, args, requested):
        """Delegate with the requested output count seated on
        the ambient stack: builtins slice their outputs by
        it._nout_stack[-1], not by the requested argument, so
        an inner call that wants more outputs than the outer
        call expression must say so on the stack (the D01/D02
        root cause)."""
        stack = getattr(it, "_nout_stack", None)
        if stack is None:
            return delegate(it, name, args, requested)
        stack.append(max(1, requested))
        try:
            return delegate(it, name, args, requested)
        finally:
            stack.pop()

    def call_fun(it, fun, args, requested=1):
        """Call a function handle or name with an explicit
        output count (see delegate_nout)."""
        stack = getattr(it, "_nout_stack", None)
        if stack is not None:
            stack.append(max(1, requested))
        try:
            t = text_of(fun)
            if t is not None:
                return delegate(it, t, list(args), requested)
            return it.call_handle(fun, list(args), requested)
        finally:
            if stack is not None:
                stack.pop()

    def fun_scalar(it, fun, x, shape, extra, name):
        out = call_fun(it, fun,
                       [np.asarray(x, dtype=float).reshape(
                           shape, order="F")] + list(extra), 1)
        fa = num_arr(out)
        if fa is None or fa.size != 1:
            err(name, "تابع هدف اسکالر حقیقی برمی‌گرداند")
        return float(fa.ravel()[0])

    # --------------------------------------- hidden handles
    _hidden_counter = [0]

    def hidden_handle(fn, nout=2):
        """A function handle backed by a Python closure, seated
        as a temporary builtin so the solver below can call it
        through the ordinary handle path.  Callers that use it
        only during one solver call release it afterwards;
        prob2struct handles persist with the returned struct."""
        _hidden_counter[0] += 1
        name = f"taraz1152_hidden_{_hidden_counter[0]}"
        _mr.BUILTINS[name] = fn
        _mr.BUILTIN_ARITY[name] = (-1, nout)
        return _mr.FunctionHandle(name=name), name

    def release_hidden(name):
        _mr.BUILTINS.pop(name, None)
        _mr.BUILTIN_ARITY.pop(name, None)

    # ------------------------------------------- options core
    def opts_of_struct(v):
        """Options struct as {lower-name: value}, empties out."""
        if not isinstance(v, StructArray) or v.size != 1:
            return {}
        return {k.lower(): val
                for k, val in v.data[0][0].items()
                if not is_empty(val)}

    def parse_options_arg(a, pos):
        """(opts dict, options struct or None, extra args) for
        the options position of a solver call: a struct, or
        name-value pairs, or nothing (extra objective args
        then sit at pos)."""
        if len(a) > pos and isinstance(a[pos], StructArray) \
                and a[pos].size == 1:
            return opts_of_struct(a[pos]), a[pos], list(a[pos + 1:])
        if len(a) > pos and text_of(a[pos]) is not None:
            rest = list(a[pos:])
            if len(rest) % 2:
                return {}, None, list(a[pos:])
            opts = {}
            for i in range(0, len(rest), 2):
                nm = text_of(rest[i])
                if nm is None:
                    return {}, None, list(a[pos:])
                opts[nm.strip().lower()] = rest[i + 1]
            return opts, None, []
        return {}, None, list(a[pos:]) if len(a) > pos else []

    def opt_num(opts, keys, default=None):
        for k in keys:
            if k in opts:
                v = num_arr(opts[k])
                if v is not None and v.size == 1:
                    return float(v.ravel()[0])
        return default

    def opt_bool(opts, keys, default=False):
        for k in keys:
            if k in opts:
                v = opts[k]
                t = text_of(v)
                if t is not None:
                    return t.strip().lower() in ("on", "true",
                                                 "yes")
                a = arr(v)
                if a is not None and a.size == 1:
                    return bool(a.ravel()[0])
        return default

    def opt_text(opts, keys, default=None):
        for k in keys:
            if k in opts:
                t = text_of(opts[k])
                if t is not None:
                    return t.strip()
        return default

    # Option names this step adds (D04/D08).  They are merged
    # into optimoptions/optimset structs here and stripped
    # before a solver below sees the struct, except the ones
    # this module itself acts on (OutputFcn, limits).
    _ADDED_FIELDS = (
        "OutputFcn", "PlotFcn", "HessianFcn",
        "HessianMultiplyFcn", "JacobianMultiplyFcn",
        "CheckGradients", "SubproblemAlgorithm", "ScaleProblem",
        "TypicalX", "FiniteDifferenceStepSize", "ObjectiveLimit",
        "CreationFcn", "FitnessScalingFcn", "SelectionFcn",
        "MutationFcn", "CrossoverFcn", "SearchFcn",
        "GradObj", "Jacobian", "Hessian", "PlotFcns",
        "LargeScale", "MaxSQPIter", "DerivativeCheck",
        "GoalsExactAchieve", "Simplex",
    )
    _ADDED_LOWER = {f.lower(): f for f in _ADDED_FIELDS}

    def strip_added_struct(v, keep=()):
        if not isinstance(v, StructArray) or v.size != 1:
            return v
        drop = tuple(f for f in v.fields
                     if f.lower() in _ADDED_LOWER
                     and f.lower() not in keep)
        if not drop:
            return v
        return struct_copy(v, drop=drop)

    def strip_added_args(a, keep=()):
        """Options structs among the arguments, with this
        step's added fields removed; a problem struct's nested
        options likewise.  Everything else untouched."""
        out = []
        for v in a:
            if isinstance(v, StructArray) and v.size == 1:
                d = v.data[0][0]
                if "solver" in d and isinstance(
                        d.get("options"), StructArray):
                    v = struct_copy(v, {
                        "options": strip_added_struct(
                            d["options"], keep)})
                elif any(f.lower() in _ADDED_LOWER
                         for f in v.fields) and (
                        "Display" in v.fields
                        or "TolX" in v.fields
                        or "Algorithm" in v.fields
                        or "MaxIter" in v.fields):
                    v = strip_added_struct(v, keep)
            out.append(v)
        return out

    # --------------------------------- D04/D08 option names
    _DERIV_SOLVERS = ("fmincon", "fminunc", "lsqnonlin",
                      "lsqcurvefit", "fsolve", "fminimax",
                      "fgoalattain", "fseminf")
    _OUTPUT_SOLVERS = _DERIV_SOLVERS + (
        "ga", "gamultiobj", "particleswarm", "patternsearch",
        "simulannealbnd", "fminsearch", "fminbnd", "linprog",
        "quadprog", "intlinprog", "coneprog", "lsqlin",
        "paretosearch", "surrogateopt")
    _PLOT_SOLVERS = _DERIV_SOLVERS + (
        "ga", "gamultiobj", "particleswarm", "patternsearch",
        "simulannealbnd", "fminsearch", "fminbnd",
        "paretosearch", "surrogateopt")
    _NEW_OPTIONS = {
        "OutputFcn": _OUTPUT_SOLVERS,
        "PlotFcn": _PLOT_SOLVERS,
        "HessianFcn": ("fmincon", "fminunc", "fminimax",
                       "fgoalattain", "fseminf"),
        "HessianMultiplyFcn": ("fmincon", "fminunc"),
        "JacobianMultiplyFcn": ("lsqnonlin", "lsqcurvefit",
                                "fsolve"),
        "CheckGradients": _DERIV_SOLVERS,
        "SubproblemAlgorithm": ("fmincon",),
        "ScaleProblem": ("fmincon",),
        "TypicalX": _DERIV_SOLVERS,
        "FiniteDifferenceStepSize": _DERIV_SOLVERS,
        # غلام step1515: particleswarm documents ObjectiveLimit
        # too (exitflag -3); its solver now honours it
        "ObjectiveLimit": ("fmincon", "fminunc", "lsqnonlin",
                           "lsqcurvefit", "particleswarm"),
        "CreationFcn": ("ga", "gamultiobj"),
        "FitnessScalingFcn": ("ga", "gamultiobj"),
        "SelectionFcn": ("ga", "gamultiobj"),
        "MutationFcn": ("ga", "gamultiobj"),
        "CrossoverFcn": ("ga", "gamultiobj"),
        "SearchFcn": ("patternsearch",),
    }
    _NEW_LOWER = {k.lower(): k for k in _NEW_OPTIONS}
    _LEGACY_OPTIONS = ("GradObj", "Jacobian", "Hessian",
                       "OutputFcn", "PlotFcns", "LargeScale",
                       "MaxSQPIter", "DerivativeCheck",
                       "GoalsExactAchieve", "Simplex")
    _LEGACY_LOWER = {k.lower(): k for k in _LEGACY_OPTIONS}

    def is_handle_like(v):
        return isinstance(v, CellArray) \
            or hasattr(v, "name") or hasattr(v, "params") \
            or text_of(v) is not None

    def validate_new_option(name, value):
        low = name.lower()
        if is_empty(value):
            return empty()
        if low in ("outputfcn", "plotfcn", "plotfcns",
                   "hessianmultiplyfcn", "jacobianmultiplyfcn",
                   "creationfcn", "fitnessscalingfcn",
                   "selectionfcn", "mutationfcn",
                   "crossoverfcn", "searchfcn"):
            if not is_handle_like(value):
                err("optimoptions",
                    f"{name} دستگیرهٔ تابع یا نام تابع است")
            return value
        if low == "hessianfcn":
            t = text_of(value)
            if t is not None:
                if t.strip().lower() not in ("objective",):
                    err("optimoptions",
                        "HessianFcn یا 'objective' است یا "
                        "دستگیرهٔ تابع")
                return t.strip().lower()
            if is_handle_like(value):
                return value
            err("optimoptions",
                "HessianFcn یا 'objective' است یا دستگیرهٔ تابع")
        if low in ("checkgradients", "derivativecheck",
                   "gradobj", "jacobian", "hessian",
                   "largescale", "simplex",
                   "goalsexactachieve"):
            t = text_of(value)
            if t is not None:
                if t.strip().lower() not in ("on", "off",
                                             "true", "false"):
                    err("optimoptions",
                        f"{name} یا 'on' است یا 'off'")
                return t.strip().lower()
            a = arr(value)
            if a is None or a.size != 1:
                err("optimoptions", f"{name} منطقی اسکالر است")
            return np.array([[bool(a.ravel()[0])]])
        if low == "subproblemalgorithm":
            t = text_of(value)
            if t is None or t.strip().lower() not in (
                    "cg", "factorization", "ldl-factorization"):
                err("optimoptions",
                    "SubproblemAlgorithm یکی از 'cg' و "
                    "'factorization' و 'ldl-factorization' است")
            return t.strip().lower()
        if low == "scaleproblem":
            t = text_of(value)
            if t is not None:
                if t.strip().lower() not in (
                        "obj-and-constr", "jacobian", "none"):
                    err("optimoptions",
                        "ScaleProblem یکی از 'obj-and-constr' و "
                        "'jacobian' و 'none' است")
                return t.strip().lower()
            a = arr(value)
            if a is None or a.size != 1:
                err("optimoptions",
                    "ScaleProblem رشته یا منطقی اسکالر است")
            return np.array([[bool(a.ravel()[0])]])
        if low == "typicalx":
            a = num_arr(value)
            if a is None or a.size == 0 \
                    or not np.all(np.isfinite(a)):
                err("optimoptions",
                    "TypicalX بردار عددی متناهی است")
            return np.asarray(a, dtype=float)
        if low == "finitedifferencestepsize":
            a = num_arr(value)
            if a is None or a.size == 0 \
                    or not np.all(np.isfinite(a)) \
                    or np.any(a <= 0):
                err("optimoptions",
                    "FiniteDifferenceStepSize عدد مثبت است")
            return np.asarray(a, dtype=float)
        if low in ("objectivelimit", "maxsqpiter"):
            a = num_arr(value)
            if a is None or a.size != 1:
                err("optimoptions", f"{name} اسکالر عددی است")
            return scalar_arr(a.ravel()[0])
        return value

    def legacy_mirrors(added):
        """Modern fields a legacy optimset name also sets, so
        the solver paths that read the modern spelling see it:
        GradObj/Jacobian 'on' means the objective supplies
        its gradient/Jacobian, Hessian 'on' the Hessian,
        DerivativeCheck 'on' is CheckGradients, PlotFcns is
        PlotFcn."""
        out = {}
        for legacy, modern in (("GradObj",
                                "SpecifyObjectiveGradient"),
                               ("Jacobian",
                                "SpecifyObjectiveGradient")):
            if legacy in added:
                out[modern] = np.array(
                    [[opt_bool({legacy.lower(): added[legacy]},
                               (legacy.lower(),))]])
        if "Hessian" in added and opt_bool(
                {"hessian": added["Hessian"]}, ("hessian",)):
            out["HessianFcn"] = "objective"
        if "DerivativeCheck" in added:
            out["CheckGradients"] = np.array(
                [[opt_bool(
                    {"derivativecheck":
                     added["DerivativeCheck"]},
                    ("derivativecheck",))]])
        if "PlotFcns" in added:
            out["PlotFcn"] = added["PlotFcns"]
        return out

    def split_option_pairs(pairs, table, solver, fname):
        """(kept pairs, added fields) extracting the names in
        table (lower -> canonical) from name-value pairs."""
        kept, added = [], {}
        for i in range(0, len(pairs), 2):
            nm = text_of(pairs[i])
            if nm is None:
                return None, None
            key = nm.strip().lower()
            canon = table.get(key)
            if canon is None:
                kept.extend([pairs[i], pairs[i + 1]])
                continue
            if solver is not None \
                    and canon in _NEW_OPTIONS \
                    and solver not in _NEW_OPTIONS[canon]:
                err(fname,
                    f"گزینهٔ '{canon}' برای حل‌گر '{solver}' "
                    "نیست")
            added[canon] = validate_new_option(canon,
                                               pairs[i + 1])
        return kept, added

    def h_optimoptions(it, a, requested):
        if not a:
            return None
        solver = None
        t = text_of(a[0])
        if t is not None:
            solver = t.strip().lower()
        elif hasattr(a[0], "name") and a[0].name:
            solver = a[0].name.strip().lower()
        rest = list(a[1:])
        pairs_at = 0
        if rest and isinstance(rest[0], StructArray):
            pairs_at = 1
        if solver is None and isinstance(a[0], StructArray):
            # optimoptions(oldoptions, pairs...) form
            rest = list(a)
            pairs_at = 1
        pairs = rest[pairs_at:]
        if len(pairs) % 2:
            return None  # chain below raises its error
        kept, added = split_option_pairs(pairs, _NEW_LOWER,
                                         solver,
                                         "optimoptions")
        if kept is None:
            return None
        old = rest[0] if pairs_at else None
        old_added = {}
        if isinstance(old, StructArray) and old.size == 1:
            old_added = {_ADDED_LOWER[f.lower()]:
                         old.data[0][0][f]
                         for f in old.fields
                         if f.lower() in _ADDED_LOWER}
        if not added and not old_added:
            return None
        head = [a[0]]
        if solver is not None and pairs_at:
            head.append(strip_added_struct(old))
        elif solver is None:
            head = [strip_added_struct(old)]
        base = delegate(it, "optimoptions", head + kept, 1)
        if isinstance(base, tuple):
            base = base[0]
        if not isinstance(base, StructArray):
            return None
        merged = dict(old_added)
        merged.update(added)
        return struct_copy(base, merged)

    def h_optimset(it, a, requested):
        if not a:
            return None
        # optimset('solver') and bare forms delegate; pairs
        # start after an optional old-options struct.
        pairs_at = 0
        if isinstance(a[0], StructArray):
            pairs_at = 1
        elif len(a) == 1:
            return None
        pairs = list(a[pairs_at:])
        if len(pairs) % 2:
            return None
        table = dict(_NEW_LOWER)
        table.update(_LEGACY_LOWER)
        kept, added = split_option_pairs(pairs, table, None,
                                         "optimset")
        if kept is None:
            return None
        old_added = {}
        head = []
        if pairs_at:
            old = a[0]
            if isinstance(old, StructArray) and old.size == 1:
                old_added = {_ADDED_LOWER[f.lower()]:
                             old.data[0][0][f]
                             for f in old.fields
                             if f.lower() in _ADDED_LOWER}
            head = [strip_added_struct(old)]
        if not added and not old_added:
            return None
        base = delegate(it, "optimset", head + kept, 1)
        if isinstance(base, tuple):
            base = base[0]
        if not isinstance(base, StructArray):
            return None
        merged = dict(old_added)
        merged.update(added)
        merged.update(legacy_mirrors(merged))
        return struct_copy(base, merged)

    def h_optimget(it, a, requested):
        if len(a) >= 2 and isinstance(a[0], StructArray) \
                and a[0].size == 1:
            nm = text_of(a[1])
            if nm is not None:
                d = a[0].data[0][0]
                for f in a[0].fields:
                    if f.lower() == nm.strip().lower():
                        v = d[f]
                        if is_empty(v) and len(a) >= 3:
                            return a[2]
                        return v
                if nm.strip().lower() in _ADDED_LOWER:
                    return a[2] if len(a) >= 3 else empty()
        return None

    # ------------------------------------------- D01/D02 run
    def bound_vec(v, n):
        if v is None or is_empty(v):
            return None
        a = num_arr(v)
        if a is None:
            return None
        a = a.ravel(order="F")
        if a.size == 1 and n:
            a = np.full(n, a[0])
        if n and a.size != n:
            return None
        return a

    def halton(index, base):
        f, r, i = 1.0, 0.0, index
        while i > 0:
            f /= base
            r += f * (i % base)
            i //= base
        return r

    def start_points(x0, lb, ub, k):
        n = len(x0)
        lo = np.where(np.isfinite(lb), lb,
                      x0 - np.maximum(1.0, np.abs(x0)))
        hi = np.where(np.isfinite(ub), ub,
                      x0 + np.maximum(1.0, np.abs(x0)))
        primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
        pts = [x0.copy()]
        for i in range(1, k):
            u = np.array([halton(i + 1, primes[j % len(primes)])
                          for j in range(n)])
            pts.append(lo + u * (hi - lo))
        return pts

    def h_run(it, a, requested):
        if len(a) < 2 or not isinstance(a[0], StructArray) \
                or a[0].size != 1 \
                or "StartPointsToRun" not in a[0].fields:
            return None
        solver_obj, problem = a[0], a[1]
        if not isinstance(problem, StructArray) \
                or problem.size != 1 \
                or "solver" not in problem.fields:
            err("run", "run(ms,problem) ساختار مسئلهٔ "
                       "createOptimProblem می‌خواهد")
        is_global = "NumTrialPoints" in solver_obj.fields
        pd = problem.data[0][0]
        solver = text_of(pd.get("solver"))
        if solver is None:
            err("run", "problem.solver نام حل‌گر است")
        solver = solver.strip().lower()
        x0a = num_arr(pd.get("x0"))
        if x0a is None or x0a.size == 0:
            err("run", "problem.x0 نقطهٔ آغاز است")
        shape = x0a.shape
        x0 = x0a.ravel(order="F").astype(float)
        n = len(x0)
        lb = bound_vec(pd.get("lb"), n)
        ub = bound_vec(pd.get("ub"), n)
        lb = np.full(n, -np.inf) if lb is None else lb
        ub = np.full(n, np.inf) if ub is None else ub
        starts = None
        if len(a) >= 3:
            arg = a[2]
            av = num_arr(arg)
            if av is not None and av.size == 1:
                if is_global:
                    err("run", "run(gs,problem) شمار نقاط "
                               "نمی‌گیرد؛ NumTrialPoints ویژگی "
                               "GlobalSearch است")
                k = int(av.ravel()[0])
                if k < 1:
                    err("run", "k شمار نقاط آغاز، عدد صحیح "
                               "مثبت است")
                starts = start_points(x0, lb, ub, k)
            elif av is not None and av.size > 1:
                starts = [row.astype(float) for row in av
                          if len(row) == n]
                if not starts:
                    err("run", "نقاط آغاز ماتریس k×n است")
            elif isinstance(arg, StructArray) and arg.size == 1:
                ad = arg.data[0][0]
                kind = text_of(ad.get("TarazKind")) or ""
                if kind == "CustomStartPointSet" \
                        or "StartPoints" in ad:
                    mat = num_arr(ad.get("StartPoints"))
                    if mat is None or mat.size == 0:
                        err("run", "CustomStartPointSet نقطه‌ای "
                                   "ندارد")
                    starts = [row.astype(float) for row in mat
                              if len(row) == n]
                    if not starts:
                        err("run", "نقاط CustomStartPointSet "
                                   "ماتریس k×n است")
                elif kind == "RandomStartPointSet" \
                        or "NumStartPoints" in ad:
                    kv = num_arr(ad.get("NumStartPoints"))
                    k = int(kv.ravel()[0]) if kv is not None \
                        and kv.size == 1 else 10
                    starts = start_points(x0, lb, ub,
                                          max(1, k))
        if starts is None and is_global:
            # GlobalSearch shape: trial points scored by the
            # objective, local runs from x0 and the best few
            # (documented stage one/two, capped for speed as
            # in step 1124).
            n_trial = 200
            v = num_arr(solver_obj.data[0][0].get(
                "NumTrialPoints"))
            if v is not None and v.size == 1:
                n_trial = int(min(max(v.ravel()[0], 1), 1000))
            cand = start_points(x0, lb, ub, n_trial)
            scored = []
            for pt in cand:
                try:
                    fv = call_fun(
                        it, pd.get("objective"),
                        [pt.reshape(shape, order="F")], 1)
                    fa = num_arr(fv)
                    if fa is None or fa.size == 0:
                        score = np.inf
                    elif fa.size == 1:
                        score = float(fa.ravel()[0])
                    else:  # fsolve/lsqnonlin residual vector
                        score = float(np.sum(fa ** 2))
                except EvalError:
                    score = np.inf
                scored.append((score, pt))
            scored.sort(key=lambda t: t[0])
            starts = [x0] + [pt for _, pt in scored[:19]]
        if starts is None:
            starts = start_points(x0, lb, ub, 10)
        # StartPointsToRun: 'bounds' and 'bounds-and-ineqs'
        # discard start points violating the bounds (and the
        # linear inequalities); problem.x0 always runs.
        mode = text_of(solver_obj.data[0][0].get(
            "StartPointsToRun")) or "all"
        if mode.strip().lower() != "all" and len(starts) > 1:
            Aineq = num_arr(pd.get("Aineq"))
            bineq = num_arr(pd.get("bineq"))
            kept = [starts[0]]
            for pt in starts[1:]:
                if np.any(pt < lb - 1e-12) \
                        or np.any(pt > ub + 1e-12):
                    continue
                if mode.strip().lower() == "bounds-and-ineqs" \
                        and Aineq is not None \
                        and Aineq.size and bineq is not None \
                        and np.any(Aineq @ pt
                                   > bineq.ravel() + 1e-10):
                    continue
                kept.append(pt)
            starts = kept
        solutions = []
        func_count = 0
        for start in starts:
            pcopy = struct_copy(problem, {
                "x0": start.reshape(shape, order="F")})
            try:
                out = delegate_nout(it, solver, [pcopy], 4)
            except EvalError:
                continue
            if not isinstance(out, tuple) or len(out) < 3:
                continue
            xa, fa, ea = num_arr(out[0]), num_arr(out[1]), \
                num_arr(out[2])
            if xa is None or xa.size != n or fa is None \
                    or fa.size == 0 or ea is None \
                    or ea.size != 1:
                continue
            fval = float(fa.ravel()[0]) if fa.size == 1 \
                else float(np.sum(fa ** 2))
            if len(out) >= 4 and isinstance(out[3], StructArray) \
                    and out[3].size == 1:
                fc = num_arr(out[3].data[0][0].get("funcCount"))
                if fc is not None and fc.size == 1:
                    func_count += int(fc.ravel()[0])
            solutions.append({
                "x": xa.ravel(order="F"), "fval": fval,
                "exitflag": float(ea.ravel()[0]),
                "x0": start.copy()})
        if not solutions:
            err("run", "هیچ اجرای محلی به پاسخ نرسید")
        solutions.sort(key=lambda s: s["fval"])
        best = solutions[0]
        n_success = sum(1 for s in solutions
                        if s["exitflag"] > 0)
        exitflag = 1 if n_success == len(solutions) else 2
        if best["exitflag"] <= 0:
            exitflag = -2
        output = struct_of({
            "funcCount": scalar_arr(func_count),
            "localSolverTotal": scalar_arr(len(starts)),
            "localSolverSuccess": scalar_arr(n_success),
            "localSolverNoSolution": scalar_arr(
                len(starts) - len(solutions)),
            "localSolverIncomplete": scalar_arr(
                len(solutions) - n_success),
            "message": ("همهٔ اجراهای محلی همگرا شدند"
                        if exitflag == 1 else
                        "دست‌کم یک پاسخ شدنی یافت شد"),
        })
        sol_structs = StructArray(
            ["X", "Fval", "Exitflag", "X0"],
            [[{"X": s["x"].reshape(shape, order="F"),
               "Fval": scalar_arr(s["fval"]),
               "Exitflag": scalar_arr(s["exitflag"]),
               "X0": s["x0"].reshape(shape, order="F")}]
             for s in solutions])
        return outs(requested, [
            best["x"].reshape(shape, order="F"),
            scalar_arr(best["fval"]), scalar_arr(exitflag),
            output, sol_structs])

    # --------------------------- D03/D05/D06 local solvers
    class _SolverStop(Exception):
        def __init__(self, exitflag):
            self.exitflag = exitflag

    def outputfcn_of(opts):
        v = opts.get("outputfcn")
        if v is None or is_empty(v):
            return None
        return v

    def call_outputfcn(it, ofcn, x, shape, optim_values, state):
        """True when the output function asks to stop.  The
        documented signature is stop = outfun(x,optimValues,
        state) with state 'init', 'iter' or 'done'."""
        out = call_fun(it, ofcn,
                       [np.asarray(x, dtype=float).reshape(
                           shape, order="F"),
                        struct_of(optim_values), state], 1)
        a = arr(out)
        return bool(a is not None and a.size == 1
                    and a.ravel()[0])

    def fd_gradient(eval_f, x, opts):
        n = len(x)
        step = opts.get("finitedifferencestepsize")
        sv = num_arr(step) if step is not None else None
        typical = num_arr(opts.get("typicalx")) \
            if opts.get("typicalx") is not None else None
        central = (opt_text(opts, ("finitedifferencetype",),
                            "forward") or "forward").lower() \
            == "central"
        g = np.zeros(n)
        fx = None
        for j in range(n):
            if sv is not None and sv.size == n:
                h = float(sv.ravel(order="F")[j])
            elif sv is not None and sv.size == 1:
                h = float(sv.ravel()[0])
            else:
                base = abs(x[j])
                if typical is not None and typical.size == n:
                    base = max(base, abs(
                        typical.ravel(order="F")[j]))
                h = np.sqrt(np.finfo(float).eps) \
                    * max(1.0, base)
            xp = x.copy(); xp[j] += h
            if central:
                xm = x.copy(); xm[j] -= h
                g[j] = (eval_f(xp) - eval_f(xm)) / (2 * h)
            else:
                if fx is None:
                    fx = eval_f(x)
                g[j] = (eval_f(xp) - fx) / h
        return g

    def fd_hessian(eval_f, x, opts):
        n = len(x)
        hess = np.zeros((n, n))
        for j in range(n):
            h = 1e-6 * max(1.0, abs(x[j]))
            xp = x.copy(); xp[j] += h
            xm = x.copy(); xm[j] -= h
            gp = fd_gradient(eval_f, xp, opts)
            gm = fd_gradient(eval_f, xm, opts)
            hess[:, j] = (gp - gm) / (2 * h)
        return 0.5 * (hess + hess.T)

    def check_gradients(name, supplied, fd):
        scale = max(1.0, float(np.max(np.abs(fd))) if fd.size
                    else 1.0)
        if np.max(np.abs(supplied - fd)) > 1e-6 * scale:
            err(name, "CheckGradients: گرادیان داده‌شده با "
                      "تفاضل محدود نمی‌خواند")

    def problem_struct_of(a):
        if len(a) == 1 and isinstance(a[0], StructArray) \
                and a[0].size == 1 \
                and "solver" in a[0].fields:
            return a[0]
        return None

    def h_fminunc(it, a, requested):
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            opts = opts_of_struct(d.get("options"))
            if not fminunc_trigger(opts):
                return delegate_nout(
                    it, "fminunc", strip_added_args(a),
                    requested)
            a = [d.get("objective"), d.get("x0"),
                 d.get("options")]
        if len(a) < 2:
            return None
        opts, _ostruct, extra = parse_options_arg(a, 2)
        if not fminunc_trigger(opts):
            return delegate_nout(it, "fminunc",
                                 strip_added_args(a), requested)
        fun = a[0]
        x0a = num_arr(a[1])
        if x0a is None or x0a.size == 0:
            err("fminunc", "x0 بردار حقیقی ناتهی است")
        if not np.all(np.isfinite(x0a)):
            err("fminunc", "x0 نباید NaN یا Inf داشته باشد")
        shape = x0a.shape
        x0 = x0a.ravel(order="F").astype(float)
        n = len(x0)
        grad_supplied = opt_bool(
            opts, ("specifyobjectivegradient", "gradobj"))
        hess_fcn = opts.get("hessianfcn")
        maxiter = opt_num(opts, ("maxiterations", "maxiter"),
                          400)
        if not np.isfinite(maxiter):
            maxiter = 100000
        maxfun = opt_num(opts, ("maxfunctionevaluations",
                                "maxfunevals"), np.inf)
        ofcn = outputfcn_of(opts)
        count = [0]
        best = [x0.copy(), np.inf]
        last = [x0.copy()]

        def eval_fg(x, want_grad=False, want_hess=False):
            count[0] += 1
            if count[0] > maxfun:
                raise _SolverStop(0)
            nout = 3 if want_hess else 2 if want_grad else 1
            out = call_fun(
                it, fun,
                [x.reshape(shape, order="F")] + list(extra),
                nout)
            if isinstance(out, tuple):
                fa = num_arr(out[0])
                g = num_arr(out[1]) if len(out) > 1 else None
                h = num_arr(out[2]) if len(out) > 2 else None
            else:
                fa, g, h = num_arr(out), None, None
            if fa is None or fa.size != 1:
                err("fminunc",
                    "تابع هدف اسکالر حقیقی برمی‌گرداند")
            fv = float(fa.ravel()[0])
            if fv < best[1]:
                best[0], best[1] = x.copy(), fv
            last[0] = x.copy()
            gv = None
            if want_grad:
                if g is None or g.size != n:
                    err("fminunc", "گرادیان داده‌شده هم‌اندازهٔ "
                                   "x نیست")
                gv = g.ravel(order="F").astype(float)
            hv = None
            if want_hess:
                if h is None or h.shape != (n, n):
                    err("fminunc", "هسین داده‌شده ماتریس n×n "
                                   "نیست")
                hv = np.asarray(h, dtype=float)
            return fv, gv, hv

        def eval_f(x):
            return eval_fg(x)[0]

        def eval_grad(x):
            if grad_supplied:
                return eval_fg(x, want_grad=True)[1]
            return fd_gradient(eval_f, x, opts)

        algorithm = (opt_text(opts, ("algorithm",),
                              "quasi-newton")
                     or "quasi-newton").lower()
        exitflag = 1
        iters = [0]
        x = x0.copy()
        try:
            f0 = eval_f(x0)
            if opt_bool(opts, ("checkgradients",
                               "derivativecheck")) \
                    and grad_supplied:
                supplied = eval_fg(x0, want_grad=True)[1]
                check_gradients(
                    "fminunc", supplied,
                    fd_gradient(eval_f, x0, opts))
            if ofcn is not None and call_outputfcn(
                    it, ofcn, x0, shape,
                    {"iteration": scalar_arr(0),
                     "funcCount": scalar_arr(count[0]),
                     "fval": scalar_arr(f0),
                     "gradient": eval_grad(x0).reshape(
                         shape, order="F"),
                     "stepsize": scalar_arr(0)}, "init"):
                raise _SolverStop(-1)
            from scipy import optimize as so
            if maxiter <= 0:
                raise _SolverStop(0)

            def callback(xk):
                iters[0] += 1
                last[0] = np.asarray(xk, dtype=float).copy()
                if ofcn is not None and call_outputfcn(
                        it, ofcn, xk, shape,
                        {"iteration": scalar_arr(iters[0]),
                         "funcCount": scalar_arr(count[0]),
                         "fval": scalar_arr(eval_f(
                             np.asarray(xk, dtype=float))),
                         "stepsize": scalar_arr(0)}, "iter"):
                    raise _SolverStop(-1)

            use_hess = hess_fcn is not None \
                and not is_empty(hess_fcn)
            if use_hess and grad_supplied:
                def hess(xv):
                    if text_of(hess_fcn) is not None:
                        return eval_fg(xv, want_grad=True,
                                       want_hess=True)[2]
                    hv = num_arr(call_fun(
                        it, hess_fcn,
                        [xv.reshape(shape, order="F")], 1))
                    return np.asarray(hv, dtype=float)
                res = so.minimize(
                    eval_f, x0, jac=eval_grad, hess=hess,
                    method="Newton-CG",
                    options={"maxiter": int(maxiter),
                             "xtol": 1e-12},
                    callback=callback)
                algorithm = "trust-region"
            else:
                res = so.minimize(
                    eval_f, x0, jac=eval_grad, method="BFGS",
                    options={"maxiter": int(maxiter),
                             "gtol": 1e-12},
                    callback=callback)
                algorithm = "quasi-newton"
            x = np.asarray(res.x, dtype=float)
            iters[0] = int(getattr(res, "nit", iters[0]))
            grad = eval_grad(x)
            opt_tol = opt_num(opts, ("optimalitytolerance",),
                              1e-6)
            if np.max(np.abs(grad)) <= max(opt_tol, 1e-8):
                exitflag = 1
            elif iters[0] >= maxiter:
                exitflag = 0
            else:
                exitflag = 1 if res.success else 0
        except _SolverStop as stop:
            exitflag = stop.exitflag
            x = last[0] if exitflag == -1 else best[0]
            if not np.isfinite(best[1]):
                x = x0.copy()
        func_count = count[0]
        # Post-processing evaluations are not solver work and
        # must not trip the evaluation cap.
        count[0] = 0
        maxfun_saved = maxfun
        maxfun = np.inf
        try:
            fval = eval_f(x)
            grad = eval_grad(x)
            hess = fd_hessian(eval_f, x, opts) \
                if requested >= 6 else np.zeros((n, n))
        finally:
            maxfun = maxfun_saved
        if ofcn is not None:
            try:
                call_outputfcn(
                    it, ofcn, x, shape,
                    {"iteration": scalar_arr(iters[0]),
                     "funcCount": scalar_arr(func_count),
                     "fval": scalar_arr(fval),
                     "stepsize": scalar_arr(0)}, "done")
            except EvalError:
                pass
        msgs = {1: "همگرا شد: بهینگی مرتبهٔ نخست برقرار است",
                0: "سقف تکرار یا ارزیابی تابع تمام شد",
                -1: "تابع خروجی حل‌گر را متوقف کرد"}
        output = struct_of({
            "iterations": scalar_arr(iters[0]),
            "funcCount": scalar_arr(func_count),
            "algorithm": algorithm,
            "firstorderopt": scalar_arr(
                float(np.max(np.abs(grad))) if n else 0.0),
            "message": msgs.get(exitflag, ""),
            "stepsize": scalar_arr(
                float(np.linalg.norm(x - x0))),
        })
        return outs(requested, [
            x.reshape(shape, order="F"), scalar_arr(fval),
            scalar_arr(exitflag), output,
            grad.reshape(shape, order="F"), hess])

    def fminunc_trigger(opts):
        if outputfcn_of(opts) is not None:
            return True
        if opt_bool(opts, ("checkgradients",
                           "derivativecheck")):
            return True
        if opts.get("hessianfcn") is not None \
                and not is_empty(opts.get("hessianfcn")):
            return True
        if opts.get("finitedifferencestepsize") is not None:
            return True
        if opts.get("typicalx") is not None:
            return True
        mi = opt_num(opts, ("maxiterations", "maxiter"))
        if mi is not None and mi < 400:
            return True
        mf = opt_num(opts, ("maxfunctionevaluations",
                            "maxfunevals"))
        if mf is not None and np.isfinite(mf):
            return True
        return False

    def lm_solve(it, name, fun, x0, shape, opts, extra,
                 lb=None, ub=None):
        """Levenberg-Marquardt loop with MATLAB iteration
        counting: one iteration is one Jacobian and one
        accepted-or-rejected step sequence, so MaxIterations
        and MaxFunctionEvaluations mean what the documented
        exitflags say (D03/D06).  Returns (x, residual,
        exitflag, iterations, func_count, jacobian)."""
        n = len(x0)
        grad_supplied = opt_bool(
            opts, ("specifyobjectivegradient", "jacobian"))
        maxiter = opt_num(opts, ("maxiterations", "maxiter"),
                          400)
        if not np.isfinite(maxiter):
            maxiter = 100000
        maxfun = opt_num(opts, ("maxfunctionevaluations",
                                "maxfunevals"), np.inf)
        tolfun = opt_num(opts, ("functiontolerance", "tolfun"),
                         1e-6)
        tolx = opt_num(opts, ("steptolerance", "tolx"), 1e-6)
        ofcn = outputfcn_of(opts)
        count = [0]
        lb = np.full(n, -np.inf) if lb is None else lb
        ub = np.full(n, np.inf) if ub is None else ub

        def eval_r(x, want_jac=False):
            count[0] += 1
            if count[0] > maxfun:
                raise _SolverStop(0)
            out = call_fun(
                it, fun,
                [x.reshape(shape, order="F")] + list(extra),
                2 if want_jac else 1)
            if isinstance(out, tuple):
                ra = num_arr(out[0])
                ja = num_arr(out[1]) if len(out) > 1 else None
            else:
                ra, ja = num_arr(out), None
            if ra is None or ra.size == 0:
                err(name, "باقیمانده بردار عددی ناتهی است")
            r = ra.ravel(order="F").astype(float)
            J = None
            if want_jac:
                if ja is None or ja.shape != (len(r), n):
                    err(name, "ژاکوبین داده‌شده ماتریس m×n "
                              "نیست")
                J = np.asarray(ja, dtype=float)
            return r, J

        def jacobian(x, r):
            if grad_supplied:
                return eval_r(x, want_jac=True)[1]
            central = (opt_text(opts,
                                ("finitedifferencetype",),
                                "forward")
                       or "forward").lower() == "central"
            step = num_arr(opts.get(
                "finitedifferencestepsize")) \
                if opts.get("finitedifferencestepsize") \
                is not None else None
            J = np.zeros((len(r), n))
            for j in range(n):
                if step is not None and step.size == n:
                    h = float(step.ravel(order="F")[j])
                elif step is not None and step.size == 1:
                    h = float(step.ravel()[0])
                else:
                    h = np.sqrt(np.finfo(float).eps) \
                        * max(1.0, abs(x[j]))
                xp = x.copy()
                xp[j] = min(x[j] + h, ub[j]) \
                    if np.isfinite(ub[j]) else x[j] + h
                hp = xp[j] - x[j]
                if hp == 0:
                    xp[j] = x[j] - h
                    hp = -h
                if central:
                    xm = x.copy(); xm[j] = x[j] - h
                    J[:, j] = (eval_r(xp)[0]
                               - eval_r(xm)[0]) / (2 * h)
                else:
                    J[:, j] = (eval_r(xp)[0] - r) / hp
            return J

        x = np.minimum(np.maximum(x0.copy(), lb), ub)
        exitflag = 0
        iters = 0
        J = None
        r = np.empty(0)
        step_norm = 0.0
        try:
            r, _ = eval_r(x)
            if opt_bool(opts, ("checkgradients",
                               "derivativecheck")) \
                    and grad_supplied:
                supplied = eval_r(x, want_jac=True)[1]
                saved = grad_supplied
                grad_supplied = False
                try:
                    fd = jacobian(x, r)
                finally:
                    grad_supplied = saved
                check_gradients(name, supplied.ravel(),
                                fd.ravel())
            cost = float(r @ r)
            if ofcn is not None and call_outputfcn(
                    it, ofcn, x, shape,
                    {"iteration": scalar_arr(0),
                     "funcCount": scalar_arr(count[0]),
                     "fval": r.reshape(-1, 1),
                     "resnorm": scalar_arr(cost),
                     "stepsize": scalar_arr(0)}, "init"):
                raise _SolverStop(-1)
            lam = 1e-3
            for k in range(1, int(maxiter) + 1):
                if np.max(np.abs(r)) <= 1e-12:
                    exitflag = 1
                    break
                J = jacobian(x, r)
                grad = J.T @ r
                # projected gradient for the bounded case
                pg = x - np.minimum(np.maximum(x - grad, lb),
                                    ub)
                if np.max(np.abs(pg)) <= 1e-12:
                    exitflag = 1
                    break
                iters = k
                accepted = False
                for _retry in range(50):
                    A = J.T @ J
                    A[np.diag_indices(n)] += lam * np.maximum(
                        np.diag(A), 1e-12)
                    try:
                        dx = np.linalg.solve(A, -grad)
                    except np.linalg.LinAlgError:
                        dx = np.linalg.lstsq(A, -grad,
                                             rcond=None)[0]
                    xn = np.minimum(np.maximum(x + dx, lb), ub)
                    rn, _ = eval_r(xn)
                    costn = float(rn @ rn)
                    if costn < cost:
                        step_norm = float(np.max(
                            np.abs(xn - x))) if n else 0.0
                        rel = (cost - costn) / max(1.0, cost)
                        x, r, cost = xn, rn, costn
                        lam = max(lam / 3.0, 1e-12)
                        accepted = True
                        break
                    lam *= 10.0
                    if lam > 1e13:
                        break
                if ofcn is not None and call_outputfcn(
                        it, ofcn, x, shape,
                        {"iteration": scalar_arr(k),
                         "funcCount": scalar_arr(count[0]),
                         "fval": r.reshape(-1, 1),
                         "resnorm": scalar_arr(cost),
                         "stepsize": scalar_arr(
                             step_norm if accepted else 0)},
                        "iter"):
                    raise _SolverStop(-1)
                if not accepted:
                    exitflag = 1 if np.max(np.abs(pg)) \
                        <= max(tolfun, tolx) else -2
                    break
                if np.max(np.abs(r)) <= 1e-12:
                    exitflag = 1
                    break
                if step_norm <= tolx * 1e-4 \
                        and rel <= tolfun * 1e-4:
                    exitflag = 1
                    break
            else:
                exitflag = 0
            if exitflag == 0 and np.max(np.abs(r)) <= 1e-10:
                exitflag = 1
        except _SolverStop as stop:
            exitflag = stop.exitflag
            try:
                r, _ = eval_r(x) if count[0] <= maxfun \
                    else (r, None)
            except Exception:  # noqa: BLE001
                pass
        func_count = count[0]
        if J is None or J.shape != (len(r), n):
            try:
                saved_max = maxfun
                maxfun = np.inf
                try:
                    J = jacobian(x, r)
                finally:
                    maxfun = saved_max
            except Exception:  # noqa: BLE001
                J = np.zeros((len(r), n))
        if ofcn is not None:
            try:
                call_outputfcn(
                    it, ofcn, x, shape,
                    {"iteration": scalar_arr(iters),
                     "funcCount": scalar_arr(func_count),
                     "fval": r.reshape(-1, 1),
                     "resnorm": scalar_arr(float(r @ r)),
                     "stepsize": scalar_arr(0)}, "done")
            except EvalError:
                pass
        return x, r, exitflag, iters, func_count, J

    def lm_trigger(opts):
        if outputfcn_of(opts) is not None:
            return True
        if opt_bool(opts, ("checkgradients",
                           "derivativecheck")):
            return True
        mi = opt_num(opts, ("maxiterations", "maxiter"))
        if mi is not None and mi < 400:
            return True
        mf = opt_num(opts, ("maxfunctionevaluations",
                            "maxfunevals"))
        if mf is not None and np.isfinite(mf):
            return True
        return False

    def h_fsolve(it, a, requested):
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            if not lm_trigger(opts_of_struct(d.get("options"))):
                return delegate_nout(
                    it, "fsolve", strip_added_args(a),
                    requested)
            a = [d.get("objective"), d.get("x0"),
                 d.get("options")]
        if len(a) < 2:
            return None
        opts, _o, extra = parse_options_arg(a, 2)
        if not lm_trigger(opts):
            return delegate_nout(it, "fsolve",
                                 strip_added_args(a), requested)
        x0a = num_arr(a[1])
        if x0a is None or x0a.size == 0:
            err("fsolve", "x0 بردار حقیقی ناتهی است")
        shape = x0a.shape
        x, r, exitflag, iters, func_count, J = lm_solve(
            it, "fsolve", a[0], x0a.ravel(order="F"), shape,
            opts, extra)
        msgs = {1: "همگرا شد: باقیماندهٔ دستگاه نزدیک صفر است",
                0: "سقف تکرار یا ارزیابی تابع تمام شد",
                -1: "تابع خروجی حل‌گر را متوقف کرد",
                -2: "دستگاه حل نشد"}
        output = struct_of({
            "iterations": scalar_arr(iters),
            "funcCount": scalar_arr(func_count),
            "algorithm": "Levenberg-Marquardt",
            "stepsize": scalar_arr(0),
            "firstorderopt": scalar_arr(
                float(np.max(np.abs(r))) if r.size else 0.0),
            "message": msgs.get(exitflag, ""),
        })
        return outs(requested, [
            x.reshape(shape, order="F"),
            r.reshape(shape, order="F")
            if r.size == x.size else r.reshape(-1, 1),
            scalar_arr(exitflag), output, J])

    def h_lsqnonlin(it, a, requested):
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            if not lm_trigger(opts_of_struct(d.get("options"))):
                return delegate_nout(
                    it, "lsqnonlin", strip_added_args(a),
                    requested)
            a = [d.get("objective"), d.get("x0"), d.get("lb"),
                 d.get("ub"), d.get("options")]
        if len(a) < 2:
            return None
        opts = {}
        extra = []
        if len(a) >= 5:
            opts, _o, extra = parse_options_arg(a, 4)
        if not lm_trigger(opts):
            return delegate_nout(it, "lsqnonlin",
                                 strip_added_args(a), requested)
        x0a = num_arr(a[1])
        if x0a is None or x0a.size == 0:
            err("lsqnonlin", "x0 بردار حقیقی ناتهی است")
        shape = x0a.shape
        n = x0a.size
        lb = bound_vec(a[2], n) if len(a) > 2 else None
        ub = bound_vec(a[3], n) if len(a) > 3 else None
        lb = np.full(n, -np.inf) if lb is None else lb
        ub = np.full(n, np.inf) if ub is None else ub
        if np.any(lb > ub):
            output = struct_of({
                "iterations": scalar_arr(0),
                "funcCount": scalar_arr(0),
                "algorithm": "inconsistent bounds",
                "firstorderopt": empty(),
                "message": "کران‌ها ناسازگارند: کران پایین از "
                           "کران بالا بزرگ‌تر است "
                           "(inconsistent bounds)"})
            lam = struct_of({"lower": np.zeros((n, 1)),
                             "upper": np.zeros((n, 1))})
            return outs(requested, [
                a[1], empty(), empty(), scalar_arr(-2), output,
                lam, empty()])
        x, r, exitflag, iters, func_count, J = lm_solve(
            it, "lsqnonlin", a[0], x0a.ravel(order="F"), shape,
            opts, extra, lb, ub)
        grad = 2.0 * (J.T @ r)
        lam = struct_of({
            "lower": np.where(x <= lb + 1e-12,
                              np.maximum(grad, 0),
                              0.0).reshape(-1, 1),
            "upper": np.where(x >= ub - 1e-12,
                              np.maximum(-grad, 0),
                              0.0).reshape(-1, 1)})
        msgs = {1: "بهینگی مرتبهٔ اول برقرار است",
                0: "سقف تکرار یا ارزیابی تابع تمام شد",
                -1: "تابع خروجی حل‌گر را متوقف کرد",
                -2: "به پاسخ نرسید"}
        output = struct_of({
            "iterations": scalar_arr(iters),
            "funcCount": scalar_arr(func_count),
            "algorithm": "trust-region-reflective",
            "firstorderopt": scalar_arr(
                float(np.max(np.abs(
                    x - np.minimum(np.maximum(x - grad, lb),
                                   ub)))) if n else 0.0),
            "message": msgs.get(exitflag, ""),
        })
        return outs(requested, [
            x.reshape(shape, order="F"),
            scalar_arr(float(r @ r)), r.reshape(-1, 1),
            scalar_arr(exitflag), output, lam, J])

    # -------------------------------------- D05 fmincon stop
    def h_fmincon(it, a, requested):
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            opts = opts_of_struct(d.get("options"))
            if outputfcn_of(opts) is None and not (
                    opt_num(opts, ("maxfunctionevaluations",
                                   "maxfunevals")) is not None
                    and opt_num(opts,
                                ("maxfunctionevaluations",
                                 "maxfunevals")) < 3000):
                return delegate_nout(
                    it, "fmincon", strip_added_args(a),
                    requested)
            a = [d.get("objective"), d.get("x0"),
                 d.get("Aineq"), d.get("bineq"), d.get("Aeq"),
                 d.get("beq"), d.get("lb"), d.get("ub"),
                 d.get("nonlcon"), d.get("options")]
        if len(a) < 2:
            return None
        opts = {}
        if len(a) >= 10:
            opts, _o, _e = parse_options_arg(a, 9)
        ofcn = outputfcn_of(opts)
        maxfun = opt_num(opts, ("maxfunctionevaluations",
                                "maxfunevals"), np.inf)
        if ofcn is None and not maxfun < 3000:
            return delegate_nout(it, "fmincon",
                                 strip_added_args(a), requested)
        x0a = num_arr(a[1])
        if x0a is None or x0a.size == 0:
            return None
        shape = x0a.shape
        x0 = x0a.ravel(order="F").astype(float)
        n = len(x0)
        grad_supplied = opt_bool(
            opts, ("specifyobjectivegradient", "gradobj"))
        count = [0]
        best = [x0.copy(), np.inf]
        stop = [None]

        def objective(it2, args):
            x = num_arr(args[0]).ravel(order="F").astype(float)
            count[0] += 1
            out = call_fun(it, a[0], [args[0]],
                           2 if grad_supplied else 1)
            if isinstance(out, tuple):
                fa = num_arr(out[0])
                gv = out[1] if len(out) > 1 else None
            else:
                fa, gv = num_arr(out), None
            fv = float(fa.ravel()[0]) if fa is not None \
                and fa.size == 1 else np.inf
            if fv < best[1]:
                best[0], best[1] = x.copy(), fv
            if count[0] > maxfun:
                stop[0] = 0
                raise _SolverStop(0)
            if ofcn is not None and call_outputfcn(
                    it, ofcn, x, shape,
                    {"iteration": scalar_arr(count[0]),
                     "funcCount": scalar_arr(count[0]),
                     "fval": scalar_arr(fv),
                     "stepsize": scalar_arr(0)}, "iter"):
                stop[0] = -1
                raise _SolverStop(-1)
            if grad_supplied:
                return _mr.MultiOut([scalar_arr(fv), gv])
            return scalar_arr(fv)

        def stopped_outputs(exitflag):
            x = best[0] if np.isfinite(best[1]) else x0
            fval = best[1] if np.isfinite(best[1]) else \
                fun_scalar(it, a[0], x, shape, [], "fmincon")
            grad = fd_gradient(
                lambda v: fun_scalar(it, a[0], v, shape, [],
                                     "fmincon"), x, opts) \
                if not grad_supplied else num_arr(call_fun(
                    it, a[0], [x.reshape(shape, order="F")],
                    2)[1]).ravel(order="F")
            lb = bound_vec(a[6], n) if len(a) > 6 else None
            ub = bound_vec(a[7], n) if len(a) > 7 else None
            A = num_arr(a[2]) if len(a) > 2 else None
            Aeq = num_arr(a[4]) if len(a) > 4 else None
            lam = struct_of({
                "lower": np.zeros((n, 1)),
                "upper": np.zeros((n, 1)),
                "ineqlin": np.zeros(
                    (A.shape[0] if A is not None and A.size
                     else 0, 1)),
                "eqlin": np.zeros(
                    (Aeq.shape[0] if Aeq is not None
                     and Aeq.size else 0, 1)),
                "ineqnonlin": empty(),
                "eqnonlin": empty()})
            output = struct_of({
                "iterations": scalar_arr(count[0]),
                "funcCount": scalar_arr(count[0]),
                "algorithm": opt_text(opts, ("algorithm",),
                                      "interior-point")
                or "interior-point",
                "firstorderopt": scalar_arr(
                    float(np.max(np.abs(grad))) if n else 0.0),
                "constrviolation": scalar_arr(0),
                "message": ("تابع خروجی حل‌گر را متوقف کرد"
                            if exitflag == -1 else
                            "سقف ارزیابی تابع تمام شد"),
            })
            hess = fd_hessian(
                lambda v: fun_scalar(it, a[0], v, shape, [],
                                     "fmincon"), x, opts) \
                if requested >= 7 else np.zeros((n, n))
            return outs(requested, [
                x.reshape(shape, order="F"), scalar_arr(fval),
                scalar_arr(exitflag), output, lam,
                grad.reshape(shape, order="F"), hess])

        if ofcn is not None:
            f0 = fun_scalar(it, a[0], x0, shape, [], "fmincon")
            best[0], best[1] = x0.copy(), f0
            if call_outputfcn(
                    it, ofcn, x0, shape,
                    {"iteration": scalar_arr(0),
                     "funcCount": scalar_arr(0),
                     "fval": scalar_arr(f0),
                     "stepsize": scalar_arr(0)}, "init"):
                return stopped_outputs(-1)
        handle, hname = hidden_handle(objective, nout=2)
        try:
            args = strip_added_args([handle] + list(a[1:]))
            out = delegate_nout(it, "fmincon", args, requested)
        except _SolverStop as s:
            return stopped_outputs(s.exitflag)
        finally:
            release_hidden(hname)
        if ofcn is not None:
            try:
                call_outputfcn(
                    it, ofcn, best[0], shape,
                    {"iteration": scalar_arr(count[0]),
                     "funcCount": scalar_arr(count[0]),
                     "fval": scalar_arr(best[1]),
                     "stepsize": scalar_arr(0)}, "done")
            except EvalError:
                pass
        return out

    # --------------------- D09/D10/D12 global solvers
    def rng_state(it):
        try:
            out = delegate(it, "rng", [], 1)
            if isinstance(out, StructArray):
                return out
        except Exception:  # noqa: BLE001
            pass
        return struct_of({"Type": "twister", "Seed": empty(),
                          "State": empty()})

    def post_output(it, out, requested, updates):
        if not isinstance(out, tuple) or len(out) < 4 \
                or not isinstance(out[3], StructArray) \
                or out[3].size != 1:
            return outs(requested, list(out)) \
                if isinstance(out, tuple) else out
        values = list(out)
        values[3] = struct_copy(values[3], updates)
        return outs(requested, values)

    def h_ga(it, a, requested):
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            a = [d.get("objective"), d.get("nvars"),
                 d.get("Aineq"), d.get("bineq"), d.get("Aeq"),
                 d.get("beq"), d.get("lb"), d.get("ub"),
                 d.get("nonlcon"), d.get("intcon"),
                 d.get("options")]
            a = [empty() if v is None else v for v in a]
            while a and is_empty(a[-1]):
                a.pop()
            if len(a) == 10:
                # options empty and popped; intcon sits in
                # the documented 10th slot already
                pass
        out = delegate_nout(it, "ga", strip_added_args(a),
                            max(requested, 4))
        return post_output(it, out, requested,
                           {"rngstate": rng_state(it)})

    def h_particleswarm(it, a, requested):
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            a = [d.get("objective"), d.get("nvars"),
                 d.get("lb"), d.get("ub"), d.get("options")]
            a = [empty() if v is None else v for v in a]
            while a and is_empty(a[-1]):
                a.pop()
        if len(a) < 2:
            return None
        opts = {}
        if len(a) >= 5:
            opts, _o, _e = parse_options_arg(a, 4)
        ofcn = outputfcn_of(opts)
        nvars_v = num_arr(a[1])
        n = int(nvars_v.ravel()[0]) if nvars_v is not None \
            and nvars_v.size == 1 else 0
        best = [None, np.inf]
        count = [0]
        original = a[0]

        def objective(it2, args):
            # Documented contract: the objective receives a
            # row vector (D09); the solver below passes a
            # column, so transpose here.
            xv = num_arr(args[0])
            row = xv.reshape(1, -1) if xv is not None \
                else args[0]
            count[0] += 1
            out = call_fun(it, original, [row], 1)
            fa = num_arr(out)
            fv = float(fa.ravel()[0]) if fa is not None \
                and fa.size == 1 else np.inf
            if fv < best[1]:
                best[0] = np.asarray(row, dtype=float).copy()
                best[1] = fv
            if ofcn is not None:
                ov = {"iteration": scalar_arr(count[0]),
                      "fval": scalar_arr(fv),
                      "bestfval": scalar_arr(best[1]),
                      "bestx": best[0]}
                stop_out = call_fun(it, ofcn,
                                    [struct_of(ov), "iter"], 1)
                sa = arr(stop_out)
                if sa is not None and sa.size == 1 \
                        and sa.ravel()[0]:
                    raise _SolverStop(-1)
            return scalar_arr(fv)

        handle, hname = hidden_handle(objective, nout=1)
        try:
            out = delegate_nout(
                it, "particleswarm",
                # غلام step1515: solver honours ObjectiveLimit
                strip_added_args([handle] + list(a[1:]),
                                 keep=("objectivelimit",)),
                max(requested, 4))
        except _SolverStop:
            x = best[0] if best[0] is not None \
                else np.zeros((1, n))
            output = struct_of({
                "iterations": scalar_arr(count[0]),
                "funcCount": scalar_arr(count[0]),
                "funccount": scalar_arr(count[0]),
                "algorithm": "particleswarm",
                "message": "تابع خروجی حل‌گر را متوقف کرد",
                "rngstate": rng_state(it)})
            return outs(requested, [
                x, scalar_arr(best[1]), scalar_arr(-1),
                output])
        finally:
            release_hidden(hname)
        updates = {"rngstate": rng_state(it)}
        if isinstance(out, tuple) and len(out) >= 4 \
                and isinstance(out[3], StructArray) \
                and out[3].size == 1:
            fc = out[3].data[0][0].get("funcCount")
            if fc is not None:
                updates["funccount"] = fc
        return post_output(it, out, requested, updates)

    def max_constraint_violation(it, a, x):
        """patternsearch output.maxconstraint: the largest
        constraint violation at x (0 when feasible)."""
        xv = num_arr(x)
        if xv is None or xv.size == 0:
            return 0.0
        v = xv.ravel().astype(float)
        n = len(v)
        viol = 0.0
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            A, b = d.get("Aineq"), d.get("bineq")
            Aeq, beq = d.get("Aeq"), d.get("beq")
            lbv, ubv = d.get("lb"), d.get("ub")
            nonlcon = d.get("nonlcon")
        else:
            A = a[2] if len(a) > 2 else None
            b = a[3] if len(a) > 3 else None
            Aeq = a[4] if len(a) > 4 else None
            beq = a[5] if len(a) > 5 else None
            lbv = a[6] if len(a) > 6 else None
            ubv = a[7] if len(a) > 7 else None
            nonlcon = a[8] if len(a) > 8 else None
        Am, bm = num_arr(A), num_arr(b)
        if Am is not None and Am.size and bm is not None:
            viol = max(viol, float(np.max(
                Am @ v - bm.ravel())))
        Aem, bem = num_arr(Aeq), num_arr(beq)
        if Aem is not None and Aem.size and bem is not None:
            viol = max(viol, float(np.max(np.abs(
                Aem @ v - bem.ravel()))))
        lb = bound_vec(lbv, n)
        ub = bound_vec(ubv, n)
        if lb is not None:
            viol = max(viol, float(np.max(lb - v)))
        if ub is not None:
            viol = max(viol, float(np.max(v - ub)))
        if nonlcon is not None and not is_empty(nonlcon) \
                and not isinstance(nonlcon, StructArray):
            try:
                out = call_fun(it, nonlcon,
                               [v.reshape(1, -1)], 2)
                if isinstance(out, tuple) and len(out) >= 2:
                    c, ceq = num_arr(out[0]), num_arr(out[1])
                else:
                    c, ceq = num_arr(out), None
                if c is not None and c.size:
                    viol = max(viol, float(np.max(c)))
                if ceq is not None and ceq.size:
                    viol = max(viol, float(np.max(np.abs(ceq))))
            except EvalError:
                pass
        return max(viol, 0.0)

    def h_patternsearch(it, a, requested):
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            a = [d.get("objective"), d.get("x0"),
                 d.get("Aineq"), d.get("bineq"), d.get("Aeq"),
                 d.get("beq"), d.get("lb"), d.get("ub"),
                 d.get("nonlcon"), d.get("options")]
            a = [empty() if v is None else v for v in a]
            while len(a) > 8 and is_empty(a[-1]):
                a.pop()
        out = delegate_nout(it, "patternsearch",
                            strip_added_args(a),
                            max(requested, 4))
        updates = {}
        if isinstance(out, tuple) and len(out) >= 4 \
                and isinstance(out[3], StructArray) \
                and out[3].size == 1:
            d = out[3].data[0][0]
            if "funccount" not in d and "funcCount" in d:
                updates["funccount"] = d["funcCount"]
            if "maxconstraint" not in d:
                updates["maxconstraint"] = scalar_arr(
                    max_constraint_violation(it, a, out[0]))
        return post_output(it, out, requested, updates)

    def h_simulannealbnd(it, a, requested):
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            a = [d.get("objective"), d.get("x0"), d.get("lb"),
                 d.get("ub"), d.get("options")]
            a = [empty() if v is None else v for v in a]
            while a and is_empty(a[-1]):
                a.pop()
        out = delegate_nout(it, "simulannealbnd",
                            strip_added_args(a),
                            max(requested, 4))
        return post_output(it, out, requested,
                           {"rngstate": rng_state(it)})

    def h_strip_only(name):
        def run(it, a, requested):
            return delegate_nout(it, name, strip_added_args(a),
                                 requested)
        return run

    # ------------------------------------------- coneprog
    def soc_list(v):
        if v is None or is_empty(v):
            return []
        if isinstance(v, StructArray):
            out = []
            for row in v.data:
                for cell in row:
                    if not {"A", "b", "d", "gamma"} <= set(cell):
                        err("coneprog", "قید مخروطی باید "
                                        "secondordercone باشد")
                    out.append((
                        np.asarray(num_arr(cell["A"]),
                                   dtype=float),
                        num_arr(cell["b"]).ravel(),
                        num_arr(cell["d"]).ravel(),
                        float(num_arr(cell["gamma"])
                              .ravel()[0])))
            return out
        if isinstance(v, CellArray):
            out = []
            for row in v.data:
                for cell in row:
                    out.extend(soc_list(cell))
            return out
        err("coneprog", "ورودی دوم secondordercone یا آرایه‌ای "
                        "از آن است")

    def coneprog_own(it, a, requested, delegate_x=None):
        """Multi-start SLSQP rescue for coneprog when the
        path below reports infeasible: the documented form
        ||A*x-b|| <= d'*x-gamma is convex, so a feasible
        point found from any start is a witness the report
        below was a start-point failure.  Returns None when
        no feasible point is found (the delegated infeasible
        answer then stands)."""
        p = problem_struct_of(a)
        if p is not None:
            d = p.data[0][0]
            f_v, soc_v = d.get("f"), d.get("socConstraints")
            A_v, b_v = d.get("Aineq"), d.get("bineq")
            Aeq_v, beq_v = d.get("Aeq"), d.get("beq")
            lb_v, ub_v = d.get("lb"), d.get("ub")
        else:
            if len(a) < 2:
                return None
            f_v, soc_v = a[0], a[1]
            rest = list(a[2:8]) + [None] * (6 - len(a[2:8]))
            A_v, b_v, Aeq_v, beq_v, lb_v, ub_v = rest
        f = num_arr(f_v)
        if f is None or f.size == 0:
            return None
        f = f.ravel(order="F").astype(float)
        n = len(f)
        socs = soc_list(soc_v)
        def _mat(v):
            return num_arr(v) if v is not None \
                and not is_empty(v) else None

        def _vec(v):
            a = _mat(v)
            return a.ravel() if a is not None else None

        A, b = _mat(A_v), _vec(b_v)
        Aeq, beq = _mat(Aeq_v), _vec(beq_v)
        lb = bound_vec(lb_v, n)
        ub = bound_vec(ub_v, n)
        lb = np.full(n, -np.inf) if lb is None else lb
        ub = np.full(n, np.inf) if ub is None else ub
        if np.any(lb > ub):
            return None

        def viol(x):
            v = 0.0
            if A is not None and A.size:
                v = max(v, float(np.max(A @ x - b)))
            if Aeq is not None and Aeq.size:
                v = max(v, float(np.max(np.abs(Aeq @ x - beq))))
            v = max(v, float(np.max(lb - x)),
                    float(np.max(x - ub)))
            for As, bs, ds, gs in socs:
                v = max(v, float(np.linalg.norm(As @ x - bs)
                                 - ds @ x + gs))
            return v

        cons = []
        if A is not None and A.size:
            cons.append({"type": "ineq",
                         "fun": lambda x: b - A @ x,
                         "jac": lambda x: -A})
        if Aeq is not None and Aeq.size:
            cons.append({"type": "eq",
                         "fun": lambda x: Aeq @ x - beq,
                         "jac": lambda x: Aeq})
        for As, bs, ds, gs in socs:
            def soc_fun(x, As=As, bs=bs, ds=ds, gs=gs):
                return ds @ x - gs - np.linalg.norm(As @ x - bs)

            def soc_jac(x, As=As, bs=bs, ds=ds):
                r = As @ x - bs
                nr = np.linalg.norm(r)
                if nr == 0:
                    return ds
                return ds - As.T @ (r / nr)
            cons.append({"type": "ineq", "fun": soc_fun,
                         "jac": soc_jac})
        lo_c = np.where(np.isfinite(lb), lb, -1.0)
        hi_c = np.where(np.isfinite(ub), ub, 1.0)
        starts = [np.clip(np.zeros(n), lo_c, hi_c),
                  0.5 * (lo_c + hi_c)]
        if delegate_x is not None:
            dx = num_arr(delegate_x)
            if dx is not None and dx.size == n:
                starts.append(np.clip(dx.ravel(), lo_c, hi_c))
        if n <= 4:
            for mask in range(2 ** n):
                starts.append(np.array([
                    hi_c[j] if mask >> j & 1 else lo_c[j]
                    for j in range(n)]))
        if n <= 3:
            axes = [np.linspace(lo_c[j], hi_c[j], 5)
                    for j in range(n)]
            grid = np.array(np.meshgrid(*axes)).reshape(n, -1).T
            feas = [x for x in grid if viol(x) <= 0]
            if feas:
                starts.append(min(feas, key=lambda x: f @ x))
            starts.append(min(grid, key=lambda x: viol(x)))
        from scipy import optimize as so
        best = None
        total_iter = 0
        for x0 in starts:
            try:
                r = so.minimize(lambda x: float(f @ x), x0,
                                jac=lambda x: f,
                                bounds=list(zip(lb, ub)),
                                constraints=cons, method="SLSQP",
                                options={"ftol": 1e-14,
                                         "maxiter": 1000})
            except Exception:  # noqa: BLE001
                continue
            total_iter += int(getattr(r, "nit", 0))
            if not np.all(np.isfinite(r.x)) \
                    or np.max(np.abs(r.x)) > 1e10:
                continue
            v = viol(r.x)
            if v <= 1e-7 and (best is None
                               or float(f @ r.x) < best[0]):
                best = (float(f @ r.x), r.x.copy(), v)
        if best is None:
            return None
        fval, x, v = best
        # Multipliers from KKT stationarity over the active
        # constraints, NNLS as in step 317.
        rows, kinds = [], []
        for k, (As, bs, ds, gs) in enumerate(socs):
            if np.linalg.norm(As @ x - bs) - ds @ x + gs \
                    >= -1e-7:
                rvec = As @ x - bs
                nr = np.linalg.norm(rvec)
                grad = (As.T @ (rvec / nr) - ds) if nr else -ds
                rows.append(grad)
                kinds.append(("soc", k))
        if A is not None and A.size:
            for i in range(A.shape[0]):
                if A[i] @ x - b[i] >= -1e-7:
                    rows.append(A[i])
                    kinds.append(("ineqlin", i))
        if Aeq is not None and Aeq.size:
            for i in range(Aeq.shape[0]):
                rows.append(Aeq[i])
                kinds.append(("eqlin_pos", i))
                rows.append(-Aeq[i])
                kinds.append(("eqlin_neg", i))
        for j in range(n):
            if np.isfinite(lb[j]) and x[j] <= lb[j] + 1e-9:
                e = np.zeros(n); e[j] = -1.0
                rows.append(e)
                kinds.append(("lower", j))
            if np.isfinite(ub[j]) and x[j] >= ub[j] - 1e-9:
                e = np.zeros(n); e[j] = 1.0
                rows.append(e)
                kinds.append(("upper", j))
        lam = {"lower": np.zeros(n), "upper": np.zeros(n),
               "ineqlin": np.zeros(A.shape[0] if A is not None
                                   and A.size else 0),
               "eqlin": np.zeros(Aeq.shape[0]
                                 if Aeq is not None
                                 and Aeq.size else 0),
               "soc": np.zeros(len(socs))}
        firstorderopt = float(np.max(np.abs(f))) if n else 0.0
        if rows:
            G = np.array(rows).T
            sol, _rnorm = so.nnls(G, -f)
            firstorderopt = float(np.max(np.abs(f + G @ sol))) \
                if n else 0.0
            for (kind, idx), val in zip(kinds, sol):
                if kind == "eqlin_pos":
                    lam["eqlin"][idx] += val
                elif kind == "eqlin_neg":
                    lam["eqlin"][idx] -= val
                else:
                    lam[kind][idx] = val
        output = struct_of({
            "iterations": scalar_arr(total_iter),
            "algorithm": "SLSQP (second-order cone)",
            "message": "Optimal solution found.",
            "constrviolation": scalar_arr(max(v, 0.0)),
            "firstorderopt": scalar_arr(firstorderopt)})
        lam_struct = struct_of({
            k: val.reshape(-1, 1) for k, val in lam.items()})
        return outs(requested, [
            x.reshape(-1, 1), scalar_arr(fval), scalar_arr(1),
            output, lam_struct])

    def h_coneprog(it, a, requested):
        out = delegate_nout(it, "coneprog", strip_added_args(a),
                            max(requested, 3))
        if isinstance(out, tuple) and len(out) >= 3:
            ea = num_arr(out[2])
            xa = num_arr(out[0])
            if ea is not None and ea.size == 1 \
                    and float(ea.ravel()[0]) <= 0:
                rescued = coneprog_own(it, a, requested,
                                       delegate_x=out[0])
                if rescued is not None:
                    return rescued
            elif xa is not None and xa.size == 0:
                rescued = coneprog_own(it, a, requested)
                if rescued is not None:
                    return rescued
        return outs(requested, list(out)) \
            if isinstance(out, tuple) else out

    # ------------------------------------------- D11 forms
    def h_optimvar(it, a, requested):
        # optimvar('x',m,n,...) matrix-size form (documented);
        # the path below takes optimvar('x',[m n],...).
        if len(a) >= 3 and text_of(a[0]) is not None:
            m, nv = num_arr(a[1]), num_arr(a[2])
            if m is not None and m.size == 1 \
                    and nv is not None and nv.size == 1 \
                    and (len(a) == 3
                         or text_of(a[3]) is not None):
                dims = np.array([[float(m.ravel()[0]),
                                  float(nv.ravel()[0])]])
                return delegate(it, "optimvar",
                                [a[0], dims] + list(a[3:]),
                                requested)
        return None

    def is_expr(v):
        return hasattr(v, "_tree") \
            and isinstance(getattr(v, "_tree"), tuple)

    def eval_tree(tree, env):
        kind = tree[0]
        if kind == "var":
            if tree[1] not in env:
                err("evaluate", f"نقطه مقدار متغیر "
                                f"'{tree[1]}' را ندارد")
            return np.asarray(env[tree[1]], dtype=float)
        if kind == "const":
            return tree[1]
        if kind == "un":
            v = eval_tree(tree[2], env)
            return -v if tree[1] == "-" else v
        if kind == "transpose":
            return eval_tree(tree[1], env).T
        if kind == "index":
            v = eval_tree(tree[1], env)
            idx = tree[2]
            if idx == "colon":
                return v.reshape(-1, 1, order="F")
            if len(idx) == 1:
                return np.array([[v.ravel(order="F")[idx[0]]]])
            return np.array([[v[idx[0], idx[1]]]])
        if kind == "call":
            name, args = tree[1], tree[2]
            v = eval_tree(args[0], env)
            if name == "sum":
                if len(args) >= 2 and args[1] == "all":
                    return np.array([[np.sum(v)]])
                if len(args) >= 2:
                    return np.sum(v, axis=args[1] - 1,
                                  keepdims=True)
                return np.sum(v, axis=0, keepdims=True) \
                    if v.shape[0] > 1 \
                    else np.array([[np.sum(v)]])
            if name == "prod":
                if len(args) >= 2 and args[1] == "all":
                    return np.array([[np.prod(v)]])
                if len(args) >= 2:
                    return np.prod(v, axis=args[1] - 1,
                                   keepdims=True)
                return np.prod(v, axis=0, keepdims=True) \
                    if v.shape[0] > 1 \
                    else np.array([[np.prod(v)]])
            if name == "norm":
                return np.array([[np.linalg.norm(v)]])
            if name == "sqrt":
                return np.sqrt(v)
            if name == "exp":
                return np.exp(v)
            if name == "log":
                return np.log(v)
            if name == "abs":
                return np.abs(v)
            if name == "max" and len(args) == 1:
                return np.array([[np.max(v)]])
            if name == "min" and len(args) == 1:
                return np.array([[np.min(v)]])
            err("evaluate", f"تابع '{name}' در عبارت "
                            "مسئله‌محور پشتیبانی نمی‌شود")
        if kind == "bin":
            op = tree[1]
            lv = eval_tree(tree[2], env)
            rv = eval_tree(tree[3], env)
            if op == "+":
                return lv + rv
            if op == "-":
                return lv - rv
            if op == "*":
                if lv.size == 1 or rv.size == 1:
                    return lv * rv
                return lv @ rv
            if op == ".*":
                return lv * rv
            if op == "/":
                if rv.size == 1:
                    return lv / rv
                return np.linalg.solve(rv.T, lv.T).T
            if op == "./":
                return lv / rv
            if op == "\\":
                if lv.size == 1:
                    return rv / lv
                return np.linalg.solve(lv, rv)
            if op == ".\\":
                return rv / lv
            if op == "^":
                if lv.size == 1 and rv.size == 1:
                    return lv ** rv
                if rv.size == 1:
                    return np.linalg.matrix_power(
                        lv, int(rv.ravel()[0]))
                return lv ** rv
            if op == ".^":
                return lv ** rv
            if op in ("<=", ">=", "==", "<", ">", "~="):
                return lv - rv
        err("evaluate", "عبارت مسئله‌محور ناشناخته است")

    def collect_vars(tree, found):
        kind = tree[0]
        if kind == "var":
            if tree[1] in found:
                if found[tree[1]][0] != tree[5]:
                    err("prob2struct",
                        f"متغیر '{tree[1]}' با دو شکل آمده است")
            else:
                found[tree[1]] = (tree[5], tree[2], tree[3],
                                  tree[4])
        elif kind == "bin":
            collect_vars(tree[2], found)
            collect_vars(tree[3], found)
        elif kind == "un":
            collect_vars(tree[2], found)
        elif kind in ("transpose", "index"):
            collect_vars(tree[1], found)
        elif kind == "call":
            collect_vars(tree[2][0], found)
        return found

    def is_problem(v):
        return isinstance(v, StructArray) and v.size == 1 \
            and {"Objective", "Constraints",
                 "ObjectiveSense"} <= set(v.fields)

    def point_env(point):
        if not isinstance(point, StructArray) \
                or point.size != 1:
            err("evaluate", "نقطه ساختار مقدار متغیرهاست: "
                            "evaluate(expr,struct('x',3))")
        env = {}
        for k, v in point.data[0][0].items():
            a = num_arr(v)
            if a is None:
                err("evaluate", f"مقدار '{k}' عددی نیست")
            env[k] = np.asarray(a, dtype=float)
        return env

    def h_evaluate(it, a, requested):
        if len(a) < 2:
            return None
        if is_problem(a[0]):
            prob = a[0].data[0][0]
            expr = prob.get("Objective")
            if not is_expr(expr):
                err("evaluate", "Objective مسئله عبارت "
                                "optimvar نیست")
            return eval_tree(expr._tree, point_env(a[1]))
        if not is_expr(a[0]):
            return None
        tree = a[0]._tree
        env = point_env(a[1])
        if tree[0] == "bin" and tree[1] in (
                "<=", ">=", "==", "<", ">", "~="):
            diff = eval_tree(tree, env)
            op = tree[1]
            if op == "<=":
                return diff <= 0
            if op == ">=":
                return diff >= 0
            if op == "==":
                return diff == 0
            if op == "<":
                return diff < 0
            if op == ">":
                return diff > 0
            return diff != 0
        return eval_tree(tree, env)

    def b_prob2struct(it, a):
        if not a or not is_problem(a[0]):
            err("prob2struct",
                "prob2struct(prob) مسئلهٔ optimproblem "
                "می‌خواهد")
        prob = a[0].data[0][0]
        objective = prob.get("Objective")
        if not is_expr(objective):
            err("prob2struct", "نخست prob.Objective را با "
                               "عبارت optimvar بساز")
        sense = prob.get("ObjectiveSense") or "minimize"
        sign = -1.0 if str(sense).lower() == "maximize" \
            else 1.0
        constraints = []
        cons = prob.get("Constraints")
        if isinstance(cons, StructArray) and cons.size == 1:
            for f in cons.fields:
                v = cons.data[0][0][f]
                if is_expr(v):
                    constraints.append(v._tree)
                elif v is not None and not is_empty(v):
                    err("prob2struct",
                        f"قید '{f}' عبارت optimvar نیست")
        found = collect_vars(objective._tree, {})
        for tree in constraints:
            collect_vars(tree, found)
        names = list(found)
        slices, lb_all, ub_all, intcon = {}, [], [], []
        pos = 0
        for nm in names:
            shape, lb, ub, vtype = found[nm]
            size = shape[0] * shape[1]
            slices[nm] = (pos, pos + size, shape)
            if vtype == "integer":
                intcon.extend(range(pos + 1, pos + size + 1))
            pos += size
            lb_all.extend(np.asarray(lb, dtype=float)
                          .ravel(order="F"))
            ub_all.extend(np.asarray(ub, dtype=float)
                          .ravel(order="F"))
        lb_all = np.array(lb_all, dtype=float)
        ub_all = np.array(ub_all, dtype=float)
        x0 = np.clip(np.zeros(pos), lb_all, ub_all)
        if len(a) >= 2 and isinstance(a[1], StructArray) \
                and a[1].size == 1:
            d = a[1].data[0][0]
            for nm in names:
                if nm in d:
                    v = num_arr(d[nm])
                    if v is not None:
                        s, e, _sh = slices[nm]
                        x0[s:e] = v.ravel(order="F")
        obj_tree = objective._tree
        con_trees = list(constraints)

        def env_of(v):
            return {nm: v[slices[nm][0]:slices[nm][1]].reshape(
                slices[nm][2], order="F") for nm in names}

        def objective_fn(it2, args):
            v = num_arr(args[0]).ravel(order="F")
            val = eval_tree(obj_tree, env_of(v))
            return scalar_arr(sign * float(
                np.asarray(val).ravel()[0]))

        obj_handle, _hn = hidden_handle(objective_fn, nout=1)
        if intcon:
            # Integer variables: ga problem structure (the
            # documented prob2struct chooses intlinprog for a
            # linear integer problem; the ga form here solves
            # the same problem and is recorded as a limitation
            # in the step note).
            return struct_of({
                "solver": "ga",
                "objective": obj_handle,
                "nvars": scalar_arr(pos),
                "Aineq": empty(), "bineq": empty(),
                "Aeq": empty(), "beq": empty(),
                "lb": lb_all.reshape(1, -1),
                "ub": ub_all.reshape(1, -1),
                "nonlcon": empty(),
                "intcon": np.array([intcon], dtype=float),
                "options": empty()})
        nonlcon_handle = empty()
        if con_trees:
            def nonlcon_fn(it2, args):
                v = num_arr(args[0]).ravel(order="F")
                env = env_of(v)
                cvals, ceqvals = [], []
                for tree in con_trees:
                    if tree[0] == "bin" and tree[1] == "==":
                        ceqvals.append(np.asarray(
                            eval_tree(tree, env),
                            dtype=float).ravel(order="F"))
                    elif tree[0] == "bin" and tree[1] in (
                            ">=", ">"):
                        cvals.append(-np.asarray(
                            eval_tree(tree, env),
                            dtype=float).ravel(order="F"))
                    else:
                        cvals.append(np.asarray(
                            eval_tree(tree, env),
                            dtype=float).ravel(order="F"))
                c = np.concatenate(cvals).reshape(-1, 1) \
                    if cvals else empty()
                ceq = np.concatenate(ceqvals).reshape(-1, 1) \
                    if ceqvals else empty()
                return _mr.MultiOut([c, ceq])
            nonlcon_handle, _hn2 = hidden_handle(nonlcon_fn,
                                                 nout=2)
        return struct_of({
            "solver": "fmincon",
            "objective": obj_handle,
            "x0": x0.reshape(-1, 1),
            "Aineq": empty(), "bineq": empty(),
            "Aeq": empty(), "beq": empty(),
            "lb": lb_all.reshape(-1, 1),
            "ub": ub_all.reshape(-1, 1),
            "nonlcon": nonlcon_handle,
            "options": empty()})

    def b_optimconstr(it, a):
        # optimconstr(m,n) is an m-by-n array of empty
        # OptimizationConstraint placeholders.  The genuine
        # expression class comes from a delegated optimvar so
        # class/isa/evaluate see the documented type.
        dims = []
        for v in a:
            av = num_arr(v)
            if av is None or av.size == 0:
                err("optimconstr",
                    "optimconstr(m,n) ابعاد عددی می‌گیرد")
            dims.extend(int(x) for x in av.ravel())
        if not dims:
            dims = [1, 1]
        elif len(dims) == 1:
            dims = [dims[0], dims[0]]
        shape = (dims[0], dims[1])
        if shape[0] < 0 or shape[1] < 0:
            err("optimconstr", "ابعاد نامنفی است")
        dummy = delegate(it, "optimvar",
                         ["__taraz1152_dummy__"], 1)
        expr_cls = type(dummy)
        tree = ("bin", "<=",
                ("const", np.zeros(shape)),
                ("const", np.zeros(shape)))
        return expr_cls(tree, shape)

    HANDLERS = {
        "run": h_run,
        "optimoptions": h_optimoptions,
        "optimset": h_optimset,
        "optimget": h_optimget,
        "fminunc": h_fminunc,
        "fmincon": h_fmincon,
        "fsolve": h_fsolve,
        "lsqnonlin": h_lsqnonlin,
        "ga": h_ga,
        "particleswarm": h_particleswarm,
        "patternsearch": h_patternsearch,
        "simulannealbnd": h_simulannealbnd,
        "coneprog": h_coneprog,
        "optimvar": h_optimvar,
        "evaluate": h_evaluate,
        "linprog": h_strip_only("linprog"),
        "quadprog": h_strip_only("quadprog"),
        "intlinprog": h_strip_only("intlinprog"),
        "fminsearch": h_strip_only("fminsearch"),
        "fminbnd": h_strip_only("fminbnd"),
        "gamultiobj": h_strip_only("gamultiobj"),
        "surrogateopt": h_strip_only("surrogateopt"),
        "lsqcurvefit": h_strip_only("lsqcurvefit"),
        "fminimax": h_strip_only("fminimax"),
        "fgoalattain": h_strip_only("fgoalattain"),
        "fseminf": h_strip_only("fseminf"),
        "lsqlin": h_strip_only("lsqlin"),
        "paretosearch": h_strip_only("paretosearch"),
    }

    def install_patches():
        if getattr(_mr, "_compat1152_installed", False):
            return
        _mr._compat1152_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

        def guarded(self, name):
            return name not in self.functions \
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

    install_patches()

    entries = {
        "prob2struct": (
            b_prob2struct,
            "problem = prob2struct(prob) ساختار حل‌گر مسئلهٔ "
            "مسئله‌محور؛ [x,fval] = fmincon(problem)\n"
            "مثال: x=optimvar('x'); p=optimproblem; "
            "p.Objective=(x-2)^2; ps=prob2struct(p);",
            (-1, 1), CAT),
        "optimconstr": (
            b_optimconstr,
            "cons = optimconstr(m,n) آرایهٔ قید مسئله‌محور "
            "خالی (OptimizationConstraint)\n"
            "مثال: cons=optimconstr(2,1);",
            (-1, 1), CAT),
    }
    return entries
