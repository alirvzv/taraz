"""Plan-2 step 109: cash-flow price/yield and discount-security
price (cfprice/cfyield/prdisc/discrate).

All four were undefined (wave-2 external campaign backlog), so the
documented MathWorks cash-flow workflow died at the first call
although bndprice/bndyield existed.  Witnesses: the documented
cfprice example ([30 40 30] on 15-Jul-2004/05/06 at 5% from
01-Jul-2003, Basis 0 actual/actual, semiannual compounding by
default) and the documented discrate example (12-Jan-2000 to
25-Jun-2000, face 100, price 97.74, Basis 0 -> 0.0501).

Basis numbering is the Financial Toolbox one (0 actual/actual,
1 30/360 SIA, 2 actual/360, 3 actual/365, 4 30/360 BMA,
5 30/360 ISDA); bases 6-13 are named errors, never silently
approximated.  CompoundingFrequency defaults to 2 (semiannual),
1 for ISMA bases 8-12 in MATLAB, which are unsupported here.
"""
import calendar
import datetime
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]

    def err(msg):
        raise EvalError(msg)

    # ------------------------------------------------------ dates
    def datetime_array(v):
        """DateTimeArray carries datenum floats in .data rows."""
        if type(v).__name__ == "DateTimeArray":
            return np.array(v.data, dtype=float)
        return None

    def to_date(name, v):
        da = datetime_array(v)
        if da is not None:
            if da.size != 1 or not np.all(np.isfinite(da)):
                err(f"{name}: تاریخ datetime اسکالر متناهی است")
            return datetime.date.fromordinal(int(da.ravel()[0]) - 366)
        t = H["text_of"](v)
        if t is not None:
            for fmt in ("%d-%b-%Y", "%d-%B-%Y", "%Y-%m-%d",
                        "%m/%d/%Y", "%d/%m/%Y", "%d-%b-%y"):
                try:
                    return datetime.datetime.strptime(
                        t.strip(), fmt).date()
                except ValueError:
                    continue
            err(f"{name}: تاریخ خوانده نشد: {t!r}")
        a = H["as_array"](v)
        if isinstance(a, str) or a.size != 1 \
                or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(f"{name}: تاریخ datenum یا متن یا datetime است")
        # MATLAB datenum: day 1 is 0000-01-01 proleptic, so the
        # ordinal (0001-01-01 = 1) is datenum - 366.
        return datetime.date.fromordinal(int(a.ravel()[0]) - 366)

    def date_matrix(name, v, shape):
        """CFlowDates as a list of rows of date-or-None (NaN pad)."""
        t = H["text_of"](v)
        if t is not None:
            rows = [[to_date(name, v)]]
        else:
            a = datetime_array(v)
            if a is None:
                a = H["as_array"](v)
            if isinstance(a, str) or a.ndim != 2 \
                    or np.iscomplexobj(a):
                err(f"{name}: ماتریس تاریخ‌های جریان نقدی "
                    "datenum است (NaN برای خانهٔ خالی)")
            rows = [[None if math.isnan(x) else
                     datetime.date.fromordinal(int(x) - 366)
                     for x in row] for row in a]
        if len(rows) != shape[0] or len(rows[0]) != shape[1]:
            err(f"{name}: اندازهٔ تاریخ‌ها {len(rows)}x"
                f"{len(rows[0])} با اندازهٔ مبلغ‌ها "
                f"{shape[0]}x{shape[1]} نمی‌خواند")
        return rows

    def date_vector(name, v, n, what):
        """Settle/Maturity: scalar broadcast or n-vector of dates."""
        t = H["text_of"](v)
        if t is not None:
            return [to_date(name, v)] * n
        a = datetime_array(v)
        if a is None:
            a = H["as_array"](v)
        if isinstance(a, str) or a.ndim != 2 \
                or np.iscomplexobj(a):
            err(f"{name}: {what} تاریخ اسکالر یا بردار {n}تایی است")
        if a.size == 1:
            return [to_date(name, v)] * n
        if a.size != n or min(a.shape) != 1:
            err(f"{name}: {what} باید اسکالر یا بردار {n}تایی باشد")
        return [datetime.date.fromordinal(int(x) - 366)
                for x in a.ravel()]

    def num_vector(name, v, n, what):
        a = H["as_array"](v)
        if isinstance(a, str) or a.ndim != 2 \
                or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(f"{name}: {what} عدد متناهی است")
        if a.size == 1:
            return [float(a.ravel()[0])] * n
        if a.size != n or min(a.shape) != 1:
            err(f"{name}: {what} باید اسکالر یا بردار {n}تایی باشد")
        return [float(x) for x in a.ravel()]

    # -------------------------------------------------- day count
    def yearfrac(name, d1, d2, basis):
        if basis == 0:      # actual/actual (ISDA)
            if d2 < d1:
                return -yearfrac(name, d2, d1, basis)
            total, cur = 0.0, d1
            while cur < d2:
                nxt = min(datetime.date(cur.year + 1, 1, 1), d2)
                total += (nxt - cur).days / (
                    366 if calendar.isleap(cur.year) else 365)
                cur = nxt
            return total
        if basis == 2:      # actual/360
            return (d2 - d1).days / 360.0
        if basis == 3:      # actual/365
            return (d2 - d1).days / 365.0
        if basis in (1, 4):  # 30/360 SIA / BMA (US rule)
            a, b = d1.day, d2.day
            if a == 31:
                a = 30
            if b == 31 and a >= 30:
                b = 30
            return ((d2.year - d1.year) * 360
                    + (d2.month - d1.month) * 30 + (b - a)) / 360.0
        if basis == 5:      # 30/360 ISDA (30E/360)
            a, b = min(d1.day, 30), min(d2.day, 30)
            return ((d2.year - d1.year) * 360
                    + (d2.month - d1.month) * 30 + (b - a)) / 360.0
        err(f"{name}: Basis {basis} پشتیبانی نمی‌شود؛ "
            "0 تا 5 پذیرفته است (0 واقعی/واقعی، 1 و 4 و 5 "
            "روش 30/360، 2 واقعی/360، 3 واقعی/365)")

    def basis_of(name, v):
        b = int(round(H["scalar"](v)))
        if b != H["scalar"](v) or not 0 <= b <= 13:
            err(f"{name}: Basis عدد صحیح 0 تا 13 است")
        if b > 5:
            err(f"{name}: Basis {b} پشتیبانی نمی‌شود؛ "
                "0 تا 5 پذیرفته است")
        return b

    # ------------------------------------------------ cash flows
    def cf_args(name, a, middle):
        if len(a) < 4:
            err(f"{name} چهار ورودی می‌خواهد: {name}(CFlowAmounts, "
                f"CFlowDates, {middle}, Settle)")
        amt = H["as_array"](a[0])
        if isinstance(amt, str) or amt.ndim != 2 or amt.size == 0 \
                or np.iscomplexobj(amt):
            err(f"{name}: CFlowAmounts ماتریس مبلغ‌هاست "
                "(هر سطر یک ابزار، NaN خانهٔ خالی)")
        amt = amt.astype(float)
        dates = date_matrix(name, a[1], amt.shape)
        n = amt.shape[0]
        mid = num_vector(name, a[2], n, middle)
        settle = date_vector(name, a[3], n, "Settle")
        opts = H["name_value"](name, list(a[4:]),
                               ["Basis", "CompoundingFrequency"])
        basis = basis_of(name, opts["Basis"]) \
            if "Basis" in opts else 0
        freq = 2
        if "CompoundingFrequency" in opts:
            f = H["scalar"](opts["CompoundingFrequency"])
            if f not in (1, 2, 3, 4, 6, 12, 365):
                err(f"{name}: CompoundingFrequency یکی از "
                    "1، 2، 3، 4، 6، 12، 365 است")
            freq = int(f)
        rows = []
        for i in range(n):
            flows = []
            for cf, d in zip(amt[i], dates[i]):
                if math.isnan(cf) or d is None:
                    continue
                if d < settle[i]:
                    err(f"{name}: تاریخ جریان نقدی سطر {i + 1} "
                        "پیش از Settle است")
                flows.append((cf, yearfrac(name, settle[i], d,
                                            basis)))
            if not flows:
                err(f"{name}: سطر {i + 1} هیچ جریان نقدی ندارد")
            rows.append(flows)
        return rows, mid, freq

    def price_of(flows, y, freq):
        return sum(cf / (1 + y / freq) ** (freq * t)
                   for cf, t in flows)

    def cfprice(it, a):
        rows, yields, freq = cf_args("cfprice", a, "Yield")
        out = []
        for y, flows in zip(yields, rows):
            if y <= -freq:
                err("cfprice: Yield باید بزرگ‌تر از "
                    "-CompoundingFrequency باشد")
            out.append([price_of(flows, y, freq)])
        return np.array(out, dtype=float)

    def cfyield(it, a):
        rows, prices, freq = cf_args("cfyield", a, "Price")
        out = []
        for price, flows in zip(prices, rows):
            def f(y):
                return price_of(flows, y, freq) - price
            # scan from just above -freq upward for a sign change
            grid = [-freq + 1e-9, -0.99 * freq, -0.9 * freq,
                    -0.5 * freq, -0.1, 0.0, 0.01, 0.05, 0.1, 0.25,
                    0.5, 1.0, 2.0, 5.0, 10.0, 100.0]
            grid = sorted(set(g for g in grid if g > -freq))
            root = None
            prev_y, prev_f = grid[0], f(grid[0])
            if prev_f == 0:
                root = prev_y
            for y in grid[1:]:
                fy = f(y)
                if fy == 0:
                    root = y
                    break
                if prev_f * fy < 0:
                    lo, hi, flo = prev_y, y, prev_f
                    for _ in range(200):
                        mid = 0.5 * (lo + hi)
                        fm = f(mid)
                        if flo * fm <= 0:
                            hi = mid
                        else:
                            lo, flo = mid, fm
                    root = 0.5 * (lo + hi)
                    break
                prev_y, prev_f = y, fy
            if root is None:
                err("cfyield: بازدهی برای این قیمت یافت نشد")
            out.append([root])
        return np.array(out, dtype=float)

    # ------------------------------------------- discount security
    def disc_args(name, a, last):
        if not 4 <= len(a) <= 5:
            err(f"{name} چهار یا پنج ورودی می‌خواهد: "
                f"{name}(Settle, Maturity, Face, {last}, Basis)")
        # instrument count from the widest vector input
        n = 1
        for v in (a[0], a[1], a[2], a[3]):
            if H["text_of"](v) is None:
                av = datetime_array(v)
                if av is None:
                    av = H["as_array"](v)
                if not isinstance(av, str) and av.ndim == 2:
                    n = max(n, av.size)
        settle = date_vector(name, a[0], n, "Settle")
        maturity = date_vector(name, a[1], n, "Maturity")
        face = num_vector(name, a[2], n, "Face")
        val = num_vector(name, a[3], n, last)
        basis = basis_of(name, a[4]) if len(a) == 5 else 0
        fracs = []
        for s, m in zip(settle, maturity):
            if m <= s:
                err(f"{name}: Maturity پس از Settle است")
            fracs.append(yearfrac(name, s, m, basis))
        return face, val, fracs

    def prdisc(it, a):
        face, rate, fracs = disc_args("prdisc", a, "DiscRate")
        return np.array([[f * (1 - r * t)]
                         for f, r, t in zip(face, rate, fracs)],
                        dtype=float)

    def discrate(it, a):
        face, price, fracs = disc_args("discrate", a, "Price")
        out = []
        for f, p, t in zip(face, price, fracs):
            if f == 0:
                err("discrate: Face صفر نیست")
            out.append([((f - p) / f) / t])
        return np.array(out, dtype=float)

    cat = "اقتصاد مهندسی و مالی"
    return {
        "cfprice": (cfprice,
                    "Price = cfprice(CFlowAmounts, CFlowDates, "
                    "Yield, Settle)\n"
                    "قیمت جریان نقدی از بازده تا سررسید: هر سطر "
                    "یک ابزار، NaN خانهٔ خالی، تاریخ datenum یا "
                    "datetime یا متن. گزینه‌ها: Basis (پیش‌فرض 0 "
                    "واقعی/واقعی؛ 1 و 4 و 5 روش 30/360، 2 "
                    "واقعی/360، 3 واقعی/365) و "
                    "CompoundingFrequency (پیش‌فرض 2 نیم‌ساله).\n"
                    "مثال: p = cfprice([30 40 30], "
                    "[datenum('15-Jul-2004') datenum('15-Jul-2005') "
                    "datenum('15-Jul-2006')], 0.05, "
                    "datenum('01-Jul-2003'))",
                    (-1, 1), cat),
        "cfyield": (cfyield,
                    "Yield = cfyield(CFlowAmounts, CFlowDates, "
                    "Price, Settle)\n"
                    "بازده تا سررسید جریان نقدی از قیمت؛ وارونهٔ "
                    "cfprice با همان Basis و "
                    "CompoundingFrequency.\n"
                    "مثال: y = cfyield([105], datenum('2025-01-01'), "
                    "100, datenum('2024-01-01'), 'Basis', 3, "
                    "'CompoundingFrequency', 1)",
                    (-1, 1), cat),
        "prdisc": (prdisc,
                   "Price = prdisc(Settle, Maturity, Face, "
                   "DiscRate, Basis)\n"
                   "قیمت اوراق تنزیلی بی‌کوپن: "
                   "Face*(1-DiscRate*کسر سال)؛ Basis پیش‌فرض 0 "
                   "واقعی/واقعی است و ورودی‌ها برداری پخش می‌شوند.\n"
                   "مثال: p = prdisc(datetime(2000,1,12), "
                   "datetime(2000,6,25), 100, 0.0501, 0)",
                   (-1, 1), cat),
        "discrate": (discrate,
                     "DiscRate = discrate(Settle, Maturity, Face, "
                     "Price, Basis)\n"
                     "نرخ تنزیل بانکی اوراق از قیمت؛ وارونهٔ "
                     "prdisc با همان Basis.\n"
                     "مثال: r = discrate(datetime(2000,1,12), "
                     "datetime(2000,6,25), 100, 97.74, 0)",
                     (-1, 1), cat),
    }
