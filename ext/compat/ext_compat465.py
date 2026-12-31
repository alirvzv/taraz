"""گام ۴۶۵ (Lane 1) — بستن نقص‌های D1 تا D6 خانوادهٔ
Sensor Fusion and Tracking در fuzz462-fa.md، با سند MathWorks.

D1 دیسپچ بسته شد: predict و distance و class روی ساختار
فیلتر (FilterClass) کار می‌کنند و ورودی غیرفیلتری به تابع
اصلی خانه می‌رسد؛ class فیلتر نام کلاس مستند را می‌گوید.
D2 correct و predict و correctjpda حالت درونی ساختار ورودی
را درجا به‌روز می‌کنند (handle class مستند)؛ مانده: نام
مستعار ساخته‌شده با انتساب (g=f) کپی خانه است و جهش را
نمی‌بیند، چون انتساب ساختار در خانه مقدارمحور است.
D3 از ۳۵ همسایهٔ کاتالوگ ۳۱ نام ساخته شد؛ ctra و ctrajac
و gyrocal و fuse تابع مستند MathWorks نیستند و رد و پین
شدند (fuse نام روش نیست؛ روش‌ها fusemag و fusegps‌اند و
کالیبراسیون ژیروسکوپ gyroparams است نه gyrocal).
D4 نام برهنهٔ سازنده‌ها در mr.py افزوده شد.
D5 smooth (RTS روی تاریخچهٔ predict/correct) و retrodict
با MaxNumOOSMSteps و پیش‌بینی با نویز غیرجمعی
(HasAdditiveProcessNoise نادرست) برای EKF و UKF و CKF
ساخته شد؛ retroCorrect ساخته نشد (مانده).
D6 init* آشکارسازی spherical با MeasurementParameters را
به حالت مکانی بدل می‌کند (آزیموت/ارتفاع/برد و نرخ برد).

قراردادهای پین‌شده (MATLAB زنده وارسی نشده): ضرایب ABF و
بذر PF و بهرهٔ مکمل اینرسی و هستهٔ سادهٔ ردیاب‌ها
(GNN/JPDA/TOMHT/PHD) و insfilter* خانه است؛ ردیاب و فیلتر
اینرسی شیء فراخوانی‌پذیر نیستند و به‌روزرسانی ردیاب با
correct(tracker,detections,time) و تصحیح مغناطیس/GPS با
correct(f,'mag'/'gps',...) است؛ تاریخچهٔ هموارسازی در
میدان افزودهٔ History465 نگه داشته می‌شود.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    name_value = H["name_value"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    cat = "ردیابی و همجوشی حسگر"

    import mr as _mr
    ORIG = {n: _mr.BUILTINS[n] for n in (
        "predict", "distance", "class", "correct", "residual",
        "likelihood", "initcvkf", "initcakf", "initcvekf",
        "initcaekf", "initctekf", "initcvukf", "initcaukf",
        "initctukf")}
    ORIG_HELP = {n: _mr.BUILTIN_HELP.get(n, "") for n in ORIG}

    OLD = ("trackingKF", "trackingEKF", "trackingUKF",
           "trackingCKF")
    NEWF = ("trackingABF", "trackingGSF", "trackingPF",
            "trackingIMM", "trackingMSCEKF")
    TRACKERS = ("multiObjectTracker", "trackerGNN",
                "trackerJPDA", "trackerTOMHT", "trackerPHD")
    INERTIAL = ("ahrsfilter", "imufilter", "insfilter",
                "insfilterMARG", "insfilterAsync")
    KNOWN = OLD + NEWF + TRACKERS + INERTIAL + (
        "objectDetection", "objectTrack")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def need(name, a, lo, hi=None):
        if len(a) < lo or (hi is not None and len(a) > hi):
            err(name, "شمار ورودی نادرست است")

    def mat(name, v, what="ورودی"):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StructArray, StringArray)):
            err(name, f"{what} ماتریس عددی حقیقی است")
        try:
            a = np.asarray(as_array(v), dtype=float)
        except Exception:
            err(name, f"{what} ماتریس عددی حقیقی است")
        if a.ndim == 0:
            a = a.reshape(1, 1)
        if a.ndim == 1:
            a = a.reshape(1, -1)
        if a.ndim != 2 or not np.all(np.isfinite(a)):
            err(name, f"{what} ماتریس عددی حقیقی متناهی است")
        return a

    def scalar(name, v, what, positive=False,
               nonnegative=False):
        a = mat(name, v, what)
        if a.size != 1:
            err(name, f"{what} اسکالر است")
        x = float(a.ravel()[0])
        if positive and x <= 0:
            err(name, f"{what} مثبت است")
        if nonnegative and x < 0:
            err(name, f"{what} نامنفی است")
        return x

    def scalar_inf(name, v, what):
        if isinstance(v, float) and math.isinf(v):
            return v
        a = mat(name, v, what) if not (
            isinstance(v, np.ndarray) and v.size == 1
            and np.isinf(v.ravel()[0])) else v
        x = float(np.asarray(a, dtype=float).ravel()[0])
        if x < 0:
            err(name, f"{what} نامنفی است")
        return x

    def text(name, v, what, allowed=None):
        t = text_of(v)
        if t is None:
            err(name, f"{what} رشته است")
        t = t.strip()
        if allowed is not None:
            for a in allowed:
                if t.lower() == a.lower():
                    return a
            err(name, f"{what} یکی از " + " و ".join(allowed)
                + " است")
        return t

    def boolv(name, v, what):
        t = text_of(v)
        if t is not None:
            s = t.strip().lower()
            if s in ("true", "on"):
                return True
            if s in ("false", "off"):
                return False
            err(name, f"{what} منطقی است")
        x = scalar(name, v, what)
        if x not in (0.0, 1.0):
            err(name, f"{what} منطقی اسکالر است")
        return bool(x)

    def struct_of(d):
        return StructArray(list(d.keys()), [[dict(d)]])

    def is_struct(v):
        return isinstance(v, StructArray) and v.shape == (1, 1)

    def fields(v):
        return v.data[0][0]

    def cls_of(v):
        if is_struct(v):
            c = fields(v).get("FilterClass")
            if c in KNOWN:
                return c
        return None

    def set_field(v, key, value):
        fd = fields(v)
        if key not in v.fields:
            v.fields.append(key)
        fd[key] = value

    def cov(name, v, n, what, psd=True):
        a = mat(name, v, what)
        if a.size == 1:
            a = float(a.ravel()[0]) * np.eye(n)
        if a.shape != (n, n):
            err(name, f"{what} باید {n}×{n} یا اسکالر باشد")
        if not np.allclose(a, a.T, rtol=1e-9, atol=1e-12):
            err(name, f"{what} متقارن است")
        a = (a + a.T) / 2
        if psd and np.linalg.eigvalsh(a).min() < -1e-9 * max(
                1.0, np.abs(a).max()):
            err(name, f"{what} نیمه‌معین مثبت است")
        return a

    def call(it, name, fun, args, nout=1):
        it._nout_stack.append(nout)
        try:
            if text_of(fun) is not None:
                return it.call_named(text_of(fun), args, nout)
            try:
                return it.call_handle(fun, args, nout)
            except AttributeError:
                err(name, "دستگیرهٔ تابع (@f) می‌خواهد")
        finally:
            it._nout_stack.pop()

    def handle_name(fun):
        return getattr(fun, "name", None)

    def default_handle(nm):
        return _mr.FunctionHandle(name=nm)

    def parse_nv(name, a, allowed):
        if not a:
            return {}
        return name_value(name, list(a), allowed)

    def get_opt(opts, key, default=None):
        for k, v in opts.items():
            if k.lower() == key.lower():
                return v
        return default

    def col(name, v, what="State"):
        a = mat(name, v, what)
        if a.shape[1] != 1 and a.shape[0] == 1:
            a = a.T
        if a.shape[1] != 1:
            err(name, f"{what} بردار ستونی است")
        return a

    # ---------- motion models: singer / ctrv ----------
    def singer_mat(dt, tau, d):
        e = math.exp(-dt / tau)
        blk = np.array(
            [[1.0, dt, tau * dt - tau * tau * (1 - e)],
             [0.0, 1.0, tau * (1 - e)],
             [0.0, 0.0, e]])
        J = np.zeros((3 * d, 3 * d))
        for i in range(d):
            J[3 * i:3 * i + 3, 3 * i:3 * i + 3] = blk
        return J

    def singer_state(name, v):
        a = mat(name, v, "state")
        if a.shape[0] not in (3, 6, 9):
            if a.shape[0] == 1 and a.shape[1] in (3, 6, 9):
                a = a.T
            else:
                err(name, "state باید 3 یا 6 یا 9 سطر باشد")
        return a

    def parse_singer_args(name, a):
        need(name, a, 1, 3)
        s = singer_state(name, a[0])
        dt = scalar(name, a[1], "dt", positive=True) \
            if len(a) >= 2 else 1.0
        tau = scalar(name, a[2], "tau", positive=True) \
            if len(a) >= 3 else 20.0
        return s, dt, tau

    def b_singer(it, a):
        s, dt, tau = parse_singer_args("singer", a)
        return singer_mat(dt, tau, s.shape[0] // 3) @ s

    def b_singerjac(it, a):
        s, dt, tau = parse_singer_args("singerjac", a)
        d = s.shape[0] // 3
        J = singer_mat(dt, tau, d)
        Jw = np.zeros((3 * d, d))
        for i in range(d):
            Jw[3 * i:3 * i + 3, i] = J[3 * i:3 * i + 3,
                                       3 * i + 2]
        return multi_out(it, [J, Jw])

    def ctrv_state(name, v):
        a = mat(name, v, "state")
        if a.shape[0] not in (5, 7):
            if a.shape[0] == 1 and a.shape[1] in (5, 7):
                a = a.T
            else:
                err(name, "state باید 5 یا 7 سطر باشد")
        return a

    def ctrv_trans(s, dt, w=None):
        out = s.copy()
        th = np.deg2rad(s[3])
        om = np.deg2rad(s[4])
        spd = s[2]
        small = np.abs(om) < 1e-12
        om_safe = np.where(small, 1.0, om)
        dx = np.where(
            small, spd * np.cos(th) * dt,
            spd / om_safe * (np.sin(th + om * dt)
                             - np.sin(th)))
        dy = np.where(
            small, spd * np.sin(th) * dt,
            spd / om_safe * (-np.cos(th + om * dt)
                             + np.cos(th)))
        out[0] = s[0] + dx
        out[1] = s[1] + dy
        out[3] = s[3] + s[4] * dt
        if s.shape[0] == 7:
            out[5] = s[5] + dt * s[6]
        if w is not None:
            out[0] += 0.5 * dt * dt * w[0] * np.cos(th)
            out[1] += 0.5 * dt * dt * w[0] * np.sin(th)
            out[2] += dt * w[0]
            out[3] += 0.5 * dt * dt * w[1]
            out[4] += dt * w[1]
            if s.shape[0] == 7:
                out[5] += 0.5 * dt * dt * w[2]
                out[6] += dt * w[2]
        return out

    def parse_ctrv_args(name, a):
        need(name, a, 1, 3)
        s = ctrv_state(name, a[0])
        if len(a) == 1:
            return s, 1.0, None
        if len(a) == 2:
            return s, scalar(name, a[1], "dt",
                             positive=True), None
        dt = scalar(name, a[2], "dt", positive=True)
        w = mat(name, a[1], "w")
        nw = 2 if s.shape[0] == 5 else 3
        if w.size == 1:
            w = np.full((nw, s.shape[1]),
                        float(w.ravel()[0]))
        if w.shape != (nw, s.shape[1]):
            err(name, f"w باید {nw}×{s.shape[1]} یا اسکالر باشد")
        return s, dt, w

    def b_ctrv(it, a):
        s, dt, w = parse_ctrv_args("ctrv", a)
        return ctrv_trans(s, dt, w)

    def b_ctrvjac(it, a):
        s, dt, _w = parse_ctrv_args("ctrvjac", a)
        if s.shape[1] != 1:
            err("ctrvjac", "state یک ستون است")
        x = s[:, 0]
        n = x.size
        th, om = math.radians(x[3]), math.radians(x[4])
        spd = x[2]
        k = math.pi / 180.0
        J = np.eye(n)
        if abs(om) < 1e-12:
            J[0, 2] = math.cos(th) * dt
            J[0, 3] = -spd * math.sin(th) * dt * k
            J[0, 4] = -spd * math.sin(th) * dt * dt / 2 * k
            J[1, 2] = math.sin(th) * dt
            J[1, 3] = spd * math.cos(th) * dt * k
            J[1, 4] = spd * math.cos(th) * dt * dt / 2 * k
        else:
            sd = math.sin(th + om * dt) - math.sin(th)
            cd = -math.cos(th + om * dt) + math.cos(th)
            J[0, 2] = sd / om
            J[0, 3] = spd / om * (math.cos(th + om * dt)
                                  - math.cos(th)) * k
            J[0, 4] = spd * (dt * math.cos(th + om * dt) / om
                             - sd / om ** 2) * k
            J[1, 2] = cd / om
            J[1, 3] = spd / om * sd * k
            J[1, 4] = spd * (dt * math.sin(th + om * dt) / om
                             - cd / om ** 2) * k
        J[3, 4] = dt
        if n == 7:
            J[5, 6] = dt
        nw = 2 if n == 5 else 3
        Jw = np.zeros((n, nw))
        Jw[0, 0] = 0.5 * dt * dt * math.cos(th)
        Jw[1, 0] = 0.5 * dt * dt * math.sin(th)
        Jw[2, 0] = dt
        Jw[3, 1] = 0.5 * dt * dt
        Jw[4, 1] = dt
        if n == 7:
            Jw[5, 2] = 0.5 * dt * dt
            Jw[6, 2] = dt
        return multi_out(it, [J, Jw])

    # ---------- measurement (singer = ca layout, ctrv) ----------
    def meas_params(name, a):
        prm = {"frame": "rectangular", "origin": np.zeros(3),
               "ovel": np.zeros(3), "laxes": np.eye(3),
               "hasaz": True, "hasel": True, "hasrange": True,
               "hasvel": True, "structured": False,
               "transpose": False}
        if len(a) == 1:
            return prm
        if is_struct(a[1]):
            if len(a) != 2:
                err(name, "شمار ورودی نادرست است")
            prm["structured"] = True
            for kk, v in fields(a[1]).items():
                lk = kk.lower()
                if lk == "frame":
                    prm["frame"] = text(
                        name, v, "Frame",
                        ["rectangular", "spherical"]).lower()
                elif lk in ("originposition", "originvelocity"):
                    vec = mat(name, v, kk).ravel()
                    if vec.size != 3:
                        err(name, f"{kk} سه مؤلفه است")
                    prm["origin" if lk == "originposition"
                        else "ovel"] = vec
                elif lk == "orientation":
                    prm["laxes"] = mat(name, v, kk)
                    if prm["laxes"].shape != (3, 3):
                        err(name, "Orientation باید 3×3 باشد")
                elif lk in ("hasazimuth", "haselevation",
                            "hasrange", "hasvelocity"):
                    key = {"hasazimuth": "hasaz",
                           "haselevation": "hasel",
                           "hasrange": "hasrange",
                           "hasvelocity": "hasvel"}[lk]
                    prm[key] = boolv(name, v, kk)
                elif lk == "isparenttochild":
                    prm["transpose"] = boolv(name, v, kk)
                else:
                    err(name, f"میدان ناشناختهٔ پارامتر: {kk}")
            return prm
        prm["frame"] = text(name, a[1], "frame",
                            ["rectangular",
                             "spherical"]).lower()
        if len(a) >= 3:
            prm["origin"] = mat(name, a[2],
                                "sensorpos").ravel()
            if prm["origin"].size != 3:
                err(name, "sensorpos سه مؤلفه است")
        if len(a) >= 4:
            prm["ovel"] = mat(name, a[3],
                              "sensorvel").ravel()
            if prm["ovel"].size != 3:
                err(name, "sensorvel سه مؤلفه است")
        if len(a) >= 5:
            prm["laxes"] = mat(name, a[4], "laxes")
            if prm["laxes"].shape != (3, 3):
                err(name, "laxes باید 3×3 باشد")
        if len(a) > 5:
            err(name, "شمار ورودی نادرست است")
        return prm

    def pv_of(kind, s):
        n = s.shape[1]
        p, v = np.zeros((3, n)), np.zeros((3, n))
        if kind == "singer":
            d = s.shape[0] // 3
            p[:d] = s[0::3]
            v[:d] = s[1::3]
        else:  # ctrv
            th = np.deg2rad(s[3])
            p[0], p[1] = s[0], s[1]
            v[0] = s[2] * np.cos(th)
            v[1] = s[2] * np.sin(th)
            if s.shape[0] == 7:
                p[2], v[2] = s[5], s[6]
        return p, v

    def dpv_of(kind, s):
        n = s.shape[0]
        D = np.zeros((6, n))
        if kind == "singer":
            d = n // 3
            for i in range(d):
                D[i, 3 * i] = 1
                D[3 + i, 3 * i + 1] = 1
        else:
            th = math.radians(s[3, 0])
            spd = s[2, 0]
            k = math.pi / 180.0
            D[0, 0] = D[1, 1] = 1
            D[3, 2] = math.cos(th)
            D[3, 3] = -spd * math.sin(th) * k
            D[4, 2] = math.sin(th)
            D[4, 3] = spd * math.cos(th) * k
            if n == 7:
                D[2, 5] = D[5, 6] = 1
        return D

    def spherical(p, v):
        x, y, z = p
        r = np.sqrt(x * x + y * y + z * z)
        az = np.degrees(np.arctan2(y, x))
        el = np.degrees(np.arcsin(np.where(
            r > 0, z / np.where(r > 0, r, 1.0), 0.0)))
        rr = np.where(r > 0,
                      (x * v[0] + y * v[1] + z * v[2]) /
                      np.where(r > 0, r, 1.0), 0.0)
        return np.vstack([az, el, r, rr])

    def select_rows(name, prm, full, bounds):
        if not prm["structured"] or \
                prm["frame"] != "spherical":
            return full, bounds
        keep = [i for i, kk in enumerate(
            ("hasaz", "hasel", "hasrange", "hasvel"))
            if prm[kk]]
        if not keep:
            err(name, "دست‌کم یک مؤلفهٔ اندازه‌گیری لازم است")
        return full[keep], bounds[keep]

    def meas_core(name, kind, s, prm):
        p, v = pv_of(kind, s)
        R = prm["laxes"] if prm["transpose"] \
            else prm["laxes"].T
        pl = R @ (p - prm["origin"][:, None])
        vl = R @ (v - prm["ovel"][:, None])
        if prm["frame"] == "spherical":
            bounds = np.array([[-180., 180.], [-90., 90.],
                               [-np.inf, np.inf],
                               [-np.inf, np.inf]])
            return select_rows(name, prm,
                               spherical(pl, vl), bounds)
        full = np.vstack([pl, vl]) if (
            prm["structured"] and prm["hasvel"]) else pl
        return full, np.tile(np.array([[-np.inf, np.inf]]),
                             (full.shape[0], 1))

    def make_meas(name, kind):
        def f(it, a):
            need(name, a, 1, 5)
            s = singer_state(name, a[0]) if kind == "singer" \
                else ctrv_state(name, a[0])
            prm = meas_params(name, a)
            m, b = meas_core(name, kind, s, prm)
            return multi_out(it, [m, b])
        return f

    def make_meas_jac(name, kind):
        def f(it, a):
            need(name, a, 1, 5)
            s = singer_state(name, a[0]) if kind == "singer" \
                else ctrv_state(name, a[0])
            if s.shape[1] != 1:
                err(name, "state یک ستون است")
            prm = meas_params(name, a)
            p, v = pv_of(kind, s)
            R = prm["laxes"] if prm["transpose"] \
                else prm["laxes"].T
            pl = (R @ (p - prm["origin"][:, None]))[:, 0]
            vl = (R @ (v - prm["ovel"][:, None]))[:, 0]
            D = dpv_of(kind, s)
            T = np.zeros((6, 6))
            T[:3, :3] = R
            T[3:, 3:] = R
            D = T @ D
            if prm["frame"] == "rectangular":
                return D if (prm["structured"]
                             and prm["hasvel"]) else D[:3]
            x, y, z = pl
            vx, vy, vz = vl
            r2 = x * x + y * y + z * z
            r = math.sqrt(r2)
            rho2 = x * x + y * y
            if r == 0 or rho2 == 0:
                err(name, "ژاکوبین کروی در مبدأ/محور z وجود ندارد")
            k = 180.0 / math.pi
            J = np.zeros((4, 6))
            J[0, 0], J[0, 1] = -y / rho2 * k, x / rho2 * k
            J[1, 0] = -z * x / (r2 * math.sqrt(rho2)) * k
            J[1, 1] = -z * y / (r2 * math.sqrt(rho2)) * k
            J[1, 2] = math.sqrt(rho2) / r2 * k
            J[2, :3] = [x / r, y / r, z / r]
            pdv = x * vx + y * vy + z * vz
            J[3, :3] = (np.array([vx, vy, vz]) / r
                        - pdv * np.array([x, y, z]) / r ** 3)
            J[3, 3:] = [x / r, y / r, z / r]
            bounds = np.array([[-180., 180.], [-90., 90.],
                               [-np.inf, np.inf],
                               [-np.inf, np.inf]])
            return select_rows(name, prm, J @ D, bounds)[0]
        return f

    # ---------- linear model matrices (KF/ABF) ----------
    KF_MODELS = {
        "1d constant velocity": (1, "cv"),
        "2d constant velocity": (2, "cv"),
        "3d constant velocity": (3, "cv"),
        "1d constant acceleration": (1, "ca"),
        "2d constant acceleration": (2, "ca"),
        "3d constant acceleration": (3, "ca"),
    }

    def lin_matrices(d, kind, dt):
        step = 2 if kind == "cv" else 3
        n = step * d
        A = np.eye(n)
        Hm = np.zeros((d, n))
        G = np.zeros((n, d))
        for i in range(d):
            A[step * i, step * i + 1] = dt
            if kind == "ca":
                A[step * i, step * i + 2] = 0.5 * dt * dt
                A[step * i + 1, step * i + 2] = dt
                G[3 * i, i] = dt ** 3 / 6
                G[3 * i + 1, i] = 0.5 * dt * dt
                G[3 * i + 2, i] = dt
            else:
                G[2 * i, i] = 0.5 * dt * dt
                G[2 * i + 1, i] = dt
            Hm[i, step * i] = 1
        return A, Hm, G

    def model_of(name, opts):
        model = text(name, get_opt(opts, "MotionModel",
                                   "2D Constant Velocity"),
                     "MotionModel")
        key = " ".join(model.lower().split())
        if key not in KF_MODELS:
            err(name, "MotionModel ناشناخته است")
        d, kind = KF_MODELS[key]
        return d, kind, f"{d}D Constant " + (
            "Velocity" if kind == "cv" else "Acceleration")

    def b_tracking_abf(it, a):
        opts = parse_nv("trackingABF", a, [
            "MotionModel", "State", "StateCovariance",
            "ProcessNoise", "MeasurementNoise", "Coefficients",
            "EnableSmoothing", "MaxNumSmoothingSteps",
            "MaxNumOOSMSteps"])
        d, kind, model_name = model_of("trackingABF", opts)
        step = 2 if kind == "cv" else 3
        n = step * d
        sv = get_opt(opts, "State")
        if sv is None:
            state = np.zeros((n, 1))
        else:
            m = mat("trackingABF", sv, "State")
            if m.size == 1:
                state = np.full((n, 1), float(m.ravel()[0]))
            else:
                state = col("trackingABF", sv)
                if state.shape != (n, 1):
                    err("trackingABF", f"State باید {n}×1 باشد")
        P = cov("trackingABF",
                get_opt(opts, "StateCovariance", np.eye(n)),
                n, "StateCovariance")
        Q = cov("trackingABF",
                get_opt(opts, "ProcessNoise", np.eye(d)),
                d, "ProcessNoise")
        R = cov("trackingABF",
                get_opt(opts, "MeasurementNoise", np.eye(d)),
                d, "MeasurementNoise")
        cv = get_opt(opts, "Coefficients")
        if cv is None:
            coeff = np.array([[0.5, 0.5]] if kind == "cv"
                             else [[0.5, 0.5, 0.5]])
        else:
            coeff = mat("trackingABF", cv, "Coefficients")
            if coeff.size == 1:
                coeff = np.full((1, step),
                                float(coeff.ravel()[0]))
            coeff = coeff.reshape(1, -1)
            if coeff.shape != (1, step):
                err("trackingABF",
                    f"Coefficients باید {step} مؤلفه باشد")
        return struct_of({
            "FilterClass": "trackingABF", "State": state,
            "StateCovariance": P, "MotionModel": model_name,
            "ProcessNoise": Q, "MeasurementNoise": R,
            "Coefficients": coeff,
            "EnableSmoothing": boolv(
                "trackingABF",
                get_opt(opts, "EnableSmoothing", 0.0),
                "EnableSmoothing"),
            "MaxNumSmoothingSteps": np.array([[
                scalar_inf("trackingABF", get_opt(opts, "MaxNumSmoothingSteps", np.inf), "MaxNumSmoothingSteps")]]),
            "MaxNumOOSMSteps": np.array([[
                scalar("trackingABF",
                       get_opt(opts, "MaxNumOOSMSteps", 0.0),
                       "MaxNumOOSMSteps",
                       nonnegative=True)]])})

    def cell_filters(name, v):
        if isinstance(v, CellArray):
            items = v.flat_column_major()
        elif is_struct(v):
            items = [v]
        else:
            err(name, "سلول فیلترهای ردیابی می‌خواهد")
        if not items:
            err(name, "دست‌کم یک فیلتر لازم است")
        for f in items:
            if cls_of(f) not in OLD + NEWF:
                err(name, "هر مؤلفه فیلتر ردیابی است")
        return items

    def weights_of(name, v, count, what="ModelProbabilities"):
        if v is None:
            return np.full(count, 1.0 / count)
        w = mat(name, v, what).ravel()
        if w.size != count or np.any(w < 0) or w.sum() <= 0:
            err(name, f"{what} بردار احتمال {count} مؤلفه‌ای است")
        return w / w.sum()

    def combine(states, covs, w):
        x = sum(wi * xi for wi, xi in zip(w, states))
        P = sum(wi * (Pi + np.outer(xi - x, xi - x))
                for wi, xi, Pi in zip(w, states, covs))
        return x, (P + P.T) / 2

    def sub_state(f):
        fd = fields(f)
        return (np.asarray(fd["State"], dtype=float).ravel(),
                np.asarray(fd["StateCovariance"],
                           dtype=float))

    def refresh_mixture(v):
        fd = fields(v)
        subs = fd["TrackingFilters"].flat_column_major()
        w = np.asarray(fd["ModelProbabilities"],
                       dtype=float).ravel()
        states, covs = [], []
        for f in subs:
            x, P = sub_state(f)
            states.append(x)
            covs.append(P)
        x, P = combine(states, covs, w)
        fd["State"] = x.reshape(-1, 1)
        fd["StateCovariance"] = P
        return x, P

    def b_tracking_gsf(it, a):
        pos, rest = [], list(a)
        while rest and text_of(rest[0]) is None and \
                len(pos) < 2:
            pos.append(rest.pop(0))
        opts = parse_nv("trackingGSF", rest, [
            "TrackingFilters", "ModelProbabilities",
            "MeasurementNoise", "EnableSmoothing",
            "MaxNumSmoothingSteps", "MaxNumOOSMSteps"])
        if pos:
            subs = cell_filters("trackingGSF", pos[0])
        elif get_opt(opts, "TrackingFilters") is not None:
            subs = cell_filters(
                "trackingGSF",
                get_opt(opts, "TrackingFilters"))
        else:
            subs = [call(it, "trackingGSF",
                         default_handle("trackingEKF"), []),
                    call(it, "trackingGSF",
                         default_handle("trackingEKF"), [])]
        n = sub_state(subs[0])[0].size
        for f in subs:
            if sub_state(f)[0].size != n:
                err("trackingGSF",
                    "حالت همهٔ فیلترها هم‌اندازه است")
        wv = pos[1] if len(pos) == 2 else get_opt(
            opts, "ModelProbabilities")
        w = weights_of("trackingGSF", wv, len(subs))
        d = {"FilterClass": "trackingGSF",
             "State": np.zeros((n, 1)),
             "StateCovariance": np.eye(n),
             "TrackingFilters": CellArray(
                 [[f] for f in subs]),
             "ModelProbabilities": w.reshape(-1, 1),
             "MeasurementNoise": mat(
                 "trackingGSF",
                 get_opt(opts, "MeasurementNoise", 1.0),
                 "MeasurementNoise"),
             "EnableSmoothing": boolv(
                 "trackingGSF",
                 get_opt(opts, "EnableSmoothing", 0.0),
                 "EnableSmoothing")}
        v = struct_of(d)
        refresh_mixture(v)
        return v

    def b_tracking_pf(it, a):
        pos, rest = [], list(a)
        while rest and text_of(rest[0]) is None and \
                len(pos) < 3:
            pos.append(rest.pop(0))
        if len(pos) not in (0, 3):
            err("trackingPF", "صورت مستند "
                "(transitionfcn,measurementfcn,state) یا "
                "نام-مقدار است")
        opts = parse_nv("trackingPF", rest, [
            "State", "StateCovariance", "StateTransitionFcn",
            "MeasurementFcn", "ProcessNoise",
            "MeasurementNoise", "NumParticles", "Particles",
            "Weights", "HasAdditiveProcessNoise",
            "HasAdditiveMeasurementNoise",
            "HasMeasurementWrapping", "ResamplingMethod",
            "StateEstimationMethod", "EnableSmoothing",
            "MaxNumSmoothingSteps", "MaxNumOOSMSteps"])
        trans = pos[0] if pos else get_opt(
            opts, "StateTransitionFcn",
            default_handle("constvel"))
        meas = pos[1] if pos else get_opt(
            opts, "MeasurementFcn", default_handle("cvmeas"))
        sv = pos[2] if pos else get_opt(opts, "State")
        state = np.zeros((4, 1)) if sv is None else col(
            "trackingPF", sv)
        n = state.shape[0]
        P = cov("trackingPF",
                get_opt(opts, "StateCovariance", np.eye(n)),
                n, "StateCovariance")
        num = int(scalar("trackingPF",
                         get_opt(opts, "NumParticles", 1000.0),
                         "NumParticles", positive=True))
        pv = get_opt(opts, "Particles")
        if pv is not None:
            particles = mat("trackingPF", pv, "Particles")
            if particles.shape[0] != n:
                err("trackingPF", "Particles سطر نادرست دارد")
            num = particles.shape[1]
        else:
            rng = np.random.RandomState(465)
            L = np.linalg.cholesky(P + 1e-12 * np.eye(n))
            particles = state + L @ rng.randn(n, num)
        wv = get_opt(opts, "Weights")
        w = weights_of("trackingPF", wv, num, "Weights") \
            if wv is not None else np.full(num, 1.0 / num)
        d = {"FilterClass": "trackingPF", "State": state,
             "StateCovariance": P,
             "StateTransitionFcn": trans,
             "ProcessNoise": mat(
                 "trackingPF",
                 get_opt(opts, "ProcessNoise", 1.0),
                 "ProcessNoise"),
             "HasAdditiveProcessNoise": boolv(
                 "trackingPF",
                 get_opt(opts, "HasAdditiveProcessNoise", 1.0),
                 "HasAdditiveProcessNoise"),
             "MeasurementFcn": meas,
             "HasMeasurementWrapping": boolv(
                 "trackingPF",
                 get_opt(opts, "HasMeasurementWrapping", 0.0),
                 "HasMeasurementWrapping"),
             "MeasurementNoise": mat(
                 "trackingPF",
                 get_opt(opts, "MeasurementNoise", 1.0),
                 "MeasurementNoise"),
             "HasAdditiveMeasurementNoise": boolv(
                 "trackingPF",
                 get_opt(opts,
                         "HasAdditiveMeasurementNoise", 1.0),
                 "HasAdditiveMeasurementNoise"),
             "NumParticles": np.array([[float(num)]]),
             "Particles": particles,
             "Weights": w.reshape(1, -1),
             "ResamplingMethod": text(
                 "trackingPF",
                 get_opt(opts, "ResamplingMethod",
                         "systematic"),
                 "ResamplingMethod",
                 ["systematic", "multinomial", "residual",
                  "stratified"]),
             "StateEstimationMethod": text(
                 "trackingPF",
                 get_opt(opts, "StateEstimationMethod", "mean"),
                 "StateEstimationMethod",
                 ["mean", "maxweight"]),
             "EnableSmoothing": boolv(
                 "trackingPF",
                 get_opt(opts, "EnableSmoothing", 0.0),
                 "EnableSmoothing")}
        v = struct_of(d)
        pf_refresh(v)
        return v

    def pf_refresh(v):
        fd = fields(v)
        parts = np.asarray(fd["Particles"], dtype=float)
        w = np.asarray(fd["Weights"], dtype=float).ravel()
        w = w / w.sum()
        fd["Weights"] = w.reshape(1, -1)
        if fd.get("StateEstimationMethod") == "maxweight":
            x = parts[:, int(np.argmax(w))]
        else:
            x = parts @ w
        dx = parts - x[:, None]
        P = (dx * w) @ dx.T
        fd["State"] = x.reshape(-1, 1)
        fd["StateCovariance"] = (P + P.T) / 2
        return x, fd["StateCovariance"]

    def kind_of_filter(f):
        fd = fields(f)
        cls = fd.get("FilterClass")
        if cls in ("trackingKF", "trackingABF"):
            model = str(fd.get("MotionModel", ""))
            if "Velocity" in model:
                return "cv"
            if "Acceleration" in model:
                return "ca"
            return "custom"
        nm = handle_name(fd.get("StateTransitionFcn"))
        return {"constvel": "cv", "constacc": "ca",
                "singer": "ca", "constturn": "ct",
                "ctrv": "ctrv"}.get(nm, "custom")

    def pos_vel_of(kind, x):
        if kind == "cv":
            d = x.size // 2
            return x[0::2].copy(), x[1::2].copy(), None
        if kind == "ca":
            d = x.size // 3
            return (x[0::3].copy(), x[1::3].copy(),
                    x[2::3].copy())
        if kind == "ct":
            p = np.array([x[0], x[2]] + ([x[5]]
                                         if x.size == 7
                                         else []))
            v = np.array([x[1], x[3]] + ([x[6]]
                                         if x.size == 7
                                         else []))
            return p, v, np.array([x[4]])
        if kind == "ctrv":
            th = math.radians(x[3])
            p = np.array([x[0], x[1]] + ([x[5]]
                                         if x.size == 7
                                         else []))
            v = np.array([x[2] * math.cos(th),
                          x[2] * math.sin(th)]
                         + ([x[6]] if x.size == 7 else []))
            return p, v, np.array([x[4]])
        return x.copy(), np.zeros_like(x), None

    def embed_state(kind, n, p, v, extra):
        x = np.zeros(n)
        if kind == "cv":
            d = n // 2
            x[0::2] = p[:d] if p.size >= d else np.pad(
                p, (0, d - p.size))
            x[1::2] = v[:d] if v.size >= d else np.pad(
                v, (0, d - v.size))
        elif kind == "ca":
            d = n // 3
            for arr, off in ((p, 0), (v, 1)):
                x[off::3] = arr[:d] if arr.size >= d else \
                    np.pad(arr, (0, d - arr.size))
            if extra is not None and extra.size == d:
                x[2::3] = extra
        elif kind == "ct":
            x[0], x[2] = p[0], p[1]
            x[1], x[3] = v[0], v[1]
            if extra is not None and extra.size:
                x[4] = extra[0]
            if n == 7:
                x[5] = p[2] if p.size > 2 else 0.0
                x[6] = v[2] if v.size > 2 else 0.0
        elif kind == "ctrv":
            x[0], x[1] = p[0], p[1]
            x[2] = math.hypot(v[0], v[1])
            x[3] = math.degrees(math.atan2(v[1], v[0])) \
                if x[2] > 0 else 0.0
            if extra is not None and extra.size:
                x[4] = extra[0]
            if n == 7:
                x[5] = p[2] if p.size > 2 else 0.0
                x[6] = v[2] if v.size > 2 else 0.0
        else:
            m = min(n, p.size)
            x[:m] = p[:m]
        return x

    def convert_state(x, from_kind, to_kind, n):
        if from_kind == to_kind and x.size == n:
            return x.copy()
        p, v, extra = pos_vel_of(from_kind, x)
        return embed_state(to_kind, n, p, v, extra)

    def convert_cov(P, from_kind, to_kind, n, x):
        # Jacobian of convert_state by central difference
        J = np.zeros((n, x.size))
        for j in range(x.size):
            h = 1e-6 * max(1.0, abs(x[j]))
            xp, xm = x.copy(), x.copy()
            xp[j] += h
            xm[j] -= h
            J[:, j] = (convert_state(xp, from_kind, to_kind, n)
                       - convert_state(xm, from_kind,
                                       to_kind, n)) / (2 * h)
        out = J @ P @ J.T
        # unobserved components keep unit-ish variance
        for i in range(n):
            if out[i, i] <= 0:
                out[i, i] = 100.0 if i % 2 == 1 else 1.0
        return (out + out.T) / 2

    def transition_matrix(name, v, count):
        if v is None:
            v = 0.9
        if not isinstance(v, (CellArray, StructArray)) and \
                text_of(v) is None:
            m = mat(name, v, "TransitionProbabilities")
        else:
            err(name, "TransitionProbabilities عددی است")
        if m.size == 1:
            p = float(m.ravel()[0])
            if not 0 < p < 1:
                err(name, "TransitionProbabilities میان 0 و 1 است")
            if count == 1:
                return np.ones((1, 1))
            off = (1 - p) / (count - 1)
            return np.full((count, count), off) + \
                np.diag([p - off] * count)
        if m.shape == (1, count) or m.shape == (count, 1):
            diag = m.ravel()
            if np.any(diag <= 0) or np.any(diag >= 1):
                err(name, "TransitionProbabilities میان 0 و 1 است")
            out = np.zeros((count, count))
            for i in range(count):
                off = (1 - diag[i]) / max(1, count - 1)
                out[i, :] = off
                out[i, i] = diag[i]
            return out
        if m.shape == (count, count):
            if np.any(m < 0) or not np.allclose(
                    m.sum(axis=1), 1, atol=1e-9):
                err(name, "سطرهای TransitionProbabilities "
                    "جمع 1 دارند")
            return m
        err(name, "TransitionProbabilities ابعاد نادرست دارد")

    def b_tracking_imm(it, a):
        pos, rest = [], list(a)
        while rest and text_of(rest[0]) is None and \
                len(pos) < 3:
            pos.append(rest.pop(0))
        opts = parse_nv("trackingIMM", rest, [
            "State", "StateCovariance", "TrackingFilters",
            "ModelConversionFcn", "TransitionProbabilities",
            "ModelProbabilities", "MeasurementNoise",
            "EnableSmoothing", "MaxNumSmoothingSteps",
            "MaxNumOOSMSteps"])
        if pos:
            subs = cell_filters("trackingIMM", pos[0])
        elif get_opt(opts, "TrackingFilters") is not None:
            subs = cell_filters(
                "trackingIMM",
                get_opt(opts, "TrackingFilters"))
        else:
            subs = []
            for trans, meas, st in (
                    ("constvel", "cvmeas", np.zeros(6)),
                    ("constacc", "cameas", np.zeros(9)),
                    ("constturn", "ctmeas", np.zeros(7))):
                subs.append(call(
                    it, "trackingIMM",
                    default_handle("trackingEKF"),
                    [default_handle(trans),
                     default_handle(meas),
                     st.reshape(-1, 1)]))
        conv = pos[1] if len(pos) >= 2 else get_opt(
            opts, "ModelConversionFcn",
            default_handle("switchimm"))
        tpv = pos[2] if len(pos) >= 3 else get_opt(
            opts, "TransitionProbabilities")
        Pi = transition_matrix("trackingIMM", tpv, len(subs))
        w = weights_of("trackingIMM",
                       get_opt(opts, "ModelProbabilities"),
                       len(subs))
        sv = get_opt(opts, "State")
        state = np.zeros((6, 1)) if sv is None else col(
            "trackingIMM", sv)
        n = state.shape[0]
        Pv = get_opt(opts, "StateCovariance")
        if Pv is None:
            P = np.diag([1, 100, 1, 100, 1, 100][:n]) \
                if n <= 6 else np.eye(n)
        else:
            P = cov("trackingIMM", Pv, n, "StateCovariance")
        d = {"FilterClass": "trackingIMM", "State": state,
             "StateCovariance": P,
             "TrackingFilters": CellArray(
                 [[f] for f in subs]),
             "ModelConversionFcn": conv,
             "TransitionProbabilities": Pi,
             "ModelProbabilities": w.reshape(-1, 1),
             "MeasurementNoise": mat(
                 "trackingIMM",
                 get_opt(opts, "MeasurementNoise", 1.0),
                 "MeasurementNoise"),
             "EnableSmoothing": boolv(
                 "trackingIMM",
                 get_opt(opts, "EnableSmoothing", 0.0),
                 "EnableSmoothing"),
             "MaxNumSmoothingSteps": np.array([[
                 scalar_inf("trackingIMM", get_opt(opts, "MaxNumSmoothingSteps", np.inf), "MaxNumSmoothingSteps")]]),
             "MaxNumOOSMSteps": np.array([[
                 scalar("trackingIMM",
                        get_opt(opts, "MaxNumOOSMSteps", 0.0),
                        "MaxNumOOSMSteps",
                        nonnegative=True)]])}
        v = struct_of(d)
        if sv is None:
            imm_refresh(v)
        return v

    def imm_layout(fd):
        n = np.asarray(fd["State"]).size
        return ("ct" if n in (5, 7) else "cv"), n

    def imm_refresh(v):
        fd = fields(v)
        subs = fd["TrackingFilters"].flat_column_major()
        w = np.asarray(fd["ModelProbabilities"],
                       dtype=float).ravel()
        kind, n = imm_layout(fd)
        states, covs = [], []
        for f in subs:
            x, P = sub_state(f)
            fk = kind_of_filter(f)
            states.append(convert_state(x, fk, kind, n))
            covs.append(convert_cov(P, fk, kind, n, x))
        x, P = combine(states, covs, w)
        fd["State"] = x.reshape(-1, 1)
        fd["StateCovariance"] = P
        return x, P

    def b_tracking_mscekf(it, a):
        pos, rest = [], list(a)
        while rest and text_of(rest[0]) is None and \
                len(pos) < 3:
            pos.append(rest.pop(0))
        if len(pos) not in (0, 3):
            err("trackingMSCEKF", "صورت مستند "
                "(transitionfcn,measurementfcn,state) یا "
                "نام-مقدار است")
        opts = parse_nv("trackingMSCEKF", rest, [
            "State", "StateCovariance", "StateTransitionFcn",
            "StateTransitionJacobianFcn", "MeasurementFcn",
            "MeasurementJacobianFcn", "ProcessNoise",
            "MeasurementNoise", "HasAdditiveProcessNoise",
            "HasAdditiveMeasurementNoise",
            "HasMeasurementWrapping", "ObserverInput",
            "EnableSmoothing", "MaxNumSmoothingSteps",
            "MaxNumOOSMSteps"])
        sv = pos[2] if pos else get_opt(opts, "State")
        state = np.zeros((6, 1)) if sv is None else col(
            "trackingMSCEKF", sv)
        if state.shape[0] not in (4, 6):
            err("trackingMSCEKF",
                "State چهار یا شش مؤلفه دارد")
        n = state.shape[0]
        P = cov("trackingMSCEKF",
                get_opt(opts, "StateCovariance", np.eye(n)),
                n, "StateCovariance")
        d = {"FilterClass": "trackingMSCEKF", "State": state,
             "StateCovariance": P,
             "StateTransitionFcn": pos[0] if pos else get_opt(
                 opts, "StateTransitionFcn",
                 default_handle("constvelmsc")),
             "StateTransitionJacobianFcn": get_opt(
                 opts, "StateTransitionJacobianFcn",
                 default_handle("constvelmscjac")),
             "ProcessNoise": mat(
                 "trackingMSCEKF",
                 get_opt(opts, "ProcessNoise",
                         np.eye(3 if n == 6 else 2)),
                 "ProcessNoise"),
             "HasAdditiveProcessNoise": boolv(
                 "trackingMSCEKF",
                 get_opt(opts, "HasAdditiveProcessNoise", 0.0),
                 "HasAdditiveProcessNoise"),
             "ObserverInput": col(
                 "trackingMSCEKF",
                 get_opt(opts, "ObserverInput",
                         np.zeros((3, 1))), "ObserverInput"),
             "MeasurementFcn": pos[1] if pos else get_opt(
                 opts, "MeasurementFcn",
                 default_handle("cvmeasmsc")),
             "HasMeasurementWrapping": boolv(
                 "trackingMSCEKF",
                 get_opt(opts, "HasMeasurementWrapping", 1.0),
                 "HasMeasurementWrapping"),
             "MeasurementNoise": mat(
                 "trackingMSCEKF",
                 get_opt(opts, "MeasurementNoise", np.eye(2)),
                 "MeasurementNoise"),
             "HasAdditiveMeasurementNoise": boolv(
                 "trackingMSCEKF",
                 get_opt(opts,
                         "HasAdditiveMeasurementNoise", 1.0),
                 "HasAdditiveMeasurementNoise"),
             "EnableSmoothing": boolv(
                 "trackingMSCEKF",
                 get_opt(opts, "EnableSmoothing", 0.0),
                 "EnableSmoothing"),
             "MaxNumSmoothingSteps": np.array([[
                 scalar_inf("trackingMSCEKF", get_opt(opts, "MaxNumSmoothingSteps", np.inf), "MaxNumSmoothingSteps")]]),
             "MaxNumOOSMSteps": np.array([[
                 scalar("trackingMSCEKF",
                        get_opt(opts, "MaxNumOOSMSteps", 0.0),
                        "MaxNumOOSMSteps",
                        nonnegative=True)]])}
        return struct_of(d)

    # ---------- MSC dynamics ----------
    def msc_to_cart(x):
        if x.size == 4:
            az, azr, u, q = x
            r = 1.0 / u
            p = r * np.array([math.cos(az), math.sin(az)])
            er = np.array([math.cos(az), math.sin(az)])
            eaz = np.array([-math.sin(az), math.cos(az)])
            v = q * r * er + r * azr * eaz
            return p, v
        az, om, el, elr, u, q = x
        r = 1.0 / u
        er = np.array([math.cos(el) * math.cos(az),
                       math.cos(el) * math.sin(az),
                       math.sin(el)])
        eaz = np.array([-math.sin(az), math.cos(az), 0.0])
        eel = np.array([-math.sin(el) * math.cos(az),
                        -math.sin(el) * math.sin(az),
                        math.cos(el)])
        p = r * er
        v = q * r * er + r * om * eaz + r * elr * eel
        return p, v

    def cart_to_msc(p, v, n):
        if n == 4:
            r = np.linalg.norm(p)
            if r == 0:
                err("trackingMSCEKF", "برد صفر است")
            az = math.atan2(p[1], p[0])
            er = p / r
            eaz = np.array([-math.sin(az), math.cos(az)])
            return np.array([az, (v @ eaz) / r, 1.0 / r,
                             (v @ er) / r])
        r = np.linalg.norm(p)
        if r == 0:
            err("trackingMSCEKF", "برد صفر است")
        az = math.atan2(p[1], p[0])
        el = math.asin(max(-1.0, min(1.0, p[2] / r)))
        er = p / r
        eaz = np.array([-math.sin(az), math.cos(az), 0.0])
        eel = np.array([-math.sin(el) * math.cos(az),
                        -math.sin(el) * math.sin(az),
                        math.cos(el)])
        return np.array([az, (v @ eaz) / r, el,
                         (v @ eel) / r, 1.0 / r, (v @ er) / r])

    def msc_trans(x, dt, obs_acc):
        p, v = msc_to_cart(x)
        a = -np.asarray(obs_acc, dtype=float).ravel()
        if x.size == 4:
            a = a[:2]
        p2 = p + dt * v + 0.5 * dt * dt * a
        v2 = v + dt * a
        return cart_to_msc(p2, v2, x.size)

    def msc_meas(x):
        if x.size == 4:
            return np.array([math.degrees(x[0])])
        return np.array([math.degrees(x[0]),
                         math.degrees(x[2])])

    # ---------- generic measurement prediction ----------
    def meas_noise(fd, m):
        R = np.asarray(fd["MeasurementNoise"], dtype=float)
        if R.size == 1:
            return float(R.ravel()[0]) * np.eye(m)
        if R.shape != (m, m):
            if R.shape[0] == R.shape[1] and R.shape[0] < m:
                out = np.eye(m)
                out[:R.shape[0], :R.shape[0]] = R
                return out
            err("correct", "MeasurementNoise با بُعد "
                "اندازه‌گیری ناسازگار است")
        return R

    def wrap_res(res, bounds):
        out = res.copy()
        for i, (lo, hi) in enumerate(bounds):
            if np.isfinite(lo) and np.isfinite(hi):
                out[i] = lo + np.mod(out[i] - lo, hi - lo)
        return out

    def meas_of_state(it, name, fd, x, measparams):
        cls = fd["FilterClass"]
        if cls == "trackingMSCEKF":
            return msc_meas(x)
        if cls in ("trackingKF", "trackingABF"):
            if cls == "trackingKF":
                Hm = np.asarray(fd["MeasurementModel"],
                                dtype=float)
            else:
                d, kind, _ = model_of(
                    name, {"MotionModel": fd["MotionModel"]})
                _A, Hm, _G = lin_matrices(d, kind, 1.0)
            return Hm @ x
        meas = fd["MeasurementFcn"]
        return mat(name, call(it, name, meas,
                              [x.reshape(-1, 1)]
                              + list(measparams)),
                   "measurement").ravel()

    def predicted_meas(it, name, v, measparams):
        """(zpred, S_without_R, gain_info) for any filter."""
        fd = fields(v)
        cls = fd["FilterClass"]
        x, P = sub_state(v)
        if cls in ("trackingGSF", "trackingIMM"):
            subs = fd["TrackingFilters"].flat_column_major()
            w = np.asarray(fd["ModelProbabilities"],
                           dtype=float).ravel()
            zs, Ss = [], []
            for f in subs:
                zp, S0, _g = predicted_meas(
                    it, name, f, measparams)
                zs.append(zp)
                Ss.append(S0)
            zp = sum(wi * zi for wi, zi in zip(w, zs))
            S = sum(wi * (Si + np.outer(zi - zp, zi - zp))
                    for wi, zi, Si in zip(w, zs, Ss))
            return zp, (S + S.T) / 2, ("mix", None)
        if cls == "trackingPF":
            parts = np.asarray(fd["Particles"], dtype=float)
            w = np.asarray(fd["Weights"], dtype=float).ravel()
            Z = []
            for j in range(parts.shape[1]):
                Z.append(meas_of_state(it, name, fd,
                                       parts[:, j],
                                       measparams))
            Z = np.array(Z).T
            zp = Z @ w
            dz = Z - zp[:, None]
            S = (dz * w) @ dz.T
            dx = parts - x[:, None]
            Pxz = (dx * w) @ dz.T
            return zp, (S + S.T) / 2, ("Pxz", Pxz)
        zp = meas_of_state(it, name, fd, x, measparams)
        if cls in ("trackingKF", "trackingABF"):
            if cls == "trackingKF":
                Hm = np.asarray(fd["MeasurementModel"],
                                dtype=float)
            else:
                d, kind, _ = model_of(
                    name, {"MotionModel": fd["MotionModel"]})
                _A, Hm, _G = lin_matrices(d, kind, 1.0)
            return zp, Hm @ P @ Hm.T, ("H", Hm)
        if cls in ("trackingUKF", "trackingCKF"):
            if cls == "trackingUKF":
                alpha = float(np.asarray(fd["Alpha"]).ravel()[0])
                beta = float(np.asarray(fd["Beta"]).ravel()[0])
                kappa = float(np.asarray(fd["Kappa"]).ravel()[0])
            else:
                alpha, beta, kappa = 1.0, 0.0, 0.0
            n = x.size
            lam = alpha * alpha * (n + kappa) - n
            c = n + lam
            if c <= 0:
                err(name, "پارامترهای سیگما نامعتبرند")
            try:
                L = np.linalg.cholesky(c * P)
            except np.linalg.LinAlgError:
                err(name, "StateCovariance معین مثبت نیست")
            sig = [x]
            for j in range(n):
                sig.append(x + L[:, j])
            for j in range(n):
                sig.append(x - L[:, j])
            wm = np.full(2 * n + 1, 1.0 / (2 * c))
            wc = wm.copy()
            wm[0] = lam / c
            wc[0] = lam / c + (1 - alpha * alpha + beta)
            Z = np.array([meas_of_state(it, name, fd, s,
                                        measparams)
                          for s in sig]).T
            zp = Z @ wm
            dz = Z - zp[:, None]
            dx = np.array(sig).T - x[:, None]
            S = (dz * wc) @ dz.T
            Pxz = (dx * wc) @ dz.T
            return zp, (S + S.T) / 2, ("Pxz", Pxz)
        # EKF / MSCEKF: Jacobian
        Hm = None
        if cls == "trackingEKF":
            jac = fd.get("MeasurementJacobianFcn")
            pair = {"cvmeas": "cvmeasjac",
                    "cameas": "cameasjac",
                    "ctmeas": "ctmeasjac",
                    "singermeas": "singermeasjac",
                    "ctrvmeas": "ctrvmeasjac"}
            if jac is not None and handle_name(jac) == \
                    pair.get(handle_name(fd["MeasurementFcn"])):
                Hm = mat(name, call(
                    it, name, jac,
                    [x.reshape(-1, 1)] + list(measparams)),
                    "jacobian")
        if Hm is None:
            Hm = np.zeros((zp.size, x.size))
            for j in range(x.size):
                h = 1e-6 * max(1.0, abs(x[j]))
                xp, xm = x.copy(), x.copy()
                xp[j] += h
                xm[j] -= h
                Hm[:, j] = (meas_of_state(it, name, fd, xp,
                                          measparams)
                            - meas_of_state(it, name, fd, xm,
                                            measparams)) / (2 * h)
        if Hm.shape != (zp.size, x.size):
            err(name, "ژاکوبین اندازه‌گیری ابعاد نادرست دارد")
        return zp, Hm @ P @ Hm.T, ("H", Hm)

    def residual_core(it, name, v, z, measparams):
        fd = fields(v)
        x, P = sub_state(v)
        zp, S0, gain = predicted_meas(it, name, v, measparams)
        if z.size < zp.size:
            # 2-D detection against 3-row cvmeas: pad with
            # predicted trailing components (zero innovation)
            z = np.concatenate([z, zp[z.size:]])
        if z.size != zp.size:
            err(name, "بُعد اندازه‌گیری ناسازگار است")
        if fd["FilterClass"] in ("trackingGSF",
                                 "trackingIMM"):
            R = meas_noise(fd, zp.size) \
                if np.asarray(fd["MeasurementNoise"]).size \
                in (1, zp.size * zp.size) else \
                np.eye(zp.size)
        else:
            R = meas_noise(fd, zp.size)
        S = (S0 + S0.T) / 2 + R
        res = z - zp
        if fd.get("HasMeasurementWrapping"):
            bounds = None
            if fd["FilterClass"] == "trackingMSCEKF":
                bounds = np.array([[-180., 180.],
                                   [-90., 90.]])[:zp.size]
            else:
                try:
                    outs = call(it, name, fd["MeasurementFcn"],
                                [x.reshape(-1, 1)]
                                + list(measparams), nout=2)
                    b = mat(name, outs[1], "bounds")
                    if b.shape == (zp.size, 2):
                        bounds = b
                except Exception:
                    bounds = None
            if bounds is not None:
                res = wrap_res(res, bounds)
        return x, P, zp, res, S, gain

    def measparams_of(name, a, fd, idx=2):
        if len(a) <= idx:
            return []
        if fd["FilterClass"] in ("trackingKF",
                                 "trackingABF"):
            err(name, f"{fd['FilterClass']} پارامتر "
                "اندازه‌گیری نمی‌گیرد")
        if len(a) != idx + 1:
            err(name, "شمار ورودی نادرست است")
        v = a[idx]
        if isinstance(v, CellArray):
            return list(v.flat_column_major())
        return [v]

    # ---------- history (smoothing / OOSM) ----------
    def hist_of(v):
        return fields(v).get("History465") or []

    def hist_push(v, entry):
        set_field(v, "History465", hist_of(v) + [entry])

    def hist_correct(v, x_corr, P_corr):
        hist = hist_of(v)
        if hist and hist[-1].get("x_corr") is None:
            entry = dict(hist[-1])
            entry["x_corr"] = x_corr
            entry["P_corr"] = P_corr
            set_field(v, "History465", hist[:-1] + [entry])
        else:
            x, P = sub_state(v)
            hist_push(v, {"dt": 0.0, "x_prev": x_corr,
                          "P_prev": P_corr, "x_pred": x_corr,
                          "P_pred": P_corr,
                          "F": np.eye(x_corr.size),
                          "x_corr": x_corr, "P_corr": P_corr})

    # ---------- predict core ----------
    def noise_dim(fd, n):
        nm = handle_name(fd.get("StateTransitionFcn"))
        if nm == "constvel":
            return n // 2
        if nm in ("constacc", "singer"):
            return n // 3
        if nm == "constturn":
            return 3 if n == 5 else 4
        if nm == "ctrv":
            return 2 if n == 5 else 3
        return n

    def process_cov(it, name, fd, x, dt):
        """Qd (n x n) and noise Jacobian G or None."""
        n = x.size
        Q = np.asarray(fd["ProcessNoise"], dtype=float)
        if Q.size == 1:
            return float(Q.ravel()[0]) * np.eye(n), None
        if Q.shape == (n, n):
            return Q, None
        # noise-space covariance: G from transition jacobian
        G = None
        jac = fd.get("StateTransitionJacobianFcn")
        pair = {"constvel": "constveljac",
                "constacc": "constaccjac",
                "constturn": "constturnjac",
                "singer": "singerjac", "ctrv": "ctrvjac"}
        if jac is not None and handle_name(jac) == pair.get(
                handle_name(fd.get("StateTransitionFcn"))):
            try:
                outs = call(it, name, jac,
                            [x.reshape(-1, 1), dt], nout=2)
                G = mat(name, outs[1], "jacobian")
            except Exception:
                G = None
        if G is None or G.shape[1] != Q.shape[0]:
            err(name, "ProcessNoise با مدل انتقال ناسازگار است")
        return G @ Q @ G.T, G

    def trans_call(it, name, fd, x, dt, w=None):
        trans = fd["StateTransitionFcn"]
        if w is None:
            return mat(name, call(it, name, trans,
                                  [x.reshape(-1, 1), dt]),
                       "state").ravel()
        return mat(name, call(it, name, trans,
                              [x.reshape(-1, 1),
                               w.reshape(-1, 1), dt]),
                   "state").ravel()

    def trans_jac(it, name, fd, x, dt):
        jac = fd.get("StateTransitionJacobianFcn")
        pair = {"constvel": "constveljac",
                "constacc": "constaccjac",
                "constturn": "constturnjac",
                "singer": "singerjac", "ctrv": "ctrvjac"}
        if jac is not None and handle_name(jac) == pair.get(
                handle_name(fd.get("StateTransitionFcn"))):
            outs = call(it, name, jac,
                        [x.reshape(-1, 1), dt], nout=2)
            if isinstance(outs, (list, tuple)):
                return mat(name, outs[0], "jacobian")
            return mat(name, outs, "jacobian")
        F = np.zeros((x.size, x.size))
        for j in range(x.size):
            h = 1e-6 * max(1.0, abs(x[j]))
            xp, xm = x.copy(), x.copy()
            xp[j] += h
            xm[j] -= h
            F[:, j] = (trans_call(it, name, fd, xp, dt)
                       - trans_call(it, name, fd, xm, dt)) \
                / (2 * h)
        return F

    def predict_core(it, name, v, dt, extra=()):
        fd = fields(v)
        cls = fd["FilterClass"]
        x, P = sub_state(v)
        if cls in TRACKERS:
            tracks = fd["Tracks"].flat_column_major() \
                if isinstance(fd.get("Tracks"), CellArray) \
                else []
            for t in tracks:
                predict_core(it, name,
                             fields(t)["Filter465"], dt)
                sync_track(t)
            fd["Time"] = np.array(
                [[float(np.asarray(fd["Time"]).ravel()[0])
                  + dt]])
            return x, P
        if cls in INERTIAL:
            err(name, "predict اینرسی ورودی حسگر می‌خواهد")
        if cls == "trackingGSF":
            for f in fd["TrackingFilters"].flat_column_major():
                predict_core(it, name, f, dt)
            return refresh_mixture(v)
        if cls == "trackingIMM":
            return imm_predict(it, name, v, dt)
        if cls == "trackingPF":
            return pf_predict(it, name, v, dt)
        # single Gaussian filters
        if cls in ("trackingKF", "trackingABF"):
            if cls == "trackingKF" and \
                    fd.get("MotionModel") == "Custom":
                A = np.asarray(fd["StateTransitionModel"],
                               dtype=float)
                if dt != 1.0:
                    if dt == int(dt) and dt > 0:
                        A = np.linalg.matrix_power(A, int(dt))
                    else:
                        err(name, "predict مدل Custom با dt "
                            "غیرصحیح پشتیبانی نمی‌شود")
                Q = np.asarray(fd["ProcessNoise"], dtype=float)
                Qd = Q if Q.shape == P.shape else \
                    float(Q.ravel()[0]) * np.eye(x.size) \
                    if Q.size == 1 else err(
                        name, "ProcessNoise ناسازگار است")
                F = A
            else:
                d, kind, _ = model_of(
                    name, {"MotionModel": fd["MotionModel"]})
                A, _Hm, G = lin_matrices(d, kind, dt)
                Q = cov(name, fd["ProcessNoise"], d,
                        "ProcessNoise")
                Qd = G @ Q @ G.T
                F = A
            x_new = A @ x
            B = fd.get("ControlModel")
            if extra:
                if B is None or np.asarray(B).size == 0:
                    err(name, "ControlModel تعریف نشده است")
                u = mat(name, extra[0], "u").ravel()
                x_new = x_new + np.asarray(B, dtype=float) @ u
            P_new = A @ P @ A.T + Qd
        elif cls == "trackingMSCEKF":
            obs = np.asarray(fd["ObserverInput"],
                             dtype=float).ravel()
            x_new = msc_trans(x, dt, obs)
            F = np.zeros((x.size, x.size))
            for j in range(x.size):
                h = 1e-7 * max(1.0, abs(x[j]))
                xp, xm = x.copy(), x.copy()
                xp[j] += h
                xm[j] -= h
                F[:, j] = (msc_trans(xp, dt, obs)
                           - msc_trans(xm, dt, obs)) / (2 * h)
            Qd, _G = process_cov(it, name, fd, x, dt) \
                if np.asarray(fd["ProcessNoise"]).shape == \
                (x.size, x.size) else (None, None)
            if Qd is None:
                # noise-space Q mapped by numeric G wrt accel
                Q = np.asarray(fd["ProcessNoise"], dtype=float)
                m = Q.shape[0]
                G = np.zeros((x.size, m))
                for j in range(m):
                    h = 1e-6
                    op, om_ = obs.copy(), obs.copy()
                    op[j] += h
                    om_[j] -= h
                    G[:, j] = (msc_trans(x, dt, op)
                               - msc_trans(x, dt, om_)) / (2 * h)
                Qd = G @ Q @ G.T
            P_new = F @ P @ F.T + Qd
        elif cls == "trackingEKF":
            additive = fd.get("HasAdditiveProcessNoise", True)
            if additive:
                x_new = trans_call(it, name, fd, x, dt)
            else:
                m = noise_dim(fd, x.size)
                x_new = trans_call(it, name, fd, x, dt,
                                   np.zeros(m))
            F = trans_jac(it, name, fd, x, dt)
            Qd, _G = process_cov(it, name, fd, x, dt)
            P_new = F @ P @ F.T + Qd
        else:  # UKF / CKF sigma predict
            if cls == "trackingUKF":
                alpha = float(np.asarray(fd["Alpha"]).ravel()[0])
                beta = float(np.asarray(fd["Beta"]).ravel()[0])
                kappa = float(np.asarray(fd["Kappa"]).ravel()[0])
            else:
                alpha, beta, kappa = 1.0, 0.0, 0.0
            additive = fd.get("HasAdditiveProcessNoise", False)
            n = x.size
            Q = np.asarray(fd["ProcessNoise"], dtype=float)
            if additive:
                na, xa, Pa = n, x, P
            else:
                m = Q.shape[0] if Q.size > 1 else \
                    noise_dim(fd, n)
                Qm = Q if Q.shape == (m, m) else \
                    float(Q.ravel()[0]) * np.eye(m) \
                    if Q.size == 1 else err(
                        name, "ProcessNoise ناسازگار است")
                na = n + m
                xa = np.concatenate([x, np.zeros(m)])
                Pa = np.zeros((na, na))
                Pa[:n, :n] = P
                Pa[n:, n:] = Qm
            lam = alpha * alpha * (na + kappa) - na
            c = na + lam
            if c <= 0:
                err(name, "پارامترهای سیگما نامعتبرند")
            try:
                L = np.linalg.cholesky(
                    c * (Pa + Pa.T) / 2
                    + 1e-14 * np.eye(na))
            except np.linalg.LinAlgError:
                err(name, "StateCovariance معین مثبت نیست")
            sig = [xa]
            for j in range(na):
                sig.append(xa + L[:, j])
            for j in range(na):
                sig.append(xa - L[:, j])
            wm = np.full(2 * na + 1, 1.0 / (2 * c))
            wc = wm.copy()
            wm[0] = lam / c
            wc[0] = lam / c + (1 - alpha * alpha + beta)
            Y = []
            for s in sig:
                if additive:
                    Y.append(trans_call(it, name, fd, s, dt))
                else:
                    Y.append(trans_call(it, name, fd, s[:n],
                                        dt, s[n:]))
            Y = np.array(Y).T
            x_new = Y @ wm
            dy = Y - x_new[:, None]
            P_new = (dy * wc) @ dy.T
            if additive:
                Qd, _G = process_cov(it, name, fd, x, dt)
                P_new = P_new + Qd
            F = trans_jac(it, name, fd, x, dt) \
                if fd.get("EnableSmoothing") else np.eye(n)
        P_new = (P_new + P_new.T) / 2
        hist_push(v, {"dt": dt, "x_prev": x, "P_prev": P,
                      "x_pred": x_new, "P_pred": P_new,
                      "F": F, "x_corr": None, "P_corr": None})
        fd["State"] = x_new.reshape(-1, 1)
        fd["StateCovariance"] = P_new
        if cls == "trackingABF":
            set_field(v, "LastDt465", np.array([[dt]]))
        return x_new, P_new

    def pf_predict(it, name, v, dt):
        fd = fields(v)
        parts = np.asarray(fd["Particles"], dtype=float)
        n, num = parts.shape
        trans = fd["StateTransitionFcn"]
        additive = fd.get("HasAdditiveProcessNoise", True)
        Q = np.asarray(fd["ProcessNoise"], dtype=float)
        rng = np.random.RandomState(
            465 + int(np.asarray(
                fd.get("Step465", [[0]])).ravel()[0]))
        set_field(v, "Step465", np.array(
            [[float(np.asarray(
                fd.get("Step465", [[0]])).ravel()[0]) + 1]]))
        if additive:
            try:
                out = mat(name, call(it, name, trans,
                                     [parts, dt]), "state")
                if out.shape != parts.shape:
                    raise EvalError("shape")
            except Exception:
                out = np.array([
                    trans_call(it, name, fd, parts[:, j], dt)
                    for j in range(num)]).T
            if Q.size == 1:
                Qd = float(Q.ravel()[0]) * np.eye(n)
            elif Q.shape == (n, n):
                Qd = Q
            else:
                _Qd, G = process_cov(it, name, fd,
                                     parts[:, 0], dt)
                Qd = _Qd
            L = np.linalg.cholesky(
                Qd + 1e-14 * np.eye(n))
            out = out + L @ rng.randn(n, num)
        else:
            m = Q.shape[0] if Q.size > 1 else noise_dim(fd, n)
            Qm = Q if Q.shape == (m, m) else \
                float(Q.ravel()[0]) * np.eye(m)
            L = np.linalg.cholesky(Qm + 1e-14 * np.eye(m))
            W = L @ rng.randn(m, num)
            out = np.array([
                trans_call(it, name, fd, parts[:, j], dt,
                           W[:, j]) for j in range(num)]).T
        fd["Particles"] = out
        return pf_refresh(v)

    def imm_predict(it, name, v, dt):
        fd = fields(v)
        subs = fd["TrackingFilters"].flat_column_major()
        mu = np.asarray(fd["ModelProbabilities"],
                        dtype=float).ravel()
        Pi = np.asarray(fd["TransitionProbabilities"],
                        dtype=float)
        # Pi may be per-second; scale off-diagonal by dt
        if dt != 1.0:
            Pi = np.eye(len(subs)) + dt * (Pi - np.eye(len(subs)))
            Pi = np.clip(Pi, 0, None)
            Pi = Pi / Pi.sum(axis=1, keepdims=True)
        mu_pred = Pi.T @ mu
        x_prev, P_prev = sub_state(v)
        for j, f in enumerate(subs):
            fk = kind_of_filter(f)
            nj = sub_state(f)[0].size
            states, covs, wmix = [], [], []
            for i, fi in enumerate(subs):
                xi, Pi_cov = sub_state(fi)
                ki = kind_of_filter(fi)
                states.append(convert_state(xi, ki, fk, nj))
                covs.append(convert_cov(Pi_cov, ki, fk, nj, xi))
                wmix.append(Pi[i, j] * mu[i] / mu_pred[j]
                            if mu_pred[j] > 0 else 0.0)
            xm, Pm = combine(states, covs, np.array(wmix))
            ffd = fields(f)
            ffd["State"] = xm.reshape(-1, 1)
            ffd["StateCovariance"] = Pm
            predict_core(it, name, f, dt)
        fd["ModelProbabilities"] = mu_pred.reshape(-1, 1)
        x_new, P_new = imm_refresh(v)
        hist_push(v, {"dt": dt, "x_prev": x_prev,
                      "P_prev": P_prev, "x_pred": x_new,
                      "P_pred": P_new,
                      "F": np.eye(x_new.size),
                      "x_corr": None, "P_corr": None,
                      "mu": mu_pred.copy()})
        return x_new, P_new

    # ---------- correct core ----------
    def correct_core(it, name, v, z, measparams):
        fd = fields(v)
        cls = fd["FilterClass"]
        if cls in OLD:
            zp0, _S0, _g0 = predicted_meas(
                it, name, v, measparams)
            saved_R = None
            if z.size < zp0.size:
                z = np.concatenate([z, zp0[z.size:]])
                R0 = np.asarray(fd["MeasurementNoise"],
                                dtype=float)
                if R0.shape[0] == R0.shape[1] and                         R0.shape[0] < z.size:
                    saved_R = fd["MeasurementNoise"]
                    Rbig = np.eye(z.size)
                    Rbig[:R0.shape[0], :R0.shape[0]] = R0
                    fd["MeasurementNoise"] = Rbig
            try:
                outs = ORIG["correct"](
                    it, [v, z.reshape(-1, 1)] + list(measparams)
                    if measparams else [v, z.reshape(-1, 1)])
            finally:
                if saved_R is not None:
                    fd["MeasurementNoise"] = saved_R
            if isinstance(outs, (list, tuple)):
                x_new = np.asarray(outs[0], dtype=float).ravel()
                P_new = np.asarray(outs[1], dtype=float)
            else:
                x_new = np.asarray(outs, dtype=float).ravel()
                _x, P_new = sub_state(v)
            fd["State"] = x_new.reshape(-1, 1)
            fd["StateCovariance"] = P_new
            hist_correct(v, x_new, P_new)
            return x_new, P_new
        if cls == "trackingABF":
            x, P = sub_state(v)
            d, kind, _ = model_of(
                name, {"MotionModel": fd["MotionModel"]})
            _A, Hm, _G = lin_matrices(d, kind, 1.0)
            if z.size != d:
                err(name, "بُعد اندازه‌گیری ناسازگار است")
            res = z - Hm @ x
            coeff = np.asarray(fd["Coefficients"],
                               dtype=float).ravel()
            dt = float(np.asarray(
                fd.get("LastDt465", [[1.0]])).ravel()[0])
            step = 2 if kind == "cv" else 3
            x_new = x.copy()
            for i in range(d):
                x_new[step * i] += coeff[0] * res[i]
                x_new[step * i + 1] += coeff[1] / dt * res[i]
                if kind == "ca":
                    x_new[step * i + 2] += \
                        2 * coeff[2] / dt ** 2 * res[i]
            R = meas_noise(fd, d)
            S = Hm @ P @ Hm.T + R
            K = P @ Hm.T @ np.linalg.inv(S)
            I = np.eye(x.size)
            P_new = (I - K @ Hm) @ P @ (I - K @ Hm).T \
                + K @ R @ K.T
            P_new = (P_new + P_new.T) / 2
            fd["State"] = x_new.reshape(-1, 1)
            fd["StateCovariance"] = P_new
            hist_correct(v, x_new, P_new)
            return x_new, P_new
        if cls in ("trackingGSF", "trackingIMM"):
            subs = fd["TrackingFilters"].flat_column_major()
            mu = np.asarray(fd["ModelProbabilities"],
                            dtype=float).ravel()
            likes = []
            for f in subs:
                _x, _P, _zp, res, S, _g = residual_core(
                    it, name, f, z, measparams)
                sign, logdet = np.linalg.slogdet(S)
                if sign <= 0:
                    err(name, "کوواریانس باقیمانده معین مثبت نیست")
                d2 = float(res @ np.linalg.solve(S, res))
                likes.append(math.exp(
                    -0.5 * (d2 + logdet
                            + z.size * math.log(2 * math.pi))))
                correct_core(it, name, f, z, measparams)
            w = mu * np.array(likes)
            if w.sum() <= 0:
                err(name, "درست‌نمایی همهٔ مدل‌ها صفر است")
            fd["ModelProbabilities"] = (w / w.sum()).reshape(
                -1, 1)
            if cls == "trackingGSF":
                x_new, P_new = refresh_mixture(v)
            else:
                x_new, P_new = imm_refresh(v)
            hist_correct(v, x_new, P_new)
            return x_new, P_new
        if cls == "trackingPF":
            parts = np.asarray(fd["Particles"], dtype=float)
            w = np.asarray(fd["Weights"], dtype=float).ravel()
            R = meas_noise(fd, z.size)
            Rinv = np.linalg.inv(R)
            sign, logdet = np.linalg.slogdet(R)
            logw = np.log(np.maximum(w, 1e-300))
            for j in range(parts.shape[1]):
                zp = meas_of_state(it, name, fd, parts[:, j],
                                   measparams)
                if zp.size != z.size:
                    err(name, "بُعد اندازه‌گیری ناسازگار است")
                res = z - zp
                if fd.get("HasMeasurementWrapping"):
                    try:
                        outs = call(
                            it, name, fd["MeasurementFcn"],
                            [parts[:, j].reshape(-1, 1)]
                            + list(measparams), nout=2)
                        b = mat(name, outs[1], "bounds")
                        if b.shape == (z.size, 2):
                            res = wrap_res(res, b)
                    except Exception:
                        pass
                logw[j] += -0.5 * (res @ Rinv @ res + logdet
                                   + z.size
                                   * math.log(2 * math.pi))
            logw -= logw.max()
            w = np.exp(logw)
            w = w / w.sum()
            # systematic resampling when ESS < N/2 (pinned)
            ess = 1.0 / np.sum(w ** 2)
            if ess < parts.shape[1] / 2:
                num = parts.shape[1]
                positions = (np.arange(num)
                             + 0.5) / num
                cumulative = np.cumsum(w)
                idx = np.searchsorted(cumulative, positions)
                idx = np.clip(idx, 0, num - 1)
                fd["Particles"] = parts[:, idx]
                fd["Weights"] = np.full((1, num), 1.0 / num)
            else:
                fd["Weights"] = w.reshape(1, -1)
            return pf_refresh(v)
        # MSCEKF generic Gaussian update
        x, P, zp, res, S, gain = residual_core(
            it, name, v, z, measparams)
        kind, G = gain
        Sinv = np.linalg.inv(S)
        K = P @ G.T @ Sinv if kind == "H" else G @ Sinv
        x_new = x + K @ res
        if kind == "H":
            I = np.eye(x.size)
            P_new = (I - K @ G) @ P @ (I - K @ G).T \
                + K @ meas_noise(fd, z.size) @ K.T
        else:
            P_new = P - K @ S @ K.T
        P_new = (P_new + P_new.T) / 2
        fd["State"] = x_new.reshape(-1, 1)
        fd["StateCovariance"] = P_new
        hist_correct(v, x_new, P_new)
        return x_new, P_new

    def b_correctjpda(it, a):
        need("correctjpda", a, 3, 4)
        v = a[0]
        if cls_of(v) not in OLD + NEWF:
            err("correctjpda", "فیلتر ردیابی می‌خواهد")
        fd = fields(v)
        Z = mat("correctjpda", a[1], "zmeas")
        coeffs = mat("correctjpda", a[2],
                     "jpdacoeffs").ravel()
        if coeffs.size != Z.shape[1] + 1:
            err("correctjpda", "jpdacoeffs باید N+1 مؤلفه باشد")
        if np.any(coeffs < 0) or not np.isclose(
                coeffs.sum(), 1.0, atol=1e-9):
            err("correctjpda", "جمع jpdacoeffs برابر 1 است")
        measparams = []
        zcov = None
        if len(a) == 4:
            if fd["FilterClass"] in ("trackingKF",
                                     "trackingABF"):
                zcov = cov("correctjpda", a[3], Z.shape[0],
                           "zcov")
            else:
                measparams = [a[3]] if not isinstance(
                    a[3], CellArray) else list(
                        a[3].flat_column_major())
        x, P = sub_state(v)
        zp0, _S0, _g0 = predicted_meas(
            it, "correctjpda", v, measparams)
        if Z.shape[0] < zp0.size:
            Z = np.vstack([Z, np.tile(
                zp0[Z.shape[0]:].reshape(-1, 1),
                (1, Z.shape[1]))])
        beta = coeffs[:-1]
        beta0 = coeffs[-1]
        res_list, S, gain = [], None, None
        for j in range(Z.shape[1]):
            _x, _P, _zp, res, S, gain = residual_core(
                it, "correctjpda", v, Z[:, j], measparams)
            res_list.append(res)
        if zcov is not None:
            S = S - meas_noise(fd, Z.shape[0]) + zcov
        kind, G = gain
        if kind != "H":
            # Pxz form: K from cross-covariance
            K = G @ np.linalg.inv(S)
            P_corr = P - K @ S @ K.T
        else:
            K = P @ G.T @ np.linalg.inv(S)
            I = np.eye(x.size)
            R = zcov if zcov is not None else meas_noise(
                fd, Z.shape[0])
            P_corr = (I - K @ G) @ P @ (I - K @ G).T \
                + K @ R @ K.T
        res_comb = sum(b * r for b, r in zip(beta, res_list)) \
            if res_list else np.zeros(Z.shape[0])
        spread = sum(b * np.outer(r, r)
                     for b, r in zip(beta, res_list)) \
            - np.outer(res_comb, res_comb) \
            if res_list else np.zeros((Z.shape[0],) * 2)
        x_new = x + K @ res_comb
        P_new = beta0 * P + (1 - beta0) * P_corr \
            + K @ spread @ K.T
        P_new = (P_new + P_new.T) / 2
        if fd["FilterClass"] in ("trackingGSF",
                                 "trackingIMM",
                                 "trackingPF"):
            err("correctjpda", "برای این فیلتر پشتیبانی نمی‌شود")
        fd["State"] = x_new.reshape(-1, 1)
        fd["StateCovariance"] = P_new
        hist_correct(v, x_new, P_new)
        return multi_out(it, [x_new.reshape(-1, 1), P_new])

    # ---------- dispatch: predict / distance / class ----------
    def b_predict(it, a):
        if a and cls_of(a[0]) in OLD + NEWF:
            v = a[0]
            dt = 1.0
            extra = ()
            if len(a) >= 2:
                dt = scalar("predict", a[1], "dt",
                            positive=True)
            if len(a) >= 3:
                extra = tuple(a[2:])
                if len(extra) > 1:
                    err("predict", "شمار ورودی نادرست است")
            x, P = predict_core(it, "predict", v, dt, extra)
            return multi_out(it, [x.reshape(-1, 1), P])
        if a and cls_of(a[0]) in TRACKERS:
            v = a[0]
            dt = scalar("predict", a[1], "dt",
                        positive=True) if len(a) >= 2 else 1.0
            if len(a) > 2:
                err("predict", "شمار ورودی نادرست است")
            predict_core(it, "predict", v, dt)
            return v
        if a and cls_of(a[0]) in INERTIAL:
            return inertial_predict(it, a)
        return ORIG["predict"](it, a)

    def b_distance(it, a):
        if a and cls_of(a[0]) in OLD + NEWF:
            need("distance", a, 2, 3)
            v = a[0]
            fd = fields(v)
            measparams = measparams_of("distance", a, fd)
            Z = mat("distance", a[1], "zmeas")
            # columns are measurements; rows if that is the
            # only consistent reading
            zp0, _S0, _g = predicted_meas(
                it, "distance", v, measparams)
            if Z.shape[0] != zp0.size and \
                    Z.shape[1] == zp0.size:
                Z = Z.T
            out = []
            for j in range(Z.shape[1]):
                _x, _P, _zp, res, S, _g = residual_core(
                    it, "distance", v, Z[:, j], measparams)
                sign, logdet = np.linalg.slogdet(S)
                if sign <= 0:
                    err("distance",
                        "کوواریانس باقیمانده معین مثبت نیست")
                out.append(float(
                    res @ np.linalg.solve(S, res)) + logdet)
            return np.array([out], dtype=float)
        return ORIG["distance"](it, a)

    def b_class(it, a):
        if a and cls_of(a[0]) is not None:
            need("class", a, 1, 1)
            return cls_of(a[0])
        return ORIG["class"](it, a)

    def b_correct(it, a):
        if a and cls_of(a[0]) in OLD + NEWF:
            need("correct", a, 2, 3)
            v = a[0]
            fd = fields(v)
            z = mat("correct", a[1], "zmeas").ravel()
            measparams = measparams_of("correct", a, fd)
            x, P = correct_core(it, "correct", v, z,
                                measparams)
            return multi_out(it, [x.reshape(-1, 1), P])
        if a and cls_of(a[0]) in TRACKERS:
            return tracker_update(it, a)
        if a and cls_of(a[0]) in INERTIAL:
            return inertial_correct(it, a)
        return ORIG["correct"](it, a)

    def b_residual(it, a):
        if a and cls_of(a[0]) in NEWF:
            need("residual", a, 2, 3)
            v = a[0]
            fd = fields(v)
            measparams = measparams_of("residual", a, fd)
            Z = mat("residual", a[1], "zmeas")
            if Z.shape[1] == 1 or Z.shape[0] == 1:
                _x, _P, _zp, res, S, _g = residual_core(
                    it, "residual", v, Z.ravel(), measparams)
                return multi_out(it, [res.reshape(-1, 1), S])
            cols, S = [], None
            for j in range(Z.shape[1]):
                _x, _P, _zp, res, S, _g = residual_core(
                    it, "residual", v, Z[:, j], measparams)
                cols.append(res)
            return multi_out(it, [np.array(cols).T, S])
        return ORIG["residual"](it, a)

    def b_likelihood(it, a):
        if a and cls_of(a[0]) in NEWF:
            need("likelihood", a, 2, 3)
            v = a[0]
            fd = fields(v)
            measparams = measparams_of("likelihood", a, fd)
            Z = mat("likelihood", a[1], "zmeas")
            cols = [Z.ravel()] if (Z.shape[1] == 1
                                   or Z.shape[0] == 1) else \
                [Z[:, j] for j in range(Z.shape[1])]
            out = []
            for z in cols:
                _x, _P, _zp, res, S, _g = residual_core(
                    it, "likelihood", v, z, measparams)
                sign, logdet = np.linalg.slogdet(S)
                if sign <= 0:
                    err("likelihood",
                        "کوواریانس باقیمانده معین مثبت نیست")
                d2 = float(res @ np.linalg.solve(S, res))
                out.append(math.exp(
                    -0.5 * (d2 + logdet
                            + z.size * math.log(2 * math.pi))))
            return np.array([out], dtype=float)
        return ORIG["likelihood"](it, a)

    # ---------- smooth / retrodict ----------
    def curve_smooth(it, a):
        # Curve Fitting Toolbox smooth (step 1318 vertical): the
        # tracking RTS smooth below shares the name; numeric input
        # is the curve-fitting one.  Documented rules: moving span
        # odd (even span drops one), centre point, shrinking odd
        # windows at the ends so endpoints are unsmoothed; lowess
        # local linear / loess local quadratic with tricube weights
        # over the span nearest points (span < 1 is a fraction of
        # the data, forced odd upward); rlowess/rloess add bisquare
        # robust iterations; sgolay local polynomial (degree 2
        # default) over an odd span, window shifted at the ends.
        need("smooth", a, 1, 5)
        rest = list(a)
        x = None
        yv = mat("smooth", rest[0], "y")
        if yv.ndim != 1 and min(yv.shape) != 1:
            err("smooth", "y بردار است")
        row = yv.shape[0] == 1 and yv.size > 1
        yv = yv.ravel().astype(float)
        rest = rest[1:]
        if rest and text_of(rest[0]) is None:
            probe = mat("smooth", rest[0], "ورودی")
            if probe.size == yv.size and probe.size > 1:
                x = yv
                yv = probe.ravel().astype(float)
                row = probe.shape[0] == 1
                rest = rest[1:]
        if x is None:
            x = np.arange(1.0, yv.size + 1.0)
        span = None
        method = "moving"
        degree = 2
        for arg in rest:
            t = text_of(arg)
            if t is not None:
                method = text("smooth", arg, "method",
                              ("moving", "lowess", "loess",
                               "rlowess", "rloess", "sgolay"))
            elif span is None:
                span = scalar("smooth", arg, "span", positive=True)
            else:
                degree = int(scalar("smooth", arg, "degree",
                                    nonnegative=True))
        n = yv.size
        if span is None:
            span = 0.1 if method in ("lowess", "loess", "rlowess",
                                     "rloess") else 5.0
        if span < 1:
            span = math.ceil(span * n)
        span = int(span)
        order = np.argsort(x, kind="stable")
        xs, ys = x[order], yv[order]
        out = np.empty(n)
        if method == "moving":
            width = span - 1 + (span % 2)
            width = max(1, min(width, n if n % 2 else n - 1))
            h = width // 2
            for i in range(n):
                r = min(h, i, n - 1 - i)
                out[i] = ys[i - r:i + r + 1].mean()
        elif method == "sgolay":
            width = span if span % 2 else span + 1
            width = max(degree + 2 if (degree + 2) % 2 else degree + 3,
                        min(width, n if n % 2 else n - 1))
            if degree >= width:
                err("smooth", "degree از span کوچک‌تر است")
            h = width // 2
            for i in range(n):
                lo = min(max(i - h, 0), n - width)
                idx = np.arange(lo, lo + width)
                A = np.vander(xs[idx] - xs[i], degree + 1,
                              increasing=True)
                coef, *_ = np.linalg.lstsq(A, ys[idx], rcond=None)
                out[i] = coef[0]
        else:
            deg = 1 if method in ("lowess", "rlowess") else 2
            robust = method in ("rlowess", "rloess")
            k = 2 * (span // 2) + 1
            k = max(deg + 2, min(k, n))
            rw = np.ones(n)
            for _ in range(6 if robust else 1):
                for i in range(n):
                    dist = np.abs(xs - xs[i])
                    idx = np.argsort(dist, kind="stable")[:k]
                    hband = dist[idx].max()
                    if hband <= 0:
                        out[i] = ys[i]
                        continue
                    u = np.clip(dist[idx] / hband, 0, 1)
                    w = (1 - u ** 3) ** 3 * rw[idx]
                    A = np.vander(xs[idx] - xs[i], deg + 1,
                                  increasing=True)
                    sw = np.sqrt(w)
                    coef, *_ = np.linalg.lstsq(
                        A * sw[:, None], ys[idx] * sw, rcond=None)
                    out[i] = coef[0]
                if not robust:
                    break
                resid = ys - out
                s = np.median(np.abs(resid))
                if s <= 0:
                    # exact-fit majority (e.g. linear data plus one
                    # outlier) zeroes the MAD; fall back to mean
                    # absolute residual so robust weights still bite
                    s = float(np.mean(np.abs(resid)))
                if s <= 0:
                    break
                u = resid / (6 * s)
                rw = np.where(np.abs(u) < 1, (1 - u ** 2) ** 2, 0.0)
        result = np.empty(n)
        result[order] = out
        return result.reshape(1, -1) if row else result.reshape(-1, 1)

    def b_smooth(it, a):
        need("smooth", a, 1, 5)
        v = a[0]
        cls = cls_of(v)
        if cls is None:
            return curve_smooth(it, a)
        if cls not in OLD + ("trackingABF", "trackingIMM",
                              "trackingMSCEKF"):
            err("smooth", "فیلتر ردیابی گاوسی می‌خواهد "
                "(GSF و PF هموارسازی مستند ندارند)")
        need("smooth", a, 1, 2)
        fd = fields(v)
        if not fd.get("EnableSmoothing"):
            err("smooth", "EnableSmoothing باید true باشد")
        hist = [e for e in hist_of(v)
                if e.get("x_corr") is not None]
        if not hist:
            err("smooth", "تاریخچهٔ predict/correct نیست")
        max_steps = fd.get("MaxNumSmoothingSteps")
        max_steps = float(np.asarray(max_steps).ravel()[0]) \
            if max_steps is not None else np.inf
        back = int(scalar("smooth", a[1], "numBackSteps",
                          nonnegative=True)) \
            if len(a) == 2 else None
        steps = len(hist) - 1
        if back is not None:
            steps = min(steps, back)
        if np.isfinite(max_steps):
            steps = min(steps, int(max_steps))
        # RTS backward recursion
        xs = [None] * len(hist)
        Ps = [None] * len(hist)
        xs[-1] = hist[-1]["x_corr"]
        Ps[-1] = hist[-1]["P_corr"]
        for i in range(len(hist) - 2, -1, -1):
            nxt = hist[i + 1]
            F = nxt["F"]
            P_pred = nxt["P_pred"]
            G = hist[i]["P_corr"] @ F.T @ np.linalg.inv(P_pred)
            xs[i] = hist[i]["x_corr"] + G @ (
                xs[i + 1] - nxt["x_pred"])
            Ps[i] = hist[i]["P_corr"] + G @ (
                Ps[i + 1] - P_pred) @ G.T
            Ps[i] = (Ps[i] + Ps[i].T) / 2
        keep = list(range(len(hist) - 1 - steps, len(hist)))
        X = np.array([xs[i] for i in keep]).T
        P3 = np.stack([Ps[i] for i in keep], axis=2)
        outs = [X, P3]
        if cls == "trackingIMM":
            mus = [hist[i].get("mu") for i in keep]
            if all(m is not None for m in mus):
                outs.append(np.array(mus).T)
            else:
                outs.append(np.asarray(
                    fd["ModelProbabilities"], dtype=float))
        return multi_out(it, outs)

    def b_retrodict(it, a):
        need("retrodict", a, 2, 2)
        v = a[0]
        if cls_of(v) not in OLD + NEWF:
            err("retrodict", "فیلتر ردیابی می‌خواهد")
        fd = fields(v)
        max_oosm = fd.get("MaxNumOOSMSteps")
        max_oosm = float(np.asarray(max_oosm).ravel()[0]) \
            if max_oosm is not None else 0.0
        if max_oosm <= 0:
            err("retrodict", "MaxNumOOSMSteps باید مثبت باشد")
        dt = scalar("retrodict", a[1], "dt")
        if dt >= 0:
            err("retrodict", "dt منفی است (بازگشت به گذشته)")
        hist = hist_of(v)
        # walk back accumulating dt
        acc = 0.0
        target = -dt
        found = None
        found_idx = None
        steps_back = 0
        for idx in range(len(hist) - 1, -1, -1):
            entry = hist[idx]
            if entry["dt"] == 0:
                continue
            acc += entry["dt"]
            steps_back += 1
            if acc >= target - 1e-12:
                found = entry
                found_idx = idx
                break
        ok = found is not None and steps_back <= max_oosm
        if not ok:
            x, P = sub_state(v)
            return multi_out(it, [x.reshape(-1, 1), P,
                                  np.array([[False]])])
        # state at start of that step (corrected if known)
        prev = hist[found_idx - 1] if found_idx > 0 else None
        if prev is not None and prev.get("x_corr") is not None:
            x, P = prev["x_corr"], prev["P_corr"]
        else:
            x, P = found["x_prev"], found["P_prev"]
        return multi_out(it, [x.reshape(-1, 1), P,
                              np.array([[True]])])

    # ---------- objectTrack / trackers ----------
    def make_track(track_id, filt, time, age=1):
        x, P = sub_state(filt)
        return struct_of({
            "FilterClass": "objectTrack",
            "TrackID": np.array([[float(track_id)]]),
            "BranchID": np.array([[0.0]]),
            "SourceIndex": np.array([[0.0]]),
            "UpdateTime": np.array([[float(time)]]),
            "Age": np.array([[float(age)]]),
            "State": x.reshape(-1, 1), "StateCovariance": P,
            "StateParameters": struct_of({}),
            "ObjectClassID": np.array([[0.0]]),
            "ObjectClassProbabilities": np.zeros((0, 0)),
            "TrackLogic": "History",
            "Filter465": filt})

    def sync_track(t):
        fd = fields(t)
        x, P = sub_state(fd["Filter465"])
        fd["State"] = x.reshape(-1, 1)
        fd["StateCovariance"] = P

    def b_object_track(it, a):
        opts = parse_nv("objectTrack", a, [
            "TrackID", "BranchID", "SourceIndex", "UpdateTime",
            "Age", "State", "StateCovariance",
            "StateParameters", "ObjectClassID",
            "ObjectClassProbabilities", "TrackLogic"])
        state = col("objectTrack",
                    get_opt(opts, "State", np.zeros((6, 1))))
        n = state.shape[0]
        P = cov("objectTrack",
                get_opt(opts, "StateCovariance", np.eye(n)),
                n, "StateCovariance")
        ocp = get_opt(opts, "ObjectClassProbabilities")
        return struct_of({
            "FilterClass": "objectTrack",
            "TrackID": np.array([[scalar(
                "objectTrack", get_opt(opts, "TrackID", 0.0),
                "TrackID", nonnegative=True)]]),
            "BranchID": np.array([[scalar(
                "objectTrack", get_opt(opts, "BranchID", 0.0),
                "BranchID", nonnegative=True)]]),
            "SourceIndex": np.array([[scalar(
                "objectTrack",
                get_opt(opts, "SourceIndex", 0.0),
                "SourceIndex", nonnegative=True)]]),
            "UpdateTime": np.array([[scalar(
                "objectTrack",
                get_opt(opts, "UpdateTime", 0.0),
                "UpdateTime", nonnegative=True)]]),
            "Age": np.array([[scalar(
                "objectTrack", get_opt(opts, "Age", 1.0),
                "Age", positive=True)]]),
            "State": state, "StateCovariance": P,
            "StateParameters": get_opt(
                opts, "StateParameters", struct_of({})),
            "ObjectClassID": np.array([[scalar(
                "objectTrack",
                get_opt(opts, "ObjectClassID", 0.0),
                "ObjectClassID", nonnegative=True)]]),
            "ObjectClassProbabilities":
                np.zeros((0, 0)) if ocp is None else mat(
                    "objectTrack", ocp,
                    "ObjectClassProbabilities"),
            "TrackLogic": text(
                "objectTrack",
                get_opt(opts, "TrackLogic", "History"),
                "TrackLogic",
                ["History", "Score", "Integrated"])})

    def make_tracker(cls):
        def f(it, a):
            opts = parse_nv(cls, a, [
                "FilterInitializationFcn", "AssignmentThreshold",
                "ConfirmationThreshold", "DeletionThreshold",
                "MaxNumTracks", "MaxNumDetections",
                "TrackerIndex", "TrackLogic", "ClutterDensity",
                "DetectionProbability", "MaxNumEvents",
                "OOSMHandling", "MaxNumOOSMSteps"])
            init_fcn = get_opt(opts, "FilterInitializationFcn",
                               default_handle("initcvekf"))
            thr = get_opt(opts, "AssignmentThreshold")
            thr_v = np.array([[30.0, np.inf]]) if thr is None \
                else mat(cls, thr, "AssignmentThreshold")
            conf = get_opt(opts, "ConfirmationThreshold")
            conf_v = np.array([[2.0, 3.0]]) if conf is None \
                else mat(cls, conf, "ConfirmationThreshold")
            dele = get_opt(opts, "DeletionThreshold")
            dele_v = np.array([[5.0, 5.0]]) if dele is None \
                else mat(cls, dele, "DeletionThreshold")
            return struct_of({
                "FilterClass": cls,
                "State": np.zeros((0, 0)),
                "StateCovariance": np.zeros((0, 0)),
                "FilterInitializationFcn": init_fcn,
                "AssignmentThreshold": thr_v,
                "ConfirmationThreshold": conf_v,
                "DeletionThreshold": dele_v,
                "MaxNumTracks": np.array([[scalar_inf(
                    cls, get_opt(opts, "MaxNumTracks", np.inf),
                    "MaxNumTracks")]]),
                "TrackerIndex": np.array([[scalar(
                    cls, get_opt(opts, "TrackerIndex", 0.0),
                    "TrackerIndex", nonnegative=True)]]),
                "TrackLogic": text(
                    cls, get_opt(opts, "TrackLogic", "History"),
                    "TrackLogic",
                    ["History", "Score", "Integrated"]),
                "ClutterDensity": np.array([[scalar(
                    cls, get_opt(opts, "ClutterDensity", 1e-6),
                    "ClutterDensity", positive=True)]]),
                "DetectionProbability": np.array([[scalar(
                    cls,
                    get_opt(opts, "DetectionProbability", 0.9),
                    "DetectionProbability", positive=True)]]),
                "Tracks": CellArray([]),
                "NextTrackID465": np.array([[1.0]]),
                "Time": np.array([[0.0]])})
        return f

    def detections_of(name, v):
        if isinstance(v, CellArray):
            items = v.flat_column_major()
        elif isinstance(v, StructArray):
            items = [StructArray(v.fields, [[d]])
                     for row in v.data for d in row]
        else:
            err(name, "سلول objectDetection می‌خواهد")
        for d in items:
            if not is_struct(d) or \
                    "Measurement" not in fields(d):
                err(name, "هر آشکارسازی objectDetection است")
        return items

    def tracker_update(it, a):
        need("correct", a, 2, 3)
        v = a[0]
        fd = fields(v)
        cls = fd["FilterClass"]
        dets = detections_of("correct", a[1])
        time = scalar("correct", a[2], "time",
                      nonnegative=True) if len(a) == 3 else \
            float(np.asarray(fd["Time"]).ravel()[0]) + 1
        last = float(np.asarray(fd["Time"]).ravel()[0])
        dt = time - last
        tracks = fd["Tracks"].flat_column_major() \
            if isinstance(fd.get("Tracks"), CellArray) else []
        if tracks and dt > 0:
            for t in tracks:
                predict_core(it, "correct",
                             fields(t)["Filter465"], dt)
        thr = float(np.asarray(
            fd["AssignmentThreshold"]).ravel()[0])
        # distance matrix tracks x detections
        dist = np.full((len(tracks), len(dets)), np.inf)
        for i, t in enumerate(tracks):
            filt = fields(t)["Filter465"]
            for j, d in enumerate(dets):
                z = mat("correct", fields(d)["Measurement"],
                        "Measurement").ravel()
                try:
                    _x, _P, _zp, res, S, _g = residual_core(
                        it, "correct", filt, z, [])
                    sign, logdet = np.linalg.slogdet(S)
                    if sign > 0:
                        dist[i, j] = float(
                            res @ np.linalg.solve(S, res)) \
                            + logdet
                except EvalError:
                    dist[i, j] = np.inf
        assigned_det = set()
        assigned_track = set()
        if cls == "trackerJPDA" and tracks and dets:
            pd = float(np.asarray(
                fd["DetectionProbability"]).ravel()[0])
            clutter = float(np.asarray(
                fd["ClutterDensity"]).ravel()[0])
            for i, t in enumerate(tracks):
                filt = fields(t)["Filter465"]
                likes = []
                for j, d in enumerate(dets):
                    z = mat("correct",
                            fields(d)["Measurement"],
                            "Measurement").ravel()
                    _x, _P, _zp, res, S, _g = residual_core(
                        it, "correct", filt, z, [])
                    sign, logdet = np.linalg.slogdet(S)
                    d2 = float(res @ np.linalg.solve(S, res))
                    likes.append(pd * math.exp(
                        -0.5 * (d2 + logdet
                                + z.size
                                * math.log(2 * math.pi)))
                        if dist[i, j] < thr else 0.0)
                denom = sum(likes) + (1 - pd) + clutter
                coeffs = [lk / denom for lk in likes] + \
                    [((1 - pd) + clutter) / denom]
                Z = np.array([
                    mat("correct", fields(d)["Measurement"],
                        "Measurement").ravel()
                    for d in dets]).T
                b_correctjpda(it, [filt, Z,
                                   np.array(coeffs)])
                assigned_track.add(i)
                for j, lk in enumerate(likes):
                    if lk > 0:
                        assigned_det.add(j)
        else:
            # greedy GNN (also TOMHT/PHD pinned core)
            pairs = sorted(
                ((dist[i, j], i, j)
                 for i in range(len(tracks))
                 for j in range(len(dets))
                 if dist[i, j] < thr))
            for _dij, i, j in pairs:
                if i in assigned_track or j in assigned_det:
                    continue
                filt = fields(tracks[i])["Filter465"]
                z = mat("correct",
                        fields(dets[j])["Measurement"],
                        "Measurement").ravel()
                correct_core(it, "correct", filt, z, [])
                assigned_track.add(i)
                assigned_det.add(j)
                if cls == "trackerTOMHT":
                    tfd = fields(tracks[i])
                    tfd["BranchID"] = np.array(
                        [[float(np.asarray(
                            tfd["BranchID"]).ravel()[0]) + 1]])
        # age / delete unassigned
        conf = np.asarray(fd["ConfirmationThreshold"],
                          dtype=float).ravel()
        dele = np.asarray(fd["DeletionThreshold"],
                          dtype=float).ravel()
        kept = []
        for i, t in enumerate(tracks):
            tfd = fields(t)
            age = float(np.asarray(tfd["Age"]).ravel()[0])
            misses = float(np.asarray(
                tfd.get("Misses465", [[0.0]])).ravel()[0])
            if i in assigned_track:
                age += 1
                misses = 0
            else:
                misses += 1
            tfd["Age"] = np.array([[age]])
            set_field(t, "Misses465", np.array([[misses]]))
            tfd["UpdateTime"] = np.array([[time]])
            sync_track(t)
            if misses < (dele[0] if dele.size else 5):
                kept.append(t)
        # new tracks from unassigned detections
        max_tracks = float(np.asarray(
            fd["MaxNumTracks"]).ravel()[0])
        next_id = int(np.asarray(
            fd["NextTrackID465"]).ravel()[0])
        for j, d in enumerate(dets):
            if j in assigned_det and cls != "trackerJPDA":
                continue
            if j in assigned_det:
                continue
            if len(kept) >= max_tracks:
                break
            filt = call(it, "correct",
                        fd["FilterInitializationFcn"], [d])
            if cls_of(filt) not in OLD + NEWF:
                err("correct", "FilterInitializationFcn "
                    "فیلتر ردیابی برمی‌گرداند")
            kept.append(make_track(next_id, filt, time))
            next_id += 1
        fd["Tracks"] = CellArray([[t] for t in kept]) \
            if kept else CellArray([])
        fd["NextTrackID465"] = np.array([[float(next_id)]])
        fd["Time"] = np.array([[time]])
        confirmed = [t for t in kept
                     if float(np.asarray(
                         fields(t)["Age"]).ravel()[0])
                     >= (conf[0] if conf.size else 2)]
        out = CellArray([[t] for t in confirmed]) \
            if confirmed else CellArray([])
        info = struct_of({
            "NumTracks": np.array([[float(len(kept))]]),
            "NumConfirmedTracks": np.array(
                [[float(len(confirmed))]]),
            "AssignmentDistance": dist})
        return multi_out(it, [out, info])

    # ---------- inertial ----------
    def quat_struct(parts):
        parts = np.asarray(parts, dtype=float)
        if parts.ndim == 1:
            parts = parts.reshape(1, -1)
        return struct_of({
            "Type": "quaternion", "Parts": parts,
            "Shape": np.array([[float(parts.shape[0]), 1.0]])})

    def quat_from_rot(R):
        tr = np.trace(R)
        if tr > 0:
            s = math.sqrt(tr + 1.0) * 2
            q = np.array([0.25 * s, (R[2, 1] - R[1, 2]) / s,
                          (R[0, 2] - R[2, 0]) / s,
                          (R[1, 0] - R[0, 1]) / s])
        elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
            s = math.sqrt(1.0 + R[0, 0] - R[1, 1]
                          - R[2, 2]) * 2
            q = np.array([(R[2, 1] - R[1, 2]) / s, 0.25 * s,
                          (R[0, 1] + R[1, 0]) / s,
                          (R[0, 2] + R[2, 0]) / s])
        elif R[1, 1] > R[2, 2]:
            s = math.sqrt(1.0 + R[1, 1] - R[0, 0]
                          - R[2, 2]) * 2
            q = np.array([(R[0, 2] - R[2, 0]) / s,
                          (R[0, 1] + R[1, 0]) / s, 0.25 * s,
                          (R[1, 2] + R[2, 1]) / s])
        else:
            s = math.sqrt(1.0 + R[2, 2] - R[0, 0]
                          - R[1, 1]) * 2
            q = np.array([(R[1, 0] - R[0, 1]) / s,
                          (R[0, 2] + R[2, 0]) / s,
                          (R[1, 2] + R[2, 1]) / s, 0.25 * s])
        return q / np.linalg.norm(q)

    def rot_from_quat(q):
        w, x, y, z = q / np.linalg.norm(q)
        return np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w),
             2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z),
             2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w),
             1 - 2 * (x * x + y * y)]])

    def ecompass_rot(acc, mag, frame):
        a = acc / np.linalg.norm(acc)
        m = mag / np.linalg.norm(mag)
        if frame == "NED":
            down = -a
            north = m - (m @ down) * down
            if np.linalg.norm(north) < 1e-12:
                err("ecompass", "میدان مغناطیسی هم‌راستای گرانش است")
            north = north / np.linalg.norm(north)
            east = np.cross(down, north)
            return np.vstack([north, east, down])
        up = a
        north = m - (m @ up) * up
        if np.linalg.norm(north) < 1e-12:
            err("ecompass", "میدان مغناطیسی هم‌راستای گرانش است")
        north = north / np.linalg.norm(north)
        east = np.cross(north, up)
        return np.vstack([east, north, up])

    def b_ecompass(it, a):
        need("ecompass", a, 2, 3)
        acc = mat("ecompass", a[0], "accelReadings")
        mag = mat("ecompass", a[1], "magReadings")
        if acc.shape[1] != 3 or mag.shape != acc.shape:
            err("ecompass", "accel و mag هر دو N×3 هستند")
        frame = text("ecompass", a[2], "ReferenceFrame",
                     ["NED", "ENU"]) if len(a) == 3 else "NED"
        parts = []
        for i in range(acc.shape[0]):
            if np.linalg.norm(acc[i]) == 0 or \
                    np.linalg.norm(mag[i]) == 0:
                err("ecompass", "خوانش صفر نامعتبر است")
            parts.append(quat_from_rot(
                ecompass_rot(acc[i], mag[i], frame)))
        return quat_struct(np.array(parts))

    def make_inertial(cls):
        def f(it, a):
            # optional leading ReferenceFrame text
            rest = list(a)
            frame = "NED"
            if rest and text_of(rest[0]) is not None and \
                    text_of(rest[0]).strip().upper() in (
                        "NED", "ENU"):
                frame = text_of(rest.pop(0)).strip().upper()
            opts = parse_nv(cls, rest, [
                "SampleRate", "IMUSampleRate", "ReferenceFrame",
                "ReferenceLocation", "State", "StateCovariance",
                "AccelerometerNoise", "GyroscopeNoise",
                "MagnetometerNoise", "AccelerometerBiasNoise",
                "GyroscopeBiasNoise", "MagnetometerBiasNoise",
                "GeomagneticVectorNoise", "QuaternionNoise",
                "AngularVelocityNoise", "AccelerationNoise",
                "DecimationFactor"])
            frame = text(cls, get_opt(opts, "ReferenceFrame",
                                      frame),
                         "ReferenceFrame", ["NED", "ENU"])
            rate = scalar(cls, get_opt(
                opts, "SampleRate",
                get_opt(opts, "IMUSampleRate", 100.0)),
                "SampleRate", positive=True)
            if cls in ("ahrsfilter", "imufilter"):
                state = np.array([1.0, 0, 0, 0])
            else:
                state = np.zeros(22)
                state[0] = 1.0
            sv = get_opt(opts, "State")
            if sv is not None:
                state = col(cls, sv).ravel()
                want = 4 if cls in ("ahrsfilter",
                                    "imufilter") else 22
                if state.size != want:
                    err(cls, f"State باید {want} مؤلفه باشد")
            n = state.size
            P = cov(cls, get_opt(opts, "StateCovariance",
                                 np.eye(n)), n,
                    "StateCovariance")
            refloc = get_opt(opts, "ReferenceLocation")
            return struct_of({
                "FilterClass": cls,
                "State": state.reshape(-1, 1),
                "StateCovariance": P,
                "SampleRate": np.array([[rate]]),
                "IMUSampleRate": np.array([[rate]]),
                "ReferenceFrame": frame,
                "ReferenceLocation":
                    np.zeros((1, 3)) if refloc is None
                    else mat(cls, refloc,
                             "ReferenceLocation").reshape(1, 3),
                "Orientation465": quat_struct(state[:4]),
                "Position465": np.zeros((1, 3)),
                "Velocity465": np.zeros((1, 3))})
        return f

    def inertial_predict(it, a):
        v = a[0]
        fd = fields(v)
        cls = fd["FilterClass"]
        need("predict", a, 3, 4)
        acc = mat("predict", a[1], "accelReadings")
        gyro = mat("predict", a[2], "gyroReadings")
        if acc.shape[1] != 3 or gyro.shape != acc.shape:
            err("predict", "accel و gyro هر دو N×3 هستند")
        mag = None
        if len(a) == 4:
            if cls == "imufilter":
                err("predict", "imufilter مغناطیس نمی‌گیرد")
            mag = mat("predict", a[3], "magReadings")
            if mag.shape != acc.shape:
                err("predict", "magReadings باید N×3 باشد")
        rate = float(np.asarray(fd["SampleRate"]).ravel()[0])
        dt = 1.0 / rate
        state = np.asarray(fd["State"], dtype=float).ravel()
        q = state[:4] / np.linalg.norm(state[:4])
        frame = fd.get("ReferenceFrame", "NED")
        gain = 0.02  # pinned complementary gain
        parts = []
        pos = np.asarray(fd["Position465"],
                         dtype=float).ravel()
        vel = np.asarray(fd["Velocity465"],
                         dtype=float).ravel()
        for i in range(acc.shape[0]):
            # integrate gyro (body rates, rad/s)
            w = gyro[i]
            dq = 0.5 * np.array([
                -q[1] * w[0] - q[2] * w[1] - q[3] * w[2],
                q[0] * w[0] + q[2] * w[2] - q[3] * w[1],
                q[0] * w[1] - q[1] * w[2] + q[3] * w[0],
                q[0] * w[2] + q[1] * w[1] - q[2] * w[0]])
            q = q + dt * dq
            q = q / np.linalg.norm(q)
            # complementary tilt (and heading with mag)
            if np.linalg.norm(acc[i]) > 0:
                if mag is not None and \
                        np.linalg.norm(mag[i]) > 0:
                    q_meas = quat_from_rot(ecompass_rot(
                        acc[i], mag[i], frame))
                else:
                    # tilt only: keep current heading
                    R = rot_from_quat(q)
                    if frame == "NED":
                        down = -acc[i] / np.linalg.norm(acc[i])
                        north = R[0] - (R[0] @ down) * down
                        north = north / np.linalg.norm(north)
                        east = np.cross(down, north)
                        q_meas = quat_from_rot(
                            np.vstack([north, east, down]))
                    else:
                        up = acc[i] / np.linalg.norm(acc[i])
                        north = R[1] - (R[1] @ up) * up
                        north = north / np.linalg.norm(north)
                        east = np.cross(north, up)
                        q_meas = quat_from_rot(
                            np.vstack([east, north, up]))
                if q @ q_meas < 0:
                    q_meas = -q_meas
                q = q + gain * (q_meas - q)
                q = q / np.linalg.norm(q)
            parts.append(q.copy())
            if cls not in ("ahrsfilter", "imufilter"):
                R = rot_from_quat(q)  # parent -> child
                g = np.array([0, 0, 9.81]) if frame == "NED" \
                    else np.array([0, 0, -9.81])
                a_nav = R.T @ acc[i] + g
                pos = pos + dt * vel + 0.5 * dt * dt * a_nav
                vel = vel + dt * a_nav
        state[:4] = q
        if cls not in ("ahrsfilter", "imufilter"):
            state[4:7] = vel
            state[7:10] = pos
        fd["State"] = state.reshape(-1, 1)
        fd["Orientation465"] = quat_struct(np.array(parts))
        fd["Position465"] = pos.reshape(1, 3)
        fd["Velocity465"] = vel.reshape(1, 3)
        if cls in ("ahrsfilter", "imufilter"):
            return multi_out(it, [quat_struct(np.array(parts)),
                                  gyro])
        return multi_out(it, [pos.reshape(1, 3),
                              quat_struct(np.array(parts))])

    def inertial_correct(it, a):
        v = a[0]
        fd = fields(v)
        cls = fd["FilterClass"]
        if cls in ("ahrsfilter", "imufilter"):
            err("correct", "این فیلتر correct مستند ندارد؛ "
                "predict با خوانش حسگر به کار می‌رود")
        need("correct", a, 3, 6)
        kind = text("correct", a[1], "kind",
                    ["mag", "gps"]).lower()
        state = np.asarray(fd["State"], dtype=float).ravel()
        if kind == "mag":
            mag = mat("correct", a[2], "magReadings").ravel()
            if mag.size != 3:
                err("correct", "magReadings سه مؤلفه است")
            geomag = state[16:19]
            if np.linalg.norm(geomag) == 0:
                geomag = np.array([25.0, 0.0, 40.0])
                state[16:19] = geomag
            R = rot_from_quat(state[:4])
            pred = R @ geomag + state[19:22]
            res = mag - pred
            # pinned: absorb residual into mag bias
            state[19:22] += 0.5 * res
            fd["State"] = state.reshape(-1, 1)
            cov_out = cov("correct", a[3], 3, "magCovariance") \
                if len(a) >= 4 else np.eye(3)
            return multi_out(it, [res.reshape(1, 3), cov_out])
        # gps: position (NED/ENU metres, pinned) + optional vel
        pos_meas = mat("correct", a[2], "gpsPosition").ravel()
        if pos_meas.size != 3:
            err("correct", "gpsPosition سه مؤلفه است")
        res = pos_meas - state[7:10]
        state[7:10] += 0.5 * res
        fd["Position465"] = state[7:10].reshape(1, 3)
        if len(a) >= 5:
            vel_meas = mat("correct", a[4],
                           "gpsVelocity").ravel()
            if vel_meas.size != 3:
                err("correct", "gpsVelocity سه مؤلفه است")
            state[4:7] += 0.5 * (vel_meas - state[4:7])
            fd["Velocity465"] = state[4:7].reshape(1, 3)
        fd["State"] = state.reshape(-1, 1)
        cov_out = cov("correct", a[3], 3, "gpsCovariance") \
            if len(a) >= 4 else np.eye(3)
        return multi_out(it, [res.reshape(1, 3), cov_out])

    # ---------- calibrations ----------
    def b_accelcal(it, a):
        need("accelcal", a, 1, 3)
        D = mat("accelcal", a[0], "D")
        if D.shape[1] != 3 or D.shape[0] < 6:
            err("accelcal", "D باید N×3 با N>=6 باشد")
        g = 9.81
        if len(a) >= 2:
            opts = parse_nv("accelcal", a[1:], ["Gravity"])
            g = scalar("accelcal",
                       get_opt(opts, "Gravity", 9.81),
                       "Gravity", positive=True)
        # Gauss-Newton on |D A + b| = g, params A(9)+b(3)
        params = np.concatenate([np.eye(3).ravel(),
                                 np.zeros(3)])
        for _ in range(100):
            A = params[:9].reshape(3, 3)
            b = params[9:]
            C = D @ A + b
            norms = np.linalg.norm(C, axis=1)
            r = norms - g
            if np.max(np.abs(r)) < 1e-12:
                break
            J = np.zeros((D.shape[0], 12))
            U = C / norms[:, None]
            for i in range(D.shape[0]):
                J[i, :9] = np.kron(U[i], D[i])
                J[i, 9:] = U[i]
            step, *_ = np.linalg.lstsq(
                J.T @ J + 1e-12 * np.eye(12), J.T @ r,
                rcond=None)
            params = params - step
            if np.max(np.abs(step)) < 1e-14:
                break
        A = params[:9].reshape(3, 3)
        b = params[9:].reshape(1, 3)
        return multi_out(it, [A, b])

    def b_magcal(it, a):
        need("magcal", a, 1, 2)
        D = mat("magcal", a[0], "D")
        if D.shape[1] != 3 or D.shape[0] < 9:
            err("magcal", "D باید N×3 با N>=9 باشد")
        expmfs = scalar("magcal", a[1], "expmfs",
                        positive=True) if len(a) == 2 else None
        # params b(3) + symmetric A(6); |(D-b) A| = expmfs
        b0 = D.mean(axis=0)
        scale = np.mean(np.linalg.norm(D - b0, axis=1))
        if expmfs is None:
            expmfs = float(scale)
        params = np.concatenate(
            [b0, [expmfs / scale, 0, 0, expmfs / scale, 0,
                  expmfs / scale]])
        for _ in range(100):
            b = params[:3]
            A = np.array([[params[3], params[4], params[5]],
                          [params[4], params[6], params[7]],
                          [params[5], params[7], params[8]]])
            C = (D - b) @ A
            norms = np.linalg.norm(C, axis=1)
            r = norms - expmfs
            if np.max(np.abs(r)) < 1e-12:
                break
            J = np.zeros((D.shape[0], 9))
            U = C / norms[:, None]
            X = D - b
            for i in range(D.shape[0]):
                J[i, :3] = -(A @ U[i])
                # dC/dA entries (symmetric)
                dC = np.zeros((3, 6))
                # C = X A (row), A symmetric
                dC[:, 0] = [X[i, 0], 0, 0]
                dC[:, 1] = [X[i, 1], X[i, 0], 0]
                dC[:, 2] = [X[i, 2], 0, X[i, 0]]
                dC[:, 3] = [0, X[i, 1], 0]
                dC[:, 4] = [0, X[i, 2], X[i, 1]]
                dC[:, 5] = [0, 0, X[i, 2]]
                J[i, 3:] = U[i] @ dC
            step, *_ = np.linalg.lstsq(
                J.T @ J + 1e-12 * np.eye(9), J.T @ r,
                rcond=None)
            params = params - step
            if np.max(np.abs(step)) < 1e-14:
                break
        b = params[:3].reshape(1, 3)
        A = np.array([[params[3], params[4], params[5]],
                      [params[4], params[6], params[7]],
                      [params[5], params[7], params[8]]])
        return multi_out(it, [A, b, np.array([[expmfs]])])

    # ---------- spherical detection init (D6) ----------
    def detection_parts(name, v):
        if not is_struct(v) or "Measurement" not in fields(v):
            err(name, "objectDetection می‌خواهد")
        fd = fields(v)
        meas = mat(name, fd["Measurement"],
                   "Measurement").ravel()
        R = fd.get("MeasurementNoise")
        R = np.eye(meas.size) if R is None else cov(
            name, R, meas.size, "MeasurementNoise")
        return meas, R, fd

    def spherical_to_rect(name, meas, R, mp):
        prm = meas_params(name, [np.zeros((1, 1)), mp])
        if prm["frame"] != "spherical":
            return None
        keys = [kk for kk in ("hasaz", "hasel", "hasrange",
                              "hasvel") if prm[kk]]
        if meas.size != len(keys):
            err(name, "بُعد اندازه‌گیری کروی با "
                "MeasurementParameters ناسازگار است")
        vals = dict(zip(keys, meas))
        if "hasrange" not in vals or "hasaz" not in vals:
            err(name, "مقداردهی کروی به آزیموت و برد نیاز دارد؛ "
                "زاویه‌تنها trackingMSCEKF است")
        az = math.radians(vals["hasaz"])
        el = math.radians(vals.get("hasel", 0.0))
        r = vals["hasrange"]
        if r < 0:
            err(name, "برد نامنفی است")
        has_el = "hasel" in vals
        if has_el:
            p_local = r * np.array(
                [math.cos(el) * math.cos(az),
                 math.cos(el) * math.sin(az), math.sin(el)])
        else:
            p_local = r * np.array([math.cos(az),
                                    math.sin(az)])
        # Jacobian of position wrt spherical components
        cols = []
        for kk in keys:
            if kk == "hasaz":
                d = math.radians(1.0)
                if has_el:
                    cols.append(r * np.array(
                        [-math.cos(el) * math.sin(az),
                         math.cos(el) * math.cos(az), 0.0]) * d)
                else:
                    cols.append(r * np.array(
                        [-math.sin(az), math.cos(az)]) * d)
            elif kk == "hasel":
                d = math.radians(1.0)
                cols.append(r * np.array(
                    [-math.sin(el) * math.cos(az),
                     -math.sin(el) * math.sin(az),
                     math.cos(el)]) * d)
            elif kk == "hasrange":
                cols.append(p_local / r if r > 0
                            else np.zeros_like(p_local))
            else:  # range rate: no position effect
                cols.append(np.zeros_like(p_local))
        J = np.array(cols).T
        Rpos = J @ R @ J.T
        # sensor frame -> global (house convention)
        laxes = prm["laxes"]
        Rmat = laxes if prm["transpose"] else laxes.T
        # local = Rmat (global - origin); global =
        # origin + Rmat.T local
        if has_el:
            p_global = prm["origin"] + Rmat.T @ p_local
            Rpos = Rmat.T @ Rpos @ Rmat
        else:
            p_global = prm["origin"][:2] + p_local
        return p_global, (Rpos + Rpos.T) / 2

    def rect_detection(name, det, pos, Rpos):
        fd = fields(det)
        d = {"FilterClass": "objectDetection",
             "Time": fd.get("Time", np.array([[0.0]])),
             "Measurement": pos.reshape(-1, 1),
             "MeasurementNoise": Rpos,
             "SensorIndex": fd.get("SensorIndex",
                                   np.array([[1.0]])),
             "ObjectClassID": fd.get("ObjectClassID",
                                     np.array([[0.0]])),
             "ObjectClassParameters": fd.get(
                 "ObjectClassParameters", np.zeros((0, 0))),
             "MeasurementParameters": CellArray([]),
             "ObjectAttributes": fd.get("ObjectAttributes",
                                        CellArray([]))}
        return struct_of(d)

    def make_init_override(name):
        def f(it, a):
            need(name, a, 1, 20)
            meas, R, fd = detection_parts(name, a[0])
            mp = fd.get("MeasurementParameters")
            if is_struct(mp):
                conv = spherical_to_rect(name, meas, R, mp)
                if conv is not None:
                    pos, Rpos = conv
                    det = rect_detection(name, a[0], pos, Rpos)
                    return ORIG[name](it, [det] + list(a[1:]))
            return ORIG[name](it, a)
        return f

    def make_abf_init(name, kind):
        def f(it, a):
            need(name, a, 1, 20)
            meas, R, fd = detection_parts(name, a[0])
            mp = fd.get("MeasurementParameters")
            if is_struct(mp):
                conv = spherical_to_rect(name, meas, R, mp)
                if conv is not None:
                    meas, R = conv
            d = meas.size
            if d not in (1, 2, 3):
                err(name, "اندازه‌گیری مکانی 1 تا 3 بُعدی است")
            step = 2 if kind == "cv" else 3
            state = np.zeros(step * d)
            P = np.zeros((step * d, step * d))
            for i in range(d):
                state[step * i] = meas[i]
                P[step * i + 1, step * i + 1] = 100.0
                if kind == "ca":
                    P[step * i + 2, step * i + 2] = 100.0
                for j in range(d):
                    P[step * i, step * j] = R[i, j]
            model = f"{d}D Constant " + (
                "Velocity" if kind == "cv" else "Acceleration")
            base = ["MotionModel", model, "State",
                    state.reshape(-1, 1), "StateCovariance", P,
                    "ProcessNoise", np.eye(d),
                    "MeasurementNoise", R]
            return b_tracking_abf(it, base + list(a[1:]))
        return f

    # ---------- register ----------
    S = {}

    def add(nm, fn, help_text, arity):
        S[nm] = (fn, help_text, arity, cat)

    add("singer", b_singer,
        "s = singer(state,dt,tau)\n"
        "مدل حرکتی شتاب سینگر؛ state با [x;vx;ax;...] و tau "
        "پیش‌فرض 20 ثانیه و dt پیش‌فرض 1.\n"
        "مثال: s = singer([0;1;2;0;1;0],1,20)", (-1, 1))
    add("singerjac", b_singerjac,
        "[J,Jw] = singerjac(state,dt,tau)\n"
        "ژاکوبین انتقال سینگر و ژاکوبین نویز آن.\n"
        "مثال: J = singerjac([0;1;2],0.5,20)", (-1, 2))
    add("singermeas", make_meas("singermeas", "singer"),
        "[m,bounds] = singermeas(state,frame,...) یا "
        "singermeas(state,mp)\n"
        "اندازه‌گیری مدل سینگر، rectangular یا spherical.\n"
        "مثال: m = singermeas([1;10;0;2;20;0])", (-1, 2))
    add("singermeasjac",
        make_meas_jac("singermeasjac", "singer"),
        "J = singermeasjac(state,frame,...)\n"
        "ژاکوبین تحلیلی اندازه‌گیری سینگر.\n"
        "مثال: J = singermeasjac([1;10;0;2;20;0],"
        "'spherical')", (-1, 1))
    add("ctrv", b_ctrv,
        "s = ctrv(state,dt) یا ctrv(state,w,dt)\n"
        "نرخ چرخش و اندازهٔ سرعت ثابت؛ state برابر "
        "[x;y;s;theta;omega] درجه یا هفت‌مؤلفه‌ای با z و vz.\n"
        "مثال: s = ctrv([0;0;10;0;10],1)", (-1, 1))
    add("ctrvjac", b_ctrvjac,
        "[J,Jw] = ctrvjac(state,dt)\n"
        "ژاکوبین تحلیلی انتقال ctrv و ژاکوبین نویز آن.\n"
        "مثال: J = ctrvjac([0;0;10;0;10])", (-1, 2))
    add("ctrvmeas", make_meas("ctrvmeas", "ctrv"),
        "[m,bounds] = ctrvmeas(state,frame,...) یا "
        "ctrvmeas(state,mp)\n"
        "اندازه‌گیری ctrv، rectangular یا spherical.\n"
        "مثال: m = ctrvmeas([1;10;2;20;5])", (-1, 2))
    add("ctrvmeasjac", make_meas_jac("ctrvmeasjac", "ctrv"),
        "J = ctrvmeasjac(state,frame,...)\n"
        "ژاکوبین تحلیلی اندازه‌گیری ctrv.\n"
        "مثال: J = ctrvmeasjac([1;10;2;20;5],'spherical')",
        (-1, 1))
    add("trackingABF", b_tracking_abf,
        "f = trackingABF('MotionModel',model,Name,Value)\n"
        "فیلتر آلفا-بتا (ساختار) با Coefficients؛ predict و "
        "correct و distance و smooth روی آن کار می‌کنند.\n"
        "مثال: f = trackingABF('State',[1;2;3;4])", (-1, 1))
    add("trackingGSF", b_tracking_gsf,
        "f = trackingGSF({f1;f2},modelProbabilities)\n"
        "فیلتر مجموع گاوسی (ساختار)؛ حالت ترکیب وزن‌دار "
        "فیلترهای TrackingFilters است.\n"
        "مثال: f = trackingGSF()", (-1, 1))
    add("trackingPF", b_tracking_pf,
        "f = trackingPF(@constvel,@cvmeas,state,Name,Value)\n"
        "فیلتر ذره‌ای (ساختار) با NumParticles و Particles و "
        "Weights؛ بذر خانه 465 پین شده است.\n"
        "مثال: f = trackingPF('NumParticles',500)", (-1, 1))
    add("trackingIMM", b_tracking_imm,
        "f = trackingIMM({f1;f2;f3},@switchimm,0.9)\n"
        "فیلتر IMM (ساختار) با TransitionProbabilities و "
        "ModelProbabilities؛ پیش‌فرض CV/CA/CT است.\n"
        "مثال: f = trackingIMM()", (-1, 1))
    add("trackingMSCEKF", b_tracking_mscekf,
        "f = trackingMSCEKF('State',[az;omega;el;elRate;1/r;"
        "rDot/r])\n"
        "EKF در مختصات کروی اصلاح‌شده (ساختار) برای "
        "اندازه‌گیری زاویه‌تنها؛ زاویه‌ها رادیان‌اند.\n"
        "مثال: f = trackingMSCEKF()", (-1, 1))
    add("initcvabf", make_abf_init("initcvabf", "cv"),
        "f = initcvabf(detection)\n"
        "ساخت trackingABF سرعت ثابت از آشکارسازی مکانی یا "
        "کروی.\n"
        "مثال: f = initcvabf(objectDetection(0,[1;3]))",
        (-1, 1))
    add("initcaabf", make_abf_init("initcaabf", "ca"),
        "f = initcaabf(detection)\n"
        "ساخت trackingABF شتاب ثابت از آشکارسازی مکانی یا "
        "کروی.\n"
        "مثال: f = initcaabf(objectDetection(0,[1;3]))",
        (-1, 1))
    add("objectTrack", b_object_track,
        "t = objectTrack('TrackID',1,'State',x,Name,Value)\n"
        "گزارش رد تک‌شیئی (ساختار) با TrackID و Age و State "
        "و StateCovariance.\n"
        "مثال: t = objectTrack('TrackID',1)", (-1, 1))
    for cls, desc in (
            ("multiObjectTracker", "ردیاب چندشیئی GNN"),
            ("trackerGNN", "ردیاب چندشیئی با تخصیص GNN"),
            ("trackerJPDA", "ردیاب JPDA با تخصیص نرم"),
            ("trackerTOMHT", "ردیاب چندفرضیه‌ای TOMHT"),
            ("trackerPHD", "ردیاب PHD")):
        add(cls, make_tracker(cls),
            f"t = {cls}(Name,Value)\n"
            f"{desc} (ساختار)؛ به‌روزرسانی با "
            "correct(t,detections,time) و ساحل با "
            "predict(t,dt) است (شیء فراخوانی‌پذیر نیست).\n"
            f"مثال: t = {cls}()", (-1, 1))
    for cls, desc in (
            ("ahrsfilter", "جهت از شتاب‌سنج و ژیروسکوپ و "
             "مغناطیس‌سنج"),
            ("imufilter", "جهت از شتاب‌سنج و ژیروسکوپ"),
            ("insfilter", "فیلتر ناوبری اینرسی"),
            ("insfilterMARG", "وضعیت از MARG و GPS"),
            ("insfilterAsync", "وضعیت از MARG و GPS ناهم‌زمان")):
        add(cls, make_inertial(cls),
            f"f = {cls}('SampleRate',100)\n"
            f"{desc} (ساختار)؛ predict(f,accel,gyro[,mag]) و "
            "برای insfilter* تصحیح با correct(f,'mag'/'gps',"
            "...) است.\n"
            f"مثال: f = {cls}()", (-1, 1))
    add("ecompass", b_ecompass,
        "q = ecompass(accelReadings,magReadings)\n"
        "جهت بی‌حافظه از شتاب‌سنج و مغناطیس‌سنج (کواترنیون "
        "والد به فرزند، NED پیش‌فرض).\n"
        "مثال: q = ecompass([0 0 -9.81],[25 0 40])", (-1, 1))
    add("accelcal", b_accelcal,
        "[A,b] = accelcal(D)\n"
        "پارامتر کالیبراسیون شتاب‌سنج؛ دادهٔ کالیبره "
        "C = U*A + b و |C| برابر Gravity است.\n"
        "مثال: D=[9.81 0 0;0 9.81 0;0 0 9.81;-9.81 0 0;0 -9.81 0;0 0 -9.81]; [A,b] = accelcal(D)", (-1, 2))
    add("magcal", b_magcal,
        "[A,b,expmfs] = magcal(D,expmfs)\n"
        "ضرایب کالیبراسیون مغناطیس‌سنج؛ دادهٔ کالیبره "
        "C = (D-b)*A با نرم expmfs است.\n"
        "مثال: D=[25 0 40;-25 0 40;0 25 40;0 -25 40;25 25 0;-25 -25 0;25 -25 10;-25 25 10;0 0 47;0 0 -47]; [A,b] = magcal(D)", (-1, 3))
    add("correctjpda", b_correctjpda,
        "[x,P] = correctjpda(filter,zmeas,jpdacoeffs)\n"
        "تصحیح JPDA با ضرایب N+1 مؤلفه‌ای (آخرین: بی‌تخصیص)؛ "
        "حالت درونی فیلتر به‌روز می‌شود.\n"
        "مثال: f=trackingEKF(@constvel,@cvmeas,[0;0;0;0]); [x,P] = correctjpda(f,[1 2;1 2],[0.5 0.3 0.2])",
        (-1, 2))
    add("smooth", b_smooth,
        "yy = smooth(y,span,method) / yy = smooth(x,y,span,method)\n"
        "هموارسازی منحنی: moving (پیش‌فرض، span فرد ۵)، lowess و "
        "loess و robust آن‌ها، sgolay؛ span کوچک‌تر از ۱ کسر داده است.\n"
        "[smoothX,smoothP] = smooth(filter,numBackSteps)\n"
        "هموارسازی پس‌رو RTS روی تاریخچهٔ predict/correct؛ "
        "EnableSmoothing باید true باشد.\n"
        "مثال: yy = smooth([1;2;3;4;5],3)", (-1, 3))
    add("retrodict", b_retrodict,
        "[retroState,retroCov,status] = retrodict(filter,dt)\n"
        "بازپیش‌بینی به گام گذشته برای OOSM؛ dt منفی و "
        "MaxNumOOSMSteps مثبت لازم است.\n"
        "مثال: filter=trackingKF(); filter.MaxNumOOSMSteps=5; predict(filter,1); correct(filter,[1;1]); [x,P,ok] = retrodict(filter,-1)", (-1, 3))
    # dispatch overrides (delta 0)
    add("predict", b_predict,
        ORIG_HELP["predict"]
        + "\n[x,P] = predict(filter,dt) فیلتر ردیابی را "
        "پیش‌بینی و حالت درونی‌اش را به‌روز می‌کند؛ "
        "predict(tracker,dt) ساحل ردیاب و predict(f,accel,"
        "gyro[,mag]) فیلتر اینرسی است.", (-1, 2))
    add("distance", b_distance,
        ORIG_HELP["distance"]
        + "\nd = distance(filter,zmeas) فاصلهٔ نرمال‌شدهٔ "
        "d2+log|S| فیلتر ردیابی است (سطر بردار).", (-1, 2))
    add("class", b_class,
        ORIG_HELP["class"]
        + "\nبرای فیلتر و ردیاب و آشکارسازی ردیابی نام کلاس "
        "مستند برمی‌گردد.", (1, 1))
    add("correct", b_correct,
        ORIG_HELP["correct"]
        + "\nحالت درونی فیلتر درجا به‌روز می‌شود؛ "
        "correct(tracker,detections,time) ردیاب را "
        "به‌روز می‌کند.", (-1, 2))
    add("residual", b_residual,
        ORIG_HELP["residual"]
        + "\nبرای trackingABF/GSF/PF/IMM/MSCEKF نیز هست.",
        (-1, 2))
    add("likelihood", b_likelihood,
        ORIG_HELP["likelihood"]
        + "\nبرای trackingABF/GSF/PF/IMM/MSCEKF نیز هست.",
        (-1, 1))
    for nm in ("initcvkf", "initcakf", "initcvekf",
               "initcaekf", "initctekf", "initcvukf",
               "initcaukf", "initctukf"):
        add(nm, make_init_override(nm),
            ORIG_HELP[nm]
            + "\nآشکارسازی spherical با "
            "MeasurementParameters نیز پذیرفته می‌شود.",
            (-1, 1))
    return S
