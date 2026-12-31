"""Plan-2 step 333 (Lane 1): control defects D1-D13 from
fuzz330-fa.md (3122 mismatches / 36465 elements after
ext_fuzz330).  Every form already exact delegates to the
captured original; witnesses are scipy.signal, closed forms
and the documented MathWorks contracts, checked in
test_compat333.py.

D1  System algebra: + - * / ^ and unary -/+ on system structs
    (minimal mr.py hook), inv(sys), tf('s')/tf('z',Ts)/
    zpk('s'), name-value pairs (InputDelay, Variable 'z^-1',
    Ts, ...), improper tf, Ts=-1 unspecified discrete.
D2  MIMO: dcgain/size/isstable/sigma read A/B/C/D and cell tf;
    blkdiag/stack accept systems; step/impulse/lsim/bode
    carry every channel.
D3  Discrete-time step/impulse/initial/lsim follow the
    difference equation (impulse is the documented unit-area
    pulse of height 1/Ts); default grid steps by Ts.
D4  Scalar Tfinal forms; [y,t,x] state trajectory for ss
    step/impulse (lsim already had it); negative time is zero
    before the event.  REJECTED in part: a third (state)
    output of lsim(tf(...)) is not documented -- MathWorks
    gives x only "when sys is a state-space model", so the
    existing rejection stands.
D5  bode/nyquist/nichols/margin evaluate discrete systems on
    z=exp(jwTs) up to Nyquist pi/Ts.
D6  Phase is continuous from low frequency (dense internal
    scan), so sparse user frequencies and margin no longer
    wrap by 360 degrees.
D7  bandwidth(sys,dbdrop) honoured; getPeakGain(sys,tol,fband)
    (and the catalogue's (sys,fband)); evalfr at Inf is the
    leading-coefficient limit; dcgain(frd) reads w=0.
D8  System forms lqr(sys,Q,R), lqg(sys,QXU,QWV),
    kalman(sys,Qn,Rn), estim(sys,L[,sensors,known]) with the
    documented estimator I/O ([yhat;xhat] outputs).  The
    scratch estim expectation (output xhat only) contradicts
    the documented estim contract and is rejected.
D9  Discrete pid(Kp,Ki,Kd,Tf,Ts) with IFormula/DFormula
    (ForwardEuler/BackwardEuler/Trapezoidal); pidtune returns
    a pid object piddata recognises (Kd was already nonzero).
D10 pade(sys,N) replaces the delays of sys; c2d/step/impulse
    accept the step-330 options objects.  REJECTED in part:
    pade of a delay-free system is the system itself, not a
    Pade numerator -- MathWorks: pade "replaces all delays
    in sys".
D11 stepinfo peak/overshoot refined off the time grid;
    stepinfo(y,t,yfinal[,yinit]) form.  REJECTED in part:
    PeakTime=Inf for a monotone system contradicts the
    documented examples (finite PeakTime, Peak below the
    steady state); the finite grid peak stands, refined.
D12 gensig square is 0 then 1 (unit amplitude, baseline 0,
    u(1)=0; 2*u-1 switches -1/1) and pulse fires once per
    period.  The catalogue's u(1)=1 square claim is rejected
    against the documented contract.
D13 pole/zero/tzero/dcgain/order/isproper reject non-system
    input (pole(1) errors); documented matrix forms of
    isstable/damp/bandwidth are preserved.

No new builtin names.  mr.py gains only the operator hook
(_SYS_BINOP_HOOK/_SYS_UNOP_HOOK) so struct system algebra
can live here; with this module absent the hook is None and
struct operators error exactly as before.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    expm = H["lazy_attr"]("scipy.linalg", "expm")

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def delegate(name, it, a):
        return ORIG[name](it, list(a))

    def nout(it):
        return it._nout_stack[-1] if getattr(
            it, "_nout_stack", None) else 1

    # ---------- value helpers ----------
    def arr(v):
        if text_of(v) is not None:
            return None
        try:
            a = H["as_array"](v)
        except EvalError:
            return None
        return a if isinstance(a, np.ndarray) else None

    def mat(name, v):
        a = arr(v)
        if a is None or a.ndim != 2 or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(name, "ماتریس حقیقی متناهی می‌خواهد")
        return a.astype(float)

    def scalar(v):
        a = arr(v)
        if a is None or a.size != 1 or np.iscomplexobj(a):
            return None
        return float(np.real(a.ravel()[0]))

    def text(v):
        t = text_of(v)
        return t if isinstance(t, str) else None

    def col(v):
        a = np.asarray(v)
        if not np.iscomplexobj(a):
            a = a.astype(float)
        return a.reshape(-1, 1)

    def sc(x):
        return np.array([[float(x)]])

    # ---------- system representation ----------
    SYS_KEYS = ("Numerator", "A", "ResponseData", "Z", "Kp")

    def fields(v):
        if isinstance(v, StructArray) and v.size == 1:
            return v.data[0][0]
        return None

    def is_sys(v):
        d = fields(v)
        return d is not None and any(k in d for k in SYS_KEYS) \
            and ("Ts" in d or "Numerator" in d)

    def is_options(v, kind=None):
        d = fields(v)
        if d is None:
            return False
        if kind == "c2d":
            return "Method" in d and "PrewarpFrequency" in d
        if kind == "step":
            return "StepAmplitude" in d
        if kind == "impulse":
            return "InputOffset" in d and "StepAmplitude" not in d
        return False

    def ts_of(d):
        if "Ts" in d:
            t = scalar(d["Ts"])
            return 0.0 if t is None else t
        return 0.0

    def delay_of(d):
        """Total input+output delay in seconds (discrete sample
        delays converted by Ts, Ts=-1 counts as 1)."""
        ts = ts_of(d)
        unit = abs(ts) if ts != 0 else 1.0
        tot = 0.0
        for k in ("InputDelay", "OutputDelay", "ioDelay"):
            if k in d:
                a = arr(d[k])
                if a is not None and a.size:
                    # discrete delays are stored in samples in
                    # the ioDelay matrix; scalar InputDelay of a
                    # discrete model is also in samples
                    tot += float(np.max(np.abs(a))) * \
                        (unit if ts != 0 else 1.0)
        return tot

    def delay_samples(d):
        ts = ts_of(d)
        if ts == 0:
            return 0
        return int(round(delay_of(d) / abs(ts))) if ts != -1 \
            else int(round(delay_of(d)))

    def trim(p):
        p = np.asarray(p, dtype=float).ravel()
        nz = np.nonzero(np.abs(p) > 0)[0]
        if len(nz) == 0:
            return np.array([0.0])
        return p[nz[0]:]

    def poly_of(name, v):
        a = arr(v)
        if a is None or a.ndim != 2 or min(a.shape) != 1 \
                or a.size == 0 or np.iscomplexobj(a) \
                or not np.all(np.isfinite(a)):
            err(name, "بردار ضرایب چندجمله‌ای حقیقی می‌خواهد")
        return trim(a.ravel().astype(float))

    def padd(p, q):
        n = max(len(p), len(q))
        return (np.r_[np.zeros(n - len(p)), p]
                + np.r_[np.zeros(n - len(q)), q])

    def make_struct(d):
        keys = list(d.keys())
        return StructArray(keys, [[dict(d)]])

    def ss_numden(A, B, C, D):
        """SISO numerator/denominator of (A,B,C,D) by
        Faddeev-LeVerrier (same route as mr.py _sys83)."""
        n = A.shape[0]
        if n == 0:
            return np.array([D[0, 0]]), np.array([1.0])
        Mk = np.eye(n)
        coeffs = [1.0]
        adj = [Mk.copy()]
        for k in range(1, n + 1):
            AM = A @ Mk
            ck = -np.trace(AM) / k
            coeffs.append(ck)
            Mk = AM + ck * np.eye(n)
            if k < n:
                adj.append(Mk.copy())
        den = np.array(coeffs)
        num = D[0, 0] * den.copy()
        for k in range(n):
            num[k + 1] += float(np.real((C @ adj[k] @ B)[0, 0]))
        return trim(num), trim(den)

    def make_tf(num, den, ts, extra=None):
        d = {"Numerator": np.asarray(num, float).reshape(1, -1),
             "Denominator": np.asarray(den, float).reshape(1, -1),
             "Ts": sc(ts)}
        if extra:
            d.update(extra)
        return make_struct(d)

    def make_ss(A, B, C, D, ts, extra=None):
        A = np.asarray(A, float)
        B = np.asarray(B, float)
        C = np.asarray(C, float)
        D = np.asarray(D, float)
        d = {"A": A, "B": B, "C": C, "D": D, "Ts": sc(ts)}
        if B.shape[1] == 1 and C.shape[0] == 1:
            num, den = ss_numden(A, B, C, D)
            d["Numerator"] = num.reshape(1, -1)
            d["Denominator"] = den.reshape(1, -1)
        if extra:
            d.update(extra)
        return make_struct(d)

    def copy_sys(v, **updates):
        d = dict(fields(v))
        d.update(updates)
        return make_struct(d)

    def extra_fields(d, drop=()):
        keep = ("InputDelay", "OutputDelay", "ioDelay",
                "Variable", "TimeUnit", "InputName",
                "OutputName", "Name")
        return {k: d[k] for k in keep if k in d and k not in drop}

    def tf_siso(name, v):
        """(num, den, ts, delay) of a SISO system."""
        d = fields(v)
        if d is None or not is_sys(v):
            err(name, "سامانهٔ دینامیکی می‌خواهد")
        if "Numerator" in d and not isinstance(
                d["Numerator"], CellArray):
            return (poly_of(name, d["Numerator"]),
                    poly_of(name, d["Denominator"]),
                    ts_of(d), delay_of(d))
        A, B, C, D, ts, _ = sys_ss(name, v)
        if B.shape[1] != 1 or C.shape[0] != 1:
            err(name, "سامانهٔ SISO می‌خواهد")
        num, den = ss_numden(A, B, C, D)
        return num, den, ts, delay_of(d)

    def realisation(num, den):
        """Controllable canonical form; improper is an error
        here (no finite state space)."""
        num = trim(num)
        den = trim(den)
        n = len(den) - 1
        if len(num) - 1 > n:
            raise EvalError("improper")
        if n == 0:
            return (np.zeros((0, 0)), np.zeros((0, 1)),
                    np.zeros((1, 0)),
                    np.array([[num[0] / den[0]]]))
        a = den / den[0]
        b = np.zeros(n + 1)
        b[n + 1 - len(num):] = num / den[0]
        A = np.zeros((n, n))
        A[0, :] = -a[1:]
        if n > 1:
            A[1:, :-1] = np.eye(n - 1)
        B = np.zeros((n, 1))
        B[0, 0] = 1.0
        C = (b[1:] - b[0] * a[1:]).reshape(1, -1)
        return A, B, C, np.array([[b[0]]])

    def sys_ss(name, v):
        """(A,B,C,D,ts,is_ss_form) for any proper system."""
        d = fields(v)
        if d is None or not is_sys(v):
            err(name, "سامانهٔ دینامیکی می‌خواهد")
        ts = ts_of(d)
        if "A" in d:
            return (mat(name, d["A"]), mat(name, d["B"]),
                    mat(name, d["C"]), mat(name, d["D"]),
                    ts, True)
        if "Numerator" in d and isinstance(
                d["Numerator"], CellArray):
            nums, dens = d["Numerator"], d["Denominator"]
            ny, nu = nums.shape
            blocks = []
            total = 0
            for i in range(ny):
                for j in range(nu):
                    num = poly_of(name, nums.data[i][j])
                    den = poly_of(name, dens.data[i][j])
                    try:
                        blocks.append(realisation(num, den))
                    except EvalError:
                        err(name, "سامانهٔ ناسره (improper) "
                                  "فضای حالت ندارد")
                    total += blocks[-1][0].shape[0]
            A = np.zeros((total, total))
            B = np.zeros((total, nu))
            C = np.zeros((ny, total))
            D = np.zeros((ny, nu))
            off = 0
            k = 0
            for i in range(ny):
                for j in range(nu):
                    a, b, c, dd = blocks[k]
                    k += 1
                    n = a.shape[0]
                    A[off:off + n, off:off + n] = a
                    B[off:off + n, j:j + 1] = b
                    C[i:i + 1, off:off + n] = c
                    D[i, j] = dd[0, 0]
                    off += n
            return A, B, C, D, ts, False
        if "Numerator" in d:
            num = poly_of(name, d["Numerator"])
            den = poly_of(name, d["Denominator"])
            try:
                A, B, C, D = realisation(num, den)
            except EvalError:
                err(name, "سامانهٔ ناسره (improper) فضای حالت "
                          "ندارد")
            return A, B, C, D, ts, False
        err(name, "سامانهٔ tf/ss/zpk می‌خواهد")

    def io_size(name, v):
        d = fields(v)
        if d is not None and "Numerator" in d and isinstance(
                d["Numerator"], CellArray):
            return d["Numerator"].shape
        if d is not None and "ResponseData" in d:
            a = arr(d["ResponseData"])
            return (1, 1) if a is None else (a.shape[0], 1) \
                if a.ndim == 2 else (1, 1)
        A, B, C, D, ts, _ = sys_ss(name, v)
        return C.shape[0], B.shape[1]

    def poles_of(name, v):
        d = fields(v)
        if d is not None and "A" in d:
            A = mat(name, d["A"])
            return np.linalg.eigvals(A) if A.size else \
                np.array([], dtype=complex)
        if d is not None and "P" in d:
            a = arr(d["P"])
            return a.ravel().astype(complex) if a is not None \
                else np.array([], dtype=complex)
        if d is not None and "Numerator" in d and isinstance(
                d["Numerator"], CellArray):
            out = []
            dens = d["Denominator"]
            for row in dens.data:
                for cell in row:
                    den = poly_of(name, cell)
                    if len(den) > 1:
                        out.extend(np.roots(den))
            return np.array(out, dtype=complex)
        num, den, ts, _ = tf_siso(name, v)
        return np.roots(den) if len(den) > 1 else \
            np.array([], dtype=complex)

    def zeros_of(name, v):
        d = fields(v)
        if d is not None and "Z" in d:
            a = arr(d["Z"])
            return a.ravel().astype(complex) if a is not None \
                else np.array([], dtype=complex)
        num, den, ts, _ = tf_siso(name, v)
        return np.roots(num) if len(num) > 1 else \
            np.array([], dtype=complex)

    def check_ts(name, ts):
        if ts < 0 and ts != -1:
            err(name, "Ts یا 0 (پیوسته) یا مثبت یا ‎-1‎ "
                      "(گسستهٔ نامشخص) است")
        return ts

    def merge_ts(name, t1, t2):
        if (t1 == 0) != (t2 == 0):
            err(name, "سامانهٔ پیوسته و گسسته با هم ترکیب "
                      "نمی‌شوند")
        if t1 == -1:
            return t2
        if t2 == -1:
            return t1
        if t1 != t2:
            err(name, "زمان نمونه‌برداری دو سامانه یکی نیست")
        return t1

    NV_KEYS = {"inputdelay": "InputDelay",
               "outputdelay": "OutputDelay",
               "iodelay": "ioDelay", "variable": "Variable",
               "ts": "Ts", "timeunit": "TimeUnit",
               "inputname": "InputName",
               "outputname": "OutputName", "name": "Name",
               "iformula": "IFormula", "dformula": "DFormula"}

    def parse_nv(name, args, i):
        """Name-value pairs from args[i:]; returns dict."""
        out = {}
        while i < len(args):
            t = text(args[i])
            if t is None or t.lower() not in NV_KEYS \
                    or i + 1 >= len(args):
                err(name, f"جفت نام-مقدار نامعتبر: {t!r}")
            key = NV_KEYS[t.lower()]
            val = args[i + 1]
            if key in ("InputDelay", "OutputDelay", "Ts"):
                s = scalar(val)
                if s is None:
                    err(name, f"{key} عدد می‌خواهد")
                out[key] = sc(s)
            elif key in ("Variable", "TimeUnit", "IFormula",
                         "DFormula", "Name"):
                s = text(val)
                if s is None:
                    err(name, f"{key} رشته می‌خواهد")
                out[key] = s
            else:
                out[key] = val
            i += 2
        return out

    # ---------- constructors (D1, D9) ----------
    def apply_variable(name, num, den, nv):
        var = nv.get("Variable")
        if var is None:
            return num, den
        if var.lower() in ("z^-1", "q^-1"):
            # coefficients in descending powers of z^-1: pad
            # the shorter with trailing zeros; the sequence is
            # then the z-polynomial of the same ratio
            n = max(len(num), len(den))
            num = np.r_[num, np.zeros(n - len(num))]
            den = np.r_[den, np.zeros(n - len(den))]
        elif var.lower() not in ("s", "p", "z", "q"):
            err(name, f"Variable نامعتبر: {var!r}")
        return num, den

    def tf_fn(it, a):
        if not a:
            return delegate("tf", it, a)
        t0 = text(a[0])
        if t0 is not None:
            var = t0.lower()
            if var in ("s", "p"):
                nv = parse_nv("tf", a, 1)
                return make_tf([1, 0], [1], 0.0,
                               {**nv, "Variable": var})
            if var in ("z", "q"):
                ts, i = -1.0, 1
                if len(a) > 1 and scalar(a[1]) is not None:
                    ts, i = scalar(a[1]), 2
                nv = parse_nv("tf", a, i)
                if "Ts" in nv:
                    ts = float(nv.pop("Ts")[0, 0])
                return make_tf([1, 0], [1], check_ts("tf", ts),
                               {**nv, "Variable": var})
            err("tf", f"متغیر نامعتبر: {t0!r} ('s' یا 'z')")
        if is_sys(a[0]) and len(a) == 1:
            d = fields(a[0])
            if "Numerator" in d and not isinstance(
                    d["Numerator"], CellArray):
                return a[0]
            A, B, C, D, ts, _ = sys_ss("tf", a[0])
            ny, nu = C.shape[0], B.shape[1]
            if ny == 1 and nu == 1:
                num, den = ss_numden(A, B, C, D)
                return make_tf(num, den, ts, extra_fields(d))
            nums, dens = [], []
            for i in range(ny):
                nrow, drow = [], []
                for j in range(nu):
                    num, den = ss_numden(
                        A, B[:, j:j + 1], C[i:i + 1, :],
                        D[i:i + 1, j:j + 1])
                    nrow.append(num.reshape(1, -1))
                    drow.append(den.reshape(1, -1))
                nums.append(nrow)
                dens.append(drow)
            return make_struct(
                {"Numerator": CellArray(nums),
                 "Denominator": CellArray(dens), "Ts": sc(ts),
                 **extra_fields(d)})
        if isinstance(a[0], CellArray) and len(a) >= 2 \
                and isinstance(a[1], CellArray):
            nums, dens = a[0], a[1]
            if nums.shape != dens.shape:
                err("tf", "سلول صورت و مخرج هم‌اندازه‌اند")
            for row in nums.data:
                for c in row:
                    poly_of("tf", c)
            for row in dens.data:
                for c in row:
                    poly_of("tf", c)
            ts, i = 0.0, 2
            if len(a) > 2 and scalar(a[2]) is not None:
                ts, i = scalar(a[2]), 3
            nv = parse_nv("tf", a, i)
            if "Ts" in nv:
                ts = float(nv.pop("Ts")[0, 0])
            return make_struct(
                {"Numerator": nums, "Denominator": dens,
                 "Ts": sc(check_ts("tf", ts)), **nv})
        if len(a) >= 2 and arr(a[0]) is not None \
                and arr(a[1]) is not None:
            num = poly_of("tf", a[0])
            den = poly_of("tf", a[1])
            if np.all(den == 0):
                err("tf", "مخرج صفر نمی‌شود")
            ts, i = 0.0, 2
            if len(a) > 2 and scalar(a[2]) is not None:
                ts, i = scalar(a[2]), 3
            nv = parse_nv("tf", a, i)
            if "Ts" in nv:
                ts = float(nv.pop("Ts")[0, 0])
            num, den = apply_variable("tf", num, den, nv)
            # improper tf is documented and allowed
            return make_tf(num, den, check_ts("tf", ts), nv)
        return delegate("tf", it, a)

    def zpk_fn(it, a):
        if not a:
            return delegate("zpk", it, a)
        t0 = text(a[0])
        if t0 is not None:
            var = t0.lower()
            if var in ("s", "p"):
                nv = parse_nv("zpk", a, 1)
                return make_struct(
                    {"Z": np.empty((0, 1)),
                     "P": np.empty((0, 1)), "K": sc(1),
                     "Numerator": np.array([[1.0, 0.0]]),
                     "Denominator": np.array([[1.0]]),
                     "Ts": sc(0.0), **nv, "Variable": var})
            if var in ("z", "q"):
                ts, i = -1.0, 1
                if len(a) > 1 and scalar(a[1]) is not None:
                    ts, i = scalar(a[1]), 2
                nv = parse_nv("zpk", a, i)
                if "Ts" in nv:
                    ts = float(nv.pop("Ts")[0, 0])
                return make_struct(
                    {"Z": np.empty((0, 1)),
                     "P": np.empty((0, 1)), "K": sc(1),
                     "Numerator": np.array([[1.0, 0.0]]),
                     "Denominator": np.array([[1.0]]),
                     "Ts": sc(check_ts("zpk", ts)), **nv,
                     "Variable": var})
            err("zpk", f"متغیر نامعتبر: {t0!r} ('s' یا 'z')")
        if is_sys(a[0]) and len(a) == 1:
            num, den, ts, dl = tf_siso("zpk", a[0])
            z = np.roots(num) if len(num) > 1 else \
                np.array([], dtype=complex)
            p = np.roots(den) if len(den) > 1 else \
                np.array([], dtype=complex)
            k = num[0] / den[0]
            return make_struct(
                {"Z": col(z.real) if np.allclose(z.imag, 0)
                 else col(z),
                 "P": col(p.real) if np.allclose(p.imag, 0)
                 else col(p),
                 "K": sc(k), "Numerator": num.reshape(1, -1),
                 "Denominator": den.reshape(1, -1),
                 "Ts": sc(ts), **extra_fields(fields(a[0]))})
        if len(a) >= 3 and arr(a[0]) is not None:
            # zpk(z,p,k[,Ts][,NV]) -- delegate the plain form,
            # add name-value / Ts=-1 handling here
            if len(a) == 3 or (len(a) == 4
                               and scalar(a[3]) is not None
                               and scalar(a[3]) >= 0):
                return delegate("zpk", it, a)
            z = arr(a[0]).ravel()
            p = arr(a[1]).ravel()
            k = scalar(a[2])
            if k is None:
                err("zpk", "بهره k عدد می‌خواهد")
            ts, i = 0.0, 3
            if len(a) > 3 and scalar(a[3]) is not None:
                ts, i = scalar(a[3]), 4
            nv = parse_nv("zpk", a, i)
            if "Ts" in nv:
                ts = float(nv.pop("Ts")[0, 0])
            num = k * (np.poly(z) if z.size else np.array([1.0]))
            den = np.poly(p) if p.size else np.array([1.0])
            return make_struct(
                {"Z": col(z), "P": col(p), "K": sc(k),
                 "Numerator": np.real(num).reshape(1, -1),
                 "Denominator": np.real(den).reshape(1, -1),
                 "Ts": sc(check_ts("zpk", ts)), **nv})
        return delegate("zpk", it, a)

    def ss_fn(it, a):
        if is_sys(a[0]) if a else False:
            if len(a) == 1:
                A, B, C, D, ts, _ = sys_ss("ss", a[0])
                return make_ss(A, B, C, D, ts,
                               extra_fields(fields(a[0])))
            return delegate("ss", it, a)
        if len(a) >= 4 and all(arr(x) is not None for x in a[:4]):
            A, B, C, D = (mat("ss", x) for x in a[:4])
            if A.shape[0] != A.shape[1] \
                    or B.shape[0] != A.shape[0] \
                    or C.shape[1] != A.shape[0] \
                    or D.shape != (C.shape[0], B.shape[1]):
                # scalar-expansion forms stay with the original
                if not (len(a) > 4 or A.size == 1):
                    return delegate("ss", it, a)
                err("ss", "ابعاد A/B/C/D نمی‌خواند")
            ts, i = 0.0, 4
            if len(a) > 4 and scalar(a[4]) is not None:
                ts, i = scalar(a[4]), 5
            if i == 4 and len(a) == 4:
                return delegate("ss", it, a)
            nv = parse_nv("ss", a, i)
            if "Ts" in nv:
                ts = float(nv.pop("Ts")[0, 0])
            return make_ss(A, B, C, D, check_ts("ss", ts), nv)
        return delegate("ss", it, a)

    def pid_poly(kp, ki, kd, tf_, ts, iform, dform):
        """Numerator/denominator of the documented pid form.
        Continuous: Kp + Ki/s + Kd*s/(Tf*s+1).  Discrete:
        Kp + Ki*IF(z) + Kd/(Tf+DF(z)) with IF/DF per formula."""
        if ts == 0:
            # common denominator s*(Tf*s+1) (or s, or Tf*s+1)
            terms = [(np.array([kp]), np.array([1.0]))]
            if ki != 0:
                terms.append((np.array([ki]), np.array([1, 0.0])))
            if kd != 0:
                terms.append((np.array([kd, 0.0]),
                              np.array([tf_, 1.0])
                              if tf_ != 0 else np.array([1.0])))
        else:
            def formula(kind):
                if kind == "backwardeuler":
                    return np.array([ts, 0.0]), np.array([1, -1.0])
                if kind == "trapezoidal":
                    return (np.array([ts / 2, ts / 2]),
                            np.array([1, -1.0]))
                return np.array([ts]), np.array([1, -1.0])
            terms = [(np.array([kp]), np.array([1.0]))]
            if ki != 0:
                fn, fd = formula(iform)
                terms.append((ki * fn, fd))
            if kd != 0:
                fn, fd = formula(dform)
                # Kd/(Tf+DF) = Kd*fd / (Tf*fd + fn)
                terms.append((kd * fd, padd(tf_ * fd, fn)))
        num, den = terms[0]
        for tn, td in terms[1:]:
            num = padd(np.convolve(num, td),
                       np.convolve(tn, den))
            den = np.convolve(den, td)
        return trim(num), trim(den)

    def make_pid(kp, ki, kd, tf_, ts, iform="ForwardEuler",
                 dform="ForwardEuler", extra=None):
        num, den = pid_poly(kp, ki, kd, tf_, ts,
                            iform.lower(), dform.lower())
        d = {"Kp": sc(kp), "Ki": sc(ki), "Kd": sc(kd),
             "Tf": sc(tf_), "Ts": sc(ts),
             "Numerator": num.reshape(1, -1),
             "Denominator": den.reshape(1, -1)}
        if ts != 0:
            d["IFormula"] = iform
            d["DFormula"] = dform
        if extra:
            d.update(extra)
        return make_struct(d)

    def pid_fn(it, a):
        if not a or is_sys(a[0]):
            return delegate("pid", it, a)
        vals = []
        i = 0
        while i < len(a) and scalar(a[i]) is not None \
                and len(vals) < 5:
            vals.append(scalar(a[i]))
            i += 1
        if not vals:
            return delegate("pid", it, a)
        kp = vals[0]
        ki = vals[1] if len(vals) > 1 else 0.0
        kd = vals[2] if len(vals) > 2 else 0.0
        tf_ = vals[3] if len(vals) > 3 else 0.0
        ts = vals[4] if len(vals) > 4 else 0.0
        nv = parse_nv("pid", a, i) if i < len(a) else {}
        if "Ts" in nv:
            ts = float(nv.pop("Ts")[0, 0])
        iform = nv.pop("IFormula", "ForwardEuler")
        dform = nv.pop("DFormula", "ForwardEuler")
        for f in (iform, dform):
            if f.lower() not in ("forwardeuler",
                                 "backwardeuler",
                                 "trapezoidal"):
                err("pid", f"فرمول نامعتبر: {f!r}")
        if tf_ < 0:
            err("pid", "Tf منفی نمی‌شود")
        return make_pid(kp, ki, kd, tf_, check_ts("pid", ts),
                        iform, dform, nv)

    def pidtune_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("pidtune", it, a)
        # original tuning law (IMC/SIMC); ask it for the gains
        # form, then wrap as a pid object (D9)
        class _It:
            _nout_stack = [4]
            output = getattr(it, "output", [])
        got = ORIG["pidtune"](_It(), list(a))
        outs = list(got) if isinstance(got, tuple) else [got]
        kp, ki, kd, info = outs[:4]
        d = fields(info)
        tf_ = scalar(d["Tf"]) if d and "Tf" in d else 0.0
        ts = ts_of(fields(a[0]))
        extra = {k: d[k] for k in
                 ("Ti", "Td", "Lambda", "K", "Tau", "Theta",
                  "Type") if d and k in d}
        C = make_pid(float(np.asarray(kp).ravel()[0]),
                     float(np.asarray(ki).ravel()[0]),
                     float(np.asarray(kd).ravel()[0]),
                     tf_ or 0.0, ts, extra=extra)
        n = nout(it)
        if n <= 1:
            return C
        if n == 2:
            return multi_out(it, [C, info])
        return multi_out(it, [kp, ki, kd, info])

    def piddata_fn(it, a):
        if a and is_sys(a[0]):
            d = fields(a[0])
            if "Kp" in d and "Ki" in d:
                outs = [d["Kp"], d["Ki"], d["Kd"], d["Tf"]]
                if nout(it) >= 5:
                    outs.append(sc(ts_of(d)))
                return multi_out(it, outs)
            return delegate("piddata", it, a)
        return delegate("piddata", it, a)

    # ---------- algebra (D1) ----------
    def as_gain(v):
        """Static-gain matrix of a numeric operand, else None."""
        a = arr(v)
        if a is None or a.ndim != 2 or np.iscomplexobj(a):
            return None
        return a.astype(float)

    def sys_binop(op, lv, rv):
        """Operator hook for mr.py: returns None when neither
        operand is a system (struct error stands)."""
        ls, rs = is_sys(lv), is_sys(rv)
        if not ls and not rs:
            # delegate misses (lazy load order can place this
            # hook above side-preloaded setters; see the same
            # fix in ext_compat449)
            if PREV_SYS_BINOP is not None:
                return PREV_SYS_BINOP(op, lv, rv)
            return None
        if op in (".*", "./", ".^"):
            op = {"./": "/", ".*": "*", ".^": "^"}[op]
        if op not in ("+", "-", "*", "/", "\\", "^"):
            err("operator", f"عملگر {op} روی سامانه کار "
                            "نمی‌کند")
        # scalar / static gain operands
        if ls and not rs:
            g = as_gain(rv)
            if g is None:
                err("operator", "عملوند دوم سامانه یا عدد است")
            if op == "^":
                return sys_power(lv, g)
            if g.shape == (1, 1):
                k = float(g[0, 0])
                if op == "*":
                    return sys_scale(lv, k)
                if op == "/":
                    if k == 0:
                        err("operator", "تقسیم سامانه بر صفر")
                    return sys_scale(lv, 1.0 / k)
                if op in ("+", "-"):
                    return sys_add_gain(lv, k if op == "+" else -k)
                if op == "\\":
                    return sys_scale(sys_inv(lv), k)
            # matrix gain on the right: series with static gain
            if op == "*":
                return sys_series(lv, make_ss(
                    np.zeros((0, 0)), np.zeros((0, g.shape[1])),
                    np.zeros((g.shape[0], 0)), g,
                    ts_of(fields(lv))))
            err("operator", "این ترکیب سامانه و ماتریس "
                            "پشتیبانی نمی‌شود")
        if rs and not ls:
            g = as_gain(lv)
            if g is None:
                err("operator", "عملوند نخست سامانه یا عدد است")
            if g.shape == (1, 1):
                k = float(g[0, 0])
                if op == "*":
                    return sys_scale(rv, k)
                if op == "/":
                    return sys_scale(sys_inv(rv), k)
                if op in ("+", "-"):
                    base = rv if op == "+" else sys_scale(rv, -1)
                    return sys_add_gain(base, k)
                if op == "\\":
                    if k == 0:
                        err("operator", "تقسیم بر صفر")
                    return sys_scale(rv, 1.0 / k)
                if op == "^":
                    err("operator", "توان سامانه عدد صحیح است")
            if op == "*":
                return sys_series(make_ss(
                    np.zeros((0, 0)), np.zeros((0, g.shape[1])),
                    np.zeros((g.shape[0], 0)), g,
                    ts_of(fields(rv))), rv)
            err("operator", "این ترکیب ماتریس و سامانه "
                            "پشتیبانی نمی‌شود")
        # both systems
        if op == "^":
            err("operator", "توان سامانه عدد صحیح است")
        if op in ("+", "-"):
            return sys_parallel(lv, rv, 1.0 if op == "+" else -1.0)
        if op == "*":
            return sys_series(lv, rv)
        if op == "/":
            return sys_series(lv, sys_inv(rv))
        if op == "\\":
            return sys_series(sys_inv(lv), rv)
        if PREV_SYS_BINOP is not None:
            return PREV_SYS_BINOP(op, lv, rv)
        return None

    def sys_unop(op, v):
        if not is_sys(v):
            if PREV_SYS_UNOP is not None:
                return PREV_SYS_UNOP(op, v)
            return None
        if op == "-":
            return sys_scale(v, -1.0)
        if op == "+":
            return v
        if PREV_SYS_UNOP is not None:
            return PREV_SYS_UNOP(op, v)
        return None

    def _siso_pair(lv, rv):
        ld, rd = fields(lv), fields(rv)
        return ("Numerator" in ld and "Numerator" in rd
                and not isinstance(ld["Numerator"], CellArray)
                and not isinstance(rd["Numerator"], CellArray)
                and "A" not in ld and "A" not in rd)

    def sys_scale(v, k):
        d = fields(v)
        if "A" in d:
            A, B, C, D, ts, _ = sys_ss("operator", v)
            return make_ss(A, B, k * C, k * D, ts,
                           extra_fields(d))
        if "Numerator" in d and isinstance(
                d["Numerator"], CellArray):
            nums = CellArray(
                [[k * mat("operator", c) for c in row]
                 for row in d["Numerator"].data])
            return make_struct(
                {"Numerator": nums,
                 "Denominator": d["Denominator"],
                 "Ts": sc(ts_of(d)), **extra_fields(d)})
        num, den, ts, dl = tf_siso("operator", v)
        return make_tf(k * num, den, ts, extra_fields(d))

    def sys_add_gain(v, k):
        d = fields(v)
        if "A" in d:
            A, B, C, D, ts, _ = sys_ss("operator", v)
            if D.shape[0] != D.shape[1]:
                err("operator", "جمع عدد با سامانهٔ ناهم‌بعد "
                                "نمی‌شود")
            return make_ss(A, B, C, D + k * np.eye(D.shape[0]),
                           ts, extra_fields(d))
        num, den, ts, dl = tf_siso("operator", v)
        return make_tf(padd(num, k * den), den, ts,
                       extra_fields(d))

    def sys_inv(v):
        d = fields(v)
        if delay_of(d) != 0:
            err("inv", "معکوس سامانهٔ تأخیردار پیش‌بینی "
                       "می‌خواهد")
        if "A" in d:
            A, B, C, D, ts, _ = sys_ss("inv", v)
            if D.shape[0] != D.shape[1]:
                err("inv", "سامانهٔ مربعی می‌خواهد")
            try:
                Di = np.linalg.inv(D)
            except np.linalg.LinAlgError:
                err("inv", "D وارون‌پذیر نیست؛ معکوس سره ندارد")
            return make_ss(A - B @ Di @ C, B @ Di, -Di @ C, Di,
                           ts, extra_fields(d))
        num, den, ts, dl = tf_siso("inv", v)
        if np.all(num == 0):
            err("inv", "معکوس سامانهٔ صفر وجود ندارد")
        return make_tf(den, num, ts, extra_fields(d))

    def sys_power(v, g):
        if g.shape != (1, 1) or g[0, 0] != int(g[0, 0]):
            err("operator", "توان سامانه عدد صحیح است")
        n = int(g[0, 0])
        ts = ts_of(fields(v))
        if n == 0:
            ny, nu = io_size("operator", v)
            if ny != nu:
                err("operator", "توان صفر سامانهٔ مربعی "
                                "می‌خواهد")
            return make_tf([1], [1], ts) if ny == 1 else \
                make_ss(np.zeros((0, 0)), np.zeros((0, ny)),
                        np.zeros((ny, 0)), np.eye(ny), ts)
        base = v if n > 0 else sys_inv(v)
        out = base
        for _ in range(abs(n) - 1):
            out = sys_series(out, base)
        return out

    def _delay_extra(name, ld, rd, mode):
        dl, dr = delay_of(ld), delay_of(rd)
        if mode == "series":
            tot = dl + dr
        elif mode == "parallel":
            if abs(dl - dr) > 1e-12:
                err(name, "جمع سامانه‌های با تأخیر نابرابر "
                          "تأخیر داخلی می‌خواهد")
            tot = dl
        else:
            tot = dl
        return {"InputDelay": sc(tot)} if tot != 0 else {}

    def sys_series(lv, rv):
        """lv * rv (rv acts first)."""
        ld, rd = fields(lv), fields(rv)
        ts = merge_ts("operator", ts_of(ld), ts_of(rd))
        extra = _delay_extra("operator", ld, rd, "series")
        if _siso_pair(lv, rv):
            ln, lden, _, _ = tf_siso("operator", lv)
            rn, rden, _, _ = tf_siso("operator", rv)
            return make_tf(trim(np.convolve(ln, rn)),
                           trim(np.convolve(lden, rden)),
                           ts, extra)
        A1, B1, C1, D1, _, _ = sys_ss("operator", lv)
        A2, B2, C2, D2, _, _ = sys_ss("operator", rv)
        if B1.shape[1] != C2.shape[0]:
            err("operator", "ابعاد سری نمی‌خواند: خروجی دوم "
                            "ورودی نخست نیست")
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, B1 @ C2],
                      [np.zeros((n2, n1)), A2]])
        B = np.vstack([B1 @ D2, B2])
        C = np.hstack([C1, D1 @ C2])
        D = D1 @ D2
        return make_ss(A, B, C, D, ts, extra)

    def sys_parallel(lv, rv, sign):
        ld, rd = fields(lv), fields(rv)
        ts = merge_ts("operator", ts_of(ld), ts_of(rd))
        extra = _delay_extra("operator", ld, rd, "parallel")
        if _siso_pair(lv, rv):
            ln, lden, _, _ = tf_siso("operator", lv)
            rn, rden, _, _ = tf_siso("operator", rv)
            num = padd(np.convolve(ln, rden),
                       sign * np.convolve(rn, lden))
            den = np.convolve(lden, rden)
            return make_tf(trim(num), trim(den), ts, extra)
        A1, B1, C1, D1, _, _ = sys_ss("operator", lv)
        A2, B2, C2, D2, _, _ = sys_ss("operator", rv)
        if B1.shape[1] != B2.shape[1] or C1.shape[0] != C2.shape[0]:
            err("operator", "ابعاد موازی نمی‌خواند")
        n1, n2 = A1.shape[0], A2.shape[0]
        A = np.block([[A1, np.zeros((n1, n2))],
                      [np.zeros((n2, n1)), A2]])
        B = np.vstack([B1, B2])
        C = np.hstack([C1, sign * C2])
        D = D1 + sign * D2
        return make_ss(A, B, C, D, ts, extra)

    def inv_fn(it, a):
        if a and is_sys(a[0]):
            return sys_inv(a[0])
        return delegate("inv", it, a)

    def _gain_operand(v, other):
        """Static-gain operand as a system inheriting the other
        operand's sample time (documented: a numeric gain in
        series/parallel/feedback takes the dynamic system's
        Ts, so a discrete system with a scalar gain stays
        discrete instead of erroring on Ts mismatch)."""
        g = as_gain(v)
        if g is None:
            return None
        ts = ts_of(fields(other))
        if g.shape == (1, 1):
            return make_tf([g[0, 0]], [1.0], ts)
        return make_ss(np.zeros((0, 0)),
                       np.zeros((0, g.shape[1])),
                       np.zeros((g.shape[0], 0)), g, ts)

    def _pair(a):
        """(sys, sys) for a two-operand interconnection, with a
        numeric operand converted to a static gain at the other
        operand's Ts; None when neither operand is a system."""
        if len(a) < 2 or not (is_sys(a[0]) or is_sys(a[1])):
            return None
        lv = a[0] if is_sys(a[0]) else _gain_operand(a[0], a[1])
        rv = a[1] if is_sys(a[1]) else _gain_operand(a[1], a[0])
        if lv is None or rv is None:
            return None
        return lv, rv

    def series_fn(it, a):
        pair = _pair(a) if len(a) == 2 else None
        if pair is not None:
            return sys_series(pair[0], pair[1])
        if len(a) >= 2 and is_sys(a[0]) and is_sys(a[1]):
            return sys_series(a[0], a[1])
        return delegate("series", it, a)

    def parallel_fn(it, a):
        pair = _pair(a) if len(a) == 2 else None
        if pair is not None:
            return sys_parallel(pair[0], pair[1], 1.0)
        if len(a) >= 2 and is_sys(a[0]) and is_sys(a[1]):
            return sys_parallel(a[0], a[1], 1.0)
        return delegate("parallel", it, a)

    def feedback_fn(it, a):
        pair = _pair(a) if len(a) in (2, 3) else None
        if pair is not None:
            a = [pair[0], pair[1]] + list(a[2:])
        if len(a) >= 2 and is_sys(a[0]) and is_sys(a[1]):
            sign = -1.0
            if len(a) >= 3 and scalar(a[2]) is not None:
                sign = 1.0 if scalar(a[2]) > 0 else -1.0
            ld, rd = fields(a[0]), fields(a[1])
            ts = merge_ts("feedback", ts_of(ld), ts_of(rd))
            if _siso_pair(a[0], a[1]) and delay_of(ld) == 0 \
                    and delay_of(rd) == 0:
                ln, lden, _, _ = tf_siso("feedback", a[0])
                rn, rden, _, _ = tf_siso("feedback", a[1])
                num = np.convolve(ln, rden)
                den = padd(np.convolve(lden, rden),
                           -sign * np.convolve(ln, rn))
                return make_tf(trim(num), trim(den), ts)
            A1, B1, C1, D1, _, _ = sys_ss("feedback", a[0])
            A2, B2, C2, D2, _, _ = sys_ss("feedback", a[1])
            # u1 = r + sign*(C2 x2 + D2 y); y = C1 x1 + D1 u1
            M = np.eye(D1.shape[0]) - sign * D1 @ D2
            try:
                Mi = np.linalg.inv(M)
            except np.linalg.LinAlgError:
                err("feedback", "حلقهٔ جبری تکین است")
            # y = Mi*(C1 x1 + sign D1 C2 x2 + D1 r)
            Cy = Mi @ np.hstack([C1, sign * D1 @ C2])
            Dy = Mi @ D1
            # u1 = r + sign C2 x2 + sign D2 y
            Cu = sign * np.hstack(
                [np.zeros((C2.shape[0], A1.shape[0])), C2]) \
                + sign * D2 @ Cy
            Du = np.eye(B1.shape[1]) + sign * D2 @ Dy
            # x1' = A1 x1 + B1 u1 ; x2' = A2 x2 + B2 y
            top = np.hstack([A1, np.zeros((A1.shape[0],
                                           A2.shape[0]))]) \
                + B1 @ Cu
            bot = np.hstack([np.zeros((A2.shape[0],
                                       A1.shape[0])), A2]) \
                + B2 @ Cy
            A = np.vstack([top, bot])
            B = np.vstack([B1 @ Du, B2 @ Dy])
            return make_ss(A, B, Cy, Dy, ts)
        return delegate("feedback", it, a)

    def append_fn(it, a):
        if len(a) >= 2 and all(is_sys(x) or as_gain(x)
                               is not None for x in a) \
                and any(is_sys(x) for x in a):
            return blkdiag_sys("append", list(a))
        return delegate("append", it, a)

    def blkdiag_sys(name, items):
        parts = []
        ts = None
        for v in items:
            if is_sys(v):
                A, B, C, D, t, _ = sys_ss(name, v)
                ts = t if ts is None else merge_ts(name, ts, t)
                if delay_of(fields(v)) != 0:
                    err(name, "تأخیر در blkdiag/append سامانه "
                              "پشتیبانی نمی‌شود")
                parts.append((A, B, C, D))
            else:
                g = as_gain(v)
                parts.append((np.zeros((0, 0)),
                              np.zeros((0, g.shape[1])),
                              np.zeros((g.shape[0], 0)), g))
        n = sum(p[0].shape[0] for p in parts)
        ny = sum(p[2].shape[0] for p in parts)
        nu = sum(p[1].shape[1] for p in parts)
        A = np.zeros((n, n))
        B = np.zeros((n, nu))
        C = np.zeros((ny, n))
        D = np.zeros((ny, nu))
        ox = oy = ou = 0
        for a_, b_, c_, d_ in parts:
            nx, nyi, nui = a_.shape[0], c_.shape[0], b_.shape[1]
            A[ox:ox + nx, ox:ox + nx] = a_
            B[ox:ox + nx, ou:ou + nui] = b_
            C[oy:oy + nyi, ox:ox + nx] = c_
            D[oy:oy + nyi, ou:ou + nui] = d_
            ox += nx
            oy += nyi
            ou += nui
        return make_ss(A, B, C, D, ts if ts is not None else 0.0)

    def blkdiag_fn(it, a):
        if a and any(is_sys(x) for x in a):
            if not all(is_sys(x) or as_gain(x) is not None
                       for x in a):
                err("blkdiag", "عملوند سامانه یا ماتریس است")
            return blkdiag_sys("blkdiag", list(a))
        return delegate("blkdiag", it, a)

    def stack_fn(it, a):
        if len(a) >= 3 and scalar(a[0]) is not None \
                and any(is_sys(x) for x in a[1:]):
            dim = int(scalar(a[0]))
            items = list(a[1:])
            if not all(is_sys(x) for x in items):
                err("stack", "همهٔ عملوندها سامانه‌اند")
            parts = [sys_ss("stack", v) for v in items]
            ts = parts[0][4]
            for p in parts[1:]:
                ts = merge_ts("stack", ts, p[4])
            n = sum(p[0].shape[0] for p in parts)
            A = np.zeros((n, n))
            ox = 0
            for p in parts:
                nx = p[0].shape[0]
                A[ox:ox + nx, ox:ox + nx] = p[0]
                ox += nx
            if dim == 1:  # outputs stacked, shared input
                if len({p[1].shape[1] for p in parts}) != 1:
                    err("stack", "stack(1,...) ورودی مشترک "
                                 "می‌خواهد")
                B = np.vstack([p[1] for p in parts])
                ny = sum(p[2].shape[0] for p in parts)
                C = np.zeros((ny, n))
                oy = ox = 0
                for p in parts:
                    nx = p[0].shape[0]
                    C[oy:oy + p[2].shape[0], ox:ox + nx] = p[2]
                    oy += p[2].shape[0]
                    ox += nx
                D = np.vstack([p[3] for p in parts])
            elif dim == 2:  # inputs stacked, shared output
                if len({p[2].shape[0] for p in parts}) != 1:
                    err("stack", "stack(2,...) خروجی مشترک "
                                 "می‌خواهد")
                nu = sum(p[1].shape[1] for p in parts)
                B = np.zeros((n, nu))
                ou = ox = 0
                for p in parts:
                    nx = p[0].shape[0]
                    B[ox:ox + nx, ou:ou + p[1].shape[1]] = p[1]
                    ou += p[1].shape[1]
                    ox += nx
                C = np.hstack([p[2] for p in parts])
                D = np.hstack([p[3] for p in parts])
            else:
                err("stack", "بعد 1 یا 2 است")
            return make_ss(A, B, C, D, ts)
        return delegate("stack", it, a)

    # ---------- properties (D2, D7, D13) ----------
    def require_sys(name, v):
        if not is_sys(v):
            err(name, "سامانهٔ دینامیکی می‌خواهد "
                      "(tf/ss/zpk/frd)")

    def dcgain_mat(name, v):
        d = fields(v)
        require_sys(name, v)
        ts = ts_of(d)
        if "ResponseData" in d:
            resp = arr(d["ResponseData"])
            freq = arr(d["Frequency"])
            if resp is None or freq is None:
                err(name, "دادهٔ frd ناقص است")
            f = np.abs(freq.ravel())
            k = int(np.argmin(f))
            if f[k] > 1e-12:
                err(name, "frd در فرکانس صفر داده ندارد")
            val = resp.ravel()[k]
            return np.array([[val]]) if np.iscomplexobj(resp) \
                and np.imag(val) != 0 else \
                np.array([[float(np.real(val))]])
        if "Numerator" in d and isinstance(
                d["Numerator"], CellArray):
            ny, nu = d["Numerator"].shape
            out = np.zeros((ny, nu))
            for i in range(ny):
                for j in range(nu):
                    out[i, j] = dcgain_siso(
                        poly_of(name, d["Numerator"].data[i][j]),
                        poly_of(name, d["Denominator"].data[i][j]),
                        ts)
            return out
        if "A" in d:
            A, B, C, D, ts, _ = sys_ss(name, v)
            if A.shape[0] == 0:
                return D
            M = -A if ts == 0 else np.eye(A.shape[0]) - A
            try:
                X = np.linalg.solve(M, B)
            except np.linalg.LinAlgError:
                return np.full(D.shape, np.inf)
            return D + C @ X
        num, den, ts, dl = tf_siso(name, v)
        return np.array([[dcgain_siso(num, den, ts)]])

    def dcgain_siso(num, den, ts):
        # limit at s=0 (continuous) or z=1 (discrete, incl -1):
        # cancel common factors (s or z-1) by counting trailing
        # zeros / value at the point with multiplicity
        point = 0.0 if ts == 0 else 1.0

        def mult(p):
            # multiplicity of root at `point`
            q = p.astype(float)
            m = 0
            while len(q) > 1 and abs(np.polyval(q, point)) \
                    <= 1e-12 * max(1.0, np.max(np.abs(q))):
                q = np.polydiv(q, [1.0, -point])[0]
                m += 1
            return m, np.polyval(q, point)
        mn, vn = mult(num)
        md, vd = mult(den)
        if mn > md:
            return 0.0
        if mn < md:
            return np.inf * (1 if vn / vd >= 0 else -1)
        return vn / vd

    def dcgain_fn(it, a):
        if not a:
            return delegate("dcgain", it, a)
        return dcgain_mat("dcgain", a[0])

    def size_fn(it, a):
        if a and is_sys(a[0]):
            ny, nu = io_size("size", a[0])
            if len(a) >= 2 and scalar(a[1]) is not None:
                dim = int(scalar(a[1]))
                return sc(ny if dim == 1 else nu if dim == 2
                          else 1)
            if nout(it) >= 2:
                return multi_out(it, [sc(ny), sc(nu)])
            return np.array([[float(ny), float(nu)]])
        return delegate("size", it, a)

    def isstable_fn(it, a):
        if a and is_sys(a[0]):
            ts = ts_of(fields(a[0]))
            p = poles_of("isstable", a[0])
            if ts == 0:
                ok = bool(np.all(p.real < 0)) if p.size else True
            else:
                ok = bool(np.all(np.abs(p) < 1)) if p.size \
                    else True
            return np.array([[ok]])
        return delegate("isstable", it, a)

    def isdt_fn(it, a):
        if a and is_sys(a[0]):
            return np.array([[ts_of(fields(a[0])) != 0]])
        return delegate("isdt", it, a)

    def isct_fn(it, a):
        if a and is_sys(a[0]):
            return np.array([[ts_of(fields(a[0])) == 0]])
        return delegate("isct", it, a)

    def isproper_fn(it, a):
        if a:
            require_sys("isproper", a[0])
            d = fields(a[0])
            if "A" in d:
                return np.array([[True]])
            if "Numerator" in d and isinstance(
                    d["Numerator"], CellArray):
                ok = True
                for i, row in enumerate(d["Numerator"].data):
                    for j, c in enumerate(row):
                        ok = ok and len(poly_of("isproper", c)) \
                            <= len(poly_of(
                                "isproper",
                                d["Denominator"].data[i][j]))
                return np.array([[bool(ok)]])
            num, den, ts, dl = tf_siso("isproper", a[0])
            return np.array([[len(num) <= len(den)]])
        return delegate("isproper", it, a)

    def issiso_fn(it, a):
        if a and is_sys(a[0]):
            ny, nu = io_size("issiso", a[0])
            return np.array([[ny == 1 and nu == 1]])
        return delegate("issiso", it, a)

    def order_fn(it, a):
        if a:
            require_sys("order", a[0])
            d = fields(a[0])
            if "A" in d:
                return sc(mat("order", d["A"]).shape[0])
            if "Numerator" in d and isinstance(
                    d["Numerator"], CellArray):
                A, B, C, D, ts, _ = sys_ss("order", a[0])
                return sc(A.shape[0])
            if "P" in d:
                return sc(arr(d["P"]).size)
            num, den, ts, dl = tf_siso("order", a[0])
            return sc(len(den) - 1)
        return delegate("order", it, a)

    def pole_fn(it, a):
        if a:
            require_sys("pole", a[0])
            p = poles_of("pole", a[0])
            p = p[np.lexsort((p.imag, p.real))]
            return col(p.real) if np.allclose(p.imag, 0) \
                else col(p)
        return delegate("pole", it, a)

    def zero_fn(it, a):
        if a:
            require_sys("zero", a[0])
            d = fields(a[0])
            if "A" in d and io_size("zero", a[0]) != (1, 1):
                err("zero", "صفرهای MIMO با tzero گرفته "
                            "می‌شود")
            z = zeros_of("zero", a[0])
            z = z[np.lexsort((z.imag, z.real))]
            return col(z.real) if np.allclose(z.imag, 0) \
                else col(z)
        return delegate("zero", it, a)

    def tzero_fn(it, a):
        if a and is_sys(a[0]):
            ny, nu = io_size("tzero", a[0])
            if ny == 1 and nu == 1:
                z = zeros_of("tzero", a[0])
                return col(z.real) if np.allclose(z.imag, 0) \
                    else col(z)
            return delegate("tzero", it, a)
        if a:
            require_sys("tzero", a[0])
        return delegate("tzero", it, a)

    def tfdata_fn(it, a):
        if a and is_sys(a[0]):
            d = fields(a[0])
            want_v = len(a) >= 2 and text(a[1]) == "v"
            if "Numerator" in d and isinstance(
                    d["Numerator"], CellArray):
                return multi_out(
                    it, [d["Numerator"], d["Denominator"],
                         sc(ts_of(d))])
            num, den, ts, dl = tf_siso("tfdata", a[0])
            # Trim leading coefficients that are zero to working
            # precision (e.g. the ~1e-14 a d2c 'zoh' round trip
            # leaves in the numerator): tfdata returns the
            # trimmed polynomial, not the padded storage form.
            def _trim_near_zero(p):
                scale = np.max(np.abs(p)) if len(p) else 0.0
                k = 0
                while len(p) - k > 1 and scale > 0 and \
                        abs(p[k]) <= 1e-12 * scale:
                    k += 1
                return p[k:]
            num = _trim_near_zero(num)
            den = _trim_near_zero(den)
            if want_v:
                return multi_out(
                    it, [num.reshape(1, -1),
                         den.reshape(1, -1), sc(ts)])
            return multi_out(
                it, [CellArray([[num.reshape(1, -1)]]),
                     CellArray([[den.reshape(1, -1)]]), sc(ts)])
        return delegate("tfdata", it, a)

    def zpkdata_fn(it, a):
        if a and is_sys(a[0]):
            d = fields(a[0])
            if "Z" in d:
                return multi_out(
                    it, [d["Z"], d["P"], d["K"],
                         sc(ts_of(d))])
            num, den, ts, dl = tf_siso("zpkdata", a[0])
            z = np.roots(num) if len(num) > 1 else \
                np.array([], dtype=complex)
            p = np.roots(den) if len(den) > 1 else \
                np.array([], dtype=complex)
            return multi_out(
                it, [col(z), col(p), sc(num[0] / den[0]),
                     sc(ts)])
        return delegate("zpkdata", it, a)

    def damp_fn(it, a):
        if a and is_sys(a[0]):
            ts = ts_of(fields(a[0]))
            p = poles_of("damp", a[0])
            if ts != 0:
                with np.errstate(divide="ignore",
                                 invalid="ignore"):
                    s = np.log(p.astype(complex)) / abs(ts)
            else:
                s = p.astype(complex)
            wn = np.abs(s)
            zeta = np.where(wn > 0, -s.real / np.where(
                wn > 0, wn, 1), 0.0)
            if nout(it) >= 2:
                return multi_out(it, [col(wn), col(zeta),
                                      col(p)])
            return col(wn)
        return delegate("damp", it, a)

    # ---------- frequency response core (D5, D6) ----------
    def angle_ext(z):
        """Angle of a possibly extended-complex response:
        np.angle gives NaN for e.g. -1-Infj, whose angle is
        -pi/2 (the one-sided limit direction)."""
        z = np.asarray(z, dtype=complex)
        out = np.angle(z)
        re_inf = np.isinf(z.real)
        im_inf = np.isinf(z.imag)
        out = np.where(im_inf & ~re_inf,
                       np.sign(z.imag) * np.pi / 2, out)
        out = np.where(re_inf & ~im_inf,
                       np.where(z.real > 0, 0.0,
                                np.where(z.imag < 0,
                                         -np.pi, np.pi)), out)
        out = np.where(re_inf & im_inf,
                       np.arctan2(np.sign(z.imag),
                                  np.sign(z.real)), out)
        return out

    def singular_limit(num, den, wk, ts, dl):
        """Limit of num(x)/den(x)*exp(-jw*dl) as w -> wk from
        above, x = jw (continuous) or exp(jw|Ts|) (discrete),
        at a singular frequency (pole on the jw axis / unit
        circle).  Laurent series in delta = w-wk: components
        that diverge become +-Inf, finite components keep
        their exact finite part (1/(s(s+1)) at w=0 is
        -1-Infj, not NaN).  A cancelled pole (zero of at
        least the same order) gives the finite limit."""
        num = np.asarray(num, dtype=float).ravel()
        den = np.asarray(den, dtype=float).ravel()
        x0 = 1j * wk if ts == 0 else np.exp(1j * wk * abs(ts))
        order = 2 * len(den) + len(num) + 4
        # u(delta) = x(wk+delta) - x0 as a power series
        u = np.zeros(order + 1, dtype=complex)
        if ts == 0:
            u[1] = 1j
        else:
            step = 1j * abs(ts)
            for k in range(1, order + 1):
                u[k] = x0 * step ** k / math.factorial(k)

        def series(poly):
            # Taylor coefficients of poly(x0+u) in u, composed
            # with u(delta): power series in delta.
            deg = len(poly) - 1
            tay = []
            der = poly.astype(complex)
            for k in range(deg + 1):
                tay.append(np.polyval(der, x0)
                           / math.factorial(k))
                der = np.polyder(der) if len(der) > 1 \
                    else np.array([0.0 + 0.0j])
            out = np.zeros(order + 1, dtype=complex)
            power = np.zeros(order + 1, dtype=complex)
            power[0] = 1.0
            for k, coef in enumerate(tay):
                if k:
                    power = np.convolve(power, u)[:order + 1]
                out = out + coef * power
            return out

        nser = series(num)
        # delay factor exp(-j(wk+delta)*dl) as a series
        if dl:
            dser = np.array(
                [np.exp(-1j * wk * dl) * (-1j * dl) ** k
                 / math.factorial(k)
                 for k in range(order + 1)])
            nser = np.convolve(nser, dser)[:order + 1]
        dser = series(den)

        def zero_order(ser, deg):
            scale = np.max(np.abs(ser[:deg + 2])) \
                if deg + 2 <= len(ser) else np.max(np.abs(ser))
            if scale == 0:
                return None
            tol = 1e-12 * scale
            for k, coef in enumerate(ser):
                if abs(coef) > tol:
                    return k
            return None

        no = zero_order(nser, len(num) - 1)
        if no is None:
            return 0.0 + 0.0j  # identically zero numerator
        do = zero_order(dser, len(den) - 1)
        if do is None:
            return complex(np.nan, np.nan)
        m = do - no
        if m < 0:
            return 0.0 + 0.0j
        # quotient series q[0..m]: H = delta^-m * sum q_k delta^k
        q = np.zeros(m + 1, dtype=complex)
        for k in range(m + 1):
            q[k] = (nser[no + k]
                    - np.dot(dser[do + 1:do + k + 1],
                             q[k - 1::-1] if k else q[:0])) \
                / dser[do]
        if m == 0:
            return q[0]
        tol = 1e-12 * np.max(np.abs(q))
        parts = []
        for part in (np.real, np.imag):
            val = part(q[m])
            for k in range(m):
                if abs(part(q[k])) > tol:
                    val = math.copysign(np.inf, part(q[k]))
                    break
            parts.append(val)
        return complex(parts[0], parts[1])

    def freq_resp(name, v, w):
        """Response matrices at frequencies w: (len(w),ny,nu)
        complex, delay included, discrete on z=exp(jwTs)."""
        d = fields(v)
        require_sys(name, v)
        ts = ts_of(d)
        w = np.asarray(w, dtype=float).ravel()
        if "ResponseData" in d:
            resp = arr(d["ResponseData"]).ravel()
            freq = arr(d["Frequency"]).ravel()
            out = np.zeros((len(w), 1, 1), dtype=complex)
            for k, wk in enumerate(w):
                j = int(np.argmin(np.abs(freq - wk)))
                if abs(freq[j] - wk) > 1e-9 * max(1, abs(wk)):
                    err(name, "frd در این فرکانس داده ندارد")
                out[k, 0, 0] = resp[j]
            return out
        if io_size(name, v) == (1, 1) and "A" not in d:
            num, den, ts, dl = tf_siso(name, v)
            x = 1j * w if ts == 0 \
                else np.exp(1j * w * abs(ts))
            den_val = np.polyval(den, x)
            with np.errstate(divide="ignore", invalid="ignore"):
                g = np.polyval(num, x) / den_val \
                    * np.exp(-1j * w * dl)
            for k in np.nonzero(den_val == 0)[0]:
                g[k] = singular_limit(num, den, w[k], ts, dl)
            return g.reshape(-1, 1, 1)
        A, B, C, D, ts, _ = sys_ss(name, v)
        ny, nu = C.shape[0], B.shape[1]
        dl = delay_of(d)
        out = np.zeros((len(w), ny, nu), dtype=complex)
        n = A.shape[0]
        for k, wk in enumerate(w):
            if ts == 0:
                s = 1j * wk
                M = s * np.eye(n) - A
                phase = np.exp(-1j * wk * dl)
            else:
                step = abs(ts)
                z = np.exp(1j * wk * step)
                M = z * np.eye(n) - A
                phase = np.exp(-1j * wk * dl)
            if n:
                try:
                    X = np.linalg.solve(M, B)
                    if not np.all(np.isfinite(X)):
                        raise np.linalg.LinAlgError("singular")
                    out[k] = (C @ X + D) * phase
                except np.linalg.LinAlgError:
                    # singular frequency: exact one-sided
                    # limit per channel (Laurent), never the
                    # finite garbage of a least-squares solve
                    for i in range(ny):
                        for j in range(nu):
                            cnum, cden = ss_numden(
                                A, B[:, j:j + 1],
                                C[i:i + 1, :],
                                D[i:i + 1, j:j + 1])
                            out[k, i, j] = singular_limit(
                                cnum, cden, wk, ts, dl)
            else:
                out[k] = D * phase
        return out

    def siso_resp(name, v, w):
        R = freq_resp(name, v, w)
        if R.shape[1:] != (1, 1):
            err(name, "سامانهٔ SISO می‌خواهد")
        return R[:, 0, 0]

    def continuous_phase(name, v, w):
        """Phase (deg) continuous from low frequency (D6).
        Continuous SISO: sum of pole/zero factor angles, each
        continuous in w -- a dense scan still wraps at a pole
        on the imaginary axis, where the phase jumps by 180
        degrees between samples.  Discrete: unwrap on a dense
        scan of the unit circle, never on the sparse user
        samples alone."""
        w = np.asarray(w, dtype=float).ravel()
        d = fields(v)
        ts = ts_of(d)
        if ts == 0 and io_size(name, v) == (1, 1):
            num, den, _, dl = tf_siso(name, v)
            gain = num[0] / den[0]
            base = math.pi if gain < 0 else 0.0

            def factor_phase(roots, ww):
                if len(roots) == 0:
                    return np.zeros_like(ww)
                roots = np.asarray(roots, dtype=complex)
                re = np.real(roots).copy()
                # roots on the imaginary axis (up to root-
                # finding noise) are exactly on it
                re[np.abs(re) <= 1e-12 * np.maximum(
                    1.0, np.abs(roots))] = 0.0
                im = np.imag(roots)
                th = np.arctan2(ww[None, :] - im[:, None],
                                -re[:, None])
                # at w = Im(root) on the axis the factor is
                # singular; take the limit from above (+90
                # deg), so an integrator reads -90 at w=0
                th[(re == 0)[:, None]
                   & (ww[None, :] == im[:, None])] = np.pi / 2
                corr = (re > 0) & (im > 0)
                th = th - 2 * np.pi * (
                    corr[:, None]
                    & (ww[None, :] > im[:, None]))
                return np.sum(th, axis=0)
            z = np.roots(num) if len(num) > 1 else []
            p = np.roots(den) if len(den) > 1 else []
            phase = np.degrees(base + factor_phase(z, w)
                               - factor_phase(p, w)) \
                - np.degrees(w * dl)
            # Branch anchor: the factor sum can sit a whole
            # turn off when the leading coefficient is
            # negative (RHP zero: (1-s)/(s+1)^2 summed to 360
            # deg at w=0 instead of 0).  Shift by whole turns
            # so the low-frequency limit matches the
            # documented branch.  With H(s) ~ c*s^-m at s=0
            # (c real): net integrators (m>0) accumulate
            # -90 deg each, plus 180 for c<0 (1/s^2 starts
            # at -180, -1/s at +90); otherwise the limit is
            # the principal angle, where a negative-real
            # limit takes its sign from the side the response
            # approaches DC from (-1/(s+1) starts at +180,
            # 1/(s-1) at -180).
            def lowest(poly):
                nz = np.nonzero(poly)[0]
                if len(nz) == 0:
                    return 0.0, len(poly)
                return poly[nz[-1]], len(poly) - 1 - nz[-1]
            c_num, tz_num = lowest(num)
            c_den, tz_den = lowest(den)
            if c_num != 0:
                m = tz_den - tz_num
                c = c_num / c_den
                if m > 0:
                    want0 = -90.0 * m + (180.0 if c < 0
                                         else 0.0)
                else:
                    want0 = -90.0 * m - (180.0 if c < 0
                                         else 0.0)
                    want0 = (want0 + 180.0) % 360.0 - 180.0
                    if want0 == -180.0:
                        # side of approach: sign of Im H(jw)
                        # for small w>0, from the series
                        # H(s) = s^-m*(c + c1*s + ...)
                        p_up = num[:len(num) - tz_num][::-1]
                        q_up = den[:len(den) - tz_den][::-1]
                        side = 1.0
                        series = []
                        for k in range(len(p_up)
                                       + len(q_up) + 4):
                            pk = p_up[k] if k < len(p_up) \
                                else 0.0
                            acc = pk - sum(
                                q_up[i] * series[k - i]
                                for i in range(
                                    1, min(k, len(q_up) - 1)
                                    + 1))
                            series.append(acc / q_up[0])
                            if (k - m) % 2 == 1 \
                                    and series[k] != 0:
                                side = np.sign(series[k]) * (
                                    1.0 if (k - m) % 4 == 1
                                    else -1.0)
                                break
                        if side > 0:
                            want0 = 180.0
                zero = np.array([0.0])
                got0 = np.degrees(
                    base + factor_phase(z, zero)
                    - factor_phase(p, zero))[0]
                phase = phase + 360.0 * round(
                    (want0 - got0) / 360.0)
            return phase
        g = siso_resp(name, v, w)
        wmax = np.max(np.abs(w)) if w.size else 1.0
        wmin = 1e-8 * max(wmax, 1.0)
        if ts != 0:
            wmin = min(wmin, 1e-6 / abs(ts))
        scan = np.logspace(np.log10(wmin),
                           np.log10(max(wmax, wmin * 10)),
                           4000)
        pts = np.unique(np.r_[scan, np.abs(w[w != 0])])
        gs = siso_resp(name, v, pts)
        ph = np.unwrap(angle_ext(gs))
        out = np.empty_like(w, dtype=float)
        for k, wk in enumerate(w):
            if wk == 0:
                out[k] = np.degrees(angle_ext(g[k])) \
                    if g[k] != 0 else ph[0] * 180 / np.pi
            else:
                j = int(np.argmin(np.abs(pts - abs(wk))))
                val = ph[j]
                if wk < 0:
                    val = -val
                out[k] = np.degrees(val)
        return out

    def default_w(name, v):
        ts = ts_of(fields(v))
        p = poles_of(name, v)
        z = zeros_of(name, v) if io_size(name, v) == (1, 1) \
            else np.array([])
        mags = np.abs(np.r_[p, z])
        mags = mags[(mags > 0) & np.isfinite(mags)]
        if ts != 0:
            wnyq = np.pi / abs(ts)
            lo = wnyq * 1e-4
            if mags.size:
                lo = min(lo, np.min(mags) / 100)
            return np.logspace(np.log10(max(lo, 1e-8)),
                               np.log10(wnyq), 200)
        if mags.size:
            lo, hi = np.min(mags) / 100, np.max(mags) * 100
        else:
            lo, hi = 1e-2, 1e2
        return np.logspace(np.log10(lo), np.log10(hi), 200)

    def parse_w(name, a, i, v):
        if i < len(a) and arr(a[i]) is not None:
            w = arr(a[i]).ravel().astype(float)
            if w.size == 0 or not np.all(np.isfinite(w)) \
                    or np.any(w < 0):
                err(name, "بردار فرکانس نامنفی متناهی "
                          "می‌خواهد")
            return w
        return default_w(name, v)

    def bode_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("bode", it, a)
        v = a[0]
        w = parse_w("bode", a, 1, v)
        R = freq_resp("bode", v, w)
        ny, nu = R.shape[1], R.shape[2]
        if ny == 1 and nu == 1:
            mag = np.abs(R[:, 0, 0])
            phase = continuous_phase("bode", v, w)
            return multi_out(it, [col(mag), col(phase), col(w)])
        mag = np.transpose(np.abs(R), (1, 2, 0))
        phase = np.transpose(np.degrees(angle_ext(R)),
                             (1, 2, 0))
        return multi_out(it, [mag, phase, col(w)])

    def nyquist_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("nyquist", it, a)
        v = a[0]
        w = parse_w("nyquist", a, 1, v)
        R = freq_resp("nyquist", v, w)
        if R.shape[1:] == (1, 1):
            g = R[:, 0, 0]
            return multi_out(it, [col(g.real), col(g.imag),
                                  col(w)])
        return multi_out(it, [np.transpose(R.real, (1, 2, 0)),
                              np.transpose(R.imag, (1, 2, 0)),
                              col(w)])

    def nichols_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("nichols", it, a)
        v = a[0]
        w = parse_w("nichols", a, 1, v)
        g = siso_resp("nichols", v, w)
        mag_db = 20 * np.log10(np.abs(g))
        phase = continuous_phase("nichols", v, w)
        return multi_out(it, [col(mag_db), col(phase), col(w)])

    def sigma_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("sigma", it, a)
        v = a[0]
        w = parse_w("sigma", a, 1, v)
        R = freq_resp("sigma", v, w)
        rows = []
        for k in range(len(w)):
            if np.all(np.isfinite(R[k])):
                rows.append(np.linalg.svd(R[k],
                                          compute_uv=False))
            elif R.shape[1:] == (1, 1):
                rows.append(np.array([abs(R[k, 0, 0])]))
            else:
                # singular frequency, MIMO: divergent singular
                # values are Inf (count = residue rank, read
                # off two nearby evaluations); the rest keep
                # their finite limits from the nearer one
                delta = 1e-6 * max(1.0, abs(w[k]))
                near = freq_resp("sigma", v,
                                 [w[k] + delta])[0]
                nearer = freq_resp("sigma", v,
                                   [w[k] + delta / 2])[0]
                if np.all(np.isfinite(near)) \
                        and np.all(np.isfinite(nearer)):
                    residue = -1j * delta * (near - nearer)
                    rsv = np.linalg.svd(residue,
                                        compute_uv=False)
                    rank = int(np.sum(
                        rsv > 1e-9 * rsv[0])) if rsv.size \
                        and rsv[0] > 0 else 1
                    svk = np.linalg.svd(near,
                                        compute_uv=False)
                    svk[:max(rank, 1)] = np.inf
                    rows.append(svk)
                else:
                    finite = np.where(np.isfinite(R[k]),
                                      R[k], 0.0)
                    svk = np.linalg.svd(finite,
                                        compute_uv=False)
                    svk[0] = np.inf
                    rows.append(svk)
        sv = np.array(rows)
        if sv.shape[1] == 1:
            return multi_out(it, [col(sv[:, 0]), col(w)])
        return multi_out(it, [sv, col(w)])

    def freqresp_fn(it, a):
        if len(a) >= 2 and is_sys(a[0]):
            w = arr(a[1])
            if w is None:
                return delegate("freqresp", it, a)
            w = w.ravel().astype(float)
            if np.any(w < 0):
                err("freqresp", "فرکانس منفی نمی‌شود")
            R = freq_resp("freqresp", a[0], w)
            if R.shape[1:] == (1, 1):
                return multi_out(it, [col(R[:, 0, 0]), col(w)])
            return multi_out(
                it, [np.transpose(R, (1, 2, 0)), col(w)])
        return delegate("freqresp", it, a)

    def evalfr_fn(it, a):
        if len(a) >= 2 and is_sys(a[0]):
            s = scalar(a[1])
            if s is None:
                av = arr(a[1])
                if av is None or av.size != 1:
                    return delegate("evalfr", it, a)
                s = av.ravel()[0]
            num, den, ts, dl = tf_siso("evalfr", a[0])
            if np.isinf(s):
                # leading-coefficient limit (D7)
                if len(num) < len(den):
                    return sc(0.0)
                if len(num) == len(den):
                    return sc(num[0] / den[0])
                return sc(np.inf * np.sign(num[0] / den[0])
                          * (np.sign(s) ** (len(num)
                                            - len(den))))
            val = np.polyval(num, s) / np.polyval(den, s)
            if dl:
                val = val * np.exp(-s * dl) if ts == 0 else \
                    val * s ** (-delay_samples(fields(a[0])))
            return np.array([[val]])
        return delegate("evalfr", it, a)

    def margin_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("margin", it, a)
        v = a[0]
        if io_size("margin", v) != (1, 1):
            err("margin", "سامانهٔ SISO می‌خواهد")
        ts = ts_of(fields(v))
        if ts != 0:
            w = np.logspace(-8, np.log10(np.pi / abs(ts)),
                            8000)
        else:
            w = np.logspace(-8, 8, 20000)
        g = siso_resp("margin", v, w)
        mag = np.abs(g)
        phase = continuous_phase("margin", v, w)
        # gain crossovers |g|=1 -> phase margin closest to
        # 0 degrees (documented margin behaviour)
        pm, wcp = np.inf, np.nan
        for k in range(len(w) - 1):
            if (mag[k] - 1) * (mag[k + 1] - 1) < 0:
                lo, hi = w[k], w[k + 1]
                for _ in range(80):
                    mid = math.sqrt(lo * hi)
                    gm_ = abs(siso_resp("margin", v, [mid])[0])
                    if (gm_ - 1) * (mag[k] - 1) < 0:
                        hi = mid
                    else:
                        lo = mid
                wc = math.sqrt(lo * hi)
                ph = continuous_phase("margin", v, [wc])[0]
                cand = 180.0 + ph
                if abs(cand) < abs(pm):
                    pm, wcp = cand, wc
        # phase crossovers phase=-180-360m -> gain margin
        gm, wcg = np.inf, np.nan
        for k in range(len(w) - 1):
            for target in (-180.0, -540.0, -900.0):
                if (phase[k] - target) * \
                        (phase[k + 1] - target) < 0:
                    lo, hi = w[k], w[k + 1]
                    plo = phase[k]
                    for _ in range(60):
                        mid = math.sqrt(lo * hi)
                        phm = continuous_phase(
                            "margin", v, [mid])[0]
                        if (phm - target) * (plo - target) < 0:
                            hi = mid
                        else:
                            lo, plo = mid, phm
                    wc = math.sqrt(lo * hi)
                    cand = 1.0 / abs(
                        siso_resp("margin", v, [wc])[0])
                    if abs(math.log(cand)) < abs(math.log(gm)) \
                            if np.isfinite(gm) else True:
                        gm, wcg = cand, wc
        if nout(it) <= 1:
            return sc(gm)
        return multi_out(it, [sc(gm), sc(pm), sc(wcg), sc(wcp)])

    def bandwidth_fn(it, a):
        if a and is_sys(a[0]):
            v = a[0]
            dbdrop = -3.0
            if len(a) >= 2 and scalar(a[1]) is not None:
                dbdrop = scalar(a[1])
            dc = dcgain_mat("bandwidth", v)
            if dc.shape != (1, 1) or not np.isfinite(dc[0, 0]) \
                    or dc[0, 0] == 0:
                err("bandwidth", "بهرهٔ DC متناهی ناصفر "
                                 "می‌خواهد")
            target = abs(dc[0, 0]) * 10 ** (dbdrop / 20)
            ts = ts_of(fields(v))
            hi = np.pi / abs(ts) if ts != 0 else 1e8
            w = np.logspace(-8, np.log10(hi), 20000)
            mag = np.abs(siso_resp("bandwidth", v, w))
            below = np.nonzero(mag < target)[0]
            if len(below) == 0 or below[0] == 0:
                return sc(np.inf if len(below) == 0 else 0.0)
            k = below[0]
            lo, hi2 = w[k - 1], w[k]
            for _ in range(80):
                mid = math.sqrt(lo * hi2)
                if abs(siso_resp("bandwidth", v, [mid])[0]) \
                        >= target:
                    lo = mid
                else:
                    hi2 = mid
            return sc(math.sqrt(lo * hi2))
        return delegate("bandwidth", it, a)

    def rlocus_fn(it, a):
        """Documented orientation: r has length(k) columns and
        its j-th column lists the closed-loop roots for gain
        k(j) (MathWorks rlocus page, example r = 3x53 for a
        3-pole system); k is a column vector of the gains.
        Step 1296 coordinator correction: the step-1291
        transpose broke corpus script control/06, which reads
        r(:,j) per gain."""
        if not a or not is_sys(a[0]):
            return delegate("rlocus", it, a)
        if len(a) > 2:
            err("rlocus", "rlocus(sys) یا rlocus(sys, k) است")
        num, den, ts, dl = tf_siso("rlocus", a[0])
        if np.all(den == 0):
            err("rlocus", "مخرج صفر است")
        if len(num) > len(den):
            err("rlocus", "سامانه ناسره است (درجهٔ صورت از "
                          "مخرج بیشتر)")
        if len(a) == 2:
            ka = arr(a[1])
            if ka is None or ka.ndim != 2 or min(ka.shape) != 1 \
                    or ka.size == 0 or np.iscomplexobj(ka) \
                    or not np.all(np.isfinite(ka)):
                err("rlocus", "k بردار بهره‌های حقیقی متناهی است")
            k = ka.ravel().astype(float)
        else:
            k = np.concatenate([[0.0],
                                np.logspace(-3, 3, 200)])
        n = len(den) - 1
        if n == 0:
            err("rlocus", "سامانه قطب ندارد (مخرج ثابت)")
        num_pad = np.pad(num, (len(den) - len(num), 0))
        r = np.empty((n, len(k)), dtype=complex)
        for j, gain in enumerate(k):
            roots = np.roots(den + gain * num_pad)
            if len(roots) < n:
                roots = np.concatenate(
                    [roots, np.full(n - len(roots), np.inf)])
            r[:, j] = roots
        return multi_out(it, [r, k.reshape(-1, 1)])

    def allmargin_fn(it, a):
        out = delegate("allmargin", it, a)
        d = fields(out)
        if d is None:
            return out
        # No crossover: the margin is Inf and its frequency is
        # NaN, the same convention margin uses for Wcg/Wcp
        # (the original reported Inf frequencies).
        d = dict(d)
        for key in ("GMFrequency", "PMFrequency",
                    "DMFrequency"):
            v = arr(d[key]) if key in d else None
            if v is not None and v.size == 1 and \
                    np.isinf(v.ravel()[0]):
                d[key] = sc(np.nan)
        return make_struct(d)

    def getpeakgain_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("getPeakGain", it, a)
        v = a[0]
        tol, fband = 1e-6, None
        rest = list(a[1:])
        if rest and arr(rest[0]) is not None \
                and arr(rest[0]).size == 2:
            fband = arr(rest[0]).ravel().astype(float)
            rest = rest[1:]
        elif rest and scalar(rest[0]) is not None:
            tol = scalar(rest[0])
            rest = rest[1:]
            if rest and arr(rest[0]) is not None \
                    and arr(rest[0]).size == 2:
                fband = arr(rest[0]).ravel().astype(float)
        ts = ts_of(fields(v))
        if fband is not None:
            lo, hi = float(fband[0]), float(fband[1])
        elif ts != 0:
            lo, hi = 0.0, np.pi / abs(ts)
        else:
            lo, hi = 0.0, np.inf
        # candidate peaks: dense scan + golden refinement;
        # endpoints and the Inf limit compete (D7)
        w_hi = hi if np.isfinite(hi) else 1e8
        w = np.r_[lo, np.logspace(
            np.log10(max(lo, 1e-10)), np.log10(w_hi), 8000),
            hi if np.isfinite(hi) else []]
        w = np.unique(w[(w >= lo) & (w <= w_hi)])
        mag = np.abs(siso_resp("getPeakGain", v, w))
        k = int(np.argmax(mag))
        peak, wpk = float(mag[k]), float(w[k])
        if 0 < k < len(w) - 1:
            x0, x1 = math.log(w[k - 1]), math.log(w[k + 1])
            for _ in range(100):
                m1 = x0 + 0.382 * (x1 - x0)
                m2 = x0 + 0.618 * (x1 - x0)
                f1 = abs(siso_resp("getPeakGain", v,
                                   [math.exp(m1)])[0])
                f2 = abs(siso_resp("getPeakGain", v,
                                   [math.exp(m2)])[0])
                if f1 < f2:
                    x0 = m1
                else:
                    x1 = m2
            wpk = math.exp((x0 + x1) / 2)
            peak = float(abs(siso_resp(
                "getPeakGain", v, [wpk])[0]))
        if not np.isfinite(hi):
            num, den, _, _ = tf_siso("getPeakGain", v)
            lim = 0.0 if len(num) < len(den) else \
                abs(num[0] / den[0]) if len(num) == len(den) \
                else np.inf
            if lim > peak:
                peak, wpk = float(lim), np.inf
        return multi_out(it, [sc(peak), sc(wpk)])

    # ---------- time response core (D3, D4) ----------
    def horizon(name, v):
        ts = ts_of(fields(v))
        p = poles_of(name, v)
        if ts != 0:
            rho = np.max(np.abs(p)) if p.size else 0.0
            if rho >= 1:
                n = 100
            elif rho == 0:
                n = 20
            else:
                n = int(np.clip(math.ceil(
                    math.log(1e-4) / math.log(rho)), 20, 10000))
            return n * abs(ts)
        alpha = np.min(np.abs(p.real)) if p.size else 1.0
        if alpha == 0:
            alpha = np.max(np.abs(p)) if p.size else 1.0
        return 10.0 / alpha if alpha > 0 else 10.0

    def parse_time(name, v, args, i):
        """(t, next_i): scalar Tfinal, vector t, or default."""
        ts = ts_of(fields(v))
        if i < len(args) and scalar(args[i]) is not None:
            tfinal = scalar(args[i])
            if tfinal <= 0:
                err(name, "Tfinal مثبت می‌خواهد")
            if ts != 0:
                n = int(round(tfinal / abs(ts)))
                t = np.arange(n + 1) * abs(ts)
            else:
                t = np.linspace(0, tfinal, 201)
            return t, i + 1
        if i < len(args) and arr(args[i]) is not None \
                and arr(args[i]).size > 1:
            t = arr(args[i]).ravel().astype(float)
            if np.any(np.diff(t) <= 0):
                err(name, "بردار زمان صعودی است")
            return t, i + 1
        T = horizon(name, v)
        if ts != 0:
            n = int(round(T / abs(ts)))
            t = np.arange(n + 1) * abs(ts)
        else:
            t = np.linspace(0, T, 501)
        return t, i

    def simulate(name, v, t, u, x0=None, method="zoh"):
        """y (len,ny), x (len,n).  u is (len,nu) sampled input
        (zero-order hold continuous; difference equation
        discrete).  Delay: discrete shifts the input by whole
        samples; continuous interpolates the delayed input."""
        A, B, C, D, ts, _ = sys_ss(name, v)
        ny, nu, n = C.shape[0], B.shape[1], A.shape[0]
        t = np.asarray(t, float).ravel()
        if u is None:
            u = np.zeros((len(t), nu))
        u = np.asarray(u, float)
        if u.ndim == 1:
            u = u.reshape(-1, 1)
        dl = delay_of(fields(v))
        if ts != 0 and dl:
            k = delay_samples(fields(v))
            if k:
                u = np.vstack([np.zeros((k, nu)), u])[:len(t)] \
                    if k > 0 else u
        elif ts == 0 and dl:
            u = np.column_stack([
                np.interp(t - dl, t, u[:, j],
                          left=u[0, j], right=u[-1, j])
                for j in range(nu)])
        x = np.zeros(n) if x0 is None else \
            np.asarray(x0, float).ravel().copy()
        Y = np.zeros((len(t), ny))
        X = np.zeros((len(t), n))
        if ts != 0:
            step = abs(ts)
            idx = np.rint(t / step).astype(int)
            if np.any(np.abs(t - idx * step)
                      > 1e-7 * np.maximum(1, np.abs(t))):
                err(name, "زمان سامانهٔ گسسته مضرب Ts است")
            # walk every sample from the first index (state is
            # zero before the first requested sample unless x0
            # was given at t(1))
            pos = {int(idx[k]): k for k in range(len(t))}
            for k in range(idx[0], idx[-1] + 1):
                if k in pos:
                    j = pos[k]
                    Y[j] = C @ x + D @ u[j]
                    X[j] = x
                    x = A @ x + B @ u[j]
                else:
                    x = A @ x
            return Y, X
        cache = {}
        for k in range(len(t)):
            Y[k] = C @ x + D @ u[k]
            X[k] = x
            if k + 1 < len(t):
                dt = t[k + 1] - t[k]
                key = (round(dt, 12), method)
                if key not in cache:
                    if method == "foh" and nu:
                        M = np.zeros((n + 2 * nu, n + 2 * nu))
                        M[:n, :n] = A
                        M[:n, n:n + nu] = B
                        M[n:n + nu, n + nu:] = np.eye(nu)
                        E = expm(M * dt)
                        cache[key] = (E[:n, :n], E[:n, n:n + nu],
                                      E[:n, n + nu:])
                    else:
                        M = np.zeros((n + nu, n + nu))
                        M[:n, :n] = A
                        M[:n, n:] = B
                        E = expm(M * dt)
                        cache[key] = (E[:n, :n], E[:n, n:], None)
                Ad, Bd, Fd = cache[key]
                x = Ad @ x + Bd @ u[k]
                if Fd is not None:
                    x = x + Fd @ ((u[k + 1] - u[k]) / dt)
        return Y, X

    def steady_x(name, v, u_const):
        A, B, C, D, ts, _ = sys_ss(name, v)
        M = -A if ts == 0 else np.eye(A.shape[0]) - A
        try:
            return np.linalg.solve(M, B @ u_const) \
                if ts != 0 else np.linalg.solve(-A, B @ u_const)
        except np.linalg.LinAlgError:
            return np.zeros(A.shape[0])

    def response_out(it, name, v, t, Y, X, want_x):
        ny, nu = io_size(name, v)
        if Y.ndim == 3:  # (len, ny, nu) per input channel
            y = Y[:, :, 0] if nu == 1 else Y
        else:
            y = Y
        outs = [y, col(t)]
        if want_x:
            if not fields(v).get("A") is not None:
                err(name, "خروجی سوم (حالت) فقط برای سامانهٔ "
                          "فضای حالت است")
            outs.append(X)
        return multi_out(it, outs)

    def step_impulse(name, it, a):
        if not a or not is_sys(a[0]):
            return delegate(name, it, a)
        v = a[0]
        A, B, C, D, ts, is_ss = sys_ss(name, v)
        ny, nu = C.shape[0], B.shape[1]
        amp, offset = 1.0, 0.0
        rest = list(a[1:])
        opts = None
        if rest and is_options(rest[-1],
                               "step" if name == "step"
                               else "impulse"):
            opts = fields(rest.pop())
            offset = scalar(opts.get("InputOffset",
                                     sc(0))) or 0.0
            if name == "step":
                amp = scalar(opts.get("StepAmplitude",
                                      sc(1)))
                amp = 1.0 if amp is None else amp
        t, _ = parse_time(name, v, rest, 0)
        # step/impulse input acts at t=0 even when the requested
        # time vector starts later (step 1282, corpus
        # control/01): simulate from 0, slice back afterwards
        t_req = t
        if len(t) and t[0] > 0:
            t = np.concatenate([[0.0], t])
        want_x = nout(it) >= 3
        if want_x and not is_ss:
            err(name, "خروجی سوم (حالت) فقط برای سامانهٔ "
                      "فضای حالت است")
        if name == "impulse" and ts == 0 and np.any(D != 0):
            err(name, "پاسخ ضربهٔ سامانهٔ biproper دلتای "
                      "دیراک دارد و بردار متناهی نیست")
        Ys, Xs = [], []
        for j in range(nu):
            u = np.zeros((len(t), nu))
            if name == "step":
                u[:, j] = offset + amp * (t >= 0)
                x0 = steady_x(name, v,
                              offset * np.eye(nu)[:, j]) \
                    if offset else None
                # before t=0 the input is the offset alone
                u[t < 0, j] = offset
            else:
                if ts != 0:
                    k0 = int(np.argmin(np.abs(t)))
                    if abs(t[k0]) < 1e-12:
                        u[k0, j] = offset + 1.0 / abs(ts)
                    u[:, j] += offset * (t >= 0)
                    u[t < 0, j] = offset
                else:
                    u[:, j] = offset * (t >= 0)
                    u[t < 0, j] = offset
                x0 = steady_x(name, v,
                              offset * np.eye(nu)[:, j]) \
                    if offset else None
                if ts == 0:
                    # Dirac: x(0+) = B e_j, then free response;
                    # simulate from t=0 with that state
                    tt = np.maximum(t, 0)
                    x_start = (x0 if x0 is not None
                               else np.zeros(A.shape[0])) \
                        + B[:, j]
                    Y, X = simulate(name, v, tt, u, x_start)
                    Y[t < 0] = (C @ (x0 if x0 is not None
                                     else np.zeros(A.shape[0]))
                                + D @ (offset
                                       * np.eye(nu)[:, j]))
                    X[t < 0] = x0 if x0 is not None else 0
                    Ys.append(Y)
                    Xs.append(X)
                    continue
            Y, X = simulate(name, v, t, u, x0)
            Ys.append(Y)
            Xs.append(X)
        Y = np.stack(Ys, axis=2) if nu > 1 else Ys[0]
        X = Xs[0]
        if len(t) > len(t_req):
            Y, X, t = Y[1:], X[1:], t_req
        return response_out(it, name, v, t, Y, X, want_x)

    def step_fn(it, a):
        return step_impulse("step", it, a)

    def impulse_fn(it, a):
        return step_impulse("impulse", it, a)

    def initial_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("initial", it, a)
        v = a[0]
        A, B, C, D, ts, is_ss = sys_ss("initial", v)
        if len(a) < 2 or arr(a[1]) is None:
            err("initial", "حالت آغازین x0 می‌خواهد")
        x0 = arr(a[1]).ravel().astype(float)
        if x0.size != A.shape[0]:
            err("initial", "x0 به‌اندازهٔ حالت‌هاست")
        t, _ = parse_time("initial", v, list(a[2:]), 0)
        Y, X = simulate("initial", v, t, None, x0)
        return response_out(it, "initial", v, t, Y, X,
                            nout(it) >= 3)

    def lsim_fn(it, a):
        if not a or not is_sys(a[0]):
            return delegate("lsim", it, a)
        v = a[0]
        A, B, C, D, ts, is_ss = sys_ss("lsim", v)
        ny, nu = C.shape[0], B.shape[1]
        if len(a) < 3:
            err("lsim", "lsim(sys,u,t) می‌خواهد")
        u = arr(a[1])
        t = arr(a[2])
        if u is None or t is None:
            return delegate("lsim", it, a)
        t = t.ravel().astype(float)
        if u.ndim == 1:
            u = u.reshape(-1, 1)
        if u.shape[0] == nu and u.shape[1] == len(t) \
                and u.shape[0] != len(t):
            u = u.T
        if u.shape != (len(t), nu):
            err("lsim", "u باید len(t) سطر و به‌اندازهٔ "
                        "ورودی‌ها ستون داشته باشد")
        if np.any(np.diff(t) <= 0):
            err("lsim", "بردار زمان صعودی است")
        x0, method = None, "foh"
        for extra in a[3:]:
            if text(extra) is not None:
                method = text(extra).lower()
                if method not in ("zoh", "foh"):
                    err("lsim", f"روش نامعتبر: {method!r}")
            elif arr(extra) is not None:
                x0 = arr(extra).ravel().astype(float)
        want_x = nout(it) >= 3
        if want_x and not is_ss:
            err("lsim", "خروجی سوم (حالت) فقط برای سامانهٔ "
                        "فضای حالت است")
        Y, X = simulate("lsim", v, t, u, x0, method)
        return response_out(it, "lsim", v, t, Y, X, want_x)

    # ---------- stepinfo (D11) ----------
    def stepinfo_calc(y, t, yfinal, yinit, refine=False):
        y = np.asarray(y, float).ravel()
        t = np.asarray(t, float).ravel()
        span = yfinal - yinit
        if span == 0:
            err("stepinfo", "مقدار نهایی با آغازین یکی است")

        def cross(level, rising=True):
            # first interpolated crossing of level
            for k in range(len(t) - 1):
                d0, d1 = y[k] - level, y[k + 1] - level
                if d0 == 0:
                    return t[k]
                if d0 * d1 < 0:
                    return t[k] + (t[k + 1] - t[k]) * \
                        d0 / (d0 - d1)
            return np.nan
        lo = yinit + 0.1 * span
        hi = yinit + 0.9 * span
        rise = cross(hi) - cross(lo)
        # peak: grid max in the direction of the step, refined
        # parabolically when interior
        sgn = 1.0 if span > 0 else -1.0
        k = int(np.argmax(sgn * y))
        peak, peak_t = float(y[k]), float(t[k])
        if refine and 0 < k < len(t) - 1:
            y0, y1, y2 = sgn * y[k - 1], sgn * y[k], sgn * y[k + 1]
            den = y0 - 2 * y1 + y2
            if den < 0 and y1 > y0 and y1 > y2:
                frac = 0.5 * (y0 - y2) / den
                if abs(frac) <= 1:
                    dt = t[k + 1] - t[k]
                    peak_t = float(t[k] + frac * dt)
                    peak = float(sgn * (y1 - 0.25 * (y0 - y2)
                                        * frac))
        overshoot = max(0.0, sgn * (peak - yfinal)
                        / abs(span) * 100)
        under = max(0.0, (yinit - np.min(y)) / abs(span) * 100) \
            if span > 0 else \
            max(0.0, (np.max(y) - yinit) / abs(span) * 100)
        # settling: last exit from the 2% band, interpolated
        band = 0.02 * abs(span)
        outside = np.nonzero(np.abs(y - yfinal) > band)[0]
        if len(outside) == 0:
            settling = float(t[0])
        elif outside[-1] >= len(t) - 1:
            settling = np.inf
        else:
            k = outside[-1]
            level = yfinal + band * np.sign(y[k] - yfinal)
            d0, d1 = y[k] - level, y[k + 1] - level
            settling = float(t[k] + (t[k + 1] - t[k])
                             * d0 / (d0 - d1)) if d0 != d1 \
                else float(t[k + 1])
        return {"RiseTime": sc(rise),
                "SettlingTime": sc(settling),
                "Overshoot": sc(overshoot),
                "Undershoot": sc(under),
                "Peak": sc(peak),
                "PeakTime": sc(peak_t),
                "SteadyState": sc(yfinal)}

    def stepinfo_fn(it, a):
        if not a:
            return delegate("stepinfo", it, a)
        if is_sys(a[0]):
            v = a[0]
            if io_size("stepinfo", v) != (1, 1):
                err("stepinfo", "سامانهٔ SISO می‌خواهد")
            ts = ts_of(fields(v))
            T = horizon("stepinfo", v) * 1.2
            if ts != 0:
                n = int(np.clip(round(T / abs(ts)), 50, 200000))
                t = np.arange(n + 1) * abs(ts)
            else:
                t = np.linspace(0, T, 20001)
            u = np.ones((len(t), 1))
            Y, X = simulate("stepinfo", v, t, u)
            y = Y[:, 0]
            yfinal = float(dcgain_mat("stepinfo", v)[0, 0])
            if not np.isfinite(yfinal):
                yfinal = float(y[-1])
            return make_struct(stepinfo_calc(y, t, yfinal, 0.0,
                                             refine=True))
        y = arr(a[0])
        if y is None or len(a) < 2 or arr(a[1]) is None:
            return delegate("stepinfo", it, a)
        yv, t = y.ravel().astype(float), \
            arr(a[1]).ravel().astype(float)
        if yv.size != t.size:
            err("stepinfo", "y و t هم‌اندازه‌اند")
        yfinal = scalar(a[2]) if len(a) >= 3 else None
        yinit = scalar(a[3]) if len(a) >= 4 else None
        if yfinal is None:
            yfinal = float(yv[-1])
        if yinit is None:
            yinit = 0.0
        return make_struct(stepinfo_calc(yv, t, yfinal, yinit))

    def lsiminfo_fn(it, a):
        if len(a) in (2, 3) and arr(a[0]) is not None \
                and arr(a[1]) is not None:
            y = arr(a[0]).ravel().astype(float)
            t = arr(a[1]).ravel().astype(float)
            if y.size != t.size or y.size == 0:
                err("lsiminfo", "y و t هم‌طول و ناتهی‌اند")
            yfinal = scalar(a[2]) if len(a) == 3 else None
            if yfinal is None:
                yfinal = float(y[-1])
            band = 0.02 * abs(yfinal) if yfinal != 0 \
                else 0.02 * float(np.max(np.abs(y)))
            outside = np.nonzero(np.abs(y - yfinal) > band)[0]
            if len(outside) == 0:
                settling = float(t[0])
            elif outside[-1] >= len(y) - 1:
                settling = float("nan")
            else:
                k = outside[-1]
                level = yfinal + band * np.sign(y[k] - yfinal)
                d0, d1 = y[k] - level, y[k + 1] - level
                settling = float(t[k] + (t[k + 1] - t[k])
                                 * d0 / (d0 - d1))
            imin, imax = int(np.argmin(y)), int(np.argmax(y))
            return make_struct({
                "SettlingTime": sc(settling),
                "Min": sc(y[imin]), "MinTime": sc(t[imin]),
                "Max": sc(y[imax]), "MaxTime": sc(t[imax])})
        return delegate("lsiminfo", it, a)

    # ---------- gensig (D12) ----------
    def gensig_fn(it, a):
        if not a or text(a[0]) is None:
            return delegate("gensig", it, a)
        kind = text(a[0]).lower()
        if kind not in ("sin", "square", "pulse"):
            err("gensig", f"نوع سیگنال نامعتبر: {kind!r}")
        if len(a) < 2 or scalar(a[1]) is None:
            err("gensig", "دورهٔ تناوب می‌خواهد")
        tau = scalar(a[1])
        dur = scalar(a[2]) if len(a) >= 3 else 5 * tau
        ts = scalar(a[3]) if len(a) >= 4 else tau / 64
        if tau <= 0 or dur < 0 or ts <= 0:
            err("gensig", "دوره و Ts مثبت‌اند")
        n = int(math.floor(dur / ts + 1e-9))
        t = np.arange(n + 1) * ts
        phase = np.mod(t, tau)
        # snap floating residue at period boundaries
        phase = np.where(np.minimum(phase, tau - phase)
                         < 1e-9 * tau, 0.0, phase)
        if kind == "sin":
            u = np.sin(2 * np.pi * t / tau)
        elif kind == "square":
            # documented: unit amplitude, baseline 0, u(1)=0;
            # 0 first half-period, 1 second half
            u = (phase >= tau / 2 - 1e-9 * tau).astype(float)
        else:
            u = (phase < ts * (1 - 1e-9)).astype(float)
        return multi_out(it, [col(u), col(t)])

    # ---------- c2d / pade (D10) ----------
    def c2d_fn(it, a):
        if len(a) >= 2 and is_sys(a[0]) \
                and scalar(a[1]) is not None:
            v, ts_new = a[0], scalar(a[1])
            if ts_new <= 0:
                err("c2d", "Ts مثبت می‌خواهد")
            method, prewarp = "zoh", None
            rest = list(a[2:])
            if rest and is_options(rest[0], "c2d"):
                o = fields(rest.pop(0))
                method = (text(o.get("Method")) or "zoh").lower()
                pf = scalar(o.get("PrewarpFrequency", sc(0)))
                if pf:
                    prewarp = pf
            if rest and text(rest[0]) is not None:
                method = text(rest.pop(0)).lower()
            if rest and scalar(rest[0]) is not None:
                prewarp = scalar(rest.pop(0))
            if method == "prewarp":
                method = "tustin"
            d = fields(v)
            if ts_of(d) != 0:
                err("c2d", "سامانه از پیش گسسته است (d2d "
                           "به کار رود)")
            if "A" in d or io_size("c2d", v) != (1, 1):
                A, B, C, D, _, _ = sys_ss("c2d", v)
                if method == "zoh":
                    n, nu = A.shape[0], B.shape[1]
                    M = np.zeros((n + nu, n + nu))
                    M[:n, :n] = A
                    M[:n, n:] = B
                    E = expm(M * ts_new)
                    Ad, Bd = E[:n, :n], E[:n, n:]
                elif method == "tustin":
                    c = 2 / ts_new if prewarp is None else \
                        prewarp / math.tan(prewarp * ts_new / 2)
                    I = np.eye(A.shape[0])
                    Ad = np.linalg.solve(c * I - A, c * I + A)
                    Bd = np.linalg.solve(c * I - A, 2 * B)
                    # exact bilinear output equation:
                    # y = (C + C(cI-A)^-1 A) x
                    #     + (D + C(cI-A)^-1 B) u
                    Ci = C @ np.linalg.inv(c * I - A)
                    C, D = C + Ci @ A, D + Ci @ B
                else:
                    err("c2d", f"روش {method!r} برای MIMO "
                               "پشتیبانی نمی‌شود")
                extra = {}
                dl = delay_of(d)
                if dl:
                    extra["InputDelay"] = sc(
                        int(round(dl / ts_new)))
                return make_ss(Ad, Bd, C, D, ts_new, extra)
            # SISO: existing exact methods, options translated
            if prewarp is not None:
                args = [v, sc(ts_new), "prewarp", sc(prewarp)]
            else:
                args = [v, sc(ts_new), method]
            out = ORIG["c2d"](it, args)
            dl = delay_of(d)
            if dl and is_sys(out):
                out = copy_sys(out, InputDelay=sc(
                    int(round(dl / ts_new))))
            return out
        return delegate("c2d", it, a)

    def pade_coeffs(T, N):
        # e^{-Ts} ~ P(-s)/P(s), P(s)=sum c_k s^k
        c = [math.factorial(2 * N - k) * math.factorial(N)
             / (math.factorial(2 * N) * math.factorial(k)
                * math.factorial(N - k)) * T ** k
             for k in range(N + 1)]
        den = np.array(c[::-1])          # descending powers
        num = den * (-1.0) ** np.arange(N, -1, -1)
        return num / den[0], den / den[0]

    def pade_fn(it, a):
        if a and is_sys(a[0]):
            v = a[0]
            N = int(scalar(a[1])) if len(a) >= 2 \
                and scalar(a[1]) is not None else 1
            if N < 1:
                err("pade", "مرتبهٔ پده مثبت است")
            d = fields(v)
            dl = delay_of(d)
            if dl == 0:
                # documented: pade replaces the delays of sys;
                # no delay, no change (catalogue claim rejected)
                return v
            if ts_of(d) != 0:
                err("pade", "پده برای تأخیر پیوسته است")
            pn, pd = pade_coeffs(dl, N)
            extra = extra_fields(
                d, drop=("InputDelay", "OutputDelay",
                         "ioDelay"))
            if "A" in d:
                A, B, C, D, ts, _ = sys_ss("pade", v)
                pa, pb, pc, pdd = realisation(pn, pd)
                # series: pade after sys (SISO delay channel)
                if B.shape[1] != 1 or C.shape[0] != 1:
                    err("pade", "تأخیر MIMO پشتیبانی نمی‌شود")
                return sys_series(
                    make_tf(pn, pd, 0.0),
                    make_ss(A, B, C, D, ts, extra))
            num, den, ts, _ = tf_siso("pade", v)
            return make_tf(trim(np.convolve(num, pn)),
                           trim(np.convolve(den, pd)), ts, extra)
        return delegate("pade", it, a)

    # ---------- design (D8) ----------
    def care(A, B, Q, R, N=None):
        solve = H["lazy_attr"]("scipy.linalg",
                               "solve_continuous_are")
        return solve(A, B, Q, R, s=N) if N is not None \
            else solve(A, B, Q, R)

    def dare(A, B, Q, R, N=None):
        solve = H["lazy_attr"]("scipy.linalg",
                               "solve_discrete_are")
        return solve(A, B, Q, R, s=N) if N is not None \
            else solve(A, B, Q, R)

    def gain_mat(name, v, shape=None):
        a = arr(v)
        if a is None:
            err(name, "ماتریس وزن می‌خواهد")
        a = a.astype(float)
        if a.ndim == 1:
            a = a.reshape(1, -1)
        return a

    def lqr_fn(it, a):
        if a and is_sys(a[0]):
            A, B, C, D, ts, _ = sys_ss("lqr", a[0])
            if len(a) < 3:
                err("lqr", "lqr(sys,Q,R) می‌خواهد")
            Q = gain_mat("lqr", a[1])
            R = gain_mat("lqr", a[2])
            N = gain_mat("lqr", a[3]) if len(a) >= 4 else None
            if ts == 0:
                S = care(A, B, Q, R, N)
                K = np.linalg.solve(
                    R, B.T @ S + (N.T if N is not None else 0))
            else:
                S = dare(A, B, Q, R, N)
                K = np.linalg.solve(
                    R + B.T @ S @ B,
                    B.T @ S @ A + (N.T if N is not None else 0))
            e = np.linalg.eigvals(A - B @ K)
            return multi_out(it, [K, S, col(e)])
        return delegate("lqr", it, a)

    def split_qxu(name, M, n, m):
        M = gain_mat(name, M)
        if M.shape != (n + m, n + m):
            err(name, "ماتریس وزن ابعاد نمی‌خواند")
        return M[:n, :n], M[:n, n:], M[n:, n:]

    def regulator(A, B, C, D, K, L, ts):
        Ac = A - B @ K - L @ C + L @ D @ K
        return make_ss(Ac, L, -K, np.zeros((K.shape[0],
                                            L.shape[1])), ts)

    def lqg_fn(it, a):
        if a and is_sys(a[0]):
            A, B, C, D, ts, _ = sys_ss("lqg", a[0])
            if len(a) < 3:
                err("lqg", "lqg(sys,QXU,QWV) می‌خواهد")
            n, m, p = A.shape[0], B.shape[1], C.shape[0]
            Q, N, R = split_qxu("lqg", a[1], n, m)
            Qn, Nn, Rn = split_qxu("lqg", a[2], n, p)
            if ts == 0:
                S = care(A, B, Q, R, N)
                K = np.linalg.solve(R, B.T @ S + N.T)
                P = care(A.T, C.T, Qn, Rn, Nn)
                L = np.linalg.solve(Rn, C @ P + Nn.T).T
            else:
                S = dare(A, B, Q, R, N)
                K = np.linalg.solve(R + B.T @ S @ B,
                                    B.T @ S @ A + N.T)
                P = dare(A.T, C.T, Qn, Rn, Nn)
                L = A @ P @ C.T @ np.linalg.inv(
                    C @ P @ C.T + Rn)
            return regulator(A, B, C, D, K, L, ts)
        return delegate("lqg", it, a)

    def reg_fn(it, a):
        if len(a) >= 3 and is_sys(a[0]):
            A, B, C, D, ts, _ = sys_ss("reg", a[0])
            K = gain_mat("reg", a[1])
            L = gain_mat("reg", a[2])
            return regulator(A, B, C, D, K, L, ts)
        return delegate("reg", it, a)

    def estimator(A, B, C, D, L, ts, sensors, known):
        """Documented estim/kalman I/O: inputs [u_known;
        y_sensors], outputs [yhat; xhat]."""
        n = A.shape[0]
        Cs = C[sensors, :]
        Bk = B[:, known] if known else np.zeros((n, 0))
        Dsk = D[np.ix_(sensors, known)] if known else \
            np.zeros((len(sensors), 0))
        Ae = A - L @ Cs
        Be = np.hstack([Bk - L @ Dsk, L])
        Ce = np.vstack([C, np.eye(n)])
        De = np.zeros((C.shape[0] + n, len(known)
                       + len(sensors)))
        if known:
            De[:C.shape[0], :len(known)] = D[:, known]
        return make_ss(Ae, Be, Ce, De, ts)

    def kalman_fn(it, a):
        if a and is_sys(a[0]):
            A, B, C, D, ts, _ = sys_ss("kalman", a[0])
            if len(a) < 3:
                err("kalman", "kalman(sys,Qn,Rn) می‌خواهد")
            Qn = gain_mat("kalman", a[1])
            Rn = gain_mat("kalman", a[2])
            Nn = gain_mat("kalman", a[3]) if len(a) >= 4 \
                else np.zeros((A.shape[0], C.shape[0]))
            if ts == 0:
                P = care(A.T, C.T, Qn, Rn, Nn)
                L = np.linalg.solve(Rn, C @ P + Nn.T).T
            else:
                P = dare(A.T, C.T, Qn, Rn, Nn)
                L = A @ P @ C.T @ np.linalg.inv(
                    C @ P @ C.T + Rn)
            kest = estimator(A, B, C, D, L, ts,
                             list(range(C.shape[0])),
                             list(range(B.shape[1])))
            return multi_out(it, [kest, L, P, L])
        return delegate("kalman", it, a)

    def estim_fn(it, a):
        if a and is_sys(a[0]):
            A, B, C, D, ts, _ = sys_ss("estim", a[0])
            if len(a) < 2:
                err("estim", "estim(sys,L) می‌خواهد")
            L = gain_mat("estim", a[1])
            sensors = list(range(C.shape[0]))
            known = []
            if len(a) >= 3 and arr(a[2]) is not None:
                sensors = [int(x) - 1
                           for x in arr(a[2]).ravel()]
            if len(a) >= 4 and arr(a[3]) is not None:
                known = [int(x) - 1
                         for x in arr(a[3]).ravel()]
            if L.shape != (A.shape[0], len(sensors)):
                err("estim", "L ابعاد نمی‌خواند")
            return estimator(A, B, C, D, L, ts, sensors, known)
        return delegate("estim", it, a)

    # operator hook for mr.py (D1); None-safe when absent.
    # capture predecessors first so misses delegate down the
    # chain in any lazy load order
    PREV_SYS_BINOP = getattr(_mr, "_SYS_BINOP_HOOK", None)
    PREV_SYS_UNOP = getattr(_mr, "_SYS_UNOP_HOOK", None)
    _mr._SYS_BINOP_HOOK = sys_binop
    _mr._SYS_UNOP_HOOK = sys_unop

    def entry(name, fn, note=None, arity=None, help_text=None):
        text = help_text if help_text is not None \
            else HELP.get(name, name)
        if note:
            text = text + "\n" + note
        return (fn, text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "کنترل"))

    return {
        "tf": entry("tf", tf_fn,
                    "tf('s') و tf('z',Ts) و جفت نام-مقدار "
                    "(InputDelay و Variable 'z^-1') و صورت "
                    "سلولی MIMO و tf ناسره و Ts=-1 نیز هست."),
        "zpk": entry("zpk", zpk_fn,
                     "zpk('s') و zpk('z',Ts) و نام-مقدار نیز "
                     "هست."),
        "ss": entry("ss", ss_fn,
                    "ss(A,B,C,D,Ts,'InputDelay',d) و Ts=-1 نیز "
                    "هست."),
        "pid": entry("pid", pid_fn,
                     "pid(Kp,Ki,Kd,Tf,Ts) گسسته با IFormula و "
                     "DFormula نیز هست."),
        "pidtune": entry("pidtune", pidtune_fn,
                         "خروجی شیء pid است و piddata آن را "
                         "می‌خواند."),
        "piddata": entry("piddata", piddata_fn),
        "step": entry("step", step_fn, help_text=(
            "[y, t] = step(sys)  یا  step(sys, t)  یا  "
            "step(sys, Tfinal)\n"
            "پاسخ پلهٔ سامانه؛ [y,t,x] برای سامانهٔ فضای "
            "حالت مسیر حالت را می‌دهد و مشخصات با stepinfo "
            "گرفته می‌شود. گسسته معادلهٔ تفاضلی است و "
            "stepDataOptions دامنه و آفست را می‌نشاند.\n"
            "مثال: [y, t] = step(tf(1, [1 1]), 0:0.5:2)")),
        "impulse": entry("impulse", impulse_fn,
                         "impulse(sys,Tfinal) و [y,t,x] برای "
                         "ss؛ گسسته پاسخ پالس واحدسطح با "
                         "ارتفاع 1/Ts است.", arity=(-1, 3)),
        "initial": entry("initial", initial_fn,
                         "initial(sys,x0,Tfinal) و پاسخ گسسته "
                         "نیز هست."),
        "lsim": entry("lsim", lsim_fn,
                      "پاسخ گسسته معادلهٔ تفاضلی است؛ خروجی "
                      "حالت فقط برای ss."),
        "stepinfo": entry("stepinfo", stepinfo_fn,
                          "stepinfo(y,t,yfinal,yinit) و قلهٔ "
                          "پالایش‌شده بیرون از شبکه نیز هست."),
        "lsiminfo": entry("lsiminfo", lsiminfo_fn),
        "bode": entry("bode", bode_fn,
                      "گسسته روی z=exp(jwTs) تا نایکویست و "
                      "فاز پیوسته از فرکانس پایین."),
        "nyquist": entry("nyquist", nyquist_fn,
                         "گسسته روی دایرهٔ واحد."),
        "nichols": entry("nichols", nichols_fn,
                        "گسسته روی دایرهٔ واحد و فاز پیوسته."),
        "margin": entry("margin", margin_fn,
                        "گسسته تا نایکویست و فاز پیوسته؛ "
                        "حاشیهٔ فاز پیچش 360 نمی‌خورد."),
        "sigma": entry("sigma", sigma_fn,
                       "MIMO: مقادیر تکین هر فرکانس در یک "
                       "سطر."),
        "freqresp": entry("freqresp", freqresp_fn),
        "evalfr": entry("evalfr", evalfr_fn,
                        "evalfr(sys,Inf) حد ضریب پیشرو است."),
        "sysbandwidth": entry("sysbandwidth", bandwidth_fn,
                              "همان bandwidth؛ افت لفظی دسی‌بل "
                              "(‎-3dB یعنی 70.79٪)."),
        "bandwidth": entry("bandwidth", bandwidth_fn,
                           "bandwidth(sys,dbdrop) افت دسی‌بل "
                           "را می‌خواند."),
        "getPeakGain": entry("getPeakGain", getpeakgain_fn,
                             "getPeakGain(sys,tol,fband) باند "
                             "فرکانسی را می‌خواند."),
        "dcgain": entry("dcgain", dcgain_fn,
                        "MIMO و frd و Ts=-1 نیز هست."),
        "size": entry("size", size_fn,
                      "size(sys) برابر [ny nu] است."),
        "blkdiag": entry("blkdiag", blkdiag_fn,
                         "سامانه‌ها را نیز می‌پذیرد."),
        "stack": entry("stack", stack_fn,
                       "stack(1,G,H) و stack(2,G,H) سامانه‌ای "
                       "نیز هست."),
        "append": entry("append", append_fn),
        "rlocus": entry("rlocus", rlocus_fn,
                        "ستون j از r ریشه‌های حلقه‌بسته برای "
                        "بهرهٔ k(j) است و k ستونی است."),
        "allmargin": entry("allmargin", allmargin_fn,
                           "بی‌تقاطع، بسامد حاشیه NaN است "
                           "(نه Inf)."),
        "feedback": entry("feedback", feedback_fn),
        "series": entry("series", series_fn),
        "parallel": entry("parallel", parallel_fn),
        "inv": entry("inv", inv_fn,
                     "inv(sys) معکوس سامانه است."),
        "pole": entry("pole", pole_fn,
                      "ورودی غیرسامانه خطاست."),
        "zero": entry("zero", zero_fn,
                      "ورودی غیرسامانه خطاست."),
        "tzero": entry("tzero", tzero_fn),
        "order": entry("order", order_fn),
        "isstable": entry("isstable", isstable_fn,
                          "MIMO و Ts=-1 نیز هست؛ صورت ماتریسی "
                          "می‌ماند."),
        "isdt": entry("isdt", isdt_fn, "Ts=-1 گسسته است."),
        "isct": entry("isct", isct_fn),
        "isproper": entry("isproper", isproper_fn),
        "issiso": entry("issiso", issiso_fn),
        "tfdata": entry("tfdata", tfdata_fn,
                        "صورت سلولی MIMO نیز هست."),
        "zpkdata": entry("zpkdata", zpkdata_fn),
        "damp": entry("damp", damp_fn,
                      "MIMO و Ts=-1 نیز هست."),
        "c2d": entry("c2d", c2d_fn,
                     "c2d(sys,Ts,c2dOptions(...)) و MIMO نیز "
                     "هست."),
        "pade": entry("pade", pade_fn,
                      "pade(sys,N) تأخیرهای sys را با تقریب "
                      "پده جایگزین می‌کند؛ بی‌تأخیر، خود sys."),
        "gensig": entry("gensig", gensig_fn,
                        "مربع 0 سپس 1 است (دامنهٔ واحد، "
                        "u(1)=0)؛ پالس هر دوره یک بار."),
        "lqr": entry("lqr", lqr_fn, "lqr(sys,Q,R) نیز هست."),
        "lqg": entry("lqg", lqg_fn,
                     "lqg(sys,QXU,QWV) کنترل‌کنندهٔ ss "
                     "می‌دهد."),
        "reg": entry("reg", reg_fn),
        "kalman": entry("kalman", kalman_fn,
                        "kalman(sys,Qn,Rn) برآوردگر ss با "
                        "خروجی [yhat;xhat] می‌دهد."),
        "estim": entry("estim", estim_fn,
                       "estim(sys,L,sensors,known) با خروجی "
                       "[yhat;xhat]."),
    }
