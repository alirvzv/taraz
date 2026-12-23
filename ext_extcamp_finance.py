"""External campaign wave 2: Financial Toolbox cash-flow surface.

The documented pvvar/irr, amortize/payper and bndprice workflows
died on undefined functions while hand-written finance passed
9/9: the whole cash-flow surface was missing. Closed-form
annuity math, NPV/IRR root-finding, amortization schedule,
depreciation schedules and bond price/yield on coupon-date
arithmetic (30/360 accrued fraction). Witnesses: MathWorks
documented pvvar([-10000 2000 1500 3000 3800 5000], 0.08) =
1715.39, amortize 12%/360/100000 payment 1028.61, payper
11.75%/36/9000 payment 297.8553.
"""
import datetime
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]

    def err(msg):
        raise EvalError(msg)

    def num(name, v, what):
        a = H["as_array"](v)
        if isinstance(a, str) or a.size != 1 \
                or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(f"{name}: {what} عدد متناهی است")
        return float(a.ravel()[0])

    def vec(name, v, what):
        a = H["as_array"](v)
        if isinstance(a, str) or a.ndim != 2 \
                or min(a.shape) != 1 or a.size == 0 \
                or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(f"{name}: {what} بردار عددی ناتهی است")
        return a.ravel().astype(float)

    def scalar_out(x):
        return np.array([[float(x)]])

    # ------------------------------------------------ cash flows
    def pvvar(it, a):
        if len(a) != 2:
            err("pvvar دو ورودی می‌خواهد: pv = pvvar(cf, rate)")
        cf = vec("pvvar", a[0], "cf")
        r = num("pvvar", a[1], "rate")
        if r <= -1:
            err("pvvar: rate باید بزرگ‌تر از ‎-1 باشد")
        t = np.arange(len(cf))
        return scalar_out(np.sum(cf / (1 + r) ** t))

    def fvvar(it, a):
        if len(a) != 2:
            err("fvvar دو ورودی می‌خواهد: fv = fvvar(cf, rate)")
        cf = vec("fvvar", a[0], "cf")
        r = num("fvvar", a[1], "rate")
        if r <= -1:
            err("fvvar: rate باید بزرگ‌تر از ‎-1 باشد")
        t = np.arange(len(cf))
        return scalar_out(np.sum(cf * (1 + r) ** (len(cf) - 1 - t)))

    def _npv(cf, r):
        t = np.arange(len(cf))
        return float(np.sum(cf / (1 + r) ** t))

    def irr(it, a):
        if len(a) not in (1, 2):
            err("irr یک یا دو ورودی می‌خواهد: r = irr(cf, guess)")
        cf = vec("irr", a[0], "cf")
        if not (np.any(cf > 0) and np.any(cf < 0)):
            err("irr: جریان نقدی باید هم مثبت داشته باشد هم منفی")
        guess = num("irr", a[1], "guess") if len(a) == 2 else 0.1
        # scan for a sign change, then bisect; start near guess
        grid = np.concatenate(
            [np.linspace(-0.9999, 10, 4000), [guess]])
        vals = [_npv(cf, r) for r in grid]
        best = None
        for i in range(len(grid) - 1):
            if vals[i] == 0:
                return scalar_out(grid[i])
            if vals[i] * vals[i + 1] < 0:
                lo, hi = grid[i], grid[i + 1]
                flo = vals[i]
                for _ in range(200):
                    mid = 0.5 * (lo + hi)
                    fm = _npv(cf, mid)
                    if flo * fm <= 0:
                        hi = mid
                    else:
                        lo, flo = mid, fm
                root = 0.5 * (lo + hi)
                if best is None or abs(root - guess) < abs(
                        best - guess):
                    best = root
        if best is None:
            err("irr: ریشه‌ای برای NPV یافت نشد")
        return scalar_out(best)

    def mirr(it, a):
        if len(a) != 3:
            err("mirr سه ورودی می‌خواهد: "
                "r = mirr(cf, financeRate, reinvestRate)")
        cf = vec("mirr", a[0], "cf")
        fr = num("mirr", a[1], "financeRate")
        rr = num("mirr", a[2], "reinvestRate")
        n = len(cf) - 1
        if n < 1:
            err("mirr: دست‌کم دو جریان نقدی لازم است")
        t = np.arange(len(cf))
        pv_neg = np.sum(np.where(cf < 0, cf, 0) / (1 + fr) ** t)
        fv_pos = np.sum(np.where(cf > 0, cf, 0)
                        * (1 + rr) ** (n - t))
        if pv_neg >= 0 or fv_pos <= 0:
            err("mirr: جریان مثبت و منفی هر دو لازم‌اند")
        return scalar_out((fv_pos / -pv_neg) ** (1 / n) - 1)

    # ------------------------------------------------ annuities
    def _annuity_args(name, a, names):
        if not 3 <= len(a) <= 5:
            err(f"{name} سه تا پنج ورودی می‌خواهد: "
                f"{name}({', '.join(names)})")
        vals = [num(name, v, names[i]) for i, v in enumerate(a)]
        vals += [0.0] * (5 - len(vals))
        return vals

    def _pv_factor(r, n, due):
        if r == 0:
            return float(n)
        return (1 - (1 + r) ** -n) / r * (1 + r * due)

    def pvfix(it, a):
        r, n, pmt, fv, due = _annuity_args(
            "pvfix", a, ["rate", "nper", "payment", "fv", "due"])
        return scalar_out(pmt * _pv_factor(r, n, due)
                          + fv / (1 + r) ** n)

    def fvfix(it, a):
        r, n, pmt, pv, due = _annuity_args(
            "fvfix", a, ["rate", "nper", "payment", "pv", "due"])
        if r == 0:
            return scalar_out(pv + pmt * n)
        return scalar_out(
            pv * (1 + r) ** n
            + pmt * ((1 + r) ** n - 1) / r * (1 + r * due))

    def payper(it, a):
        r, n, pv, fv, due = _annuity_args(
            "payper", a, ["rate", "nper", "pv", "fv", "due"])
        if n <= 0:
            err("payper: nper مثبت است")
        return scalar_out(
            (pv - fv / (1 + r) ** n) / _pv_factor(r, n, due))

    def annurate(it, a):
        n, pmt, pv, fv, due = _annuity_args(
            "annurate", a, ["nper", "payment", "pv", "fv", "due"])
        lo, hi = -0.9999, 10.0

        def f(r):
            return pmt * _pv_factor(r, n, due) \
                + fv / (1 + r) ** n - pv

        flo, fhi = f(lo), f(hi)
        if flo * fhi > 0:
            err("annurate: نرخی یافت نشد")
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if flo * f(mid) <= 0:
                hi = mid
            else:
                lo, flo = mid, f(mid)
        return scalar_out(0.5 * (lo + hi))

    def annuterm(it, a):
        r, pmt, pv, fv, due = _annuity_args(
            "annuterm", a, ["rate", "payment", "pv", "fv", "due"])
        if r == 0:
            if pmt == 0:
                err("annuterm: payment صفر است")
            return scalar_out((pv - fv) / pmt)
        # pv = pmt*(1-(1+r)^-n)/r*(1+r*due) + fv*(1+r)^-n
        c = pmt * (1 + r * due) / r
        disc = (c - pv) / (c - fv)
        if disc <= 0:
            err("annuterm: دوره‌ای یافت نشد")
        return scalar_out(-math.log(disc) / math.log(1 + r))

    def amortize(it, a):
        r, n, pv, fv, due = _annuity_args(
            "amortize", a, ["rate", "nper", "pv", "fv", "due"])
        n = int(round(n))
        if n < 1:
            err("amortize: nper عدد صحیح مثبت است")
        pmt = float(payper(it, [np.array([[r]]),
                                np.array([[float(n)]]),
                                np.array([[pv]]),
                                np.array([[fv]]),
                                np.array([[due]])])[0, 0])
        principal = np.empty(n)
        interest = np.empty(n)
        balance = np.empty(n)
        bal = pv
        for k in range(n):
            interest[k] = 0.0 if (due and k == 0) else bal * r
            principal[k] = pmt - interest[k]
            bal -= principal[k]
            balance[k] = bal
        return H["multi_out"](it, [
            principal.reshape(-1, 1), interest.reshape(-1, 1),
            balance.reshape(-1, 1), scalar_out(pmt)])

    def effrr(it, a):
        if len(a) != 2:
            err("effrr دو ورودی می‌خواهد: r = effrr(nominal, m)")
        nom = num("effrr", a[0], "nominal")
        m = num("effrr", a[1], "m")
        if m < 1:
            err("effrr: m دست‌کم 1 است")
        return scalar_out((1 + nom / m) ** m - 1)

    def nomrr(it, a):
        if len(a) != 2:
            err("nomrr دو ورودی می‌خواهد: r = nomrr(effective, m)")
        eff = num("nomrr", a[0], "effective")
        m = num("nomrr", a[1], "m")
        if m < 1 or eff <= -1:
            err("nomrr: m دست‌کم 1 و effective بزرگ‌تر از ‎-1 است")
        return scalar_out(m * ((1 + eff) ** (1 / m) - 1))

    # ------------------------------------------------ depreciation
    def depstln(it, a):
        if len(a) != 3:
            err("depstln سه ورودی می‌خواهد: "
                "d = depstln(cost, salvage, life)")
        cost = num("depstln", a[0], "cost")
        salvage = num("depstln", a[1], "salvage")
        life = num("depstln", a[2], "life")
        if life <= 0:
            err("depstln: life مثبت است")
        return scalar_out((cost - salvage) / life)

    def depfixdb(it, a):
        if len(a) not in (3, 4):
            err("depfixdb سه یا چهار ورودی می‌خواهد: "
                "d = depfixdb(cost, salvage, life, period)")
        cost = num("depfixdb", a[0], "cost")
        salvage = num("depfixdb", a[1], "salvage")
        life = int(round(num("depfixdb", a[2], "life")))
        if cost <= 0 or salvage < 0 or life < 1:
            err("depfixdb: cost و life مثبت‌اند")
        rate = 1 - (salvage / cost) ** (1 / life) \
            if salvage > 0 else 1.0
        book = cost
        deps = []
        for _ in range(life):
            d = book * rate
            deps.append(d)
            book -= d
        if len(a) == 4:
            period = int(round(num("depfixdb", a[3], "period")))
            if not 1 <= period <= life:
                err("depfixdb: period در بازهٔ life است")
            return scalar_out(deps[period - 1])
        return np.array(deps).reshape(-1, 1)

    def depgendb(it, a):
        if len(a) not in (4, 5):
            err("depgendb چهار یا پنج ورودی می‌خواهد: "
                "d = depgendb(cost, salvage, life, period, rate)")
        cost = num("depgendb", a[0], "cost")
        salvage = num("depgendb", a[1], "salvage")
        life = num("depgendb", a[2], "life")
        period = int(round(num("depgendb", a[3], "period")))
        factor = num("depgendb", a[4], "rate") \
            if len(a) == 5 else 2.0
        if life <= 0 or period < 1:
            err("depgendb: life و period مثبت‌اند")
        rate = factor / life
        book = cost
        dep = 0.0
        for _ in range(period):
            dep = min(book * rate, book - salvage)
            dep = max(dep, 0.0)
            book -= dep
        return scalar_out(dep)

    def depsoyd(it, a):
        if len(a) != 3:
            err("depsoyd سه ورودی می‌خواهد: "
                "d = depsoyd(cost, salvage, life)")
        cost = num("depsoyd", a[0], "cost")
        salvage = num("depsoyd", a[1], "salvage")
        life = int(round(num("depsoyd", a[2], "life")))
        if life < 1:
            err("depsoyd: life عدد صحیح مثبت است")
        total = life * (life + 1) / 2
        deps = [(cost - salvage) * (life - k) / total
                for k in range(life)]
        return np.array(deps).reshape(-1, 1)

    # ------------------------------------------------ bonds
    def _date(name, v):
        if isinstance(v, str):
            for fmt in ("%d-%b-%Y", "%d-%B-%Y", "%Y-%m-%d",
                        "%m/%d/%Y", "%d/%m/%Y"):
                try:
                    return datetime.datetime.strptime(
                        v.strip(), fmt).date()
                except ValueError:
                    continue
            err(f"{name}: تاریخ خوانده نشد: {v!r}")
        serial = num(name, v, "date")
        # MATLAB datenum: days since 0000-01-01 (proleptic)
        return datetime.date(1, 1, 1) + datetime.timedelta(
            days=int(serial) - 1)

    def _add_months(d, months):
        y = d.year + (d.month - 1 + months) // 12
        m = (d.month - 1 + months) % 12 + 1
        day = min(d.day, [31, 29 if y % 4 == 0 and (
            y % 100 != 0 or y % 400 == 0) else 28, 31, 30, 31, 30,
            31, 31, 30, 31, 30, 31][m - 1])
        return datetime.date(y, m, day)

    def _days360(d1, d2):
        # US 30/360
        a, b = d1.day, d2.day
        if a == 31:
            a = 30
        if b == 31 and a >= 30:
            b = 30
        return (d2.year - d1.year) * 360 \
            + (d2.month - d1.month) * 30 + (b - a)

    def _bond(name, yld, coupon, settle, maturity, period,
              basis):
        if period not in (1, 2, 4, 12):
            err(f"{name}: period یکی از 1، 2، 4، 12 است")
        if maturity <= settle:
            err(f"{name}: سررسید پس از تسویه است")
        step = 12 // period
        dates = [maturity]
        while dates[-1] > settle:
            dates.append(_add_months(dates[-1], -step))
        prev_coupon = dates[-1]
        future = sorted(d for d in dates if d > settle)
        nxt = future[0]
        if basis == 0:
            frac_accrued = _days360(prev_coupon, settle) \
                / _days360(prev_coupon, nxt)
        else:
            frac_accrued = (settle - prev_coupon).days \
                / (nxt - prev_coupon).days
        w = 1 - frac_accrued
        c = 100 * coupon / period
        disc = 1 + yld / period
        price = sum(c / disc ** (k + w)
                    for k in range(len(future))) \
            + 100 / disc ** (len(future) - 1 + w)
        accrued = c * frac_accrued
        return price - accrued, accrued

    def _bond_args(name, a, first):
        if not 4 <= len(a) <= 7:
            err(f"{name} چهار تا هفت ورودی می‌خواهد")
        x = num(name, a[0], first)
        coupon = num(name, a[1], "couponRate")
        settle = _date(name, a[2])
        maturity = _date(name, a[3])
        period = int(round(num(name, a[4], "period"))) \
            if len(a) >= 5 else 2
        basis = int(round(num(name, a[5], "basis"))) \
            if len(a) >= 6 else 0
        return x, coupon, settle, maturity, period, basis

    def bndprice(it, a):
        yld, coupon, settle, maturity, period, basis = \
            _bond_args("bndprice", a, "yield")
        price, accrued = _bond("bndprice", yld, coupon, settle,
                               maturity, period, basis)
        return H["multi_out"](it, [scalar_out(price),
                                   scalar_out(accrued)])

    def bndyield(it, a):
        price, coupon, settle, maturity, period, basis = \
            _bond_args("bndyield", a, "price")
        lo, hi = -0.9, 10.0

        def f(y):
            return _bond("bndyield", y, coupon, settle, maturity,
                         period, basis)[0] - price

        flo = f(lo)
        if flo * f(hi) > 0:
            err("bndyield: بازدهی یافت نشد")
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if flo * f(mid) <= 0:
                hi = mid
            else:
                lo, flo = mid, f(mid)
        return scalar_out(0.5 * (lo + hi))

    cat = "اقتصاد مهندسی و مالی"
    return {
        "pvvar": (pvvar,
                  "pv = pvvar(cf, rate)\nارزش فعلی جریان نقدی cf "
                  "با نرخ rate؛ نخستین جریان در زمان صفر است.\n"
                  "مثال: pvvar([-10000 2000 1500 3000 3800 5000], "
                  "0.08)",
                  (-1, 1), cat),
        "fvvar": (fvvar,
                  "fv = fvvar(cf, rate)\nارزش آتی جریان نقدی cf "
                  "در پایان آخرین دوره.\nمثال: fv = fvvar([-10000 2000 1500 3000 3800 5000], 0.08)",
                  (-1, 1), cat),
        "pvfix": (pvfix,
                  "pv = pvfix(rate, nper, payment, fv, due)\n"
                  "ارزش فعلی پرداخت‌های ثابت.\n"
                  "مثال: pvfix(0.01, 360, 1028.61)",
                  (-1, 1), cat),
        "fvfix": (fvfix,
                  "fv = fvfix(rate, nper, payment, pv, due)\n"
                  "ارزش آتی پرداخت‌های ثابت.\n"
                  "مثال: fvfix(0.01, 12, 100)",
                  (-1, 1), cat),
        "payper": (payper,
                   "pmt = payper(rate, nper, pv, fv, due)\nقسط "
                   "ثابت وام.\nمثال: payper(0.1175/12, 36, 9000, "
                   "0, 0)",
                   (-1, 1), cat),
        "annurate": (annurate,
                     "r = annurate(nper, payment, pv, fv, due)\n"
                     "نرخ بهرهٔ اقساط ثابت.\n"
                     "مثال: annurate(36, 297.86, 9000)",
                     (-1, 1), cat),
        "annuterm": (annuterm,
                     "n = annuterm(rate, payment, pv, fv, due)\n"
                     "شمار دوره‌های اقساط ثابت.\n"
                     "مثال: annuterm(0.01, 1028.61, 100000)",
                     (-1, 1), cat),
        "amortize": (amortize,
                     "[Principal, Interest, Balance, Payment] = "
                     "amortize(rate, nper, pv, fv, due)\nجدول "
                     "استهلاک وام.\nمثال: amortize(0.12/12, 360, "
                     "100000)",
                     (-1, 4), cat),
        "effrr": (effrr,
                  "r = effrr(nominal, m)\nنرخ مؤثر سالانه از نرخ "
                  "اسمی با m ترکیب در سال.\n"
                  "مثال: effrr(0.12, 12)",
                  (-1, 1), cat),
        "nomrr": (nomrr,
                  "r = nomrr(effective, m)\nنرخ اسمی از نرخ مؤثر "
                  "سالانه.\nمثال: nomrr(0.1268, 12)",
                  (-1, 1), cat),
        "depstln": (depstln,
                    "d = depstln(cost, salvage, life)\nاستهلاک "
                    "خط مستقیم سالانه.\n"
                    "مثال: depstln(10000, 1000, 5)",
                    (-1, 1), cat),
        "depfixdb": (depfixdb,
                     "d = depfixdb(cost, salvage, life, period)\n"
                     "استهلاک ماندهٔ نزولی با نرخ ثابت؛ بی‌period "
                     "بردار همهٔ سال‌ها.\n"
                     "مثال: depfixdb(10000, 1000, 5)",
                     (-1, 1), cat),
        "depgendb": (depgendb,
                     "d = depgendb(cost, salvage, life, period, "
                     "rate)\nاستهلاک ماندهٔ نزولی عمومی (پیش‌فرض "
                     "نرخ 2، نزولی مضاعف).\n"
                     "مثال: depgendb(10000, 1000, 5, 1)",
                     (-1, 1), cat),
        "depsoyd": (depsoyd,
                    "d = depsoyd(cost, salvage, life)\nاستهلاک "
                    "مجموع ارقام سنوات، بردار سال‌ها.\n"
                    "مثال: depsoyd(10000, 1000, 5)",
                    (-1, 1), cat),
        "bndprice": (bndprice,
                     "[Price, AccruedInt] = bndprice(yield, "
                     "couponRate, settle, maturity, period, "
                     "basis)\nقیمت اوراق به ازای 100 ارزش اسمی.\n"
                     "مثال: bndprice(0.04, 0.05, '15-Jun-1997', "
                     "'15-Jun-2002', 2, 0)",
                     (-1, 2), cat),
        "bndyield": (bndyield,
                     "y = bndyield(price, couponRate, settle, "
                     "maturity, period, basis)\nبازده تا سررسید "
                     "اوراق.\nمثال: bndyield(104.49, 0.05, "
                     "'15-Jun-1997', '15-Jun-2002', 2, 0)",
                     (-1, 1), cat),
    }
