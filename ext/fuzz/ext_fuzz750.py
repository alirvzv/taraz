"""گام ۷۵۰ — هستهٔ Simscape Electrical (لاین ۲).

نامزدها سنجیده شدند: MATLAB Coder و Simulink Test و
Requirements Toolbox و SoC Blockset API نقطه‌دار دارند
(coder.* و sltest.* و slreq.* و soc.*) و نام سادهٔ
مستند غایبشان کمتر از بیست است و Simulink Design
Verifier و Polyspace و Simscape Multibody و Mixed-Signal
Blockset و Signal Integrity Toolbox و Wireless HDL
Toolbox و Vehicle Dynamics Blockset و Simulink Real-Time
نام سادهٔ مستند غایبشان کمتر از بیست است؛ هر هشت رد
شدند و Simscape Electrical برگزیده شد که در هیچ فاز
پیشین فازینگ نشده بود: ۲۶ نام سادهٔ مستند غایب پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۵۹۸۴ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ
این فایل دقیقاً ۲۶ است). قراردادها از صفحه‌های رسمی
MathWorks خوانده شد: power_analyze('sys','structure')
ساختار sps با circuit و states و A و Hlin می‌دهد و
yss=Hlin*uss و power_lineparam('new') ساختار هندسهٔ
پیش‌فرض و power_lineparam(LDATA) ماتریس‌های R و L و C
بر کیلومتر می‌افزاید و units پیش‌فرض metric است و
[harmonicOrder,harmonicMagnitude,fundamentalFrequency]
=ee_getHarmonics(node) و thdPercent=
ee_calculateThdPercent(harmonicOrder,harmonicMagnitude)
و [F,T,dFdA,...]=ee_generateIdealPMSMfluxData(PM,Ld,Lq,
L0,D,Q,X). موتور واقعی Simscape/Simulink نیست: مدار
سری RLC شبیه‌سازی‌شدهٔ struct با هستهٔ تحلیلی است
(فضای حالت دقیق، فازور ماندگار، پخش بار نیوتنی دوباسه،
RLC خط با روش تصویر و کارسون، کابل هم‌محور، گورتسل
هارمونیک و THD، تبدیل فاستر به کائر با کسر مسلسل،
شار PMSM ایده‌آل پارک وارون) و هیچ مدل سیمولینکی در
کار نیست؛ مرزها در fuzz750-fa.md با D1 تا D8 ثبت است
و عددی ساخته نشد. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.
"""

import math

