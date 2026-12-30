# -*- coding: utf-8 -*-
"""گام ۱۱۵۸ — خانوادهٔ مالی: بستن رده‌های فازینگ ۱۱۵۳
(لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از اصلاح، همان
اسکریپت fuzz/fuzz1153.py با بذر 11531153 روی همین ماشین:
۵٬۰۷۱ مورد، ۱۳٬۰۷۴ عنصر، ۱٬۱۴۷ ناهمخوانی در ۱۳ رده
(D01 تا D13). mr.py دست نخورد.

بسته‌شده با پیاده‌سازی عددی مستند:
- D01 price2ret و D02 ret2price: بازده و قیمت عددی
  (Continuous پیش‌فرض، Periodic، زمان‌های اختیاری و خروجی
  دوم زمان) به‌جای ساختار رجیستری گام ۸۲۵.
- D03 movavg: صورت مالی مستند movavg(Data,type,windowSize)
  با هر هشت نوع، بی‌شکستن پیش‌بینی‌گر صنایع movavg(demand,k)
  که به زنجیرهٔ زیر واگذار می‌شود.
- D04 cfdur و cfconv: صورت مستند چهارورودی
  (CFlowAmounts,CFlowDates,Yield,Freq)؛ صورت دوورودی
  دوره‌ای پیشین واگذار می‌شود.
- D10 هر ۲۴ نام شاخص فنی، D11 هر ۲۰ نام قیمت‌گذاری درختی
  و اگزوتیک و D12 هر ۱۰ نام منحنی بازده با هستهٔ عددی
  استاندارد ثبت شدند (محدودیت‌های صادقانه در یادداشت گام).
- D13 effrr و nomrr برداری با پخش هم‌شکل ورودی‌ها.

پنج رده اوراکل‌غلط‌اند و با سند رسمی رد شدند، نه بسته
(جزئیات و مثال‌های مستند در notes/compat/compat1158-fa.md):
D05 annuterm (قرارداد پس‌انداز مستند)، D06 payuni (پرداخت
یکنواخت روی len(CashFlow)-1 دوره)، D07 tbillyield2disc
(Type پیش‌فرض ۱ یعنی بازده بازار پول)، D08 xirr (Basis
پیش‌فرض ۰ واقعی/واقعی، نه واقعی/365) و D09 mirr (برش
نامثبت به صفر مستند است).

چرا رهگیری call_named: این ماژول در ترتیب الفبایی بارگذاری
پیش از ext_compat825 (مالک رجیستری price2ret/ret2price) و
ext_compat285 (effrr/nomrr) می‌نشیند، پس ثبت سادهٔ ورودی
با ثبت دیرتر آن‌ها بازنویسی می‌شد؛ رهگیری صورت‌های معیوب
را پیش از زنجیرهٔ زیر اصلاح می‌کند و بقیه را واگذار
می‌کند (الگوی ext_compat1152). نام‌های تازه با register
ثبت می‌شوند. وابستگی تازه جز numpy و scipy نیست.
"""
import datetime
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    import mr as _mr

    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for nm in names:
            CATEGORY[nm] = title
    CAT = CATEGORY.get("irr", "اقتصاد مهندسی و مالی")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def numeric(v):
        if text_of(v) is not None:
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except Exception:
            return None
        if a.dtype == object or np.iscomplexobj(a):
            return None
        try:
            return a.astype(float)
        except (TypeError, ValueError):
            return None

    def mat(name, v, what="Data"):
        a = numeric(v)
        if a is None or a.ndim != 2:
            err(name, f"{what} ماتریس عددی است")
        return a

    def scalar(name, v, what="مقدار"):
        a = numeric(v)
        if a is None or a.size != 1:
            err(name, f"{what} عدد اسکالر است")
        return float(a.ravel()[0])

    def is_empty(v):
        a = numeric(v)
        return a is not None and a.size == 0

    def out(x):
        return np.array([[float(x)]])

    # ------------------------------------------ D01/D02 returns
    def _method(name, v):
        t = text_of(v)
        if t is None:
            err(name, "Method متن است: 'Continuous' یا 'Periodic'")
        canon = {"continuous": "Continuous",
                 "periodic": "Periodic",
                 "simple": "Periodic"}.get(t.strip().lower())
        if canon is None:
            err(name, "Method باید Continuous یا Periodic باشد")
        return canon

    def h_price2ret(it, a, requested):
        name = "price2ret"
        if not 1 <= len(a) <= 3:
            err(name, "یک تا سه ورودی می‌خواهد: "
                "[RetSeries,RetTimes] = price2ret(TickSeries,"
                "TickTimes,Method)")
        prices = mat(name, a[0], "TickSeries")
        times = None
        method = "Continuous"
        rest = list(a[1:])
        if rest and text_of(rest[0]) is not None:
            method = _method(name, rest.pop(0))
        if rest:
            if not is_empty(rest[0]):
                times = mat(name, rest[0], "TickTimes")
                if times.size != prices.shape[0]:
                    err(name, "TickTimes هم‌طول شمار سطرهای "
                        "TickSeries است")
                times = times.reshape(-1, 1)
            rest.pop(0)
        if rest:
            method = _method(name, rest.pop(0))
        if prices.size and np.any(prices <= 0):
            err(name, "TickSeries مثبت لازم است")
        if prices.shape[0] < 2:
            rets = np.empty((0, prices.shape[1]))
        elif method == "Continuous":
            rets = np.log(prices[1:] / prices[:-1])
        else:
            rets = prices[1:] / prices[:-1] - 1
        if requested > 1:
            if times is None:
                err(name, "خروجی دوم RetTimes وقتی هست که "
                    "TickTimes داده شود")
            return multi_out(it, [rets, times[1:]])
        return rets

    def h_ret2price(it, a, requested):
        name = "ret2price"
        if not 1 <= len(a) <= 4:
            err(name, "یک تا چهار ورودی می‌خواهد: "
                "[TickSeries,TickTimes] = ret2price(RetSeries,"
                "StartPrice,RetTimes,Method)")
        rets = mat(name, a[0], "RetSeries")
        start = np.ones((1, rets.shape[1]))
        times = None
        method = "Continuous"
        rest = list(a[1:])
        if rest and text_of(rest[0]) is None \
                and not is_empty(rest[0]):
            s = mat(name, rest.pop(0), "StartPrice")
            if s.size == 1:
                start = np.full((1, rets.shape[1]),
                                float(s.ravel()[0]))
            elif s.size == rets.shape[1]:
                start = s.reshape(1, -1)
            else:
                err(name, "StartPrice اسکالر یا بردار هم‌شمار "
                    "ستون‌های RetSeries است")
        elif rest and is_empty(rest[0]):
            rest.pop(0)
        if rest and text_of(rest[0]) is not None:
            method = _method(name, rest.pop(0))
        if rest:
            if not is_empty(rest[0]):
                times = mat(name, rest[0], "RetTimes")
                if times.size != rets.shape[0]:
                    err(name, "RetTimes هم‌طول شمار سطرهای "
                        "RetSeries است")
                times = times.reshape(-1, 1)
            rest.pop(0)
        if rest:
            method = _method(name, rest.pop(0))
        if np.any(start <= 0):
            err(name, "StartPrice مثبت لازم است")
        if method == "Continuous":
            growth = np.exp(np.cumsum(rets, axis=0))
        else:
            growth = np.cumprod(1 + rets, axis=0)
        prices = np.vstack([start, start * growth])
        if requested > 1:
            if times is None:
                err(name, "خروجی دوم TickTimes وقتی هست که "
                    "RetTimes داده شود")
            if len(times) > 1:
                first = times[0] - (times[1] - times[0])
            elif len(times) == 1:
                first = times[0] - 1
            else:
                first = np.array([[0.0]])
            tick_times = np.vstack([first.reshape(1, 1), times]) \
                if len(times) else first.reshape(1, 1)
            return multi_out(it, [prices, tick_times])
        return prices

    # ------------------------------------------ D03 movavg
    def _ema(x, alpha, seed_first=True):
        y = np.empty_like(x, dtype=float)
        y[0] = x[0]
        for i in range(1, len(x)):
            y[i] = alpha * x[i] + (1 - alpha) * y[i - 1]
        return y

    def _weighted_ma(x, w):
        k = len(w)
        y = np.full(len(x), np.nan)
        if len(x) >= k:
            conv = np.convolve(x, w[::-1], mode="valid") \
                / w.sum()
            y[k - 1:] = conv
        return y

    def _movavg_col(x, typ, k, weights):
        n = len(x)
        if typ == "exponential":
            return _ema(x, 2.0 / (k + 1))
        if typ == "modified":
            y = np.full(n, np.nan)
            if n >= k:
                y[k - 1] = x[:k].mean()
                for i in range(k, n):
                    y[i] = (y[i - 1] * (k - 1) + x[i]) / k
            return y
        if typ == "custom":
            return _weighted_ma(x, weights)
        idx = np.arange(1, k + 1, dtype=float)
        w = {"simple": np.ones(k),
             "linear": idx,
             "square": idx ** 2,
             "square-root": np.sqrt(idx),
             "triangular": np.minimum(idx, k + 1 - idx)}[typ]
        return _weighted_ma(x, w)

    def h_movavg(it, a, requested):
        name = "movavg"
        if len(a) == 2 and text_of(a[1]) is None:
            return None  # IE demand forecaster: delegate
        if len(a) != 3:
            err(name, "صورت صنایع دو ورودی می‌خواهد: "
                "movavg(demand,k)؛ صورت مالی سه ورودی: "
                "movavg(Data,type,windowSize)")
        data = mat(name, a[0], "Data")
        t = text_of(a[1])
        if t is None:
            err(name, "type متن است")
        typ = t.strip().lower().replace("_", "-")
        types = ("simple", "square-root", "linear", "square",
                 "exponential", "triangular", "modified",
                 "custom")
        if typ not in types:
            err(name, "type یکی از simple و square-root و "
                "linear و square و exponential و triangular و "
                "modified و custom است")
        weights = None
        k = None
        if typ == "custom":
            w = mat(name, a[2], "windowSize")
            weights = w.ravel(order="F")
            if weights.size == 0 \
                    or not np.all(np.isfinite(weights)) \
                    or weights.sum() == 0:
                err(name, "وزن‌های custom متناهی با مجموع "
                    "ناصفر است")
            k = len(weights)
        else:
            kv = scalar(name, a[2], "windowSize")
            if kv != int(kv) or kv < 1:
                err(name, "windowSize عدد صحیح مثبت است")
            k = int(kv)
        row = data.shape[0] == 1 and data.shape[1] > 1
        work = data.T if row else data
        cols = [_movavg_col(work[:, j], typ, k, weights)
                for j in range(work.shape[1])]
        y = np.column_stack(cols) if cols else work.copy()
        return y.T if row else y

    # ------------------------------------------ D04 cfdur/cfconv
    def _cf_bonds(name, a):
        """(amounts, times_years, yield, freq) per bond row."""
        amounts = mat(name, a[0], "CFlowAmounts")
        dates = mat(name, a[1], "CFlowDates")
        if amounts.shape != dates.shape:
            # vector amounts with vector dates of same length
            if amounts.size == dates.size and min(
                    amounts.shape) == 1:
                amounts = amounts.reshape(1, -1) \
                    if amounts.shape[0] == 1 else \
                    amounts.reshape(1, -1)
                dates = dates.reshape(1, -1)
            else:
                err(name, "اندازهٔ CFlowDates با CFlowAmounts "
                    "نمی‌خواند")
        elif min(amounts.shape) == 1:
            amounts = amounts.reshape(1, -1)
            dates = dates.reshape(1, -1)
        yld = mat(name, a[2], "Yield").ravel()
        if yld.size not in (1, amounts.shape[0]):
            err(name, "Yield اسکالر یا بردار هم‌شمار سطرهاست")
        freq = 2.0
        if len(a) > 3:
            freq = scalar(name, a[3], "Freq")
            if freq <= 0:
                err(name, "Freq مثبت است")
        bonds = []
        for i in range(amounts.shape[0]):
            cf = amounts[i]
            d = dates[i]
            keep = np.isfinite(cf) & np.isfinite(d)
            cf, d = cf[keep], d[keep]
            if cf.size == 0:
                err(name, "جریان نقدی تهی نیست")
            if np.max(np.abs(d)) > 10000:
                # serial dates: years from the first date,
                # actual/actual approximated by mean year
                t = (d - d[0]) / 365.2425
            else:
                t = d.astype(float)
            yy = float(yld[0] if yld.size == 1 else yld[i])
            if yy <= -freq:
                err(name, "Yield بزرگ‌تر از ‎-Freq‎ است")
            bonds.append((cf, t, yy))
        return bonds, freq

    def h_cfdur(it, a, requested):
        name = "cfdur"
        if len(a) == 2:
            return None  # periodic form: delegate
        if not 3 <= len(a) <= 6:
            err(name, "سه تا شش ورودی می‌خواهد: "
                "[Duration,ModDuration] = cfdur(CFlowAmounts,"
                "CFlowDates,Yield,Freq,Basis,EndMonthRule)")
        bonds, freq = _cf_bonds(name, a)
        durs, mods = [], []
        for cf, t, yy in bonds:
            pv = cf / (1 + yy / freq) ** (freq * t)
            price = pv.sum()
            if price == 0:
                err(name, "ارزش فعلی جریان صفر است؛ مدت "
                    "تعریف نمی‌شود")
            mac = float(np.sum(t * pv) / price)
            durs.append([mac])
            mods.append([mac / (1 + yy / freq)])
        return multi_out(it, [np.array(durs), np.array(mods)])

    def h_cfconv(it, a, requested):
        name = "cfconv"
        if len(a) == 2:
            return None
        if not 3 <= len(a) <= 6:
            err(name, "سه تا شش ورودی می‌خواهد: "
                "CFlowConvexity = cfconv(CFlowAmounts,"
                "CFlowDates,Yield,Freq,Basis,EndMonthRule)")
        bonds, freq = _cf_bonds(name, a)
        convs = []
        for cf, t, yy in bonds:
            pv = cf / (1 + yy / freq) ** (freq * t)
            price = pv.sum()
            if price == 0:
                err(name, "ارزش فعلی جریان صفر است؛ تحدب "
                    "تعریف نمی‌شود")
            conv = float(np.sum(cf * t * (t + 1 / freq)
                                / (1 + yy / freq)
                                ** (freq * t + 2)) / price)
            convs.append([conv])
        return np.array(convs)

    # ------------------------------------------ D13 effrr/nomrr
    def _eff_nom(name, a, effective):
        if len(a) != 2:
            err(name, f"دو ورودی می‌خواهد: {name}(Rate,"
                "NumPeriods)" if effective else
                f"دو ورودی می‌خواهد: {name}(EffectiveRate,"
                "NumPeriods)")
        r = mat(name, a[0], "Rate")
        m = mat(name, a[1], "NumPeriods")
        try:
            r, m = np.broadcast_arrays(r, m)
        except ValueError:
            err(name, "Rate و NumPeriods هم‌شکل یا پخش‌پذیر "
                "است")
        if np.any(m != np.round(m)) or np.any(m < 1):
            err(name, "NumPeriods عدد صحیح مثبت است")
        if effective:
            if np.any(r <= -m):
                err(name, "Rate بزرگ‌تر از ‎-NumPeriods‎ است")
            return (1 + r / m) ** m - 1
        if np.any(r <= -1):
            err(name, "EffectiveRate بزرگ‌تر از ‎-1‎ است")
        return m * ((1 + r) ** (1.0 / m) - 1)

    def h_effrr(it, a, requested):
        return _eff_nom("effrr", a, True)

    def h_nomrr(it, a, requested):
        return _eff_nom("nomrr", a, False)

    HANDLERS = {
        "price2ret": h_price2ret,
        "ret2price": h_ret2price,
        "movavg": h_movavg,
        "cfdur": h_cfdur,
        "cfconv": h_cfconv,
        "effrr": h_effrr,
        "nomrr": h_nomrr,
    }

    _ORIG = {}

    def install_patches():
        if getattr(_mr, "_compat1158_installed", False):
            return
        _mr._compat1158_installed = True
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
    # Original builtin functions for the delegated forms,
    # captured before our entries replace the BUILTINS slots
    # (delegating through call_named would re-enter our own
    # entry lambda and recurse).
    ORIG_FN = {nm: _mr.BUILTINS.get(nm)
               for nm in ("movavg", "cfdur", "cfconv")}

    # ------------------------------------------ D10 indicators
    def cols_of(name, v, what="Data"):
        a = mat(name, v, what)
        if a.shape[0] == 1 and a.shape[1] > 1:
            return a.T, True
        return a, False

    def finish(y, row):
        return y.T if row else y

    def window_of(name, a, idx, default):
        if len(a) <= idx or is_empty(a[idx]):
            return default
        k = scalar(name, a[idx], "WindowSize")
        if k != int(k) or k < 1:
            err(name, "WindowSize عدد صحیح مثبت است")
        return int(k)

    def sma_col(x, k):
        return _weighted_ma(x, np.ones(k))

    def ema_col(x, k):
        return _ema(x, 2.0 / (k + 1))

    def per_col(data, fn):
        return np.column_stack([fn(data[:, j])
                                for j in range(data.shape[1])])

    def b_rsindex(it, a):
        name = "rsindex"
        if not 1 <= len(a) <= 2:
            err(name, "RSI = rsindex(Data,WindowSize)")
        data, row = cols_of(name, a[0])
        k = window_of(name, a, 1, 14)

        def rsi(x):
            y = np.full(len(x), np.nan)
            if len(x) <= k:
                return y
            d = np.diff(x)
            gain = np.maximum(d, 0)
            loss = np.maximum(-d, 0)
            ag = gain[:k].mean()
            al = loss[:k].mean()
            for i in range(k, len(x)):
                if i > k:
                    ag = (ag * (k - 1) + gain[i - 1]) / k
                    al = (al * (k - 1) + loss[i - 1]) / k
                y[i] = 100.0 if al == 0 else \
                    100 - 100 / (1 + ag / al)
            return y
        return finish(per_col(data, rsi), row)

    def b_macd(it, a):
        name = "macd"
        if not 1 <= len(a) <= 4:
            err(name, "[MACDLine,SignalLine,MACDHist] = "
                "macd(Data,ShortPeriod,LongPeriod,SignalPeriod)")
        data, row = cols_of(name, a[0])
        ks = window_of(name, a, 1, 12)
        kl = window_of(name, a, 2, 26)
        kg = window_of(name, a, 3, 9)
        line = per_col(data, lambda x: ema_col(x, ks)
                       - ema_col(x, kl))
        signal = per_col(line, lambda x: ema_col(x, kg))
        hist = line - signal
        return multi_out(it, [finish(line, row),
                              finish(signal, row),
                              finish(hist, row)])

    def b_bollinger(it, a):
        name = "bollinger"
        if not 1 <= len(a) <= 3:
            err(name, "[Mid,Upper,Lower] = bollinger(Data,"
                "WindowSize,NumStd)")
        data, row = cols_of(name, a[0])
        k = window_of(name, a, 1, 20)
        nstd = scalar(name, a[2], "NumStd") if len(a) > 2 \
            else 2.0

        def bands(x):
            mid = sma_col(x, k)
            sd = np.full(len(x), np.nan)
            for i in range(k - 1, len(x)):
                sd[i] = np.std(x[i - k + 1:i + 1], ddof=1) \
                    if k > 1 else 0.0
            return mid, mid + nstd * sd, mid - nstd * sd
        mids, ups, lows = [], [], []
        for j in range(data.shape[1]):
            m, u, l = bands(data[:, j])
            mids.append(m); ups.append(u); lows.append(l)
        return multi_out(it, [finish(np.column_stack(mids), row),
                              finish(np.column_stack(ups), row),
                              finish(np.column_stack(lows), row)])

    def hlc(name, a, need_vol=False):
        need = 4 if need_vol else 3
        if len(a) < need:
            err(name, "High و Low و Close"
                + (" و Volume" if need_vol else "") + " لازم است")
        parts = []
        row = False
        for i, what in enumerate(
                ("High", "Low", "Close", "Volume")[:need]):
            d, r = cols_of(name, a[i], what)
            parts.append(d)
            row = row or r
        n = parts[0].shape[0]
        if any(p.shape[0] != n for p in parts):
            err(name, "ورودی‌ها هم‌طول است")
        return parts, row

    def roll_extreme(x, k, fn):
        y = np.full(len(x), np.nan)
        for i in range(k - 1, len(x)):
            y[i] = fn(x[i - k + 1:i + 1])
        return y

    def b_stochosc(it, a):
        name = "stochosc"
        (hi, lo, cl), row = hlc(name, a)
        k = window_of(name, a, 3, 14)
        kk = window_of(name, a, 4, 3)
        kd = window_of(name, a, 5, 3)

        def stoch(j):
            hh = roll_extreme(hi[:, j], k, np.max)
            ll = roll_extreme(lo[:, j], k, np.min)
            rng = hh - ll
            raw = np.where(rng > 0,
                           100 * (cl[:, j] - ll)
                           / np.where(rng > 0, rng, 1), np.nan)
            pk = sma_col(np.nan_to_num(raw), kk)
            pk[:k + kk - 2] = np.nan
            pd = sma_col(np.nan_to_num(pk), kd)
            pd[:k + kk + kd - 3] = np.nan
            return pk, pd
        pks, pds = zip(*(stoch(j)
                         for j in range(hi.shape[1])))
        return multi_out(it, [finish(np.column_stack(pks), row),
                              finish(np.column_stack(pds), row)])

    def b_willpctr(it, a):
        name = "willpctr"
        (hi, lo, cl), row = hlc(name, a)
        k = window_of(name, a, 3, 14)

        def wp(j):
            hh = roll_extreme(hi[:, j], k, np.max)
            ll = roll_extreme(lo[:, j], k, np.min)
            rng = hh - ll
            return np.where(rng > 0,
                            -100 * (hh - cl[:, j])
                            / np.where(rng > 0, rng, 1), np.nan)
        return finish(np.column_stack(
            [wp(j) for j in range(hi.shape[1])]), row)

    def _vol_index(name, a, positive):
        if len(a) != 2:
            err(name, f"Index = {name}(Close,Volume)")
        cl, row = cols_of(name, a[0], "Close")
        vol, _ = cols_of(name, a[1], "Volume")
        if cl.shape != vol.shape:
            err(name, "Close و Volume هم‌اندازه است")

        def idx(j):
            x, v = cl[:, j], vol[:, j]
            y = np.empty(len(x))
            y[0] = 1000.0
            for i in range(1, len(x)):
                move = (v[i] > v[i - 1]) if positive \
                    else (v[i] < v[i - 1])
                ret = x[i] / x[i - 1] - 1 if x[i - 1] != 0 \
                    else 0.0
                y[i] = y[i - 1] * (1 + ret) if move \
                    else y[i - 1]
            return y
        return finish(np.column_stack(
            [idx(j) for j in range(cl.shape[1])]), row)

    def b_negvolidx(it, a):
        return _vol_index("negvolidx", a, False)

    def b_posvolidx(it, a):
        return _vol_index("posvolidx", a, True)

    def b_onbalvol(it, a):
        name = "onbalvol"
        if len(a) != 2:
            err(name, "OBV = onbalvol(Close,Volume)")
        cl, row = cols_of(name, a[0], "Close")
        vol, _ = cols_of(name, a[1], "Volume")

        def obv(j):
            x, v = cl[:, j], vol[:, j]
            sign = np.ones(len(x))
            sign[1:] = np.sign(np.diff(x))
            return np.cumsum(sign * v)
        return finish(np.column_stack(
            [obv(j) for j in range(cl.shape[1])]), row)

    def _adl(hi, lo, cl, vol, j):
        rng = hi[:, j] - lo[:, j]
        mfm = np.where(rng > 0,
                       ((cl[:, j] - lo[:, j])
                        - (hi[:, j] - cl[:, j]))
                       / np.where(rng > 0, rng, 1), 0.0)
        return np.cumsum(mfm * vol[:, j])

    def b_adline(it, a):
        name = "adline"
        (hi, lo, cl, vol), row = hlc(name, a, need_vol=True)
        return finish(np.column_stack(
            [_adl(hi, lo, cl, vol, j)
             for j in range(hi.shape[1])]), row)

    def _ad_osc(name, a):
        (hi, lo, cl, vol), row = hlc(name, a, need_vol=True)
        ks = window_of(name, a, 4, 3)
        kl = window_of(name, a, 5, 10)
        cols = []
        for j in range(hi.shape[1]):
            adl = _adl(hi, lo, cl, vol, j)
            cols.append(ema_col(adl, ks) - ema_col(adl, kl))
        return finish(np.column_stack(cols), row)

    def b_chaikosc(it, a):
        return _ad_osc("chaikosc", a)

    def b_adosc(it, a):
        return _ad_osc("adosc", a)

    def b_chaikvolat(it, a):
        name = "chaikvolat"
        if len(a) < 2:
            err(name, "Volatility = chaikvolat(High,Low,"
                "WindowSize,RateOfChange)")
        hi, row = cols_of(name, a[0], "High")
        lo, _ = cols_of(name, a[1], "Low")
        k = window_of(name, a, 2, 10)
        roc = window_of(name, a, 3, 10)

        def cv(j):
            em = ema_col(hi[:, j] - lo[:, j], k)
            y = np.full(len(em), np.nan)
            y[roc:] = 100 * (em[roc:] - em[:-roc]) \
                / np.where(em[:-roc] != 0, em[:-roc], np.nan)
            return y
        return finish(np.column_stack(
            [cv(j) for j in range(hi.shape[1])]), row)

    def b_tsmom(it, a):
        name = "tsmom"
        if not 1 <= len(a) <= 2:
            err(name, "Momentum = tsmom(Data,WindowSize)")
        data, row = cols_of(name, a[0])
        k = window_of(name, a, 1, 1)

        def mom(x):
            y = np.full(len(x), np.nan)
            y[k:] = x[k:] - x[:-k]
            return y
        return finish(per_col(data, mom), row)

    def b_tsaccel(it, a):
        name = "tsaccel"
        if not 1 <= len(a) <= 2:
            err(name, "Acceleration = tsaccel(Data,WindowSize)")
        data, row = cols_of(name, a[0])
        k = window_of(name, a, 1, 1)

        def acc(x):
            y = np.full(len(x), np.nan)
            if len(x) > 2 * k:
                y[2 * k:] = (x[2 * k:] - x[k:-k]) \
                    - (x[k:-k] - x[:-2 * k])
            return y
        return finish(per_col(data, acc), row)

    def b_williamsad(it, a):
        name = "williamsad"
        (hi, lo, cl), row = hlc(name, a)

        def wad(j):
            y = np.zeros(len(cl))
            for i in range(1, len(cl)):
                if cl[i, j] > cl[i - 1, j]:
                    step = cl[i, j] - min(lo[i, j],
                                          cl[i - 1, j])
                elif cl[i, j] < cl[i - 1, j]:
                    step = cl[i, j] - max(hi[i, j],
                                          cl[i - 1, j])
                else:
                    step = 0.0
                y[i] = y[i - 1] + step
            return y
        return finish(np.column_stack(
            [wad(j) for j in range(cl.shape[1])]), row)

    def _hhigh_llow(name, a, fn):
        if not 1 <= len(a) <= 2:
            err(name, f"y = {name}(Data,WindowSize)")
        data, row = cols_of(name, a[0])
        k = window_of(name, a, 1, 14)
        return finish(per_col(
            data, lambda x: roll_extreme(x, k, fn)), row)

    def b_hhigh(it, a):
        return _hhigh_llow("hhigh", a, np.max)

    def b_llow(it, a):
        return _hhigh_llow("llow", a, np.min)

    def b_medprice(it, a):
        name = "medprice"
        if len(a) != 2:
            err(name, "MedianPrice = medprice(High,Low)")
        hi, row = cols_of(name, a[0], "High")
        lo, _ = cols_of(name, a[1], "Low")
        return finish((hi + lo) / 2, row)

    def b_typprice(it, a):
        name = "typprice"
        (hi, lo, cl), row = hlc(name, a)
        return finish((hi + lo + cl) / 3, row)

    def b_tpvi(it, a):
        name = "tpvi"
        if not 2 <= len(a) <= 3:
            err(name, "TPVI = tpvi(Close,Volume,WindowSize)")
        cl, row = cols_of(name, a[0], "Close")
        vol, _ = cols_of(name, a[1], "Volume")
        k = window_of(name, a, 2, 5)

        def tp(j):
            sign = np.ones(len(cl))
            sign[1:] = np.sign(np.diff(cl[:, j]))
            return sma_col(sign * vol[:, j], k)
        return finish(np.column_stack(
            [tp(j) for j in range(cl.shape[1])]), row)

    def b_trix(it, a):
        name = "trix"
        if not 1 <= len(a) <= 2:
            err(name, "TRIX = trix(Data,WindowSize)")
        data, row = cols_of(name, a[0])
        k = window_of(name, a, 1, 15)

        def tr(x):
            e = ema_col(ema_col(ema_col(x, k), k), k)
            y = np.full(len(x), np.nan)
            y[1:] = 100 * (e[1:] / e[:-1] - 1)
            return y
        return finish(per_col(data, tr), row)

    def b_aroon(it, a):
        name = "aroon"
        if not 2 <= len(a) <= 3:
            err(name, "[AroonUp,AroonDown] = aroon(High,Low,"
                "WindowSize)")
        hi, row = cols_of(name, a[0], "High")
        lo, _ = cols_of(name, a[1], "Low")
        k = window_of(name, a, 2, 25)

        def ar(j):
            up = np.full(len(hi), np.nan)
            dn = np.full(len(hi), np.nan)
            for i in range(k - 1, len(hi)):
                seg_h = hi[i - k + 1:i + 1, j]
                seg_l = lo[i - k + 1:i + 1, j]
                since_h = k - 1 - int(np.argmax(seg_h))
                since_l = k - 1 - int(np.argmin(seg_l))
                up[i] = 100 * (k - since_h) / k
                dn[i] = 100 * (k - since_l) / k
            return up, dn
        ups, dns = zip(*(ar(j) for j in range(hi.shape[1])))
        return multi_out(it, [finish(np.column_stack(ups), row),
                              finish(np.column_stack(dns), row)])

    def _dirmov(name, a):
        (hi, lo, cl), row = hlc(name, a)
        k = window_of(name, a, 3, 14)

        def dm(j):
            n = len(cl)
            pdi = np.full(n, np.nan)
            mdi = np.full(n, np.nan)
            if n <= k:
                return pdi, mdi
            up = np.diff(hi[:, j])
            dn = -np.diff(lo[:, j])
            pdm = np.where((up > dn) & (up > 0), up, 0.0)
            mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
            tr = np.maximum(
                hi[1:, j] - lo[1:, j],
                np.maximum(np.abs(hi[1:, j] - cl[:-1, j]),
                           np.abs(lo[1:, j] - cl[:-1, j])))
            str_ = tr[:k].sum()
            sp = pdm[:k].sum()
            sm = mdm[:k].sum()
            for i in range(k, n):
                if i > k:
                    str_ = str_ - str_ / k + tr[i - 1]
                    sp = sp - sp / k + pdm[i - 1]
                    sm = sm - sm / k + mdm[i - 1]
                if str_ > 0:
                    pdi[i] = 100 * sp / str_
                    mdi[i] = 100 * sm / str_
            return pdi, mdi
        ps, ms = zip(*(dm(j) for j in range(cl.shape[1])))
        return np.column_stack(ps), np.column_stack(ms), row, k

    def b_dirmov(it, a):
        pdi, mdi, row, _k = _dirmov("dirmov", a)
        return multi_out(it, [finish(pdi, row),
                              finish(mdi, row)])

    def b_diridx(it, a):
        pdi, mdi, row, k = _dirmov("diridx", a)

        def adx(j):
            p, m = pdi[:, j], mdi[:, j]
            dx = 100 * np.abs(p - m) \
                / np.where(p + m > 0, p + m, np.nan)
            y = np.full(len(dx), np.nan)
            start = 2 * k - 1
            if len(dx) > start:
                y[start] = np.nanmean(dx[k:start + 1])
                for i in range(start + 1, len(dx)):
                    y[i] = (y[i - 1] * (k - 1) + dx[i]) / k
            return y
        adx_m = np.column_stack(
            [adx(j) for j in range(pdi.shape[1])])
        return multi_out(it, [finish(adx_m, row),
                              finish(pdi, row),
                              finish(mdi, row)])

    # ------------------------------------------ D12 yield curve
    def _curve_parse(name, a):
        """-> (dates, rates, settle, compounding)."""
        if len(a) < 2:
            err(name, "دادهٔ منحنی و Settle لازم است")
        first = mat(name, a[0], "CurveData")
        rest = list(a[1:])
        if first.shape[1] == 2 and first.shape[0] >= 1 \
                and np.max(np.abs(first[:, 0])) > 10000:
            dates = first[:, 0]
            rates = first[:, 1]
        else:
            rates = first.ravel(order="F")
            if not rest:
                err(name, "CurveDates لازم است")
            dates = mat(name, rest.pop(0),
                        "CurveDates").ravel(order="F")
            if len(dates) != len(rates):
                err(name, "CurveDates هم‌طول نرخ‌هاست")
        if not rest:
            err(name, "Settle لازم است")
        settle = scalar(name, rest.pop(0), "Settle")
        comp = 2.0
        if rest and not is_empty(rest[0]):
            comp = scalar(name, rest.pop(0), "Compounding")
        order = np.argsort(dates)
        return dates[order], rates[order], settle, comp

    def _years(dates, settle):
        return (np.asarray(dates, float) - settle) / 365.2425

    def _disc_of(z, t, comp):
        z = np.asarray(z, float)
        t = np.asarray(t, float)
        if comp == -1:
            return np.exp(-z * t)
        if comp == 0:
            return 1.0 / (1 + z * t)
        return (1 + z / comp) ** (-comp * t)

    def _zero_of(disc, t, comp):
        disc = np.asarray(disc, float)
        t = np.asarray(t, float)
        if comp == -1:
            return -np.log(disc) / t
        if comp == 0:
            return (1.0 / disc - 1) / t
        return comp * (disc ** (-1.0 / (comp * t)) - 1)

    def _interp_disc(t_known, disc_known, t):
        """Log-linear discount interpolation, flat zero
        extrapolation."""
        t_known = np.asarray(t_known, float)
        disc_known = np.asarray(disc_known, float)
        if len(t_known) == 0:
            return np.ones_like(np.asarray(t, float))
        logd = np.log(np.maximum(disc_known, 1e-300))
        tt = np.asarray(t, float)
        y = np.interp(tt, t_known, logd)
        left = tt < t_known[0]
        if np.any(left) and t_known[0] > 0:
            y[left] = logd[0] * tt[left] / t_known[0]
        right = tt > t_known[-1]
        if np.any(right) and t_known[-1] > 0:
            y[right] = logd[-1] * tt[right] / t_known[-1]
        return np.exp(y)

    def b_zero2disc(it, a):
        name = "zero2disc"
        dates, z, settle, comp = _curve_parse(name, a)
        disc = _disc_of(z, _years(dates, settle), comp)
        return multi_out(it, [disc.reshape(-1, 1),
                              dates.reshape(-1, 1)])

    def b_disc2zero(it, a):
        name = "disc2zero"
        dates, disc, settle, comp = _curve_parse(name, a)
        z = _zero_of(disc, _years(dates, settle), comp)
        return multi_out(it, [z.reshape(-1, 1),
                              dates.reshape(-1, 1)])

    def b_zero2fwd(it, a):
        name = "zero2fwd"
        dates, z, settle, comp = _curve_parse(name, a)
        t = _years(dates, settle)
        disc = _disc_of(z, t, comp)
        fwd = np.empty(len(t))
        prev_t, prev_d = 0.0, 1.0
        for i in range(len(t)):
            dt = t[i] - prev_t
            ratio = prev_d / disc[i]
            if comp == -1:
                fwd[i] = math.log(ratio) / dt
            elif comp == 0:
                fwd[i] = (ratio - 1) / dt
            else:
                fwd[i] = comp * (ratio ** (1.0 / (comp * dt))
                                 - 1)
            prev_t, prev_d = t[i], disc[i]
        return multi_out(it, [fwd.reshape(-1, 1),
                              dates.reshape(-1, 1)])

    def b_fwd2zero(it, a):
        name = "fwd2zero"
        dates, fwd, settle, comp = _curve_parse(name, a)
        t = _years(dates, settle)
        disc = np.empty(len(t))
        prev_t, prev_d = 0.0, 1.0
        for i in range(len(t)):
            dt = t[i] - prev_t
            if comp == -1:
                ratio = math.exp(fwd[i] * dt)
            elif comp == 0:
                ratio = 1 + fwd[i] * dt
            else:
                ratio = (1 + fwd[i] / comp) ** (comp * dt)
            disc[i] = prev_d / ratio
            prev_t, prev_d = t[i], disc[i]
        z = _zero_of(disc, t, comp)
        return multi_out(it, [z.reshape(-1, 1),
                              dates.reshape(-1, 1)])

    def _coupon_times(t_end, comp):
        m = comp if comp > 0 else 2.0
        n = max(1, int(round(t_end * m)))
        return np.arange(1, n + 1) / m, m

    def b_zero2pyld(it, a):
        name = "zero2pyld"
        dates, z, settle, comp = _curve_parse(name, a)
        t = _years(dates, settle)
        disc = _disc_of(z, t, comp)
        pyld = np.empty(len(t))
        for i in range(len(t)):
            cts, m = _coupon_times(t[i], comp)
            d = _interp_disc(t, disc, cts)
            pyld[i] = m * (1 - disc[i]) / d.sum()
        return multi_out(it, [pyld.reshape(-1, 1),
                              dates.reshape(-1, 1)])

    def b_pyld2zero(it, a):
        name = "pyld2zero"
        dates, pyld, settle, comp = _curve_parse(name, a)
        t = _years(dates, settle)
        m = comp if comp > 0 else 2.0
        disc = np.empty(len(t))
        for i in range(len(t)):
            cts, _ = _coupon_times(t[i], comp)

            def par_resid(d_last):
                # par: 1 = (pyld/m)*sum(disc coupons)
                #      + disc_last, intermediate coupon
                # discounts log-linear between solved points
                # and the candidate last discount
                d_all = _interp_disc(
                    np.append(t[:i], t[i]),
                    np.append(disc[:i], d_last), cts)
                return pyld[i] / m * d_all.sum() + d_last - 1

            lo, hi = 1e-12, 2.0
            for _ in range(200):
                mid = 0.5 * (lo + hi)
                if par_resid(mid) > 0:
                    hi = mid
                else:
                    lo = mid
            disc[i] = 0.5 * (lo + hi)
        z = _zero_of(disc, t, comp)
        return multi_out(it, [z.reshape(-1, 1),
                              dates.reshape(-1, 1)])

    def _bond_cashflows(maturity, coupon, settle, comp):
        m = comp if comp > 0 else 2.0
        step_days = 365.2425 / m
        dates = []
        d = maturity
        while d > settle + 1e-9:
            dates.append(d)
            d -= step_days
        dates = np.array(sorted(dates))
        cf = np.full(len(dates), 100 * coupon / m)
        if len(cf):
            cf[-1] += 100
        return dates, cf

    def _bootstrap(name, bond_data, settle, comp):
        if bond_data.ndim != 2 or bond_data.shape[1] < 3:
            err(name, "BondData سطرهای [Maturity CouponRate "
                "Price] است")
        order = np.argsort(bond_data[:, 0])
        bd = bond_data[order]
        maturities = bd[:, 0]
        t_mat = _years(maturities, settle)
        disc = np.empty(len(bd))
        for i in range(len(bd)):
            cdates, cf = _bond_cashflows(
                bd[i, 0], bd[i, 1], settle, comp)
            if len(cf) == 0:
                err(name, "سررسید پس از Settle است")
            t_cf = _years(cdates, settle)
            known_pv = float(np.sum(
                cf[:-1] * _interp_disc(t_mat[:i], disc[:i],
                                       t_cf[:-1]))) \
                if len(cf) > 1 else 0.0
            # price is per 100 face; cash flows are absolute
            disc[i] = (bd[i, 2] - known_pv) / cf[-1]
            if disc[i] <= 0:
                err(name, "قیمت اوراق با منحنی ناسازگار است")
        z = _zero_of(disc, t_mat, comp)
        return z, maturities

    def _zbt_parse(name, a):
        if len(a) < 2:
            err(name, "BondData و Settle لازم است")
        bd = mat(name, a[0], "BondData")
        settle = scalar(name, a[1], "Settle")
        comp = 2.0
        if len(a) > 2 and not is_empty(a[2]):
            comp = scalar(name, a[2], "Compounding")
        return bd, settle, comp

    def b_zbtprice(it, a):
        name = "zbtprice"
        bd, settle, comp = _zbt_parse(name, a)
        z, mats = _bootstrap(name, bd, settle, comp)
        return multi_out(it, [z.reshape(-1, 1),
                              mats.reshape(-1, 1)])

    def b_zbtyield(it, a):
        name = "zbtyield"
        bd, settle, comp = _zbt_parse(name, a)
        if bd.shape[1] < 3:
            err(name, "BondData سطرهای [Maturity CouponRate "
                "Yield] است")
        m = comp if comp > 0 else 2.0
        priced = bd.copy()
        for i in range(len(bd)):
            cdates, cf = _bond_cashflows(
                bd[i, 0], bd[i, 1], settle, comp)
            t_cf = _years(cdates, settle)
            priced[i, 2] = float(np.sum(
                cf / (1 + bd[i, 2] / m) ** (m * t_cf)))
        z, mats = _bootstrap(name, priced, settle, comp)
        return multi_out(it, [z.reshape(-1, 1),
                              mats.reshape(-1, 1)])

    def b_tbl2bond(it, a):
        name = "tbl2bond"
        if len(a) < 2:
            err(name, "BondData = tbl2bond(TBillData,Settle,"
                "Compounding,Basis)")
        td = mat(name, a[0], "TBillData")
        settle = scalar(name, a[1], "Settle")
        if td.shape[1] < 2:
            err(name, "TBillData سطرهای [Maturity Discount] "
                "است")
        days = td[:, 0] - settle
        price = 100 * (1 - td[:, 1] * days / 360)
        return np.column_stack([td[:, 0],
                                np.zeros(len(td)), price])

    def b_tr2bonds(it, a):
        name = "tr2bonds"
        if len(a) < 2:
            err(name, "BondData = tr2bonds(TreasuryData,Settle,"
                "Compounding,Basis)")
        td = mat(name, a[0], "TreasuryData")
        if td.shape[1] == 3:
            bd = td.copy()
        elif td.shape[1] >= 4:
            bd = np.column_stack([td[:, 0], td[:, 1],
                                  0.5 * (td[:, 2] + td[:, 3])])
        else:
            err(name, "TreasuryData دست‌کم سه ستون است")
        return bd[np.argsort(bd[:, 0])]

    # ------------------------------------------ D11 tree pricing
    def _norm_cdf(x):
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    def _bs(S, K, r, T, sig, q=0.0):
        if T <= 0 or sig <= 0:
            return (max(S - K, 0.0), max(K - S, 0.0))
        d1 = (math.log(S / K)
              + (r - q + 0.5 * sig ** 2) * T) \
            / (sig * math.sqrt(T))
        d2 = d1 - sig * math.sqrt(T)
        call = S * math.exp(-q * T) * _norm_cdf(d1) \
            - K * math.exp(-r * T) * _norm_cdf(d2)
        put = K * math.exp(-r * T) * _norm_cdf(-d2) \
            - S * math.exp(-q * T) * _norm_cdf(-d1)
        return call, put

    def _crr(S, K, r, T, sig, steps=200, american=False,
             put=False, q=0.0):
        if T <= 0:
            return max(K - S, 0.0) if put else max(S - K, 0.0)
        steps = max(1, int(steps))
        dt = T / steps
        u = math.exp(sig * math.sqrt(dt))
        d = 1 / u
        p = (math.exp((r - q) * dt) - d) / (u - d)
        p = min(max(p, 0.0), 1.0)
        nodes = S * u ** np.arange(steps, -1, -1) \
            * d ** np.arange(0, steps + 1)
        val = np.maximum(K - nodes, 0) if put \
            else np.maximum(nodes - K, 0)
        disc = math.exp(-r * dt)
        for i in range(steps - 1, -1, -1):
            val = disc * (p * val[:-1] + (1 - p) * val[1:])
            if american:
                nodes = S * u ** np.arange(i, -1, -1) \
                    * d ** np.arange(0, i + 1)
                ex = np.maximum(K - nodes, 0) if put \
                    else np.maximum(nodes - K, 0)
                val = np.maximum(val, ex)
        return float(val[0])

    def _struct_fields(v):
        data = getattr(v, "data", None)
        if isinstance(data, list) and data \
                and isinstance(data[0], list) and data[0] \
                and isinstance(data[0][0], dict):
            return data[0][0]
        return None

    def _field_num(fields, keys):
        for key in keys:
            if fields and key in fields:
                a = numeric(fields[key])
                if a is not None and a.size:
                    return float(a.ravel()[0])
        return None

    def _opt_parse(name, a):
        """Numeric core (S,K,r,T,sigma[,class[,q[,steps]]]) or
        spec structs followed by Price/Strike/dates/class.
        Returns dict with S,K,r,T,sig,q,put,american,steps,
        extra numeric tail."""
        nums = []
        texts = []
        S = K = r = T = sig = None
        for v in a:
            fields = _struct_fields(v)
            if fields is not None:
                r = _field_num(fields, ("Rates", "Rate")) or r
                S = _field_num(fields, ("AssetPrice", "Price",
                                        "Spot")) or S
                sig = _field_num(fields, ("Sigma", "Volatility",
                                          "Vol")) or sig
                K = _field_num(fields, ("Strike",)) or K
                continue
            t = text_of(v)
            if t is not None:
                texts.append(t.strip().lower())
                continue
            arr = numeric(v)
            if arr is not None and arr.size == 1:
                nums.append(float(arr.ravel()[0]))
            elif arr is not None:
                nums.extend(float(x) for x in arr.ravel())
        put = any("put" in t for t in texts)
        american = any("amer" in t for t in texts)
        if S is None and len(nums) >= 5:
            S, K, r, T, sig = nums[:5]
            nums = nums[5:]
        elif nums:
            # spec form tail: Price, Strike, Settle, Maturity
            if S is None and nums:
                S = nums.pop(0)
            if K is None and nums:
                K = nums.pop(0)
            if len(nums) >= 2 and nums[0] > 10000 \
                    and nums[1] > 10000:
                T = (nums[1] - nums[0]) / 365.2425
                nums = nums[2:]
        if None in (S, K, r, T, sig):
            err(name, "هستهٔ عددی (Price,Strike,Rate,Time,"
                "Volatility,OptClass) یا مشخصات RateSpec و "
                "StockSpec و OptSpec با قیمت و اعمال و تاریخ‌ها "
                "لازم است")
        q = nums.pop(0) if nums and abs(nums[0]) < 1 else 0.0
        steps = int(nums.pop(0)) if nums else 200
        return {"S": S, "K": K, "r": r, "T": T, "sig": sig,
                "q": q, "put": put, "american": american,
                "steps": steps, "extra": nums,
                "texts": texts}

    def _opt_price(p, american=None):
        am = p["american"] if american is None else american
        return _crr(p["S"], p["K"], p["r"], p["T"], p["sig"],
                    steps=p["steps"], american=am,
                    put=p["put"], q=p["q"])

    def _tree_fn(name, american=None, steps=None):
        def fn(it, a):
            p = _opt_parse(name, a)
            if steps:
                p["steps"] = steps
            return out(_opt_price(p, american))
        return fn

    def b_optstockbysensbyfd(it, a):
        name = "optstockbysensbyfd"
        p = _opt_parse(name, a)
        price = _opt_price(p)
        h = max(0.01 * p["S"], 1e-4)
        up = dict(p, S=p["S"] + h)
        dn = dict(p, S=p["S"] - h)
        delta = (_opt_price(up) - _opt_price(dn)) / (2 * h)
        gamma = (_opt_price(up) - 2 * price
                 + _opt_price(dn)) / h ** 2
        return multi_out(it, [out(price), out(delta),
                              out(gamma)])

    def _mc_paths(p, n_paths=20000, n_steps=50):
        rng = np.random.default_rng(1158)
        dt = p["T"] / n_steps
        z = rng.standard_normal((n_paths // 2, n_steps))
        z = np.vstack([z, -z])
        drift = (p["r"] - p["q"] - 0.5 * p["sig"] ** 2) * dt
        log_steps = drift + p["sig"] * math.sqrt(dt) * z
        paths = p["S"] * np.exp(np.cumsum(log_steps, axis=1))
        return np.column_stack(
            [np.full(len(paths), p["S"]), paths])

    def _mc_price(p, payoff):
        paths = _mc_paths(p)
        vals = payoff(paths)
        return float(math.exp(-p["r"] * p["T"])
                     * np.mean(vals))

    def _asian(name):
        def fn(it, a):
            p = _opt_parse(name, a)
            if p["put"]:
                return out(_mc_price(
                    p, lambda paths: np.maximum(
                        p["K"] - paths[:, 1:].mean(axis=1), 0)))
            return out(_mc_price(
                p, lambda paths: np.maximum(
                    paths[:, 1:].mean(axis=1) - p["K"], 0)))
        return fn

    def b_barrierbybks(it, a):
        name = "barrierbybks"
        p = _opt_parse(name, a)
        # numeric form: (...,OptClass,Barrier); the generic
        # parser seats a lone tail number as steps
        barrier = p["extra"][0] if p["extra"] else \
            (float(p["steps"]) if p["steps"] != 200 else None)
        if barrier is None:
            err(name, "سطح سد (Barrier) پس از OptClass لازم "
                "است")
        kind = " ".join(p["texts"])
        knock_in = "in" in kind and "out" not in kind
        down = barrier < p["S"] or "down" in kind \
            or "do" in kind or "di" in kind

        def payoff(paths):
            hit = (paths.min(axis=1) <= barrier) if down \
                else (paths.max(axis=1) >= barrier)
            alive = hit if knock_in else ~hit
            base = np.maximum(p["K"] - paths[:, -1], 0) \
                if p["put"] else np.maximum(
                    paths[:, -1] - p["K"], 0)
            return np.where(alive, base, 0.0)
        return out(_mc_price(p, payoff))

    def b_lookbackbybks(it, a):
        name = "lookbackbybks"
        p = _opt_parse(name, a)
        if p["put"]:
            return out(_mc_price(
                p, lambda paths: np.maximum(
                    paths.max(axis=1) - paths[:, -1], 0)))
        return out(_mc_price(
            p, lambda paths: np.maximum(
                paths[:, -1] - paths.min(axis=1), 0)))

    def b_spreadbybks(it, a):
        name = "spreadbybks"
        nums = []
        texts = []
        for v in a:
            t = text_of(v)
            if t is not None:
                texts.append(t.strip().lower())
            else:
                arr = numeric(v)
                if arr is not None:
                    nums.extend(float(x)
                                for x in arr.ravel())
        if len(nums) < 8:
            err(name, "هستهٔ عددی (S1,S2,K,Rate,Time,Sigma1,"
                "Sigma2,Rho,OptClass) لازم است")
        S1, S2, K, r, T, s1, s2, rho = nums[:8]
        put = any("put" in t for t in texts)
        rng = np.random.default_rng(1158)
        n = 40000
        z1 = rng.standard_normal(n // 2)
        z2 = rho * z1 + math.sqrt(max(0.0, 1 - rho ** 2)) \
            * rng.standard_normal(n // 2)
        z1 = np.concatenate([z1, -z1])
        z2 = np.concatenate([z2, -z2])
        ST1 = S1 * np.exp((r - 0.5 * s1 ** 2) * T
                          + s1 * math.sqrt(T) * z1)
        ST2 = S2 * np.exp((r - 0.5 * s2 ** 2) * T
                          + s2 * math.sqrt(T) * z2)
        spread = ST1 - ST2 - K
        payoff = np.maximum(-spread, 0) if put \
            else np.maximum(spread, 0)
        return out(math.exp(-r * T) * float(np.mean(payoff)))

    def _nums_texts(name, a, need, form):
        nums, texts = [], []
        for v in a:
            t = text_of(v)
            if t is not None:
                texts.append(t.strip().lower())
            else:
                arr = numeric(v)
                if arr is not None:
                    nums.extend(float(x)
                                for x in arr.ravel())
        if len(nums) < need:
            err(name, f"هستهٔ عددی {form} لازم است")
        return nums, texts

    def b_swapbybks(it, a):
        name = "swapbybks"
        nums, _ = _nums_texts(
            name, a, 4,
            "(Notional,FixedRate,Rate,Time,Freq)")
        notional, fixed, r, T = nums[:4]
        freq = nums[4] if len(nums) > 4 else 2.0
        n = max(1, int(round(T * freq)))
        t = np.arange(1, n + 1) / freq
        disc = np.exp(-r * t)
        pv_fixed = notional * fixed / freq * disc.sum()
        pv_float = notional * (1 - disc[-1])
        return out(pv_fixed - pv_float)

    def _cap_floor(name, a, is_cap):
        nums, _ = _nums_texts(
            name, a, 5,
            "(Notional,Strike,Rate,Time,Volatility,Freq)")
        notional, K, r, T, sig = nums[:5]
        freq = nums[5] if len(nums) > 5 else 2.0
        n = max(1, int(round(T * freq)))
        total = 0.0
        for i in range(1, n + 1):
            t_pay = i / freq
            t_fix = t_pay - 1 / freq
            fwd = (math.exp(r / freq) - 1) * freq
            if t_fix <= 0 or sig <= 0:
                payoff_rate = max(fwd - K, 0) if is_cap \
                    else max(K - fwd, 0)
                total += math.exp(-r * t_pay) \
                    * payoff_rate / freq
                continue
            d1 = (math.log(fwd / K)
                  + 0.5 * sig ** 2 * t_fix) \
                / (sig * math.sqrt(t_fix)) if K > 0 else 10.0
            d2 = d1 - sig * math.sqrt(t_fix)
            if is_cap:
                val = fwd * _norm_cdf(d1) - K * _norm_cdf(d2)
            else:
                val = K * _norm_cdf(-d2) - fwd * _norm_cdf(-d1)
            total += math.exp(-r * t_pay) * val / freq
        return out(notional * total)

    def b_capbybks(it, a):
        return _cap_floor("capbybks", a, True)

    def b_floorbybks(it, a):
        return _cap_floor("floorbybks", a, False)

    def b_bondbybks(it, a):
        name = "bondbybks"
        nums, _ = _nums_texts(
            name, a, 3, "(CouponRate,Rate,Time,Freq,Face)")
        coupon, r, T = nums[:3]
        freq = nums[3] if len(nums) > 3 else 2.0
        face = nums[4] if len(nums) > 4 else 100.0
        n = max(1, int(round(T * freq)))
        t = np.arange(1, n + 1) / freq
        cf = np.full(n, face * coupon / freq)
        cf[-1] += face
        return out(float(np.sum(cf * np.exp(-r * t))))

    def b_swaptionbybks(it, a):
        name = "swaptionbybks"
        nums, texts = _nums_texts(
            name, a, 6,
            "(Notional,Strike,Rate,ExerciseTime,SwapTime,"
            "Volatility,Freq)")
        notional, K, r, t_ex, t_swap, sig = nums[:6]
        freq = nums[6] if len(nums) > 6 else 2.0
        n = max(1, int(round(t_swap * freq)))
        t = t_ex + np.arange(1, n + 1) / freq
        annuity = float(np.sum(np.exp(-r * t)) / freq)
        fwd = (math.exp(r / freq) - 1) * freq
        if t_ex <= 0 or sig <= 0 or K <= 0:
            val = max(fwd - K, 0)
        else:
            d1 = (math.log(fwd / K)
                  + 0.5 * sig ** 2 * t_ex) \
                / (sig * math.sqrt(t_ex))
            d2 = d1 - sig * math.sqrt(t_ex)
            val = fwd * _norm_cdf(d1) - K * _norm_cdf(d2)
        return out(notional * annuity * val)

    def b_instoptstock(it, a):
        name = "instoptstock"
        if not a:
            err(name, "instoptstock(Type,Strike,ExerciseStyle,"
                "...) لازم است")
        typ = text_of(a[0]) or "call"
        strike = scalar(name, a[1], "Strike") \
            if len(a) > 1 else 0.0
        style = text_of(a[2]) if len(a) > 2 else None
        fields = {
            "Type": name,
            "Kind": "OptStock",
            "OptClass": typ,
            "Strike": out(strike),
            "ExerciseStyle": style or "european",
            "Stored": out(1),
        }
        return StructArray(list(fields), [[fields]])

    def b_eurprice(it, a):
        name = "eurprice"
        p = _opt_parse(name, a)
        call, put = _bs(p["S"], p["K"], p["r"], p["T"],
                        p["sig"], p["q"])
        return multi_out(it, [out(call), out(put)])

    def b_amprice(it, a):
        name = "amprice"
        p = _opt_parse(name, a)
        call = _crr(p["S"], p["K"], p["r"], p["T"], p["sig"],
                    steps=p["steps"], american=True,
                    put=False, q=p["q"])
        put = _crr(p["S"], p["K"], p["r"], p["T"], p["sig"],
                   steps=p["steps"], american=True,
                   put=True, q=p["q"])
        return multi_out(it, [out(call), out(put)])

    # ------------------------------------------ entries
    def entry(fn, help_text, arity=(-1, 1)):
        return (fn, help_text, arity, CAT)

    entries = {}
    # intercepted names: refreshed help/arity (call path is the
    # call_named patch above; later compat modules may still
    # overwrite the BUILTINS slot, never the patch)
    entries["movavg"] = entry(
        lambda it, a: h_movavg(it, a, 1)
        if not (len(a) == 2 and text_of(a[1]) is None)
        else ORIG_FN["movavg"](it, list(a)),
        "movavg\n[صنایع] [f,mae,rmse] = movavg(demand,k) "
        "پیش‌بینی تقاضا و f(end) پیش‌بینی دورهٔ بعد است؛ [مالی] y = movavg(Data,type,"
        "windowSize) میانگین متحرک با type در simple و "
        "square-root و linear و square و exponential و "
        "triangular و modified و custom\n"
        "مثال: y=movavg([1;2;3;4;5],'simple',3);",
        (2, 3))
    entries["cfdur"] = entry(
        lambda it, a: h_cfdur(it, a, 2)
        if len(a) != 2 else
        ORIG_FN["cfdur"](it, list(a)),
        "cfdur\n[Duration,ModDuration] = cfdur(CFlowAmounts,"
        "CFlowDates,Yield,Freq) مدت و مدت تعدیل‌شدهٔ جریان "
        "نقد؛ صورت دوره‌ای cfdur(CashFlow,Yield) نیز هست\n"
        "مثال: [d,m]=cfdur([5;5;105],[0.5;1;1.5],0.04,2);",
        (-1, 2))
    entries["cfconv"] = entry(
        lambda it, a: h_cfconv(it, a, 1)
        if len(a) != 2 else
        ORIG_FN["cfconv"](it, list(a)),
        "cfconv\nCFlowConvexity = cfconv(CFlowAmounts,"
        "CFlowDates,Yield,Freq) تحدب جریان نقد؛ صورت "
        "دوره‌ای cfconv(CashFlow,Yield) نیز هست\n"
        "مثال: c=cfconv([5;5;105],[0.5;1;1.5],0.04,2);")
    entries["effrr"] = entry(
        h_effrr,
        "effrr\nEffectiveRate = effrr(Rate,NumPeriods) نرخ "
        "مؤثر؛ Rate و NumPeriods اسکالر یا بردار هم‌شکل\n"
        "مثال: y=effrr([0.12 0.06],[12 4]);")
    entries["nomrr"] = entry(
        h_nomrr,
        "nomrr\nRate = nomrr(EffectiveRate,NumPeriods) نرخ "
        "اسمی؛ ورودی‌ها اسکالر یا بردار هم‌شکل\n"
        "مثال: y=nomrr([0.1268 0.0614],[12 4]);")

    indicators = {
        "rsindex": (b_rsindex, "RSI = rsindex(Data,WindowSize) "
                    "شاخص قدرت نسبی وایلدر (پیش‌فرض ۱۴)",
                    "y=rsindex(cumsum(randn(50,1))+100,14);"),
        "macd": (b_macd, "[MACDLine,SignalLine,MACDHist] = "
                 "macd(Data,ShortPeriod,LongPeriod,SignalPeriod)",
                 "[l,s,h]=macd(cumsum(randn(60,1))+100);"),
        "bollinger": (b_bollinger, "[Mid,Upper,Lower] = "
                      "bollinger(Data,WindowSize,NumStd) "
                      "باندهای بولینگر",
                      "[m,u,l]=bollinger(randn(40,1)+100,20,2);"),
        "stochosc": (b_stochosc, "[PercentK,PercentD] = "
                     "stochosc(High,Low,Close,WindowSize) "
                     "نوسان‌ساز تصادفی",
                     "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; [k,d]=stochosc(h,l,c,14);"),
        "willpctr": (b_willpctr, "PercentR = willpctr(High,"
                     "Low,Close,WindowSize) ویلیامز %R",
                     "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=willpctr(h,l,c,14);"),
        "negvolidx": (b_negvolidx, "Index = negvolidx(Close,"
                      "Volume) شاخص حجم منفی",
                      "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=negvolidx(c,v);"),
        "posvolidx": (b_posvolidx, "Index = posvolidx(Close,"
                      "Volume) شاخص حجم مثبت",
                      "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=posvolidx(c,v);"),
        "onbalvol": (b_onbalvol, "OBV = onbalvol(Close,Volume) "
                     "حجم متوازن",
                     "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=onbalvol(c,v);"),
        "chaikosc": (b_chaikosc, "Oscillator = chaikosc(High,"
                     "Low,Close,Volume,ShortPeriod,LongPeriod) "
                     "نوسان‌ساز چایکین",
                     "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=chaikosc(h,l,c,v);"),
        "chaikvolat": (b_chaikvolat, "Volatility = "
                       "chaikvolat(High,Low,WindowSize,"
                       "RateOfChange) نوسان چایکین",
                       "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=chaikvolat(h,l,10,10);"),
        "tsaccel": (b_tsaccel, "Acceleration = tsaccel(Data,"
                    "WindowSize) شتاب سری زمانی",
                    "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=tsaccel(x,5);"),
        "tsmom": (b_tsmom, "Momentum = tsmom(Data,WindowSize) "
                  "مومنتوم سری زمانی",
                  "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=tsmom(x,5);"),
        "williamsad": (b_williamsad, "AD = williamsad(High,Low,"
                       "Close) انباشت/توزیع ویلیامز",
                       "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=williamsad(h,l,c);"),
        "hhigh": (b_hhigh, "HighestHigh = hhigh(High,WindowSize) "
                  "بیشینهٔ غلتان",
                  "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=hhigh(h,14);"),
        "llow": (b_llow, "LowestLow = llow(Low,WindowSize) "
                 "کمینهٔ غلتان",
                 "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=llow(l,14);"),
        "medprice": (b_medprice, "MedianPrice = medprice(High,"
                     "Low) قیمت میانی",
                     "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=medprice(h,l);"),
        "typprice": (b_typprice, "TypicalPrice = typprice(High,"
                     "Low,Close) قیمت نمونه‌ای",
                     "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=typprice(h,l,c);"),
        "tpvi": (b_tpvi, "TPVI = tpvi(Close,Volume,WindowSize) "
                 "شاخص حجم تیک",
                 "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=tpvi(c,v,5);"),
        "trix": (b_trix, "TRIX = trix(Data,WindowSize) میانگین "
                 "متحرک سه‌گانهٔ نمایی",
                 "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=trix(x,15);"),
        "adline": (b_adline, "ADLine = adline(High,Low,Close,"
                   "Volume) خط انباشت/توزیع",
                   "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=adline(h,l,c,v);"),
        "adosc": (b_adosc, "Oscillator = adosc(High,Low,Close,"
                  "Volume,ShortPeriod,LongPeriod) نوسان‌ساز "
                  "انباشت/توزیع",
                  "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; y=adosc(h,l,c,v);"),
        "aroon": (b_aroon, "[AroonUp,AroonDown] = aroon(High,"
                  "Low,WindowSize) شاخص آرون",
                  "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; [u,d]=aroon(h,l,25);"),
        "diridx": (b_diridx, "[ADX,PDI,MDI] = diridx(High,Low,"
                   "Close,WindowSize) شاخص جهت‌دار",
                   "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; [a,p,m]=diridx(h,l,c,14);"),
        "dirmov": (b_dirmov, "[PDI,MDI] = dirmov(High,Low,Close,"
                   "WindowSize) حرکت جهت‌دار",
                   "c=100+(1:60)'; h=c+1; l=c-1; v=1000+(1:60)'; x=c; [p,m]=dirmov(h,l,c,14);"),
    }
    for name, (fn, sig, ex) in indicators.items():
        arity = (-1, 3) if name in ("macd", "bollinger",
                                    "diridx") else \
            (-1, 2) if name in ("stochosc", "aroon",
                                "dirmov") else (-1, 1)
        entries[name] = entry(fn, f"{name}\n{sig}\nمثال: {ex}",
                              arity)

    yieldcurve = {
        "zbtprice": (b_zbtprice, "[ZeroRates,CurveDates] = "
                     "zbtprice(BondData,Settle,Compounding,"
                     "Basis) بوت‌استرپ منحنی صفر از قیمت اوراق",
                     "[z,d]=zbtprice([738156 0.03 99.5],737791);"),
        "zbtyield": (b_zbtyield, "[ZeroRates,CurveDates] = "
                     "zbtyield(BondData,Settle,Compounding,"
                     "Basis) بوت‌استرپ منحنی صفر از بازده اوراق",
                     "[z,d]=zbtyield([738156 0.03 0.04],737791);"),
        "zero2disc": (b_zero2disc, "DiscRates = zero2disc("
                      "ZeroData,Settle,Compounding,Basis) "
                      "نرخ صفر به تنزیل",
                      "y=zero2disc([738156 0.04],737791,2);"),
        "disc2zero": (b_disc2zero, "ZeroRates = disc2zero("
                      "DiscData,Settle,Compounding,Basis) "
                      "تنزیل به نرخ صفر",
                      "y=disc2zero([738156 0.96],737791,2);"),
        "zero2fwd": (b_zero2fwd, "ForwardRates = zero2fwd("
                     "ZeroData,Settle,Compounding,Basis) "
                     "نرخ صفر به آتی",
                     "y=zero2fwd([738156 0.04],737791,2);"),
        "fwd2zero": (b_fwd2zero, "ZeroRates = fwd2zero("
                     "ForwardData,Settle,Compounding,Basis) "
                     "نرخ آتی به صفر",
                     "y=fwd2zero([738156 0.04],737791,2);"),
        "zero2pyld": (b_zero2pyld, "ParYields = zero2pyld("
                      "ZeroData,Settle,Compounding,Basis) "
                      "نرخ صفر به بازده هم‌ارز",
                      "y=zero2pyld([738156 0.04],737791,2);"),
        "pyld2zero": (b_pyld2zero, "ZeroRates = pyld2zero("
                      "ParYieldData,Settle,Compounding,Basis) "
                      "بازده هم‌ارز به نرخ صفر",
                      "y=pyld2zero([738156 0.04],737791,2);"),
        "tbl2bond": (b_tbl2bond, "BondData = tbl2bond("
                     "TBillData,Settle,Compounding,Basis) "
                     "اسناد خزانه به دادهٔ اوراق",
                     "y=tbl2bond([737882 0.02],737791,2);"),
        "tr2bonds": (b_tr2bonds, "BondData = tr2bonds("
                     "TreasuryData,Settle,Compounding,Basis) "
                     "دادهٔ خزانه به دادهٔ اوراق",
                     "y=tr2bonds([738156 0.03 99 99.2],737791);"),
    }
    for name, (fn, sig, ex) in yieldcurve.items():
        entries[name] = entry(fn, f"{name}\n{sig}\nمثال: {ex}",
                              (-1, 2))

    treeprice = {
        "optstockbycrr": _tree_fn("optstockbycrr"),
        "optstockbybks": _tree_fn("optstockbybks"),
        "optstockbylr": _tree_fn("optstockbylr", steps=201),
        "optstockbyrgw": _tree_fn("optstockbyrgw"),
        "optstockbytt": _tree_fn("optstockbytt"),
        "optstockbyfd": _tree_fn("optstockbyfd", steps=400),
        "optstockbysensbyfd": b_optstockbysensbyfd,
        "asianbyls": _asian("asianbyls"),
        "asianbybks": _asian("asianbybks"),
        "barrierbybks": b_barrierbybks,
        "lookbackbybks": b_lookbackbybks,
        "spreadbybks": b_spreadbybks,
        "swapbybks": b_swapbybks,
        "capbybks": b_capbybks,
        "floorbybks": b_floorbybks,
        "bondbybks": b_bondbybks,
        "swaptionbybks": b_swaptionbybks,
        "instoptstock": b_instoptstock,
        "eurprice": b_eurprice,
        "amprice": b_amprice,
    }
    for name, fn in treeprice.items():
        arity = (-1, 3) if name == "optstockbysensbyfd" else \
            (-1, 2) if name in ("eurprice", "amprice") \
            else (-1, 1)
        entries[name] = entry(
            fn,
            f"{name}\nقیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ "
            "عددی (Price,Strike,Rate,Time,Volatility,OptClass) "
            "و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است\n"
            f"مثال: y={name}(100,100,0.05,1,0.2,'call');"
            if name not in ("instoptstock", "swapbybks",
                            "capbybks", "floorbybks",
                            "bondbybks", "swaptionbybks",
                            "spreadbybks", "barrierbybks")
            else f"{name}\nابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و "
            "سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است\n"
            "مثال: " + {
                "instoptstock":
                    "y=instoptstock('call',100,'european');",
                "swapbybks":
                    "y=swapbybks(1000000,0.04,0.05,5,2);",
                "capbybks":
                    "y=capbybks(1000000,0.04,0.05,5,0.2,2);",
                "floorbybks":
                    "y=floorbybks(1000000,0.04,0.05,5,0.2,2);",
                "bondbybks": "y=bondbybks(0.04,0.05,5,2,100);",
                "swaptionbybks":
                    "y=swaptionbybks(1000000,0.04,0.05,1,5,"
                    "0.2,2);",
                "spreadbybks":
                    "y=spreadbybks(100,90,0,0.05,1,0.2,0.25,"
                    "0.5,'call');",
                "barrierbybks":
                    "y=barrierbybks(100,100,0.05,1,0.2,"
                    "'call',80);",
            }[name],
            arity)
    return entries
