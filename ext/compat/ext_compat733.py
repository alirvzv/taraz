# -*- coding: utf-8 -*-
"""گام ۷۳۳ — سازگاری OPC (Industrial Communication
Toolbox): نقص‌های D1 تا D8 گام ۷۳۰ (fuzz730-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz730؛
mr.py دست نخورد. رجیستری گام ۷۳۰ بسته است، پس این
فایل روی خروجی‌های آن می‌نشیند: کلاینت و گروه و آیتم
و اشتراک را با ID در رجیستری خودش نگه می‌دارد، struct
دست کاربر را درجا به‌روز می‌کند و برای خواندن و نوشتن
به توابع گام ۷۳۰ واگذار می‌کند تا سیگنال تحلیلی و
تاریخچه و کیفیت همان بماند. ۳ نام تازهٔ مستند (غیبت
هر ۳ پیش از ساخت در برابر mr.BUILTINS با جمع کل ۵۸۵۴
راستی‌آزمایی شد): removenode و cleareventlog و
flatnamespace. نام‌های isBad و isUncertain و
isCalculated و unsubscribe و cancelSubscription و
callMethod در صفحه‌های رسمی MathWorks یافت نشدند و
ساخته نشدند؛ addnode نام موجود گراف است و override
شد. قراردادها از صفحه‌های رسمی MathWorks خوانده شد:
subscribe با dataChangeFcn و PublishInterval پیش‌فرض
۱ ثانیه و callback با (subscription, notification[,
userData]) و notification با Node و Data، addnode و
removenode، opcda با Status آغازین 'disconnected' و
connect و read(itm) با ساختار ItemID و Value و
Quality متنی 'Good: Non-specific' و TimeStamp بردار
تاریخ و write(itm,v) بی‌خروجی و Active با 'on' و
'off' و DataChangeFcn گروه، opchda با Status
'disconnected' و Aggregates از کلاس
opc.hda.AggregateTypes و ItemAttributes از کلاس
opc.hda.ItemAttributes، opcua با Status آغازین
'Disconnected' و ServerState '<Not connected>' و
Timeout ده، readValue با کیفیت opc.ua.QualityID و
isGood و isRaw و isInterpolated، resample و double
روی دادهٔ تاریخی، invoke گرهٔ Method، copyobj و
obj2mfile و propinfo و get و set و isvalid و
cleareventlog و flatnamespace.
D1 نیمه‌بسته: connect و disconnect و read و write
کار می‌کنند و آغاز Disconnected است؛ انحراف برچسب‌خورده
این است که نخستین عملیات سروری روی کلاینت تازه
خودکار وصل می‌کند (برای نشکستن سبد گام ۷۳۰) حال آنکه
سند connect صریح می‌خواهد، و پس از disconnect صریح
عملیات خطا می‌دهد. D2 نیمه‌بسته: class نام‌های
مستند opcda و dagroup و daitem و opchda و
opc.ua.Client و opc.ua.Node و opc.ua.Subscription و
opc.ua.QualityID و opc.hda.Data و
opc.hda.AggregateTypes و opc.hda.ItemAttributes را
می‌دهد، نحو متدی با فیلد handle برقرار است،
delete و isvalid کار می‌کند و ویژگی فقط‌خواندنی با
hook انتساب خطا می‌دهد و alias همان شیء را می‌بیند؛
شیء واقعی کلاس نیست. D3 نیمه‌بسته: connect به
میزبان غیرمحلی خطا می‌دهد، اما کشف سرور واقعی و
سرور شبکه‌ای نیست و هر ServerID روی localhost
پذیرفته می‌شود؛ سنجاق ماند. D4 نیمه‌بسته:
flatnamespace افزوده شد؛ فضای نام ثابت دوازده‌آیتمی
و شاخص ۲ و browse بی GUI ماند و سنجاق دارد. D5
نیمه‌بسته: کیفیت readValue شیء QualityID شد و
resample و double و ورودی datetime و duration کار
می‌کند؛ timestamp خروجی هنوز datenum است نه
datetime و tsunion و tsintersect بردار timestamp
می‌دهند نه شیء دادهٔ مستند. D6 نیمه‌بسته: da.Group
و g.Item و Status و Value آیتم و شمار اشتراک درجا
به‌روز می‌شوند و writeValue و opcregister و
setSecurityModel و opcreset خروجی ندارند (موتور
انتساب خروجی صفر را خطا نمی‌دهد و سنجاق دارد) و
opcreset تاریخچهٔ
شبیه‌سازی‌شده را هم پاک می‌کند. D7 نیمه‌بسته: class
و متدهای Aggregates و ItemAttributes برقرار است؛
اشیای نقطه‌دار opc.ua.Client و opc.hda.* ساخته
نمی‌شوند و سنجاق ماند. D8 نیمه‌بسته: callback
اشتراک با نوشتن روی گره واقعاً صدا زده می‌شود و
addnode و removenode کار می‌کند و invoke روی گرهٔ
غیرMethod خطای مستند می‌دهد؛ شبکه و DCOM و پروتکل
باینری UA و گواهی و Simulink و گرهٔ Method واقعی
نیست و سنجاق دارد. حدس‌های برچسب‌خورده: محتوای
EventLog (Type و TimeStamp)، فیلدهای propinfo،
DataChangeCount اشتراک (از سنجاق گام ۷۳۰)، و
بازگشت set(obj) و obj2mfile بی‌نام‌فایل. هیچ معنای
ساختگی تمام‌بسته اعلام نشد.
"""
import datetime as _dt
import math
import time


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    cat = "Industrial Communication Toolbox"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    PREV_ASSIGN = getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK",
                          None)

    S = {"objs": {}}
    Q_GOOD, Q_UNCERTAIN, Q_BAD = 192, 64, 0
    Q_INTERPOLATED, Q_RAW, Q_CALCULATED = \
        0x20000, 0x40000, 0x80000

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def need(name, a, lo, hi=None):
        if len(a) < lo or (hi is not None and len(a) > hi):
            err(name, "شمار ورودی نادرست است")

    def sc(x):
        return np.array([[float(x)]])

    def lg(x):
        return np.array([[bool(x)]])

    def empty():
        return np.empty((0, 0))

    def col(vals):
        return np.asarray(vals, dtype=float).reshape(-1, 1) \
            if len(vals) else np.empty((0, 1))

    def now_dn():
        return time.time() / 86400.0 + 719529.0

    def num(name, v, what):
        try:
            return np.asarray(as_array(v), dtype=float)
        except Exception:
            err(name, f"{what} عددی لازم است")

    def scalar(name, v, what, lo=None):
        a = num(name, v, what)
        if a.size != 1 or not np.isfinite(a.ravel()[0]):
            err(name, f"{what} اسکالر متناهی باشد")
        x = float(a.ravel()[0])
        if lo is not None and x < lo:
            err(name, f"{what} دست‌کم {lo} باشد")
        return x

    def is_struct(v):
        return isinstance(v, StructArray)

    def cell_items(v):
        if isinstance(v, CellArray):
            return [v.data[i][j] for i in range(v.shape[0])
                    for j in range(v.shape[1])]
        return None

    def cell_of(items):
        return CellArray([list(items)]) if items \
            else CellArray([])

    def cell_col(items):
        return CellArray([[x] for x in items]) if items \
            else CellArray([])

    def texts(name, v, what):
        t = text_of(v)
        if t is not None:
            return [t]
        items = cell_items(v)
        if items is not None and all(
                text_of(x) is not None for x in items):
            return [text_of(x) for x in items]
        err(name, f"{what} متن یا سلول متن باشد")

    def is_handle(v):
        return type(v).__name__ == "FunctionHandle"

    def call_cb(it, name, fcn, args):
        params = getattr(fcn, "params", None)
        if params is not None and "varargin" not in params:
            args = args[:len(params)]
        out = it.call_handle(fcn, list(args), 1)
        return out

    # ---------- identity ----------
    def id_of(v):
        if is_struct(v) and v.size == 1 and "ID" in v.fields:
            try:
                return int(np.asarray(
                    v.data[0][0]["ID"], dtype=float)
                    .ravel()[0])
            except Exception:
                return None
        return None

    SIGNATURE = {
        "da": {"Host", "ServerID", "Group"},
        "hda": {"Host", "ServerID", "Aggregates"},
        "ua": {"Hostname", "Port", "Namespace"},
        "group": {"Name", "Item", "UpdateRate"},
        "item": {"ItemID", "DataType", "Parent"},
        "subscription": {"Nodes"},
        "aggregates": {"Kind"},
        "attributes": {"Kind"},
    }

    def rec_of(v, kinds=None):
        rid = id_of(v)
        if rid is None:
            return None
        rec = S["objs"].get(rid)
        if rec is None:
            return None
        if kinds and rec["kind"] not in kinds:
            return None
        if not SIGNATURE[rec["kind"]] <= set(v.fields):
            return None
        return rec

    def is_node(v):
        return is_struct(v) and {"Name", "NamespaceIndex",
                                 "Identifier", "NodeType"} \
            <= set(v.fields)

    def is_data(v):
        return is_struct(v) and {"ItemID", "Value",
                                 "TimeStamp", "Quality"} \
            <= set(v.fields)

    def is_quality(v):
        # غلام (گام ۱۵۲۷): فقط Value و Name کافی نیست؛ realp
        # کنترل هم همین دو فیلد را دارد و انتساب
        # M.Blocks.a.Value به گارد فقط‌خواندنی این‌جا می‌خورد.
        # QualityID واقعی فقط همین پنج فیلد را دارد.
        return is_struct(v) and {"Value", "Name"} \
            <= set(v.fields) and set(v.fields) <= {
                "Value", "Name", "isGood", "isRaw",
                "isInterpolated"}

    def is_serverinfo(v):
        return is_struct(v) and {"Name", "Hostname", "Port",
                                 "Description"} \
            <= set(v.fields)

    def object_class(v):
        rec = rec_of(v)
        if rec is not None:
            return {"da": "opcda", "group": "dagroup",
                    "item": "daitem", "hda": "opchda",
                    "ua": "opc.ua.Client",
                    "subscription": "opc.ua.Subscription",
                    "aggregates": "opc.hda.AggregateTypes",
                    "attributes": "opc.hda.ItemAttributes",
                    }[rec["kind"]]
        if is_quality(v):
            return "opc.ua.QualityID"
        if is_node(v):
            return "opc.ua.Node"
        if is_data(v):
            return "opc.hda.Data"
        if is_serverinfo(v):
            return "opc.ua.ServerInfo"
        return None

    # ---------- method-field injection ----------
    def inject(obj, methods):
        if not is_struct(obj) or obj.size != 1:
            return obj
        # step-730 field lists are shared module constants;
        # never append into them
        obj.fields = list(obj.fields)
        for m in methods:
            if m not in obj.fields:
                obj.fields.append(m)
            if m in obj.data[0][0]:
                continue
            body = ("call", m, [("var", "self733"),
                                ("cellindex",
                                 ("var", "varargin"),
                                 [("colon",)])])
            obj.data[0][0][m] = _mr.FunctionHandle(
                params=["varargin"], body=body,
                captured={"self733": obj})
        return obj

    def inject_array(obj, methods):
        if not is_struct(obj):
            return obj
        if obj.size == 1:
            return inject(obj, methods)
        obj.fields = list(obj.fields)
        for m in methods:
            if m not in obj.fields:
                obj.fields.append(m)
        # StructArray copies element dicts, so handles must
        # be written into the array dicts directly
        for i in range(obj.shape[0]):
            for j in range(obj.shape[1]):
                d = obj.data[i][j]
                elem = StructArray(obj.fields, [[d]])
                for m in methods:
                    if m in d:
                        continue
                    body = ("call", m,
                            [("var", "self733"),
                             ("cellindex",
                              ("var", "varargin"),
                              [("colon",)])])
                    handle = _mr.FunctionHandle(
                        params=["varargin"], body=body,
                        captured={"self733": elem})
                    d[m] = handle
                    elem.data[0][0][m] = handle
        return obj

    DA_M = ("connect", "disconnect", "addgroup",
            "serveritems", "serveritemprops", "getnamespace",
            "browsenamespace", "refresh", "cleareventlog",
            "delete", "copyobj", "obj2mfile", "propinfo",
            "get", "set", "isvalid")
    GROUP_M = ("additem", "clonegroup", "read", "write",
               "refresh", "start", "stop", "delete",
               "copyobj", "obj2mfile", "propinfo", "get",
               "set", "isvalid")
    ITEM_M = ("read", "write", "delete", "copyobj",
              "obj2mfile", "propinfo", "get", "set",
              "isvalid")
    HDA_M = ("connect", "disconnect", "isConnected",
             "readRaw", "readModified", "readAtTime",
             "readProcessed", "readItemAttributes",
             "getNameSpace", "browseNameSpace", "delete",
             "obj2mfile", "propinfo", "get", "set",
             "isvalid")
    UA_M = ("connect", "disconnect", "isConnected",
            "readValue", "writeValue", "readHistory",
            "readAtTime", "readProcessed", "getNamespace",
            "browseNamespace", "getServerStatus",
            "setSecurityModel", "subscribe",
            "findNodeById", "getNodeAttributes", "invoke",
            "delete", "obj2mfile", "propinfo", "get", "set",
            "isvalid")
    NODE_M = ("readValue", "writeValue", "readHistory",
              "findNodeByName", "findNodeById",
              "getAllChildren", "getNodeAttributes",
              "isVariableType", "isObjectType",
              "isMethodType", "isEmptyNode", "invoke",
              "subscribe")
    SUB_M = ("addnode", "removenode", "delete", "isvalid")
    PROP_M = ("getDescription", "getIDFromName",
              "getIDList", "getNameList")
    DATA_M = ("resample", "double", "tsunion",
              "tsintersect", "arrayHasSameTimeStamp",
              "getIndexFromID")
    QUAL_M = ("isGood", "isRaw", "isInterpolated")

    def set_fields(obj, values):
        obj.fields = list(obj.fields)
        d = obj.data[0][0]
        for k, v in values.items():
            if k not in obj.fields:
                obj.fields.append(k)
            d[k] = v
        return obj

    # ---------- connection state ----------
    def is_local(host):
        return str(host).lower() in ("localhost",
                                     "127.0.0.1", "")

    def status_text(rec):
        if rec["kind"] == "ua":
            return "Connected" if rec["state"] == "connected" \
                else "Disconnected"
        return "connected" if rec["state"] == "connected" \
            else "disconnected"

    def sync_client(rec):
        obj = rec["struct"]
        if obj is None:
            return
        vals = {"Status": status_text(rec),
                "Timeout": sc(rec["timeout"])}
        if rec["kind"] == "ua":
            vals["ServerState"] = "Running" \
                if rec["state"] == "connected" \
                else "<Not connected>"
        if rec["kind"] == "da":
            vals["Group"] = cell_of([
                S["objs"][g]["struct"]
                for g in rec["groups"]
                if g in S["objs"]
                and not S["objs"][g]["deleted"]])
        set_fields(obj, vals)

    def log_event(rec, typ):
        obj = rec["struct"]
        if obj is None or "EventLog" not in obj.fields:
            return
        cur = cell_items(obj.data[0][0]["EventLog"]) or []
        cur.append(StructArray(
            ["Type", "TimeStamp"],
            [[{"Type": typ, "TimeStamp": sc(now_dn())}]]))
        set_fields(obj, {"EventLog": cell_of(cur)})

    def do_connect(name, rec):
        if rec["deleted"]:
            err(name, "کلاینت حذف شده است")
        if not is_local(rec["host"]):
            err(name, f"سرور واقعی روی میزبان "
                      f"'{rec['host']}' در تراز نیست؛ "
                      f"فقط سرور شبیه‌سازی‌شدهٔ localhost")
        rec["state"] = "connected"
        sync_client(rec)
        log_event(rec, "Connect")

    def ensure_connected(name, rec):
        """Auto-connect a fresh client (labelled D1
        deviation); an explicitly disconnected or deleted
        client errors, as documented."""
        if rec is None:
            return
        if rec["deleted"]:
            err(name, "شیء OPC حذف شده است")
        if rec["state"] == "connected":
            return
        if rec["state"] == "disconnected":
            err(name, "کلاینت قطع است؛ نخست connect کن")
        do_connect(name, rec)

    def client_of_arg(name, v, kinds=("da", "hda", "ua")):
        rec = rec_of(v, kinds)
        if rec is not None:
            rec["struct"] = v
        return rec

    def parse_pairs(name, a, allowed):
        if len(a) % 2:
            err(name, "جفت نام-مقدار لازم است")
        out = {}
        for i in range(0, len(a), 2):
            t = text_of(a[i])
            if t is None or t.strip().lower() not in allowed:
                err(name, f"ویژگی '{t}' مستند نیست")
            out[t.strip().lower()] = a[i + 1]
        return out

    # ---------- constructors ----------
    def opcda733(it, a):
        need("opcda", a, 2)
        obj = ORIG["opcda"](it, list(a[:2]))
        nv = parse_pairs("opcda", a[2:],
                         {"timeout", "userdata"})
        d = obj.data[0][0]
        rec = {"kind": "da", "id": id_of(obj), "struct": obj,
               "host": d["Host"], "server": d["ServerID"],
               "state": "new", "deleted": False, "groups": [],
               "timeout": 10.0, "userdata": empty()}
        if "timeout" in nv:
            rec["timeout"] = scalar("opcda", nv["timeout"],
                                    "Timeout", lo=0)
        if "userdata" in nv:
            rec["userdata"] = nv["userdata"]
        S["objs"][rec["id"]] = rec
        set_fields(obj, {"Type": "opcda",
                         "UserData": rec["userdata"]})
        sync_client(rec)
        return inject(obj, DA_M)

    def opchda733(it, a):
        need("opchda", a, 2)
        obj = ORIG["opchda"](it, list(a[:2]))
        nv = parse_pairs("opchda", a[2:],
                         {"timeout", "userdata"})
        d = obj.data[0][0]
        rec = {"kind": "hda", "id": id_of(obj), "struct": obj,
               "host": d["Host"], "server": d["ServerID"],
               "state": "new", "deleted": False,
               "timeout": 10.0, "userdata": empty()}
        if "timeout" in nv:
            rec["timeout"] = scalar("opchda", nv["timeout"],
                                    "Timeout", lo=0)
        if "userdata" in nv:
            rec["userdata"] = nv["userdata"]
        S["objs"][rec["id"]] = rec
        set_fields(obj, {"Type": "opchda",
                         "UserData": rec["userdata"]})
        sync_client(rec)
        for field, kind in (("Aggregates", "aggregates"),
                            ("ItemAttributes", "attributes")):
            sub = d[field]
            srec = {"kind": kind, "id": id_of(sub),
                    "struct": sub, "deleted": False}
            S["objs"][srec["id"]] = srec
            inject(sub, PROP_M)
        return inject(obj, HDA_M)

    def opcua733(it, a):
        need("opcua", a, 1)
        # name-value tail after host/port or serverinfo
        base = list(a)
        nv = {}
        if len(a) >= 3 and text_of(a[-2]) is not None and \
                text_of(a[-2]).strip().lower() in (
                        "timeout", "userdata"):
            nv = parse_pairs("opcua", a[-2:],
                             {"timeout", "userdata"})
            base = list(a[:-2])
        obj = ORIG["opcua"](it, base)
        d = obj.data[0][0]
        rec = {"kind": "ua", "id": id_of(obj), "struct": obj,
               "host": d["Hostname"],
               "port": int(np.asarray(d["Port"], float)
                           .ravel()[0]),
               "state": "new", "deleted": False,
               "timeout": 10.0, "userdata": empty()}
        if "timeout" in nv:
            rec["timeout"] = scalar("opcua", nv["timeout"],
                                    "Timeout", lo=0)
        if "userdata" in nv:
            rec["userdata"] = nv["userdata"]
        S["objs"][rec["id"]] = rec
        set_fields(obj, {"UserData": rec["userdata"]})
        sync_client(rec)
        inject_array(d["Namespace"], NODE_M)
        return inject(obj, UA_M)

    def sync_group(rec):
        obj = rec["struct"]
        if obj is None:
            return
        set_fields(obj, {
            "Name": rec["name"], "Type": "dagroup",
            "Active": "on" if rec["active"] else "off",
            "Subscription": rec["subscription"],
            "DataChangeFcn": rec["datachangefcn"]
                if rec["datachangefcn"] is not None
                else empty(),
            "DeadbandPercent": sc(rec["deadband"]),
            "UpdateRate": sc(rec["rate"]),
            "RecordsToAcquire": sc(rec["records_to"]),
            "RecordsAcquired": sc(rec["records_acquired"]),
            "LoggingMode": rec["logging_mode"],
            "Logging": "on" if rec["logging"] else "off",
            "Item": cell_of([
                S["objs"][i]["struct"]
                for i in rec["items"]
                if i in S["objs"]
                and not S["objs"][i]["deleted"]])})

    def register_group(obj, da_rec):
        rec = {"kind": "group", "id": id_of(obj),
               "struct": obj, "parent": da_rec["id"],
               "name": obj.data[0][0]["Name"],
               "items": [], "active": True,
               "subscription": "on", "datachangefcn": None,
               "deadband": 0.0,
               "rate": float(np.asarray(
                   obj.data[0][0]["UpdateRate"], float)
                   .ravel()[0]),
               "records_to": float(np.asarray(
                   obj.data[0][0]["RecordsToAcquire"], float)
                   .ravel()[0]),
               "records_acquired": 0, "logging": False,
               "logging_mode": "memory", "log": [],
               "deleted": False}
        S["objs"][rec["id"]] = rec
        if rec["id"] not in da_rec["groups"]:
            da_rec["groups"].append(rec["id"])
        sync_group(rec)
        inject(obj, GROUP_M)
        sync_client(da_rec)
        return rec

    def addgroup733(it, a):
        need("addgroup", a, 1)
        da = client_of_arg("addgroup", a[0], ("da",))
        if da is not None and da["deleted"]:
            err("addgroup", "کلاینت حذف شده است")
        rest = list(a[1:])
        nv = {}
        if rest and text_of(rest[0]) is not None and \
                len(rest) >= 3:
            nv = parse_pairs("addgroup", rest[1:],
                             {"updaterate", "active",
                              "subscription",
                              "datachangefcn",
                              "deadbandpercent",
                              "recordstoacquire"})
            rest = rest[:1]
        obj = ORIG["addgroup"](it, [a[0]] + rest)
        if da is None:
            return obj
        rec = register_group(obj, da)
        for k, v in nv.items():
            apply_prop("addgroup", rec, k, v)
        sync_group(rec)
        return obj

    def quality_text(code):
        major = (int(code) >> 6) & 3
        if major == 3:
            return "Good: Non-specific"
        if major == 1:
            return "Uncertain: Non-specific"
        return "Bad: Non-specific"

    def sync_item(rec):
        obj = rec["struct"]
        if obj is None:
            return
        set_fields(obj, {
            "Type": "daitem",
            "Active": "on" if rec["active"] else "off"})

    def register_item(obj, grp_rec):
        d = obj.data[0][0]
        rec = {"kind": "item", "id": id_of(obj),
               "struct": obj, "group": grp_rec["id"],
               "item_id": d["ItemID"], "active": True,
               "deleted": False}
        S["objs"][rec["id"]] = rec
        if rec["id"] not in grp_rec["items"]:
            grp_rec["items"].append(rec["id"])
        q = d.get("Quality")
        if q is not None and not isinstance(q, str):
            try:
                code = float(np.asarray(q, float).ravel()[0])
                set_fields(obj, {"Quality": quality_text(code)})
            except Exception:
                pass
        sync_item(rec)
        inject(obj, ITEM_M)
        return rec

    def group_of_arg(name, v):
        rec = rec_of(v, ("group",))
        if rec is not None:
            rec["struct"] = v
        return rec

    def additem733(it, a):
        need("additem", a, 2, 3)
        grp = group_of_arg("additem", a[0])
        if grp is not None and grp["deleted"]:
            err("additem", "گروه حذف شده است")
        dtype = None
        if len(a) == 3:
            dtype = text_of(a[2])
            if dtype is None:
                err("additem", "dataType متن باشد")
        obj = ORIG["additem"](it, list(a[:2]))
        if grp is None:
            return obj
        if obj.size == 1:
            rec = register_item(obj, grp)
            if dtype:
                set_fields(obj, {"DataType": dtype})
        else:
            for i in range(obj.shape[0]):
                for j in range(obj.shape[1]):
                    elem = StructArray(obj.fields,
                                       [[obj.data[i][j]]])
                    register_item(elem, grp)
                    if dtype:
                        set_fields(elem, {"DataType": dtype})
            inject_array(obj, ITEM_M)
        sync_group(grp)
        return obj

    def clonegroup733(it, a):
        need("clonegroup", a, 2, 2)
        grp = group_of_arg("clonegroup", a[0])
        obj = ORIG["clonegroup"](it, list(a))
        if grp is None:
            return obj
        da = S["objs"][grp["parent"]]
        clone_items = cell_items(obj.data[0][0]["Item"]) or []
        rec = register_group(obj, da)
        rec["active"] = grp["active"]
        rec["subscription"] = grp["subscription"]
        rec["datachangefcn"] = grp["datachangefcn"]
        rec["deadband"] = grp["deadband"]
        for elem in clone_items:
            register_item(elem, rec)
        sync_group(rec)
        sync_client(da)
        return obj

    # ---------- connect / disconnect ----------
    def connect733(it, a):
        if len(a) == 1:
            rec = client_of_arg("connect", a[0])
            if rec is not None:
                do_connect("connect", rec)
                return empty()
        return ORIG["connect"](it, a)

    def disconnect733(it, a):
        if len(a) == 1:
            rec = client_of_arg("disconnect", a[0])
            if rec is not None:
                if rec["deleted"]:
                    err("disconnect", "کلاینت حذف شده است")
                rec["state"] = "disconnected"
                sync_client(rec)
                log_event(rec, "Disconnect")
                return empty()
        return ORIG["disconnect"](it, a)

    def is_connected733(it, a):
        need("isConnected", a, 1, 1)
        rec = client_of_arg("isConnected", a[0])
        if rec is not None:
            return lg(rec["state"] == "connected"
                      and not rec["deleted"])
        return ORIG["isConnected"](it, a)

    # ---------- value access through step 730 ----------
    NODE_F = ["Name", "NamespaceIndex", "Identifier",
              "NodeType", "Children", "Historizing",
              "Description", "ClientID"]

    def node_for_item(item_id):
        return StructArray(NODE_F, [[{
            "Name": item_id, "NamespaceIndex": sc(2),
            "Identifier": item_id, "NodeType": "Variable",
            "Children": CellArray([]),
            "Historizing": lg(True),
            "Description": item_id, "ClientID": sc(0)}]])

    def read_item_value(it, item_id):
        # multi_out slices to the caller's requested count;
        # ask for all three outputs explicitly
        it._nout_stack.append(3)
        try:
            out = ORIG["readValue"](
                it, [node_for_item(item_id)])
        finally:
            it._nout_stack.pop()
        vals = list(out)
        v, t, q = vals[0], vals[1], vals[2]
        code = float(np.asarray(q, float).ravel()[0])
        ts = float(np.asarray(t, float).ravel()[0])
        return v, ts, code

    def datevec(dn):
        ordinal = int(math.floor(dn)) - 366
        frac = dn - math.floor(dn)
        base = _dt.datetime.fromordinal(max(1, ordinal))
        moment = base + _dt.timedelta(days=frac)
        sec = moment.second + moment.microsecond / 1e6
        return np.array([[moment.year, moment.month,
                          moment.day, moment.hour,
                          moment.minute, sec]], dtype=float)

    def da_of_item(rec):
        grp = S["objs"].get(rec["group"])
        if grp is None:
            return None, None
        return grp, S["objs"].get(grp["parent"])

    def update_item_struct(rec, v, ts, code):
        if rec["struct"] is not None:
            set_fields(rec["struct"], {
                "Value": v, "Quality": quality_text(code),
                "TimeStamp": sc(ts)})

    def notify(it, item_id, value, ts, code, node=None):
        """UA subscription callbacks + DA DataChangeFcn."""
        for rec in list(S["objs"].values()):
            if rec["kind"] == "subscription" \
                    and rec["active"] and not rec["deleted"] \
                    and item_id in rec["item_ids"]:
                rec["count"] += 1
                sync_sub(rec)
                if rec["cb"] is not None:
                    notif = StructArray(
                        ["Node", "Data"], [[{
                            "Node": node if node is not None
                                else node_for_item(item_id),
                            "Data": StructArray(
                                ["Value", "TimeStamp",
                                 "Quality"], [[{
                                     "Value": value,
                                     "TimeStamp": sc(ts),
                                     "Quality": wrap_quality(
                                         [code])}]])}]])
                    args = [rec["struct"], notif]
                    if rec["userdata"] is not None:
                        args.append(rec["userdata"])
                    call_cb(it, "subscribe", rec["cb"], args)
            elif rec["kind"] == "group" \
                    and not rec["deleted"] \
                    and rec["subscription"] == "on" \
                    and rec["active"] \
                    and rec["datachangefcn"] is not None:
                hit = [S["objs"][i] for i in rec["items"]
                       if i in S["objs"]
                       and S["objs"][i]["item_id"] == item_id
                       and S["objs"][i]["active"]]
                if hit:
                    fcn = rec["datachangefcn"]
                    if is_handle(fcn):
                        event = StructArray(
                            ["Type", "Data"], [[{
                                "Type": "DataChange",
                                "Data": StructArray(
                                    ["ItemID", "Value",
                                     "Quality", "TimeStamp"],
                                    [[{"ItemID": item_id,
                                       "Value": value,
                                       "Quality":
                                           quality_text(code),
                                       "TimeStamp":
                                           datevec(ts)}]])}]])
                        call_cb(it, "DataChangeFcn", fcn,
                                [rec["struct"], event])
        # logging groups record the change
        for rec in list(S["objs"].values()):
            if rec["kind"] == "group" and rec["logging"] \
                    and not rec["deleted"] and any(
                        i in S["objs"]
                        and S["objs"][i]["item_id"] == item_id
                        for i in rec["items"]):
                log_record(rec)

    def log_record(grp):
        grp["records_acquired"] += 1
        grp["log"].append(now_dn())
        if math.isfinite(grp["records_to"]) and \
                grp["records_acquired"] >= grp["records_to"]:
            grp["logging"] = False
        sync_group(grp)

    def item_recs_of(name, v):
        rec = rec_of(v, ("item",))
        if rec is not None:
            rec["struct"] = v
            return [rec]
        if is_struct(v) and "ItemID" in v.fields \
                and v.size > 1:
            out = []
            for i in range(v.shape[0]):
                for j in range(v.shape[1]):
                    elem = StructArray(v.fields,
                                       [[v.data[i][j]]])
                    r = rec_of(elem, ("item",))
                    if r is None:
                        return None
                    r["struct"] = elem
                    out.append(r)
            return out
        return None

    def read733(it, a):
        if a:
            grp = group_of_arg("read", a[0])
            items = None
            if grp is not None:
                items = [S["objs"][i] for i in grp["items"]
                         if i in S["objs"]
                         and not S["objs"][i]["deleted"]]
            else:
                items = item_recs_of("read", a[0])
            if items is not None:
                source = "cache"
                if len(a) >= 2:
                    t = text_of(a[1])
                    if t is None or t.strip().lower() not in (
                            "cache", "device", "async"):
                        err("read", "منبع 'cache' یا 'device' "
                                    "یا 'async' است")
                    source = t.strip().lower()
                if source == "async":
                    err("read", "خواندن async در تراز نیست؛ "
                                "'cache' یا 'device' بگیر")
                rows = []
                for rec in items:
                    if rec["deleted"]:
                        err("read", "آیتم حذف شده است")
                    _, da = da_of_item(rec)
                    if da is not None:
                        ensure_connected("read", da)
                    if not rec["active"] \
                            and source == "cache":
                        v, ts = empty(), now_dn()
                        qtext = "Bad: Out of Service"
                        code = Q_BAD
                    else:
                        v, ts, code = read_item_value(
                            it, rec["item_id"])
                        qtext = quality_text(code)
                    update_item_struct(rec, v, ts, code)
                    if qtext == "Bad: Out of Service" \
                            and rec["struct"] is not None:
                        set_fields(rec["struct"],
                                   {"Quality": qtext})
                    rows.append({
                        "ItemID": rec["item_id"], "Value": v,
                        "Quality": qtext,
                        "TimeStamp": datevec(ts)})
                if grp is not None:
                    sync_group(grp)
                fields = ["ItemID", "Value", "Quality",
                          "TimeStamp"]
                return StructArray(fields, [rows]) \
                    if rows else StructArray(fields, [[]])
        return ORIG["read"](it, a)

    def write733(it, a):
        if len(a) >= 2:
            grp = group_of_arg("write", a[0])
            items = None
            if grp is not None:
                items = [S["objs"][i] for i in grp["items"]
                         if i in S["objs"]
                         and not S["objs"][i]["deleted"]]
            else:
                items = item_recs_of("write", a[0])
            if items is not None:
                vals = cell_items(a[1])
                if vals is None:
                    arr = None
                    try:
                        arr = np.asarray(as_array(a[1]),
                                         dtype=float)
                    except Exception:
                        arr = None
                    if arr is not None and arr.size == \
                            len(items) and len(items) > 1:
                        vals = [sc(x) for x in arr.ravel()]
                    else:
                        vals = [a[1]]
                if len(vals) != len(items):
                    err("write", "شمار مقدارها با آیتم‌ها "
                                 "برابر باشد")
                for rec, v in zip(items, vals):
                    if rec["deleted"]:
                        err("write", "آیتم حذف شده است")
                    _, da = da_of_item(rec)
                    if da is not None:
                        ensure_connected("write", da)
                    ORIG["writeValue"](
                        it, [node_for_item(rec["item_id"]), v])
                    val, ts, code = read_item_value(
                        it, rec["item_id"])
                    update_item_struct(rec, val, ts, code)
                    notify(it, rec["item_id"], val, ts, code)
                if grp is not None:
                    sync_group(grp)
                return empty()
        return ORIG["write"](it, a)

    def refresh733(it, a):
        if len(a) == 1:
            grp = group_of_arg("refresh", a[0])
            da = client_of_arg("refresh", a[0], ("da",))
            groups = []
            if grp is not None:
                groups = [grp]
            elif da is not None:
                groups = [S["objs"][g] for g in da["groups"]
                          if g in S["objs"]
                          and not S["objs"][g]["deleted"]]
            if groups or da is not None:
                if da is not None:
                    ensure_connected("refresh", da)
                for g in groups:
                    _, parent = (g, S["objs"].get(
                        g["parent"]))
                    if parent is not None:
                        ensure_connected("refresh", parent)
                    for iid in g["items"]:
                        rec = S["objs"].get(iid)
                        if rec is None or rec["deleted"]:
                            continue
                        old = rec["struct"].data[0][0].get(
                            "Value") if rec["struct"] else None
                        v, ts, code = read_item_value(
                            it, rec["item_id"])
                        update_item_struct(rec, v, ts, code)
                        changed = True
                        try:
                            changed = not np.allclose(
                                np.asarray(old, float),
                                np.asarray(v, float))
                        except Exception:
                            changed = old is not v
                        if changed:
                            notify(it, rec["item_id"], v, ts,
                                   code)
                    sync_group(g)
                return empty()
        return ORIG["refresh"](it, a)

    def start733(it, a):
        if len(a) == 1:
            grp = group_of_arg("start", a[0])
            if grp is not None:
                if grp["deleted"]:
                    err("start", "گروه حذف شده است")
                parent = S["objs"].get(grp["parent"])
                if parent is not None:
                    ensure_connected("start", parent)
                grp["logging"] = True
                grp["records_acquired"] = 0
                grp["log"] = []
                log_record(grp)
                return empty()
        return ORIG["start"](it, a)

    def stop733(it, a):
        if len(a) == 1:
            grp = group_of_arg("stop", a[0])
            if grp is not None:
                grp["logging"] = False
                sync_group(grp)
                return empty()
        return ORIG["stop"](it, a)

    def cleareventlog733(it, a):
        need("cleareventlog", a, 1, 1)
        da = client_of_arg("cleareventlog", a[0], ("da",))
        if da is None:
            err("cleareventlog", "کلاینت opcda لازم است")
        set_fields(da["struct"], {"EventLog": CellArray([])})
        return empty()

    # ---------- quality object ----------
    def wrap_quality(codes):
        dicts = []
        for code in codes:
            major = (int(code) >> 6) & 3
            name = {3: "Good", 1: "Uncertain"}.get(
                major, "Bad")
            dicts.append({"Value": sc(code), "Name": name})
        obj = StructArray(["Value", "Name"],
                          [[d] for d in dicts]) \
            if dicts else StructArray(["Value", "Name"], [[]])
        return inject_array(obj, QUAL_M)

    def quality_codes(name, v):
        if is_quality(v):
            return np.asarray(
                [float(np.asarray(
                    v.data[i][j]["Value"], float).ravel()[0])
                 for i in range(v.shape[0])
                 for j in range(v.shape[1])],
                dtype=float).reshape(v.shape)
        t = text_of(v)
        if t is not None:
            low = t.lower()
            if low.startswith("good"):
                return np.array([[float(Q_GOOD | Q_RAW)]])
            if low.startswith("uncertain"):
                return np.array([[float(Q_UNCERTAIN)]])
            if low.startswith("bad"):
                return np.array([[float(Q_BAD)]])
            err(name, f"کیفیت '{t}' شناخته نیست")
        return num(name, v, "quality")

    def quality_pred(name, test):
        def fn(it, a):
            need(name, a, 1, 1)
            q = quality_codes(name, a[0]).astype(np.int64)
            return test(q)
        return fn

    is_good733 = quality_pred(
        "isGood", lambda q: ((q >> 6) & 3) == 3)
    is_raw733 = quality_pred(
        "isRaw", lambda q: (q & Q_RAW) != 0)
    is_interp733 = quality_pred(
        "isInterpolated",
        lambda q: (q & Q_INTERPOLATED) != 0)

    # ---------- UA value / subscription ----------
    def ua_for_nodes(name, a):
        """Ensure the UA client behind a call is connected."""
        if not a:
            return
        rec = client_of_arg(name, a[0], ("ua",))
        if rec is not None:
            ensure_connected(name, rec)
            return
        if is_node(a[0]):
            for i in range(a[0].shape[0]):
                for j in range(a[0].shape[1]):
                    cid = a[0].data[i][j].get("ClientID")
                    if cid is not None:
                        try:
                            cid = int(np.asarray(
                                cid, float).ravel()[0])
                        except Exception:
                            cid = 0
                        ua = S["objs"].get(cid)
                        if ua is not None \
                                and ua["kind"] == "ua":
                            ensure_connected(name, ua)
                            return

    def node_dicts(v):
        if not is_node(v):
            return []
        return [v.data[i][j] for i in range(v.shape[0])
                for j in range(v.shape[1])]

    def node_item_id(d):
        return text_of(d.get("Identifier"))

    def read_value733(it, a):
        ua_for_nodes("readValue", a)
        out = ORIG["readValue"](it, list(a))
        vals = list(out) if type(out).__name__ == "MultiOut" \
            else [out]
        if len(vals) >= 3:
            q = np.asarray(vals[2], dtype=float).ravel()
            vals[2] = wrap_quality([float(x) for x in q])
            return multi_out(it, vals)
        return out

    def write_value733(it, a):
        ua_for_nodes("writeValue", a)
        ORIG["writeValue"](it, list(a))
        # notify subscriptions / DA callbacks
        nodes = a[1] if len(a) >= 2 and \
            client_of_arg("writeValue", a[0], ("ua",)) \
            is not None else a[0]
        for d in node_dicts(nodes):
            item_id = node_item_id(d)
            if item_id:
                v, ts, code = read_item_value(it, item_id)
                node = StructArray(
                    [f for f in nodes.fields if f in d],
                    [[d]])
                notify(it, item_id, v, ts, code, node=node)
        return empty()

    def sync_sub(rec):
        obj = rec["struct"]
        if obj is None:
            return
        set_fields(obj, {
            "Active": lg(rec["active"] and not rec["deleted"]),
            "Nodes": rec["nodes_obj"],
            "DataChangedFcn": rec["cb"]
                if rec["cb"] is not None else empty(),
            "PublishInterval": sc(rec["publish_interval"]),
            "PublishingInterval":
                sc(rec["publish_interval"] * 1000.0),
            "DataChangeCount": sc(rec["count"]),
            "Server": rec["server"]})

    def subscribe733(it, a):
        need("subscribe", a, 2)
        ua = client_of_arg("subscribe", a[0], ("ua",))
        if ua is None:
            err("subscribe", "کلاینت opcua لازم است")
        ensure_connected("subscribe", ua)
        cb, userdata, interval = None, None, 1.0
        rest = list(a[2:])
        if rest and is_handle(rest[0]):
            cb = rest.pop(0)
        elif rest and cell_items(rest[0]) is not None:
            items = cell_items(rest[0])
            if items and is_handle(items[0]):
                cb = items[0]
                userdata = items[1] if len(items) > 1 else None
                rest.pop(0)
        if rest:
            nv = parse_pairs("subscribe", rest,
                             {"publishinterval",
                              "publishinginterval"})
            for k, v in nv.items():
                interval = scalar("subscribe", v,
                                  "PublishInterval", lo=0)
        obj = ORIG["subscribe"](it, [a[0], a[1]])
        dicts = node_dicts(a[1])
        rec = {"kind": "subscription", "id": id_of(obj),
               "struct": obj, "client": ua["id"],
               "item_ids": [node_item_id(d) for d in dicts],
               "nodes_obj": inject_array(a[1], NODE_M),
               "cb": cb, "userdata": userdata, "count": 0,
               "active": True, "deleted": False,
               "publish_interval": interval,
               "server": ua["host"]}
        S["objs"][rec["id"]] = rec
        sync_sub(rec)
        return inject(obj, SUB_M)

    def sub_of_arg(name, v):
        rec = rec_of(v, ("subscription",))
        if rec is not None:
            rec["struct"] = v
        return rec

    def addnode733(it, a):
        if len(a) == 2:
            rec = sub_of_arg("addnode", a[0])
            if rec is not None:
                if rec["deleted"]:
                    err("addnode", "اشتراک حذف شده است")
                dicts = node_dicts(a[1])
                if not dicts:
                    err("addnode", "گرهٔ OPC UA لازم است")
                for d in dicts:
                    if d["NodeType"] != "Variable":
                        err("addnode",
                            "فقط گرهٔ Variable اشتراک دارد")
                    iid = node_item_id(d)
                    if iid not in rec["item_ids"]:
                        rec["item_ids"].append(iid)
                old = node_dicts(rec["nodes_obj"])
                merged = old + [d for d in dicts
                                if node_item_id(d) not in
                                [node_item_id(x) for x in old]]
                rec["nodes_obj"] = inject_array(
                    StructArray(list(a[1].fields),
                                [[d] for d in merged])
                    if merged else a[1], NODE_M)
                sync_sub(rec)
                return empty()
        return ORIG["addnode"](it, a)

    def removenode733(it, a):
        need("removenode", a, 2, 2)
        rec = sub_of_arg("removenode", a[0])
        if rec is None:
            err("removenode", "اشتراک OPC UA لازم است")
        drop = [node_item_id(d) for d in node_dicts(a[1])]
        rec["item_ids"] = [i for i in rec["item_ids"]
                           if i not in drop]
        keep = [d for d in node_dicts(rec["nodes_obj"])
                if node_item_id(d) not in drop]
        rec["nodes_obj"] = inject_array(
            StructArray(list(rec["nodes_obj"].fields),
                        [[d] for d in keep])
            if keep else StructArray(
                list(rec["nodes_obj"].fields), [[]]),
            NODE_M)
        sync_sub(rec)
        return empty()

    def invoke733(it, a):
        node = None
        if len(a) >= 2 and client_of_arg(
                "invoke", a[0], ("ua",)) is not None:
            ua_for_nodes("invoke", a)
            node = a[1]
        elif a and is_node(a[0]):
            node = a[0]
        if node is not None:
            dicts = node_dicts(node)
            if dicts and dicts[0]["NodeType"] != "Method":
                err("invoke", "گره از نوع Method نیست")
            err("invoke", "گرهٔ Method واقعی در فضای نام "
                          "شبیه‌سازی‌شده نیست")
        return ORIG["invoke"](it, a)

    # ---------- server operations / history ----------
    def server_op(name, kinds=("da", "hda", "ua")):
        def fn(it, a):
            if a:
                rec = client_of_arg(name, a[0], kinds)
                if rec is not None:
                    ensure_connected(name, rec)
            out = ORIG[name](it, list(a))
            if is_node(out):
                inject_array(out, NODE_M)
            return out
        return fn

    def conv_time(v):
        if isinstance(v, DateTimeArray):
            return np.asarray(v.data, dtype=float)
        if isinstance(v, DurationArray):
            return np.asarray(v.data, dtype=float) * 86400.0
        return v

    def history_op(name):
        def fn(it, a):
            a = [conv_time(v) for v in a]
            if a:
                rec = client_of_arg(name, a[0], ("hda", "ua"))
                if rec is not None:
                    ensure_connected(name, rec)
                elif is_node(a[0]):
                    ua_for_nodes(name, a)
            out = ORIG[name](it, list(a))
            if is_data(out):
                inject_array(out, DATA_M)
            return out
        return fn

    def get_server_status733(it, a):
        need("getServerStatus", a, 1, 1)
        rec = client_of_arg("getServerStatus", a[0], ("ua",))
        if rec is not None:
            ensure_connected("getServerStatus", rec)
        return ORIG["getServerStatus"](it, list(a))

    def set_security733(it, a):
        need("setSecurityModel", a, 1)
        rec = client_of_arg("setSecurityModel", a[0],
                            ("ua",))
        out = ORIG["setSecurityModel"](it, list(a))
        if rec is not None and is_struct(out):
            set_fields(rec["struct"], {
                "SecurityModel":
                    out.data[0][0].get("SecurityModel", "")})
        return empty()

    def opcuanode733(it, a):
        out = ORIG["opcuanode"](it, list(a))
        if is_node(out):
            inject_array(out, NODE_M)
        return out

    def node_op(name):
        def fn(it, a):
            out = ORIG[name](it, list(a))
            if is_node(out):
                inject_array(out, NODE_M)
            return out
        return fn

    def flatnamespace733(it, a):
        need("flatnamespace", a, 1, 1)
        v = a[0]
        rec = client_of_arg("flatnamespace", v, ("da", "hda"))
        if rec is not None:
            ensure_connected("flatnamespace", rec)
            fn = "getnamespace" if rec["kind"] == "da" \
                else "getNameSpace"
            v = ORIG[fn](it, [a[0]])
        if is_node(v):
            flat = []

            def walk(dicts):
                for d in dicts:
                    flat.append(d)
                    kids = d.get("Children")
                    if is_struct(kids):
                        walk([kids.data[i][j]
                              for i in range(kids.shape[0])
                              for j in range(kids.shape[1])])
            walk(node_dicts(v))
            return inject_array(
                StructArray(list(v.fields), [[d] for d in flat])
                if flat else StructArray(list(v.fields), [[]]),
                NODE_M)
        if is_struct(v) and "ItemIDs" in v.fields:
            return v.data[0][0]["ItemIDs"]
        err("flatnamespace",
            "فضای نام getnamespace یا گره‌های UA لازم است")

    def opcfind733(it, a):
        out = ORIG["opcfind"](it, list(a))
        items = cell_items(out)
        if items is None:
            return out
        keep = []
        for obj in items:
            rec = rec_of(obj)
            if rec is not None:
                if rec["deleted"]:
                    continue
                # present live state, not the step-730
                # snapshot
                live = rec["struct"]
                if live is not None:
                    keep.append(live)
                    continue
            keep.append(obj)
        return cell_of(keep)

    def opcreset733(it, a):
        need("opcreset", a, 0, 0)
        for rec in S["objs"].values():
            rec["deleted"] = True
            if rec["kind"] in ("da", "hda", "ua"):
                rec["state"] = "disconnected"
                sync_client(rec)
        S["objs"].clear()
        ORIG["opcreset"](it, [])
        return empty()

    def opcregister733(it, a):
        ORIG["opcregister"](it, list(a))
        return empty()

    # ---------- data object ----------
    def data_elements(name, v):
        if not is_data(v):
            err(name, "شیء دادهٔ OPC لازم است")
        return [v.data[i][j] for i in range(v.shape[0])
                for j in range(v.shape[1])]

    def double733(it, a):
        if len(a) == 1 and is_data(a[0]):
            elems = data_elements("double", a[0])
            stamps = [np.asarray(d["TimeStamp"], float).ravel()
                      for d in elems]
            if stamps and any(
                    s.shape != stamps[0].shape
                    or not np.allclose(s, stamps[0])
                    for s in stamps[1:]):
                err("double", "timestamp عنصرها یکسان نیست؛ "
                              "نخست tsunion یا resample کن")
            cols = []
            for d in elems:
                vals = d["Value"]
                if isinstance(vals, CellArray):
                    err("double", "مقدار متنی double نمی‌شود")
                cols.append(np.asarray(vals, float).ravel())
            if not cols:
                return np.empty((0, 0))
            return np.column_stack(cols)
        return ORIG["double"](it, a)

    def resample733(it, a):
        if len(a) >= 2 and is_data(a[0]):
            elems = data_elements("resample", a[0])
            new_ts = np.asarray(
                conv_time(a[1]) if not is_struct(a[1])
                else a[1], dtype=float) \
                if not isinstance(a[1], (DateTimeArray,
                                         DurationArray)) \
                else np.asarray(conv_time(a[1]),
                                dtype=float)
            new_ts = np.asarray(as_array(new_ts)
                                if not isinstance(
                                    new_ts, np.ndarray)
                                else new_ts, dtype=float).ravel()
            method = "linear"
            if len(a) >= 3:
                t = text_of(a[2])
                if t is None or t.strip().lower() not in (
                        "linear", "hold", "nearest",
                        "spline", "pchip"):
                    err("resample", "روش linear یا hold یا "
                                    "nearest یا spline یا "
                                    "pchip است")
                method = t.strip().lower()
            rows = []
            for d in elems:
                ts = np.asarray(d["TimeStamp"], float).ravel()
                vals = d["Value"]
                if isinstance(vals, CellArray):
                    if method != "hold":
                        err("resample",
                            "مقدار متنی فقط hold دارد")
                    texts_v = [vals.data[i][0]
                               for i in range(vals.shape[0])]
                    out_v = []
                    for t in new_ts:
                        k = int(np.searchsorted(
                            ts, t, side="right")) - 1
                        out_v.append(texts_v[max(0, k)]
                                     if texts_v else "")
                    rows.append({
                        "ItemID": d["ItemID"],
                        "Value": cell_col(out_v),
                        "TimeStamp": col(new_ts),
                        "Quality": col(
                            [Q_GOOD | Q_INTERPOLATED]
                            * len(new_ts))})
                    continue
                y = np.asarray(vals, float).ravel()
                if ts.size == 0:
                    out_y = np.full(new_ts.shape, np.nan)
                elif method == "hold":
                    k = np.searchsorted(ts, new_ts,
                                        side="right") - 1
                    out_y = y[np.clip(k, 0, len(y) - 1)]
                elif method == "nearest":
                    k = np.searchsorted(ts, new_ts)
                    k = np.clip(k, 0, len(y) - 1)
                    prev = np.clip(k - 1, 0, len(y) - 1)
                    pick = np.where(
                        np.abs(new_ts - ts[prev])
                        <= np.abs(ts[k] - new_ts), prev, k)
                    out_y = y[pick]
                elif method in ("spline", "pchip") \
                        and ts.size >= 3:
                    from scipy import interpolate
                    cls = interpolate.PchipInterpolator \
                        if method == "pchip" \
                        else interpolate.CubicSpline
                    out_y = cls(ts, y,
                                extrapolate=True)(new_ts)
                else:
                    out_y = np.interp(new_ts, ts, y)
                    # linear extrapolation beyond the ends
                    if ts.size >= 2:
                        lo = new_ts < ts[0]
                        hi = new_ts > ts[-1]
                        out_y[lo] = y[0] + (new_ts[lo] - ts[0]) \
                            * (y[1] - y[0]) / (ts[1] - ts[0])
                        out_y[hi] = y[-1] + \
                            (new_ts[hi] - ts[-1]) \
                            * (y[-1] - y[-2]) \
                            / (ts[-1] - ts[-2])
                quals = []
                old_q = np.asarray(d["Quality"], float).ravel()
                for t in new_ts:
                    hit = np.where(np.isclose(ts, t))[0]
                    if len(hit) and hit[0] < len(old_q):
                        quals.append(old_q[hit[0]])
                    elif ts.size and ts[0] <= t <= ts[-1]:
                        quals.append(Q_GOOD | Q_INTERPOLATED)
                    else:
                        quals.append(Q_UNCERTAIN
                                     | Q_INTERPOLATED)
                rows.append({
                    "ItemID": d["ItemID"],
                    "Value": col(out_y),
                    "TimeStamp": col(new_ts),
                    "Quality": col(quals)})
            out = StructArray(
                ["ItemID", "Value", "TimeStamp", "Quality"],
                [rows]) if rows else StructArray(
                ["ItemID", "Value", "TimeStamp", "Quality"],
                [[]])
            return inject_array(out, DATA_M)
        return ORIG["resample"](it, a)

    # ---------- delete / isvalid / copy / mfile ----------
    def delete733(it, a):
        if len(a) == 1:
            rec = rec_of(a[0])
            if rec is not None:
                rec["struct"] = a[0]
                rec["deleted"] = True
                if rec["kind"] in ("da", "hda", "ua"):
                    rec["state"] = "disconnected"
                    sync_client(rec)
                    log_event(rec, "Delete")
                elif rec["kind"] == "group":
                    da = S["objs"].get(rec["parent"])
                    if da is not None:
                        sync_client(da)
                elif rec["kind"] == "item":
                    grp = S["objs"].get(rec["group"])
                    if grp is not None:
                        sync_group(grp)
                elif rec["kind"] == "subscription":
                    rec["active"] = False
                    sync_sub(rec)
                return empty()
        return ORIG["delete"](it, a)

    def isvalid733(it, a):
        if len(a) == 1:
            rec = rec_of(a[0])
            if rec is not None:
                return lg(not rec["deleted"])
            if object_class(a[0]) is not None:
                return lg(True)
        return ORIG["isvalid"](it, a)

    def copyobj733(it, a):
        if len(a) == 1:
            rec = rec_of(a[0], ("da", "group", "item"))
            if rec is not None:
                if rec["kind"] == "da":
                    new = opcda733(it, [rec["host"],
                                        rec["server"]])
                    nda = rec_of(new, ("da",))
                    for gid in rec["groups"]:
                        g = S["objs"].get(gid)
                        if g is None or g["deleted"]:
                            continue
                        ng = addgroup733(it, [new, g["name"]])
                        ngrp = group_of_arg("copyobj", ng)
                        for iid in g["items"]:
                            item = S["objs"].get(iid)
                            if item is not None \
                                    and not item["deleted"]:
                                additem733(
                                    it, [ng, item["item_id"]])
                    return new
                if rec["kind"] == "group":
                    return clonegroup733(
                        it, [a[0], rec["name"] + "_copy"])
                grp = S["objs"].get(rec["group"])
                if grp is not None:
                    return additem733(
                        it, [grp["struct"], rec["item_id"]])
        return ORIG["copyobj"](it, a)

    def obj_code(rec):
        if rec["kind"] == "da":
            lines = [f"da = opcda('{rec['host']}',"
                     f"'{rec['server']}');"]
            for gid in rec["groups"]:
                g = S["objs"].get(gid)
                if g is None or g["deleted"]:
                    continue
                lines.append(
                    f"grp = addgroup(da,'{g['name']}');")
                for iid in g["items"]:
                    item = S["objs"].get(iid)
                    if item is not None \
                            and not item["deleted"]:
                        lines.append(
                            f"additem(grp,"
                            f"'{item['item_id']}');")
            return "\n".join(lines) + "\n"
        if rec["kind"] == "ua":
            return (f"ua = opcua('{rec['host']}',"
                    f"{rec['port']});\n")
        if rec["kind"] == "hda":
            return (f"hda = opchda('{rec['host']}',"
                    f"'{rec['server']}');\n")
        if rec["kind"] == "group":
            lines = [f"grp = addgroup(da,'{rec['name']}');"]
            for iid in rec["items"]:
                item = S["objs"].get(iid)
                if item is not None and not item["deleted"]:
                    lines.append(
                        f"additem(grp,'{item['item_id']}');")
            return "\n".join(lines) + "\n"
        if rec["kind"] == "item":
            return f"itm = additem(grp,'{rec['item_id']}');\n"
        return ""

    def obj2mfile733(it, a):
        if a:
            rec = rec_of(a[0])
            if rec is not None:
                code = obj_code(rec)
                if len(a) >= 2:
                    fname = text_of(a[1])
                    if fname is None:
                        err("obj2mfile", "نام فایل متن باشد")
                    with open(fname, "w",
                              encoding="utf-8") as fh:
                        fh.write(code)
                    return empty()
                return code
        return ORIG["obj2mfile"](it, a)

    # ---------- properties / get / set / propinfo ----------
    PROPS = {
        "opcda": ["Type", "Host", "ServerID", "Status",
                  "Timeout", "Group", "EventLog", "UserData"],
        "dagroup": ["Type", "Name", "Parent", "Active",
                    "Subscription", "UpdateRate",
                    "DeadbandPercent", "DataChangeFcn",
                    "RecordsToAcquire", "RecordsAcquired",
                    "LoggingMode", "Logging", "Item"],
        "daitem": ["Type", "ItemID", "Parent", "DataType",
                   "Active", "Value", "Quality",
                   "TimeStamp"],
        "opchda": ["Type", "Host", "ServerID", "Status",
                   "Timeout", "Aggregates",
                   "ItemAttributes", "UserData"],
        "opc.ua.Client": ["Hostname", "Port", "Status",
                          "ServerState", "Timeout",
                          "Namespace", "AggregateFunctions",
                          "SecurityModel", "UserData"],
        "opc.ua.Node": ["Name", "NamespaceIndex",
                        "Identifier", "NodeType", "Children",
                        "Historizing", "Description"],
        "opc.ua.Subscription": ["ID", "Server", "Nodes",
                                "Active", "PublishInterval",
                                "DataChangedFcn"],
        "opc.ua.QualityID": ["Value", "Name"],
        "opc.hda.Data": ["ItemID", "Value", "TimeStamp",
                         "Quality"],
        "opc.hda.AggregateTypes": ["ID", "Kind"],
        "opc.hda.ItemAttributes": ["ID", "Kind"],
        "opc.ua.ServerInfo": ["Name", "Hostname", "Port",
                              "Description"],
    }
    METHODS = {
        "opcda": list(DA_M), "dagroup": list(GROUP_M),
        "daitem": list(ITEM_M), "opchda": list(HDA_M),
        "opc.ua.Client": list(UA_M),
        "opc.ua.Node": list(NODE_M),
        "opc.ua.Subscription": list(SUB_M),
        "opc.ua.QualityID": list(QUAL_M),
        "opc.hda.Data": list(DATA_M),
        "opc.hda.AggregateTypes": list(PROP_M),
        "opc.hda.ItemAttributes": list(PROP_M),
        "opc.ua.ServerInfo": [],
    }
    WRITABLE = {
        "opcda": {"Timeout", "UserData"},
        "dagroup": {"Name", "Active", "Subscription",
                    "UpdateRate", "DeadbandPercent",
                    "DataChangeFcn", "RecordsToAcquire",
                    "LoggingMode"},
        "daitem": {"Active"},
        "opchda": {"Timeout", "UserData"},
        "opc.ua.Client": {"Timeout", "UserData"},
        "opc.ua.Subscription": {"PublishInterval",
                                "DataChangedFcn"},
    }

    def class733(it, a):
        if a:
            oc = object_class(a[0])
            if oc:
                return oc
        return ORIG["class"](it, a)

    def isa733(it, a):
        if len(a) == 2:
            oc = object_class(a[0])
            name = text_of(a[1])
            if oc and name is not None:
                return lg(name.strip() == oc)
        return ORIG["isa"](it, a)

    def isobject733(it, a):
        if a and object_class(a[0]):
            return lg(True)
        return ORIG["isobject"](it, a)

    def properties733(it, a):
        if len(a) == 1:
            oc = object_class(a[0])
            if oc is None:
                t = text_of(a[0])
                if t is not None and t.strip() in PROPS:
                    oc = t.strip()
            if oc:
                return cell_col(PROPS[oc])
        return ORIG["properties"](it, a)

    def methods733(it, a):
        if len(a) == 1:
            oc = object_class(a[0])
            if oc is None:
                t = text_of(a[0])
                if t is not None and t.strip() in METHODS:
                    oc = t.strip()
            if oc:
                return cell_col(METHODS[oc])
        return ORIG["methods"](it, a)

    def prop_values(rec):
        obj = rec["struct"]
        d = obj.data[0][0] if obj is not None else {}
        oc = object_class(obj) if obj is not None else None
        return {k: d.get(k, empty()) for k in PROPS.get(oc, [])}

    def get733(it, a):
        if a:
            rec = rec_of(a[0])
            if rec is not None:
                rec["struct"] = a[0]
                vals = prop_values(rec)
                if len(a) == 1:
                    fields = list(vals)
                    return StructArray(fields, [[vals]])
                t = text_of(a[1])
                if t is None or t not in vals:
                    err("get", f"ویژگی '{t}' نیست")
                return vals[t]
        return ORIG["get"](it, a)

    def apply_prop(name, rec, prop, val):
        """prop is lower-case; validates and syncs."""
        oc = {"da": "opcda", "group": "dagroup",
              "item": "daitem", "hda": "opchda",
              "ua": "opc.ua.Client",
              "subscription": "opc.ua.Subscription",
              }.get(rec["kind"])
        canon = {p.lower(): p
                 for p in PROPS.get(oc, [])}.get(prop)
        if canon is None or canon not in WRITABLE.get(oc, set()):
            err(name, f"ویژگی '{prop}' نوشتنی نیست")
        if canon == "Timeout":
            rec["timeout"] = scalar(name, val, "Timeout",
                                    lo=0)
            if rec["timeout"] <= 0:
                err(name, "Timeout مثبت باشد")
            rec["userdata"] = rec.get("userdata", empty())
            set_fields(rec["struct"],
                       {"Timeout": sc(rec["timeout"]),
                        "UserData": rec["userdata"]})
            sync_client(rec)
        elif canon == "UserData":
            rec["userdata"] = val
            set_fields(rec["struct"], {"UserData": val})
        elif canon == "Name":
            t = text_of(val)
            if t is None or not t:
                err(name, "Name متن باشد")
            rec["name"] = t
            for iid in rec["items"]:
                item = S["objs"].get(iid)
                if item is not None and item["struct"]:
                    set_fields(item["struct"], {"Parent": t})
            sync_group(rec)
        elif canon == "Active":
            t = text_of(val)
            if t is not None:
                if t.strip().lower() not in ("on", "off"):
                    err(name, "Active یکی از 'on' و 'off' است")
                rec["active"] = t.strip().lower() == "on"
            else:
                rec["active"] = bool(
                    scalar(name, val, "Active"))
            if rec["kind"] == "group":
                sync_group(rec)
            else:
                sync_item(rec)
        elif canon == "Subscription":
            t = text_of(val)
            if t is None or t.strip().lower() not in (
                    "on", "off"):
                err(name, "Subscription یکی از 'on' و "
                          "'off' است")
            rec["subscription"] = t.strip().lower()
            sync_group(rec)
        elif canon == "UpdateRate":
            rec["rate"] = scalar(name, val, "UpdateRate",
                                 lo=0)
            if rec["rate"] <= 0:
                err(name, "UpdateRate مثبت باشد")
            sync_group(rec)
        elif canon == "DeadbandPercent":
            rec["deadband"] = scalar(
                name, val, "DeadbandPercent", lo=0)
            if rec["deadband"] > 100:
                err(name, "DeadbandPercent تا ۱۰۰ است")
            sync_group(rec)
        elif canon == "DataChangeFcn":
            if not (is_handle(val) or text_of(val)
                    or cell_items(val) is not None
                    or (isinstance(val, np.ndarray)
                        and val.size == 0)):
                err(name, "DataChangeFcn handle باشد")
            rec["datachangefcn"] = val \
                if is_handle(val) else None
            sync_group(rec)
        elif canon == "RecordsToAcquire":
            arr = num(name, val, "RecordsToAcquire")
            x = float(arr.ravel()[0]) if arr.size == 1 \
                else float("nan")
            if not (x >= 1):
                err(name, "RecordsToAcquire دست‌کم ۱ باشد")
            rec["records_to"] = x
            sync_group(rec)
        elif canon == "LoggingMode":
            t = text_of(val)
            if t is None or t.strip().lower() not in (
                    "memory", "disk", "disk&memory"):
                err(name, "LoggingMode نامعتبر است")
            if t.strip().lower() != "memory":
                err(name, "لاگ دیسکی در تراز نیست؛ "
                          "'memory' بگیر")
            rec["logging_mode"] = "memory"
            sync_group(rec)
        elif canon == "PublishInterval":
            rec["publish_interval"] = scalar(
                name, val, "PublishInterval", lo=0)
            sync_sub(rec)
        elif canon == "DataChangedFcn":
            rec["cb"] = val if is_handle(val) else None
            sync_sub(rec)
        return rec["struct"]

    def set733(it, a):
        if a:
            rec = rec_of(a[0])
            if rec is not None:
                rec["struct"] = a[0]
                if len(a) == 1:
                    oc = object_class(a[0])
                    return cell_col(
                        sorted(WRITABLE.get(oc, set())))
                if len(a) % 2 == 0:
                    err("set", "جفت نام-مقدار لازم است")
                for i in range(1, len(a), 2):
                    t = text_of(a[i])
                    if t is None:
                        err("set", "نام ویژگی متن باشد")
                    apply_prop("set", rec, t.strip().lower(),
                               a[i + 1])
                return a[0]
        return ORIG["set"](it, a)

    def propinfo733(it, a):
        if len(a) >= 1:
            oc = object_class(a[0])
            if oc:
                rows = []
                for p in PROPS[oc]:
                    rows.append({
                        "Name": p,
                        "Type": "double" if p in (
                            "Timeout", "UpdateRate",
                            "DeadbandPercent",
                            "RecordsToAcquire",
                            "RecordsAcquired", "Port",
                            "PublishInterval",
                            "NamespaceIndex") else "char",
                        "ReadOnly": lg(
                            p not in WRITABLE.get(oc, set())),
                        "Description": p})
                if len(a) >= 2:
                    t = text_of(a[1])
                    rows = [r for r in rows
                            if r["Name"] == t]
                    if not rows:
                        err("propinfo", f"ویژگی '{t}' نیست")
                return StructArray(
                    ["Name", "Type", "ReadOnly",
                     "Description"], [rows])
        return ORIG["propinfo"](it, a)

    # ---------- assignment hook ----------
    def assign_hook(value, prop, val):
        oc = object_class(value)
        if oc is None:
            if PREV_ASSIGN is not None:
                return PREV_ASSIGN(value, prop, val)
            return None
        rec = rec_of(value)
        if rec is None:
            err(oc, f"ویژگی '{prop}' فقط‌خواندنی است")
        rec["struct"] = value
        return apply_prop(oc, rec, prop.lower(), val)

    _mr._HANDLE_STRUCT_ASSIGN_HOOK = assign_hook

    # ---------- registration ----------
    NEW = {
        "removenode": removenode733,
        "cleareventlog": cleareventlog733,
        "flatnamespace": flatnamespace733,
    }
    HELP_NEW = {
        "removenode": (
            "removenode(subscrObj,nodeList)\n"
            "گره‌ها را از اشتراک OPC UA برمی‌دارد.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " n=findNodeByName(ua.Namespace,"
            "'DoubleDataItem','-once');"
            " sub=subscribe(ua,n,@(s,e) disp(1));"
            " removenode(sub,n); s=numel(sub.Nodes);"),
        "cleareventlog": (
            "cleareventlog(daObj)\n"
            "EventLog کلاینت OPC DA را پاک می‌کند.\n"
            "مثال: da=opcda('localhost','Dummy.Server');"
            " connect(da); cleareventlog(da);"
            " s=numel(da.EventLog);"),
        "flatnamespace": (
            "flat = flatnamespace(namespace)\n"
            "فضای نام سلسله‌مراتبی OPC را تخت می‌کند.\n"
            "مثال: da=opcda('localhost',"
            "'Matrikon.OPC.Simulation.1'); connect(da);"
            " s=numel(flatnamespace(getnamespace(da)));"),
    }
    OVERRIDES = {
        "opcda": opcda733, "addgroup": addgroup733,
        "additem": additem733, "clonegroup": clonegroup733,
        "serveritems": server_op("serveritems", ("da",)),
        "serveritemprops": server_op("serveritemprops",
                                     ("da",)),
        "getnamespace": server_op("getnamespace", ("da",)),
        "browsenamespace": server_op("browsenamespace"),
        "opcfind": opcfind733, "opcreset": opcreset733,
        "opcregister": opcregister733,
        "opchda": opchda733,
        "readRaw": history_op("readRaw"),
        "readModified": history_op("readModified"),
        "readAtTime": history_op("readAtTime"),
        "readProcessed": history_op("readProcessed"),
        "readItemAttributes": server_op(
            "readItemAttributes", ("hda",)),
        "getNameSpace": server_op("getNameSpace", ("hda",)),
        "browseNameSpace": server_op("browseNameSpace"),
        "opcua": opcua733, "opcuanode": opcuanode733,
        "getNamespace": server_op("getNamespace", ("ua",)),
        "browseNamespace": server_op("browseNamespace"),
        "getServerStatus": get_server_status733,
        "isConnected": is_connected733,
        "readValue": read_value733,
        "writeValue": write_value733,
        "readHistory": history_op("readHistory"),
        "findNodeByName": node_op("findNodeByName"),
        "findNodeById": node_op("findNodeById"),
        "getAllChildren": node_op("getAllChildren"),
        "subscribe": subscribe733,
        "setSecurityModel": set_security733,
        "isGood": is_good733, "isRaw": is_raw733,
        "isInterpolated": is_interp733,
        "connect": connect733, "disconnect": disconnect733,
        "read": read733, "write": write733,
        "delete": delete733, "class": class733,
        "isa": isa733, "isobject": isobject733,
        "properties": properties733,
        "methods": methods733, "refresh": refresh733,
        "start": start733, "stop": stop733,
        "invoke": invoke733, "resample": resample733,
        "double": double733, "addnode": addnode733,
        "copyobj": copyobj733, "obj2mfile": obj2mfile733,
        "isvalid": isvalid733, "propinfo": propinfo733,
        "get": get733, "set": set733,
    }
    HELP_FIX = {
        "opcda": (
            "da = opcda(host,serverID)\n"
            "کلاینت OPC DA؛ Status آغازین 'disconnected' "
            "است و با connect وصل می‌شود.\n"
            "مثال: da=opcda('localhost',"
            "'Matrikon.OPC.Simulation.1'); connect(da);"
            " s=strcmp(da.Status,'connected');"),
        "opcua": (
            "ua = opcua(host,port)\n"
            "کلاینت OPC UA؛ Status آغازین 'Disconnected' "
            "است و با connect وصل می‌شود.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " s=strcmp(ua.Status,'Connected');"),
        "isConnected": (
            "tf = isConnected(uaClient)\n"
            "درستی اگر کلاینت OPC به سرور وصل است.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " s=isConnected(ua);"),
        "getServerStatus": (
            "st = getServerStatus(uaClient)\n"
            "وضعیت سرور UA: State و CurrentTime.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " st=getServerStatus(ua);"
            " s=strcmp(st.State,'Running');"),
        "setSecurityModel": (
            "setSecurityModel(uaClient,mode)\n"
            "پیکربندی امنیت کلاینت UA؛ در تراز فقط ثبت "
            "می‌شود و خروجی ندارد.\n"
            "مثال: ua=opcua('localhost',53530);"
            " setSecurityModel(ua,'None');"
            " s=strcmp(ua.SecurityModel,'None');"),
        "readValue": (
            "[value,timestamp,quality] = "
            "readValue(uaClient,nodeList)\n"
            "مقدار و timestamp و کیفیت QualityID گره‌های "
            "UA.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " n=findNodeByName(ua.Namespace,"
            "'DoubleDataItem','-once');"
            " [v,t,q]=readValue(ua,n); s=isGood(q);"),
        "writeValue": (
            "writeValue(uaClient,nodeList,values)\n"
            "نوشتن مقدار در گره‌های نوشتنی UA؛ خروجی "
            "ندارد.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " n=findNodeByName(ua.Namespace,"
            "'DoubleDataItem','-once');"
            " writeValue(ua,n,3.14159); s=readValue(ua,n);"),
        "subscribe": (
            "sub = subscribe(uaClient,nodeList,"
            "dataChangeFcn)\n"
            "اشتراک پایش تغییر داده؛ callback هنگام "
            "نوشتن روی گره صدا زده می‌شود.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " n=findNodeByName(ua.Namespace,'Sinusoid',"
            "'-once'); sub=subscribe(ua,n,@(s,e) disp(1));"
            " s=sub.Active;"),
        "connect": (
            "connect(obj)\n"
            "کلاینت OPC را به سرور وصل می‌کند؛ روی ورودی "
            "دیگر رفتار پیشین.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " s=isConnected(ua);"),
        "disconnect": (
            "disconnect(obj)\n"
            "کلاینت OPC را از سرور قطع می‌کند؛ روی ورودی "
            "دیگر رفتار پیشین.\n"
            "مثال: ua=opcua('localhost',53530); connect(ua);"
            " disconnect(ua); s=isConnected(ua)==0;"),
        "read": (
            "r = read(itm)\n"
            "خواندن همزمان آیتم یا گروه OPC DA؛ روی "
            "ورودی دیگر رفتار پیشین.\n"
            "مثال: da=opcda('localhost',"
            "'Matrikon.OPC.Simulation.1'); connect(da);"
            " g=addgroup(da); i=additem(g,'Random.Real8');"
            " r=read(i); s=strcmp(r.ItemID,'Random.Real8');"),
        "write": (
            "write(itm,value)\n"
            "نوشتن همزمان در آیتم یا گروه OPC DA؛ خروجی "
            "ندارد و روی ورودی دیگر رفتار پیشین است.\n"
            "مثال: da=opcda('localhost',"
            "'Matrikon.OPC.Simulation.1'); connect(da);"
            " g=addgroup(da);"
            " i=additem(g,'Bucket Brigade.Real8');"
            " write(i,10.34); r=read(i); s=r.Value;"),
    }

    def opchelp733(it, a):
        need("opchelp", a, 1, 1)
        t = text_of(a[0])
        if t is not None and t in HELP_NEW:
            return HELP_NEW[t]
        if t is not None and t in HELP_FIX:
            return HELP_FIX[t]
        return ORIG["opchelp"](it, list(a))

    OVERRIDES["opchelp"] = opchelp733

    out = {}
    for nm, fn in OVERRIDES.items():
        arity = ORIG_ARITY[nm]
        if nm in ("writeValue", "setSecurityModel",
                  "opcregister"):
            arity = (-1, 0)
        if nm == "opcreset":
            arity = (0, 0)
        out[nm] = (fn, HELP_FIX.get(nm, ORIG_HELP[nm]),
                   arity, cat)
    ARITY_NEW = {"removenode": (-1, 0),
                 "cleareventlog": (-1, 0),
                 "flatnamespace": (-1, 1)}
    for nm, fn in NEW.items():
        out[nm] = (fn, HELP_NEW[nm], ARITY_NEW[nm], cat)
    return out
