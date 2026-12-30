"""Step 1091 (IE depth): cutstock -- one-dimensional
cutting stock solved the Gilmore-Gomory way (1961/1963):
column generation on the pattern LP, pricing by exact
integer knapsack, then the integer optimum over the
generated pool with the LP bound as its optimality
certificate.

The course set holds lot sizing, facility location and
project crashing as phase builtins, but no cutting-stock
workflow: the defining lesson of this problem is that the
pattern set is far too large to write down in general, yet
the LP over ALL patterns is solvable by pricing one new
pattern at a time from the dual prices, and its bound is
so tight (the integrality gap is below one stock in
practice -- the MIRUP phenomenon) that the integer optimum
is usually the ceiling of the bound.  Shop-floor rules
(first-fit decreasing, rounding the LP plan up) pay whole
extra stocks for ignoring that structure.

Model: stock length L, item widths w_i, demands d_i, all
positive integers (scale the units if they are not: a
0.5 cm saw kerf on centimetre data is solved by doubling
every length and adding the kerf to each width and to L).
A pattern a is a count vector with w.a <= L; x_a stocks
are cut to pattern a; production sum_a a_i x_a must reach
d_i (overproduction allowed, it is scrap either way).
Minimise the number of stocks.

Method: restricted master LP over a pattern pool seeded
with the single-width patterns, solved with HiGHS through
scipy; dual prices pi_i of the demand constraints price a
new pattern by the unbounded integer knapsack
max pi.a subject to w.a <= L, solved exactly by DP over
capacity.  A pattern enters while its reduced cost
1 - pi.a is negative; when none does, the restricted
optimum is the LP optimum over every pattern, a valid
lower bound on any integer plan.  The integer optimum is
then solved over the pool by MILP (HiGHS); when it equals
ceil(bound) the bound itself certifies global optimality
and no ungenerated pattern can beat it.  When it does not
-- rare, and the interesting case -- every pattern is
enumerated (refused past a stated cap rather than
silently approximated) and the MILP is re-solved over the
full set, which is exact by construction.

Witness: samples/ie-course/cutstock1091_witness.py
re-derives every printed bound by LP over the fully
enumerated pattern set (no column generation), every
integer optimum by DP over capped demand states (no MILP,
no pool), reimplements the shop rules, and stresses this
solver on random small instances against both.
"""

_MAX_L = 200000
_MAX_PATTERNS = 60000
_EPS = 1e-9


def _price(L, w, pi):
    """Exact unbounded knapsack: max pi.a, w.a <= L.

    DP over capacity; ties keep the earlier width, so the
    returned pattern is deterministic."""
    best = [0.0] * (L + 1)
    choice = [-1] * (L + 1)
    for c in range(1, L + 1):
        b, bi = best[c - 1], -2
        for i, wi in enumerate(w):
            if wi <= c and best[c - wi] + pi[i] > b + 1e-12:
                b, bi = best[c - wi] + pi[i], i
        best[c], choice[c] = b, bi
    a = [0] * len(w)
    c = L
    while c > 0:
        i = choice[c]
        if i == -2:
            c -= 1
        elif i >= 0:
            a[i] += 1
            c -= w[i]
        else:
            break
    return tuple(a), best[L]


def _all_patterns(L, w):
    """Every feasible pattern, refused past the cap."""
    res = []
    m = len(w)

    def rec(i, rem, cur):
        if len(res) > _MAX_PATTERNS:
            raise ValueError(
                "pattern set exceeds %d; exact integer "
                "fallback refused" % _MAX_PATTERNS)
        if i == m:
            if any(cur):
                res.append(tuple(cur))
            return
        for k in range(rem // w[i] + 1):
            cur.append(k)
            rec(i + 1, rem - k * w[i], cur)
            cur.pop()

    rec(0, L, [])
    return res


def _milp_over(patterns, d):
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)
    A = np.array(patterns, dtype=float).T
    res = milp(np.ones(len(patterns)),
               integrality=np.ones(len(patterns)),
               constraints=LinearConstraint(
                   A, np.array(d, dtype=float), np.inf),
               bounds=Bounds(0, np.inf))
    if not res.success:
        raise ValueError("integer solve failed: %s"
                         % res.message)
    plan = [(patterns[j], int(round(res.x[j])))
            for j in range(len(patterns))
            if res.x[j] > 0.5]
    return int(round(res.fun)), plan