EPS0 = 8.8541878128e-12


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    cat = "SimscapeElectrical"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[x]])

    def struct(d):
        return StructArray(list(d), [[d]])

    def scalar(name, v, what="مقدار"):
        try:
            a = np.asarray(as_array(v), dtype=float)
        except Exception:
            err(name, f"{what} عددی لازم است")
        if a.size != 1 or not np.isfinite(a.ravel()[0]):
            err(name, f"{what} اسکالر متناهی باشد")
        return float(a.ravel()[0])

    def vec(name, v, what="بردار"):
        try:
            a = np.asarray(as_array(v), dtype=float).ravel()
        except Exception:
            err(name, f"{what} عددی لازم است")
        if a.size == 0 or not np.all(np.isfinite(a)):
            err(name, f"{what} متناهی و ناتهی باشد")
        return a

    def text(name, v, what="متن"):
        t = text_of(v)
        if t is None or not t:
            err(name, f"{what} متن لازم است")
        return t

    def pairs(name, a):
        if len(a) % 2:
            err(name, "جفت نام-مقدار لازم است")
        out = {}
        for i in range(0, len(a), 2):
            k = text_of(a[i])
            if k is None:
                err(name, "جفت نام-مقدار لازم است")
            out[k] = a[i + 1]
        return out

    def fields_of(name, v, types=None):
        if not (isinstance(v, StructArray) and v.size == 1
                and "Type" in v.fields):
            err(name, "شیء Simscape Electrical لازم است")
        d = v.data[0][0]
        if types and d["Type"] not in types:
            err(name, f"نوع {d['Type']} اینجا مجاز نیست")
        return d

    def num(d, k):
        return float(np.asarray(d[k], dtype=float).ravel()[0])

    # ---------- circuit core: series RLC ----------
    def circuit_dict(name="circuit", R=1.0, L=0.01,
                     C=1e-4, Vs=1.0, freq=60.0):
        return {"Type": "spsCircuit", "Name": name,
                "R": sc(R), "L": sc(L), "C": sc(C),
                "Vs": sc(Vs), "Frequency": sc(freq),
                "X0": np.zeros((1, 2)),
                "SlackVoltage": sc(1.0),
                "LineR": sc(0.01), "LineX": sc(0.05),
                "LoadP": sc(0.5), "LoadQ": sc(0.2),
                "Customized": sc(0.0)}

    def check_rlc(name, d):
        R, L, C = num(d, "R"), num(d, "L"), num(d, "C")
        if R < 0 or L <= 0 or C <= 0:
            err(name, "R نامنفی و L و C مثبت باشند")
        return R, L, C

    def state_space(d):
        R, L, C = check_rlc("power_statespace", d)
        A = np.array([[-R / L, -1.0 / L], [1.0 / C, 0.0]])
        B = np.array([[1.0 / L], [0.0]])
        Cm = np.array([[R, 0.0]])
        D = np.zeros((1, 1))
        return A, B, Cm, D

    def phasor(d):
        R, L, C = check_rlc("power_steadystate", d)
        f = num(d, "Frequency")
        if f <= 0:
            err("power_steadystate", "Frequency مثبت باشد")
        w = 2 * math.pi * f
        Z = complex(R, w * L - 1.0 / (w * C))
        I = num(d, "Vs") / Z
        Vc = I / (1j * w * C)
        return w, Z, I, Vc

    def power_new(it, a):
        name, rest = "circuit", list(a)
        if rest and text_of(rest[0]) is not None:
            name = text("power_new", rest.pop(0), "name")
        kw = {}
        allowed = {"R": "R", "L": "L", "C": "C", "Vs": "Vs",
                   "Frequency": "freq"}
        for k, v in pairs("power_new", rest).items():
            if k not in allowed:
                err("power_new", f"ویژگی ناشناخته: {k}")
            kw[allowed[k]] = scalar("power_new", v, k)
        d = circuit_dict(name, **kw)
        check_rlc("power_new", d)
        return struct(d)

    def as_circuit(name, v):
        if isinstance(v, StructArray):
            return fields_of(name, v, ("spsCircuit",))
        a = vec(name, v, "rlc")
        if a.size != 3:
            err(name, "مدار یا بردار [R L C] لازم است")
        return circuit_dict(R=a[0], L=a[1], C=a[2])

    def power_statespace(it, a):
        if len(a) != 1:
            err("power_statespace", "مدار لازم است")
        A, B, Cm, D = state_space(
            as_circuit("power_statespace", a[0]))
        return multi_out(it, [A, B, Cm, D])

    def power_analyze(it, a):
        if len(a) not in (1, 2):
            err("power_analyze", "مدار لازم است")
        d = as_circuit("power_analyze", a[0])
        if len(a) == 2:
            mode = text("power_analyze", a[1], "mode")
            if mode not in ("structure", "sort", "ss",
                            "getSwitchStatus"):
                err("power_analyze", f"حالت ناشناخته: {mode}")
        A, B, Cm, D = state_space(d)
        w, Z, I, Vc = phasor(d)
        xss = np.array([[I], [Vc]], dtype=complex)
        # Hlin: y = R*i per unit source voltage at f
        Hlin = np.array([[num(d, "R") / Z]],
                        dtype=complex)
        sps = {"Type": "spsAnalysis",
               "circuit": d["Name"],
               "states": CellArray(
                   [["Il_L", "Uc_C"]]),
               "inputs": CellArray([["U_Vs"]]),
               "outputs": CellArray([["y_R"]]),
               "A": A, "B": B, "C": Cm, "D": D,
               "x0": np.asarray(d["X0"], dtype=float),
               "uss": sc(complex(num(d, "Vs"), 0.0)),
               "xss": xss,
               "yss": sc(num(d, "R") * I),
               "frequencies": sc(num(d, "Frequency")),
               "Hlin": Hlin}
        return struct(sps)

    def power_steadystate(it, a):
        if len(a) != 1:
            err("power_steadystate", "مدار لازم است")
        d = as_circuit("power_steadystate", a[0])
        R, L, C = check_rlc("power_steadystate", d)
        w, Z, I, Vc = phasor(d)
        return struct({
            "Type": "spsSteadyState",
            "Impedance": sc(Z), "Current": sc(I),
            "CapacitorVoltage": sc(Vc),
            "CurrentMagnitude": sc(abs(I)),
            "ResonantFrequency":
                sc(1.0 / (2 * math.pi * math.sqrt(L * C))),
            "QualityFactor":
                sc(math.sqrt(L / C) / R if R else math.inf),
            "Bandwidth": sc(R / L),
            "ActivePower": sc(R * abs(I) ** 2),
            "ReactivePower":
                sc(abs(I) ** 2 * (w * L - 1.0 / (w * C))),
            "PowerFactor": sc(R / abs(Z))})

    def power_init(it, a):
        if len(a) != 2:
            err("power_init", "مدار و x0 لازم است")
        d = dict(fields_of("power_init", a[0],
                           ("spsCircuit",)))
        x0 = vec("power_init", a[1], "x0")
        if x0.size != 2:
            err("power_init", "x0 دو حالت دارد")
        d["X0"] = x0.reshape(1, 2)
        return struct(d)

    def power_initstates(it, a):
        if len(a) != 1:
            err("power_initstates", "مدار لازم است")
        d = as_circuit("power_initstates", a[0])
        _, _, I, Vc = phasor(d)
        # steady initial values at t=0 (cosine reference)
        return np.array([[I.real, Vc.real]])

    def power_loadflow(it, a):
        if len(a) != 1:
            err("power_loadflow", "مدار لازم است")
        d = as_circuit("power_loadflow", a[0])
        V1 = num(d, "SlackVoltage")
        Z = complex(num(d, "LineR"), num(d, "LineX"))
        S = complex(num(d, "LoadP"), num(d, "LoadQ"))
        if V1 <= 0 or Z == 0:
            err("power_loadflow", "V1 مثبت و Z ناصفر باشد")
        # Newton on (vr, vi): V2*conj((V1-V2)/Z) = S
        x = np.array([V1, 0.0])

        def resid(x):
            V2 = complex(x[0], x[1])
            p = V2 * np.conj((V1 - V2) / Z) - S
            return np.array([p.real, p.imag])

        for _ in range(100):
            r = resid(x)
            if np.max(np.abs(r)) < 1e-14:
                break
            J = np.empty((2, 2))
            for j in range(2):
                h = 1e-7
                xp = x.copy(); xp[j] += h
                J[:, j] = (resid(xp) - r) / h
            try:
                x = x - np.linalg.solve(J, r)
            except np.linalg.LinAlgError:
                err("power_loadflow", "پخش بار واگرا شد")
        if np.max(np.abs(resid(x))) > 1e-10:
            err("power_loadflow", "پخش بار همگرا نشد")
        V2 = complex(x[0], x[1])
        I = (V1 - V2) / Z
        return struct({
            "Type": "spsLoadFlow", "V2": sc(V2),
            "VoltageMagnitude": sc(abs(V2)),
            "VoltageAngle": sc(math.atan2(V2.imag,
                                          V2.real)),
            "LineCurrent": sc(I),
            "ActiveLoss": sc(Z.real * abs(I) ** 2),
            "ReactiveLoss": sc(Z.imag * abs(I) ** 2),
            "SlackPower": sc(V1 * np.conj(I))})

    def power_report(it, a):
        if len(a) != 1:
            err("power_report", "مدار لازم است")
        d = as_circuit("power_report", a[0])
        ss = power_steadystate(it, [a[0]]).data[0][0]
        return struct({
            "Type": "spsReport", "circuit": d["Name"],
            "ResonantFrequency": ss["ResonantFrequency"],
            "CurrentMagnitude": ss["CurrentMagnitude"],
            "ActivePower": ss["ActivePower"],
            "ReactivePower": ss["ReactivePower"],
            "PowerFactor": ss["PowerFactor"],
            "NumStates": sc(2.0)})

    def power_customize(it, a):
        if len(a) != 1:
            err("power_customize", "مدار لازم است")
        d = dict(fields_of("power_customize", a[0],
                           ("spsCircuit",)))
        d["Customized"] = sc(1.0)
        return struct(d)

    # ---------- line / cable / hysteresis ----------
    def line_struct():
        return {"Type": "lineData", "units": "metric",
                "frequency": sc(60.0),
                "groundResistivity": sc(100.0),
                "ResistancePerKm": sc(0.05),
                "GMR": sc(0.01), "Radius": sc(0.015),
                "Spacing": sc(5.0), "Height": sc(15.0)}

    def power_lineparam(it, a):
        if len(a) != 1:
            err("power_lineparam", "LDATA یا 'new' لازم است")
        if text_of(a[0]) is not None:
            if text("power_lineparam", a[0]) != "new":
                err("power_lineparam",
                    "فایل MAT خوانده نمی‌شود")
            return struct(line_struct())
        d = dict(fields_of("power_lineparam", a[0],
                           ("lineData",)))
        r_km = num(d, "ResistancePerKm")
        gmr, rad = num(d, "GMR"), num(d, "Radius")
        sp, h = num(d, "Spacing"), num(d, "Height")
        f = num(d, "frequency")
        if min(r_km, gmr, rad, sp, h, f) <= 0 \
                or 2 * h <= sp:
            err("power_lineparam", "هندسهٔ نامعتبر است")
        # Carson earth-return resistance, ohm/km
        r_earth = 9.8696e-4 * f
        R = np.full((3, 3), r_earth)
        np.fill_diagonal(R, r_km + r_earth)
        L = np.full((3, 3),
                    2e-4 * math.log(2 * h / sp))
        np.fill_diagonal(L, 2e-4 * math.log(2 * h / gmr))
        P = np.full((3, 3),
                    math.log(2 * h / sp) / (2 * math.pi
                                            * EPS0))
        np.fill_diagonal(
            P, math.log(2 * h / rad) / (2 * math.pi
                                        * EPS0))
        d["R"] = R
        d["L"] = L
        d["C"] = np.linalg.inv(P) * 1000.0  # F/km
        return struct(d)

    def power_cableparam(it, a):
        if len(a) != 1:
            err("power_cableparam", "CDATA یا 'new' لازم است")
        if text_of(a[0]) is not None:
            if text("power_cableparam", a[0]) != "new":
                err("power_cableparam",
                    "فایل MAT خوانده نمی‌شود")
            return struct({
                "Type": "cableData",
                "ConductorRadius": sc(0.01),
                "InsulationRadius": sc(0.02),
                "Resistivity": sc(1.68e-8),
                "RelativePermittivity": sc(2.3)})
        d = dict(fields_of("power_cableparam", a[0],
                           ("cableData",)))
        rc = num(d, "ConductorRadius")
        ri = num(d, "InsulationRadius")
        rho = num(d, "Resistivity")
        er = num(d, "RelativePermittivity")
        if rc <= 0 or ri <= rc or rho <= 0 or er <= 0:
            err("power_cableparam", "هندسهٔ نامعتبر است")
        ratio = math.log(ri / rc)
        d["R"] = sc(rho / (math.pi * rc ** 2) * 1000.0)
        d["L"] = sc(2e-7 * ratio * 1000.0)
        d["C"] = sc(2 * math.pi * EPS0 * er / ratio
                    * 1000.0)
        return struct(d)

    def power_hysteresis(it, a):
        if len(a) != 2:
            err("power_hysteresis", "i و phi لازم است")
        i = vec("power_hysteresis", a[0], "i")
        phi = vec("power_hysteresis", a[1], "phi")
        if i.size != phi.size or i.size < 2:
            err("power_hysteresis", "بردارهای هم‌اندازه لازم است")

        def interp(x, y, x0):
            for k in range(len(x) - 1):
                if (x[k] - x0) * (x[k + 1] - x0) <= 0 \
                        and x[k] != x[k + 1]:
                    t = (x0 - x[k]) / (x[k + 1] - x[k])
                    return y[k] + t * (y[k + 1] - y[k])
            return float("nan")

        return struct({
            "Type": "hysteresisData",
            "SaturationFlux": sc(np.max(np.abs(phi))),
            "Remanence": sc(interp(i, phi, 0.0)),
            "Coercivity": sc(interp(phi, i, 0.0)),
            "InitialSlope": sc((phi[1] - phi[0])
                               / (i[1] - i[0])),
            "LoopArea": sc(abs((getattr(np, "trapezoid", None) or np.trapz)(phi, i)))})

    # ---------- ee_* analysis ----------
    def harmonics(name, x, fs, f0, nh):
        if fs <= 0 or f0 <= 0 or nh < 1:
            err(name, "fs و f0 و nh مثبت باشند")
        n = np.arange(x.size)
        orders = np.arange(0, nh + 1, dtype=float)
        mags = np.empty(nh + 1)
        mags[0] = abs(np.mean(x))
        for k in range(1, nh + 1):
            g = np.sum(x * np.exp(-2j * np.pi * k * f0
                                  * n / fs))
            mags[k] = 2.0 * abs(g) / x.size
        return orders, mags

    def ee_get_harmonics(it, a):
        if len(a) not in (3, 4):
            err("ee_getHarmonics", "x و fs و f0 لازم است")
        x = vec("ee_getHarmonics", a[0], "x")
        fs = scalar("ee_getHarmonics", a[1], "fs")
        f0 = scalar("ee_getHarmonics", a[2], "f0")
        nh = int(scalar("ee_getHarmonics", a[3], "nh")) \
            if len(a) == 4 else 10
        orders, mags = harmonics("ee_getHarmonics",
                                 x, fs, f0, nh)
        return multi_out(it, [orders.reshape(1, -1),
                              mags.reshape(1, -1),
                              sc(f0)])

    def thd(name, orders, mags):
        if orders.size != mags.size:
            err(name, "orders و mags هم‌اندازه باشند")
        fund = mags[orders == 1]
        if fund.size != 1 or fund[0] <= 0:
            err(name, "هارمونیک اصلی مثبت لازم است")
        harm = mags[orders > 1]
        return 100.0 * math.sqrt(np.sum(harm ** 2)) \
            / fund[0]

    def ee_thd(it, a):
        if len(a) != 2:
            err("ee_calculateThdPercent",
                "orders و mags لازم است")
        return sc(thd("ee_calculateThdPercent",
                      vec("ee_calculateThdPercent", a[0]),
                      vec("ee_calculateThdPercent", a[1])))

    def ee_plot_harmonics(it, a):
        if len(a) not in (3, 4):
            err("ee_plotHarmonics", "x و fs و f0 لازم است")
        x = vec("ee_plotHarmonics", a[0], "x")
        fs = scalar("ee_plotHarmonics", a[1], "fs")
        f0 = scalar("ee_plotHarmonics", a[2], "f0")
        nh = int(scalar("ee_plotHarmonics", a[3], "nh")) \
            if len(a) == 4 else 10
        _, mags = harmonics("ee_plotHarmonics",
                            x, fs, f0, nh)
        if mags[1] <= 0:
            err("ee_plotHarmonics", "اصلی مثبت لازم است")
        # percent of fundamental; no figure is drawn
        return (100.0 * mags / mags[1]).reshape(1, -1)

    def ee_efficiency(it, a):
        if len(a) != 2:
            err("ee_getEfficiency", "pout و ploss لازم است")
        pout = scalar("ee_getEfficiency", a[0], "pout")
        ploss = scalar("ee_getEfficiency", a[1], "ploss")
        if pout < 0 or ploss < 0 or pout + ploss <= 0:
            err("ee_getEfficiency", "توان‌ها نامنفی باشند")
        return sc(100.0 * pout / (pout + ploss))

    def ee_loss_summary(it, a):
        if len(a) not in (1, 2):
            err("ee_getPowerLossSummary", "losses لازم است")
        losses = vec("ee_getPowerLossSummary", a[0],
                     "losses")
        dt = scalar("ee_getPowerLossSummary", a[1], "dt") \
            if len(a) == 2 else 1.0
        if dt <= 0 or np.any(losses < 0):
            err("ee_getPowerLossSummary",
                "dt مثبت و تلفات نامنفی باشند")
        return struct({
            "Type": "powerLossSummary",
            "Total": sc(np.sum(losses)),
            "Mean": sc(np.mean(losses)),
            "Max": sc(np.max(losses)),
            "RMS": sc(math.sqrt(np.mean(losses ** 2))),
            "Energy": sc(np.sum(losses) * dt)})

    def ee_loss_series(it, a):
        if len(a) not in (1, 2):
            err("ee_getPowerLossTimeSeries",
                "losses لازم است")
        losses = vec("ee_getPowerLossTimeSeries", a[0],
                     "losses")
        dt = scalar("ee_getPowerLossTimeSeries", a[1],
                    "dt") if len(a) == 2 else 1.0
        if dt <= 0 or np.any(losses < 0):
            err("ee_getPowerLossTimeSeries",
                "dt مثبت و تلفات نامنفی باشند")
        return (np.cumsum(losses) * dt).reshape(1, -1)

    def ee_cauer(it, a):
        if len(a) != 2:
            err("ee_getCauerFromFoster", "Rf و Cf لازم است")
        Rf = vec("ee_getCauerFromFoster", a[0], "Rf")
        Cf = vec("ee_getCauerFromFoster", a[1], "Cf")
        if Rf.size != Cf.size or np.any(Rf <= 0) \
                or np.any(Cf <= 0):
            err("ee_getCauerFromFoster",
                "Rf و Cf هم‌اندازه و مثبت باشند")
        # Z(s) = sum Rf/(1+s*Rf*Cf), descending coeffs
        nump = np.array([0.0])
        denp = np.array([1.0])
        for r, c in zip(Rf, Cf):
            denp = np.polymul(denp, np.array([c * r, 1.0]))
        for i, (r, c) in enumerate(zip(Rf, Cf)):
            term = np.array([1.0])
            for j, (r2, c2) in enumerate(zip(Rf, Cf)):
                if j != i:
                    term = np.polymul(
                        term, np.array([c2 * r2, 1.0]))
            term = r * term
            if term.size > nump.size:
                nump = np.pad(nump, (term.size - nump.size,
                                     0))
            else:
                term = np.pad(term, (nump.size - term.size,
                                     0))
            nump = nump + term
        # np.polymul uses descending coefficients; the
        # polynomials above are descending in s.
        Rc, Cc = [], []

        def trim(p):
            p = np.asarray(p, dtype=float)
            while p.size > 1 and abs(p[0]) < 1e-14:
                p = p[1:]
            return p

        n_, d_ = trim(nump), trim(denp)
        for _ in range(2 * Rf.size):
            # Y = d_/n_; C = lim Y/s at s=inf
            if d_.size - n_.size == 1:
                # shunt C: Y=d_/n_, C=lim Y/s; Z' keeps
                # numerator, denominator loses C*s*n_
                cval = d_[0] / n_[0]
                Cc.append(cval)
                d_ = trim(d_ - cval * np.append(n_, 0.0))
            elif d_.size == n_.size:
                # series R; remainder (n_-R*d_)/d_ then
                # alternates to a shunt extraction
                rval = n_[0] / d_[0]
                Rc.append(rval)
                n_ = trim(n_ - rval * d_)
                if n_.size == 1 and abs(n_[0]) < 1e-14:
                    break
            else:
                err("ee_getCauerFromFoster",
                    "تبدیل کائر واگرا شد")
        return multi_out(it, [
            np.array([Rc], dtype=float),
            np.array([Cc], dtype=float)])

    def pmsm_flux(name, a):
        if len(a) != 7:
            err(name, "PM و Ld و Lq و L0 و D و Q و X لازم است")
        PM, Ld, Lq, L0, id_, iq, th = (
            scalar(name, v) for v in a)
        if Ld <= 0 or Lq <= 0 or L0 < 0:
            err(name, "اندوکتانس‌ها مثبت باشند")
        psi_d = PM + Ld * id_
        psi_q = Lq * iq
        return PM, Ld, Lq, L0, id_, iq, th, psi_d, psi_q

    def ee_pmsm_flux(it, a):
        (PM, Ld, Lq, L0, id_, iq, th,
         psi_d, psi_q) = pmsm_flux(
            "ee_generateIdealPMSMfluxData", a)
        F = np.array([[
            psi_d * math.cos(th) - psi_q * math.sin(th),
            psi_d * math.cos(th - 2 * math.pi / 3)
            - psi_q * math.sin(th - 2 * math.pi / 3),
            psi_d * math.cos(th + 2 * math.pi / 3)
            - psi_q * math.sin(th + 2 * math.pi / 3)]])
        # torque per pole pair
        T = 1.5 * (psi_d * iq - psi_q * id_)
        return multi_out(it, [F, sc(T), sc(Ld), sc(Lq)])

    def ee_flux_derivs(it, a):
        (PM, Ld, Lq, L0, id_, iq, th,
         psi_d, psi_q) = pmsm_flux(
            "ee_calculateFluxPartialDerivatives", a)
        return np.array([[Ld, 0.0], [0.0, Lq]])

    def dvdt(name, a):
        if len(a) != 2:
            err(name, "v و dt لازم است")
        v = vec(name, a[0], "v")
        dt = scalar(name, a[1], "dt")
        if v.size < 2 or dt <= 0:
            err(name, "v دست‌کم دو نمونه و dt مثبت باشد")
        return np.diff(v) / dt

    def ee_dvdt_summary(it, a):
        d = dvdt("ee_getNodeDvDtSummary", a)
        return struct({
            "Type": "dvDtSummary",
            "MaxAbs": sc(np.max(np.abs(d))),
            "RMS": sc(math.sqrt(np.mean(d ** 2))),
            "MeanAbs": sc(np.mean(np.abs(d)))})

    def ee_dvdt_series(it, a):
        return dvdt("ee_getNodeDvDtTimeSeries", a) \
            .reshape(1, -1)

    def ee_bom(it, a):
        if len(a) != 1:
            err("ee_getBillOfMaterials", "مدار لازم است")
        d = as_circuit("ee_getBillOfMaterials", a[0])
        return struct({
            "Type": "billOfMaterials",
            "circuit": d["Name"],
            "Resistors": sc(1.0), "Inductors": sc(1.0),
            "Capacitors": sc(1.0),
            "VoltageSources": sc(1.0),
            "Total": sc(4.0)})

    def ee_comtrade(it, a):
        if len(a) != 1:
            err("ee_comtradeDataset", "ماتریس داده لازم است")
        if text_of(a[0]) is not None:
            err("ee_comtradeDataset",
                "فایل COMTRADE خوانده نمی‌شود")
        m = np.asarray(as_array(a[0]), dtype=float)
        if m.ndim != 2 or m.shape[0] < 2 \
                or m.shape[1] < 2 \
                or not np.all(np.isfinite(m)):
            err("ee_comtradeDataset",
                "ماتریس [t, کانال‌ها] لازم است")
        dt = np.diff(m[:, 0])
        if np.any(dt <= 0):
            err("ee_comtradeDataset", "زمان صعودی باشد")
        return struct({
            "Type": "comtradeDataset",
            "NumSamples": sc(float(m.shape[0])),
            "NumChannels": sc(float(m.shape[1] - 1)),
            "Duration": sc(m[-1, 0] - m[0, 0]),
            "SampleRate": sc(1.0 / np.median(dt)),
            "ChannelMeans":
                np.mean(m[:, 1:], axis=0).reshape(1, -1)})

    def ee_import_device(it, a):
        if a and text_of(a[0]) is not None \
                and text_of(a[0]).lower().endswith(".xml"):
            err("ee_importDeviceParameters",
                "فایل XML خوانده نمی‌شود")
        vals = {"Ron": 0.0, "Vf": 0.0, "Eon": 0.0,
                "Eoff": 0.0}
        for k, v in pairs("ee_importDeviceParameters",
                          list(a)).items():
            if k not in vals:
                err("ee_importDeviceParameters",
                    f"ویژگی ناشناخته: {k}")
            vals[k] = scalar("ee_importDeviceParameters",
                             v, k)
            if vals[k] < 0:
                err("ee_importDeviceParameters",
                    f"{k} نامنفی باشد")
        return struct({"Type": "deviceParameters",
                       **{k: sc(v)
                          for k, v in vals.items()}})

    DESC = {}
    EX = {}

    def reg(name, fn, desc, ex, arity=(-1, 1)):
        DESC[name] = desc
        EX[name] = ex
        return fn, arity

    FNS = {}
    FNS["power_new"] = reg(
        "power_new", power_new,
        "مدار سری RLC شبیه‌سازی‌شده با R و L و C و Vs.",
        "c=power_new('sys','R',2,'L',0.01,'C',1e-4);"
        " s=c.R;", (-1, 1))
    FNS["power_analyze"] = reg(
        "power_analyze", power_analyze,
        "ساختار sps با A و B و C و D و xss و Hlin.",
        "c=power_new(); sps=power_analyze(c,'structure');"
        " s=sps.A(1,1);", (-1, 1))
    FNS["power_statespace"] = reg(
        "power_statespace", power_statespace,
        "[A,B,C,D] فضای حالت دقیق مدار سری RLC.",
        "c=power_new('sys','R',2,'L',0.5,'C',0.25);"
        " [A,B,Cm,D]=power_statespace(c); s=A(1,1);",
        (1, 4))
    FNS["power_steadystate"] = reg(
        "power_steadystate", power_steadystate,
        "فازور ماندگار و تشدید و ضریب کیفیت مدار RLC.",
        "c=power_new(); ss=power_steadystate(c);"
        " s=ss.ResonantFrequency;", (1, 1))
    FNS["power_init"] = reg(
        "power_init", power_init,
        "نشاندن حالت‌های آغازین x0 مدار.",
        "c=power_init(power_new(),[1 2]); s=c.X0(2);",
        (2, 1))
    FNS["power_initstates"] = reg(
        "power_initstates", power_initstates,
        "حالت‌های آغازین ماندگار در t=0.",
        "c=power_new(); x0=power_initstates(c);"
        " s=numel(x0);", (1, 1))
    FNS["power_loadflow"] = reg(
        "power_loadflow", power_loadflow,
        "پخش بار نیوتنی دوباسه با SlackVoltage و LoadP/Q.",
        "c=power_new(); lf=power_loadflow(c);"
        " s=lf.VoltageMagnitude;", (1, 1))
    FNS["power_report"] = reg(
        "power_report", power_report,
        "گزارش ماندگار مدار: تشدید و توان و ضریب توان.",
        "c=power_new(); r=power_report(c);"
        " s=r.PowerFactor;", (1, 1))
    FNS["power_customize"] = reg(
        "power_customize", power_customize,
        "آماده‌سازی مدار برای سفارشی‌سازی (پرچم).",
        "c=power_customize(power_new());"
        " s=c.Customized;", (1, 1))
    FNS["power_lineparam"] = reg(
        "power_lineparam", power_lineparam,
        "RLC خط هوایی سه‌فاز بر کیلومتر از هندسه.",
        "ld=power_lineparam(power_lineparam('new'));"
        " s=ld.R(1,1);", (1, 1))
    FNS["power_cableparam"] = reg(
        "power_cableparam", power_cableparam,
        "RLC کابل هم‌محور بر کیلومتر از شعاع‌ها.",
        "cd=power_cableparam(power_cableparam('new'));"
        " s=cd.R;", (1, 1))
    FNS["power_hysteresis"] = reg(
        "power_hysteresis", power_hysteresis,
        "پسماند و وادارندگی و اشباع از منحنی i-phi.",
        "h=power_hysteresis([-2 -1 0 1 2],"
        "[-1 -0.8 0.2 0.9 1]); s=h.SaturationFlux;",
        (2, 1))
    FNS["ee_getHarmonics"] = reg(
        "ee_getHarmonics", ee_get_harmonics,
        "[orders,mags,f0] هارمونیک گورتسل سیگنال.",
        "x=sin(2*pi*50*(0:599)/30000);"
        " [o,m,f]=ee_getHarmonics(x,30000,50,5); s=m(2);",
        (-1, 3))
    FNS["ee_calculateThdPercent"] = reg(
        "ee_calculateThdPercent", ee_thd,
        "THD درصد از orders و magnitudes.",
        "s=ee_calculateThdPercent([1 3 5],[10 1 0.5]);",
        (2, 1))
    FNS["ee_plotHarmonics"] = reg(
        "ee_plotHarmonics", ee_plot_harmonics,
        "درصد هارمونیک نسبت به اصلی؛ نمودار کشیده نمی‌شود.",
        "x=sin(2*pi*50*(0:599)/30000);"
        " p=ee_plotHarmonics(x,30000,50,5); s=p(2);",
        (-1, 1))
    FNS["ee_getEfficiency"] = reg(
        "ee_getEfficiency", ee_efficiency,
        "بازده درصد از توان خروجی و تلفات.",
        "s=ee_getEfficiency(90,10);", (2, 1))
    FNS["ee_getPowerLossSummary"] = reg(
        "ee_getPowerLossSummary", ee_loss_summary,
        "خلاصهٔ تلفات: جمع و میانگین و انرژی.",
        "r=ee_getPowerLossSummary([1 2 3],0.1);"
        " s=r.Energy;", (-1, 1))
    FNS["ee_getPowerLossTimeSeries"] = reg(
        "ee_getPowerLossTimeSeries", ee_loss_series,
        "انرژی تلفات انباشته از سری تلفات.",
        "e=ee_getPowerLossTimeSeries([1 2 3],0.1);"
        " s=e(3);", (-1, 1))
    FNS["ee_getCauerFromFoster"] = reg(
        "ee_getCauerFromFoster", ee_cauer,
        "[Rc,Cc] نردبان کائر هم‌ارز حرارتی فاستر.",
        "[Rc,Cc]=ee_getCauerFromFoster([1 2],[0.1 0.2]);"
        " s=sum(Rc);", (2, 2))
    FNS["ee_generateIdealPMSMfluxData"] = reg(
        "ee_generateIdealPMSMfluxData", ee_pmsm_flux,
        "[F,T,dFdD,dFdQ] شار فازی و گشتاور PMSM ایده‌آل.",
        "[F,T]=ee_generateIdealPMSMfluxData"
        "(0.1,2e-4,3e-4,1e-4,10,5,0.3); s=T;", (7, 4))
    FNS["ee_calculateFluxPartialDerivatives"] = reg(
        "ee_calculateFluxPartialDerivatives",
        ee_flux_derivs,
        "مشتق‌های جزئی شار dq: diag(Ld,Lq).",
        "J=ee_calculateFluxPartialDerivatives"
        "(0.1,2e-4,3e-4,1e-4,10,5,0.3); s=J(1,1);",
        (7, 1))
    FNS["ee_getNodeDvDtSummary"] = reg(
        "ee_getNodeDvDtSummary", ee_dvdt_summary,
        "خلاصهٔ dv/dt گره: بیشینه و RMS.",
        "r=ee_getNodeDvDtSummary([0 1 3],0.5);"
        " s=r.MaxAbs;", (2, 1))
    FNS["ee_getNodeDvDtTimeSeries"] = reg(
        "ee_getNodeDvDtTimeSeries", ee_dvdt_series,
        "سری زمانی dv/dt گره.",
        "d=ee_getNodeDvDtTimeSeries([0 1 3],0.5);"
        " s=d(2);", (2, 1))
    FNS["ee_getBillOfMaterials"] = reg(
        "ee_getBillOfMaterials", ee_bom,
        "صورت مواد مدار شبیه‌سازی‌شده.",
        "b=ee_getBillOfMaterials(power_new());"
        " s=b.Total;", (1, 1))
    FNS["ee_comtradeDataset"] = reg(
        "ee_comtradeDataset", ee_comtrade,
        "خلاصهٔ ماتریس COMTRADE [t, کانال‌ها].",
        "d=ee_comtradeDataset([0 1;0.001 2;0.002 3]);"
        " s=d.SampleRate;", (1, 1))
    FNS["ee_importDeviceParameters"] = reg(
        "ee_importDeviceParameters", ee_import_device,
        "پارامتر نیمه‌هادی از نام-مقدار؛ XML خوانده نمی‌شود.",
        "p=ee_importDeviceParameters('Ron',0.01,'Vf',0.7);"
        " s=p.Ron;", (-1, 1))

    out = {}
    for nm, (fn, arity) in FNS.items():
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (fn, help_text, arity, cat)
    return out
