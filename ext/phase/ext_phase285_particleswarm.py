"""Phase 285: particleswarm -- particle swarm optimization.

[x, fval, exitflag, output] = particleswarm(fun, nvars, lb, ub, opts)
minimizes fun over the box [lb, ub]; lb/ub may be omitted, [] or
+-Inf per component (documented unbounded form, step 1515), with
InitialSwarmSpan (default 2000) sizing the initial swarm on
unbounded components and InitialPoints warm-starting particles.
Standard PSO with inertia weight decreasing 0.9 -> 0.4 (or the
InertiaRange option, upper -> lower), cognitive/social coefficients
1.5/1.5 (SelfAdjustmentWeight/SocialAdjustmentWeight), velocity
clamping to the component width/span, positions clipped to finite
bounds only.  Draws come from the interpreter rng stream, so
rng(seed) reproduces a run; the legacy Seed option pins a private
stream instead.  opts (struct or name-value): SwarmSize,
MaxIterations, FunctionTolerance (default 1e-6), MaxStallIterations
(default 20), ObjectiveLimit, MaxTime, InitialSwarmSpan,
InitialPoints, InertiaRange, SelfAdjustmentWeight,
SocialAdjustmentWeight, plus legacy MaxIter/TolFun/Seed.
exitflag 1 = stall, 0 = MaxIterations, -3 = ObjectiveLimit,
-5 = MaxTime.
"""
import math
import time


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]

    def _empty(v):
        if isinstance(v, str):
            return False
        a = H["as_array"](v)
        return isinstance(a, np.ndarray) and a.size == 0

    def particleswarm(it, a):
        if len(a) < 2:
            raise EvalError(
                "particleswarm دست‌کم دو ورودی می‌خواهد: "
                "[x, fval] = particleswarm(fun, nvars, lb, ub)")
        fun = a[0]
        nf = float(H["scalar"](a[1]))
        if nf != int(nf) or nf < 1:
            raise EvalError(
                "particleswarm: nvars عدد صحیح مثبت است")
        n = int(nf)
        # غلام step1515: documented unbounded form — lb/ub may be
        # omitted, [] or +-Inf per component; only finite sides clip.
        lb = np.full(n, -np.inf)
        ub = np.full(n, np.inf)
        for idx, name in ((2, "lb"), (3, "ub")):
            if len(a) > idx and not _empty(a[idx]):
                arr = H["as_array"](a[idx])
                if not isinstance(arr, np.ndarray) \
                        or np.iscomplexobj(arr):
                    raise EvalError(
                        f"particleswarm: {name} بردار حقیقی است")
                v = np.asarray(arr, dtype=float).ravel()
                if len(v) == 1:
                    v = np.full(n, v[0])
                if len(v) != n:
                    raise EvalError(
                        f"particleswarm: {name} باید {n} مؤلفه باشد")
                if np.any(np.isnan(v)):
                    raise EvalError(
                        f"particleswarm: {name} NaN نمی‌پذیرد")
                if name == "lb":
                    lb = v
                else:
                    ub = v
        if np.any(lb > ub):
            raise EvalError("particleswarm: lb از ub بزرگ‌تر است")
        opts = {}
        rest = a[4:]
        if rest and isinstance(rest[0], StructArray):
            if len(rest) != 1 or rest[0].size != 1:
                raise EvalError("particleswarm: opts یک ساختار است")
            opts = {k.lower(): v
                    for k, v in rest[0].data[0][0].items()}
        elif rest:
            raw = H["name_value"](
                "particleswarm", rest,
                ["SwarmSize", "MaxIter", "Seed", "TolFun",
                 "MaxIterations", "FunctionTolerance",
                 "MaxStallIterations", "ObjectiveLimit", "MaxTime",
                 "InitialSwarmSpan", "InitialPoints",
                 "InertiaRange", "SelfAdjustmentWeight",
                 "SocialAdjustmentWeight"])
            opts = {k.lower(): v for k, v in raw.items()}
        opts = {k: v for k, v in opts.items()
                if not (isinstance(v, np.ndarray) and v.size == 0)}
        if "maxiterations" in opts:
            opts.setdefault("maxiter", opts.pop("maxiterations"))
        if "functiontolerance" in opts:
            opts.setdefault("tolfun", opts.pop("functiontolerance"))
        unknown = set(opts) - {
            "swarmsize", "maxiter", "seed", "tolfun", "display",
            "algorithm", "funvalcheck", "tolx", "maxfunevals",
            "maxstalliterations", "objectivelimit", "maxtime",
            "initialswarmspan", "initialpoints", "inertiarange",
            "selfadjustmentweight", "socialadjustmentweight"}
        if unknown:
            raise EvalError(
                "particleswarm: گزینهٔ ناشناخته: "
                + "، ".join(sorted(unknown)))
        swarm = max(10, min(100, 10 * n))
        if "swarmsize" in opts:
            sf = float(H["scalar"](opts["swarmsize"]))
            if sf != int(sf) or sf < 2:
                raise EvalError(
                    "particleswarm: SwarmSize عدد صحیح دست‌کم 2 است")
            swarm = int(sf)
        maxiter = 200 * n
        if "maxiter" in opts:
            mf = float(H["scalar"](opts["maxiter"]))
            if mf != int(mf) or mf < 1:
                raise EvalError(
                    "particleswarm: MaxIter عدد صحیح مثبت است")
            maxiter = int(mf)
        seed = None
        if "seed" in opts:
            sf = float(H["scalar"](opts["seed"]))
            if sf != int(sf) or sf < 0:
                raise EvalError(
                    "particleswarm: Seed عدد صحیح نامنفی است")
            seed = int(sf)
        # documented FunctionTolerance default 1e-6 (was 1e-10)
        tolfun = float(H["scalar"](opts["tolfun"])) \
            if "tolfun" in opts else 1e-6
        if tolfun <= 0:
            raise EvalError("particleswarm: TolFun مثبت است")
        # غلام step1515: documented tuning options, honoured below
        stall_max = 20
        if "maxstalliterations" in opts:
            sf = float(H["scalar"](opts["maxstalliterations"]))
            if sf != int(sf) or sf < 1:
                raise EvalError(
                    "particleswarm: MaxStallIterations عدد صحیح "
                    "مثبت است")
            stall_max = int(sf)
        obj_limit = float(H["scalar"](opts["objectivelimit"])) \
            if "objectivelimit" in opts else -np.inf
        max_time = float(H["scalar"](opts["maxtime"])) \
            if "maxtime" in opts else np.inf
        if max_time <= 0:
            raise EvalError("particleswarm: MaxTime مثبت است")
        span = np.full(n, 2000.0)
        if "initialswarmspan" in opts:
            arr = H["as_array"](opts["initialswarmspan"])
            if not isinstance(arr, np.ndarray) \
                    or np.iscomplexobj(arr):
                raise EvalError(
                    "particleswarm: InitialSwarmSpan بردار حقیقی "
                    "است")
            v = np.asarray(arr, dtype=float).ravel()
            if len(v) == 1:
                v = np.full(n, v[0])
            if len(v) != n or not np.all(np.isfinite(v)) \
                    or np.any(v <= 0):
                raise EvalError(
                    "particleswarm: InitialSwarmSpan مثبت و "
                    f"{n} مؤلفه‌ای (یا اسکالر) است")
            span = v
        inertia = (0.4, 0.9)
        if "inertiarange" in opts:
            arr = H["as_array"](opts["inertiarange"])
            v = np.asarray(arr, dtype=float).ravel() \
                if isinstance(arr, np.ndarray) else np.array([])
            if len(v) != 2 or not np.all(np.isfinite(v)) \
                    or v[0] > v[1]:
                raise EvalError(
                    "particleswarm: InertiaRange بردار دو عضوی "
                    "[min max] است")
            inertia = (float(v[0]), float(v[1]))
        c1 = float(H["scalar"](opts["selfadjustmentweight"])) \
            if "selfadjustmentweight" in opts else 1.5
        c2 = float(H["scalar"](opts["socialadjustmentweight"])) \
            if "socialadjustmentweight" in opts else 1.5
        if c1 < 0 or c2 < 0:
            raise EvalError(
                "particleswarm: وزن‌های تعدیل نامنفی‌اند")
        init_points = None
        if "initialpoints" in opts:
            arr = H["as_array"](opts["initialpoints"])
            if not isinstance(arr, np.ndarray) \
                    or np.iscomplexobj(arr) or arr.ndim != 2 \
                    or arr.shape[1] != n or arr.shape[0] < 1:
                raise EvalError(
                    "particleswarm: InitialPoints ماتریس "
                    f"m×{n} است")
            init_points = np.asarray(arr, dtype=float)
            if not np.all(np.isfinite(init_points)):
                raise EvalError(
                    "particleswarm: InitialPoints متناهی است")
            # documented: more initial rows than SwarmSize grows it
            swarm = max(swarm, init_points.shape[0])

        counter = [0]

        def f(v):
            counter[0] += 1
            if counter[0] > 1000000:
                raise EvalError(
                    "particleswarm: شمار ارزیابی تابع از حد گذشت")
            if isinstance(fun, str):
                out = it.call_named(fun, [v.reshape(-1, 1)], 1)
            else:
                try:
                    out = it.call_handle(fun, [v.reshape(-1, 1)], 1)
                except AttributeError:
                    raise EvalError(
                        "particleswarm: تابع دستگیرهٔ تابع (@f) است"
                    ) from None
            arr = H["as_array"](out)
            if not isinstance(arr, np.ndarray) or arr.size != 1 \
                    or np.iscomplexobj(arr):
                raise EvalError(
                    "particleswarm: تابع باید اسکالر حقیقی برگرداند")
            val = float(np.asarray(arr, dtype=float).ravel()[0])
            if math.isnan(val):
                raise EvalError("particleswarm: تابع NaN برگرداند")
            return val

        # غلام step1515: interpreter rng stream unless legacy Seed
        rng = np.random.default_rng(seed) if seed is not None \
            else getattr(it, "_rng", None) \
            or np.random.default_rng(0)
        # per-component initial interval: finite box, else span
        # around 0 / inward from the finite side
        lo = np.where(np.isfinite(lb), lb,
                      np.where(np.isfinite(ub), ub - span,
                               -span / 2))
        hi = np.where(np.isfinite(ub), ub,
                      np.where(np.isfinite(lb), lb + span,
                               span / 2))
        width = hi - lo
        X = lo + width * rng.random((swarm, n))
        if init_points is not None:
            m = init_points.shape[0]
            X[:m] = np.clip(init_points, lb, ub)
        V = width * (rng.random((swarm, n)) - 0.5)
        t0 = time.monotonic()
        F = np.array([f(X[i]) for i in range(swarm)])
        P = X.copy()
        Fp = F.copy()
        g = int(np.argmin(Fp))
        xbest, fbest = P[g].copy(), float(Fp[g])
        exitflag = 0
        iters = 0
        stall = 0
        if fbest <= obj_limit:
            exitflag = -3
        for k in range(1, maxiter + 1):
            if exitflag == -3:
                break
            iters = k
            w = inertia[1] - (inertia[1] - inertia[0]) \
                * (k - 1) / max(1, maxiter - 1)
            r1 = rng.random((swarm, n))
            r2 = rng.random((swarm, n))
            V = w * V + c1 * r1 * (P - X) \
                + c2 * r2 * (xbest - X)
            # غلام step1515: velocity clamp 0.2*width measured
            # far better on unbounded span (f 54.7 -> 0.38 on
            # sum((x-3).^2) seed 1) at no bounded-case cost
            V = np.clip(V, -0.2 * width, 0.2 * width)
            X = np.clip(X + V, lb, ub)
            F = np.array([f(X[i]) for i in range(swarm)])
            better = F < Fp
            P[better] = X[better]
            Fp[better] = F[better]
            g = int(np.argmin(Fp))
            if Fp[g] < fbest - tolfun * max(1.0, abs(fbest)):
                xbest, fbest = P[g].copy(), float(Fp[g])
                stall = 0
            else:
                if Fp[g] < fbest:
                    xbest, fbest = P[g].copy(), float(Fp[g])
                stall += 1
                if stall >= stall_max:
                    exitflag = 1
                    break
            if fbest <= obj_limit:
                exitflag = -3
                break
            if time.monotonic() - t0 > max_time:
                exitflag = -5
                break
        fields = ["iterations", "funcCount", "algorithm", "message"]
        row = {"iterations": np.array([[float(iters)]]),
               "funcCount": np.array([[float(counter[0])]]),
               "algorithm": "PSO (inertia 0.9->0.4, c1=c2=1.5)",
               "message": {1: "توقف: بهبود معنادار نماند",
                           -3: "به ObjectiveLimit رسید",
                           -5: "به MaxTime رسید"}.get(
                               exitflag, "به MaxIterations رسید")}
        output = StructArray(fields, [[row]])
        return H["multi_out"](it, [
            xbest.reshape(1, -1), np.array([[fbest]]),
            np.array([[float(exitflag)]]), output])

    return {"particleswarm": (
        particleswarm,
        "[x, fval, exitflag, output] = particleswarm(fun, nvars, "
        "lb, ub, opts)\n"
        "بهینه‌سازی ازدحام ذرات؛ lb/ub اختیاری‌اند و [] یا Inf "
        "یعنی بی‌کران (ازدحام آغازین با InitialSwarmSpan، پیش‌فرض "
        "2000). گزینه‌ها: SwarmSize، MaxIterations، "
        "FunctionTolerance، MaxStallIterations، ObjectiveLimit، "
        "MaxTime، InitialPoints، InertiaRange، "
        "SelfAdjustmentWeight، SocialAdjustmentWeight. قرعه از "
        "جریان rng است؛ rng(seed) اجرا را تکرار می‌کند. x سطر است.\n"
        "مثال: [x, fval] = particleswarm(@(x) sum((x-3).^2), 2);",
        (-1, 4), "گراف و بهینه‌سازی")}
