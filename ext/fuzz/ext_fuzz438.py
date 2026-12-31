"""گام ۴۳۸ — نام‌های نبودهٔ خانوادهٔ System Identification
Toolbox، هستهٔ شناسایی خطی SISO گسسته (Lane 2).

شاهد (fuzz438_sysid.py، سه بذر 438438 و 2718 و 42):
فازینگ دیفرانسیلی گذر نخست این خانواده در برابر قرارداد
مستند MathWorks (مرتبه‌های arx ‏[na nb nk] و صورت ماتریسی
arx(u,y,orders)، ‏armax ‏[na nb nc nk]، ‏oe ‏[nb nf nk]،
‏bj ‏[nb nc nd nf nk] و صفرهای پیشروی B به شمار nk؛ روش‌های
ar یعنی burg و fb و gl و ls و yw با refl؛ ‏cra با خروجی
[ir,R,cl] و ستون‌های R به ترتیب lag و Ry و Ru و Ryu و
پیش‌سفیدسازی AR؛ ‏spa بلکمن-توکی با پنجرهٔ همینگ و
w پیش‌فرض [1:128]/128*pi/Ts؛ ‏etfe نسبت فوریه؛ برازش
compare برابر 100*(1-norm(y-yh)/norm(y-mean(y))) و پیش‌بینی
k گامی؛ ‏forecast(sys,PastData,K,FutureInputs)؛ خطای پیش‌بینی
pe و resid؛ ‏delayest؛ زیان arxstruc و معیارهای selstruc؛
‏struc؛ ‏idfilt با سلول {num,den} و باترورث ord و Wn؛
‏misdata و بازسازی NaN با کمینه‌سازی خطای پیش‌بینی؛
ویژگی‌های iddata یعنی OutputData و InputData و Ts) و
مرجع‌های مستقل: lstsq ‏SVD در برابر QR این‌جا،
scipy.optimize.least_squares در برابر گاوس-نیوتن این‌جا،
بازیابی پارامتر راستین روی دادهٔ بی‌نویز، lfilter و butter
scipy در برابر فیلتر دستی و طراحی باترورث دوخطی این‌جا،
حل Toeplitz در برابر Levinson-Durbin، و جمع‌های مستقیم
کوواریانس و طیف در برابر cra و spa. پیش از این گام هر ۲۱
نام زیر غایب بودند (exist صفر، builtin ‏۳۳۱۹) و این ماژول
همان‌ها را واقعی می‌سازد و نام موجودی را override نمی‌کند:
iddata و idpoly و arx و armax و oe و bj و iv4 و ar و cra و
spa و etfe و pe و resid و compare و forecast و delayest و
arxstruc و selstruc و struc و idfilt و misdata. ‏predict
(fitlm) و detrend عددی از پیش بودند و دست نخوردند؛ صورت
شناسایی سیستمی آن‌ها در fuzz438-fa.md کاتالوگ شده است.

دامنهٔ صادقانه: SISO گسستهٔ زمان‌دامنه؛ شیءها struct اسکالر
با فیلد Type‌اند (الگوی خانه) و class آن‌ها 'struct' است؛
شرایط آغازین صفر در pe و resid و compare و forecast؛
کوواریانس cra اریب‌دار (1/N) با میانگین برداشته و
ir = Ryu/Ru(0)؛ شبکهٔ فرکانسی etfe بن‌های DFT و M پهنای
هموارسازی همینگ روی بن‌هاست؛ مقیاس طیف spa برابر Ts در
جمع کوواریانس پنجره‌دار است؛ زیان arxstruc بر طول اعتبارسنجی
تقسیم می‌شود؛ AIC و MDL به صورت log V + 2d/N و
log V + d*log(N)/N است؛ سطرهای struc با na سریع‌ترین
تغییر می‌کنند؛ idfilt ناعلی فیلتر رفت-برگشت با شرایط
آغازین صفر است. مانده‌ها در fuzz438-fa.md است: n4sid و
ssest و tfest و procest و pem و idinput و مانندشان، MIMO و
پیوسته و فرکانس‌دامنه، کوواریانس پارامتر و Report.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    cat = "شناسایی سیستم"

    def err(msg):
        raise EvalError(msg)

    # ---------- generic helpers ----------

    def struct(fields):
        return StructArray(list(fields), [[fields]])

    def fields_of(v, type_name, fname):
        if not isinstance(v, StructArray) or v.size != 1:
            err(f"{fname}: ورودی شیء {type_name} باشد")
        f = v.data[0][0]
        if f.get("Type") != type_name:
            err(f"{fname}: ورودی شیء {type_name} باشد")
        return f

    def is_type(v, type_name):
        return (isinstance(v, StructArray) and v.size == 1
                and v.data[0][0].get("Type") == type_name)

    def num(v, fname, what, allow_nan=False):
        a = as_array(v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.dtype == object or a.ndim > 2 \
                or np.iscomplexobj(a):
            err(f"{fname}: {what} ماتریس عددی حقیقی باشد")
        a = np.asarray(a, dtype=float)
        if not allow_nan and not np.all(np.isfinite(a)):
            err(f"{fname}: {what} متناهی باشد")
        return a

    def scalar(v, fname, what):
        a = num(v, fname, what)
        if a.size != 1:
            err(f"{fname}: {what} اسکالر باشد")
        return float(a.ravel()[0])

    def orders_vec(v, fname, length=None):
        a = num(v, fname, "orders")
        if a.ndim != 2 or a.shape[0] != 1 or a.size == 0:
            err(f"{fname}: orders بردار سطری باشد")
        if length is not None and a.size != length:
            err(f"{fname}: orders باید {length} درایه داشته باشد")
        o = a.ravel()
        if np.any(o < 0) or np.any(o != np.round(o)):
            err(f"{fname}: مرتبه‌ها صحیح نامنفی باشند")
        return [int(x) for x in o]

    def poly(v, fname, what):
        a = num(v, fname, what)
        if a.size == 0 or a.ndim != 2 or min(a.shape) != 1:
            err(f"{fname}: {what} بردار چندجمله‌ای باشد")
        return a.ravel().astype(float)

    def monic(p, fname, what):
        if p[0] == 0:
            err(f"{fname}: ضریب پیشروی {what} صفر نباشد")
        return p / p[0]

    # ---------- filtering (hand-coded direct form) ----------

    def filt(b, a, x):
        b = np.asarray(b, dtype=float).ravel()
        a = np.asarray(a, dtype=float).ravel()
        x = np.asarray(x, dtype=float).ravel()
        if a[0] == 0:
            err("filter: ضریب پیشروی مخرج صفر نباشد")
        b = b / a[0]
        a = a / a[0]
        y = np.zeros(len(x))
        for t in range(len(x)):
            acc = 0.0
            for i in range(len(b)):
                if t - i >= 0:
                    acc += b[i] * x[t - i]
            for i in range(1, len(a)):
                if t - i >= 0:
                    acc -= a[i] * y[t - i]
            y[t] = acc
        return y

    def sim_poly(A, B, C, D, F, u, e=None):
        rhs = filt(B, F, u)
        if e is not None:
            rhs = rhs + filt(C, D, e)
        return filt([1.0], A, rhs)

    def pred_err(A, B, C, D, F, y, u):
        return filt(D, C, filt(A, [1.0], y) - filt(B, F, u))

    # ---------- data / model objects ----------

    def make_data(y, u, ts):
        y = np.asarray(y, dtype=float)
        u = np.asarray(u, dtype=float)
        return struct({
            "Type": "iddata", "y": y, "u": u,
            "OutputData": y, "InputData": u,
            "Ts": np.array([[float(ts)]])})

    def parse_data(v, fname):
        f = fields_of(v, "iddata", fname)
        y = np.asarray(f["y"], dtype=float)
        u = np.asarray(f["u"], dtype=float)
        ts = float(np.asarray(f["Ts"], dtype=float).ravel()[0])
        return y, u, ts

    def siso(v, fname, need_input=True):
        y, u, ts = parse_data(v, fname)
        if y.ndim != 2 or y.shape[1] != 1 or y.shape[0] == 0:
            err(f"{fname}: داده تک‌خروجی باشد (MIMO پشتیبانی "
                "نمی‌شود)")
        if need_input and (u.size == 0 or u.ndim != 2
                           or u.shape[1] != 1):
            err(f"{fname}: داده تک‌ورودی لازم دارد")
        if u.size and u.shape[0] != y.shape[0]:
            err(f"{fname}: طول ورودی و خروجی برابر باشد")
        return y.ravel(), (u.ravel() if u.size
                           else np.zeros(0)), ts

    def make_model(A, B, C, D, F, ts=1.0, noise_var=1.0):
        row = lambda p: np.asarray(p, dtype=float).reshape(1, -1)
        return struct({
            "Type": "idpoly", "A": row(A), "B": row(B),
            "C": row(C), "D": row(D), "F": row(F),
            "Ts": np.array([[float(ts)]]),
            "NoiseVariance": np.array([[float(noise_var)]])})

    def parse_model(v, fname):
        f = fields_of(v, "idpoly", fname)
        get = lambda k: np.asarray(f[k], dtype=float).ravel()
        ts = float(np.asarray(f["Ts"], dtype=float).ravel()[0])
        return get("A"), get("B"), get("C"), get("D"), \
            get("F"), ts

    def data_arg(a, fname, orders_len):
        """(y,u,ts,orders) from iddata+orders or u,y,orders."""
        if is_type(a[0], "iddata"):
            if len(a) < 2:
                err(f"{fname}: orders لازم است")
            y, u, ts = siso(a[0], fname, need_input=False)
            return y, u, ts, orders_vec(a[1], fname,
                                         orders_len)
        if len(a) >= 3:
            uu = num(a[0], fname, "u")
            yy = num(a[1], fname, "y")
            if uu.shape != yy.shape or min(yy.shape) != 1:
                err(f"{fname}: u و y بردار هم‌طول باشند")
            return (yy.ravel(), uu.ravel(), 1.0,
                    orders_vec(a[2], fname, orders_len))
        err(f"{fname}: داده iddata یا صورت ماتریسی (u,y,orders) "
            "لازم است")

    # ---------- estimation cores ----------

    def arx_design(y, u, na, nb, nk):
        n = len(y)
        start = max(na, nk + nb - 1 if nb else 0)
        if n - start < na + nb:
            err("arx: داده برای این مرتبه‌ها کوتاه است")
        rows, rhs = [], []
        for t in range(start, n):
            row = [-y[t - i] for i in range(1, na + 1)]
            row += [u[t - nk - j] for j in range(nb)]
            rows.append(row)
            rhs.append(y[t])
        return np.array(rows), np.array(rhs)

    def arx_theta(y, u, na, nb, nk):
        phi, rhs = arx_design(y, u, na, nb, nk)
        q, r = np.linalg.qr(phi)
        try:
            return np.linalg.solve(r, q.T @ rhs)
        except np.linalg.LinAlgError:
            err("arx: ماتریس رگرسیون تکین است")

    def arx_AB(y, u, na, nb, nk):
        th = arx_theta(y, u, na, nb, nk)
        return (np.concatenate([[1.0], th[:na]]),
                np.concatenate([np.zeros(nk), th[na:]]))

    def pem(y, u, kind, orders):
        """Gauss-Newton/LM prediction-error estimation."""
        if kind == "armax":
            na, nb, nc, nk = orders
            A0, B0 = arx_AB(y, u, na, nb, nk)
            th = np.concatenate([A0[1:], B0[nk:], np.zeros(nc)])

            def unpack(t):
                return (np.r_[1.0, t[:na]],
                        np.r_[np.zeros(nk), t[na:na + nb]],
                        np.r_[1.0, t[na + nb:]],
                        np.array([1.0]), np.array([1.0]))
        elif kind == "oe":
            nb, nf, nk = orders
            A0, B0 = arx_AB(y, u, nf, nb, nk)
            th = np.concatenate([B0[nk:], A0[1:]])

            def unpack(t):
                return (np.array([1.0]),
                        np.r_[np.zeros(nk), t[:nb]],
                        np.array([1.0]), np.array([1.0]),
                        np.r_[1.0, t[nb:]])
        else:  # bj
            nb, nc, nd, nf, nk = orders
            A0, B0 = arx_AB(y, u, nf, nb, nk)
            th = np.concatenate([B0[nk:], np.zeros(nc + nd),
                                 A0[1:]])

            def unpack(t):
                return (np.array([1.0]),
                        np.r_[np.zeros(nk), t[:nb]],
                        np.r_[1.0, t[nb:nb + nc]],
                        np.r_[1.0, t[nb + nc:nb + nc + nd]],
                        np.r_[1.0, t[nb + nc + nd:]])

        def resid(t):
            return pred_err(*unpack(t), y, u)

        r = resid(th)
        cost = float(r @ r)
        lam = 1e-3
        for _ in range(200):
            jac = np.empty((len(y), len(th)))
            for j in range(len(th)):
                h = 1e-6 * (1 + abs(th[j]))
                tp = th.copy()
                tp[j] += h
                jac[:, j] = (resid(tp) - r) / h
            step = None
            for _try in range(50):
                g = jac.T @ jac
                try:
                    cand = np.linalg.solve(
                        g + lam * np.diag(np.maximum(
                            np.diag(g), 1e-12)),
                        -jac.T @ r)
                except np.linalg.LinAlgError:
                    lam *= 10
                    continue
                rn = resid(th + cand)
                cn = float(rn @ rn)
                if np.isfinite(cn) and cn < cost:
                    step = (cand, rn, cn)
                    lam = max(lam / 5, 1e-12)
                    break
                lam *= 10
                if lam > 1e12:
                    break
            if step is None:
                break
            cand, r, new_cost = step
            th = th + cand
            if cost - new_cost <= 1e-13 * (1 + cost):
                cost = new_cost
                break
            cost = new_cost
        return unpack(th), cost / len(y)

    def _iv_solve(mat, vec):
        """Instrument-matrix solve that degrades to least squares
        on an exactly singular system (short/noisy data makes
        Z'phi singular in exact arithmetic while the model is
        still estimable); a non-finite result keeps the named
        error.  The old bare solve aborted the documented iv4
        example itself."""
        with np.errstate(over="ignore", invalid="ignore"):
            try:
                th = np.linalg.solve(mat, vec)
            except np.linalg.LinAlgError:
                th = np.linalg.lstsq(mat, vec, rcond=None)[0]
        if not np.all(np.isfinite(th)):
            err("iv4: ماتریس ابزار تکین است")
        return th

    def iv4_AB(y, u, na, nb, nk):
        A, B = arx_AB(y, u, na, nb, nk)
        phi, rhs = arx_design(y, u, na, nb, nk)
        start = max(na, nk + nb - 1 if nb else 0)
        for _stage in range(4):
            x = sim_poly(A, B, [1.0], [1.0], [1.0], u)
            zrows = []
            for t in range(start, len(y)):
                row = [-x[t - i] for i in range(1, na + 1)]
                row += [u[t - nk - j] for j in range(nb)]
                zrows.append(row)
            Z = np.array(zrows)
            th = _iv_solve(Z.T @ phi, Z.T @ rhs)
            A = np.concatenate([[1.0], th[:na]])
            B = np.concatenate([np.zeros(nk), th[na:]])
            # noise-model prefiltering stage (skipped when
            # residuals vanish, e.g. noiseless data)
            e = pred_err(A, B, [1.0], [1.0], [1.0], y, u)
            if np.linalg.norm(e) < 1e-9 or na == 0:
                continue
            try:
                ce = arx_theta(e, np.zeros(len(e)), na, 0, 0)
            except EvalError:
                continue
            Ce = np.concatenate([[1.0], ce])
            yf = filt([1.0], Ce, y)
            uf = filt([1.0], Ce, u)
            phi_f, rhs_f = arx_design(yf, uf, na, nb, nk)
            xf = sim_poly(A, B, [1.0], [1.0], [1.0], uf)
            zrows = []
            for t in range(start, len(y)):
                row = [-xf[t - i] for i in range(1, na + 1)]
                row += [uf[t - nk - j] for j in range(nb)]
                zrows.append(row)
            Z = np.array(zrows)
            th = _iv_solve(Z.T @ phi_f, Z.T @ rhs_f)
            if False:
                continue
            A = np.concatenate([[1.0], th[:na]])
            B = np.concatenate([np.zeros(nk), th[na:]])
        return A, B

    # ---------- constructors ----------

    def iddata(it, a):
        if not 1 <= len(a) <= 3:
            err("iddata: data = iddata(y,u,Ts)")
        y = num(a[0], "iddata", "y", allow_nan=True) \
            if not (isinstance(as_array(a[0]), np.ndarray)
                    and as_array(a[0]).size == 0) \
            else np.zeros((0, 0))
        u = np.zeros((0, 0))
        if len(a) >= 2:
            ua = as_array(a[1])
            if isinstance(ua, np.ndarray) and ua.size == 0:
                u = np.zeros((0, 0))
            else:
                u = num(a[1], "iddata", "u", allow_nan=True)
        ts = scalar(a[2], "iddata", "Ts") if len(a) == 3 \
            else 1.0
        if ts <= 0:
            err("iddata: Ts مثبت باشد")
        if y.size and y.ndim == 2 and y.shape[0] == 1 \
                and y.shape[1] > 1 and u.size == 0:
            y = y.T
        if u.size and u.ndim == 2 and u.shape[0] == 1 \
                and u.shape[1] > 1 and y.shape[0] != 1:
            u = u.T
        if y.size and u.size and y.shape[0] != u.shape[0]:
            err("iddata: شمار نمونه‌های y و u برابر باشد")
        return make_data(y, u, ts)

    def idpoly(it, a):
        if not a:
            err("idpoly: sys = idpoly(A,B,C,D,F)")
        polys = []
        i = 0
        while i < len(a) and i < 5 and text_of(a[i]) is None:
            polys.append(poly(a[i], "idpoly", "چندجمله‌ای"))
            i += 1
        if not polys:
            err("idpoly: sys = idpoly(A,B,C,D,F)")
        A = monic(polys[0], "idpoly", "A")
        B = polys[1] if len(polys) > 1 else np.array([0.0])
        if len(polys) > 1 and polys[0][0] != 1:
            B = B / polys[0][0]
        C = monic(polys[2], "idpoly", "C") if len(polys) > 2 \
            else np.array([1.0])
        D = monic(polys[3], "idpoly", "D") if len(polys) > 3 \
            else np.array([1.0])
        F = monic(polys[4], "idpoly", "F") if len(polys) > 4 \
            else np.array([1.0])
        ts, noise_var, delay = 1.0, 1.0, 0
        while i < len(a):
            key = text_of(a[i])
            if key is None or i + 1 >= len(a):
                err("idpoly: جفت نام-مقدار ناقص است")
            k = key.strip().lower()
            if k == "ts":
                ts = scalar(a[i + 1], "idpoly", "Ts")
            elif k == "noisevariance":
                noise_var = scalar(a[i + 1], "idpoly",
                                   "NoiseVariance")
            elif k == "inputdelay":
                delay = int(scalar(a[i + 1], "idpoly",
                                   "InputDelay"))
                if delay < 0:
                    err("idpoly: InputDelay نامنفی باشد")
            elif k == "variable":
                v = text_of(a[i + 1])
                if v not in ("q^-1", "z^-1", "q", "z"):
                    err("idpoly: Variable یکی از 'q^-1' و "
                        "'z^-1' باشد")
            else:
                err(f"idpoly: گزینهٔ '{key}' پشتیبانی نمی‌شود")
            i += 2
        if ts < 0:
            err("idpoly: Ts نامنفی باشد")
        if delay:
            B = np.concatenate([np.zeros(delay), B])
        return make_model(A, B, C, D, F, ts, noise_var)

    # ---------- estimators ----------

    def arx(it, a):
        if is_type(a[0], "iddata") and len(a) >= 2:
            o = num(a[1], "arx", "orders")
            y, u, ts = siso(a[0], "arx", need_input=False)
            if o.size == 1:
                na = orders_vec(a[1], "arx", 1)[0]
                if u.size:
                    err("arx: orders تک‌درایه‌ای برای سری "
                        "زمانی بی‌ورودی است")
                A, B = arx_AB(y, np.zeros(len(y)), na, 0, 0)
                return make_model(A, np.array([0.0]),
                                  [1.0], [1.0], [1.0], ts)
        y, u, ts, o = data_arg(a, "arx", 3)
        na, nb, nk = o
        if not u.size:
            err("arx: داده ورودی لازم دارد")
        A, B = arx_AB(y, u, na, nb, nk)
        e = pred_err(A, B, [1.0], [1.0], [1.0], y, u)
        return make_model(A, B, [1.0], [1.0], [1.0], ts,
                          float(np.mean(e ** 2)))

    def make_pem(kind, orders_len):
        def fn(it, a):
            y, u, ts, o = data_arg(a, kind, orders_len)
            if kind == "armax" and not u.size:
                err("armax: داده ورودی لازم دارد (ARMA سری "
                    "زمانی پشتیبانی نمی‌شود)")
            if not u.size:
                err(f"{kind}: داده ورودی لازم دارد")
            (A, B, C, D, F), nv = pem(y, u, kind, o)
            return make_model(A, B, C, D, F, ts, nv)
        return fn

    def iv4(it, a):
        y, u, ts, o = data_arg(a, "iv4", 3)
        if not u.size:
            err("iv4: داده ورودی لازم دارد")
        A, B = iv4_AB(y, u, *o)
        e = pred_err(A, B, [1.0], [1.0], [1.0], y, u)
        return make_model(A, B, [1.0], [1.0], [1.0], ts,
                          float(np.mean(e ** 2)))

    def ar(it, a):
        if len(a) < 2:
            err("ar: sys = ar(y,n,approach,window)")
        if is_type(a[0], "iddata"):
            y, u, ts = siso(a[0], "ar", need_input=False)
            if u.size:
                err("ar: داده سری زمانی بی‌ورودی باشد")
        else:
            yy = num(a[0], "ar", "y")
            if min(yy.shape) != 1:
                err("ar: y بردار باشد")
            y, ts = yy.ravel(), 1.0
        n = orders_vec(a[1], "ar", 1)[0]
        if n == 0:
            err("ar: مرتبه مثبت باشد")
        approach = "fb"
        window = "now"
        if len(a) >= 3:
            t = text_of(a[2])
            if t is None:
                err("ar: approach رشته باشد")
            approach = t.strip().lower().rstrip("0")
        if len(a) >= 4:
            t = text_of(a[3])
            if t is None:
                err("ar: window رشته باشد")
            window = t.strip().lower()
        if approach not in ("ls", "fb", "yw", "burg", "gl"):
            err("ar: approach یکی از 'burg' و 'fb' و 'gl' و "
                "'ls' و 'yw' باشد")
        if window not in ("now", "ppw"):
            err("ar: window یکی از 'now' و 'ppw' باشد")
        N = len(y)
        if N <= n:
            err("ar: داده برای این مرتبه کوتاه است")
        refl = None
        if approach in ("ls", "fb"):
            if window == "ppw" and approach != "ls":
                err("ar: پنجرهٔ 'ppw' فقط با 'ls' پشتیبانی "
                    "می‌شود")
            rows, rhs = [], []
            if window == "ppw":
                ypad = np.concatenate([np.zeros(n), y,
                                       np.zeros(n)])
                for t in range(n, n + N + n):
                    rows.append([-ypad[t - i]
                                 for i in range(1, n + 1)])
                    rhs.append(ypad[t])
            else:
                for t in range(n, N):
                    rows.append([-y[t - i]
                                 for i in range(1, n + 1)])
                    rhs.append(y[t])
                if approach == "fb":
                    for s in range(N - n):
                        rows.append([-y[s + i]
                                     for i in range(1, n + 1)])
                        rhs.append(y[s])
            phi, rhs = np.array(rows), np.array(rhs)
            q, r = np.linalg.qr(phi)
            try:
                th = np.linalg.solve(r, q.T @ rhs)
            except np.linalg.LinAlgError:
                err("ar: ماتریس رگرسیون تکین است")
            A = np.concatenate([[1.0], th])
        elif approach == "yw":
            yc = y - y.mean()
            r = np.array([np.dot(yc[:N - k], yc[k:]) / N
                          for k in range(n + 1)])
            # Levinson-Durbin
            A = np.array([1.0])
            err_var = r[0]
            for k in range(1, n + 1):
                acc = r[k] + np.dot(A[1:], r[k - 1:0:-1]) \
                    if k > 1 else r[k]
                mu = -acc / err_var
                A = np.concatenate([A, [0.0]]) + mu * \
                    np.concatenate([[0.0], A[::-1]])
                err_var *= (1 - mu ** 2)
        else:  # burg / gl lattice
            ef, eb = y.copy(), y.copy()
            A = np.array([1.0])
            mus, losses = [], []
            for k in range(1, n + 1):
                f, b = ef[k:], eb[k - 1:-1]
                c = float(np.dot(f, b))
                if approach == "burg":
                    mu = -2 * c / (np.dot(f, f) + np.dot(b, b))
                else:
                    mu = -c / math.sqrt(np.dot(f, f)
                                        * np.dot(b, b))
                mus.append(mu)
                A = np.concatenate([A, [0.0]]) + mu * \
                    np.concatenate([[0.0], A[::-1]])
                ef_new, eb_new = ef.copy(), eb.copy()
                ef_new[k:] = f + mu * b
                eb_new[k:] = b + mu * f
                ef, eb = ef_new, eb_new
                losses.append(float(np.mean(ef[k:] ** 2)))
            refl = np.array([mus, losses])
        model = make_model(A, np.array([0.0]), [1.0], [1.0],
                           [1.0], ts)
        if refl is not None:
            return multi_out(it, [model, refl])
        return multi_out(it, [model, np.zeros((0, 0))])

    # ---------- nonparametric ----------

    def cov_biased(x, yv, maxlag):
        x = x - x.mean()
        yv = yv - yv.mean()
        N = len(x)
        out = {}
        for tau in range(-maxlag, maxlag + 1):
            if tau >= 0:
                out[tau] = np.dot(x[tau:], yv[:N - tau]) / N
            else:
                out[tau] = np.dot(x[:N + tau], yv[-tau:]) / N
        return out

    def cra(it, a):
        if not a:
            err("cra: [ir,R,cl] = cra(data,M,na,plot)")
        y, u, ts = siso(a[0], "cra", need_input=True)
        M = int(scalar(a[1], "cra", "M")) if len(a) >= 2 \
            else 20
        na = int(scalar(a[2], "cra", "na")) if len(a) >= 3 \
            else 10
        if M <= 0 or na < 0 or M >= len(y):
            err("cra: M و na معتبر باشند")
        yc, uc = y - y.mean(), u - u.mean()
        if na > 0:
            Au, _ = arx_AB(uc, np.zeros(len(uc)), na, 0, 0)
            yf = filt(Au, [1.0], yc)
            uf = filt(Au, [1.0], uc)
        else:
            yf, uf = yc, uc
        Ryy = cov_biased(yf, yf, M)
        Ruu = cov_biased(uf, uf, M)
        Ryu = cov_biased(yf, uf, M)
        R = np.array([[tau, Ryy[tau], Ruu[tau], Ryu[tau]]
                      for tau in range(-M, M + 1)])
        if Ruu[0] == 0:
            err("cra: واریانس ورودی صفر است")
        ir = np.array([Ryu[t] / Ruu[0]
                       for t in range(M + 1)]).reshape(-1, 1)
        cl = 2.576 * math.sqrt(max(Ryy[0], 0.0)
                               / (len(y) * Ruu[0]))
        return multi_out(it, [ir, R, np.array([[cl]])])

    def make_frd(freq, resp, spectrum, ts):
        return struct({
            "Type": "idfrd",
            "Frequency": np.asarray(freq, dtype=float)
            .reshape(-1, 1),
            "ResponseData": np.asarray(resp).reshape(-1, 1),
            "SpectrumData": np.asarray(spectrum, dtype=float)
            .reshape(-1, 1),
            "Ts": np.array([[float(ts)]])})

    def etfe(it, a):
        if not a:
            err("etfe: g = etfe(data,M)")
        y, u, ts = siso(a[0], "etfe", need_input=False)
        M = int(scalar(a[1], "etfe", "M")) if len(a) >= 2 \
            else 1
        if M <= 0:
            err("etfe: M مثبت باشد")
        N = len(y)
        Y = np.fft.rfft(y)
        freq = np.arange(len(Y)) * 2 * np.pi / (N * ts)
        if u.size:
            U = np.fft.rfft(u)
            if M == 1:
                G = Y / U
            else:
                win = np.hamming(M)
                num = Y * np.conj(U)
                den = np.abs(U) ** 2
                G = np.zeros_like(Y)
                half = M // 2
                for k in range(len(Y)):
                    lo = max(0, k - half)
                    hi = min(len(Y), k + half + 1)
                    ww = win[lo - k + half:hi - k + half]
                    G[k] = np.sum(ww * num[lo:hi]) / \
                        np.sum(ww * den[lo:hi])
            spectrum = np.abs(G) ** 2
        else:
            G = (np.abs(Y) ** 2 / N).astype(complex)
            spectrum = np.real(G)
        return make_frd(freq, G, spectrum, ts)

    def spa(it, a):
        if not a:
            err("spa: g = spa(data,M,w)")
        y, u, ts = siso(a[0], "spa", need_input=False)
        N = len(y)
        M = int(scalar(a[1], "spa", "M")) \
            if len(a) >= 2 and as_array(a[1]).size else \
            max(1, int(min(30, N // 10)))
        if M <= 0 or M >= N:
            err("spa: M معتبر باشد")
        if len(a) >= 3:
            w = num(a[2], "spa", "w").ravel()
        else:
            w = np.arange(1, 129) / 128 * np.pi / ts
        lags = np.arange(-M, M + 1)
        win = 0.54 + 0.46 * np.cos(np.pi * lags / M)
        E = np.exp(-1j * np.outer(w * ts, lags))

        def spectrum(x, yv):
            r = cov_biased(x, yv, M)
            return ts * E @ (win * np.array(
                [r[t] for t in lags]))

        if u.size:
            phi_yu = spectrum(y, u)
            phi_uu = spectrum(u, u)
            phi_yy = spectrum(y, y)
            G = phi_yu / phi_uu
            phi_v = np.real(phi_yy
                            - np.abs(G) ** 2 * phi_uu)
            return make_frd(w, G, phi_v, ts)
        phi_y = np.real(spectrum(y, y))
        return make_frd(w, phi_y.astype(complex), phi_y, ts)

    # ---------- validation / prediction ----------

    def model_data(a, fname):
        """(model polys, y, u, ts, rest) either arg order."""
        if is_type(a[0], "idpoly"):
            A, B, C, D, F, mts = parse_model(a[0], fname)
            rest = a[2:]
            if len(a) < 2:
                err(f"{fname}: داده لازم است")
            if is_type(a[1], "iddata"):
                y, u, ts = siso(a[1], fname, need_input=False)
            else:
                m = num(a[1], fname, "data")
                if m.ndim != 2 or m.shape[1] != 2:
                    err(f"{fname}: داده iddata یا ماتریس "
                        "[y u] باشد")
                y, u, ts = m[:, 0], m[:, 1], mts
            return (A, B, C, D, F), y, u, ts, rest
        if is_type(a[0], "iddata") and len(a) >= 2 \
                and is_type(a[1], "idpoly"):
            A, B, C, D, F, mts = parse_model(a[1], fname)
            y, u, ts = siso(a[0], fname, need_input=False)
            return (A, B, C, D, F), y, u, ts, a[2:]
        err(f"{fname}: مدل idpoly و داده iddata لازم است")

    def check_input(B, u, fname):
        if np.any(B != 0) and not u.size:
            err(f"{fname}: مدل ورودی دارد ولی داده ورودی "
                "ندارد")
        return u if u.size else None

    def pe(it, a):
        (A, B, C, D, F), y, u, ts, _ = model_data(a, "pe")
        uu = check_input(B, u, "pe")
        e = pred_err(A, B, C, D, F, y,
                     uu if uu is not None else np.zeros(len(y)))
        return make_data(e.reshape(-1, 1),
                         u.reshape(-1, 1) if u.size
                         else np.zeros((0, 0)), ts)

    def resid(it, a):
        return pe(it, a)

    def predict_k(A, B, C, D, F, y, u, kstep):
        """k-step predictor by direct model recursion."""
        N = len(y)
        uu = u if u is not None else np.zeros(N)
        w_u = filt(B, F, uu)
        e = pred_err(A, B, C, D, F, y, uu)
        v = filt(C, D, e)
        yh = np.zeros(N)
        for t in range(N):
            yext = y.copy()
            vext = v.copy()
            for s in range(max(0, t - kstep + 1), t + 1):
                val = w_u[s]
                for i in range(1, len(A)):
                    if s - i >= 0:
                        val -= A[i] * yext[s - i]
                # v(s) with e(s)=0 inside the window
                vv = 0.0
                for i in range(1, len(C)):
                    if s - i >= 0 and s - i < t - kstep + 1:
                        vv += C[i] * e[s - i]
                for i in range(1, len(D)):
                    if s - i >= 0:
                        vv -= D[i] * vext[s - i]
                vext[s] = vv
                yext[s] = val + vv
            yh[t] = yext[t]
        return yh

    def compare(it, a):
        if len(a) < 2 or not is_type(a[0], "iddata"):
            err("compare: [yh,fit] = compare(data,sys,kstep)")
        y, u, ts = siso(a[0], "compare", need_input=False)
        models = []
        kstep = None
        for arg in a[1:]:
            if is_type(arg, "idpoly"):
                models.append(parse_model(arg, "compare"))
            elif text_of(arg) is not None:
                continue  # line spec, no plot here
            else:
                kstep = scalar(arg, "compare", "kstep")
        if not models:
            err("compare: مدل idpoly لازم است")
        if kstep is not None and (kstep <= 0
                                  or kstep != int(kstep)):
            if not np.isinf(kstep):
                err("compare: kstep صحیح مثبت یا Inf باشد")
        fits = []
        yh_first = None
        for (A, B, C, D, F, _mts) in models:
            uu = check_input(B, u, "compare")
            if kstep is None or np.isinf(kstep):
                yh = sim_poly(A, B, [1.0], [1.0], F,
                              uu if uu is not None
                              else np.zeros(len(y)))
                # A y = (B/F) u  (simulation, e = 0)
                yh = filt([1.0], A, filt(B, F,
                         uu if uu is not None
                         else np.zeros(len(y))))
            else:
                yh = predict_k(A, B, C, D, F, y, uu, int(kstep))
            denom = np.linalg.norm(y - y.mean())
            fit = 100.0 * (1 - np.linalg.norm(y - yh) / denom) \
                if denom else float("nan")
            fits.append(fit)
            if yh_first is None:
                yh_first = yh
        yh_data = make_data(yh_first.reshape(-1, 1),
                            u.reshape(-1, 1) if u.size
                            else np.zeros((0, 0)), ts)
        fit_arr = np.array(fits).reshape(1, -1) \
            if len(fits) > 1 else np.array([[fits[0]]])
        return multi_out(it, [yh_data, fit_arr])

    def forecast(it, a):
        if len(a) < 3 or not is_type(a[0], "idpoly"):
            err("forecast: yf = forecast(sys,PastData,K,"
                "FutureInputs)")
        A, B, C, D, F, mts = parse_model(a[0], "forecast")
        y, u, ts = siso(a[1], "forecast", need_input=False)
        K = scalar(a[2], "forecast", "K")
        if K <= 0 or K != int(K):
            err("forecast: K صحیح مثبت باشد")
        K = int(K)
        uf = np.zeros(0)
        if len(a) >= 4:
            if is_type(a[3], "iddata"):
                _yf, uf, _ts = siso(a[3], "forecast",
                                    need_input=False)
                if not uf.size:
                    _yy = np.asarray(
                        fields_of(a[3], "iddata",
                                  "forecast")["y"], dtype=float)
                    uf = _yy.ravel()
            else:
                uf = num(a[3], "forecast",
                          "FutureInputs").ravel()
            if len(uf) < K:
                err("forecast: FutureInputs دست‌کم K نمونه "
                    "داشته باشد")
            uf = uf[:K]
        if np.any(B != 0) and uf.size == 0:
            err("forecast: مدل ورودی دارد و FutureInputs "
                "لازم است")
        N = len(y)
        uu = np.concatenate([u if u.size else np.zeros(N),
                             uf if uf.size else np.zeros(K)])
        yext = np.concatenate([y, np.zeros(K)])
        # one-step predictor iterated into the future
        for s in range(N, N + K):
            yh = predict_k(A, B, C, D, F, yext[:s + 1],
                           uu[:s + 1], 1)
            yext[s] = yh[-1]
        return make_data(yext[N:].reshape(-1, 1),
                         uf.reshape(-1, 1) if uf.size
                         else np.zeros((0, 0)), ts)

    # ---------- structure selection ----------

    def delayest(it, a):
        if not a:
            err("delayest: nk = delayest(data,na,nb,nkmax)")
        y, u, _ts = siso(a[0], "delayest", need_input=True)
        na = int(scalar(a[1], "delayest", "na")) \
            if len(a) >= 2 else 2
        nb = int(scalar(a[2], "delayest", "nb")) \
            if len(a) >= 3 else 2
        nkmax = int(scalar(a[3], "delayest", "nkmax")) \
            if len(a) >= 4 else 10
        if na < 0 or nb <= 0 or nkmax < 0:
            err("delayest: na و nb و nkmax معتبر باشند")
        best, best_loss = 0, np.inf
        for nk in range(nkmax + 1):
            A, B = arx_AB(y, u, na, nb, nk)
            e = pred_err(A, B, [1.0], [1.0], [1.0], y, u)
            loss = float(np.mean(e ** 2))
            if loss < best_loss:
                best, best_loss = nk, loss
        return np.array([[float(best)]])

    def struc(it, a):
        if len(a) != 3:
            err("struc: NN = struc(na,nb,nk)")
        vecs = []
        for v in a:
            o = num(v, "struc", "مرتبه").ravel()
            if np.any(o < 0) or np.any(o != np.round(o)):
                err("struc: مرتبه‌ها صحیح نامنفی باشند")
            vecs.append([int(x) for x in o])
        if any(v == 0 for v in vecs[1]):
            err("struc: nb مثبت باشد")
        rows = [[na, nb, nk] for nk in vecs[2]
                for nb in vecs[1] for na in vecs[0]]
        return np.array(rows, dtype=float)

    def arxstruc(it, a):
        if len(a) < 3:
            err("arxstruc: V = arxstruc(ze,zv,NN)")
        ye, ue, _ = siso(a[0], "arxstruc", need_input=True)
        yv, uv, _ = siso(a[1], "arxstruc", need_input=True)
        NN = num(a[2], "arxstruc", "NN")
        if NN.ndim != 2 or NN.shape[1] != 3:
            err("arxstruc: NN ماتریس سه‌ستونه [na nb nk] باشد")
        losses = []
        for row in NN:
            na, nb, nk = (int(x) for x in row)
            A, B = arx_AB(ye, ue, na, nb, nk)
            e = pred_err(A, B, [1.0], [1.0], [1.0], yv, uv)
            losses.append(float(np.sum(e ** 2) / len(yv)))
        V = np.zeros((4, len(NN) + 1))
        V[0, :-1] = losses
        V[0, -1] = len(ye)
        V[1:, :-1] = NN.T
        return V

    def selstruc(it, a):
        if not a:
            err("selstruc: nn = selstruc(V,criterion)")
        V = num(a[0], "selstruc", "V")
        if V.ndim != 2 or V.shape[0] != 4 or V.shape[1] < 2:
            err("selstruc: V خروجی arxstruc باشد")
        crit = 0
        if len(a) >= 2:
            t = text_of(a[1])
            crit = t.strip().upper() if t is not None else \
                scalar(a[1], "selstruc", "criterion")
        losses = V[0, :-1]
        NN = V[1:, :-1].T
        N = V[0, -1]
        d = NN[:, 0] + NN[:, 1]
        if crit == 0:
            vals = losses
        elif crit == "AIC":
            vals = np.log(losses) + 2 * d / N
        elif crit == "MDL":
            vals = np.log(losses) + d * np.log(N) / N
        else:
            err("selstruc: criterion یکی از 0 و 'AIC' و "
                "'MDL' باشد")
        return NN[int(np.argmin(vals))].reshape(1, -1)

    # ---------- idfilt / misdata ----------

    def butter_coeffs(order, wn, kind):
        """Digital Butterworth via bilinear transform."""
        n = order
        poles = np.exp(1j * (np.pi / 2
                             + (2 * np.arange(1, n + 1) - 1)
                             * np.pi / (2 * n)))
        if kind in ("low", "high"):
            wc = math.tan(np.pi * wn / 2)
            if kind == "low":
                pa = wc * poles
                zeros = -np.ones(n)
                gain_at = 1.0  # z = 1
            else:
                pa = wc / poles
                zeros = np.ones(n)
                gain_at = -1.0  # z = -1
            pd = (1 + pa) / (1 - pa)
            num_c = np.poly(zeros).real
            den_c = np.poly(pd).real
            gain = np.polyval(den_c, gain_at) / \
                np.polyval(num_c, gain_at)
            return gain * num_c, den_c
        w1, w2 = wn
        W1 = math.tan(np.pi * w1 / 2)
        W2 = math.tan(np.pi * w2 / 2)
        Bw = W2 - W1
        W0 = math.sqrt(W1 * W2)
        pa = []
        for p in poles:
            if kind == "band":
                # s^2 - B p s + W0^2 = 0
                disc = np.sqrt((Bw * p) ** 2 - 4 * W0 ** 2)
                pa += [(Bw * p + disc) / 2,
                       (Bw * p - disc) / 2]
            else:  # stop: p s^2 - B s + p W0^2 = 0
                disc = np.sqrt(Bw ** 2 - 4 * p ** 2 * W0 ** 2)
                pa += [(Bw + disc) / (2 * p),
                       (Bw - disc) / (2 * p)]
        pa = np.array(pa)
        pd = (1 + pa) / (1 - pa)
        if kind == "band":
            zeros = np.concatenate([np.ones(n), -np.ones(n)])
        else:
            w0 = 2 * math.atan(W0)
            zeros = np.concatenate([
                np.full(n, np.exp(1j * w0)),
                np.full(n, np.exp(-1j * w0))])
        num_c = np.poly(zeros).real
        den_c = np.poly(pd).real
        if kind == "band":
            zc = np.exp(1j * 2 * math.atan(W0))
            gain = abs(np.polyval(den_c, zc)
                       / np.polyval(num_c, zc))
        else:
            gain = np.polyval(den_c, 1.0) / \
                np.polyval(num_c, 1.0)
        return gain * num_c, den_c

    def idfilt(it, a):
        if len(a) < 2:
            err("idfilt: zf = idfilt(z,filter) یا "
                "idfilt(z,ord,Wn)")
        y, u, ts = siso(a[0], "idfilt", need_input=False)
        causality = "causal"
        num_c = den_c = None
        rest = a[1:]
        if isinstance(a[1], CellArray):
            cells = [c for row in a[1].data for c in row]
            if len(cells) != 2:
                err("idfilt: سلول فیلتر {num,den} باشد")
            num_c = poly(cells[0], "idfilt", "num")
            den_c = monic(poly(cells[1], "idfilt", "den"),
                          "idfilt", "den")
            rest = a[2:]
        elif is_type(a[1], "idpoly"):
            A, B, C, D, F, _ = parse_model(a[1], "idfilt")
            num_c = B
            den_c = np.convolve(A, F)
            rest = a[2:]
        else:
            order = scalar(a[1], "idfilt", "ord")
            if order <= 0 or order != int(order) or len(a) < 3:
                err("idfilt: ord صحیح مثبت و Wn لازم است")
            wn = num(a[2], "idfilt", "Wn").ravel()
            if np.any(wn <= 0) or np.any(wn >= 1) \
                    or len(wn) > 2:
                err("idfilt: Wn در (0,1) باشد")
            kind = "low" if len(wn) == 1 else "band"
            rest = a[3:]
            for arg in rest:
                t = text_of(arg)
                if t is None:
                    err("idfilt: گزینه رشته باشد")
                tl = t.strip().lower()
                if tl in ("high", "stop"):
                    kind = tl
                elif tl in ("causal", "noncausal"):
                    causality = tl
                elif tl in ("low", "band"):
                    kind = tl
                else:
                    err(f"idfilt: گزینهٔ '{t}' شناخته نیست")
            if kind in ("low", "high") and len(wn) != 1:
                err("idfilt: Wn اسکالر برای low/high لازم است")
            if kind in ("band", "stop") and len(wn) != 2:
                err("idfilt: Wn دو درایه برای band/stop "
                    "لازم است")
            num_c, den_c = butter_coeffs(
                int(order),
                float(wn[0]) if len(wn) == 1 else wn, kind)
            rest = []
        for arg in rest:
            t = text_of(arg)
            if t is not None and t.strip().lower() in (
                    "causal", "noncausal"):
                causality = t.strip().lower()
            else:
                err("idfilt: گزینهٔ اضافی شناخته نیست")

        def apply(x):
            if causality == "causal":
                return filt(num_c, den_c, x)
            return filt(num_c, den_c,
                        filt(num_c, den_c, x)[::-1])[::-1]

        zf = make_data(apply(y).reshape(-1, 1),
                       apply(u).reshape(-1, 1) if u.size
                       else np.zeros((0, 0)), ts)
        mf = make_model([1.0], num_c, [1.0], [1.0], den_c, ts)
        return multi_out(it, [zf, mf])

    def misdata(it, a):
        if not a:
            err("misdata: Datae = misdata(Data,Model)")
        y, u, ts = siso(a[0], "misdata", need_input=False)
        model = None
        maxiter, tol = 10, 1.0
        if len(a) >= 2:
            if is_type(a[1], "idpoly"):
                model = parse_model(a[1], "misdata")[:5]
            else:
                maxiter = int(scalar(a[1], "misdata",
                                     "Maxiter"))
                if len(a) >= 3:
                    tol = scalar(a[2], "misdata", "Tol")
        y = y.copy()
        u = u.copy()
        miss_y = np.where(~np.isfinite(y))[0]
        miss_u = np.where(~np.isfinite(u))[0] if u.size \
            else np.array([], dtype=int)
        if len(miss_u) and model is not None \
                and not np.any(model[1] != 0):
            err("misdata: مدل ورودی ندارد ولی ورودی گمشده "
                "است")

        def reconstruct(model):
            yy = np.where(np.isfinite(y), y, 0.0)
            uu = np.where(np.isfinite(u), u, 0.0) \
                if u.size else np.zeros(len(y))
            idx = [(0, i) for i in miss_y] + \
                [(1, i) for i in miss_u]
            if not idx:
                return yy, uu
            A, B, C, D, F = model
            e0 = pred_err(A, B, C, D, F, yy, uu)
            jac = np.empty((len(y), len(idx)))
            for j, (which, i) in enumerate(idx):
                dy = np.zeros(len(y))
                du = np.zeros(len(y))
                if which == 0:
                    dy[i] = 1.0
                else:
                    du[i] = 1.0
                jac[:, j] = pred_err(A, B, C, D, F, dy, du)
            sol, *_ = np.linalg.lstsq(jac, -e0, rcond=None)
            for (which, i), v in zip(idx, sol):
                if which == 0:
                    yy[i] = v
                else:
                    uu[i] = v
            return yy, uu

        if model is not None:
            yy, uu = reconstruct(model)
        else:
            # iterate: interpolate, estimate ARX/AR, rebuild
            def interp(x):
                x = x.copy()
                ok = np.isfinite(x)
                if not ok.any():
                    return np.zeros_like(x)
                x[~ok] = np.interp(np.where(~ok)[0],
                                   np.where(ok)[0], x[ok])
                return x
            yy, uu = interp(y), interp(u) if u.size else u
            for _ in range(max(1, maxiter)):
                if u.size:
                    A, B = arx_AB(yy, uu, 2, 2, 1)
                    mdl = (A, B, np.array([1.0]),
                           np.array([1.0]), np.array([1.0]))
                else:
                    A, _B = arx_AB(yy, np.zeros(len(yy)),
                                   2, 0, 0)
                    mdl = (A, np.array([0.0]),
                           np.array([1.0]), np.array([1.0]),
                           np.array([1.0]))
                new_y, new_u = reconstruct(mdl)
                delta = np.max(np.abs(new_y - yy)) \
                    if len(miss_y) else 0.0
                yy, uu = new_y, new_u
                if delta < tol / 100.0:
                    break
        return make_data(yy.reshape(-1, 1),
                         uu.reshape(-1, 1) if u.size
                         else np.zeros((0, 0)), ts)

    # ---------- registration ----------

    S = {}

    def add(nm, fn, help_text, arity_):
        S[nm] = (fn, help_text, arity_, cat)

    add("iddata", iddata,
        "data = iddata(y,u,Ts)\n"
        "دادهٔ ورودی-خروجی شناسایی سیستم؛ y و u ستونی و Ts "
        "زمان نمونه‌برداری (پیش‌فرض 1) است و ویژگی‌ها "
        "OutputData و InputData و Ts و y و u هستند. برای سری "
        "زمانی u را [] بدهید.\n"
        "مثال: z = iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],0.25)", (-1, 1))
    add("idpoly", idpoly,
        "sys = idpoly(A,B,C,D,F,'Ts',Ts)\n"
        "مدل چندجمله‌ای A y = (B/F) u + (C/D) e؛ چندجمله‌ای‌های "
        "ناخواسته 1 و B ناخواسته 0 است.\n"
        "مثال: m = idpoly([1 -1.5 0.7],[0 1 0.5])", (-1, 1))
    add("arx", arx,
        "sys = arx(data,[na nb nk])\n"
        "برآورد ARX با کمترین مربعات (QR)؛ صورت ماتریسی "
        "arx(u,y,[na nb nk]) و AR سری زمانی arx(data,na) نیز "
        "هست. B به شمار nk صفر پیشرو دارد.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m = arx(z,[2 2 1])", (-1, 1))
    add("armax", make_pem("armax", 4),
        "sys = armax(data,[na nb nc nk])\n"
        "برآورد ARMAX با روش خطای پیش‌بینی (گاوس-نیوتن).\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m = armax(z,[2 2 2 1])", (-1, 1))
    add("oe", make_pem("oe", 3),
        "sys = oe(data,[nb nf nk])\n"
        "برآورد Output-Error با روش خطای پیش‌بینی.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m = oe(z,[2 2 1])", (-1, 1))
    add("bj", make_pem("bj", 5),
        "sys = bj(data,[nb nc nd nf nk])\n"
        "برآورد Box-Jenkins با روش خطای پیش‌بینی.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m = bj(z,[2 2 1 2 1])", (-1, 1))
    add("iv4", iv4,
        "sys = iv4(data,[na nb nk])\n"
        "برآورد ARX با متغیر ابزاری چهارمرحله‌ای و "
        "پیش‌فیلتر مدل نویز.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m = iv4(z,[2 2 1])", (-1, 1))
    add("ar", ar,
        "[sys,refl] = ar(y,n,approach,window)\n"
        "برآورد AR سری زمانی اسکالر؛ approach یکی از 'fb' "
        "(پیش‌فرض) و 'ls' و 'yw' و 'burg' و 'gl' است و refl "
        "برای دو روش شبکه‌ای ضرایب بازتاب و زیان مرحله‌هاست.\n"
        "مثال: m = ar([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],4,'burg')", (-1, 2))
    add("cra", cra,
        "[ir,R,cl] = cra(data,M,na,plot)\n"
        "تحلیل همبستگی با پیش‌سفیدسازی AR مرتبهٔ na (پیش‌فرض "
        "10) تا M تأخیر (پیش‌فرض 20)؛ ستون‌های R به ترتیب "
        "lag و Ry و Ru و Ryu و ir پاسخ ضربه است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); ir = cra(z,20,10,0)", (-1, 3))
    add("spa", spa,
        "g = spa(data,M,w)\n"
        "تحلیل طیفی بلکمن-توکی با پنجرهٔ همینگ M؛ خروجی "
        "idfrd با Frequency و ResponseData و SpectrumData "
        "است و w پیش‌فرض [1:128]/128*pi/Ts است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); g = spa(z)", (-1, 1))
    add("etfe", etfe,
        "g = etfe(data,M)\n"
        "برآورد تجربی تابع تبدیل، نسبت تبدیل فوریهٔ خروجی به "
        "ورودی روی بن‌های DFT؛ M پهنای هموارسازی همینگ است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); g = etfe(z)", (-1, 1))
    add("pe", pe,
        "e = pe(sys,data)\n"
        "خطاهای پیش‌بینی یک‌گامی مدل روی داده، به صورت "
        "iddata با خروجی e و ورودی داده.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m=arx(z,[2 2 1]); e = pe(m,z)", (-1, 1))
    add("resid", resid,
        "e = resid(sys,data)\n"
        "باقی‌مانده‌های (خطاهای پیش‌بینی) مدل روی داده؛ "
        "ترتیب resid(data,sys) نیز پذیرفته است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m=arx(z,[2 2 1]); e = resid(m,z)", (-1, 1))
    add("compare", compare,
        "[yh,fit] = compare(data,sys,kstep)\n"
        "خروجی شبیه‌سازی‌شده (یا پیش‌بینی kstep گامی) مدل و "
        "برازش NRMSE درصدی "
        "100*(1-norm(y-yh)/norm(y-mean(y))).\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m=arx(z,[2 2 1]); [yh,fit] = compare(z,m)", (-1, 2))
    add("forecast", forecast,
        "yf = forecast(sys,PastData,K,FutureInputs)\n"
        "پیش‌بینی K گام آینده از دادهٔ گذشته؛ برای مدل "
        "ورودی‌دار FutureInputs لازم است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m=arx(z,[2 2 1]); yf = forecast(m,z,12,zeros(12,1))", (-1, 1))
    add("delayest", delayest,
        "nk = delayest(data,na,nb,nkmax)\n"
        "برآورد تأخیر ورودی با جست‌وجوی nk در مدل ARX کم‌مرتبه "
        "(پیش‌فرض na=nb=2 و nkmax=10).\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); nk = delayest(z)", (-1, 1))
    add("arxstruc", arxstruc,
        "V = arxstruc(ze,zv,NN)\n"
        "زیان (میانگین مربع خطای پیش‌بینی روی zv) هر ساختار "
        "ARX در سطرهای NN؛ سطر نخست V زیان‌ها و ستون آخر "
        "شمار دادهٔ ze است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); V = arxstruc(z,z,struc(1:5,1:5,1))",
        (-1, 1))
    add("selstruc", selstruc,
        "nn = selstruc(V,criterion)\n"
        "انتخاب ساختار از خروجی arxstruc؛ criterion برابر 0 "
        "(کمترین زیان) یا 'AIC' یا 'MDL' است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); V=arxstruc(z,z,struc(1:5,1:5,1)); nn = selstruc(V,'AIC')", (-1, 1))
    add("struc", struc,
        "NN = struc(na,nb,nk)\n"
        "همهٔ ترکیب‌های مرتبه و تأخیر ARX تک‌ورودی؛ هر سطر "
        "[na nb nk] است.\n"
        "مثال: NN = struc(1:5,1:5,1)", (3, 1))
    add("idfilt", idfilt,
        "zf = idfilt(z,filter) یا idfilt(z,ord,Wn,...)\n"
        "فیلتر داده با سلول {num,den} یا مدل idpoly یا "
        "باترورث مرتبهٔ ord و برش Wn (نسبت نایکوئیست) با "
        "گزینه‌های 'high' و 'stop' و 'causal' و "
        "'noncausal'؛ خروجی دوم mf مدل فیلتر است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); zf = idfilt(z,2,0.3)", (-1, 2))
    add("misdata", misdata,
        "Datae = misdata(Data,Model)\n"
        "بازسازی نمونه‌های NaN ورودی و خروجی با کمینه‌سازی "
        "خطای پیش‌بینی مدل؛ بی‌مدل، تکرار برآورد ARX و "
        "بازسازی است.\n"
        "مثال: z=iddata([0.5;1.2;0.8;1.9;0.4;-0.6;0.9;0.2;1.4;0.1;-0.8;0.6;1.7;0.3;1.1;0.0;1.5;2.0;0.2;-0.9;0.7;-0.1;1.3;1.8;0.0;0.9;-0.4;-1.0;0.5;-0.2],[1;-1;1;1;-1;-1;1;-1;1;-1;-1;1;1;-1;1;-1;1;1;-1;-1;1;-1;1;1;-1;1;-1;-1;1;-1],1); m=arx(z,[2 2 1]); ze = misdata(z,m)", (-1, 1))
    return S
