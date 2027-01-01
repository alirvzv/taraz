# -*- coding: utf-8 -*-
"""گام ۵۵۷ — رسیدگی به کاتالوگ D1 تا D8 هستهٔ UAV Toolbox
گام ۵۵۴.

قراردادها از صفحه‌های رسمی MathWorks خوانده شد:
uavWaypointFollower شیء سیستمی است و Object Functions آن
step و release و reset است و فراخوانی مستقیم
wf(currentPose,lookaheadDistance) هفت خروجی مستند دارد؛
uavPlatform با move و read و updateMesh و addGeoFence و
checkPermission و addWind و removeWind و windDetails و
windVelocity و windAngularRate و Trajectory از گونهٔ
waypointTrajectory یا polynomialTrajectory و برابری
ReferenceFrame سکو و مسیر؛ بردار حرکت شانزده‌عضوی
[position velocity acceleration orientation
angularVelocity] از مثال مستند move؛ derivative مدل
راهنمایی با derivative(model,s,u,e) و مثال‌های multirotor
و fixedwing؛ uavMission با Frame از Global و LocalENU و
HomeLocation و InitialYaw و Speed و NumMissionItems و
مثال مستند Frame برابر LocalENU و HomeLocation برابر
[0 0 0] و InitialYaw برابر 0 و Speed برابر 5 و
addTakeoff(mission,altitude) با Pitch و Yaw پیش‌فرض NaN
و addWaypoint و addChangeSpeed و addLoiter و addHover و
addLand و InsertAtRow؛ waypointTrajectory با SampleRate
پیش‌فرض 100 و SamplesPerFrame پیش‌فرض 1 و ReferenceFrame
پیش‌فرض NED و lookupPose با خروجی‌های position و
orientation و velocity و acceleration و angularVelocity
و NaN بیرون بازهٔ عمر مسیر؛ polynomialTrajectory(pp)؛
multirotorMissionParser با TransitionRadius و
TakeoffSpeed و fixedwingMissionParser با
TransitionRadius و TakeoffPitch و parse(parser,mission)
و مثال TransitionRadius برابر 2 و TakeoffSpeed برابر 2
و TransitionRadius برابر 15 و TakeoffPitch برابر 10؛
addMesh با گونه‌های cylinder و surface و terrain و
polygon و buildings و unreal scene و custom با هندسهٔ
{vertices,faces} و مثال terrain با gmted2010 و buildings
با فایل OSM و custom با نقاط و وجوه STL؛
uavWindTurbulence با طیف فون‌کارمان و مراجع MIL-F-8785C
و MIL-HDBK-1797 و MIL-HDBK-1797B و نیاز جعبه‌ابزار
هوافضا برای شبیه‌سازی؛ updateSensors(scene) و
read(sensor) با [isUpdated,time,reading] و show3D(scene)
با [ax,plotFrames]؛ addGeoFence(platform,type,geometries,
permission) با polygon از {corners,[zmin zmax]} و
cylinder از {[x y height]} و checkPermission(platform
[,position])؛ updateMesh(platform,type,geometries,color,
position,orientation) و صورت offset چهار در چهار؛
terrainHeight(scene,x,y)؛ removeWind و windAngularRate.
ثبت با glob خودکار ext_*.py است و این ماژول پس از
ext_fuzz554 و ext_compat553 بار می‌شود؛ overrideها برای
حالت‌های غیر UAV به پیاده‌سازی پیشین واگذار می‌کنند و
mr.py دست نخورده است. شیءها struct نشانگردار
UAVClass554 گام ۵۵۴‌اند.

D1 نیمه: دیسپچ step(wf,pose,lookahead) و reset و
release و isLocked دنبال‌کننده نشست. مانده: فراخوانی
مستقیم wf(pose,lookahead) در مفسر نمایه‌سازی ساختار است
و بدون تغییر mr.py ممکن نیست؛ پینش در نگهبان این گام
است.
D2 پین می‌ماند: سازندهٔ بی‌پرانتز بدون تغییر mr.py ممکن
نیست.
D3 نیمه: derivative برای multirotor و fixedwing و
read و move برای uavPlatform و read برای uavSensor و
class نشست. مانده: lla خروجی دوم read با تقریب تخت‌زمین
از ReferenceLocation است و برابری با MATLAB زنده وارسی
نشده است.
D4 نیمه: uavMission و addTakeoff و addWaypoint و
addLand و addChangeSpeed و addLoiter و addHover و
waypointTrajectory و polynomialTrajectory و
multirotorMissionParser و fixedwingMissionParser و
parse و lookupPose و مسیر Trajectory سکو ساخته شد.
مانده‌های برچسب‌خورده: درون‌یابی waypointTrajectory
هرمیتی مکعبی این پیاده‌سازی است نه اسپلاین سند؛
parse تقریب هندسی سرعت ثابت است نه مسیر چندجمله‌ای
درجهٔ نه سند؛ پیش‌فرض‌های پارسرها و Speed و Frame
مأموریت در صفحه‌های خوانده‌شده نیامد و انتخاب این
پیاده‌سازی است؛ PlanFile مأموریت ساخته نشد.
D5 نیمه: مش custom با {vertices,faces} و پرتوافکنی
مثلثی لیدار و uavWindTurbulence با ویژگی‌های مستند و
addWind و سهم باد آن ساخته شد. مانده: terrain و
buildings و unreal scene دادهٔ بیرونی می‌خواهد و
ساخته نشد؛ تلاطم فیلتر شکل‌دهندهٔ فون‌کارمان سند نیست
و نویز پالودهٔ بذردار این پیاده‌سازی است و برابری
آماری با MATLAB وارسی نشده است.
D6 نیمه: نام مستعار جهش را می‌بیند و class و isa و
isobject و fieldnames و properties و disp و copy برای
شیءهای UAV درست شد. مانده: حفاظت ویژگی‌های
فقط‌خواندنی و انتساب ویژگی از راه alias در مفسر ممکن
نیست.
D7 نیمه: updateSensors و show3D و addGeoFence و
checkPermission و updateMesh و terrainHeight و
windAngularRate و removeWind و windDetails ساخته شد.
مانده: show3D گرافیک واقعی نمی‌کشد و دستهٔ ساختاری
برمی‌گرداند؛ terrainHeight بدون مش terrain صفر است و
از مش‌های polygon و cylinder و surface و custom
بلندترین سطح را می‌گیرد؛ خوانش gps و ins در
updateSensors شکل خروجی سند را ندارد.
D8 جزئی، بی‌پین: TransitionRadius برابر 10 و
UAVType برابر fixed-wing و StartFrom برابر first از
صفحهٔ بلوک Waypoint Follower و SampleRate مسیر برابر
100 و ReferenceFrame مسیر برابر NED و Gravity برابر
9.8 از سند وریفای شد. پیش‌فرض‌های صحنه و سکو و لیدار و
MinLookaheadDistance در صفحه‌های خوانده‌شده نیامد و
برچسب‌خورده سر جایشان‌اند و حدس زده نشدند؛ برابری
عددی با MATLAB زنده وارسی نشده است.
"""


