# -*- coding: utf-8 -*-
"""گام ۱۱۲۴ — خانوادهٔ حل‌گرهای بهینه‌سازی: بستن رده‌های واقعی
فازینگ ۱۱۲۰ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از اصلاح،
همان اسکریپت fuzz/fuzz1120.py با بذر 11201120 روی همین ماشین:
۵٬۶۶۱ مورد، ۱۷٬۲۰۹ عنصر، ۴۶۳ ناهمخوانی در ۱۷ رده (D01 تا
D17). mr.py دست نخورد (فایل‌های ناتمام گام‌های ۱۱۱۹ تا ۱۱۲۳
روی دیسک‌اند)؛ اصلاح‌ها رهگیری Interpreter.call_named در همین
فایل‌اند، چون ext_compat1124 در ترتیب الفبایی بارگذاری پیش از
بیشتر ماژول‌های compat می‌نشیند و override بازگشتی زیر
overrideهای بعدی می‌ماند، چنان‌که در ext_compat1114 و ۱۱۱۹
نیز چنین است. نام‌های تازهٔ D16 با register ثبت می‌شوند.

دو رده اوراکل‌غلط‌اند و با سند MathWorks رد شدند، نه بسته:
- D11 coneprog: صورت مستند coneprog(f,socConstraints,A,b,
  Aeq,beq,lb,ub,options) است؛ آرگومان نهم options است و
  صورت نه‌آرگومانی coneprog(f,Asc,bsc,...) در سند نیست
  (Asc و bsc ورودی‌های secondordercone(Asc,bsc,d,gamma)‌اند).
- D10 fseminf: قرارداد مستند seminfcon برابر
  [c,ceq,K1,...,Kntheta,S] = seminfcon(x,S) است؛ برای
  ntheta=1 چهار خروجی لازم است و هر Ki نمونهٔ ناتهی است،
  پس deal(x-1,[],[]) در متلب نیز خطاست.

بسته‌شده: D01 x0 ماتریسی fminunc با حفظ شکل؛ D02 پرچم ‎-3‎
بی‌کرانگی fmincon هنگام واگرایی تکرارها؛ D03 کران پایین
خالی linprog و intlinprog یعنی نبود کران؛ D04 ورودی تنک
حل‌گرهای خطی و درجه‌دو؛ D05 صورت نه‌آرگومانی linprog با
x0 و options؛ D06 گزینه در آرگومان دهم ga؛ D07 و D08 شیء
optimoptions در simulannealbnd و patternsearch (با nonlcon
واقعی در patternsearch)؛ D09 گزینه در آرگومان نهم
gamultiobj؛ D12 کران ناسازگار با پرچم ‎-2‎ و خروجی مستند
در هفت حل‌گر فازینگ و fminimax و fgoalattain؛ D13 optimset
بی‌پرانتز و بی‌آرگومان؛ D14 رد Algorithm در fminbnd؛ D15
نام‌های مستند گزینه در optimoptions؛ D16 نام‌های
multistart و globalsearch و optimvar و optimproblem با
run چندآغازه و لایهٔ مسئله‌محور کمینه؛ D17 تلاش دوبارهٔ
fsolve با least_squares وقتی باقیماندهٔ پاسخ نخست بزرگ است.
محدودیت‌های صادقانه در notes/compat/compat1124-fa.md ثبت‌اند.
وابستگی تازه جز numpy و scipy نیست.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    SparseArray = H["SparseArray"]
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
        if isinstance(v, SparseArray):
            return np.asarray(v.full(), dtype=float)
        if isinstance(v, np.ndarray) and v.dtype.kind in "fciub":
            return v
        return None

    def densify(v):
        if isinstance(v, SparseArray):
            return np.asarray(v.full(), dtype=float)
        return v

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

    def struct_copy(s, updates=None):
        d = dict(s.data[0][0])
        if updates:
            d.update(updates)
        fields = list(s.fields)
        for k in d:
            if k not in fields:
                fields.append(k)
        return StructArray(fields, [[d]])

    def call_fun(it, fun, args, requested=1):
        t = text_of(fun)
        if t is not None:
            return it.call_named(t, args, requested)
        return it.call_handle(fun, args, requested)

    # ------------------------------------------- bounds / D12
    def bound_vec(v, n):
        """Bound argument as length-n vector, or None when the
        argument is not bound-shaped (delegate then errors)."""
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

    def inconsistent(lb_v, ub_v, n):
        lb = bound_vec(lb_v, n)
        ub = bound_vec(ub_v, n)
        if lb is None or ub is None:
            return False
        m = min(len(lb), len(ub))
        return bool(np.any(lb[:m] > ub[:m]))

    _MSG_INCONSISTENT = ("کران‌ها ناسازگارند: کران پایین از کران "
                         "بالا بزرگ‌تر است (inconsistent bounds)")

    def inconsistent_outs(name, requested, x, n_ineq=0, n_eq=0,
                          n=0, extra=()):
        """Documented inconsistent-bounds outputs: exitflag -2,
        fval/resnorm/residual empty, x = x0 or [] per solver."""
        output = struct_of({
            "iterations": scalar_arr(0),
            "funcCount": scalar_arr(0),
            "algorithm": "inconsistent bounds",
            "firstorderopt": empty(),
            "constrviolation": empty(),
            "message": _MSG_INCONSISTENT,
        })
        lam = struct_of({
            "lower": np.zeros((n, 1)),
            "upper": np.zeros((n, 1)),
            "ineqlin": np.zeros((n_ineq, 1)),
            "eqlin": np.zeros((n_eq, 1)),
        })
        if name in ("linprog", "quadprog"):
            values = [x, empty(), scalar_arr(-2), output, lam]
        elif name == "intlinprog":
            output = struct_of({
                "algorithm": "inconsistent bounds",
                "message": _MSG_INCONSISTENT,
                "nodes": scalar_arr(0),
                "gap": empty(),
                "relativegap": empty(),
                "absolutegap": empty(),
                "numfeaspoints": scalar_arr(0),
                "numnodes": scalar_arr(0),
                "constrviolation": empty(),
            })
            values = [x, empty(), scalar_arr(-2), output]
        elif name == "fmincon":
            lam = struct_of({
                "lower": np.zeros((n, 1)),
                "upper": np.zeros((n, 1)),
                "eqlin": np.zeros((n_eq, 1)),
                "eqnonlin": empty(),
                "ineqlin": np.zeros((n_ineq, 1)),
                "ineqnonlin": empty(),
            })
            values = [x, empty(), scalar_arr(-2), output, lam,
                      empty(), empty()]
        elif name in ("fminimax", "fgoalattain"):
            values = [x, empty(), empty(), scalar_arr(-2),
                      output, lam]
        elif name == "lsqlin":
            values = [x, empty(), empty(), scalar_arr(-2),
                      output, lam]
        else:  # lsqnonlin / lsqcurvefit
            lam = struct_of({"lower": np.zeros((n, 1)),
                             "upper": np.zeros((n, 1))})
            values = [x, empty(), empty(), scalar_arr(-2),
                      output, lam, empty()]
        return outs(requested, values + list(extra))

    def n_vars_of(v):
        a = num_arr(v)
        return int(a.size) if a is not None else 0

    def rows_of(v):
        a = num_arr(v)
        return int(a.shape[0]) if a is not None and a.ndim == 2 \
            and a.size else 0

    # --------------------------------------- options stripping
    def strip_options(v, allowed):
        """Options struct reduced to the fields a solver's own
        parser knows.  optimoptions structs carry every standard
        field; ga/simulannealbnd/patternsearch reject unknown
        fields even when empty, so their own documented options
        object died (D06-D08).  Canonical spelling wins over an
        alias when both are present."""
        if not isinstance(v, StructArray) or v.size != 1:
            return v
        canon = {a.lower(): a for a in allowed}
        keep = {}
        for f in v.fields:
            c = canon.get(f.lower())
            if c is not None and c == f:
                keep[c] = v.data[0][0][f]
        for f in v.fields:
            c = canon.get(f.lower())
            if c is not None and c not in keep:
                keep[c] = v.data[0][0][f]
        if not keep:
            return empty()
        return StructArray(list(keep), [[keep]])

    _GA_FIELDS = ("PopulationSize", "EliteCount",
                  "CrossoverFraction", "ParetoFraction",
                  "MaxGenerations", "MaxStallGenerations",
                  "FunctionTolerance", "Display", "HybridFcn",
                  "InitialPopulation", "Generations",
                  "StallGenLimit", "TolFun",
                  "InitialPopulationMatrix")
    _SA_FIELDS = ("InitialTemperature", "ReannealInterval",
                  "MaxIter", "TolFun", "MaxFunEvals", "Display",
                  "MaxIterations", "FunctionTolerance")
    _PS_FIELDS = ("MaxIter", "TolMesh", "InitialMeshSize",
                  "Display", "Algorithm", "FunValCheck", "TolX",
                  "TolFun", "MaxFunEvals", "MaxIterations",
                  "MeshTolerance")

    _ORIG = {}

    def orig(it, name, args, requested):
        return _ORIG["call_named"](it, name, args, requested)

    # -------------------------------------------------- D01
    def h_fminunc(it, a, requested):
        if len(a) < 2:
            return None
        x0 = num_arr(a[1])
        if x0 is None or x0.ndim != 2 or min(x0.shape) <= 1:
            return None  # vector x0: previous path
        if not np.all(np.isfinite(x0)):
            err("fminunc", "x0 باید متناهی باشد")
        shape = x0.shape
        opts = {}
        if len(a) >= 3 and isinstance(a[2], StructArray) \
                and a[2].size == 1:
            opts = {k.lower(): v for k, v in a[2].data[0][0].items()
                    if not is_empty(v)}
        extra = list(a[3:])

        def opt_num(keys, default):
            for k in keys:
                if k in opts:
                    v = num_arr(opts[k])
                    if v is not None and v.size == 1:
                        return float(v.ravel()[0])
            return default

        tolx = opt_num(("steptolerance", "tolx"), 1e-6)
        tolfun = opt_num(("functiontolerance", "tolfun"), 1e-6)
        maxiter = int(opt_num(("maxiterations", "maxiter"), 400))
        count = [0]

        def objective(v):
            count[0] += 1
            out = call_fun(it, a[0],
                           [v.reshape(shape, order="F")] + extra, 1)
            fa = num_arr(out)
            if fa is None or fa.size != 1:
                err("fminunc", "تابع هدف اسکالر حقیقی برمی‌گرداند")
            return float(fa.ravel()[0])

        from scipy import optimize as so
        res = so.minimize(objective, x0.ravel(order="F"),
                          method="BFGS",
                          options={"gtol": max(tolx, 1e-12),
                                   "maxiter": maxiter})
        x = res.x.reshape(shape, order="F")
        fval = float(res.fun)
        exitflag = 1 if res.success else 0
        grad = np.zeros(shape)
        hess = np.zeros((x0.size, x0.size))
        if requested >= 5:
            v0 = res.x
            h = 1e-6
            g = np.zeros(x0.size)
            for j in range(x0.size):
                vp = v0.copy(); vp[j] += h
                vm = v0.copy(); vm[j] -= h
                g[j] = (objective(vp) - objective(vm)) / (2 * h)
            grad = g.reshape(shape, order="F")
            if requested >= 6:
                for j in range(x0.size):
                    vp = v0.copy(); vp[j] += h
                    vm = v0.copy(); vm[j] -= h
                    gp = np.zeros(x0.size)
                    gm = np.zeros(x0.size)
                    for k in range(x0.size):
                        vpp = vp.copy(); vpp[k] += h
                        vpm = vp.copy(); vpm[k] -= h
                        gp[k] = (objective(vpp)
                                 - objective(vpm)) / (2 * h)
                        vmp = vm.copy(); vmp[k] += h
                        vmm = vm.copy(); vmm[k] -= h
                        gm[k] = (objective(vmp)
                                 - objective(vmm)) / (2 * h)
                    hess[:, j] = (gp - gm) / (2 * h)
                hess = 0.5 * (hess + hess.T)
        output = struct_of({
            "iterations": scalar_arr(getattr(res, "nit", 0)),
            "funcCount": scalar_arr(count[0]),
            "algorithm": "BFGS",
            "firstorderopt": scalar_arr(
                float(np.max(np.abs(res.jac)))
                if getattr(res, "jac", None) is not None else 0),
            "message": ("همگرا شد: بهینگی مرتبهٔ نخست برقرار است"
                        if exitflag == 1 else
                        "سقف تکرار یا ارزیابی تمام شد"),
            "stepsize": scalar_arr(0),
        })
        return outs(requested, [x, scalar_arr(fval),
                                scalar_arr(exitflag), output,
                                grad, hess])

    # --------------------------------------- D02/D12 fmincon
    def h_fmincon(it, a, requested):
        if len(a) >= 8:
            n = n_vars_of(a[1])
            if inconsistent(a[6], a[7], n):
                return inconsistent_outs(
                    "fmincon", requested, a[1],
                    rows_of(a[2]), rows_of(a[4]), n)
        out = orig(it, "fmincon", a, max(requested, 3))
        if isinstance(out, tuple) and len(out) >= 3:
            x = num_arr(out[0])
            e = num_arr(out[2])
            if x is not None and x.size and e is not None \
                    and e.size == 1 and float(e.ravel()[0]) > 0 \
                    and float(np.max(np.abs(x))) > 1e10:
                # D02: iterates diverged (x ~ 1e30 on a linear
                # objective); documented exitflag -3, problem
                # seems unbounded.
                values = list(out)
                values[2] = scalar_arr(-3)
                if len(values) >= 4 and isinstance(
                        values[3], StructArray) \
                        and values[3].size == 1:
                    values[3] = struct_copy(values[3], {
                        "message": "مسئله بی‌کران به نظر می‌رسد "
                                   "(problem seems unbounded)"})
                return outs(requested, values)
        return out

    # --------------------------------- D03/D04/D05/D12 linear
    def problem_struct(name, a):
        if len(a) == 1 and isinstance(a[0], StructArray) \
                and a[0].size == 1 and "solver" in a[0].fields:
            return a[0]
        return None

    def h_linprog(it, a, requested):
        p = problem_struct("linprog", a)
        if p is not None:
            d = dict(p.data[0][0])
            n = n_vars_of(d.get("f"))
            if inconsistent(d.get("lb"), d.get("ub"), n):
                return inconsistent_outs(
                    "linprog", requested, empty(),
                    rows_of(d.get("Aineq")),
                    rows_of(d.get("Aeq")), n)
            upd = {}
            for k in ("f", "Aineq", "Aeq"):
                if k in d:
                    upd[k] = densify(d[k])
            if n and is_empty(d.get("lb")):
                upd["lb"] = np.full((n, 1), -np.inf)
            if upd:
                return orig(it, "linprog",
                            [struct_copy(p, upd)], requested)
            return None
        a = [densify(v) for v in a]
        if len(a) == 9:
            a = a[:7] + [a[8]]  # D05: drop x0, keep options
        if len(a) >= 7:
            n = n_vars_of(a[0])
            if inconsistent(a[5], a[6], n):
                return inconsistent_outs(
                    "linprog", requested, empty(),
                    rows_of(a[1]), rows_of(a[3]), n)
            if n and is_empty(a[5]):
                a[5] = np.full((n, 1), -np.inf)  # D03
        return orig(it, "linprog", a, requested)

    def h_intlinprog(it, a, requested):
        a = [densify(v) for v in a]
        if len(a) >= 8:
            n = n_vars_of(a[0])
            if inconsistent(a[6], a[7], n):
                return inconsistent_outs(
                    "intlinprog", requested, empty(),
                    rows_of(a[2]), rows_of(a[4]), n)
            if n and is_empty(a[6]):
                a[6] = np.full((n, 1), -np.inf)  # D03
        return orig(it, "intlinprog", a, requested)

    def h_quadprog(it, a, requested):
        a = [densify(v) for v in a]
        if len(a) >= 8:
            _h = num_arr(a[0])
            n = n_vars_of(a[1]) or (
                int(_h.shape[0]) if _h is not None
                and _h.ndim == 2 else 0)
            if inconsistent(a[6], a[7], n):
                return inconsistent_outs(
                    "quadprog", requested, empty(),
                    rows_of(a[2]), rows_of(a[4]), n)
        return orig(it, "quadprog", a, requested)

    def h_lsqlin(it, a, requested):
        a = [densify(v) for v in a]
        if len(a) >= 8:
            n = 0
            c = num_arr(a[0])
            if c is not None and c.ndim == 2:
                n = c.shape[1]
            if inconsistent(a[6], a[7], n):
                return inconsistent_outs(
                    "lsqlin", requested, empty(),
                    rows_of(a[2]), rows_of(a[4]), n)
        return orig(it, "lsqlin", a, requested)

    def h_lsqnonlin(it, a, requested):
        if len(a) >= 4 and inconsistent(a[2], a[3],
                                         n_vars_of(a[1])):
            return inconsistent_outs(
                "lsqnonlin", requested, a[1], 0, 0,
                n_vars_of(a[1]))
        return None

    def h_lsqcurvefit(it, a, requested):
        if len(a) >= 6 and inconsistent(a[4], a[5],
                                         n_vars_of(a[1])):
            return inconsistent_outs(
                "lsqcurvefit", requested, a[1], 0, 0,
                n_vars_of(a[1]))
        return None

    def h_fminimax(it, a, requested):
        if len(a) >= 8 and inconsistent(a[6], a[7],
                                         n_vars_of(a[1])):
            return inconsistent_outs(
                "fminimax", requested, a[1],
                rows_of(a[2]), rows_of(a[4]), n_vars_of(a[1]))
        return None

    def h_fgoalattain(it, a, requested):
        if len(a) >= 10 and inconsistent(a[8], a[9],
                                          n_vars_of(a[1])):
            return inconsistent_outs(
                "fgoalattain", requested, a[1],
                rows_of(a[4]), rows_of(a[6]), n_vars_of(a[1]))
        return None

    # --------------------------------------------- D06-D09
    def h_ga(it, a, requested):
        a = list(a)
        if len(a) == 10 and isinstance(a[9], StructArray):
            # D06 documented form: options is the 10th argument;
            # IntCon, when present, sits between nonlcon and
            # options (11-argument form).
            a = a[:9] + [empty(), a[9]]
        if len(a) >= 11 and isinstance(a[10], StructArray):
            a[10] = strip_options(a[10], _GA_FIELDS)
        return orig(it, "ga", a, requested)

    def h_gamultiobj(it, a, requested):
        a = list(a)
        if len(a) == 9 and isinstance(a[8], StructArray):
            # D09: gamultiobj has no nonlcon argument; options
            # is the 9th argument.
            a = a[:8] + [empty(), a[8]]
        return orig(it, "gamultiobj", a, requested)

    def h_simulannealbnd(it, a, requested):
        a = list(a)
        if len(a) >= 5 and isinstance(a[4], StructArray):
            a[4] = strip_options(a[4], _SA_FIELDS)  # D07
        return orig(it, "simulannealbnd", a, requested)

    def h_patternsearch(it, a, requested):
        a = list(a)
        # غلام step1521: documented 9-argument form
        # patternsearch(fun,x0,A,b,Aeq,beq,lb,ub,nonlcon) has
        # no options argument; dispatch a real nonlcon to the
        # nonlcon solver (which already treats options as
        # optional) and drop an empty nonlcon, instead of
        # letting the phase-282 path read argument 9 as
        # options. A struct in position 9 stays the legacy
        # options form handled below.
        if len(a) == 9 and not isinstance(a[8], StructArray):
            if a[8] is None or is_empty(a[8]):
                a = a[:8]
            else:
                return patternsearch_nonlcon(
                    it, a, requested)
        if len(a) >= 10:
            nonlcon = a[8]
            options = a[9] if len(a) > 9 else None
            if nonlcon is None or is_empty(nonlcon):
                a = a[:8] + [options] + a[10:]  # D08
            else:
                return patternsearch_nonlcon(
                    it, a, requested)
        if len(a) >= 9 and isinstance(a[8], StructArray):
            a[8] = strip_options(a[8], _PS_FIELDS)
        return orig(it, "patternsearch", a, requested)

    def patternsearch_nonlcon(it, a, requested):
        """Documented patternsearch with a real nonlcon:
        patternsearch(fun,x0,A,b,Aeq,beq,lb,ub,nonlcon,options).
        Complete polling with mesh expansion/contraction, as in
        the previous path, plus nonlinear-constraint rejection."""
        fun, x0v = a[0], num_arr(a[1])
        if x0v is None or x0v.size == 0 or min(x0v.shape) != 1:
            err("patternsearch", "x0 بردار ناتهی است")
        shape = x0v.shape
        x = x0v.ravel().astype(float).copy()
        n = len(x)
        A = num_arr(a[2]) if not is_empty(a[2]) else None
        b = num_arr(a[3]).ravel() if not is_empty(a[3]) else None
        Aeq = num_arr(a[4]) if not is_empty(a[4]) else None
        beq = num_arr(a[5]).ravel() if not is_empty(a[5]) else None
        lb = bound_vec(a[6], n)
        ub = bound_vec(a[7], n)
        lb = np.full(n, -np.inf) if lb is None else lb
        ub = np.full(n, np.inf) if ub is None else ub
        if np.any(lb > ub):
            err("patternsearch", "lb از ub بزرگ‌تر است")
        opts = {}
        if len(a) > 9 and isinstance(a[9], StructArray) \
                and a[9].size == 1:
            opts = {k.lower(): v
                    for k, v in a[9].data[0][0].items()
                    if not is_empty(v)}

        def opt_num(keys, default):
            for k in keys:
                if k in opts:
                    v = num_arr(opts[k])
                    if v is not None and v.size == 1:
                        return float(v.ravel()[0])
            return default

        maxiter = int(opt_num(("maxiterations", "maxiter"),
                              1000 * n))
        tolmesh = opt_num(("meshtolerance", "tolmesh"), 1e-6)
        mesh = opt_num(("initialmeshsize",), 1.0)
        count = [0]

        def objective(v):
            count[0] += 1
            out = call_fun(it, fun, [v.reshape(shape)], 1)
            fa = num_arr(out)
            if fa is None or fa.size != 1:
                err("patternsearch",
                    "تابع هدف اسکالر حقیقی برمی‌گرداند")
            return float(fa.ravel()[0])

        def feasible(v):
            if np.any(v < lb - 1e-12) or np.any(v > ub + 1e-12):
                return False
            if A is not None and np.any(A @ v > b + 1e-10):
                return False
            if Aeq is not None and np.any(
                    np.abs(Aeq @ v - beq) > 1e-9):
                return False
            out = call_fun(it, a[8], [v.reshape(shape)], 2)
            if isinstance(out, tuple) and len(out) >= 2:
                c, ceq = out[0], out[1]
            else:
                c, ceq = out, empty()
            ca = num_arr(c)
            if ca is not None and ca.size and np.any(ca > 1e-10):
                return False
            ea = num_arr(ceq)
            if ea is not None and ea.size and np.any(
                    np.abs(ea) > 1e-9):
                return False
            return True

        if not feasible(x):
            err("patternsearch", "x0 شدنی نیست")
        fx = objective(x)
        exitflag = 0
        iters = 0
        for k in range(1, maxiter + 1):
            iters = k
            dirs = []
            for j in range(n):
                for sgn in (1.0, -1.0):
                    d = np.zeros(n); d[j] = sgn
                    dirs.append(d)
            for i in range(n):
                for j in range(i + 1, n):
                    for si in (1.0, -1.0):
                        for sj in (1.0, -1.0):
                            d = np.zeros(n)
                            d[i], d[j] = si, sj
                            dirs.append(d)
            best_x, best_f = None, fx
            for d in dirs:
                cand = np.minimum(np.maximum(x + mesh * d, lb), ub)
                if np.array_equal(cand, x) or not feasible(cand):
                    continue
                fc = objective(cand)
                if fc < best_f - 1e-14:
                    best_x, best_f = cand, fc
            if best_x is not None:
                x, fx = best_x, best_f
                mesh *= 2.0
            else:
                mesh *= 0.5
                if mesh < tolmesh:
                    exitflag = 1
                    break
        output = struct_of({
            "iterations": scalar_arr(iters),
            "funccount": scalar_arr(count[0]),
            "meshsize": scalar_arr(mesh),
            "message": ("اندازهٔ مش به تلرانس رسید"
                        if exitflag == 1 else
                        "سقف تکرار تمام شد"),
        })
        return outs(requested, [x.reshape(shape),
                                scalar_arr(fx),
                                scalar_arr(exitflag), output])

    # --------------------------------------------- D13-D15
    _NEW_OPTIONS = {
        "ga": ("UseVectorized", "EliteCount",
               "CrossoverFraction", "MutationFcn"),
        "intlinprog": ("IntegerTolerance",
                       "AbsoluteGapTolerance",
                       "RelativeGapTolerance", "CutGeneration",
                       "Heuristics", "LPPreprocess",
                       "RootLPAlgorithm", "BranchRule",
                       "NodeSelection"),
        "fmincon": ("HessianApproximation",),
        "fminunc": ("HessianApproximation",),
        # غلام step1515: documented particleswarm options the
        # solver now honours (span/points/weights/stall/limits)
        "particleswarm": ("UseVectorized", "InertiaRange",
                          "InitialSwarmSpan", "InitialPoints",
                          "SelfAdjustmentWeight",
                          "SocialAdjustmentWeight",
                          "MaxStallIterations", "ObjectiveLimit",
                          "MaxTime"),
        "patternsearch": ("UseVectorized", "PollMethod"),
        "simulannealbnd": ("InitialTemperature",
                           "ReannealInterval"),
    }
    _NEW_OPTION_ALL = {}
    for _solver, _names in _NEW_OPTIONS.items():
        for _nm in _names:
            _NEW_OPTION_ALL.setdefault(_nm.lower(), _nm)

    def validate_new_option(name, value):
        low = name.lower()
        if low == "usevectorized":
            a = arr(value)
            if a is None or a.size != 1:
                err("optimoptions",
                    "UseVectorized منطقی اسکالر است")
            return np.array([[bool(a.ravel()[0])]])
        if low in ("elitecount", "initialtemperature",
                   "reannealinterval"):
            a = num_arr(value)
            if a is None or a.size != 1 \
                    or not np.isfinite(a.ravel()[0]) \
                    or a.ravel()[0] < 0:
                err("optimoptions",
                    f"{name} عدد نامنفی است")
            return scalar_arr(a.ravel()[0])
        if low in ("crossoverfraction", "integertolerance",
                   "absolutegaptolerance",
                   "relativegaptolerance"):
            a = num_arr(value)
            if a is None or a.size != 1 \
                    or not np.isfinite(a.ravel()[0]) \
                    or a.ravel()[0] < 0:
                err("optimoptions", f"{name} عدد نامنفی است")
            if low == "crossoverfraction" \
                    and a.ravel()[0] > 1:
                err("optimoptions",
                    "CrossoverFraction میان 0 و 1 است")
            return scalar_arr(a.ravel()[0])
        if low == "inertiarange":
            a = num_arr(value)
            if a is None or a.size != 2 \
                    or not np.all(np.isfinite(a)):
                err("optimoptions",
                    "InertiaRange بردار دو عضوی متناهی است")
            return a.reshape(1, 2)
        # غلام step1515: particleswarm option validation
        if low == "initialswarmspan":
            a = num_arr(value)
            if a is None or a.size < 1 \
                    or not np.all(np.isfinite(a)) \
                    or np.any(a <= 0):
                err("optimoptions",
                    "InitialSwarmSpan اسکالر یا بردار مثبت است")
            return a.reshape(1, -1)
        if low == "initialpoints":
            a = num_arr(value)
            if a is None or a.ndim != 2 or a.size == 0 \
                    or not np.all(np.isfinite(a)):
                err("optimoptions",
                    "InitialPoints ماتریس متناهی است")
            return a
        if low in ("selfadjustmentweight",
                   "socialadjustmentweight", "maxtime"):
            a = num_arr(value)
            if a is None or a.size != 1 \
                    or np.isnan(a.ravel()[0]) \
                    or a.ravel()[0] < 0:
                err("optimoptions",
                    f"{name} عدد نامنفی است")
            return scalar_arr(a.ravel()[0])
        if low == "maxstalliterations":
            a = num_arr(value)
            if a is None or a.size != 1 \
                    or a.ravel()[0] != int(a.ravel()[0]) \
                    or a.ravel()[0] < 1:
                err("optimoptions",
                    "MaxStallIterations عدد صحیح مثبت است")
            return scalar_arr(a.ravel()[0])
        if low == "objectivelimit":
            a = num_arr(value)
            if a is None or a.size != 1 \
                    or np.isnan(a.ravel()[0]):
                err("optimoptions",
                    "ObjectiveLimit اسکالر است")
            return scalar_arr(a.ravel()[0])
        if low == "mutationfcn":
            if isinstance(value, CellArray) \
                    or hasattr(value, "name") \
                    or hasattr(value, "params") \
                    or text_of(value) is not None:
                return value
            err("optimoptions",
                "MutationFcn دستگیرهٔ تابع است")
        # enum-like string options
        t = text_of(value)
        if t is None or not t.strip():
            err("optimoptions", f"{name} رشته است")
        return t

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
        # optimoptions(solver, oldoptions, pairs...) form: the
        # old struct is not a pair name; leave it to the
        # previous path unless pairs follow it.
        pairs_at = 0
        if rest and isinstance(rest[0], StructArray):
            pairs_at = 1
        pairs = rest[pairs_at:]
        if len(pairs) % 2:
            return None  # previous path raises its error
        kept = []
        added = {}
        for i in range(0, len(pairs), 2):
            nm = text_of(pairs[i])
            if nm is None:
                return None
            key = nm.strip().lower()
            if solver == "fminbnd" and key == "algorithm":
                # D14: fminbnd has no Algorithm option.
                err("optimoptions",
                    "گزینهٔ 'Algorithm' برای حل‌گر 'fminbnd' "
                    "نیست؛ گزینه‌های fminbnd: Display و "
                    "FunValCheck و MaxFunEvals و MaxIterations "
                    "و OutputFcn و PlotFcn و TolX")
            canon = _NEW_OPTION_ALL.get(key)
            if canon is not None:
                if solver is not None and solver in _NEW_OPTIONS \
                        and canon not in _NEW_OPTIONS[solver]:
                    err("optimoptions",
                        f"گزینهٔ '{canon}' برای حل‌گر "
                        f"'{solver}' نیست")
                if solver is not None \
                        and solver not in _NEW_OPTIONS:
                    err("optimoptions",
                        f"گزینهٔ '{canon}' برای حل‌گر "
                        f"'{solver}' نیست")
                added[canon] = validate_new_option(
                    canon, pairs[i + 1])
            else:
                kept.extend([pairs[i], pairs[i + 1]])
        if not added:
            return None
        base = orig(it, "optimoptions",
                    [a[0]] + rest[:pairs_at] + kept, 1)
        if isinstance(base, tuple):
            base = base[0]
        return struct_copy(base, added)

    def h_optimset(it, a, requested):
        # D13 with parentheses already worked; bare form is in
        # the eval patch.  Delegate unchanged.
        return None

    # -------------------------------------------------- D17
    def h_fsolve(it, a, requested):
        if len(a) < 2:
            return None
        x0 = num_arr(a[1])
        if x0 is None or x0.size == 0 or x0.size > 50:
            return None
        out = orig(it, "fsolve", a, max(requested, 3))
        if not isinstance(out, tuple) or len(out) < 3:
            return out
        shape = x0.shape
        extra = list(a[3:]) if len(a) > 3 else []

        def residual(v):
            r = call_fun(it, a[0],
                         [v.reshape(shape, order="F")] + extra, 1)
            ra = num_arr(r)
            if ra is None:
                raise EvalError("fsolve: باقیمانده عددی نیست")
            return ra.ravel(order="F"), ra.shape

        try:
            x_cur = num_arr(out[0])
            if x_cur is None or x_cur.size != x0.size:
                return out
            f_cur, f_shape = residual(x_cur.ravel(order="F"))
            norm_cur = float(np.linalg.norm(f_cur))
            if not np.isfinite(norm_cur) or norm_cur <= 1e-10:
                return out
            from scipy import optimize as so
            best_v, best_f, best_norm = None, None, norm_cur
            for start in (x0.ravel(order="F"),
                          x_cur.ravel(order="F")):
                try:
                    r = so.least_squares(
                        lambda v: residual(v)[0], start,
                        method="lm" if len(f_cur) >= len(start)
                        else "trf",
                        xtol=1e-15, ftol=1e-15, gtol=1e-15,
                        max_nfev=2000)
                except Exception:
                    continue
                fn, _ = residual(r.x)
                nn = float(np.linalg.norm(fn))
                if nn < best_norm:
                    best_v, best_f, best_norm = r.x, fn, nn
            if best_v is None or best_norm >= norm_cur:
                return out
            values = list(out)
            values[0] = best_v.reshape(shape, order="F")
            values[1] = best_f.reshape(f_shape, order="F")
            if best_norm <= 1e-8:
                values[2] = scalar_arr(1)
            if len(values) >= 4 and isinstance(
                    values[3], StructArray) \
                    and values[3].size == 1:
                values[3] = struct_copy(values[3], {
                    "firstorderopt": scalar_arr(best_norm),
                    "message": "همگرا شد: باقیماندهٔ دستگاه "
                               "نزدیک صفر است"})
            if requested >= 5 and len(values) >= 5:
                jac = np.zeros((len(best_f), len(best_v)))
                h = 1e-7
                for j in range(len(best_v)):
                    vp = best_v.copy(); vp[j] += h
                    vm = best_v.copy(); vm[j] -= h
                    jac[:, j] = (residual(vp)[0]
                                 - residual(vm)[0]) / (2 * h)
                values[4] = jac
            return outs(requested, values)
        except EvalError:
            return out

    # -------------------------------------------------- D16
    def b_multistart(it, a):
        return orig(it, "MultiStart", list(a), 1)

    def b_globalsearch(it, a):
        return orig(it, "GlobalSearch", list(a), 1)

    def halton(index, base):
        f, r = 1.0, 0.0
        i = index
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
        if len(a) >= 3 and num_arr(a[2]) is not None \
                and num_arr(a[2]).size == 1 and not is_global:
            k = int(num_arr(a[2]).ravel()[0])
            if k < 1:
                err("run", "k شمار نقاط آغاز، عدد صحیح مثبت است")
            starts = start_points(x0, lb, ub, k)
        elif len(a) >= 3 and num_arr(a[2]) is not None \
                and num_arr(a[2]).size > 1:
            mat = num_arr(a[2])
            starts = [row.astype(float) for row in mat
                      if len(row) == n]
            if not starts:
                err("run", "نقاط آغاز ماتریس k×n است")
        elif is_global:
            # GlobalSearch approximation: Halton trial points,
            # objective-ranked, local runs from the best few
            # plus x0 (documented stage-one/stage-two shape,
            # capped trial count for speed).
            n_trial = 200
            if "NumTrialPoints" in solver_obj.data[0][0]:
                v = num_arr(
                    solver_obj.data[0][0]["NumTrialPoints"])
                if v is not None and v.size == 1:
                    n_trial = int(min(max(v.ravel()[0], 1), 1000))
            cand = start_points(x0, lb, ub, n_trial)
            scored = []
            for pt in cand:
                try:
                    fv = call_fun(it, pd.get("objective"),
                                  [pt.reshape(shape, order="F")],
                                  1)
                    fa = num_arr(fv)
                    scored.append((float(fa.ravel()[0])
                                   if fa is not None
                                   and fa.size == 1 else np.inf,
                                   pt))
                except EvalError:
                    scored.append((np.inf, pt))
            scored.sort(key=lambda t: t[0])
            starts = [x0] + [pt for _, pt in scored[:19]]
        else:
            starts = start_points(x0, lb, ub, 10)
        solutions = []
        func_count = 0
        for start in starts:
            pcopy = struct_copy(problem, {
                "x0": start.reshape(shape, order="F")})
            try:
                out = orig(it, solver, [pcopy], 3)
            except EvalError:
                continue
            if not isinstance(out, tuple) or len(out) < 3:
                continue
            xa, fa, ea = num_arr(out[0]), num_arr(out[1]), \
                num_arr(out[2])
            if xa is None or xa.size != n or fa is None \
                    or fa.size != 1 or ea is None or ea.size != 1:
                continue
            solutions.append({
                "x": xa.ravel(order="F"),
                "fval": float(fa.ravel()[0]),
                "exitflag": float(ea.ravel()[0]),
                "x0": start.copy(),
            })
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

    # --------------------------- optimvar / optimproblem
    class OptimExpr(np.ndarray):
        """Problem-based optimization expression.  The ndarray
        payload is zeros of the expression shape; the truth is
        the tree: ('var', name, lb, ub, type, shape),
        ('const', array), ('bin', op, l, r), ('un', op, x),
        ('transpose', x), ('call', name, args),
        ('index', x, (i, j))."""

        def __new__(cls, tree, shape):
            obj = np.zeros(shape, dtype=float).view(cls)
            obj._tree = tree
            return obj

        def __array_finalize__(self, obj):
            if obj is None:
                return
            self._tree = getattr(obj, "_tree", None)

    class OptimProblem(StructArray):
        pass

    def expr_shape(tree):
        kind = tree[0]
        if kind == "var":
            return tree[5]
        if kind == "const":
            return tree[1].shape
        if kind == "bin":
            op, ls, rs = tree[1], expr_shape(tree[2]), \
                expr_shape(tree[3])
            if op == "*" and ls[1] == rs[0] \
                    and ls != (1, 1) and rs != (1, 1):
                return (ls[0], rs[1])
            if op in ("/", "\\") and ls != (1, 1) \
                    and rs != (1, 1):
                return rs if op == "\\" else ls
            return (max(ls[0], rs[0]), max(ls[1], rs[1]))
        if kind == "un":
            return expr_shape(tree[2])
        if kind == "transpose":
            s = expr_shape(tree[1])
            return (s[1], s[0])
        if kind == "index":
            return tree[3]
        if kind == "call":
            name, args = tree[1], tree[2]
            if name in ("sum", "prod"):
                s = expr_shape(args[0])
                if len(args) >= 2:
                    d = args[1]
                    if d == "all":
                        return (1, 1)
                    return (1, s[1]) if d == 1 else (s[0], 1)
                if s[0] == 1:
                    return (1, 1)
                return (1, s[1])
            if name in ("norm", "max", "min") \
                    and len(args) == 1:
                return (1, 1)
            return expr_shape(args[0])
        return (1, 1)

    def make_expr(tree):
        return OptimExpr(tree, expr_shape(tree))

    def as_tree(v):
        if isinstance(v, OptimExpr):
            return v._tree
        a = num_arr(v)
        if a is None:
            return None
        return ("const", np.asarray(a, dtype=float))

    def eval_tree(tree, env):
        kind = tree[0]
        if kind == "var":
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
                    if v.shape[0] > 1 else np.array([[np.sum(v)]])
            if name == "prod":
                if len(args) >= 2 and args[1] == "all":
                    return np.array([[np.prod(v)]])
                if len(args) >= 2:
                    return np.prod(v, axis=args[1] - 1,
                                   keepdims=True)
                return np.prod(v, axis=0, keepdims=True) \
                    if v.shape[0] > 1 else np.array([[np.prod(v)]])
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
            err("solve", f"تابع '{name}' در عبارت مسئله‌محور "
                         "پشتیبانی نمی‌شود")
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
        err("solve", "عبارت مسئله‌محور ناشناخته است")

    def collect_vars(tree, found):
        kind = tree[0]
        if kind == "var":
            if tree[1] in found:
                old = found[tree[1]]
                if old[0] != tree[5]:
                    err("solve",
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

    def b_optimvar(it, a):
        if not a or text_of(a[0]) is None:
            err("optimvar",
                "optimvar('x') یا optimvar('x',n) یا "
                "optimvar('x',[m n],'LowerBound',lb)")
        name = text_of(a[0]).strip()
        rest = list(a[1:])
        shape = (1, 1)
        if rest and num_arr(rest[0]) is not None \
                and text_of(rest[0]) is None:
            dims = num_arr(rest[0]).ravel()
            if dims.size == 1:
                shape = (int(dims[0]), 1)
            elif dims.size == 2:
                shape = (int(dims[0]), int(dims[1]))
            else:
                err("optimvar", "ابعاد بردار یک یا دو عضوی است")
            if shape[0] < 1 or shape[1] < 1:
                err("optimvar", "ابعاد عدد صحیح مثبت است")
            rest = rest[1:]
        lb = np.full(shape, -np.inf)
        ub = np.full(shape, np.inf)
        vtype = "continuous"
        if len(rest) % 2:
            err("optimvar", "گزینه‌ها جفت نام-مقدارند")
        for i in range(0, len(rest), 2):
            key = text_of(rest[i])
            if key is None:
                err("optimvar", "نام گزینه رشته است")
            key = key.strip().lower()
            if key in ("lowerbound", "upperbound"):
                v = num_arr(rest[i + 1])
                if v is None:
                    err("optimvar", "کران عددی است")
                if v.size == 1:
                    v = np.full(shape, v.ravel()[0])
                elif v.shape != shape:
                    err("optimvar",
                        "کران اسکالر یا هم‌شکل متغیر است")
                if key == "lowerbound":
                    lb = np.asarray(v, dtype=float)
                else:
                    ub = np.asarray(v, dtype=float)
            elif key == "type":
                t = text_of(rest[i + 1])
                if t is None or t.strip().lower() not in (
                        "continuous", "integer"):
                    err("optimvar",
                        "Type یکی از 'continuous' و 'integer' "
                        "است")
                vtype = t.strip().lower()
            else:
                err("optimvar",
                    f"گزینهٔ ناشناخته '{rest[i]}'؛ LowerBound و "
                    "UpperBound و Type هست")
        if np.any(lb > ub):
            err("optimvar", "کران پایین از کران بالا بزرگ‌تر است")
        return make_expr(("var", name, lb, ub, vtype, shape))

    def b_optimproblem(it, a):
        # Step 1311 (fuzz1307 D02): the documented constructor
        # optimproblem(Name,Value) also takes 'Objective' and
        # 'Constraints' pairs, not only the property form.
        sense = "minimize"
        description = ""
        objective = empty()
        constraints = StructArray([], [[{}]])
        rest = list(a)
        if len(rest) % 2:
            err("optimproblem", "گزینه‌ها جفت نام-مقدارند")
        for i in range(0, len(rest), 2):
            key = text_of(rest[i])
            if key is None:
                err("optimproblem", "نام گزینه رشته است")
            key = key.strip().lower()
            if key == "objectivesense":
                t = text_of(rest[i + 1])
                if t is None or t.strip().lower() not in (
                        "minimize", "maximize"):
                    err("optimproblem",
                        "ObjectiveSense یکی از 'minimize' و "
                        "'maximize' است")
                sense = t.strip().lower()
            elif key == "description":
                t = text_of(rest[i + 1])
                description = t if t is not None else ""
            elif key == "objective":
                objective = rest[i + 1]
            elif key == "constraints":
                v = rest[i + 1]
                if isinstance(v, OptimExpr):
                    # a lone constraint expression; MATLAB
                    # stores Constraints as a struct of named
                    # constraints, as the property form does
                    constraints = StructArray(
                        ["c1"], [[{"c1": v}]])
                elif isinstance(v, StructArray) \
                        and v.size == 1:
                    constraints = v
                elif is_empty(v):
                    constraints = StructArray([], [[{}]])
                else:
                    err("optimproblem",
                        "Constraints عبارت قیدی optimvar یا "
                        "ساختار قیدهاست")
            else:
                err("optimproblem",
                    f"گزینهٔ ناشناخته '{rest[i]}'؛ Objective و "
                    "Constraints و ObjectiveSense و Description "
                    "هست")
        return OptimProblem(
            ["Objective", "Constraints", "ObjectiveSense",
             "Description"],
            [[{"Objective": objective,
               "Constraints": constraints,
               "ObjectiveSense": sense,
               "Description": description}]])

    def is_problem(v):
        # Field assignment copies a StructArray and drops the
        # OptimProblem subclass, so detect by fields.
        return isinstance(v, StructArray) and v.size == 1 \
            and {"Objective", "Constraints",
                 "ObjectiveSense"} <= set(v.fields)

    def h_solve(it, a, requested):
        if not a or not is_problem(a[0]):
            return None
        prob = a[0].data[0][0]
        objective = prob.get("Objective")
        if not isinstance(objective, OptimExpr):
            if num_arr(objective) is not None \
                    and num_arr(objective).size == 1:
                err("solve", "Objective ثابت است و متغیری "
                             "ندارد")
            err("solve", "نخست prob.Objective را با عبارت "
                         "optimvar بساز")
        sense = prob.get("ObjectiveSense") or "minimize"
        sign = -1.0 if str(sense).lower() == "maximize" else 1.0
        constraints = []
        cons = prob.get("Constraints")
        if isinstance(cons, StructArray) and cons.size == 1:
            for f in cons.fields:
                v = cons.data[0][0][f]
                if isinstance(v, OptimExpr):
                    constraints.append(v._tree)
                elif v is not None and not is_empty(v):
                    err("solve",
                        f"قید '{f}' عبارت optimvar نیست")
        found = collect_vars(objective._tree, {})
        for tree in constraints:
            collect_vars(tree, found)
        names = list(found)
        slices = {}
        lb_all, ub_all, integrality = [], [], []
        pos = 0
        for nm in names:
            shape, lb, ub, vtype = found[nm]
            size = shape[0] * shape[1]
            slices[nm] = (pos, pos + size, shape)
            pos += size
            lb_all.extend(lb.ravel(order="F"))
            ub_all.extend(ub.ravel(order="F"))
            integrality.extend(
                [1 if vtype == "integer" else 0] * size)
        lb_all = np.array(lb_all, dtype=float)
        ub_all = np.array(ub_all, dtype=float)
        x0 = np.clip(np.zeros(pos), lb_all, ub_all)
        finite = np.isfinite(lb_all) & np.isfinite(ub_all)
        x0[finite] = np.clip(x0[finite], lb_all[finite],
                             ub_all[finite])
        starts = [x0]
        for arg in a[1:]:
            if isinstance(arg, StructArray) and arg.size == 1 \
                    and "StartPointsToRun" not in arg.fields:
                d = arg.data[0][0]
                for nm in names:
                    if nm in d:
                        v = num_arr(d[nm])
                        if v is not None:
                            s, e, shape = slices[nm]
                            starts[0][s:e] = v.ravel(order="F")
            elif isinstance(arg, StructArray) \
                    and "StartPointsToRun" in arg.fields:
                starts = start_points(starts[0], lb_all, ub_all,
                                      20)
        starts[0] = np.clip(starts[0], lb_all, ub_all)

        def env_of(v):
            return {nm: v[slices[nm][0]:slices[nm][1]].reshape(
                slices[nm][2], order="F") for nm in names}

        def obj(v):
            val = eval_tree(objective._tree, env_of(v))
            if np.asarray(val).size != 1:
                err("solve", "Objective باید اسکالر باشد")
            return sign * float(np.asarray(val).ravel()[0])

        ineq, eq = [], []
        for tree in constraints:
            if tree[0] == "bin" and tree[1] in (
                    "<=", "<", ">=", ">", "=="):
                op = tree[1]
                if op == "==":
                    eq.append(tree)
                elif op in (">=", ">"):
                    ineq.append(("bin", "<=", tree[3], tree[2]))
                else:
                    ineq.append(tree)
            else:
                ineq.append(tree)

        def ineq_fun(v):
            if not ineq:
                return np.empty(0)
            return np.concatenate([
                np.asarray(eval_tree(t, env_of(v)),
                           dtype=float).ravel(order="F")
                for t in ineq])

        def eq_fun(v):
            if not eq:
                return np.empty(0)
            return np.concatenate([
                np.asarray(eval_tree(t, env_of(v)),
                           dtype=float).ravel(order="F")
                for t in eq])

        from scipy import optimize as so
        best = None
        for start in starts:
            if any(integrality):
                r = so.differential_evolution(
                    obj, list(zip(lb_all, ub_all)),
                    integrality=np.array(integrality),
                    constraints=[
                        so.NonlinearConstraint(
                            ineq_fun, -np.inf, 0),
                        so.NonlinearConstraint(eq_fun, 0, 0)]
                    if (ineq or eq) else (),
                    seed=0, polish=True, maxiter=200,
                    tol=1e-10)
                cand = (float(r.fun), r.x, bool(r.success))
            else:
                cons_list = []
                if ineq:
                    cons_list.append({
                        "type": "ineq",
                        "fun": lambda v: -ineq_fun(v)})
                if eq:
                    cons_list.append({"type": "eq",
                                      "fun": eq_fun})
                r = so.minimize(
                    obj, start, method="SLSQP",
                    bounds=list(zip(lb_all, ub_all)),
                    constraints=cons_list,
                    options={"ftol": 1e-14, "maxiter": 1000})
                cand = (float(r.fun), r.x, bool(r.success))
            viol = 0.0
            if ineq:
                viol = max(viol, float(np.max(ineq_fun(cand[1]))))
            if eq:
                viol = max(viol, float(np.max(
                    np.abs(eq_fun(cand[1])))))
            key = (viol > 1e-7, cand[0])
            if best is None or key < best[0]:
                best = (key, cand, viol)
        _, (fval_signed, x_best, success), viol = best
        exitflag = 1 if success and viol <= 1e-7 else \
            (-2 if viol > 1e-7 else 0)
        sol = {nm: x_best[slices[nm][0]:slices[nm][1]].reshape(
            slices[nm][2], order="F") for nm in names}
        output = struct_of({
            "solver": "SLSQP" if not any(integrality)
            else "differential_evolution",
            "message": ("حل شد" if exitflag == 1 else
                        "قیدها برآورده نشدند" if exitflag == -2
                        else "سقف تکرار تمام شد"),
            "constrviolation": scalar_arr(max(viol, 0.0)),
        })
        return outs(requested, [struct_of(sol),
                                scalar_arr(sign * fval_signed),
                                scalar_arr(exitflag), output])

    def h_expr_call(name):
        def run(it, a, requested):
            if not any(isinstance(v, OptimExpr) for v in a):
                return None
            if name in ("sum", "prod"):
                tree = as_tree(a[0])
                args = [tree]
                if len(a) >= 2:
                    t = text_of(a[1])
                    if t is not None and t.strip().lower() \
                            == "all":
                        args.append("all")
                    else:
                        d = num_arr(a[1])
                        if d is None or d.size != 1 \
                                or int(d.ravel()[0]) not in (1, 2):
                            err(name, "بعد 1 یا 2 یا 'all' است")
                        args.append(int(d.ravel()[0]))
                return make_expr(("call", name, args))
            if len(a) != 1:
                return None
            return make_expr(("call", name, [as_tree(a[0])]))
        return run

    def h_class(it, a, requested):
        if a and is_problem(a[0]):
            return "OptimizationProblem"
        if a and isinstance(a[0], OptimExpr):
            tree = a[0]._tree
            if tree[0] == "var":
                return "OptimizationVariable"
            if tree[0] == "bin" and tree[1] in (
                    "<=", ">=", "==", "<", ">"):
                return "OptimizationConstraint"
            return "OptimizationExpression"
        return None

    def h_isa(it, a, requested):
        if len(a) >= 2 and (isinstance(a[0], OptimExpr)
                            or is_problem(a[0])):
            t = text_of(a[1])
            if t is None:
                return None
            cls = h_class(it, a, 1)
            aliases = {
                "OptimizationVariable": ("optimvar",),
                "OptimizationProblem": ("optimproblem",),
                "OptimizationExpression": ("optimvar",),
                "OptimizationConstraint": ("optimconstr",),
            }
            hit = t.strip() == cls or t.strip() in aliases.get(
                cls, ())
            return np.array([[bool(hit)]])
        return None

    HANDLERS = {
        "fminunc": h_fminunc, "fmincon": h_fmincon,
        "linprog": h_linprog, "intlinprog": h_intlinprog,
        "quadprog": h_quadprog, "lsqlin": h_lsqlin,
        "lsqnonlin": h_lsqnonlin, "lsqcurvefit": h_lsqcurvefit,
        "fminimax": h_fminimax, "fgoalattain": h_fgoalattain,
        "ga": h_ga, "gamultiobj": h_gamultiobj,
        "simulannealbnd": h_simulannealbnd,
        "patternsearch": h_patternsearch,
        "optimoptions": h_optimoptions, "optimset": h_optimset,
        "fsolve": h_fsolve, "run": h_run, "solve": h_solve,
        "class": h_class, "isa": h_isa,
        "sum": h_expr_call("sum"), "prod": h_expr_call("prod"),
        "norm": h_expr_call("norm"), "sqrt": h_expr_call("sqrt"),
        "exp": h_expr_call("exp"), "log": h_expr_call("log"),
        "abs": h_expr_call("abs"),
    }
    _BARE = ("optimset", "MultiStart", "GlobalSearch",
             "multistart", "globalsearch", "optimproblem")

    def install_patches():
        if getattr(_mr, "_compat1124_installed", False):
            return
        _mr._compat1124_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named
        orig_eval = Interp.eval
        orig_eval_bin = Interp.eval_bin
        orig_eval_index = Interp.eval_index
        orig_field_value = Interp._field_value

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

        def eval_node(self, node):
            kind = node[0]
            if kind == "var" and node[1] in _BARE \
                    and node[1] not in self.env \
                    and guarded(self, node[1]):
                # bare form: o = optimset / ms = MultiStart /
                # prob = optimproblem is a no-argument call in
                # MATLAB, not a variable read (D13, D16).
                if node[1] == "optimproblem":
                    return b_optimproblem(self, [])
                return orig_call_named(self, node[1], [], 1)
            if kind == "un":
                raw = self.eval_child(node[2])
                if isinstance(raw, OptimExpr):
                    if node[1] == "~":
                        raise EvalError(
                            "~ روی عبارت مسئله‌محور کار نمی‌کند")
                    return make_expr(("un", node[1], raw._tree))
                return orig_eval(self, ("un", node[1],
                                        ("value", raw)))
            if kind in ("transpose", "ctranspose"):
                raw = self.eval_child(node[1])
                if isinstance(raw, OptimExpr):
                    return make_expr(("transpose", raw._tree))
                return orig_eval(self, (kind, ("value", raw)))
            return orig_eval(self, node)

        def eval_bin(self, op, ln, rn):
            if op in ("&&", "||"):
                return orig_eval_bin(self, op, ln, rn)
            lv = self.eval_child(ln)
            rv = self.eval_child(rn)
            if isinstance(lv, OptimExpr) \
                    or isinstance(rv, OptimExpr):
                lt, rt = as_tree(lv), as_tree(rv)
                if lt is None or rt is None:
                    raise EvalError(
                        f"عملگر {op} روی عبارت مسئله‌محور با "
                        "این عملوند کار نمی‌کند")
                return make_expr(("bin", op, lt, rt))
            return orig_eval_bin(self, op, ("value", lv),
                                 ("value", rv))

        def eval_index(self, arr, argnodes):
            if isinstance(arr, OptimExpr):
                if len(argnodes) == 1 \
                        and argnodes[0][0] == "colon":
                    return make_expr(
                        ("index", arr._tree, "colon",
                         (arr.size, 1)))
                args = self._eval_args(argnodes)
                idx = []
                for v in args:
                    av = num_arr(v)
                    if av is None or av.size != 1 \
                            or av.ravel()[0] != int(av.ravel()[0]):
                        raise EvalError(
                            "اندیس متغیر مسئله‌محور عدد صحیح "
                            "اسکالر است")
                    idx.append(int(av.ravel()[0]) - 1)
                if len(idx) == 1 and not 0 <= idx[0] < arr.size:
                    raise EvalError("اندیس بیرون از متغیر است")
                if len(idx) == 2 and not (
                        0 <= idx[0] < arr.shape[0]
                        and 0 <= idx[1] < arr.shape[1]):
                    raise EvalError("اندیس بیرون از متغیر است")
                if len(idx) > 2:
                    raise EvalError(
                        "اندیس متغیر مسئله‌محور یک یا دوتایی است")
                return make_expr(
                    ("index", arr._tree, tuple(idx), (1, 1)))
            return orig_eval_index(self, arr, argnodes)

        def field_value(self, base, name):
            if isinstance(base, OptimExpr) \
                    and base._tree[0] == "var":
                tree = base._tree
                attrs = {"Name": tree[1],
                         "LowerBound": tree[2],
                         "UpperBound": tree[3],
                         "Type": tree[4]}
                if name in attrs:
                    return attrs[name]
                raise EvalError(
                    f"optimvar ویژگی {name} ندارد؛ Name و "
                    "LowerBound و UpperBound و Type هست")
            return orig_field_value(self, base, name)

        Interp.call_named = call_named
        Interp.eval = eval_node
        Interp.eval_bin = eval_bin
        Interp.eval_index = eval_index
        Interp._field_value = field_value

    install_patches()

    entries = {
        "multistart": (b_multistart,
                       "ms = multistart() حل‌گر چندآغازه "
                       "(MultiStart)؛ [x,fval] = run(ms,problem,k)",
                       (-1, 1), CAT),
        "globalsearch": (b_globalsearch,
                         "gs = globalsearch() جست‌وجوی سراسری "
                         "(GlobalSearch)؛ [x,fval] = run(gs,problem)",
                         (-1, 1), CAT),
        "optimvar": (b_optimvar,
                     "x = optimvar('x','LowerBound',0) متغیر "
                     "مسئله‌محور؛ prob.Objective = (x-2)^2",
                     (-1, 1), CAT),
        "optimproblem": (b_optimproblem,
                         "prob = optimproblem مسئلهٔ "
                         "مسئله‌محور؛ sol = solve(prob,x0)",
                         (-1, 1), CAT),
    }
    
    _EXAMPLES = {
        'globalsearch': 'gs=globalsearch();',
        'multistart': 'ms=multistart();',
        'optimproblem': 'prob=optimproblem();',
        'optimvar': "x=optimvar('x','LowerBound',0);",
    }
    entries = {k: (v[0], v[1] + "\nمثال: " + _EXAMPLES[k], v[2], v[3])
               if k in _EXAMPLES else v
               for k, v in entries.items()}
    return entries