def solve_cutstock(L, w, d):
    """Exact cutting-stock optimum with LP bound.

    L, w, d: positive integers, w_i <= L, d_i >= 0 with at
    least one positive.  Returns a dict: bound (LP optimum
    over all patterns), opt (integer optimum), plan and
    lp_plan as [(pattern, x)] with x integer resp. float,
    duals pi, pool size, CG iterations, certified (opt ==
    ceil(bound), so the bound alone proves optimality)."""
    import math

    import numpy as np
    from scipy.optimize import linprog

    L = int(L)
    w = [int(x) for x in w]
    d = [int(x) for x in d]
    if L <= 0 or L > _MAX_L:
        raise ValueError("L must be in 1..%d" % _MAX_L)
    if not w or len(w) != len(d):
        raise ValueError("w and d must be nonempty and "
                         "the same length")
    if any(x <= 0 for x in w):
        raise ValueError("widths must be positive")
    if any(x > L for x in w):
        raise ValueError("a width exceeds the stock "
                         "length: infeasible")
    if any(x < 0 for x in d) or not any(d):
        raise ValueError("demands must be nonnegative "
                         "with at least one positive")
    m = len(w)
    pool = []
    for i in range(m):
        a = [0] * m
        a[i] = L // w[i]
        if tuple(a) not in pool:
            pool.append(tuple(a))
    iters = 0
    while True:
        iters += 1
        A = np.array(pool, dtype=float).T
        res = linprog(np.ones(len(pool)), A_ub=-A,
                      b_ub=-np.array(d, dtype=float),
                      bounds=(0, None), method="highs")
        if not res.success:
            raise ValueError("master LP failed: %s"
                             % res.message)
        pi = [-float(v) for v in res.ineqlin.marginals]
        a, val = _price(L, w, pi)
        if 1.0 - val >= -_EPS or a in pool:
            break
        pool.append(a)
    bound = float(res.fun)
    lp_plan = [(pool[j], float(res.x[j]))
               for j in range(len(pool)) if res.x[j] > 1e-9]
    opt, plan = _milp_over(pool, d)
    if opt != math.ceil(bound - 1e-9):
        opt, plan = _milp_over(_all_patterns(L, w), d)
    certified = opt == math.ceil(bound - 1e-9)
    plan.sort(key=lambda t: (-t[1], t[0]))
    lp_plan.sort(key=lambda t: (-t[1], t[0]))
    return {"bound": bound, "opt": opt, "plan": plan,
            "lp_plan": lp_plan, "duals": pi,
            "pool": len(pool), "iters": iters,
            "certified": certified}


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def as_ints(v, name):
        arr = H["as_array"](v)
        if isinstance(arr, str) \
                or not isinstance(arr, np.ndarray) \
                or np.iscomplexobj(arr) \
                or not np.all(np.isfinite(arr)):
            err("cutstock: %s بردار متناهی است" % name)
        flat = [float(x) for x in arr.ravel()]
        if any(abs(x - round(x)) > 1e-9 for x in flat):
            err("cutstock: %s صحیح است؛ واحدها را مقیاس "
                "کنید (مثلاً سانتی‌متر به میلی‌متر)" % name)
        return [int(round(x)) for x in flat]

    def cutstock_fn(it, a):
        if len(a) != 3:
            err("cutstock سه ورودی می‌خواهد: "
                "[bound, opt, plan, lpplan, duals, info] "
                "= cutstock(L, w, d)")
        Lv = as_ints(a[0], "L")
        if len(Lv) != 1:
            err("cutstock: L اسکالر است")
        w = as_ints(a[1], "w")
        d = as_ints(a[2], "d")
        try:
            r = solve_cutstock(Lv[0], w, d)
        except ValueError as exc:
            err("cutstock: %s" % exc)

        def rows(plan):
            if not plan:
                return np.zeros((0, len(w) + 1))
            return np.array(
                [[float(x)] + [float(c) for c in pat]
                 for pat, x in plan], dtype=float)

        return multi_out(it, [
            np.array([[r["bound"]]]),
            np.array([[float(r["opt"])]]),
            rows(r["plan"]),
            rows(r["lp_plan"]),
            np.array([r["duals"]], dtype=float),
            np.array([[float(r["pool"]),
                       float(r["iters"]),
                       1.0 if r["certified"] else 0.0]]),
        ])

    cat = "مهندسی صنایع"
    return {
        "cutstock": (cutstock_fn,
                     "[bound, opt, plan, lpplan, duals, "
                     "info] = cutstock(L, w, d)\n"
                     "برش انباری یک‌بعدی دقیق به روش "
                     "گیل‌مور–گوموری: تولید ستون روی "
                     "برنامهٔ خطی الگوها با قیمت‌گذاری "
                     "کوله‌پشتی دقیق، سپس بهینهٔ صحیح؛ "
                     "bound کران پایین LP روی همهٔ "
                     "الگوهاست و opt شمار کمینهٔ شاخه‌ها. "
                     "هر سطر plan و lpplan به صورت "
                     "[x a1 ... am] است (x شاخه با آن "
                     "الگو)، duals قیمت سایه‌ای هر عرض "
                     "به واحد شاخه و info = [pool iters "
                     "certified] است؛ certified یعنی opt "
                     "برابر سقف bound است و خود کران "
                     "بهینگی را ثابت می‌کند. L و w و d "
                     "صحیح‌اند؛ برای تیغهٔ اره واحدها را "
                     "مقیاس کنید و تیغه را به هر عرض و "
                     "به L بیفزایید.\n"
                     "مثال: [b, o, p] = cutstock(600, "
                     "[270 235 185], [6 20 19]);",
                     (-1, 6), cat),
    }
