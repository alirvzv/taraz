# -*- coding: utf-8 -*-
"""Step 1342 (Lane 2, vertical toolbox depth): Global
Optimization Toolbox.  Probe before this module (34 documented
cases, tests/globalopt/test_vertical1342.py): 16/34 green.
ga/gamultiobj/particleswarm/simulannealbnd/patternsearch and
MultiStart/GlobalSearch run were already deep; the shallow end
was surrogateopt and paretosearch, whose owners ignored the
documented contract:

- D01 surrogateopt ignored options entirely: with
  MaxFunctionEvaluations=60 it still spent 2695 evaluations
  and returned exitflag 1.  Documented: the solver stops at
  the evaluation limit with exitflag 0, and the default limit
  is 100*nvars (the MathWorks examples show funccount 200 for
  two variables).  The budget is now a hard cap, spent exactly,
  with output.funccount honest.
- D02 surrogateopt ignored constraints whenever intcon was
  empty (the linear-constraint parse was nested under a
  nonempty intcon), errored on a nonempty intcon, and did not
  accept the documented structure-returning objective
  (Fval/Ineq fields), the problem-struct form, an empty
  objective (feasibility search), or the fifth output
  (trials).  output lacked constrviolation/ineq/elapsedtime/
  rngstate.  All are implemented here.
- D03 paretosearch ignored options (ParetoSetSize=10 returned
  100 points), reported averagedistance/spread/volume as
  literal zeros, and had no fifth output (residuals).  The set
  size is honoured, the three measures are computed from the
  returned front, and residuals are returned.
- D04 createOptimProblem rejected the documented solvers
  gamultiobj, paretosearch and surrogateopt.
- D05 both solvers sampled from a fixed seed (270) and ignored
  the user's rng stream; they now draw from it, so rng(k)
  reproduces a run and a different seed changes it.

mr.py is lane 1's file, so the fixes are a call_named wrapper
(the ext_statistics1312 pattern); no existing name is
redefined and no new builtin is registered.  Semantics from
the MathWorks documentation; no MATLAB code copied.  Octave
is absent on this VM, so the oracles are the documented
worked examples (six-hump camel -1.0316284, Rosenbrock in a
disk fval 0.11944) and closed-form optima.  No new dependency
beyond numpy and scipy (Nelder-Mead polish).
"""
import math
import time


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]

    import mr as _mr

    _ORIG = {}

    def delegate(it, name, args, requested):
        return _ORIG["call_named"](it, name, list(args), requested)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def is_empty(v):
        return isinstance(v, np.ndarray) and v.size == 0

    def num(v):
        if isinstance(v, np.ndarray) and v.dtype.kind in "fciub":
            if np.iscomplexobj(v) and np.any(v.imag != 0):
                return None
            return np.asarray(np.real(v), dtype=float)
        return None

    def empty():
        return np.empty((0, 0))

    def scalar(x):
        return np.array([[float(x)]])

    def struct_of(d):
        return StructArray(list(d), [[dict(d)]])

    def outs(requested, values):
        if requested <= 1:
            return values[0]
        return _mr.MultiOut(values[:requested])

    def opts_of(v):
        """Options struct -> {lowercase field: value}."""
        if isinstance(v, StructArray) and v.size == 1:
            return {k.lower(): val
                    for k, val in v.data[0][0].items()}
        return None

    def opt_num(opts, names, default=None):
        for nm in names:
            v = num(opts.get(nm)) if opts else None
            if v is not None and v.size == 1:
                return float(v.ravel()[0])
        return default

    def rng_state(it):
        try:
            out = delegate(it, "rng", [], 1)
            if isinstance(out, StructArray):
                return out
        except Exception:  # noqa: BLE001
            pass
        return struct_of({"Type": "twister", "Seed": empty(),
                          "State": empty()})

    def call_fun(it, name, fun, x_row, requested=1):
        if isinstance(fun, str):
            return it.call_named(fun, [x_row], requested)
        try:
            return it.call_handle(fun, [x_row], requested)
        except AttributeError:
            err(name, "تابع دستگیرهٔ تابع (@f) است")

    def vec(name, v, n=None):
        a = num(v)
        if a is None or a.size == 0:
            err(name, "بردار عددی ناتهی لازم است")
        a = a.ravel(order="F")
        if n is not None:
            if a.size == 1:
                a = np.full(n, a[0])
            elif a.size != n:
                err(name, f"بردار باید {n} مؤلفه باشد")
        return a.astype(float)

    def lin(name, A_v, b_v, n):
        """(A, b) pair or (None, None) when both empty."""
        if is_empty(A_v) and is_empty(b_v):
            return None, None
        A = num(A_v)
        b = num(b_v)
        if A is None or b is None or A.size == 0:
            err(name, "قید خطی A و b با هم می‌آیند")
        A = np.atleast_2d(A)
        if A.shape[1] != n:
            err(name, f"A باید {n} ستون داشته باشد")
        b = b.ravel(order="F")
        if b.size != A.shape[0]:
            err(name, "طول b با سطرهای A نمی‌خواند")
        return A, b

    def lin_viol(x, A, b, Aeq, beq):
        v = 0.0
        if A is not None:
            v = max(v, float(np.max(A @ x - b)))
        if Aeq is not None:
            v = max(v, float(np.max(np.abs(Aeq @ x - beq))))
        return v

    def project(x, A, b, Aeq, beq, lb, ub):
        """Alternating projections onto the linear constraints
        and the box; exact for the common active-set cases."""
        x = np.clip(x.copy(), lb, ub)
        for _ in range(200):
            before = x.copy()
            if Aeq is not None:
                r = Aeq @ x - beq
                x = x - Aeq.T @ np.linalg.lstsq(
                    Aeq @ Aeq.T, r, rcond=None)[0]
            if A is not None:
                for i in range(A.shape[0]):
                    ai = A[i]
                    d = float(ai @ x - b[i])
                    if d > 0:
                        x = x - ai * (d / float(ai @ ai))
            x = np.clip(x, lb, ub)
            if np.max(np.abs(x - before)) < 1e-13:
                break
        return x

    # ------------------------------------------------ surrogateopt
    def h_surrogateopt(it, a, requested):
        t0 = time.time()
        # ---- parse: problem struct or positional forms
        opts = {}
        if len(a) == 1 and isinstance(a[0], StructArray):
            d = a[0].data[0][0]
            solver = text_of(d.get("solver"))
            if solver is not None and solver.lower() != "surrogateopt":
                err("surrogateopt",
                    f"ساختار مسئلهٔ {solver} به surrogateopt نمی‌آید")
            fun = d.get("objective", empty())
            lb_v, ub_v = d.get("lb"), d.get("ub")
            intcon_v = d.get("intcon", empty())
            A_v, b_v = d.get("Aineq", empty()), d.get("bineq", empty())
            Aeq_v, beq_v = d.get("Aeq", empty()), d.get("beq", empty())
            o = opts_of(d.get("options"))
            if o:
                opts = o
        else:
            if len(a) < 3:
                err("surrogateopt",
                    "دست‌کم سه ورودی می‌خواهد: "
                    "[x,fval] = surrogateopt(fun,lb,ub)")
            fun, lb_v, ub_v = a[0], a[1], a[2]
            rest = list(a[3:])
            if rest and isinstance(rest[-1], StructArray):
                opts = opts_of(rest.pop()) or {}
            intcon_v = rest[0] if len(rest) > 0 else empty()
            A_v = rest[1] if len(rest) > 1 else empty()
            b_v = rest[2] if len(rest) > 2 else empty()
            Aeq_v = rest[3] if len(rest) > 3 else empty()
            beq_v = rest[4] if len(rest) > 4 else empty()
            if len(rest) > 5:
                err("surrogateopt", "ورودی اضافی")
        lb = vec("surrogateopt", lb_v)
        ub = vec("surrogateopt", ub_v, len(lb))
        n = len(lb)
        if not (np.all(np.isfinite(lb)) and np.all(np.isfinite(ub))):
            err("surrogateopt", "کران‌های متناهی lb و ub لازم است")
        if np.any(lb > ub):
            err("surrogateopt", "lb از ub بزرگ‌تر است")
        intcon = []
        if not is_empty(intcon_v):
            iv = vec("surrogateopt", intcon_v)
            for v in iv:
                if v != int(v) or not 1 <= v <= n:
                    err("surrogateopt",
                        "intcon اندیس صحیح یک‌مبنا در 1..nvars است")
                intcon.append(int(v) - 1)
            intcon = sorted(set(intcon))
        A, b = lin("surrogateopt", A_v, b_v, n)
        Aeq, beq = lin("surrogateopt", Aeq_v, beq_v, n)
        cap = opt_num(opts, ("maxfunctionevaluations",
                             "maxfunevals"), 100.0 * n)
        if cap is None or not np.isfinite(cap) or cap < 1:
            err("surrogateopt",
                "MaxFunctionEvaluations عدد صحیح مثبت است")
        cap = int(cap)
        ctol = opt_num(opts, ("constrainttolerance",), 1e-3)
        rng = it._rng

        trials_x, trials_f, trials_i = [], [], []
        count = [0]

        class _Budget(Exception):
            pass

        def evaluate(x):
            """One counted evaluation; returns (fval, ineq)."""
            if count[0] >= cap:
                raise _Budget
            x = np.clip(np.asarray(x, dtype=float), lb, ub)
            for i in intcon:
                x[i] = np.clip(round(x[i]), lb[i], ub[i])
            count[0] += 1
            if is_empty(fun):
                fval, ineq = 0.0, np.empty(0)
            else:
                out = call_fun(it, "surrogateopt", fun,
                               x.reshape(1, -1))
                if isinstance(out, StructArray) and out.size == 1:
                    d = out.data[0][0]
                    fv = num(d.get("Fval"))
                    if fv is None or fv.size != 1:
                        err("surrogateopt",
                            "ساختار خروجی تابع میدان Fval اسکالر دارد")
                    fval = float(fv.ravel()[0])
                    iv = num(d.get("Ineq"))
                    ineq = iv.ravel(order="F") if iv is not None \
                        else np.empty(0)
                else:
                    fv = num(out)
                    if fv is None or fv.size != 1:
                        err("surrogateopt",
                            "تابع اسکالر حقیقی یا ساختار "
                            "Fval/Ineq برمی‌گرداند")
                    fval, ineq = float(fv.ravel()[0]), np.empty(0)
            trials_x.append(x.copy())
            trials_f.append(fval)
            trials_i.append(ineq.copy())
            return fval, ineq

        def viol_of(x, ineq):
            v = lin_viol(x, A, b, Aeq, beq)
            if ineq.size:
                v = max(v, float(np.max(ineq)))
            return v

        def penalized(x):
            # repair linear constraints by projection before
            # evaluating, so the polish can travel along an
            # active boundary instead of stalling in a narrow
            # penalty valley; nonlinear Ineq keeps a penalty
            xp = project(np.clip(x, lb, ub), A, b, Aeq, beq,
                         lb, ub) \
                if (A is not None or Aeq is not None) \
                else np.clip(x, lb, ub)
            fval, ineq = evaluate(xp)
            v = max(0.0, float(np.max(ineq))) if ineq.size else 0.0
            return fval + 1e6 * v * v + 1e3 * v

        # ---- phase 1: Latin-hypercube samples (InitialPoints
        # first, counted against the budget like MATLAB)
        init = num(opts.get("initialpoints"))
        try:
            if init is not None and init.size:
                init = np.atleast_2d(init)
                if init.shape[1] != n:
                    err("surrogateopt",
                        "InitialPoints سطرهایی با nvars ستون دارد")
                for row in init:
                    evaluate(row)
            n_sample = min(cap, max(30, 15 * n))
            while count[0] < n_sample:
                m = min(n_sample - count[0], 64)
                cuts = (np.arange(m)[:, None]
                        + rng.random((m, n))) / m
                for j in range(n):
                    rng.shuffle(cuts[:, j])
                for row in lb + cuts * (ub - lb):
                    if count[0] >= n_sample:
                        break
                    evaluate(row)
            # ---- phase 2: Nelder-Mead polish from the best
            # sampled points, still inside the budget
            from scipy import optimize as _so
            order = sorted(
                range(len(trials_f)),
                key=lambda i: trials_f[i]
                + 1e6 * max(0.0, viol_of(trials_x[i],
                                         trials_i[i])) ** 2)
            starts = []
            for i in order:
                if all(np.max(np.abs(trials_x[i] - s)) > 0.05
                       for s in starts):
                    starts.append(trials_x[i])
                if len(starts) >= 5:
                    break
            for x0 in starts:
                if count[0] >= cap:
                    break
                if intcon and len(intcon) == n:
                    continue  # pure integer: phase 3 covers it
                try:
                    _so.minimize(
                        penalized, x0, method="Nelder-Mead",
                        options={"maxfev": cap - count[0],
                                 "xatol": 1e-11, "fatol": 1e-13})
                except _Budget:
                    break
            # ---- phase 3: spend any remaining budget exactly
            # (documented stopping is the evaluation limit):
            # local integer neighbourhood, then shrinking
            # random search around the incumbent.
            while count[0] < cap:
                bi = min(range(len(trials_f)),
                         key=lambda i: (
                             max(0.0, viol_of(trials_x[i],
                                              trials_i[i])
                                 - ctol),
                             trials_f[i]))
                best = trials_x[bi]
                moved = False
                if intcon:
                    for i in intcon:
                        for step in (1.0, -1.0):
                            if count[0] >= cap:
                                break
                            cand = best.copy()
                            cand[i] = np.clip(cand[i] + step,
                                              lb[i], ub[i])
                            if cand[i] == best[i]:
                                continue
                            evaluate(cand)
                            moved = True
                    if moved and count[0] < cap:
                        # re-check incumbent; loop again only if
                        # it changed, else fall through to random
                        bi2 = min(range(len(trials_f)),
                                  key=lambda i: trials_f[i])
                        if np.array_equal(trials_x[bi2], best):
                            moved = False
                if count[0] >= cap:
                    break
                if not moved:
                    # fresh-simplex restart from the incumbent
                    # (a converged simplex otherwise wastes the
                    # remaining budget), then random search
                    if not intcon or len(intcon) < n:
                        before = count[0]
                        simplex = [best] + [
                            best + np.eye(n)[j]
                            * 0.1 * (ub[j] - lb[j])
                            for j in range(n)]
                        try:
                            _so.minimize(
                                penalized, best,
                                method="Nelder-Mead",
                                options={
                                    "maxfev": cap - count[0],
                                    "xatol": 1e-11,
                                    "fatol": 1e-13,
                                    "initial_simplex":
                                        np.array(simplex)})
                        except _Budget:
                            break
                        if count[0] > before:
                            continue
                    scale = 0.05 * (ub - lb)
                    evaluate(best + rng.normal(0.0, 1.0, n) * scale)
        except _Budget:
            pass

        # ---- incumbent: best feasible, else least violation
        feas = [i for i in range(len(trials_f))
                if viol_of(trials_x[i], trials_i[i]) <= ctol]
        if feas:
            bi = min(feas, key=lambda i: trials_f[i])
            exitflag = 0
            message = ("surrogateopt stopped because it exceeded "
                       "the function evaluation limit set by "
                       "'options.MaxFunctionEvaluations'.")
        else:
            bi = min(range(len(trials_f)),
                     key=lambda i: (
                         viol_of(trials_x[i], trials_i[i]),
                         trials_f[i]))
            exitflag = -2
            message = ("surrogateopt stopped because no feasible "
                       "point was found.")
        x = trials_x[bi]
        # repair linear constraints exactly when it does not
        # move the point materially (boundary optima)
        if (A is not None or Aeq is not None) and \
                lin_viol(x, A, b, Aeq, beq) > 0:
            xp = project(x, A, b, Aeq, beq, lb, ub)
            if np.max(np.abs(xp - x)) < 1e-6:
                x = xp
        ineq = trials_i[bi]
        output = struct_of({
            "elapsedtime": scalar(time.time() - t0),
            "funccount": scalar(count[0]),
            "constrviolation": scalar(
                max(0.0, viol_of(x, ineq))),
            "ineq": ineq.reshape(1, -1) if ineq.size
                    else np.empty((1, 0)),
            "rngstate": rng_state(it),
            "message": message,
        })
        trials = struct_of({
            "X": np.array(trials_x),
            "Fval": np.array(trials_f).reshape(-1, 1),
            "Ineq": (np.array([np.pad(v, (0, max(
                (len(u) for u in trials_i), default=0)
                - len(v))) for v in trials_i])
                if any(v.size for v in trials_i)
                else np.empty((len(trials_f), 0))),
        })
        return outs(requested, [
            x.reshape(1, -1), scalar(trials_f[bi]),
            scalar(exitflag), output, trials])

    # ------------------------------------------------ paretosearch
    def h_paretosearch(it, a, requested):
        opts = {}
        if len(a) == 1 and isinstance(a[0], StructArray):
            d = a[0].data[0][0]
            solver = text_of(d.get("solver"))
            if solver is not None and solver.lower() != "paretosearch":
                err("paretosearch",
                    f"ساختار مسئلهٔ {solver} به paretosearch نمی‌آید")
            fun = d.get("objective")
            nv = num(d.get("nvars"))
            n = int(nv.ravel()[0]) if nv is not None and nv.size \
                else None
            A_v, b_v = d.get("Aineq", empty()), d.get("bineq", empty())
            Aeq_v, beq_v = d.get("Aeq", empty()), d.get("beq", empty())
            lb_v, ub_v = d.get("lb", empty()), d.get("ub", empty())
            nonlcon = d.get("nonlcon", empty())
            o = opts_of(d.get("options"))
            if o:
                opts = o
            if n is None:
                lb0 = num(lb_v)
                n = lb0.size if lb0 is not None else 0
        else:
            if len(a) < 2:
                err("paretosearch",
                    "دست‌کم دو ورودی می‌خواهد: "
                    "[x,fval] = paretosearch(fun,nvars,...)")
            fun = a[0]
            nv = vec("paretosearch", a[1], 1)
            n = int(nv[0])
            rest = list(a[2:])
            if rest and isinstance(rest[-1], StructArray) and \
                    len(rest) >= 7:
                opts = opts_of(rest.pop()) or {}
            while len(rest) < 7:
                rest.append(empty())
            A_v, b_v, Aeq_v, beq_v, lb_v, ub_v, nonlcon = rest[:7]
            if len(rest) > 7:
                err("paretosearch", "ورودی اضافی")
        if n < 1:
            err("paretosearch", "nvars عدد صحیح مثبت است")
        A, b = lin("paretosearch", A_v, b_v, n)
        Aeq, beq = lin("paretosearch", Aeq_v, beq_v, n)
        lb = vec("paretosearch", lb_v, n) \
            if not is_empty(lb_v) else np.full(n, -np.inf)
        ub = vec("paretosearch", ub_v, n) \
            if not is_empty(ub_v) else np.full(n, np.inf)
        if np.any(lb > ub):
            err("paretosearch", "lb از ub بزرگ‌تر است")
        # unbounded sides get a documented-style finite box
        lo = np.where(np.isfinite(lb), lb,
                      np.where(np.isfinite(ub), ub - 20.0, -10.0))
        hi = np.where(np.isfinite(ub), ub,
                      np.where(np.isfinite(lb), lb + 20.0, 10.0))
        set_size = opt_num(opts, ("paretosetsize",), 60.0)
        set_size = max(1, int(set_size))
        maxfev = opt_num(opts, ("maxfunctionevaluations",
                                "maxfunevals"), None)
        rng = it._rng
        total = max(6000, 3000 * n)
        if maxfev is not None and np.isfinite(maxfev):
            total = min(total, int(maxfev))
        cuts = (np.arange(total)[:, None]
                + rng.random((total, n))) / total
        for j in range(n):
            rng.shuffle(cuts[:, j])
        pts = lo + cuts * (hi - lo)
        keep, vals, counter = [], [], 0
        has_nonlcon = not is_empty(nonlcon)
        for x in pts:
            if lin_viol(x, A, b, Aeq, beq) > 1e-9:
                continue
            if has_nonlcon:
                out = call_fun(it, "paretosearch", nonlcon,
                               x.reshape(1, -1), requested=2)
                if isinstance(out, tuple):
                    c_v, ceq_v = out[0], out[1] if len(out) > 1 \
                        else empty()
                else:
                    c_v, ceq_v = out, empty()
                ceq = num(ceq_v)
                if ceq is not None and ceq.size and \
                        np.any(np.abs(ceq) > 1e-9):
                    continue
                c = num(c_v)
                if c is not None and c.size and \
                        np.any(c > 1e-9):
                    continue
            out = call_fun(it, "paretosearch", fun, x.reshape(1, -1))
            fv = num(out)
            if fv is None or fv.size == 0:
                err("paretosearch",
                    "تابع بردار هدف‌ها را برمی‌گرداند")
            counter += 1
            keep.append(x)
            vals.append(fv.ravel(order="F"))
        if not keep:
            output = struct_of({
                "iterations": scalar(0), "funccount": scalar(counter),
                "averagedistance": scalar(0), "spread": scalar(0),
                "volume": scalar(0), "maxconstraint": scalar(0),
                "message": "No feasible point found.",
                "rngstate": rng_state(it)})
            return outs(requested, [
                np.empty((0, n)), empty(), scalar(-2), output,
                struct_of({"Ineq": empty(), "Eq": empty(),
                           "Ineqnonlin": empty(),
                           "lb": empty(), "ub": empty()})])
        X = np.array(keep)
        V = np.array(vals)
        # nondominated filter (all objectives minimized)
        order = np.argsort(V[:, 0], kind="stable")
        X, V = X[order], V[order]
        front_x, front_v = [], []
        for x, v in zip(X, V):
            if front_v:
                F = np.array(front_v)
                if np.any(np.all(F <= v, axis=1)
                          & np.any(F < v, axis=1)):
                    continue
            front_x.append(x)
            front_v.append(v)
        X, V = np.array(front_x), np.array(front_v)
        if len(X) > set_size:
            idx = np.unique(np.linspace(
                0, len(X) - 1, set_size).round().astype(int))
            # fill any duplicates lost to rounding from the gaps
            if len(idx) < set_size:
                rest_idx = [i for i in range(len(X))
                            if i not in set(idx.tolist())]
                idx = np.sort(np.concatenate(
                    [idx, rest_idx[:set_size - len(idx)]]))
            X, V = X[idx], V[idx]
        # measures computed from the returned front
        if len(V) > 1:
            diffs = np.diff(V, axis=0)
            avgdist = float(np.mean(np.linalg.norm(diffs, axis=1)))
        else:
            avgdist = 0.0
        spread = float(np.linalg.norm(np.max(V, axis=0)
                                      - np.min(V, axis=0)))
        if V.shape[1] == 2 and len(V) > 1:
            # area between the front and its nadir corner
            nadir = np.max(V, axis=0)
            volume = float(np.sum(
                (nadir[1] - V[:-1, 1]) * np.diff(V[:, 0])))
        else:
            volume = float(np.prod(np.max(V, axis=0)
                                   - np.min(V, axis=0)))
        maxcon = 0.0
        for x in X:
            maxcon = max(maxcon, lin_viol(x, A, b, Aeq, beq))
        output = struct_of({
            "iterations": scalar(1), "funccount": scalar(counter),
            "averagedistance": scalar(avgdist),
            "spread": scalar(spread), "volume": scalar(volume),
            "maxconstraint": scalar(max(0.0, maxcon)),
            "message": ("Pareto set found that satisfies the "
                        "constraints."),
            "rngstate": rng_state(it)})
        residuals = struct_of({
            "Ineq": (X @ A.T - b) if A is not None else empty(),
            "Eq": (X @ Aeq.T - beq) if Aeq is not None else empty(),
            "Ineqnonlin": empty(),
            "lb": X - lb, "ub": ub - X})
        return outs(requested, [X, V, scalar(1), output, residuals])

    # ------------------------------------------------ createOptimProblem
    _COP_FIELDS = {
        "gamultiobj": ["fitnessfcn", "nvars", "Aineq", "bineq",
                       "Aeq", "beq", "lb", "ub", "nonlcon",
                       "options"],
        "paretosearch": ["objective", "nvars", "Aineq", "bineq",
                         "Aeq", "beq", "lb", "ub", "nonlcon",
                         "options"],
        "surrogateopt": ["objective", "lb", "ub", "intcon",
                         "Aineq", "bineq", "Aeq", "beq", "options"],
    }

    def h_create_optim_problem(it, a, requested):
        if not a:
            return None
        solver = text_of(a[0])
        if solver is None or solver.lower() not in _COP_FIELDS:
            return None  # owner handles the other solvers
        solver = solver.lower()
        rest = list(a[1:])
        if len(rest) % 2:
            err("createOptimProblem", "جفت‌های نام-مقدار می‌خواهد")
        fields = {"solver": solver}
        for f in _COP_FIELDS[solver]:
            fields[f] = empty()
        for i in range(0, len(rest), 2):
            name = text_of(rest[i])
            if name is None:
                err("createOptimProblem", "نام فیلد رشته است")
            match = [f for f in _COP_FIELDS[solver]
                     if f.lower() == name.lower()]
            if not match:
                err("createOptimProblem",
                    f"فیلد '{name}' برای {solver} نیست؛ فیلدها: "
                    + "، ".join(_COP_FIELDS[solver]))
            fields[match[0]] = rest[i + 1]
        return struct_of(fields)

    def h_gamultiobj_problem(it, a, requested):
        """gamultiobj(problem) for a createOptimProblem struct;
        every other form delegates untouched."""
        if len(a) != 1 or not isinstance(a[0], StructArray):
            return None
        d = a[0].data[0][0]
        solver = text_of(d.get("solver"))
        if solver is None or solver.lower() != "gamultiobj":
            return None
        args = [d.get("fitnessfcn"), d.get("nvars"),
                d.get("Aineq", empty()), d.get("bineq", empty()),
                d.get("Aeq", empty()), d.get("beq", empty()),
                d.get("lb", empty()), d.get("ub", empty()),
                d.get("nonlcon", empty())]
        o = d.get("options")
        if isinstance(o, StructArray):
            args.append(o)
        return delegate(it, "gamultiobj", args, requested)

    HANDLERS = {
        "surrogateopt": h_surrogateopt,
        "paretosearch": h_paretosearch,
        "createOptimProblem": h_create_optim_problem,
        "gamultiobj": h_gamultiobj_problem,
    }

    if not getattr(_mr, "_globalopt1342_installed", False):
        _mr._globalopt1342_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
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

    return {}