def register(H):
    import copy as _copy
    import math

    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    multi_out = H["multi_out"]
    name_value = H["name_value"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    cat = "هواپیمای بی‌سرنشین"
    CLS = "UAVClass554"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _n in _ns:
            ORIG_CAT[_n] = _t

    UAV_CLASSES = (
        "uavScenario", "uavPlatform", "uavSensor",
        "uavWaypointFollower", "multirotor", "fixedwing",
        "uavLidarPointCloudGenerator", "uavWindSteady",
        "uavWindGust", "uavWindTurbulence", "uavMission",
        "waypointTrajectory", "polynomialTrajectory",
        "multirotorMissionParser", "fixedwingMissionParser",
        "multirotorFlightTrajectory",
        "fixedwingFlightTrajectory", "extendedObjectMesh")
    SYSTEM_CLASSES = ("uavWaypointFollower",
                      "waypointTrajectory",
                      "polynomialTrajectory")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def struct_of(pairs):
        return StructArray([k for k, _ in pairs],
                           [[dict(pairs)]])

    def fields_of(v):
        if isinstance(v, StructArray) and v.shape == (1, 1):
            return v.data[0][0]
        return None

    def cls_of(v):
        f = fields_of(v)
        return f.get(CLS) if f is not None else None

    def arr_of(name, v, what, finite=True):
        if text_of(v) is not None \
                or isinstance(v, (StructArray, CellArray)):
            err(name, f"{what} ماتریس عددی باشد")
        a = as_array(v)
        if not isinstance(a, np.ndarray) or a.ndim != 2:
            err(name, f"{what} ماتریس عددی باشد")
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(name, f"{what} حقیقی باشد")
            a = a.real
        a = a.astype(float)
        if finite and np.any(~np.isfinite(a)):
            err(name, f"{what} متناهی باشد")
        return a

    def vec(name, v, what, n=None):
        a = arr_of(name, v, what).ravel()
        if n is not None and a.size != n:
            err(name, f"{what} بردار {n} عضوی باشد")
        return a

    def scalar_of(name, v, what, positive=False,
                  nonnegative=False):
        a = arr_of(name, v, what, finite=False)
        if a.size != 1:
            err(name, f"{what} اسکالر باشد")
        x = float(a.ravel()[0])
        if positive and not x > 0:
            err(name, f"{what} مثبت باشد")
        if nonnegative and not x >= 0:
            err(name, f"{what} نامنفی باشد")
        return x

    def text_arg(name, v, what, allowed=None):
        t = text_of(v)
        if t is None or not t.strip():
            err(name, f"{what} رشتهٔ ناتهی باشد")
        t = t.strip()
        if allowed is not None:
            for a in allowed:
                if t.lower() == a.lower():
                    return a
            err(name, f"{what} یکی از "
                + " و ".join(allowed) + " باشد")
        return t

    def bool_of(name, v, what):
        t = text_of(v)
        if t is not None:
            s = t.strip().lower()
            if s in ("true", "on"):
                return True
            if s in ("false", "off"):
                return False
            err(name, f"{what} منطقی باشد")
        x = scalar_of(name, v, what)
        if x not in (0.0, 1.0):
            err(name, f"{what} منطقی اسکالر باشد")
        return bool(x)

    def opts_of(name, a, keys):
        return name_value(name, list(a), keys) if a else {}

    def prop_scalar(name, f, key, default):
        v = f.get(key, default)
        if isinstance(v, (int, float, np.floating)):
            return float(v)
        return scalar_of(name, v, key)

    def public_fields(v):
        f = fields_of(v)
        return [k for k in f
                if k != CLS and not k.endswith("554")
                and not k.endswith("557")]

    def set_field(obj, key, value):
        f = fields_of(obj)
        if key not in obj.fields:
            obj.fields.append(key)
        f[key] = value

    def cell_items(name, v, what):
        if not isinstance(v, CellArray):
            err(name, f"{what} سلول‌آرایه باشد")
        return [v.data[i][j]
                for i in range(v.shape[0])
                for j in range(v.shape[1])]

    def quat_norm(q):
        q = np.asarray(q, dtype=float).ravel()
        n = np.linalg.norm(q)
        return q / n if n > 0 else np.array([1.0, 0, 0, 0])

    # ---------- D1/D3: step / derivative / read / move ----
    def motion_of(pf):
        return np.concatenate([
            pf["Pos554"], pf["Vel554"], pf["Acc554"],
            pf["Quat554"], pf["AngVel554"]]).reshape(1, 16)

    def lla_of(pf):
        # Flat-earth approximation from ReferenceLocation;
        # labelled in the module docstring (D3).
        sf = pf["Scene554"]
        ref = np.asarray(sf.get("ReferenceLocation",
                                np.zeros((1, 3))),
                         dtype=float).ravel()
        pos = pf["Pos554"]
        frame = pf.get("ReferenceFrame", "ENU")
        if frame == "NED":
            north, east, up = pos[0], pos[1], -pos[2]
        else:
            east, north, up = pos[0], pos[1], pos[2]
        lat = ref[0] + math.degrees(north / 6378137.0)
        lon = ref[1] + math.degrees(
            east / (6378137.0
                    * max(1e-6, math.cos(
                        math.radians(ref[0])))))
        return np.array([[lat, lon, ref[2] + up]])

    def sensor_reading(it, sf):
        model_cls = cls_of(sf["SensorModel"])
        if model_cls == "uavLidarPointCloudGenerator":
            return ORIG["step554"](it, [sensor_obj(sf)])
        pf = sf["Platform554"]
        if model_cls == "gpsSensor":
            return ORIG["step"](it, [
                sf["SensorModel"],
                pf["Pos554"].reshape(1, 3),
                pf["Vel554"].reshape(1, 3)])
        if model_cls == "insSensor":
            return ORIG["step"](it, [
                sf["SensorModel"],
                struct_of([
                    ("Position", pf["Pos554"].reshape(1, 3)),
                    ("Velocity", pf["Vel554"].reshape(1, 3)),
                    ("Orientation",
                     pf["Quat554"].reshape(1, 4))])])
        err("read", "مدل حسگر این لاین نیست")

    def sensor_obj(sf):
        return StructArray(list(sf.keys()), [[sf]])

    def step557(it, a):
        if a and cls_of(a[0]) == "uavWaypointFollower":
            fields_of(a[0])["Locked557"] = True
            return ORIG["step554"](it, a)
        if a and cls_of(a[0]) in ("waypointTrajectory",
                                  "polynomialTrajectory"):
            f = fields_of(a[0])
            f["Locked557"] = True
            rate = prop_scalar("step", f, "SampleRate", 100.0)
            t = f.get("Time557", None)
            t0, tf = traj_span(f)
            if t is None:
                t = t0
            out = lookup_pose_at(f, np.array([t]))
            f["Time557"] = t + 1.0 / rate
            return multi_out(it, out)
        return ORIG["step"](it, a)

    def derivative557(it, a):
        if a and cls_of(a[0]) in ("multirotor", "fixedwing"):
            return ORIG["step554"](it, a)
        return ORIG["derivative"](it, a)

    def read557(it, a):
        if a and cls_of(a[0]) == "uavPlatform":
            if len(a) != 1:
                err("read", "read(platform) می‌خواهد")
            pf = fields_of(a[0])
            return multi_out(it, [motion_of(pf), lla_of(pf)])
        if a and cls_of(a[0]) == "uavSensor":
            if len(a) != 1:
                err("read", "read(sensor) می‌خواهد")
            sf = fields_of(a[0])
            pf = sf["Platform554"]
            t = prop_scalar("read", pf["Scene554"],
                            "CurrentTime", 0.0)
            if "LastReading557" in sf:
                return multi_out(it, [
                    np.array([[bool(sf.get(
                        "LastUpdated557", True))]]),
                    np.array([[sf.get("LastTime557", t)]]),
                    sf["LastReading557"]])
            reading = sensor_reading(it, sf)
            if isinstance(reading, list):
                reading = reading[-1]
            return multi_out(it, [np.array([[True]]),
                                  np.array([[t]]), reading])
        return ORIG["read"](it, a)

    def move557(it, a):
        if a and cls_of(a[0]) == "uavPlatform":
            if len(a) != 2:
                err("move", "move(platform,motion) می‌خواهد")
            pf = fields_of(a[0])
            m = vec("move", a[1], "motion", 16)
            pf["Pos554"] = m[0:3].copy()
            pf["Vel554"] = m[3:6].copy()
            pf["Acc554"] = m[6:9].copy()
            pf["Quat554"] = quat_norm(m[9:13])
            pf["AngVel554"] = m[13:16].copy()
            return np.zeros((0, 0))
        return ORIG["move"](it, a)

    def reset557(it, a):
        if a and cls_of(a[0]) in SYSTEM_CLASSES:
            if len(a) != 1:
                err("reset", "reset(obj) می‌خواهد")
            f = fields_of(a[0])
            f["Seg554"] = None
            f["Time557"] = None
            return np.zeros((0, 0))
        return ORIG["reset"](it, a)

    def release557(it, a):
        if a and cls_of(a[0]) in SYSTEM_CLASSES:
            if len(a) != 1:
                err("release", "release(obj) می‌خواهد")
            f = fields_of(a[0])
            f["Seg554"] = None
            f["Time557"] = None
            f["Locked557"] = False
            return np.zeros((0, 0))
        return ORIG["release"](it, a)

    def clone557(it, a):
        if a and cls_of(a[0]) in SYSTEM_CLASSES:
            if len(a) != 1:
                err("clone", "clone(obj) می‌خواهد")
            return _copy.deepcopy(a[0])
        return ORIG["clone"](it, a)

    def copy557(it, a):
        if a and cls_of(a[0]) in UAV_CLASSES:
            if len(a) != 1:
                err("copy", "copy(obj) می‌خواهد")
            return _copy.deepcopy(a[0])
        return ORIG["copy"](it, a)

    def is_locked557(it, a):
        if a and cls_of(a[0]) in SYSTEM_CLASSES:
            if len(a) != 1:
                err("isLocked", "isLocked(obj) می‌خواهد")
            return np.array([[bool(fields_of(a[0]).get(
                "Locked557", False))]])
        return ORIG["isLocked"](it, a)

    # ---------- D6: class / isa / disp -------------------
    def class557(it, a):
        if a and cls_of(a[0]) in UAV_CLASSES:
            return cls_of(a[0])
        return ORIG["class"](it, a)

    def isa557(it, a):
        if len(a) == 2 and cls_of(a[0]) in UAV_CLASSES:
            wanted = text_of(a[1])
            if wanted is not None:
                ok = wanted == cls_of(a[0]) \
                    or wanted == "handle"
                return np.array([[1.0 if ok else 0.0]])
        return ORIG["isa"](it, a)

    def isobject557(it, a):
        if a and cls_of(a[0]) in UAV_CLASSES:
            return np.array([[1.0]])
        return ORIG["isobject"](it, a)

    def fieldnames557(it, a):
        if a and cls_of(a[0]) in UAV_CLASSES:
            return CellArray(
                [[n] for n in public_fields(a[0])])
        return ORIG["fieldnames"](it, a)

    def properties557(it, a):
        if a and cls_of(a[0]) in UAV_CLASSES:
            return CellArray(
                [[n] for n in public_fields(a[0])])
        return ORIG["properties"](it, a)

    def disp557(it, a):
        if a and cls_of(a[0]) in UAV_CLASSES:
            obj = a[0]
            f = fields_of(obj)
            print(f"{cls_of(obj)} with properties:")
            for key in public_fields(obj):
                v = f.get(key)
                if isinstance(v, CellArray):
                    text = f"{{{v.shape[0]}x{v.shape[1]} cell}}"
                elif isinstance(v, StructArray):
                    sub = cls_of(v)
                    text = f"[1x1 {sub}]" if sub \
                        else f"[{v.shape[0]}x{v.shape[1]} struct]"
                elif isinstance(v, str):
                    text = f"'{v}'"
                elif v is None:
                    text = "[]"
                else:
                    arr = np.asarray(v, dtype=float)
                    if arr.size > 8:
                        text = f"[{arr.shape[0]}x" \
                            f"{arr.shape[1]} double]"
                    else:
                        text = " ".join(
                            f"{x:g}" for x in arr.ravel())
                print(f"    {key}: {text}")
            return np.zeros((0, 0))
        return ORIG["disp"](it, a)

    # ---------- D4: trajectories -------------------------
    def hermite_eval(wps, toa, vels, times):
        """Cubic Hermite through waypoints (labelled D4
        approximation of the documented spline)."""
        n = len(toa)
        pos = np.full((len(times), 3), np.nan)
        vel = np.full((len(times), 3), np.nan)
        acc = np.full((len(times), 3), np.nan)
        for i, t in enumerate(times):
            if t < toa[0] or t > toa[-1]:
                continue
            k = min(max(int(np.searchsorted(
                toa, t, side="right")) - 1, 0), n - 2)
            h = toa[k + 1] - toa[k]
            s = (t - toa[k]) / h
            h00 = 2 * s ** 3 - 3 * s ** 2 + 1
            h10 = s ** 3 - 2 * s ** 2 + s
            h01 = -2 * s ** 3 + 3 * s ** 2
            h11 = s ** 3 - s ** 2
            pos[i] = h00 * wps[k] + h10 * h * vels[k] \
                + h01 * wps[k + 1] + h11 * h * vels[k + 1]
            d00 = (6 * s ** 2 - 6 * s) / h
            d10 = 3 * s ** 2 - 4 * s + 1
            d01 = (-6 * s ** 2 + 6 * s) / h
            d11 = 3 * s ** 2 - 2 * s
            vel[i] = d00 * wps[k] + d10 * vels[k] \
                + d01 * wps[k + 1] + d11 * vels[k + 1]
            a00 = (12 * s - 6) / h ** 2
            a10 = (6 * s - 4) / h
            a01 = (-12 * s + 6) / h ** 2
            a11 = (6 * s - 2) / h
            acc[i] = a00 * wps[k] + a10 * vels[k] \
                + a01 * wps[k + 1] + a11 * vels[k + 1]
        return pos, vel, acc

    def traj_span(f):
        if f[CLS] == "waypointTrajectory":
            toa = np.asarray(f["TimeOfArrival"],
                             dtype=float).ravel()
            return float(toa[0]), float(toa[-1])
        breaks = np.asarray(f["Breaks557"], dtype=float)
        return float(breaks[0]), float(breaks[-1])

    def lookup_pose_at(f, times):
        times = np.asarray(times, dtype=float).ravel()
        if f[CLS] == "waypointTrajectory":
            wps = np.asarray(f["Waypoints"], dtype=float)
            toa = np.asarray(f["TimeOfArrival"],
                             dtype=float).ravel()
            vels = np.asarray(f["Velocities557"],
                              dtype=float)
            pos, vel, acc = hermite_eval(wps, toa, vels,
                                         times)
        else:
            breaks = np.asarray(f["Breaks557"], dtype=float)
            coefs = np.asarray(f["Coefs557"], dtype=float)
            # coefs: pieces x dim x order, descending powers
            pos = np.full((len(times), coefs.shape[1]),
                          np.nan)
            vel = np.full_like(pos, np.nan)
            acc = np.full_like(pos, np.nan)
            for i, t in enumerate(times):
                if t < breaks[0] or t > breaks[-1]:
                    continue
                k = min(max(int(np.searchsorted(
                    breaks, t, side="right")) - 1, 0),
                    len(breaks) - 2)
                x = t - breaks[k]
                for d in range(coefs.shape[1]):
                    c = coefs[k, d]
                    pos[i, d] = np.polyval(c, x)
                    vel[i, d] = np.polyval(np.polyder(c), x) \
                        if len(c) > 1 else 0.0
                    acc[i, d] = np.polyval(
                        np.polyder(c, 2), x) \
                        if len(c) > 2 else 0.0
            if pos.shape[1] < 3:
                pad = np.zeros((len(times),
                                3 - pos.shape[1]))
                pos = np.hstack([pos, pad])
                vel = np.hstack([vel, pad])
                acc = np.hstack([acc, pad])
        # Orientation: identity quaternion unless stored
        # per-waypoint orientations exist (labelled D4).
        orient = np.tile(np.array([1.0, 0, 0, 0]),
                         (len(times), 1))
        stored = f.get("Orientation557")
        if stored is not None and f[CLS] == \
                "waypointTrajectory":
            toa = np.asarray(f["TimeOfArrival"],
                             dtype=float).ravel()
            for i, t in enumerate(times):
                if toa[0] <= t <= toa[-1]:
                    k = int(np.argmin(np.abs(toa - t)))
                    orient[i] = quat_norm(stored[k])
        orient[np.isnan(pos[:, 0])] = np.nan
        angvel = np.zeros((len(times), 3))
        angvel[np.isnan(pos[:, 0])] = np.nan
        return [pos, orient, vel, acc, angvel]

    def waypoint_trajectory(it, a):
        name = "waypointTrajectory"
        if len(a) < 1:
            err(name, "waypointTrajectory(waypoints,"
                "timeOfArrival) می‌خواهد")
        wps = arr_of(name, a[0], "Waypoints")
        if wps.shape[1] != 3 or wps.shape[0] < 2:
            err(name, "Waypoints ماتریس N-by-3 با N>=2 باشد")
        rest = list(a[1:])
        toa = None
        if rest and text_of(rest[0]) is None:
            toa = vec(name, rest[0], "TimeOfArrival",
                      wps.shape[0])
            rest = rest[1:]
        opts = opts_of(name, rest, [
            "SampleRate", "SamplesPerFrame", "ReferenceFrame",
            "TimeOfArrival", "Velocities", "Velocity",
            "Orientation", "GroundSpeed", "Course",
            "ClimbRate", "InitialTime", "WaitTime"])
        if toa is None and "TimeOfArrival" in opts:
            toa = vec(name, opts["TimeOfArrival"],
                      "TimeOfArrival", wps.shape[0])
        if toa is None:
            # GroundSpeed/Velocity form: derive arrival
            # times from segment lengths (labelled D4).
            if "GroundSpeed" in opts:
                gs = vec(name, opts["GroundSpeed"],
                          "GroundSpeed")
                speed = float(gs[0]) if gs.size else 1.0
            else:
                speed = 1.0
            if speed <= 0:
                err(name, "GroundSpeed مثبت باشد")
            seg = np.linalg.norm(np.diff(wps, axis=0),
                                 axis=1)
            toa = np.concatenate([[0.0],
                                  np.cumsum(seg / speed)])
        if np.any(np.diff(toa) <= 0) or toa[0] < 0:
            err(name, "TimeOfArrival صعودی نامنفی باشد")
        rate = scalar_of(name, opts["SampleRate"],
                         "SampleRate", positive=True) \
            if "SampleRate" in opts else 100.0
        spf = scalar_of(name, opts["SamplesPerFrame"],
                        "SamplesPerFrame", positive=True) \
            if "SamplesPerFrame" in opts else 1.0
        frame = text_arg(name, opts["ReferenceFrame"],
                         "ReferenceFrame", ["NED", "ENU"]) \
            if "ReferenceFrame" in opts else "NED"
        if "Velocities" in opts or "Velocity" in opts:
            vels = arr_of(name, opts.get(
                "Velocities", opts.get("Velocity")),
                "Velocities")
            if vels.shape != wps.shape:
                err(name, "Velocities هم‌اندازهٔ Waypoints "
                    "باشد")
        else:
            vels = np.zeros_like(wps)
            for k in range(len(wps)):
                lo = max(k - 1, 0)
                hi = min(k + 1, len(wps) - 1)
                vels[k] = (wps[hi] - wps[lo]) \
                    / (toa[hi] - toa[lo])
        orient = None
        if "Orientation" in opts:
            o = arr_of(name, opts["Orientation"],
                       "Orientation")
            if o.shape != (wps.shape[0], 4):
                err(name, "Orientation ماتریس N-by-4 "
                    "کواترنیون باشد")
            orient = o
        return struct_of([
            ("SampleRate", np.array([[rate]])),
            ("SamplesPerFrame", np.array([[spf]])),
            ("Waypoints", wps),
            ("TimeOfArrival", toa.reshape(-1, 1)),
            ("Velocities", vels),
            ("ReferenceFrame", frame),
            ("Velocities557", vels),
            ("Orientation557", orient),
            ("Time557", None),
            ("Locked557", False),
            (CLS, name)])

    def polynomial_trajectory(it, a):
        name = "polynomialTrajectory"
        if len(a) < 1:
            err(name, "polynomialTrajectory(pp) می‌خواهد")
        pp = fields_of(a[0])
        if pp is None or "breaks" not in pp \
                or "coefs" not in pp:
            err(name, "pp ساختار چندجمله‌ای تکه‌ای با breaks "
                "و coefs باشد")
        breaks = vec(name, pp["breaks"], "breaks")
        if len(breaks) < 2 or np.any(np.diff(breaks) <= 0):
            err(name, "breaks صعودی باشد")
        coefs_raw = pp["coefs"]
        if isinstance(coefs_raw, CellArray):
            rows = cell_items(name, coefs_raw, "coefs")
            coefs = np.array([vec(name, r, "coefs")
                              for r in rows])
        else:
            coefs = arr_of(name, coefs_raw, "coefs")
        pieces = len(breaks) - 1
        dim = int(prop_scalar(name, pp, "dim", 3)) \
            if "dim" in pp else None
        if dim is None:
            dim = coefs.shape[0] // pieces \
                if coefs.shape[0] % pieces == 0 else 0
        if dim <= 0 or coefs.shape[0] != pieces * dim:
            err(name, "coefs به شمار pieces*dim سطر داشته "
                "باشد")
        coefs = coefs.reshape(pieces, dim, -1)
        opts = opts_of(name, a[1:], [
            "SampleRate", "SamplesPerFrame",
            "ReferenceFrame", "Orientation"])
        rate = scalar_of(name, opts["SampleRate"],
                         "SampleRate", positive=True) \
            if "SampleRate" in opts else 100.0
        spf = scalar_of(name, opts["SamplesPerFrame"],
                        "SamplesPerFrame", positive=True) \
            if "SamplesPerFrame" in opts else 1.0
        frame = text_arg(name, opts["ReferenceFrame"],
                         "ReferenceFrame", ["NED", "ENU"]) \
            if "ReferenceFrame" in opts else "NED"
        return struct_of([
            ("SampleRate", np.array([[rate]])),
            ("SamplesPerFrame", np.array([[spf]])),
            ("ReferenceFrame", frame),
            ("Breaks557", breaks),
            ("Coefs557", coefs),
            ("Orientation557", None),
            ("Time557", None),
            ("Locked557", False),
            (CLS, name)])

    def lookup_pose(it, a):
        name = "lookupPose"
        if len(a) != 2 or cls_of(a[0]) not in (
                "waypointTrajectory",
                "polynomialTrajectory"):
            err(name, "lookupPose(trajectory,sampleTimes) "
                "می‌خواهد")
        times = vec(name, a[1], "sampleTimes")
        if np.any(times < 0):
            err(name, "sampleTimes نامنفی باشد")
        return multi_out(it, lookup_pose_at(
            fields_of(a[0]), times))

    # ---------- D4: mission ------------------------------
    def uav_mission(it, a):
        name = "uavMission"
        opts = opts_of(name, a, [
            "Frame", "HomeLocation", "InitialYaw", "Speed",
            "PlanFile"])
        if "PlanFile" in opts:
            err(name, "PlanFile در این لاین ساخته نشده است")
        frame = text_arg(name, opts["Frame"], "Frame",
                         ["Global", "LocalENU",
                          "LocalNED"]) \
            if "Frame" in opts else "LocalENU"
        home = vec(name, opts["HomeLocation"],
                   "HomeLocation", 3) \
            if "HomeLocation" in opts else np.zeros(3)
        yaw = scalar_of(name, opts["InitialYaw"],
                        "InitialYaw") \
            if "InitialYaw" in opts else 0.0
        speed = scalar_of(name, opts["Speed"], "Speed",
                          positive=True) \
            if "Speed" in opts else 5.0
        return struct_of([
            ("HomeLocation", home.reshape(1, 3)),
            ("InitialYaw", np.array([[yaw]])),
            ("Frame", frame),
            ("Speed", np.array([[speed]])),
            ("NumMissionItems", np.array([[0.0]])),
            ("Items557", []),
            (CLS, name)])

    def mission_fields(name, v):
        if cls_of(v) != "uavMission":
            err(name, "mission شیء uavMission باشد")
        return fields_of(v)

    def mission_add(name, mf, item, opts):
        items = mf["Items557"]
        if "InsertAtRow" in opts:
            row = scalar_of(name, opts["InsertAtRow"],
                            "InsertAtRow", positive=True)
            if row != int(row) or row > len(items) + 1:
                err(name, "InsertAtRow شاخص موجود باشد")
            items.insert(int(row) - 1, item)
        else:
            items.append(item)
        mf["NumMissionItems"] = np.array(
            [[float(len(items))]])
        return np.zeros((0, 0))

    def mission_item(kind):
        def add(it, a):
            name = kind
            if len(a) < 2:
                err(name, f"{name}(mission,...) می‌خواهد")
            mf = mission_fields(name, a[0])
            item = {"Type": kind}
            rest = list(a[2:])
            if kind == "addTakeoff":
                item["Altitude"] = scalar_of(
                    name, a[1], "altitude")
                opts = opts_of(name, rest, [
                    "Pitch", "Yaw", "Frame", "Timestamp",
                    "InsertAtRow"])
                item["Pitch"] = scalar_of(
                    name, opts["Pitch"], "Pitch",
                    nonnegative=True) \
                    if "Pitch" in opts else np.nan
                item["Yaw"] = scalar_of(
                    name, opts["Yaw"], "Yaw") \
                    if "Yaw" in opts else np.nan
            elif kind in ("addWaypoint", "addLand",
                          "addLoiter", "addHover"):
                item["Position"] = vec(
                    name, a[1], "position", 3)
                if kind in ("addLoiter", "addHover"):
                    if len(a) < 4:
                        err(name, f"{name}(mission,center,"
                            "radius,duration) می‌خواهد")
                    item["Radius"] = scalar_of(
                        name, a[2], "radius",
                        nonnegative=True)
                    item["Duration"] = scalar_of(
                        name, a[3], "duration",
                        nonnegative=True)
                    rest = list(a[4:])
                opts = opts_of(name, rest, [
                    "Yaw", "Frame", "Timestamp",
                    "InsertAtRow"])
                item["Yaw"] = scalar_of(
                    name, opts["Yaw"], "Yaw") \
                    if "Yaw" in opts else np.nan
            elif kind == "addChangeSpeed":
                item["Speed"] = scalar_of(
                    name, a[1], "speed", positive=True)
                opts = opts_of(name, rest, [
                    "Timestamp", "InsertAtRow"])
            else:
                err(name, "گونهٔ مأموریت ناشناخته")
            if "Frame" in opts:
                item["Frame"] = text_arg(
                    name, opts["Frame"], "Frame",
                    ["Global", "LocalENU", "LocalNED"])
            if "Timestamp" in opts:
                item["Timestamp"] = scalar_of(
                    name, opts["Timestamp"], "Timestamp",
                    nonnegative=True)
            return mission_add(name, mf, item, opts)
        return add

    def flight_trajectory(kind):
        def ctor(it, a):
            name = kind
            need = 7 if kind == \
                "multirotorFlightTrajectory" else 3
            if len(a) != need:
                err(name, f"{name} با {need} ورودی مستند "
                    "می‌خواهد")
            wps = arr_of(name, a[0], "Waypoints")
            if wps.shape[1] != 3 or wps.shape[0] < 1:
                err(name, "Waypoints ماتریس N-by-3 باشد")
            vels = arr_of(name, a[1], "Velocities")
            if vels.shape != wps.shape:
                err(name, "Velocities هم‌اندازهٔ Waypoints "
                    "باشد")
            pairs = [("Waypoints", wps),
                     ("Velocities", vels)]
            if kind == "multirotorFlightTrajectory":
                for key, v in (("Accelerations", a[2]),
                               ("Jerks", a[3]),
                               ("Snaps", a[4])):
                    m = arr_of(name, v, key)
                    if m.shape != wps.shape:
                        err(name, f"{key} هم‌اندازهٔ "
                            "Waypoints باشد")
                    pairs.append((key, m))
                yaws = vec(name, a[5], "Yaws",
                           wps.shape[0])
                pairs.append(("Yaws", yaws.reshape(-1, 1)))
                toa = vec(name, a[6], "TimesOfArrival",
                          wps.shape[0])
            else:
                toa = vec(name, a[2], "TimesOfArrival",
                          wps.shape[0])
            if np.any(np.diff(toa) < 0):
                err(name, "TimesOfArrival ناکاهشی باشد")
            pairs.append(("TimesOfArrival",
                          toa.reshape(-1, 1)))
            pairs.append((CLS, name))
            return struct_of(pairs)
        return ctor

    def mission_parser(kind):
        def ctor(it, a):
            name = kind
            opts = opts_of(name, a, [
                "TransitionRadius", "TakeoffSpeed",
                "TakeoffPitch"])
            radius = scalar_of(
                name, opts["TransitionRadius"],
                "TransitionRadius", positive=True) \
                if "TransitionRadius" in opts else 2.0
            pairs = [("TransitionRadius",
                      np.array([[radius]]))]
            if kind == "multirotorMissionParser":
                speed = scalar_of(
                    name, opts["TakeoffSpeed"],
                    "TakeoffSpeed", positive=True) \
                    if "TakeoffSpeed" in opts else 2.0
                pairs.append(("TakeoffSpeed",
                              np.array([[speed]])))
            else:
                pitch = scalar_of(
                    name, opts["TakeoffPitch"],
                    "TakeoffPitch", positive=True) \
                    if "TakeoffPitch" in opts else 10.0
                pairs.append(("TakeoffPitch",
                              np.array([[pitch]])))
            pairs.append((CLS, name))
            return struct_of(pairs)
        return ctor

    def parse557(it, a):
        # Gholam step1509: parse(p, inputs...) is the
        # inputParser form (core); mission parse below stays.
        if a:
            import mr as _mr
            if isinstance(a[0], _mr.InputParserObject):
                return _mr._parser_method(it, a[0], "parse", a[1:])
        name = "parse"
        if len(a) != 2 or cls_of(a[0]) not in (
                "multirotorMissionParser",
                "fixedwingMissionParser"):
            err(name, "parse(parser,mission) می‌خواهد")
        pf = fields_of(a[0])
        mf = mission_fields(name, a[1])
        home = np.asarray(mf["HomeLocation"],
                          dtype=float).ravel()
        frame = mf.get("Frame", "LocalENU")
        speed = prop_scalar(name, mf, "Speed", 5.0)
        points = []   # ENU positions
        yaws = []
        speeds = []
        cur_speed = speed
        for item in mf["Items557"]:
            kind = item["Type"]
            if kind == "addChangeSpeed":
                cur_speed = item["Speed"]
                continue
            if kind == "addTakeoff":
                if not points:
                    points.append(home.copy())
                    yaws.append(prop_scalar(
                        name, mf, "InitialYaw", 0.0))
                    speeds.append(cur_speed)
                p = home.copy()
                p[2] = home[2] + item["Altitude"] \
                    if frame != "Global" \
                    else item["Altitude"]
                points.append(p)
            else:
                points.append(np.asarray(
                    item["Position"], dtype=float).copy())
            yaws.append(item.get("Yaw", np.nan))
            speeds.append(cur_speed)
        if len(points) < 2:
            err(name, "مأموریت دست‌کم دو نقطه داشته باشد")
        enu = np.array(points)
        # Flight trajectories are NED (documented).
        if frame == "LocalNED":
            ned = enu.copy()
        else:
            ned = np.column_stack(
                [enu[:, 1], enu[:, 0], -enu[:, 2]])
        seg = np.linalg.norm(np.diff(ned, axis=0), axis=1)
        toa = np.zeros(len(ned))
        for k in range(len(seg)):
            v = speeds[k + 1] if speeds[k + 1] > 0 else speed
            toa[k + 1] = toa[k] + seg[k] / v
        vels = np.zeros_like(ned)
        for k in range(len(ned)):
            lo = max(k - 1, 0)
            hi = min(k + 1, len(ned) - 1)
            if toa[hi] > toa[lo]:
                vels[k] = (ned[hi] - ned[lo]) \
                    / (toa[hi] - toa[lo])
        yaw_arr = np.array([
            0.0 if np.isnan(y) else y for y in yaws])
        if cls_of(a[0]) == "multirotorMissionParser":
            zeros = np.zeros_like(ned)
            return flight_trajectory(
                "multirotorFlightTrajectory")(
                it, [ned, vels, zeros, zeros, zeros,
                     yaw_arr.reshape(-1, 1),
                     toa.reshape(-1, 1)])
        return flight_trajectory(
            "fixedwingFlightTrajectory")(
            it, [ned, vels, toa.reshape(-1, 1)])

    # ---------- D5: custom mesh + turbulence -------------
    def ray_triangle(origin, direction, v0, v1, v2):
        e1 = v1 - v0
        e2 = v2 - v0
        p = np.cross(direction, e2)
        det = e1 @ p
        if abs(det) < 1e-14:
            return None
        inv = 1.0 / det
        tv = origin - v0
        u = (tv @ p) * inv
        if u < 0 or u > 1:
            return None
        q = np.cross(tv, e1)
        v = (direction @ q) * inv
        if v < 0 or u + v > 1:
            return None
        t = (e2 @ q) * inv
        return t if t > 1e-9 else None

    def add_mesh557(it, a):
        name = "addMesh"
        if len(a) >= 4 and cls_of(a[0]) == "uavScenario":
            mtype = text_of(a[1])
            if mtype is not None and \
                    mtype.strip().lower() == "custom":
                sf = fields_of(a[0])
                geom = cell_items(name, a[2], "geometry")
                if len(geom) != 2:
                    err(name, "geometry سفارشی {vertices,"
                        "faces} باشد")
                verts = arr_of(name, geom[0], "vertices")
                faces = arr_of(name, geom[1], "faces")
                if verts.shape[1] != 3 \
                        or faces.shape[1] != 3:
                    err(name, "vertices و faces ماتریس "
                        "N-by-3 باشند")
                if np.any(faces != np.round(faces)) \
                        or np.any(faces < 1) \
                        or np.any(faces > len(verts)):
                    err(name, "faces شاخص رأس موجود باشد")
                color = vec(name, a[3], "color", 3)
                if np.any(color < 0) or np.any(color > 1):
                    err(name, "color در [0,1] باشد")
                sf["MeshData554"].append({
                    "Type": "custom", "Vertices": verts,
                    "Faces": faces.astype(int) - 1,
                    "Color": color})
                meshes = sf["Meshes"]
                items = [meshes.data[0][j]
                         for j in range(meshes.shape[1])] \
                    if meshes.shape[1] else []
                items.append(struct_of([
                    ("Type", "custom"),
                    ("Color", color.reshape(1, 3)),
                    (CLS, "extendedObjectMesh")]))
                sf["Meshes"] = CellArray([items])
                return np.zeros((0, 0))
        return ORIG["addMesh"](it, a)

    def wind_turbulence(it, a):
        name = "uavWindTurbulence"
        opts = opts_of(name, a, [
            "StartTime", "StopTime", "Reference",
            "WindSpeed", "WindDirection",
            "ProbabilityOfExceedance", "ScaleLength",
            "Wingspan", "BandLimitedNoiseSampleTime",
            "Seeds", "AngularRateSigns"])
        start = scalar_of(name, opts["StartTime"],
                          "StartTime", nonnegative=True) \
            if "StartTime" in opts else 0.0
        stop = scalar_of(name, opts["StopTime"],
                         "StopTime", nonnegative=True) \
            if "StopTime" in opts else np.inf
        if stop < start:
            err(name, "StopTime از StartTime کوچک‌تر نباشد")
        reference = text_arg(
            name, opts["Reference"], "Reference",
            ["MIL-F-8785C", "MIL-HDBK-1797",
             "MIL-HDBK-1797B"]) \
            if "Reference" in opts else "MIL-F-8785C"
        speed = scalar_of(name, opts["WindSpeed"],
                          "WindSpeed", nonnegative=True) \
            if "WindSpeed" in opts else 0.0
        direction = scalar_of(name, opts["WindDirection"],
                              "WindDirection",
                              nonnegative=True) \
            if "WindDirection" in opts else 0.0
        sample = scalar_of(
            name, opts["BandLimitedNoiseSampleTime"],
            "BandLimitedNoiseSampleTime", positive=True) \
            if "BandLimitedNoiseSampleTime" in opts else 0.1
        seeds = vec(name, opts["Seeds"], "Seeds", 4) \
            if "Seeds" in opts else np.array(
                [23341.0, 23342.0, 23343.0, 23344.0])
        return struct_of([
            ("StartTime", np.array([[start]])),
            ("StopTime", np.array([[stop]])),
            ("Reference", reference),
            ("WindSpeed", np.array([[speed]])),
            ("WindDirection", np.array([[direction]])),
            ("BandLimitedNoiseSampleTime",
             np.array([[sample]])),
            ("Seeds", seeds.reshape(1, 4)),
            ("State557", np.zeros(4)),
            ("LastTime557", None),
            (CLS, name)])

    def turbulence_velocity(wf, t):
        """Seeded filtered noise (labelled D5: not the
        documented Von Karman forming filters)."""
        start = prop_scalar("windVelocity", wf,
                            "StartTime", 0.0)
        stop = prop_scalar("windVelocity", wf,
                           "StopTime", np.inf)
        if not start <= t <= stop:
            return np.zeros(3), np.zeros(3)
        speed = prop_scalar("windVelocity", wf,
                            "WindSpeed", 0.0)
        direction = math.radians(prop_scalar(
            "windVelocity", wf, "WindDirection", 0.0))
        mean = speed * np.array([math.sin(direction),
                                 math.cos(direction), 0.0])
        sample = prop_scalar(
            "windVelocity", wf,
            "BandLimitedNoiseSampleTime", 0.1)
        last = wf.get("LastTime557")
        steps = 1 if last is None else max(
            0, int(round((t - last) / sample)))
        if steps:
            seeds = np.asarray(wf["Seeds"],
                               dtype=float).ravel()
            rng = np.random.RandomState(
                int(abs(seeds[0])) % (2 ** 31))
            # Advance the stream deterministically to t.
            total = int(round((t - start) / sample)) + 1
            noise = rng.randn(total, 4)
            state = np.zeros(4)
            for row in noise:
                state = 0.9 * state + math.sqrt(
                    1 - 0.9 ** 2) * row
            wf["State557"] = state
            wf["LastTime557"] = t
        state = wf.get("State557", np.zeros(4))
        scale = max(speed, 1.0) * 0.1
        return mean + scale * state[:3], \
            0.01 * np.array([state[3], state[1], state[2]])

    def add_wind557(it, a):
        if len(a) == 2 and cls_of(a[0]) == "uavPlatform" \
                and cls_of(a[1]) == "uavWindTurbulence":
            fields_of(a[0])["WindData554"].append(
                fields_of(a[1]))
            return np.zeros((0, 0))
        return ORIG["addWind"](it, a)

    def wind_velocity557(it, a):
        if a and cls_of(a[0]) == "uavPlatform":
            pf = fields_of(a[0])
            if any(w.get(CLS) == "uavWindTurbulence"
                   for w in pf["WindData554"]):
                # Base (steady/gust) part via a filtered
                # copy of the wind list.
                saved = pf["WindData554"]
                pf["WindData554"] = [
                    w for w in saved
                    if w.get(CLS) != "uavWindTurbulence"]
                try:
                    base = np.asarray(
                        ORIG["windVelocity"](it, a),
                        dtype=float).ravel()
                finally:
                    pf["WindData554"] = saved
                t = prop_scalar(
                    "windVelocity", pf["Scene554"],
                    "CurrentTime", 0.0)
                total = base.copy()
                for wf in saved:
                    if wf.get(CLS) == "uavWindTurbulence":
                        v, _ = turbulence_velocity(wf, t)
                        total = total + v
                return total.reshape(1, 3)
        return ORIG["windVelocity"](it, a)

    def remove_wind(it, a):
        name = "removeWind"
        if len(a) != 2 or cls_of(a[0]) != "uavPlatform":
            err(name, "removeWind(platform,wind) می‌خواهد")
        pf = fields_of(a[0])
        target = fields_of(a[1])
        before = len(pf["WindData554"])
        pf["WindData554"] = [
            w for w in pf["WindData554"] if w is not target]
        if len(pf["WindData554"]) == before:
            err(name, "wind بر سکو افزوده نشده است")
        return np.zeros((0, 0))

    def wind_details(it, a):
        name = "windDetails"
        if len(a) != 1 or cls_of(a[0]) != "uavPlatform":
            err(name, "windDetails(platform) می‌خواهد")
        pf = fields_of(a[0])
        items = []
        for wf in pf["WindData554"]:
            items.append(struct_of([
                ("Type", wf.get(CLS, "")),
                ("StartTime", np.array([[
                    prop_scalar(name, wf, "StartTime",
                                0.0)]])),
                ("StopTime", np.array([[
                    prop_scalar(name, wf, "StopTime",
                                np.inf)]]))]))
        return CellArray([items]) if items \
            else CellArray([[]])

    def wind_angular_rate(it, a):
        name = "windAngularRate"
        if len(a) != 1 or cls_of(a[0]) != "uavPlatform":
            err(name, "windAngularRate(platform) می‌خواهد")
        pf = fields_of(a[0])
        t = prop_scalar(name, pf["Scene554"],
                        "CurrentTime", 0.0)
        total = np.zeros(3)
        for wf in pf["WindData554"]:
            if wf.get(CLS) == "uavWindTurbulence":
                _, rate = turbulence_velocity(wf, t)
                total = total + rate
        return total.reshape(1, 3)

    # ---------- D4: platform Trajectory + advance --------
    def uav_platform557(it, a):
        if len(a) >= 2 and cls_of(a[1]) == "uavScenario":
            rest = list(a[2:])
            # Find a Trajectory name-value pair.
            traj = None
            cleaned = []
            i = 0
            while i < len(rest):
                t = text_of(rest[i])
                if t is not None and t.strip().lower() \
                        == "trajectory" and i + 1 < len(rest):
                    traj = rest[i + 1]
                    i += 2
                else:
                    cleaned.append(rest[i])
                    i += 1
            if traj is not None:
                if cls_of(traj) not in (
                        "waypointTrajectory",
                        "polynomialTrajectory"):
                    err("uavPlatform", "Trajectory مسیر "
                        "waypointTrajectory یا "
                        "polynomialTrajectory باشد")
                plat = ORIG["uavPlatform"](
                    it, [a[0], a[1]] + cleaned)
                pf = fields_of(plat)
                tf = fields_of(traj)
                frame = tf.get("ReferenceFrame", "NED")
                if "ReferenceFrame" not in [
                        text_of(x) for x in cleaned]:
                    pf["ReferenceFrame"] = frame
                elif pf.get("ReferenceFrame") != frame:
                    err("uavPlatform", "ReferenceFrame سکو "
                        "و مسیر یکی باشد")
                set_field(plat, "Trajectory", traj)
                pf["Trajectory557"] = tf
                start = prop_scalar("uavPlatform", pf,
                                    "StartTime", 0.0)
                apply_trajectory(pf, start)
                return plat
        return ORIG["uavPlatform"](it, a)

    def apply_trajectory(pf, t):
        tf = pf.get("Trajectory557")
        if tf is None:
            return
        start = prop_scalar("advance", pf, "StartTime", 0.0)
        tt = t - start
        t0, tf_end = traj_span(tf)
        tt = min(max(tt, t0), tf_end)
        pos, orient, vel, acc, angvel = lookup_pose_at(
            tf, np.array([tt]))
        if np.all(np.isfinite(pos)):
            pf["Pos554"] = pos[0].copy()
            pf["Vel554"] = vel[0].copy()
            pf["Acc554"] = acc[0].copy()
            pf["Quat554"] = quat_norm(orient[0])
            pf["AngVel554"] = angvel[0].copy()

    def advance557(it, a):
        result = ORIG["advance"](it, a)
        if a and cls_of(a[0]) == "uavScenario":
            sf = fields_of(a[0])
            t = prop_scalar("advance", sf, "CurrentTime",
                            0.0)
            for pf in sf["PlatformData554"]:
                if pf.get("Trajectory557") is not None:
                    apply_trajectory(pf, t)
        return result

    def setup557(it, a):
        result = ORIG["setup"](it, a)
        if a and cls_of(a[0]) == "uavScenario":
            sf = fields_of(a[0])
            for pf in sf["PlatformData554"]:
                if pf.get("Trajectory557") is not None:
                    apply_trajectory(
                        pf, prop_scalar("setup", pf,
                                        "StartTime", 0.0))
                for sensor in pf["SensorData554"]:
                    sensor.pop("LastReading557", None)
                    sensor.pop("LastTime557", None)
                    sensor.pop("LastUpdated557", None)
        return result

    # ---------- D7: sensors / show3D / geofence ----------
    def update_sensors(it, a):
        name = "updateSensors"
        if len(a) != 1 or cls_of(a[0]) != "uavScenario":
            err(name, "updateSensors(scene) می‌خواهد")
        sf = fields_of(a[0])
        t = prop_scalar(name, sf, "CurrentTime", 0.0)
        for pf in sf["PlatformData554"]:
            for sensor in pf["SensorData554"]:
                rate = prop_scalar(name, sensor,
                                   "UpdateRate", 1.0)
                due = abs(t * rate
                          - round(t * rate)) < 1e-9
                if due:
                    reading = sensor_reading(it, sensor)
                    if isinstance(reading, list):
                        reading = reading[-1]
                    sensor["LastReading557"] = reading
                    sensor["LastTime557"] = t
                    sensor["LastUpdated557"] = True
                else:
                    sensor["LastUpdated557"] = False
        return np.zeros((0, 0))

    def show3d(it, a):
        name = "show3D"
        if not a or cls_of(a[0]) != "uavScenario":
            err(name, "show3D(scene) می‌خواهد")
        opts = opts_of(name, a[1:], [
            "Parent", "Time", "FastUpdate"])
        sf = fields_of(a[0])
        ax = struct_of([
            ("Type", "axes"),
            ("CurrentTime", np.array([[
                prop_scalar(name, sf, "CurrentTime",
                            0.0)]])),
            ("NumMeshes", np.array([[
                float(len(sf["MeshData554"]))]])),
            ("NumPlatforms", np.array([[
                float(len(sf["PlatformData554"]))]]))])
        frames = struct_of([
            ("Type", "plotFrames"),
            ("NumPlatforms", np.array([[
                float(len(sf["PlatformData554"]))]]))])
        return multi_out(it, [ax, frames])

    def point_in_polygon(px, py, corners):
        inside = False
        for i in range(len(corners)):
            x1, y1 = corners[i]
            x2, y2 = corners[(i + 1) % len(corners)]
            if (y1 > py) != (y2 > py):
                xin = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
                if px < xin:
                    inside = not inside
        return inside

    def add_geofence(it, a):
        name = "addGeoFence"
        if len(a) < 4 or cls_of(a[0]) != "uavPlatform":
            err(name, "addGeoFence(platform,type,geometries,"
                "permission) می‌خواهد")
        pf = fields_of(a[0])
        gtype = text_arg(name, a[1], "type",
                         ["cylinder", "polygon"]).lower()
        geom = cell_items(name, a[2], "geometries")
        permission = bool_of(name, a[3], "permission")
        opts = opts_of(name, a[4:], [
            "UseLatLon", "ReferenceFrame"])
        if gtype == "polygon":
            if len(geom) != 2:
                err(name, "geometries چندضلعی {corners,"
                    "[zmin zmax]} باشد")
            corners = arr_of(name, geom[0], "corners")
            if corners.shape[1] != 2 \
                    or corners.shape[0] < 3:
                err(name, "corners ماتریس N-by-2 باشد")
            zr = vec(name, geom[1], "zRange", 2)
            fence = {"Type": gtype, "Corners": corners,
                     "ZRange": zr,
                     "Permission": permission}
        else:
            if len(geom) != 1:
                err(name, "geometries استوانه {[x y height]} "
                    "باشد")
            v = vec(name, geom[0], "cylinder")
            if v.size not in (3, 4):
                err(name, "geometries استوانه {[x y height]} "
                    "باشد")
            # Documented {[x y height]} carries no radius;
            # a 4-element form reads radius third
            # (labelled D7).
            fence = {"Type": gtype, "Center": v[:2],
                     "Radius": float(v[2])
                     if v.size == 4 else np.inf,
                     "Height": float(v[-1]),
                     "Permission": permission}
        pf.setdefault("GeoFences557", []).append(fence)
        return np.zeros((0, 0))

    def check_permission(it, a):
        name = "checkPermission"
        if not a or cls_of(a[0]) != "uavPlatform":
            err(name, "checkPermission(platform[,position]) "
                "می‌خواهد")
        pf = fields_of(a[0])
        if len(a) >= 2 and text_of(a[1]) is None:
            pos = vec(name, a[1], "position", 3)
        else:
            pos = pf["Pos554"]
        permitted = True
        for fence in pf.get("GeoFences557", []):
            if fence["Type"] == "polygon":
                inside = point_in_polygon(
                    pos[0], pos[1], fence["Corners"]) \
                    and fence["ZRange"][0] <= pos[2] \
                    <= fence["ZRange"][1]
            else:
                inside = np.linalg.norm(
                    pos[:2] - fence["Center"]) \
                    <= fence["Radius"] \
                    and 0 <= pos[2] <= fence["Height"]
            if inside and not fence["Permission"]:
                permitted = False
            if not inside and fence["Permission"]:
                permitted = False
        return np.array([[permitted]])

    def update_mesh(it, a):
        name = "updateMesh"
        if len(a) < 4 or cls_of(a[0]) != "uavPlatform":
            err(name, "updateMesh(platform,type,geometries,"
                "color,...) می‌خواهد")
        pf = fields_of(a[0])
        mtype = text_arg(name, a[1], "type", [
            "fixedwing", "quadrotor", "cuboid", "polygon",
            "cylinder", "custom"]).lower()
        geom = cell_items(name, a[2], "geometries")
        if mtype in ("fixedwing", "quadrotor"):
            if len(geom) != 1:
                err(name, "geometries اندازهٔ {scale} باشد")
            scale = scalar_of(name, geom[0], "scale",
                              positive=True)
            geometry = scale
        else:
            geometry = geom
        color = vec(name, a[3], "color", 3)
        if np.any(color < 0) or np.any(color > 1):
            err(name, "color در [0,1] باشد")
        if len(a) == 5:
            offset = arr_of(name, a[4], "offset")
            if offset.shape != (4, 4):
                err(name, "offset ماتریس 4-by-4 باشد")
            position = offset[:3, 3]
            orientation = np.array([1.0, 0, 0, 0])
        elif len(a) >= 6:
            position = vec(name, a[4], "position", 3)
            orientation = quat_norm(
                vec(name, a[5], "orientation", 4))
            offset = np.eye(4)
            offset[:3, 3] = position
        else:
            position = np.zeros(3)
            orientation = np.array([1.0, 0, 0, 0])
            offset = np.eye(4)
        set_field(a[0], "Mesh", struct_of([
            ("Type", mtype),
            ("Color", color.reshape(1, 3)),
            (CLS, "extendedObjectMesh")]))
        set_field(a[0], "MeshColor", color.reshape(1, 3))
        set_field(a[0], "MeshTransform", offset)
        pf["MeshGeometry557"] = geometry
        pf["MeshPosition557"] = position
        pf["MeshOrientation557"] = orientation
        return np.zeros((0, 0))

    def terrain_height(it, a):
        name = "terrainHeight"
        if len(a) < 3 or cls_of(a[0]) != "uavScenario":
            err(name, "terrainHeight(scene,x,y) می‌خواهد")
        sf = fields_of(a[0])
        xs = arr_of(name, a[1], "x")
        ys = arr_of(name, a[2], "y")
        if xs.shape != ys.shape:
            err(name, "x و y هم‌اندازه باشند")
        opts = opts_of(name, a[3:], ["ReferenceFrame"])
        heights = np.zeros(xs.shape)
        for mesh in sf["MeshData554"]:
            for idx in np.ndindex(xs.shape):
                px, py = xs[idx], ys[idx]
                h = None
                if mesh["Type"] == "polygon":
                    if point_in_polygon(
                            px, py, mesh["Corners"]):
                        h = float(mesh["ZRange"][1])
                elif mesh["Type"] == "cylinder":
                    cx, cy, r = mesh["CenterRadius"]
                    if (px - cx) ** 2 + (py - cy) ** 2 \
                            <= r ** 2:
                        h = float(mesh["ZRange"][1])
                elif mesh["Type"] == "surface":
                    d2 = (mesh["X"] - px) ** 2 \
                        + (mesh["Y"] - py) ** 2
                    h = float(mesh["Z"].ravel()[
                        int(np.argmin(d2))])
                elif mesh["Type"] == "custom":
                    verts = mesh["Vertices"]
                    for face in mesh["Faces"]:
                        tri = verts[face]
                        # Barycentric xy containment.
                        m = np.column_stack(
                            [tri[1, :2] - tri[0, :2],
                             tri[2, :2] - tri[0, :2]])
                        if abs(np.linalg.det(m)) < 1e-14:
                            continue
                        uv = np.linalg.solve(
                            m, np.array([px, py])
                            - tri[0, :2])
                        if uv[0] >= 0 and uv[1] >= 0 \
                                and uv[0] + uv[1] <= 1:
                            z = tri[0, 2] + uv[0] * (
                                tri[1, 2] - tri[0, 2]) \
                                + uv[1] * (
                                    tri[2, 2] - tri[0, 2])
                            h = z if h is None \
                                else max(h, z)
                if h is not None:
                    heights[idx] = max(heights[idx], h)
        return heights

    # ---------- D5: lidar vs custom mesh -----------------
    def quat_to_rot(q):
        w, x, y, z = quat_norm(q)
        return np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z),
             2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z),
             2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x),
             1 - 2 * (x * x + y * y)]])

    def eul_zyx_rot(yaw, pitch, roll):
        cy, sy = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        cr, sr = math.cos(roll), math.sin(roll)
        return np.array([[cy, -sy, 0], [sy, cy, 0],
                         [0, 0, 1]]) \
            @ np.array([[cp, 0, sp], [0, 1, 0],
                        [-sp, 0, cp]]) \
            @ np.array([[1, 0, 0], [0, cr, -sr],
                        [0, sr, cr]])

    def lidar_custom_points(sf):
        pf = sf["Platform554"]
        scene = pf["Scene554"]
        customs = [m for m in scene["MeshData554"]
                   if m["Type"] == "custom"]
        if not customs:
            return np.zeros((0, 3))
        model = fields_of(sf["SensorModel"])
        az_res = prop_scalar("read", model,
                             "AzimuthResolution", 0.16)
        el_res = prop_scalar("read", model,
                             "ElevationResolution", 1.25)
        az_lim = np.asarray(model.get(
            "AzimuthLimits", [[-180.0, 180.0]]),
            dtype=float).ravel()
        el_lim = np.asarray(model.get(
            "ElevationLimits", [[-20.0, 20.0]]),
            dtype=float).ravel()
        max_range = prop_scalar("read", model,
                                "MaxRange", 120.0)
        ma = np.radians(np.asarray(
            sf.get("MountingAngles", np.zeros((1, 3))),
            dtype=float).ravel())
        r_plat = quat_to_rot(pf["Quat554"])
        origin = pf["Pos554"] + r_plat @ np.asarray(
            sf.get("MountingLocation", np.zeros((1, 3))),
            dtype=float).ravel()
        r_sensor = r_plat @ eul_zyx_rot(ma[0], ma[1], ma[2])
        points = []
        for el in np.arange(el_lim[0], el_lim[1] + 1e-9,
                            el_res):
            for az in np.arange(az_lim[0],
                                az_lim[1] + 1e-9, az_res):
                azr, elr = math.radians(az), \
                    math.radians(el)
                d_sensor = np.array([
                    math.cos(elr) * math.cos(azr),
                    math.cos(elr) * math.sin(azr),
                    math.sin(elr)])
                d_world = r_sensor @ d_sensor
                best = None
                for mesh in customs:
                    verts = mesh["Vertices"]
                    for face in mesh["Faces"]:
                        t = ray_triangle(
                            origin, d_world, verts[face[0]],
                            verts[face[1]], verts[face[2]])
                        if t is not None and (
                                best is None or t < best):
                            best = t
                if best is not None and best <= max_range:
                    points.append(best * d_sensor)
        return np.array(points) if points \
            else np.zeros((0, 3))

    _sensor_reading_base = sensor_reading

    def sensor_reading(it, sf):  # noqa: F811
        it._nout_stack.append(7)
        try:
            result = _sensor_reading_base(it, sf)
        finally:
            it._nout_stack.pop()
        if isinstance(result, tuple):
            result = list(result)
        if cls_of(sf["SensorModel"]) == \
                "uavLidarPointCloudGenerator" \
                and isinstance(result, list):
            extra = lidar_custom_points(sf)
            if len(extra):
                pts = np.asarray(result[-1], dtype=float)
                merged = np.vstack([pts, extra]) \
                    if len(pts) else extra
                result = list(result)
                result[-1] = merged
        return result

    # ---------- registration -----------------------------
    S = {}

    def reg(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, cat)

    def override(name, fn, arity=(-1, 1)):
        note = "\nگام ۵۵۷: صورت UAV کامل‌تر شد " \
            "(ext_compat557)."
        help_text = ORIG_HELP.get(name, name)
        if "مثال:" in help_text:
            head, tail = help_text.split("مثال:", 1)
            help_text = head.rstrip() + note \
                + "\nمثال:" + tail
        else:
            help_text = help_text + note
        S[name] = (fn, help_text, arity,
                   ORIG_CAT.get(name, cat))

    reg("uavMission", uav_mission,
        "mission = uavMission('Frame','LocalENU',"
        "'HomeLocation',[0 0 0],'Speed',5)\n"
        "مأموریت UAV با HomeLocation و InitialYaw و Frame "
        "و Speed و NumMissionItems.\n"
        "مثال: m = uavMission('Frame','LocalENU',"
        "'HomeLocation',[0 0 0],'Speed',5); "
        "s = m.NumMissionItems")
    reg("addTakeoff", mission_item("addTakeoff"),
        "addTakeoff(mission,altitude)\n"
        "افزودن برخاست به مأموریت؛ Pitch و Yaw پیش‌فرض "
        "NaN درجه.\n"
        "مثال: m = uavMission('Frame','LocalENU',"
        "'Speed',5); addTakeoff(m,20,'Pitch',15,'Yaw',0); "
        "s = m.NumMissionItems")
    reg("addWaypoint", mission_item("addWaypoint"),
        "addWaypoint(mission,position)\n"
        "افزودن نقطهٔ مسیر سه‌عضوی به مأموریت UAV.\n"
        "مثال: m = uavMission('Speed',5); "
        "addWaypoint(m,[10 0 30]); s = m.NumMissionItems")
    reg("addLand", mission_item("addLand"),
        "addLand(mission,position)\n"
        "افزودن فرود به مأموریت UAV.\n"
        "مثال: m = uavMission('Speed',5); "
        "addLand(m,[70 0 0],'Yaw',0); "
        "s = m.NumMissionItems")
    reg("addChangeSpeed", mission_item("addChangeSpeed"),
        "addChangeSpeed(mission,speed)\n"
        "تغییر سرعت مرجع مأموریت برای اقلام بعدی.\n"
        "مثال: m = uavMission('Speed',5); "
        "addWaypoint(m,[10 0 30]); addChangeSpeed(m,20); "
        "s = m.NumMissionItems")
    reg("addLoiter", mission_item("addLoiter"),
        "addLoiter(mission,center,radius,duration)\n"
        "افزودن چرخش پیرامون مرکز به مأموریت UAV.\n"
        "مثال: m = uavMission('Speed',5); "
        "addLoiter(m,[40 0 60],10,20); "
        "s = m.NumMissionItems")
    reg("addHover", mission_item("addHover"),
        "addHover(mission,center,radius,duration)\n"
        "افزودن شناوری به مأموریت UAV.\n"
        "مثال: m = uavMission('Speed',5); "
        "addHover(m,[50 0 70],10,20); "
        "s = m.NumMissionItems")
    reg("waypointTrajectory", waypoint_trajectory,
        "trajectory = waypointTrajectory(waypoints,"
        "timeOfArrival)\n"
        "مسیر نقاط مسیر؛ SampleRate پیش‌فرض 100 و "
        "ReferenceFrame پیش‌فرض NED.\n"
        "مثال: traj = waypointTrajectory("
        "[0 0 0; 10 0 0],[0; 2]); "
        "[p,o,v] = lookupPose(traj,1); s = p(1)")
    reg("polynomialTrajectory", polynomial_trajectory,
        "trajectory = polynomialTrajectory(pp)\n"
        "مسیر چندجمله‌ای تکه‌ای از ساختار pp با breaks و "
        "coefs.\n"
        "مثال: pp = struct('form','pp','breaks',[0 1],"
        "'coefs',[0 0 0 0; 0 0 10 0; 0 0 0 0],"
        "'pieces',1,'order',4,'dim',3); "
        "traj = polynomialTrajectory(pp); "
        "[p,o,v] = lookupPose(traj,0.5); s = p(1)")
    reg("lookupPose", lookup_pose,
        "[position,orientation,velocity,acceleration,"
        "angularVelocity] = lookupPose(trajectory,times)\n"
        "حالت مسیر در زمان‌های نمونه؛ بیرون عمر مسیر "
        "NaN.\n"
        "مثال: traj = waypointTrajectory("
        "[0 0 0; 10 0 0],[0; 2]); "
        "[p,o,v,a,w] = lookupPose(traj,[0; 2]); "
        "s = p(2,1)", (-1, 5))
    reg("multirotorMissionParser",
        mission_parser("multirotorMissionParser"),
        "parser = multirotorMissionParser("
        "'TransitionRadius',2,'TakeoffSpeed',2)\n"
        "پارسر مأموریت چندپروانه؛ خروجی parse مسیر پرواز "
        "چندپروانه است.\n"
        "مثال: parser = multirotorMissionParser("
        "'TransitionRadius',2,'TakeoffSpeed',2); "
        "s = parser.TransitionRadius")
    reg("fixedwingMissionParser",
        mission_parser("fixedwingMissionParser"),
        "parser = fixedwingMissionParser("
        "'TransitionRadius',15,'TakeoffPitch',10)\n"
        "پارسر مأموریت بال‌ثابت؛ خروجی parse مسیر پرواز "
        "بال‌ثابت است.\n"
        "مثال: parser = fixedwingMissionParser("
        "'TransitionRadius',15,'TakeoffPitch',10); "
        "s = parser.TakeoffPitch")
    reg("parse", parse557,
        "parse(p, inputs...)  یا  trajectory = parse(parser,mission)\n"
        "با inputParser ورودی‌ها را با طرحش می‌خواند و p.Results را پر می‌کند؛ با پارسر مأموریت UAV مسیر پرواز NED می‌سازد.\n"
        "مثال: m = uavMission('Frame','LocalENU',"
        "'Speed',5); addTakeoff(m,20); "
        "addWaypoint(m,[10 0 30]); addLand(m,[70 0 0]); "
        "traj = parse(multirotorMissionParser(),m); "
        "s = traj.Waypoints(2,3)")
    reg("multirotorFlightTrajectory",
        flight_trajectory("multirotorFlightTrajectory"),
        "T = multirotorFlightTrajectory(wpts,vels,accs,"
        "jerks,snaps,yaws,toas)\n"
        "مسیر پرواز چندپروانه در NED با Yaws درجه و "
        "TimesOfArrival.\n"
        "مثال: T = multirotorFlightTrajectory("
        "[0 0 0; 2 2 -2],zeros(2,3),zeros(2,3),"
        "zeros(2,3),zeros(2,3),[0; 0],[0; 1]); "
        "s = T.Waypoints(2,3)")
    reg("fixedwingFlightTrajectory",
        flight_trajectory("fixedwingFlightTrajectory"),
        "T = fixedwingFlightTrajectory(wpts,vels,toas)\n"
        "مسیر پرواز بال‌ثابت در NED.\n"
        "مثال: T = fixedwingFlightTrajectory("
        "[0 0 0; 10 0 -5],zeros(2,3),[0; 2]); "
        "s = T.TimesOfArrival(2)")
    reg("uavWindTurbulence", wind_turbulence,
        "wind = uavWindTurbulence('StartTime',10)\n"
        "تلاطم باد فون‌کارمان سکو؛ با addWind افزوده "
        "می‌شود.\n"
        "مثال: w = uavWindTurbulence('StartTime',10,"
        "'BandLimitedNoiseSampleTime',0.1); "
        "s = w.StartTime")
    reg("updateSensors", update_sensors,
        "updateSensors(scene)\n"
        "به‌روز خوانش همهٔ حسگرهای صحنه در زمان کنونی.\n"
        "مثال: scene = uavScenario('UpdateRate',2); "
        "plat = uavPlatform('UAV',scene); "
        "lidar = uavSensor('Lidar',plat,"
        "uavLidarPointCloudGenerator('UpdateRate',2,"
        "'AzimuthLimits',[0 0],'ElevationLimits',[0 0])); "
        "setup(scene); advance(scene); "
        "updateSensors(scene); [u,t,pts] = read(lidar); "
        "s = t")
    reg("show3D", show3d,
        "[ax,plotFrames] = show3D(scene)\n"
        "نمایش سه‌بعدی صحنه؛ در این پیاده‌سازی دستهٔ "
        "ساختاری برمی‌گرداند.\n"
        "مثال: scene = uavScenario(); "
        "[ax,frames] = show3D(scene); s = ax.NumMeshes",
        (-1, 2))
    reg("addGeoFence", add_geofence,
        "addGeoFence(platform,type,geometries,permission)\n"
        "ژئوفنس سکو؛ polygon با {corners,[zmin zmax]} و "
        "permission منطقی.\n"
        "مثال: scene = uavScenario(); "
        "plat = uavPlatform('UAV',scene); "
        "addGeoFence(plat,'polygon',"
        "{[-10 -10; 10 -10; 10 10; -10 10],[0 50]},true); "
        "s = checkPermission(plat,[0 0 10])")
    reg("checkPermission", check_permission,
        "permission = checkPermission(platform,position)\n"
        "مجاز بودن موقعیت سکو بر پایهٔ ژئوفنس‌ها.\n"
        "مثال: scene = uavScenario(); "
        "plat = uavPlatform('UAV',scene); "
        "addGeoFence(plat,'polygon',"
        "{[-10 -10; 10 -10; 10 10; -10 10],[0 50]},"
        "false); s = checkPermission(plat,[0 0 10])")
    reg("updateMesh", update_mesh,
        "updateMesh(platform,type,geometries,color,"
        "position,orientation)\n"
        "مش بدنهٔ سکو؛ quadrotor و fixedwing با {scale}.\n"
        "مثال: scene = uavScenario(); "
        "plat = uavPlatform('UAV',scene); "
        "updateMesh(plat,'quadrotor',{1.5},[0 0 0],"
        "[0 0 0],[1 0 0 0]); s = plat.MeshColor(1)")
    reg("terrainHeight", terrain_height,
        "heights = terrainHeight(scene,x,y)\n"
        "ارتفاع زمین صحنه در موقعیت‌های xy.\n"
        "مثال: scene = uavScenario(); "
        "addMesh(scene,'polygon',"
        "{[-10 -10; 10 -10; 10 10; -10 10],[0 5]},"
        "[0 1 0]); h = terrainHeight(scene,0,0); s = h")
    reg("windAngularRate", wind_angular_rate,
        "rate = windAngularRate(platform)\n"
        "سرعت زاویه‌ای باد بر سکو.\n"
        "مثال: scene = uavScenario(); "
        "plat = uavPlatform('UAV',scene); "
        "r = windAngularRate(plat); s = r(1)")
    reg("removeWind", remove_wind,
        "removeWind(platform,wind)\n"
        "برداشتن مدل باد از سکو.\n"
        "مثال: scene = uavScenario(); "
        "plat = uavPlatform('UAV',scene); "
        "w = uavWindSteady('Velocity',[1 0 0]); "
        "addWind(plat,w); removeWind(plat,w); "
        "v = windVelocity(plat); s = v(1)")
    reg("windDetails", wind_details,
        "details = windDetails(platform)\n"
        "ویژگی مدل‌های باد افزوده‌شده به سکو.\n"
        "مثال: scene = uavScenario(); "
        "plat = uavPlatform('UAV',scene); "
        "addWind(plat,uavWindSteady('Velocity',[1 0 0])); "
        "d = windDetails(plat); s = numel(d)")

    override("step", step557, (-1, 7))
    override("derivative", derivative557, (-1, 1))
    override("read", read557, (-1, 3))
    override("move", move557)
    override("reset", reset557)
    override("release", release557)
    override("clone", clone557)
    override("copy", copy557)
    override("isLocked", is_locked557)
    override("class", class557)
    override("isa", isa557)
    override("isobject", isobject557)
    override("fieldnames", fieldnames557)
    override("properties", properties557)
    override("disp", disp557)
    override("addMesh", add_mesh557)
    override("addWind", add_wind557)
    override("windVelocity", wind_velocity557)
    override("uavPlatform", uav_platform557)
    override("advance", advance557)
    override("setup", setup557)
    return S
