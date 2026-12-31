# -*- coding: utf-8 -*-
"""گام ۱۳۳۰ — عمق عمودی Financial Toolbox (لاین ۲).

شاهد پیش از اصلاح (fuzz/vertical1330.py، بذر 13301330): سطح مستند
۵۴ تابعی (Cash Flows ‏۴۴ + Investment Performance Metrics ‏۷ +
tick2ret/ret2tick/ewstats)؛ حضور ۳۵/۵۴ و پروب تفاضلی ۱۴۷/۲۱۱.
بخش‌های موجود (سالانه/پرداخت، pv/fv، نرخ و irr، استهلاک، cf*)
همه سبز بودند؛ ۶۴ شکست، ۶۱ تایش تابع غایب و ۳ تایش پین‌شده
(cfspread/cfbyzero نیازمند RateSpec کامل منحنی بازده و
emaxdrawdown با فرمول درون‌یابی Malik–Atiya که در متن مستند
استخراج‌شده نیست؛ هیچ‌کدام جعل نشدند).

این ماژول ۱۶ نام غایب را با معناشناسی مستند می‌افزاید و هیچ نام
موجودی را override نمی‌کند: elpm و lpm (گشتاور جزئی پایینی
موردانتظار نرمال با بازگشت بسته و نمونه‌ای)، inforatio (با
نادیده‌گرفتن NaN و NaN برای خطای ردیابی صفر)، portalpha (شش
روش xs/sml/capm/mm/gh1/gh2؛ عددهای مثال مستند برای mm/gh2 و
sml/gh1 لنگرند)، tick2ret/ret2tick (Simple و Continuous)،
ewstats (وزن تازه‌ترین مشاهده ۱ و افت نمایی به عقب؛ مثال مستند
با DecayFactor ‏0.98 بازتولید می‌شود)، تبدیل‌های ارزی
cur2frac/frac2cur/cur2str/dec2thirtytwo/thirtytwo2dec/
todecimal/toquoted، و cfdatesq (تاریخ‌های شبه‌کوپن با قاعدهٔ
پایان ماه) و tmfactor (عامل زمانی نیم‌ساله روی شبکهٔ شبه‌کوپن).
وابستگی تازه‌ای نیست؛ فقط numpy و کتابخانهٔ استاندارد.
"""
import calendar
import datetime
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    DateTimeArray = H["DateTimeArray"]
    cat = "اقتصاد مهندسی و مالی"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def arr(name, v, what="X", allow_nan=False):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StringArray, DateTimeArray)):
            err(name, f"{what} عددی است، نه رشته یا سلول یا datetime")
        try:
            a = np.asarray(H["as_array"](v))
        except Exception:
            err(name, f"{what} عددی است")
        if a.dtype == object or np.iscomplexobj(a) or a.ndim > 2:
            err(name, f"{what} ماتریس عددی حقیقی است")
        a = np.asarray(a, dtype=float)
        if a.size == 0:
            err(name, f"{what} تهی نیست")
        if np.any(np.isinf(a)):
            err(name, f"{what} متناهی است")
        if not allow_nan and np.any(np.isnan(a)):
            err(name, f"{what} NaN ندارد")
        return a

    def scalar(name, v, what):
        a = arr(name, v, what)
        if a.size != 1:
            err(name, f"{what} اسکالر است")
        return float(a.ravel()[0])

    def series_matrix(name, v, what):
        a = arr(name, v, what, allow_nan=True)
        if a.ndim != 2:
            err(name, f"{what} ماتریس NUMOBS-by-NUMSERIES است")
        return a

    def name_values(name, args, allowed):
        """Parse trailing 'Name',Value pairs; returns dict."""
        out = {}
        if len(args) % 2:
            err(name, "جفت‌های نام-مقدار زوج‌اند")
        for i in range(0, len(args), 2):
            key = text_of(args[i])
            if key is None or key.lower() not in allowed:
                err(name, f"نام گزینهٔ ناشناخته: {key!r}")
            out[key.lower()] = args[i + 1]
        return out

    # ------------------------------------------------ returns
    def _method(name, opts):
        if "method" not in opts:
            return "simple"
        m = text_of(opts["method"])
        if m is None or m.lower() not in ("simple", "continuous"):
            err(name, "Method یا 'Simple' است یا 'Continuous'")
        return m.lower()

    def tick2ret(it, a):
        if len(a) < 1:
            err("tick2ret", "Data می‌خواهد: [Returns,Intervals] = "
                            "tick2ret(Data)")
        data = series_matrix("tick2ret", a[0], "Data")
        if data.shape[0] < 2:
            err("tick2ret", "Data دست‌کم دو مشاهده می‌خواهد")
        opts = name_values("tick2ret", a[1:], {"method", "ticktimes"})
        method = _method("tick2ret", opts)
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = data[1:] / data[:-1]
            rets = ratio - 1 if method == "simple" else np.log(ratio)
        if "ticktimes" in opts:
            times = arr("tick2ret", opts["ticktimes"], "TickTimes",
                        allow_nan=True).ravel()
            if times.size != data.shape[0]:
                err("tick2ret", "TickTimes هم‌طول مشاهده‌های Data است")
            intervals = np.diff(times).reshape(-1, 1)
        else:
            intervals = np.ones((data.shape[0] - 1, 1))
        return multi_out(it, [rets, intervals])

    def ret2tick(it, a):
        if len(a) < 1:
            err("ret2tick", "Returns می‌خواهد: Prices = "
                            "ret2tick(Returns,StartPrice)")
        rets = series_matrix("ret2tick", a[0], "Returns")
        rest = list(a[1:])
        start = None
        if rest and text_of(rest[0]) is None:
            start = arr("ret2tick", rest.pop(0), "StartPrice").ravel()
            if start.size not in (1, rets.shape[1]):
                err("ret2tick", "StartPrice اسکالر یا به‌ازای هر سری است")
            if start.size == 1:
                start = np.repeat(start, rets.shape[1])
        if start is None:
            start = np.ones(rets.shape[1])
        opts = name_values("ret2tick", rest, {"method"})
        method = _method("ret2tick", opts)
        growth = (1 + rets) if method == "simple" else np.exp(rets)
        prices = np.vstack([start.reshape(1, -1),
                            start * np.cumprod(growth, axis=0)])
        return prices

    def ewstats(it, a):
        if not 1 <= len(a) <= 3:
            err("ewstats", "[ExpReturn,ExpCovariance,NumEffObs] = "
                           "ewstats(RetSeries,DecayFactor,WindowLength)")
        data = arr("ewstats", a[0], "RetSeries")
        if data.ndim != 2 or data.shape[0] < 1:
            err("ewstats", "RetSeries ماتریس NUMOBS-by-NASSETS است")
        decay = scalar("ewstats", a[1], "DecayFactor") \
            if len(a) > 1 else 1.0
        if not 0 < decay <= 1:
            err("ewstats", "DecayFactor در بازهٔ (0,1] است")
        if len(a) > 2:
            window = scalar("ewstats", a[2], "WindowLength")
            if window < 1 or window != int(window):
                err("ewstats", "WindowLength عدد صحیح مثبت است")
            data = data[-int(window):]
        n = data.shape[0]
        weights = decay ** np.arange(n - 1, -1, -1, dtype=float)
        total = weights.sum()
        mean = (weights[:, None] * data).sum(axis=0) / total
        centred = data - mean
        cov = (centred * weights[:, None]).T @ centred / total
        return multi_out(it, [mean.reshape(1, -1), cov,
                              np.array([[total]])])

    # ------------------------------------------------ metrics
    def _paired(name, asset, bench, cash=None):
        """Per-column finite rows of (asset, benchmark[, cash])."""
        cols = []
        for j in range(asset.shape[1]):
            mask = np.isfinite(asset[:, j]) & np.isfinite(bench)
            if cash is not None and np.ndim(cash):
                mask &= np.isfinite(cash)
            cols.append(mask)
        return cols

    def inforatio(it, a):
        if len(a) != 2:
            err("inforatio", "دو ورودی می‌خواهد: [Ratio,TE] = "
                             "inforatio(Asset,Benchmark)")
        asset = series_matrix("inforatio", a[0], "Asset")
        bench = series_matrix("inforatio", a[1], "Benchmark").ravel()
        if bench.size != asset.shape[0]:
            err("inforatio", "Benchmark هم‌طول مشاهده‌های Asset است")
        ratio = np.empty(asset.shape[1])
        te = np.empty(asset.shape[1])
        for j, mask in enumerate(_paired("inforatio", asset, bench)):
            rel = asset[mask, j] - bench[mask]
            if rel.size < 2:
                err("inforatio", "دست‌کم دو مشاهدهٔ متناهی لازم است")
            te[j] = rel.std(ddof=1)
            ratio[j] = rel.mean() / te[j] if te[j] > 0 else np.nan
        return multi_out(it, [ratio.reshape(1, -1), te.reshape(1, -1)])

    def _orders(name, v):
        if v is None:
            return [0.0]
        o = arr(name, v, "Order").ravel()
        if np.any(o < 0) or np.any(o != np.floor(o)):
            err(name, "Order بردار اعداد صحیح نامنفی است")
        return [float(x) for x in o]

    def lpm(it, a):
        if not 1 <= len(a) <= 3:
            err("lpm", "Moment = lpm(Data,MAR,Order)")
        data = arr("lpm", a[0], "Data")
        if data.ndim != 2:
            err("lpm", "Data ماتریس NUMSAMPLES-by-NUMSERIES است")
        mar = scalar("lpm", a[1], "MAR") if len(a) > 1 else 0.0
        orders = _orders("lpm", a[2] if len(a) > 2 else None)
        short = np.maximum(mar - data, 0.0)
        out = np.empty((len(orders), data.shape[1]))
        for i, order in enumerate(orders):
            out[i] = (np.mean(data < mar, axis=0) if order == 0
                      else np.mean(short ** order, axis=0))
        return out

    def elpm(it, a):
        if not 2 <= len(a) <= 4:
            err("elpm", "Moment = elpm(Mean,Sigma,MAR,Order)")
        mean = arr("elpm", a[0], "Mean").ravel()
        sigma = arr("elpm", a[1], "Sigma").ravel()
        if sigma.size == 1 and mean.size > 1:
            sigma = np.repeat(sigma, mean.size)
        if mean.size != sigma.size:
            err("elpm", "Mean و Sigma هم‌طول‌اند")
        if np.any(sigma < 0):
            err("elpm", "Sigma نامنفی است")
        mar = scalar("elpm", a[2], "MAR") if len(a) > 2 else 0.0
        orders = _orders("elpm", a[3] if len(a) > 3 else None)
        out = np.empty((len(orders), mean.size))
        for j in range(mean.size):
            mu, sig = mean[j], sigma[j]
            m = mar - mu
            if sig == 0:
                vals = {0: 1.0 if mu < mar else
                        (0.5 if mu == mar else 0.0)}
                for k in range(1, int(max(orders)) + 1):
                    vals[k] = max(m, 0.0) ** k
            else:
                d = m / sig
                cdf = 0.5 * math.erfc(-d / math.sqrt(2))
                pdf = math.exp(-0.5 * d * d) / math.sqrt(2 * math.pi)
                vals = {0: cdf, 1: m * cdf + sig * pdf}
                for k in range(2, int(max(orders)) + 1):
                    vals[k] = m * vals[k - 1] + \
                        (k - 1) * sig * sig * vals[k - 2]
            for i, order in enumerate(orders):
                out[i, j] = vals[int(order)]
        return out

    def portalpha(it, a):
        if not 2 <= len(a) <= 4:
            err("portalpha", "[Alpha,RAReturn] = "
                             "portalpha(Asset,Benchmark,Cash,Choice)")
        asset = series_matrix("portalpha", a[0], "Asset")
        bench = series_matrix("portalpha", a[1], "Benchmark").ravel()
        if bench.size != asset.shape[0]:
            err("portalpha", "Benchmark هم‌طول مشاهده‌های Asset است")
        cash = 0.0
        if len(a) > 2:
            c = arr("portalpha", a[2], "Cash", allow_nan=True)
            cash = float(c.ravel()[0]) if c.size == 1 else c.ravel()
            if np.ndim(cash) and cash.size != asset.shape[0]:
                err("portalpha", "Cash اسکالر یا هم‌طول مشاهده‌هاست")
        choices = ["xs"]
        if len(a) > 3:
            v = a[3]
            if isinstance(v, CellArray):
                choices = [text_of(x) for x in v.flat_column_major()]
            else:
                choices = [text_of(v)]
            if any(c is None for c in choices):
                err("portalpha", "Choice متن یا سلول متن است")
            choices = [c.lower() for c in choices]
            if "all" in choices:
                choices = ["xs", "sml", "capm", "mm", "gh1", "gh2"]
            for c in choices:
                if c not in ("xs", "sml", "capm", "mm", "gh1", "gh2",
                             "all"):
                    err("portalpha", f"Choice ناشناخته: {c!r}")
        alpha = np.empty((len(choices), asset.shape[1]))
        raret = np.empty_like(alpha)
        for j in range(asset.shape[1]):
            mask = np.isfinite(asset[:, j]) & np.isfinite(bench)
            if np.ndim(cash):
                mask &= np.isfinite(cash)
            x, b = asset[mask, j], bench[mask]
            c = float(np.mean(cash[mask])) if np.ndim(cash) else cash
            if x.size < 2:
                err("portalpha", "دست‌کم دو مشاهدهٔ متناهی لازم است")
            ma, mb = x.mean(), b.mean()
            sa, sb = x.std(ddof=1), b.std(ddof=1)
            beta = (np.cov(x, b, ddof=1)[0, 1] / np.var(b, ddof=1)
                    if sb > 0 else np.nan)
            sml_ra = c + beta * (mb - c)
            mm_ra = c + (sb / sa) * (ma - c) if sa > 0 else np.nan
            table = {
                "xs": (ma - mb, ma),
                "sml": (ma - sml_ra, sml_ra),
                "capm": (ma - sml_ra, sml_ra),
                "mm": (mm_ra - mb, mm_ra),
                "gh1": (ma - sml_ra, sml_ra),
                "gh2": (mm_ra - mb, mm_ra),
            }
            for i, choice in enumerate(choices):
                alpha[i, j], raret[i, j] = table[choice]
        return multi_out(it, [alpha, raret])

    # ------------------------------------------------ currency
    def _frac_parts(name, values, denoms):
        vals = arr(name, values, "Decimal")
        dens = arr(name, denoms, "Denominator")
        if dens.size == 1:
            dens = np.repeat(dens, vals.size).reshape(vals.shape)
        if dens.shape != vals.shape:
            err(name, "Denominator اسکالر یا هم‌اندازهٔ ورودی است")
        if np.any(dens <= 0):
            err(name, "Denominator مثبت است")
        return vals, dens

    def cur2frac(it, a):
        if len(a) != 2:
            err("cur2frac", "Fraction = cur2frac(Decimal,Denominator)")
        vals, dens = _frac_parts("cur2frac", a[0], a[1])
        texts = []
        for v, d in zip(vals.ravel(order="F"), dens.ravel(order="F")):
            sign = "-" if v < 0 else ""
            whole = math.floor(abs(v))
            frac = int(round((abs(v) - whole) * d))
            if frac >= d:
                whole, frac = whole + 1, 0
            texts.append(f"{sign}{whole}.{frac}")
        if vals.size == 1:
            return texts[0]
        rows = [[None] * vals.shape[1] for _ in range(vals.shape[0])]
        for idx, t in enumerate(texts):
            r, c = idx % vals.shape[0], idx // vals.shape[0]
            rows[r][c] = t
        return CellArray(rows)

    def frac2cur(it, a):
        if len(a) != 2:
            err("frac2cur", "Decimal = frac2cur(Fraction,Denominator)")
        v = a[0]
        if isinstance(v, CellArray):
            texts = [text_of(x) for x in v.flat_column_major()]
            shape = v.shape
        elif text_of(v) is not None:
            texts, shape = [text_of(v)], (1, 1)
        else:
            err("frac2cur", "Fraction متن یا سلول متن است")
        if any(t is None for t in texts):
            err("frac2cur", "Fraction متن یا سلول متن است")
        dens = arr("frac2cur", a[1], "Denominator").ravel(order="F")
        if dens.size == 1:
            dens = np.repeat(dens, len(texts))
        if dens.size != len(texts) or np.any(dens <= 0):
            err("frac2cur", "Denominator مثبت و هم‌طول Fraction است")
        out = np.empty(len(texts))
        for i, (t, d) in enumerate(zip(texts, dens)):
            t = t.strip()
            sign = -1.0 if t.startswith("-") else 1.0
            body = t.lstrip("+-")
            if "." not in body:
                err("frac2cur", f"قالب کسری خوانده نشد: {t!r}")
            whole_s, frac_s = body.split(".", 1)
            try:
                whole, frac = int(whole_s or 0), int(frac_s or 0)
            except ValueError:
                err("frac2cur", f"قالب کسری خوانده نشد: {t!r}")
            out[i] = sign * (whole + frac / d)
        return out.reshape(shape, order="F")

    def cur2str(it, a):
        if not 1 <= len(a) <= 2:
            err("cur2str", "BankText = cur2str(Value,Digits)")
        vals = arr("cur2str", a[0], "Value")
        digits = int(scalar("cur2str", a[1], "Digits")) \
            if len(a) > 1 else 2
        texts = []
        for v in vals.ravel(order="F"):
            if digits >= 0:
                body = f"${abs(v):.{digits}f}"
            else:
                unit = 10.0 ** (-digits)
                body = f"${round(abs(v) / unit) * unit:.0f}"
            texts.append(f"({body})" if v < 0 else body)
        if vals.size == 1:
            return texts[0]
        rows = [[None] * vals.shape[1] for _ in range(vals.shape[0])]
        for idx, t in enumerate(texts):
            rows[idx % vals.shape[0]][idx // vals.shape[0]] = t
        return CellArray(rows)

    def dec2thirtytwo(it, a):
        if not 1 <= len(a) <= 2:
            err("dec2thirtytwo", "[OutNumber,Fractions] = "
                                 "dec2thirtytwo(InNumber,Accuracy)")
        vals = arr("dec2thirtytwo", a[0], "InNumber")
        acc = arr("dec2thirtytwo", a[1], "Accuracy") \
            if len(a) > 1 else np.ones_like(vals)
        if acc.size == 1:
            acc = np.repeat(acc, vals.size).reshape(vals.shape)
        if acc.shape != vals.shape or \
                np.any(~np.isin(acc, [1, 2, 4, 10])):
            err("dec2thirtytwo", "Accuracy از {1,2,4,10} است")
        whole = np.floor(vals)
        frac = np.round((vals - whole) * 32 * acc) / acc
        carry = frac >= 32
        whole = whole + carry
        frac = np.where(carry, 0.0, frac)
        return multi_out(it, [whole, frac])

    def thirtytwo2dec(it, a):
        if len(a) != 2:
            err("thirtytwo2dec", "OutNumber = "
                                 "thirtytwo2dec(InNumber,Fractions)")
        whole = arr("thirtytwo2dec", a[0], "InNumber")
        frac = arr("thirtytwo2dec", a[1], "Fractions")
        if frac.size == 1:
            frac = np.repeat(frac, whole.size).reshape(whole.shape)
        if whole.shape != frac.shape:
            err("thirtytwo2dec", "InNumber و Fractions هم‌اندازه‌اند")
        return whole + frac / 32.0

    def todecimal(it, a):
        if not 1 <= len(a) <= 2:
            err("todecimal", "usddec = todecimal(quote,fracpart)")
        vals = arr("todecimal", a[0], "quote")
        base = scalar("todecimal", a[1], "fracpart") \
            if len(a) > 1 else 32.0
        if base <= 0:
            err("todecimal", "fracpart مثبت است")
        sign = np.sign(vals)
        mag = np.abs(vals)
        whole = np.floor(mag)
        hundredths = np.round((mag - whole) * 100)
        return sign * (whole + hundredths / base)

    def toquoted(it, a):
        if not 1 <= len(a) <= 2:
            err("toquoted", "quote = toquoted(usddec,fracpart)")
        vals = arr("toquoted", a[0], "usddec")
        base = scalar("toquoted", a[1], "fracpart") \
            if len(a) > 1 else 32.0
        if base <= 0:
            err("toquoted", "fracpart مثبت است")
        sign = np.sign(vals)
        mag = np.abs(vals)
        whole = np.floor(mag)
        frac = np.round((mag - whole) * base)
        carry = frac >= base
        whole = whole + carry
        frac = np.where(carry, 0.0, frac)
        return sign * (whole + frac / 100.0)

    # ------------------------------------------------ dates
    _FMTS = ("%d-%b-%Y", "%d-%B-%Y", "%Y-%m-%d", "%m/%d/%Y",
             "%d/%m/%Y", "%d-%b-%y", "%d %b %Y", "%Y/%m/%d")

    def _date_list(name, v, what):
        """(list of date|None, was_datetime) for scalar/vector input."""
        if isinstance(v, DateTimeArray):
            flat = np.asarray(v.data, dtype=float).ravel(order="F")
            return ([None if math.isnan(x) else
                     datetime.date.fromordinal(int(x) - 366)
                     for x in flat], True)
        if text_of(v) is not None:
            texts = [text_of(v)]
        elif isinstance(v, (CellArray, StringArray)):
            texts = [text_of(x) for x in v.flat_column_major()]
            if any(t is None for t in texts):
                err(name, f"{what} تاریخ متن یا datenum است")
        else:
            flat = arr(name, v, what, allow_nan=True).ravel(order="F")
            return ([None if math.isnan(x) else
                     datetime.date.fromordinal(int(x) - 366)
                     for x in flat], False)
        out = []
        for t in texts:
            for fmt in _FMTS:
                try:
                    out.append(datetime.datetime.strptime(
                        t.strip(), fmt).date())
                    break
                except ValueError:
                    continue
            else:
                err(name, f"{what} تاریخ خوانده نشد: {t!r}")
        return out, False

    def _shift_months(d, months, eom_anchor=False):
        total = (d.year * 12 + d.month - 1) + months
        year, month = divmod(total, 12)
        month += 1
        last = calendar.monthrange(year, month)[1]
        day = last if eom_anchor else min(d.day, last)
        return datetime.date(year, month, day)

    def _quasi_grid(anchor, period, eom_rule):
        """Quasi-coupon dates around anchor, ascending, wide enough."""
        step = 12 // period
        anchor_eom = anchor.day == calendar.monthrange(
            anchor.year, anchor.month)[1]
        eom = bool(eom_rule) and anchor_eom and anchor.day <= 30
        dates = []
        k = -240
        while k <= 240:
            dates.append(_shift_months(anchor, k * step, eom))
            k += 1
        return dates

    def cfdatesq(it, a):
        if len(a) < 2:
            err("cfdatesq", "QuasiCouponDates = "
                            "cfdatesq(Settle,Maturity,Period,Basis,"
                            "EndMonthRule,IssueDate,FirstCouponDate,"
                            "LastCouponDate,PeriodsBeforeSettle,"
                            "PeriodsAfterMaturity)")
        settles, dt_s = _date_list("cfdatesq", a[0], "Settle")
        maturities, dt_m = _date_list("cfdatesq", a[1], "Maturity")
        n = max(len(settles), len(maturities))
        if len(settles) == 1:
            settles *= n
        if len(maturities) == 1:
            maturities *= n
        if len(settles) != n or len(maturities) != n:
            err("cfdatesq", "Settle و Maturity هم‌طول یا اسکالرند")

        def opt_vec(idx, what, default):
            if len(a) <= idx or _is_empty(a[idx]):
                return [default] * n
            vals = arr("cfdatesq", a[idx], what).ravel()
            if vals.size == 1:
                return [float(vals[0])] * n
            if vals.size != n:
                err("cfdatesq", f"{what} اسکالر یا هم‌طول اوراق است")
            return [float(x) for x in vals]

        def _is_empty(v):
            if isinstance(v, (CellArray, StringArray, DateTimeArray)):
                return v.size == 0
            if text_of(v) is not None:
                return text_of(v) == ""
            try:
                return np.asarray(H["as_array"](v)).size == 0
            except Exception:
                return False

        periods = opt_vec(2, "Period", 2)
        opt_vec(3, "Basis", 0)  # validated, grid is basis-independent
        eom_rules = opt_vec(4, "EndMonthRule", 1)
        anchors = list(maturities)
        if len(a) > 7 and not _is_empty(a[7]):
            last_coupons, _ = _date_list("cfdatesq", a[7],
                                         "LastCouponDate")
            if len(last_coupons) == 1:
                last_coupons *= n
            anchors = [lc or m for lc, m in
                       zip(last_coupons, maturities)]
        before = opt_vec(8, "PeriodsBeforeSettle", 0)
        after = opt_vec(9, "PeriodsAfterMaturity", 0)
        rows = []
        for i in range(n):
            settle, maturity = settles[i], maturities[i]
            period = int(periods[i])
            if period not in (1, 2, 3, 4, 6, 12):
                err("cfdatesq", "Period از {1,2,3,4,6,12} است")
            grid = _quasi_grid(anchors[i], period, eom_rules[i])
            core = [d for d in grid if settle < d <= maturity]
            if not core and settle == maturity and settle in grid:
                core = [settle]
            idx = [grid.index(d) for d in core] if core else []
            if idx:
                lo = idx[0] - int(before[i])
                hi = idx[-1] + int(after[i])
                rows.append(grid[lo:hi + 1])
            else:
                rows.append([])
        width = max((len(r) for r in rows), default=0)
        out = np.full((n, width), np.nan)
        for i, row in enumerate(rows):
            for j, d in enumerate(row):
                out[i, j] = d.toordinal() + 366
        if dt_s or dt_m:
            return DateTimeArray(
                [[None if math.isnan(x) else x for x in row]
                 for row in out], ncols=width)
        return out

    def tmfactor(it, a):
        if len(a) != 2:
            err("tmfactor", "TMFactors = tmfactor(Settle,Maturity)")
        settles, _ = _date_list("tmfactor", a[0], "Settle")
        maturities, _ = _date_list("tmfactor", a[1], "Maturity")
        n = max(len(settles), len(maturities))
        if len(settles) == 1:
            settles *= n
        if len(maturities) == 1:
            maturities *= n
        if len(settles) != n or len(maturities) != n:
            err("tmfactor", "Settle و Maturity هم‌طول یا اسکالرند")
        out = np.empty((n, 1))
        for i in range(n):
            settle, maturity = settles[i], maturities[i]
            if settle is None or maturity is None or \
                    settle >= maturity:
                err("tmfactor", "Settle پیش از Maturity است")
            grid = _quasi_grid(maturity, 2, 1)
            future = [d for d in grid if settle < d <= maturity]
            prev = max(d for d in grid if d <= settle)
            nxt = future[0]
            frac = (nxt - settle).days / (nxt - prev).days
            out[i, 0] = frac + len(future) - 1
        return out if n > 1 else out.reshape(1, 1)

    return {
        "tick2ret": (tick2ret,
                     "Returns = tick2ret(Data,'Method','Simple')\n"
                     "سری قیمت به بازده؛ Simple یا Continuous.\n"
                     "مثال: tick2ret([100;110;99])", (-1, 2), cat),
        "ret2tick": (ret2tick,
                     "Prices = ret2tick(Returns,StartPrice)\n"
                     "سری بازده به قیمت با قیمت آغازین.\n"
                     "مثال: ret2tick([0.1;-0.1],100)", (-1, 1), cat),
        "ewstats": (ewstats,
                    "[ExpReturn,ExpCovariance,NumEffObs] = "
                    "ewstats(RetSeries,DecayFactor,WindowLength)\n"
                    "میانگین و کوواریانس وزن‌دار نمایی بازده‌ها.\n"
                    "مثال: ewstats([0.24 0.08;0.15 0.13],0.98)",
                    (-1, 3), cat),
        "inforatio": (inforatio,
                      "[Ratio,TE] = inforatio(Asset,Benchmark)\n"
                      "نسبت اطلاعات و خطای ردیابی نسبت به بنچمارک.\n"
                      "مثال: inforatio([0.01;0.03],[0.005;0.01])",
                      (-1, 2), cat),
        "lpm": (lpm,
                "Moment = lpm(Data,MAR,Order)\n"
                "گشتاور جزئی پایینی نمونه‌ای نسبت به MAR.\n"
                "مثال: lpm([0.01;-0.02;0.03],0,[0 1 2])", (-1, 1), cat),
        "elpm": (elpm,
                 "Moment = elpm(Mean,Sigma,MAR,Order)\n"
                 "گشتاور جزئی پایینی موردانتظار برای بازده نرمال.\n"
                 "مثال: elpm(0.0038,0.0229,0.0017,[0 1 2])",
                 (-1, 1), cat),
        "portalpha": (portalpha,
                      "[Alpha,RAReturn] = portalpha(Asset,Benchmark,"
                      "Cash,Choice)\n"
                      "آلفا و بازده تعدیل‌شده با ریسک (xs/sml/capm/"
                      "mm/gh1/gh2/all).\n"
                      "مثال: portalpha([0.01;0.02],[0.005;0.01],0,'mm')",
                      (-1, 2), cat),
        "cur2frac": (cur2frac,
                     "Fraction = cur2frac(Decimal,Denominator)\n"
                     "مقدار اعشاری ارز به قالب کسری متنی.\n"
                     "مثال: cur2frac(12.125,8)", (-1, 1), cat),
        "frac2cur": (frac2cur,
                     "Decimal = frac2cur(Fraction,Denominator)\n"
                     "مقدار کسری متنی ارز به اعشاری.\n"
                     "مثال: frac2cur('12.1',8)", (-1, 1), cat),
        "cur2str": (cur2str,
                    "BankText = cur2str(Value,Digits)\n"
                    "متن قالب بانکی با علامت دلار و پرانتز منفی.\n"
                    "مثال: cur2str(-826444.4456,3)", (-1, 1), cat),
        "dec2thirtytwo": (dec2thirtytwo,
                          "[OutNumber,Fractions] = "
                          "dec2thirtytwo(InNumber,Accuracy)\n"
                          "قیمت اعشاری به مظنهٔ سی‌ودوم‌ها.\n"
                          "مثال: dec2thirtytwo([101.78;102.96])",
                          (-1, 2), cat),
        "thirtytwo2dec": (thirtytwo2dec,
                          "OutNumber = thirtytwo2dec(InNumber,"
                          "Fractions)\n"
                          "مظنهٔ سی‌ودوم‌ها به قیمت اعشاری.\n"
                          "مثال: thirtytwo2dec(101,25)", (-1, 1), cat),
        "todecimal": (todecimal,
                      "usddec = todecimal(quote,fracpart)\n"
                      "مظنهٔ کسری (پیش‌فرض سی‌ودوم) به اعشاری.\n"
                      "مثال: todecimal(100.05)", (-1, 1), cat),
        "toquoted": (toquoted,
                     "quote = toquoted(usddec,fracpart)\n"
                     "قیمت اعشاری به مظنهٔ کسری (پیش‌فرض سی‌ودوم).\n"
                     "مثال: toquoted(101.625,8)", (-1, 1), cat),
        "cfdatesq": (cfdatesq,
                     "QuasiCouponDates = cfdatesq(Settle,Maturity,"
                     "Period,Basis,EndMonthRule)\n"
                     "تاریخ‌های شبه‌کوپن اوراق با درآمد ثابت.\n"
                     "مثال: cfdatesq('14-Mar-1997','30-Nov-1998',2,0,1)",
                     (-1, 1), cat),
        "tmfactor": (tmfactor,
                     "TMFactors = tmfactor(Settle,Maturity)\n"
                     "عامل زمانی نیم‌ساله از تسویه تا سررسید.\n"
                     "مثال: tmfactor('1-Jan-2015','1-Jan-2016')",
                     (-1, 1), cat),
    }
