# -*- coding: utf-8 -*-
"""گام ۱۳۳۶ — بستن سه نام باقی‌ماندهٔ عمودی Financial (لاین ۲).

شاهد پیش از اصلاح (بازاندازه‌گیری ۱۳۳۶): پروب
``fuzz/vertical1330.py`` ‏۲۰۸/۲۱۱ و حضور ۵۱/۵۴ (یکتا ۵۰/۵۳؛
elpm در هر دو فهرست Cash Flows و Performance Metrics است).
سه نام غایب cfspread و cfbyzero و emaxdrawdown بودند.

این ماژول هر سه را با معناشناسی مستند می‌افزاید و هیچ نام
موجودی را override نمی‌کند:

- cfbyzero: قیمت جریان‌های نقدی از منحنی صفر RateSpec؛
  عامل تنزیل در گره‌های منحنی از Rates و Compounding ساخته
  می‌شود (یا Disc آمادهٔ ساختار به کار می‌رود)، بین گره‌ها
  خطی در عامل تنزیل درون‌یابی می‌شود و بیرون از دو سر منحنی
  نرخ صفر گرهٔ انتهایی تخت ادامه می‌یابد (منحنی تک‌نقطه‌ای
  منحنی تخت است). قیمت در Settle نسبت
  عامل تنزیل جریان به عامل تنزیل Settle است. ساختار
  RateSpec مستند (FinObj و Rates و EndDates و Compounding و
  Basis و ValuationDate) و ساختار اسکالر intenvset موجود هر
  دو پذیرفته می‌شوند؛ Rates ماتریسی چند منحنی می‌دهد و خروجی
  NINST-by-NUMCURVES است. خانه‌های NaN در مبلغ یا تاریخ
  نادیده گرفته می‌شوند.
- cfspread: اسپرد ثابت روی منحنی صفر برحسب نقطهٔ پایه؛
  s چنان حل می‌شود که قیمت بازار برابر جمع جریان‌های تنزیل‌شده
  با نرخ صفر درون‌یابی‌شده به‌علاوهٔ s شود (ترکیب‌بندی همان
  Compounding منحنی). مثال مستند MathWorks با تلرانس چند
  نقطهٔ پایه بازتولید می‌شود (جزئیات در
  notes/financial/vertical1336-fa.md).
- emaxdrawdown: امید ریاضی بیشینهٔ افت حرکت براونی با رانش
  (Malik و Atiya و همکاران، ۲۰۰۴) از سری ویژه‌مقداری توزیع
  افت و انتگرال عددی روی سطح افت؛ رانش صفر فرم بستهٔ
  sigma*sqrt(pi*T/2) دارد و برای delta=Mu*sqrt(T)/Sigma
  کوچک‌تر از ‎-۴ مجانب مستند |delta|+1/|delta| به کار می‌رود
  (خطا در delta=-4 کمتر از ۵e-5 در واحد مقیاس‌شده سنجیده شد).

Octave روی این VM نیست؛ اوراکل مثال‌های کاری مستند و
مقادیر دست‌حساب‌شده و فرم بستهٔ رانش صفر است. وابستگی
تازه‌ای نیست؛ فقط numpy و کتابخانهٔ استاندارد.
"""
import calendar
import datetime
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    DateTimeArray = H["DateTimeArray"]
    StructArray = H["StructArray"]
    cat = "اقتصاد مهندسی و مالی"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # -------------------------------------------------- dates
    _FMTS = ("%d-%b-%Y", "%d-%B-%Y", "%Y-%m-%d", "%m/%d/%Y",
             "%d/%m/%Y", "%d-%b-%y", "%d %b %Y", "%Y/%m/%d")

    def _parse_text_date(name, t, what):
        for fmt in _FMTS:
            try:
                return datetime.datetime.strptime(
                    t.strip(), fmt).date()
            except ValueError:
                continue
        err(name, f"{what} تاریخ خوانده نشد: {t!r}")

    def _datenum_to_date(x):
        return datetime.date.fromordinal(int(round(x)) - 366)

    def date_matrix(name, v, what):
        """Matrix of date|None (NaN pad), any documented form."""
        if isinstance(v, DateTimeArray):
            a = np.asarray(v.data, dtype=float)
            return [[None if math.isnan(x) else _datenum_to_date(x)
                     for x in row] for row in a]
        if text_of(v) is not None:
            return [[_parse_text_date(name, text_of(v), what)]]
        if isinstance(v, (CellArray, StringArray)):
            texts = [text_of(x) for x in v.flat_column_major()]
            rows, cols = v.shape
            flat = [None if t is None or t == "" else
                    _parse_text_date(name, t, what) for t in texts]
            return [[flat[c * rows + r] for c in range(cols)]
                    for r in range(rows)]
        try:
            a = np.asarray(H["as_array"](v), dtype=float)
        except Exception:
            err(name, f"{what} ماتریس تاریخ است")
        if a.ndim != 2:
            err(name, f"{what} ماتریس تاریخ است")
        return [[None if math.isnan(x) else _datenum_to_date(x)
                 for x in row] for row in a]

    def date_vector(name, v, n, what):
        rows = date_matrix(name, v, what)
        flat = [d for row in rows for d in row]
        if len(flat) == 1:
            return flat * n
        if len(flat) != n or any(d is None for d in flat):
            err(name, f"{what} اسکالر یا بردار {n}تایی تاریخ است")
        return flat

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
        if basis in (5, 6):  # 30/360 ISDA / European (30E/360)
            a, b = min(d1.day, 30), min(d2.day, 30)
            return ((d2.year - d1.year) * 360
                    + (d2.month - d1.month) * 30 + (b - a)) / 360.0
        err(name, f"Basis {basis} پشتیبانی نمی‌شود؛ "
                  "0 تا 6 پذیرفته است")

    def basis_value(name, v, what="Basis"):
        try:
            a = np.asarray(H["as_array"](v), dtype=float)
        except Exception:
            err(name, f"{what} عدد صحیح 0 تا 6 است")
        if a.size != 1 or not np.isfinite(a).all() \
                or float(a.ravel()[0]) != int(a.ravel()[0]) \
                or not 0 <= int(a.ravel()[0]) <= 6:
            err(name, f"{what} عدد صحیح 0 تا 6 است")
        return int(a.ravel()[0])

    # -------------------------------------------------- RateSpec
    def _field_num(name, spec, field):
        v = spec[field]
        if isinstance(v, DateTimeArray):
            return np.asarray(v.data, dtype=float)
        if text_of(v) is not None or isinstance(
                v, (CellArray, StringArray, StructArray)):
            err(name, f"RateSpec.{field} عددی است")
        try:
            a = np.asarray(H["as_array"](v), dtype=float)
        except Exception:
            err(name, f"RateSpec.{field} عددی است")
        if a.ndim > 2 or np.iscomplexobj(a):
            err(name, f"RateSpec.{field} ماتریس عددی است")
        return a

    def _discount(rate, t, compounding):
        """Discount factor for a zero rate over t years."""
        if compounding == -1:
            return math.exp(-rate * t)
        if compounding == 0:
            return 1.0 / (1.0 + rate * t)
        return (1.0 + rate / compounding) ** (-compounding * t)

    def _implied_rate(disc, t, compounding):
        if t <= 0:
            return 0.0
        if compounding == -1:
            return -math.log(disc) / t
        if compounding == 0:
            return (1.0 / disc - 1.0) / t
        return compounding * (disc ** (-1.0 / (compounding * t))
                              - 1.0)

    def parse_ratespec(name, v):
        """Return dict with node times, Disc matrix (points x
        curves), Rates matrix or None, compounding, basis,
        valuation date."""
        if not isinstance(v, StructArray) or not v.fields:
            err(name, "RateSpec ساختار intenvset است؛ "
                      "ساختار خالی منحنی بازده ندارد")
        spec = v.data[0][0]
        marker = text_of(spec.get("FinObj")) \
            or text_of(spec.get("Kind"))
        if marker is not None and marker != "RateSpec":
            err(name, f"RateSpec انتظار می‌رود، نه {marker!r}")
        if "Rates" not in spec and "Disc" not in spec:
            err(name, "RateSpec باید Rates یا Disc داشته باشد")
        compounding = 2.0
        if "Compounding" in spec:
            c = _field_num(name, spec, "Compounding")
            if c.size != 1:
                err(name, "RateSpec.Compounding اسکالر است")
            compounding = float(c.ravel()[0])
            if compounding not in (-1.0, 0.0, 1.0, 2.0, 3.0, 4.0,
                                   6.0, 12.0, 365.0):
                err(name, "RateSpec.Compounding یکی از "
                          "-1، 0، 1، 2، 3، 4، 6، 12، 365 است")
        basis = 0
        if "Basis" in spec:
            basis = basis_value(name, spec["Basis"],
                                "RateSpec.Basis")
        valuation = None
        for field in ("ValuationDate", "StartDates",
                      "StartDate"):
            if field in spec:
                rows = date_matrix(name, spec[field], field)
                flat = [d for row in rows for d in row
                        if d is not None]
                if flat:
                    valuation = flat[0]
                    break
        end_dates = None
        for field in ("EndDates", "EndDate"):
            if field in spec:
                rows = date_matrix(name, spec[field], field)
                end_dates = [d for row in rows for d in row]
                break
        rates = None
        if "Rates" in spec:
            rates = _field_num(name, spec, "Rates")
            if rates.ndim == 1:
                rates = rates.reshape(-1, 1)
            if not np.isfinite(rates).all():
                err(name, "RateSpec.Rates متناهی است")
        disc = None
        if "Disc" in spec:
            disc = _field_num(name, spec, "Disc")
            if disc.ndim == 1:
                disc = disc.reshape(-1, 1)
            if not np.isfinite(disc).all() or np.any(disc <= 0):
                err(name, "RateSpec.Disc مثبت و متناهی است")
        npoints = (rates if rates is not None else disc).shape[0]
        if disc is not None and disc.shape[0] != npoints:
            err(name, "RateSpec.Disc و Rates هم‌ردیف‌اند")
        if end_dates is not None:
            if len(end_dates) == 1 and npoints > 1:
                err(name, "RateSpec.EndDates به‌ازای هر نقطهٔ "
                          "منحنی یک تاریخ می‌خواهد")
            if len(end_dates) != npoints \
                    or any(d is None for d in end_dates):
                err(name, "RateSpec.EndDates هم‌طول Rates است")
            if valuation is None:
                err(name, "RateSpec ValuationDate یا StartDates "
                          "می‌خواهد")
            node_t = [yearfrac(name, valuation, d, basis)
                      for d in end_dates]
        elif "EndTimes" in spec:
            et = _field_num(name, spec, "EndTimes").ravel()
            if et.size != npoints:
                err(name, "RateSpec.EndTimes هم‌طول Rates است")
            # EndTimes counts compounding periods (documented
            # intenvset field); continuous compounding counts
            # years.
            node_t = [float(x) / compounding if compounding > 0
                      else float(x) for x in et]
            if valuation is None:
                valuation = datetime.date(2000, 1, 1)
        else:
            err(name, "RateSpec EndDates یا EndTimes می‌خواهد")
        if any(t <= 0 for t in node_t) or any(
                node_t[i] >= node_t[i + 1]
                for i in range(len(node_t) - 1)):
            err(name, "تاریخ‌های منحنی RateSpec صعودی و پس از "
                      "ValuationDate هستند")
        if disc is None:
            # Zero rates from the valuation date; a vector
            # StartDates of the same length is read as forward
            # rates over successive periods.
            start_t = [0.0] * npoints
            if "StartDates" in spec:
                rows = date_matrix(name, spec["StartDates"],
                                   "StartDates")
                flat = [d for row in rows for d in row]
                if len(flat) == npoints and npoints > 1 and \
                        len(set(flat)) > 1:
                    start_t = [yearfrac(name, valuation, d, basis)
                               for d in flat]
            disc = np.empty_like(rates)
            for j in range(rates.shape[1]):
                prev = 1.0
                for i in range(npoints):
                    span = node_t[i] - start_t[i]
                    if span <= 0:
                        err(name, "بازهٔ نرخ RateSpec مثبت است")
                    if start_t[i] == 0.0:
                        disc[i, j] = _discount(
                            rates[i, j], node_t[i], compounding)
                    else:
                        disc[i, j] = prev * _discount(
                            rates[i, j], span, compounding)
                    prev = disc[i, j]
        return {"node_t": node_t, "disc": disc, "rates": rates,
                "compounding": compounding, "basis": basis,
                "valuation": valuation}

    def disc_at(curve, j, t):
        """Interpolated discount factor, curve column j, time t
        years from the valuation date."""
        node_t, disc = curve["node_t"], curve["disc"]
        if t <= 0:
            return 1.0
        if t >= node_t[-1]:
            last_rate = _implied_rate(
                float(disc[-1, j]), node_t[-1],
                curve["compounding"])
            return float(disc[-1, j]) * _discount(
                last_rate, t - node_t[-1], curve["compounding"])
        if t < node_t[0]:
            # Flat zero rate of the first node before it (a
            # one-point curve is a flat curve, not a linear
            # discount ramp from the valuation date).
            first_rate = _implied_rate(
                float(disc[0, j]), node_t[0],
                curve["compounding"])
            return _discount(first_rate, t, curve["compounding"])
        prev_t, prev_d = node_t[0], float(disc[0, j])
        for i in range(1, len(node_t)):
            nt = node_t[i]
            if t <= nt:
                w = (t - prev_t) / (nt - prev_t)
                return prev_d + w * (float(disc[i, j]) - prev_d)
            prev_t, prev_d = nt, float(disc[i, j])
        return float(disc[-1, j])  # unreachable

    def cashflows(name, amounts_v, dates_v, settle_v, basis):
        try:
            amt = np.asarray(H["as_array"](amounts_v), dtype=float)
        except Exception:
            err(name, "CFlowAmounts ماتریس مبلغ‌هاست")
        if amt.ndim != 2 or amt.size == 0 or np.iscomplexobj(amt):
            err(name, "CFlowAmounts ماتریس مبلغ‌هاست "
                      "(هر سطر یک ابزار، NaN خانهٔ خالی)")
        rows = date_matrix(name, dates_v, "CFlowDates")
        if len(rows) != amt.shape[0] \
                or len(rows[0]) != amt.shape[1]:
            err(name, "اندازهٔ CFlowDates با CFlowAmounts "
                      "نمی‌خواند")
        n = amt.shape[0]
        settle = date_vector(name, settle_v, n, "Settle")
        flows = []
        for i in range(n):
            row = []
            for cf, d in zip(amt[i], rows[i]):
                if math.isnan(cf) or d is None:
                    continue
                if not math.isfinite(cf):
                    err(name, "CFlowAmounts متناهی یا NaN است")
                if d < settle[i]:
                    err(name, f"تاریخ جریان نقدی سطر {i + 1} "
                              "پیش از Settle است")
                row.append((float(cf), d))
            if not row:
                err(name, f"سطر {i + 1} هیچ جریان نقدی ندارد")
            flows.append(row)
        return flows, settle

    def _times(name, curve, settle_date, flows_row, basis):
        """(t_settle, [(cf, t_cf)]) years from valuation."""
        t_settle = yearfrac(name, curve["valuation"],
                            settle_date, basis)
        return t_settle, [
            (cf, yearfrac(name, curve["valuation"], d, basis))
            for cf, d in flows_row]

    # -------------------------------------------------- cfbyzero
    def cfbyzero(it, a):
        name = "cfbyzero"
        if not 4 <= len(a) <= 5:
            err(name, "Price = cfbyzero(RateSpec,CFlowAmounts,"
                      "CFlowDates,Settle,Basis)")
        curve = parse_ratespec(name, a[0])
        basis = basis_value(name, a[4]) if len(a) > 4 \
            else curve["basis"]
        flows, settle = cashflows(name, a[1], a[2], a[3], basis)
        ncurves = curve["disc"].shape[1]
        price = np.empty((len(flows), ncurves))
        for i, row in enumerate(flows):
            t_settle, timed = _times(name, curve, settle[i], row,
                                     basis)
            for j in range(ncurves):
                d_settle = disc_at(curve, j, t_settle)
                price[i, j] = sum(
                    cf * disc_at(curve, j, t) / d_settle
                    for cf, t in timed)
        return price

    # -------------------------------------------------- cfspread
    def cfspread(it, a):
        name = "cfspread"
        if len(a) < 5:
            err(name, "Spread = cfspread(RateSpec,Price,"
                      "CFlowAmounts,CFlowDates,Settle,'Basis',b)")
        curve = parse_ratespec(name, a[0])
        basis = curve["basis"]
        rest = list(a[5:])
        if rest:
            if len(rest) % 2:
                err(name, "جفت‌های نام-مقدار زوج‌اند")
            for i in range(0, len(rest), 2):
                key = text_of(rest[i])
                if key is None or key.lower() != "basis":
                    err(name, f"نام گزینهٔ ناشناخته: {key!r}")
                basis = basis_value(name, rest[i + 1])
        flows, settle = cashflows(name, a[2], a[3], a[4], basis)
        try:
            price_v = np.asarray(H["as_array"](a[1]), dtype=float)
        except Exception:
            err(name, "Price بردار قیمت‌هاست")
        if price_v.size == 1:
            prices = [float(price_v.ravel()[0])] * len(flows)
        elif price_v.size == len(flows):
            prices = [float(x) for x in price_v.ravel()]
        else:
            err(name, "Price اسکالر یا به‌ازای هر ابزار است")
        if not all(math.isfinite(p) for p in prices):
            err(name, "Price متناهی است")
        m = curve["compounding"]
        ncurves = curve["disc"].shape[1]
        spread = np.empty((len(flows), ncurves))
        for i, row in enumerate(flows):
            t_settle, timed = _times(name, curve, settle[i], row,
                                     basis)
            for j in range(ncurves):
                # Zero rate implied by the interpolated Disc at
                # each cash-flow time (and at settle).
                def rate_at(t, j=j):
                    return _implied_rate(disc_at(curve, j, t), t, m)

                r_settle = rate_at(t_settle)
                terms = [(cf, t, rate_at(t)) for cf, t in timed]

                def price_at(s):
                    d_settle = _discount(r_settle + s, t_settle,
                                         m) if t_settle > 0 else 1.0
                    return sum(
                        cf * (_discount(r + s, t, m)
                              if t > 0 else 1.0) / d_settle
                        for cf, t, r in terms)

                target = prices[i]
                lo = -m - min([r for _, _, r in terms]
                              + [r_settle]) + 1e-9 if m > 0 else -50.0
                hi = 1.0
                f_lo = price_at(lo) - target
                f_hi = price_at(hi) - target
                while f_hi > 0 and hi < 1e7:
                    hi *= 4.0
                    f_hi = price_at(hi) - target
                if f_lo == 0.0:
                    spread[i, j] = lo * 10000.0
                    continue
                if f_lo < 0 or f_hi > 0:
                    err(name, "اسپردی قیمت سطر "
                              f"{i + 1} را بازتولید نمی‌کند")
                for _ in range(200):
                    mid = 0.5 * (lo + hi)
                    if price_at(mid) > target:
                        lo = mid
                    else:
                        hi = mid
                spread[i, j] = 0.5 * (lo + hi) * 10000.0
        return spread

    # -------------------------------------------------- emaxdrawdown
    def _bisect(f, lo, hi):
        flo = f(lo)
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            fm = f(mid)
            if flo * fm <= 0:
                hi = mid
            else:
                lo, flo = mid, fm
        return 0.5 * (lo + hi)

    def _survival(a, delta):
        """P(MDD <= a) for X(t)=delta*t+W(t) on [0,1], from the
        Malik-Atiya eigenfunction series (theta roots of
        delta*a*tan(theta)=theta, plus the bound-state eta term
        when delta*a>1)."""
        if a <= 0:
            return 0.0
        if delta != 0 and abs(delta * a - 1.0) < 1e-7:
            a *= 1.0 + 1e-6
        thmax = max(7.5 * a, 2.0 * math.pi)
        thetas = []
        if delta == 0:
            thetas = [(n + 0.5) * math.pi
                      for n in range(int(thmax / math.pi) + 1)]
        elif delta > 0:
            c = 1.0 / (delta * a)
            if delta * a < 1.0:
                thetas.append(_bisect(
                    lambda th: math.tan(th) - c * th,
                    1e-12, math.pi / 2 - 1e-12))
            n = 1
            while n * math.pi < thmax:
                th = n * math.pi + math.atan(c * n * math.pi)
                for _ in range(8):
                    th = n * math.pi + math.atan(c * th)
                thetas.append(th)
                n += 1
        else:
            c = 1.0 / (delta * a)
            n = 0
            while n * math.pi + math.pi / 2 < thmax:
                m = (n + 1) * math.pi
                th = m + math.atan(c * m)
                for _ in range(8):
                    th = m + math.atan(c * th)
                thetas.append(th)
                n += 1
        if delta < 0:
            # The series cancels heavily for negative drift;
            # sum it in extended precision.
            ld = np.longdouble
            total = ld(0)
            da, dd, aa = ld(delta * a), ld(delta), ld(a)
            for th in thetas:
                t = ld(th)
                total += (2 * t * np.sin(t)
                          / (t * t + dd * dd * aa * aa - da)
                          * np.exp(-t * t / (2 * aa * aa)
                                   - dd * dd / 2))
            return float(np.exp(-da) * total)
        total = 0.0
        for th in thetas:
            total += (2.0 * th * math.sin(th)
                      / (th * th + delta * delta * a * a
                         - delta * a)
                      * math.exp(-th * th / (2.0 * a * a)
                                 - delta * delta / 2.0))
        if delta > 0 and delta * a > 1.0:
            da = delta * a
            eta = da * (1.0 - 2.0 * math.exp(-2.0 * da)) \
                if da > 10.0 else _bisect(
                    lambda e: math.tanh(e) - e / da,
                    1e-10, da - 1e-12)
            den = eta * eta - da * da + da
            ln_sinh = eta - math.log(2.0) \
                + math.log1p(-math.exp(-2.0 * eta)) \
                if eta > 20.0 else math.log(math.sinh(eta))
            ln_bound = (-da + math.log(2.0 * eta) + ln_sinh
                        - math.log(den)
                        + eta * eta / (2.0 * a * a)
                        - delta * delta / 2.0)
            return math.exp(-delta * a) * total \
                + math.exp(ln_bound)
        return math.exp(-delta * a) * total

    def _adaptive_simpson(f, lo, hi, eps, depth=16):
        mid = 0.5 * (lo + hi)
        flo, fmid, fhi = f(lo), f(mid), f(hi)
        whole = (hi - lo) * (flo + 4.0 * fmid + fhi) / 6.0

        def rec(lo, hi, flo, fmid, fhi, whole, eps, depth):
            mid = 0.5 * (lo + hi)
            lm, rm = 0.5 * (lo + mid), 0.5 * (mid + hi)
            flm, frm = f(lm), f(rm)
            left = (mid - lo) * (flo + 4.0 * flm + fmid) / 6.0
            right = (hi - mid) * (fmid + 4.0 * frm + fhi) / 6.0
            if depth <= 0 or abs(left + right - whole) <= 15 * eps:
                return left + right + (left + right - whole) / 15.0
            return (rec(lo, mid, flo, flm, fmid, left,
                        eps / 2.0, depth - 1)
                    + rec(mid, hi, fmid, frm, fhi, right,
                          eps / 2.0, depth - 1))

        return rec(lo, hi, flo, fmid, fhi, whole, eps, depth)

    def _expected_mdd_scaled(delta):
        """E[MDD] for delta*t+W(t) on [0,1]."""
        if delta == 0.0:
            return math.sqrt(math.pi / 2.0)
        if delta <= -4.0:
            # Documented large-|delta| asymptote; measured error
            # at delta=-4 is below 5e-5 (scaled units).
            return abs(delta) + 1.0 / abs(delta)
        if delta > 0:
            amax = min(12.0, max(8.0, 20.0 / delta)) \
                if delta <= 2.0 else max(3.0, 15.0 / delta)
            breaks = [0.0]
            x = 0.25 / delta
            while x < amax:
                breaks.append(x)
                x *= 2.0
            breaks.append(amax)
            f = lambda a: 1.0 - _survival(a, delta)  # noqa: E731
            return sum(_adaptive_simpson(
                f, breaks[i], breaks[i + 1], 5e-10)
                for i in range(len(breaks) - 1))
        # Negative drift: composite Simpson on a fixed grid
        # (adaptive refinement chases series cancellation noise
        # in the tail); tail past |delta|+4.5 contributes <2e-5.
        amax = abs(delta) + 4.5
        n = 1600
        xs = np.linspace(0.0, amax, n + 1)
        ys = np.array([1.0 - _survival(float(x), delta)
                       for x in xs])
        h = amax / n
        return float(h / 3.0 * (ys[0] + ys[-1]
                                + 4.0 * ys[1:-1:2].sum()
                                + 2.0 * ys[2:-1:2].sum()))

    def emaxdrawdown(it, a):
        name = "emaxdrawdown"
        if len(a) != 3:
            err(name, "ExpDrawdown = emaxdrawdown(Mu,Sigma,T)")
        vals = []
        for v, what in zip(a[:2], ("Mu", "Sigma")):
            if text_of(v) is not None or isinstance(
                    v, (CellArray, StringArray, DateTimeArray,
                         StructArray)):
                err(name, f"{what} اسکالر عددی است")
            try:
                arr = np.asarray(H["as_array"](v), dtype=float)
            except Exception:
                err(name, f"{what} اسکالر عددی است")
            if arr.size != 1 or not np.isfinite(arr).all():
                err(name, f"{what} اسکالر متناهی است")
            vals.append(float(arr.ravel()[0]))
        mu, sigma = vals
        if sigma < 0:
            err(name, "Sigma نامنفی است")
        if text_of(a[2]) is not None or isinstance(
                a[2], (CellArray, StringArray, DateTimeArray,
                       StructArray)):
            err(name, "T عددی است")
        try:
            tvals = np.asarray(H["as_array"](a[2]), dtype=float)
        except Exception:
            err(name, "T عددی است")
        if tvals.ndim > 2 or not np.isfinite(tvals).all() \
                or np.any(tvals < 0):
            err(name, "T نامنفی و متناهی است")
        out = np.empty_like(tvals)
        cache = {}
        for idx in np.ndindex(tvals.shape):
            t = float(tvals[idx])
            if t == 0.0 or (sigma == 0.0 and mu >= 0.0):
                out[idx] = 0.0
            elif sigma == 0.0:
                out[idx] = -mu * t
            else:
                delta = mu * math.sqrt(t) / sigma
                if delta not in cache:
                    cache[delta] = _expected_mdd_scaled(delta)
                out[idx] = sigma * math.sqrt(t) * cache[delta]
        return out

    return {
        "cfbyzero": (cfbyzero,
                     "Price = cfbyzero(RateSpec,CFlowAmounts,"
                     "CFlowDates,Settle,Basis)\n"
                     "قیمت جریان‌های نقدی از منحنی صفر RateSpec.\n"
                     "مثال: rs=intenvset('Rates',0.05,'StartDates',"
                     "datenum(2000,1,1),'EndDates',datenum(2002,1,1));"
                     " cfbyzero(rs,[5 105],"
                     "[datenum(2001,1,1) datenum(2002,1,1)],"
                     "datenum(2000,1,1))", (-1, 1), cat),
        "cfspread": (cfspread,
                     "Spread = cfspread(RateSpec,Price,"
                     "CFlowAmounts,CFlowDates,Settle,'Basis',b)\n"
                     "اسپرد ثابت روی منحنی صفر برحسب نقطهٔ پایه.\n"
                     "مثال: rs=intenvset('Rates',0.05,'StartDates',"
                     "datenum(2003,7,1),'EndDates',datenum(2006,7,15));"
                     " cfspread(rs,98,[30;40;30],"
                     "[datenum(2004,7,15);datenum(2005,7,15);"
                     "datenum(2006,7,15)],datenum(2003,7,1))",
                     (-1, 1), cat),
        "emaxdrawdown": (emaxdrawdown,
                         "ExpDrawdown = emaxdrawdown(Mu,Sigma,T)\n"
                         "امید ریاضی بیشینهٔ افت حرکت براونی با "
                         "رانش Mu و پخش Sigma در افق T.\n"
                         "مثال: emaxdrawdown(0.001,0.02,250)",
                         (3, 1), cat),
    }
