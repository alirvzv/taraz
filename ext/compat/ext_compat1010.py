# -*- coding: utf-8 -*-
"""گام ۱۰۱۰ — set/get روی دستگیره‌های گرافیکی و findall/findobj
(لاین ۱ سازگاری، ۲۰۲۶-۱۲-۲۹).

شاهد: بازسنجی ۴۸ اسکریپت واقعی
(notes/COMPETITOR-COMPAT-REMEASURE-2026-12-29c-fa.md) اسکریپت FIR
را پس از figure('Name',...) گام ۱۰۰۶ در لایهٔ بعد نگه داشت:
set(findall(gcf,'Type','line'),'LineWidth',2) با «set: سامانهٔ
خطی می‌خواهد» می‌مرد. بازتولید کمینه پیش از این گام (۲۰۲۶-۱۲-۲۹):
findall(gcf,'Type','line') تهی برمی‌گشت (numel=0 با خط موجود)،
findall(0,'type','figure') نیز با شکل موجود تهی بود،
findobj(gcf,'Type','line') خطای جفت ویژگی می‌داد و
set/get روی figure و gca و uifigure همه به خطای سامانهٔ خطی
ext_fuzz246 می‌رسیدند؛ plot دستگیره برنمی‌گرداند (NaN) و
plot(x,y,'LineWidth',2) سبک نامعتبر بود. set/get سامانهٔ خطی
(tf/ss) و GUI گام ۷۶۹ کار می‌کردند و باید بمانند.

قرارداد مستند MATLAB/Octave که این‌جا پیاده شده است:
- دستگیره‌ها: figure همان شمارهٔ شکل خانه است (gcf/figure)؛
  ریشه 0 است؛ axes و line و text کد عددی ثبت‌شده‌اند
  (1010000000+seq، رجیستری روی خود مفسر) تا آرایهٔ دستگیره،
  نمایه‌سازی و numel چون MATLAB کار کند؛ شیء gca گام ۴۰۵
  (UIObject گونهٔ axes) و کنترل‌های UI هسته نیز پذیرفته‌اند.
  دستگیرهٔ حذف‌شده (شکل بسته، سری جایگزین‌شده با رسم تازه)
  خطای روشن است، نه اشارهٔ خاموش به شیء دیگر: هویت line با
  خود تاپل سری و هویت axes/text با خود دیکشنری شکل سنجیده
  می‌شود.
- set(h,'Prop',val,...)، set(h,{'P1','P2'},{v1,v2})،
  set(h,struct)، set(h) نام ویژگی‌های نوشتنی؛ get(h,'Prop')،
  get(h,{'P1','P2'}) سلول، get(h) ساختار همهٔ ویژگی‌ها؛
  چند دستگیره در get سلول ستونی می‌دهد. نام ویژگی
  بی‌حساسیت به بزرگی حرف و با پیشوند یکتا پذیرفته است؛ نام
  ناشناخته یا مبهم و مقدار نامعتبر خطای EvalError است.
  ویژگی‌ها حالت واقعی‌اند: Name شکل در همان ذخیرهٔ گام ۱۰۰۶
  (fig['props'])، XLim/YLim و Box و NextPlot/hold و XGrid و
  Title/XLabel/YLabel روی دیکشنری axes هسته، XData/YData و
  LineStyle روی خود سری (رندر اثر می‌گیرد)، LineWidth و
  Color و Marker و DisplayName و Tag و UserData و جز آن در
  رکورد دستگیره نگه داشته و بازخوانده می‌شوند.
- findall/findobj: والد اختیاری (0 یا figure یا axes یا
  line؛ بی والد جست‌وجو از ریشه)، جفت‌های ویژگی-مقدار،
  '-property'، '-depth'، '-flat'، '-regexp' و پیوندهای
  '-and'/'-or'/'-not'/'-xor'. findall همه را می‌آورد؛
  findobj دستگیرهٔ HandleVisibility='off' و زیرشاخه‌اش را
  نمی‌آورد مگر ShowHiddenHandles ریشه 'on' باشد. نتیجه
  ستون کدهای دستگیره است، تهی یعنی ستون 0x1. معیار GUI
  (والد ساختار گام ۷۶۹ یا Type کنترلی) به پیاده‌سازی پیشین
  واگذار می‌شود تا findobj('Tag',...) رابط کاربری نشکند.
- plot دستگیرهٔ line برمی‌گرداند (ستون، به شمار سری‌های
  تازه)، plot(ax,x,y) و جفت‌های نام‌مقدار انتهایی
  plot(x,y,'LineWidth',2,'Color','r') و 'Parent' را
  می‌پذیرد؛ subplot دستگیرهٔ axes برمی‌گرداند، نه شمارهٔ
  خانه. set/get روی ورودی غیرگرافیکی دقیقاً به زنجیرهٔ
  پیشین واگذار می‌شود (سامانهٔ خطی و GUI دست‌نخورده).

چرا رهگیر BUILTINS لازم شد: بارگذار ext در mr.py بر اساس نام
فایل مرتب می‌کند، پس ext_compat1010 پیش از ext_compat725
(findall) و ext_compat769 (findobj) بار می‌شود و آن دو بدون
واگذاری روی نام می‌نشینند؛ ثبت عادی findall/findobj در این
فایل مرده بود (با بازتولید بالا سنجیده شد). این ماژول هنگام
ثبت، BUILTINS و BUILTIN_HELP را با زیرکلاس dict رهگیر عوض
می‌کند که فقط برای همین دو نام، هر انتساب بعدی را به پوشش
گرافیکی این‌جا می‌سپارد و تابع پیشین را نمایندهٔ واگذاری
نگه می‌دارد؛ بقیهٔ نام‌ها دست‌نخورده‌اند. در حالت lazy نیز
همین پوشش روی placeholder می‌نشیند و نخستین فراخوانی
واگذارشده ماژول پیشین را بار می‌کند. اگر روزی مرتب‌سازی
بارگذار عددی شود، این رهگیر بی‌اثر می‌شود و می‌توان
برداشت؛ تا آن روز حذفش findall/findobj را دوباره می‌کشد.
mr.py دست نخورد؛ وابستگی تازه‌ای نیست.

محدودیت‌های صادقانه: رندر متنی LineWidth و Color و Marker و
Visible خط را نشان نمی‌دهد (حالت نگه داشته و بازخوانده
می‌شود؛ LineStyle و XData/YData در رندر اثر دارند)؛
set(gca,'XScale','log') مقیاس را ثبت می‌کند ولی داده را
چون semilogx بدل نمی‌کند؛ gca هنوز شیء گام ۴۰۵ است و به
محور جاری هنگام نخستین دیده‌شدن بسته می‌شود؛ delete و
ishandle و properties روی کدهای تازه به زنجیرهٔ پیشین
می‌روند و معنای کامل گرافیکی ندارند؛ Legend و XTick
خودکار ساخته نمی‌شود (XTick ست‌شده نگه داشته می‌شود،
ست‌نشده [] است).
"""

import math
import re

_BASE = 1010000000
# MATLAB default colour order (the same seven colours the core
# SVG renderer uses, _SVG_COLORS in mr.py).
_COLOR_ORDER = [[int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
                for h in ("#0072bd", "#d95319", "#edb120",
                          "#7e2f8e", "#77ac30", "#4dbeee",
                          "#a2142f")]
_COLOR_NAMES = {
    "red": [1.0, 0.0, 0.0], "r": [1.0, 0.0, 0.0],
    "green": [0.0, 1.0, 0.0], "g": [0.0, 1.0, 0.0],
    "blue": [0.0, 0.0, 1.0], "b": [0.0, 0.0, 1.0],
    "cyan": [0.0, 1.0, 1.0], "c": [0.0, 1.0, 1.0],
    "magenta": [1.0, 0.0, 1.0], "m": [1.0, 0.0, 1.0],
    "yellow": [1.0, 1.0, 0.0], "y": [1.0, 1.0, 0.0],
    "black": [0.0, 0.0, 0.0], "k": [0.0, 0.0, 0.0],
    "white": [1.0, 1.0, 1.0], "w": [1.0, 1.0, 1.0],
}
_MARKERS = ("o", "+", "*", ".", "x", "square", "diamond", "^",
            "v", ">", "<", "pentagram", "hexagram", "|", "_",
            "none", "s", "d", "p", "h")
_LINE_STYLES = ("-", "--", ":", "-.", "none")


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    empty_array = H["empty_array"]
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for _title, _names in _mr._HELP_CATEGORIES:
        for _nm in _names:
            CATEGORY[_nm] = _title
    CAT = "نمودار متنی"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ------------------------------------------------------ state
    def state(it):
        st = getattr(it, "_gfx1010", None)
        if st is None:
            st = {"next": 1, "recs": {}, "cache": {},
                  "ui_axes": {}, "root": {}}
            it._gfx1010 = st
        return st

    def new_rec(it, rec):
        st = state(it)
        seq = st["next"]
        st["next"] += 1
        rec["seq"] = seq
        rec.setdefault("props", {})
        st["recs"][seq] = rec
        return seq

    def figures(it):
        return getattr(it, "figures", {}) or {}

    def fig_of(it, number):
        return figures(it).get(number)

    def axes_dict(it, number, panel):
        fig = fig_of(it, number)
        if fig is None or not 0 <= panel < len(fig["axes"]):
            return None
        return fig["axes"][panel]

    # ------------------------------------------- handle factories
    def axes_code(it, number, panel):
        fig = fig_of(it, number)
        if fig is None:
            err("axes", f"شکلی با شمارهٔ {number} نیست")
        st = state(it)
        key = ("axes", id(fig), panel)
        seq = st["cache"].get(key)
        if seq is None or seq not in st["recs"]:
            seq = new_rec(it, {"kind": "axes", "fig": number,
                               "panel": panel, "fig_ref": fig})
            st["cache"][key] = seq
        return float(_BASE + seq)

    def line_code(it, number, panel, index):
        ax = axes_dict(it, number, panel)
        series = ax["series"][index]
        st = state(it)
        key = ("line", id(series))
        seq = st["cache"].get(key)
        if seq is None or seq not in st["recs"]:
            seq = new_rec(it, {"kind": "line", "fig": number,
                               "panel": panel, "index": index,
                               "tuple_ref": series})
            st["cache"][key] = seq
        else:
            rec = st["recs"][seq]
            rec["fig"], rec["panel"], rec["index"] = \
                number, panel, index
        return float(_BASE + seq)

    def text_code(it, number, panel, field):
        fig = fig_of(it, number)
        st = state(it)
        key = ("text", id(fig), panel, field)
        seq = st["cache"].get(key)
        if seq is None or seq not in st["recs"]:
            seq = new_rec(it, {"kind": "text", "fig": number,
                               "panel": panel, "field": field,
                               "fig_ref": fig})
            st["cache"][key] = seq
        return float(_BASE + seq)

    # ------------------------------------------ handle resolution
    def resolve_rec(it, rec):
        """Live handle dict for a registry record, else None
        when the object is gone (deleted handle)."""
        kind = rec["kind"]
        if kind == "axes":
            fig = fig_of(it, rec["fig"])
            if fig is None or fig is not rec["fig_ref"] \
                    or rec["panel"] >= len(fig["axes"]):
                return None
            return {"kind": "axes", "fig": rec["fig"],
                    "panel": rec["panel"], "rec": rec,
                    "code": float(_BASE + rec["seq"])}
        if kind == "text":
            fig = fig_of(it, rec["fig"])
            if fig is None or fig is not rec["fig_ref"] \
                    or rec["panel"] >= len(fig["axes"]):
                return None
            return {"kind": "text", "fig": rec["fig"],
                    "panel": rec["panel"], "field": rec["field"],
                    "rec": rec, "code": float(_BASE + rec["seq"])}
        if kind == "line":
            ax = axes_dict(it, rec["fig"], rec["panel"])
            if ax is None:
                return None
            for i, series in enumerate(ax["series"]):
                if series is rec["tuple_ref"]:
                    rec["index"] = i
                    return {"kind": "line", "fig": rec["fig"],
                            "panel": rec["panel"], "index": i,
                            "rec": rec,
                            "code": float(_BASE + rec["seq"])}
            return None
        return None

    def resolve_code(it, x):
        """Handle dict for a numeric code, None when x is not a
        graphics handle at all; deleted registry handles raise
        only through resolve_handle (set/get), here they are
        reported as the string 'deleted'."""
        if x == 0:
            return {"kind": "root", "code": 0.0}
        if x == int(x) and int(x) in figures(it):
            return {"kind": "figure", "fig": int(x),
                    "code": float(x)}
        if x == int(x) and x > _BASE:
            rec = state(it)["recs"].get(int(x) - _BASE)
            if rec is not None:
                live = resolve_rec(it, rec)
                return live if live is not None else "deleted"
        return None

    def ui_axes_handle(it, obj):
        """Map the step-405 gca UIObject to the axes it stood
        for when first seen (current figure/panel then)."""
        st = state(it)
        key = id(obj)
        bound = st["ui_axes"].get(key)
        if bound is not None:
            number, panel, fig_ref = bound
            fig = fig_of(it, number)
            if fig is not None and fig is fig_ref \
                    and panel < len(fig["axes"]):
                return {"kind": "axes", "fig": number,
                        "panel": panel, "obj": obj,
                        "code": axes_code(it, number, panel)}
            del st["ui_axes"][key]
        fig = _mr._ensure_figure(it)
        number, panel = fig["number"], fig["current"]
        st["ui_axes"][key] = (number, panel, fig)
        return {"kind": "axes", "fig": number, "panel": panel,
                "obj": obj,
                "code": axes_code(it, number, panel)}

    def classify(it, value):
        """(handles, is_graphics) for a set/get first argument.
        is_graphics False means: delegate to the previous chain
        untouched. A deleted or mixed handle array is an error,
        never a silent delegation."""
        if isinstance(value, _mr.UIObject):
            if not value.valid:
                err("set/get", "شیء گرافیکی حذف شده است")
            if value.kind == "axes":
                return [ui_axes_handle(it, value)], True
            return [{"kind": "ui", "obj": value}], True
        if isinstance(value, CellArray):
            if value.size == 0:
                return [], False
            handles = []
            for cell in value.flat_column_major():
                sub, is_gfx = classify(it, cell)
                if not is_gfx or len(sub) != 1:
                    return [], False
                handles.extend(sub)
            return handles, True
        arr = None
        if type(value) is np.ndarray and value.dtype.kind in "iuf" \
                and not np.iscomplexobj(value):
            arr = np.asarray(value, dtype=float)
        if arr is None or arr.size == 0:
            return [], False
        handles = []
        saw_graphics = False
        for x in arr.ravel(order="F"):
            h = resolve_code(it, float(x))
            if h == "deleted":
                err("set/get",
                    "دستگیرهٔ گرافیکی حذف شده است؛ شیء دیگر نیست")
            if h is None:
                if saw_graphics:
                    err("set/get",
                        f"دستگیرهٔ نامعتبر در آرایه: {float(x):g}")
                return [], False
            saw_graphics = True
            handles.append(h)
        return handles, True

    # ------------------------------------------------- properties
    PROPS = {
        "root": ["Type", "Children", "CurrentFigure",
                 "HandleVisibility", "ShowHiddenHandles",
                 "Units", "Tag", "UserData"],
        "figure": ["Type", "Number", "Name", "NumberTitle",
                   "Visible", "Color", "Position",
                   "OuterPosition", "Tag", "UserData",
                   "MenuBar", "ToolBar", "Resize",
                   "WindowStyle", "Units", "HandleVisibility",
                   "CurrentAxes", "Children", "Parent",
                   "Selected", "SelectionHighlight", "HitTest",
                   "Interruptible", "BusyAction", "CreateFcn",
                   "DeleteFcn", "ButtonDownFcn",
                   "CloseRequestFcn", "KeyPressFcn",
                   "WindowButtonDownFcn", "PaperPosition",
                   "PaperSize", "PaperOrientation", "PaperType",
                   "InvertHardcopy", "Renderer",
                   "DockingControls", "IntegerHandle", "Pointer",
                   "WindowState", "AlphaMap", "CurrentPoint"],
        "axes": ["Type", "Parent", "Children", "Title",
                 "XLabel", "YLabel", "XLim", "YLim", "XLimMode",
                 "YLimMode", "XScale", "YScale", "XGrid",
                 "YGrid", "GridLineStyle", "Box", "NextPlot",
                 "Position", "OuterPosition", "Units", "Tag",
                 "UserData", "Visible", "HandleVisibility",
                 "Color", "XColor", "YColor", "ColorOrder",
                 "LineWidth", "FontSize", "TickDir", "XTick",
                 "YTick", "XTickLabel", "YTickLabel", "Selected",
                 "HitTest", "Interruptible", "BusyAction",
                 "CreateFcn", "DeleteFcn", "ButtonDownFcn"],
        "line": ["Type", "Parent", "Children", "XData", "YData",
                 "Color", "LineStyle", "LineWidth", "Marker",
                 "MarkerSize", "MarkerFaceColor",
                 "MarkerEdgeColor", "DisplayName", "Tag",
                 "UserData", "Visible", "HandleVisibility",
                 "Selected", "SelectionHighlight", "HitTest",
                 "Interruptible", "BusyAction", "Clipping",
                 "CreateFcn", "DeleteFcn", "ButtonDownFcn",
                 "AlignVertexCenters"],
        "text": ["Type", "Parent", "Children", "String",
                 "FontSize", "FontWeight", "FontName", "Color",
                 "Visible", "Tag", "UserData",
                 "HandleVisibility", "Position", "Units",
                 "HorizontalAlignment", "VerticalAlignment",
                 "Interpreter", "Selected", "HitTest",
                 "Interruptible", "BusyAction", "CreateFcn",
                 "DeleteFcn", "ButtonDownFcn"],
    }
    READONLY = {"Type", "Parent", "Children", "Number"}
    ONOFF_PROPS = {
        "Visible", "NumberTitle", "Resize", "HandleVisibility",
        "ShowHiddenHandles", "XGrid", "YGrid", "Box",
        "Selected", "SelectionHighlight", "HitTest",
        "Interruptible", "Clipping", "AlignVertexCenters",
        "InvertHardcopy", "DockingControls", "IntegerHandle"}
    TEXT_PROPS = {
        "Name", "Tag", "DisplayName", "MenuBar", "ToolBar",
        "WindowStyle", "Units", "Pointer", "WindowState",
        "PaperOrientation", "PaperType", "Renderer",
        "BusyAction", "XLimMode", "YLimMode", "XScale",
        "YScale", "GridLineStyle", "TickDir", "FontWeight",
        "FontName", "HorizontalAlignment",
        "VerticalAlignment", "Interpreter", "Marker",
        "LineStyle"}
    # Stored-property defaults where MATLAB documents one;
    # anything else unset reads back [] (stated, not invented).
    STORED_DEFAULTS = {
        "Selected": "off", "SelectionHighlight": "on",
        "HitTest": "on", "Interruptible": "on",
        "BusyAction": "queue", "Clipping": "on",
        "AlignVertexCenters": "off", "InvertHardcopy": "on",
        "DockingControls": "on", "IntegerHandle": "on",
        "Pointer": "arrow", "WindowState": "normal",
        "PaperOrientation": "portrait", "Renderer": "opengl",
        "CloseRequestFcn": "closereq", "GridLineStyle": "-",
        "TickDir": "in", "Interpreter": "tex",
        "HorizontalAlignment": "center",
        "VerticalAlignment": "middle",
    }

    def known_props(it, h):
        if h["kind"] == "ui":
            return ["Type", "Parent", "Children"] + \
                list(h["obj"].props)
        return PROPS[h["kind"]]

    def canon_prop(it, h, name, fname):
        if not isinstance(name, str) or not name.strip():
            err(fname, "نام ویژگی متن است")
        want = name.strip().lower()
        props = known_props(it, h)
        for p in props:
            if p.lower() == want:
                return p
        hits = [p for p in props
                if p.lower().startswith(want)]
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            err(fname, f"نام ویژگی '{name}' مبهم است: "
                       + "، ".join(hits))
        err(fname, f"ویژگی '{name}' روی {h['kind']} نیست؛ "
                   "ویژگی‌ها: " + "، ".join(props))

    # ------------------------------------------------ validators
    def v_onoff(fname, name, val, extra=()):
        t = text_of(val)
        if t is not None and t.strip().lower() in \
                ("on", "off") + extra:
            return t.strip().lower()
        if type(val) is np.ndarray and val.size == 1 \
                and val.dtype == bool:
            return "on" if bool(val.ravel()[0]) else "off"
        err(fname, f"{name} یکی از 'on' و 'off' است")

    def v_text(fname, name, val):
        t = text_of(val)
        if t is None:
            err(fname, f"{name} متن می‌خواهد")
        return t

    def v_enum(fname, name, val, allowed):
        t = v_text(fname, name, val).strip().lower()
        if t not in allowed:
            err(fname, f"{name} یکی از این‌هاست: "
                       + "، ".join(allowed))
        return t

    def v_rgb(fname, name, val, allow_none=False):
        t = text_of(val)
        if t is not None:
            key = t.strip().lower()
            if key in _COLOR_NAMES:
                return list(_COLOR_NAMES[key])
            if allow_none and key == "none":
                return "none"
            if allow_none and key == "auto":
                return "auto"
            err(fname, f"{name}: رنگ ناشناخته '{t}'")
        try:
            a = np.asarray(as_array(val), dtype=float).ravel()
        except Exception:
            err(fname, f"{name} بردار [r g b] یا نام رنگ است")
        if a.size != 3 or not np.all(np.isfinite(a)) \
                or np.any(a < 0) or np.any(a > 1):
            err(fname, f"{name} بردار [r g b] در [0,1] است")
        return [float(v) for v in a]

    def v_vec(fname, name, val, n):
        try:
            a = np.asarray(as_array(val), dtype=float).ravel()
        except Exception:
            err(fname, f"{name} بردار عددی {n}تایی است")
        if a.size != n or not np.all(np.isfinite(a)):
            err(fname, f"{name} بردار عددی {n}تایی است")
        return [float(v) for v in a]

    def v_positive(fname, name, val, allow_zero=False):
        try:
            a = np.asarray(as_array(val), dtype=float).ravel()
        except Exception:
            err(fname, f"{name} عدد مثبت است")
        if a.size != 1 or not np.isfinite(a[0]) \
                or a[0] < 0 or (a[0] == 0 and not allow_zero):
            err(fname, f"{name} عدد مثبت است")
        return float(a[0])

    def v_limits(fname, name, val):
        t = text_of(val)
        if t is not None and t.strip().lower() == "auto":
            return None
        lo, hi = v_vec(fname, name, val, 2)
        if not lo < hi:
            err(fname, f"{name} برابر [lo hi] با lo<hi است")
        return [lo, hi]

    def row(vals):
        return np.array([list(vals)], dtype=float)

    def col(vals):
        return np.array([[v] for v in vals], dtype=float) \
            if vals else np.zeros((0, 1))

    def as_row_value(val):
        if isinstance(val, list):
            return row(val)
        return val

    # ------------------------------------- figure props storage
    def fig_props(fig):
        return fig.setdefault("props", {})

    def fig_prop_get(fig, name, default=None):
        for k, v in fig.get("props", {}).items():
            if k.lower() == name.lower():
                return v
        return default

    def fig_prop_set(fig, name, value):
        props = fig_props(fig)
        for k in list(props):
            if k.lower() == name.lower():
                del props[k]
        props[name] = value

    def rec_props(it, h):
        """Stored-property dict for axes/line/text handles."""
        if "rec" in h:
            return h["rec"]["props"]
        # axes reached through the gca UIObject: anchor storage
        # on the axes dict itself so both spellings agree
        ax = axes_dict(it, h["fig"], h["panel"])
        return ax.setdefault("props1010", {})

    def axes_stored(it, h):
        ax = axes_dict(it, h["fig"], h["panel"])
        stored = ax.setdefault("props1010", {})
        if "rec" in h:
            # keep the registry record and the axes dict in sync
            merged = dict(h["rec"]["props"])
            merged.update(stored)
            stored.update(merged)
            h["rec"]["props"] = stored
        return stored

    def data_limits(ax):
        xs = [s[0] for s in ax["series"] if len(s[0])]
        ys = [s[1] for s in ax["series"] if len(s[1])]

        def extent(vals):
            finite = [v[np.isfinite(v)] for v in vals]
            finite = [v for v in finite if v.size]
            if not finite:
                return [0.0, 1.0]
            return [float(min(np.min(v) for v in finite)),
                    float(max(np.max(v) for v in finite))]
        return (ax.get("xlim") or extent(xs),
                ax.get("ylim") or extent(ys))

    # ---------------------------------------------------- get one
    def get_prop(it, h, name):
        kind = h["kind"]
        if kind == "root":
            st = state(it)["root"]
            if name == "Type":
                return "root"
            if name == "Children":
                return col([float(n)
                            for n in sorted(figures(it))])
            if name == "CurrentFigure":
                n = getattr(it, "figure_number", None)
                return row([float(n)]) if n in figures(it) \
                    else empty_array()
            if name == "HandleVisibility":
                return st.get(name, "on")
            if name == "ShowHiddenHandles":
                return st.get(name, "off")
            if name == "Units":
                return st.get(name, "pixels")
            if name == "Tag":
                return st.get(name, "")
            if name == "UserData":
                return st.get(name, empty_array())
        if kind == "figure":
            fig = fig_of(it, h["fig"])
            if name == "Type":
                return "figure"
            if name == "Number":
                return row([float(h["fig"])])
            if name == "Parent":
                return row([0.0])
            if name == "Children":
                return col([axes_code(it, h["fig"], p)
                            for p in range(len(fig["axes"]))])
            if name == "CurrentAxes":
                return row([axes_code(it, h["fig"],
                                      fig["current"])])
            if name == "Name":
                return fig_prop_get(fig, "Name",
                                    fig.get("name", ""))
            if name == "Tag":
                return fig_prop_get(fig, "Tag", "")
            if name == "UserData":
                return fig_prop_get(fig, "UserData",
                                    empty_array())
            if name in ("NumberTitle", "Visible", "Resize",
                        "HandleVisibility"):
                return fig_prop_get(fig, name, "on")
            if name == "Color":
                v = fig_prop_get(fig, "Color",
                                 [0.94, 0.94, 0.94])
                return row(v_rgb("get", "Color", v)) \
                    if not isinstance(v, str) or \
                    v.strip().lower() in _COLOR_NAMES else v
            if name == "Position":
                return row(v_vec("get", name, fig_prop_get(
                    fig, "Position", [100, 100, 640, 480]), 4))
            if name == "OuterPosition":
                v = fig_prop_get(fig, "OuterPosition")
                return row(v_vec("get", name, v, 4)) \
                    if v is not None else get_prop(
                        it, h, "Position")
            if name == "MenuBar":
                return fig_prop_get(fig, "MenuBar", "figure")
            if name == "ToolBar":
                return fig_prop_get(fig, "ToolBar", "auto")
            if name == "WindowStyle":
                return fig_prop_get(fig, "WindowStyle",
                                    "normal")
            if name == "Units":
                return fig_prop_get(fig, "Units", "pixels")
            v = fig_prop_get(fig, name)
            if v is not None:
                return as_row_value(v)
            return STORED_DEFAULTS.get(name, empty_array())
        if kind == "axes":
            ax = axes_dict(it, h["fig"], h["panel"])
            stored = axes_stored(it, h)
            if name == "Type":
                return "axes"
            if name == "Parent":
                return row([float(h["fig"])])
            if name == "Children":
                return col([line_code(it, h["fig"],
                                      h["panel"], i)
                            for i in range(len(ax["series"]))])
            if name in ("Title", "XLabel", "YLabel"):
                return row([text_code(it, h["fig"], h["panel"],
                                      name.lower())])
            if name in ("XLim", "YLim"):
                return row(data_limits(ax)[name == "YLim"])
            if name in ("XLimMode", "YLimMode"):
                key = "xlim" if name == "XLimMode" else "ylim"
                return "manual" if ax.get(key) else "auto"
            if name in ("XScale", "YScale"):
                return ax.get(name.lower(), "linear")
            if name in ("XGrid", "YGrid"):
                return "on" if ax.get("grid") else "off"
            if name == "Box":
                return "on" if ax.get("box", True) else "off"
            if name == "NextPlot":
                return stored.get(
                    "NextPlot",
                    "add" if ax.get("hold") else "replace")
            if name == "Position":
                return row(stored.get(
                    "Position", [0.13, 0.11, 0.775, 0.815]))
            if name == "OuterPosition":
                return row(stored.get("OuterPosition",
                                      [0.0, 0.0, 1.0, 1.0]))
            if name == "Units":
                return stored.get("Units", "normalized")
            if name == "Tag":
                return stored.get("Tag", "")
            if name == "UserData":
                return stored.get("UserData", empty_array())
            if name in ("Visible", "HandleVisibility"):
                if "obj" in h and name in h["obj"].props:
                    return h["obj"].props[name]
                return stored.get(name, "on")
            if name == "Color":
                v = stored.get("Color", [1.0, 1.0, 1.0])
                return v if isinstance(v, str) else row(v)
            if name in ("XColor", "YColor"):
                return row(stored.get(name, [0.0, 0.0, 0.0]))
            if name == "ColorOrder":
                if "obj" in h and \
                        "ColorOrder" in h["obj"].props:
                    return np.asarray(
                        h["obj"].props["ColorOrder"],
                        dtype=float)
                return np.array(stored.get("ColorOrder",
                                           _COLOR_ORDER),
                                dtype=float)
            if name == "LineWidth":
                return row([stored.get("LineWidth", 0.5)])
            if name == "FontSize":
                return row([stored.get("FontSize", 10.0)])
            if name in ("XTick", "YTick"):
                v = stored.get(name)
                return row(v) if v else empty_array()
            if name in ("XTickLabel", "YTickLabel"):
                return stored.get(name, empty_array())
            if name in stored:
                return as_row_value(stored[name])
            return STORED_DEFAULTS.get(name, empty_array())
        if kind == "line":
            ax = axes_dict(it, h["fig"], h["panel"])
            xs, ys, marker, line = ax["series"][h["index"]]
            stored = h["rec"]["props"]
            if name == "Type":
                return "line"
            if name == "Parent":
                return row([axes_code(it, h["fig"],
                                      h["panel"])])
            if name == "Children":
                return np.zeros((0, 1))
            if name == "XData":
                return row(np.asarray(xs, dtype=float).ravel())
            if name == "YData":
                return row(np.asarray(ys, dtype=float).ravel())
            if name == "Color":
                v = stored.get("Color")
                if v is None:
                    order = axes_stored(it, {
                        "kind": "axes", "fig": h["fig"],
                        "panel": h["panel"]}).get(
                            "ColorOrder", _COLOR_ORDER)
                    v = order[h["index"] % len(order)]
                return v if isinstance(v, str) else row(v)
            if name == "LineStyle":
                if "LineStyle" in stored:
                    return stored["LineStyle"]
                return {None: "none", "solid": "-",
                        "dashed": "--", "dotted": ":"}.get(
                            line, "-")
            if name == "LineWidth":
                return row([stored.get("LineWidth", 0.5)])
            if name == "Marker":
                return stored.get("Marker", "none")
            if name == "MarkerSize":
                return row([stored.get("MarkerSize", 6.0)])
            if name == "MarkerFaceColor":
                v = stored.get("MarkerFaceColor", "none")
                return v if isinstance(v, str) else row(v)
            if name == "MarkerEdgeColor":
                v = stored.get("MarkerEdgeColor", "auto")
                return v if isinstance(v, str) else row(v)
            if name == "DisplayName":
                if "DisplayName" in stored:
                    return stored["DisplayName"]
                legend = ax.get("legend") or []
                return legend[h["index"]] \
                    if h["index"] < len(legend) else ""
            if name == "Tag":
                return stored.get("Tag", "")
            if name == "UserData":
                return stored.get("UserData", empty_array())
            if name in ("Visible", "HandleVisibility"):
                return stored.get(name, "on")
            if name in stored:
                return as_row_value(stored[name])
            return STORED_DEFAULTS.get(name, empty_array())
        if kind == "text":
            ax = axes_dict(it, h["fig"], h["panel"])
            stored = h["rec"]["props"]
            if name == "Type":
                return "text"
            if name == "Parent":
                return row([axes_code(it, h["fig"],
                                      h["panel"])])
            if name == "Children":
                return np.zeros((0, 1))
            if name == "String":
                return ax.get(h["field"], "")
            if name == "FontSize":
                return row([stored.get("FontSize", 11.0)])
            if name == "FontWeight":
                return stored.get(
                    "FontWeight",
                    "bold" if h["field"] == "title"
                    else "normal")
            if name == "Color":
                v = stored.get("Color", [0.0, 0.0, 0.0])
                return v if isinstance(v, str) else row(v)
            if name == "Tag":
                return stored.get("Tag", "")
            if name == "UserData":
                return stored.get("UserData", empty_array())
            if name in ("Visible", "HandleVisibility"):
                return stored.get(name, "on")
            if name == "Units":
                return stored.get("Units", "data")
            if name in stored:
                return as_row_value(stored[name])
            return STORED_DEFAULTS.get(name, empty_array())
        if kind == "ui":
            obj = h["obj"]
            if name == "Type":
                return obj.kind
            if name == "Parent":
                return obj.parent if obj.parent is not None \
                    else empty_array()
            if name == "Children":
                return CellArray([[c] for c in obj.children]) \
                    if obj.children else CellArray([])
            val = obj.props.get(name, empty_array())
            if isinstance(val, list) and val and \
                    all(isinstance(v, (int, float))
                        for v in val):
                return row(val)
            if isinstance(val, bool):
                return H["logical_scalar"](val)
            if isinstance(val, float):
                return row([val])
            return val
        err("get", f"دستگیرهٔ ناشناخته: {kind}")

    # ---------------------------------------------------- set one
    def set_prop(it, h, name, val):
        kind = h["kind"]
        if name in READONLY:
            err("set", f"{name} فقط‌خواندنی است")
        if kind == "root":
            st = state(it)["root"]
            if name == "CurrentFigure":
                if type(val) is np.ndarray and val.size == 0:
                    it.figure_number = None
                    return
                n = v_positive("set", name, val)
                if n != int(n) or int(n) not in figures(it):
                    err("set", "CurrentFigure شمارهٔ شکل "
                               "موجود است")
                it.figure_number = int(n)
                return
            if name in ("HandleVisibility",
                        "ShowHiddenHandles"):
                st[name] = v_onoff("set", name, val)
                return
            if name == "Units":
                st[name] = v_text("set", name, val)
                return
            if name == "Tag":
                st[name] = v_text("set", name, val)
                return
            if name == "UserData":
                st[name] = val
                return
        if kind == "figure":
            fig = fig_of(it, h["fig"])
            if name == "CurrentAxes":
                handles, is_gfx = classify(it, val)
                if not is_gfx or len(handles) != 1 \
                        or handles[0]["kind"] != "axes" \
                        or handles[0]["fig"] != h["fig"]:
                    err("set", "CurrentAxes دستگیرهٔ محور "
                               "همین شکل است")
                fig["current"] = handles[0]["panel"]
                it.figure_number = h["fig"]
                return
            if name in ("Name", "Tag", "MenuBar", "ToolBar",
                        "WindowStyle", "Units", "Pointer",
                        "WindowState", "PaperOrientation",
                        "PaperType", "Renderer"):
                text = v_text("set", name, val)
                fig_prop_set(fig, name, text)
                if name == "Name":
                    fig["name"] = text
                return
            if name in ONOFF_PROPS:
                fig_prop_set(fig, name,
                             v_onoff("set", name, val))
                return
            if name == "Color":
                fig_prop_set(fig, name,
                             v_rgb("set", name, val))
                return
            if name in ("Position", "OuterPosition"):
                pos = v_vec("set", name, val, 4)
                if pos[2] <= 0 or pos[3] <= 0:
                    err("set", f"{name} با w و h مثبت است")
                fig_prop_set(fig, name, pos)
                return
            if name == "UserData":
                fig_prop_set(fig, name, val)
                return
            # remaining documented figure props: stored as-is
            # after a shape check where one is obvious
            if name in ("PaperPosition", "PaperSize",
                        "CurrentPoint"):
                try:
                    a = np.asarray(as_array(val),
                                   dtype=float).ravel()
                except Exception:
                    err("set", f"{name} بردار عددی است")
                fig_prop_set(fig, name,
                             [float(v) for v in a])
                return
            fig_prop_set(fig, name, val)
            return
        if kind == "axes":
            ax = axes_dict(it, h["fig"], h["panel"])
            stored = axes_stored(it, h)
            if name in ("Title", "XLabel", "YLabel"):
                field = name.lower()
                t = text_of(val)
                if t is not None:
                    ax[field] = t
                    return
                handles, is_gfx = classify(it, val)
                if is_gfx and len(handles) == 1 \
                        and handles[0]["kind"] == "text":
                    ax[field] = get_prop(it, handles[0],
                                         "String")
                    return
                err("set", f"{name} متن یا دستگیرهٔ text است")
            if name in ("XLim", "YLim"):
                key = name.lower()
                ax[key] = v_limits("set", name, val)
                return
            if name in ("XLimMode", "YLimMode"):
                mode = v_enum("set", name, val,
                              ("auto", "manual"))
                if mode == "auto":
                    ax["xlim" if name == "XLimMode"
                       else "ylim"] = None
                elif ax.get("xlim" if name == "XLimMode"
                            else "ylim") is None:
                    lims = data_limits(ax)
                    ax["xlim" if name == "XLimMode"
                       else "ylim"] = list(
                           lims[name == "YLimMode"])
                return
            if name in ("XScale", "YScale"):
                scale = v_enum("set", name, val,
                               ("linear", "log"))
                ax[name.lower()] = scale
                if "obj" in h:
                    h["obj"].props[name] = scale
                return
            if name in ("XGrid", "YGrid"):
                # the core axes has one grid flag for both
                ax["grid"] = v_onoff("set", name, val) == "on"
                return
            if name == "Box":
                ax["box"] = v_onoff("set", name, val) == "on"
                return
            if name == "NextPlot":
                mode = v_enum("set", name, val,
                              ("add", "replace",
                               "replacechildren"))
                stored["NextPlot"] = mode
                ax["hold"] = mode == "add"
                return
            if name in ("Position", "OuterPosition"):
                pos = v_vec("set", name, val, 4)
                if pos[2] <= 0 or pos[3] <= 0:
                    err("set", f"{name} با w و h مثبت است")
                stored[name] = pos
                if "obj" in h:
                    h["obj"].props["Position"] = pos
                return
            if name == "Color":
                stored[name] = v_rgb("set", name, val,
                                     allow_none=True)
                return
            if name in ("XColor", "YColor"):
                stored[name] = v_rgb("set", name, val)
                return
            if name == "ColorOrder":
                try:
                    a = np.asarray(as_array(val), dtype=float)
                except Exception:
                    err("set", "ColorOrder ماتریس Mx3 است")
                if a.ndim != 2 or a.shape[1] != 3 \
                        or a.shape[0] == 0 \
                        or np.any(a < 0) or np.any(a > 1):
                    err("set", "ColorOrder ماتریس Mx3 در "
                               "[0,1] است")
                stored[name] = a.tolist()
                if "obj" in h:
                    h["obj"].props["ColorOrder"] = a.copy()
                return
            if name in ("LineWidth", "FontSize"):
                stored[name] = v_positive("set", name, val)
                return
            if name in ("XTick", "YTick"):
                try:
                    a = np.asarray(as_array(val),
                                   dtype=float).ravel()
                except Exception:
                    err("set", f"{name} بردار عددی است")
                stored[name] = [float(v) for v in a]
                return
            if name in ("Tag", "Units", "TickDir",
                        "GridLineStyle"):
                stored[name] = v_text("set", name, val)
                if "obj" in h and name in h["obj"].props:
                    h["obj"].props[name] = stored[name]
                return
            if name in ONOFF_PROPS:
                stored[name] = v_onoff("set", name, val)
                if "obj" in h and name in h["obj"].props:
                    h["obj"].props[name] = stored[name]
                return
            stored[name] = val
            return
        if kind == "line":
            ax = axes_dict(it, h["fig"], h["panel"])
            stored = h["rec"]["props"]
            if name in ("XData", "YData"):
                xs, ys, marker, line = \
                    ax["series"][h["index"]]
                try:
                    data = np.asarray(as_array(val),
                                      dtype=float).ravel()
                except Exception:
                    err("set", f"{name} بردار عددی است")
                if data.size == 0:
                    err("set", f"{name} تهی نیست")
                other = ys if name == "XData" else xs
                if data.size != len(other):
                    err("set", "طول XData و YData باید برابر "
                               "باشد؛ هر دو را با هم ست کن")
                new = (data, ys, marker, line) \
                    if name == "XData" else \
                    (xs, data, marker, line)
                ax["series"][h["index"]] = new
                state(it)["cache"][("line", id(new))] = \
                    h["rec"]["seq"]
                h["rec"]["tuple_ref"] = new
                return
            if name == "Color":
                stored[name] = v_rgb("set", name, val,
                                     allow_none=True)
                return
            if name in ("MarkerFaceColor",
                        "MarkerEdgeColor"):
                stored[name] = v_rgb("set", name, val,
                                     allow_none=True)
                return
            if name == "LineStyle":
                style = v_text("set", name, val).strip()
                if style not in _LINE_STYLES:
                    err("set", "LineStyle یکی از - و -- و : "
                               "و -. و none است")
                stored[name] = style
                xs, ys, marker, _line = \
                    ax["series"][h["index"]]
                core = {"-": "solid", "--": "dashed",
                        ":": "dotted", "-.": "dashed",
                        "none": None}[style]
                new = (xs, ys, marker, core)
                ax["series"][h["index"]] = new
                state(it)["cache"][("line", id(new))] = \
                    h["rec"]["seq"]
                h["rec"]["tuple_ref"] = new
                return
            if name == "Marker":
                marker = v_text("set", name, val).strip()
                if marker not in _MARKERS:
                    err("set", f"Marker ناشناخته: {marker}")
                stored[name] = marker
                return
            if name in ("LineWidth", "MarkerSize"):
                stored[name] = v_positive("set", name, val)
                return
            if name == "DisplayName":
                text = v_text("set", name, val)
                stored[name] = text
                legend = ax.get("legend") or []
                if h["index"] < len(legend):
                    legend[h["index"]] = text
                return
            if name == "Tag":
                stored[name] = v_text("set", name, val)
                return
            if name in ONOFF_PROPS:
                stored[name] = v_onoff("set", name, val)
                return
            stored[name] = val
            return
        if kind == "text":
            ax = axes_dict(it, h["fig"], h["panel"])
            stored = h["rec"]["props"]
            if name == "String":
                t = text_of(val)
                if t is None and isinstance(val, CellArray):
                    parts = [text_of(c) for c in
                             val.flat_column_major()]
                    if all(p is not None for p in parts):
                        t = "\n".join(parts)
                if t is None:
                    err("set", "String متن یا سلول متن است")
                ax[h["field"]] = t
                return
            if name == "FontSize":
                stored[name] = v_positive("set", name, val)
                return
            if name == "Color":
                stored[name] = v_rgb("set", name, val)
                return
            if name in ("FontWeight", "FontName", "Units",
                        "HorizontalAlignment",
                        "VerticalAlignment", "Interpreter",
                        "Tag"):
                stored[name] = v_text("set", name, val)
                return
            if name == "Position":
                try:
                    a = np.asarray(as_array(val),
                                   dtype=float).ravel()
                except Exception:
                    err("set", "Position بردار عددی است")
                if a.size not in (2, 3):
                    err("set", "Position بردار [x y] یا "
                               "[x y z] است")
                stored[name] = [float(v) for v in a]
                return
            if name in ONOFF_PROPS:
                stored[name] = v_onoff("set", name, val)
                return
            stored[name] = val
            return
        if kind == "ui":
            obj = h["obj"]
            if name not in obj.props:
                err("set", f"{obj.kind} ویژگی {name} ندارد")
            if name in ("Visible", "Enable", "WordWrap",
                        "Editable"):
                obj.props[name] = v_onoff("set", name, val)
                return
            if name in ("Name", "Text", "Tag", "Tooltip",
                        "Placeholder"):
                obj.props[name] = v_text("set", name, val)
                return
            if name == "Position":
                pos = v_vec("set", name, val, 4)
                if pos[2] <= 0 or pos[3] <= 0:
                    err("set", "Position با w و h مثبت است")
                obj.props[name] = pos
                return
            if name == "Color":
                obj.props[name] = v_rgb("set", name, val)
                return
            obj.props[name] = val
            return
        err("set", f"دستگیرهٔ ناشناخته: {kind}")

    # ---------------------------------------------- get / set API
    def struct_of(it, h):
        names = known_props(it, h)
        if h["kind"] == "figure":
            for k in fig_of(it, h["fig"]).get("props", {}):
                canon = next((p for p in names
                              if p.lower() == k.lower()), k)
                if canon not in names:
                    names.append(canon)
        return StructArray(
            names,
            [[{n: get_prop(it, h, n) for n in names}]])

    def prop_names_arg(fname, val):
        """['P1','P2'] cell/string list, else None."""
        if isinstance(val, CellArray):
            names = [text_of(c)
                     for c in val.flat_column_major()]
            if names and all(n is not None for n in names):
                return names
        return None

    def get1010(it, a):
        if not a:
            err("get", "get(h) یا get(h,'Prop') می‌خواهد")
        handles, is_gfx = classify(it, a[0])
        if not is_gfx:
            return ORIG["get"](it, a)
        if len(a) == 1:
            structs = [struct_of(it, h) for h in handles]
            return structs[0] if len(structs) == 1 else \
                CellArray([[s] for s in structs])
        if len(a) > 2:
            err("get", "get(h,'Prop') یا get(h,{'P1','P2'})")
        names = prop_names_arg("get", a[1])
        if names is None:
            single = text_of(a[1])
            if single is None:
                err("get", "نام ویژگی متن یا سلول متن است")
            names = [single]
            values = [[get_prop(it, h,
                                canon_prop(it, h, single,
                                           "get"))]
                      for h in handles]
            if len(handles) == 1:
                return values[0][0]
            return CellArray(values)
        values = [[get_prop(it, h, canon_prop(it, h, n,
                                              "get"))
                   for n in names] for h in handles]
        return CellArray(values)

    def parse_set_pairs(it, handles, rest):
        """Normalise set forms to [(name, [value per handle])]."""
        if len(rest) == 2:
            names = prop_names_arg("set", rest[0])
            if names is not None and \
                    isinstance(rest[1], CellArray):
                vals = rest[1]
                rows = vals.data
                if len(rows) == len(handles) and \
                        all(len(r) == len(names)
                            for r in rows):
                    return [(names[j],
                             [rows[i][j]
                              for i in range(len(handles))])
                            for j in range(len(names))]
                flat = vals.flat_column_major()
                if len(flat) == len(names):
                    return [(names[j],
                             [flat[j]] * len(handles))
                            for j in range(len(names))]
                err("set", "سلول مقدارها هم‌اندازهٔ نام‌ها "
                           "یا دستگیره×نام است")
        if len(rest) == 1 and isinstance(rest[0], StructArray) \
                and rest[0].size == 1:
            fields = rest[0].data[0][0]
            return [(n, [fields[n]] * len(handles))
                    for n in rest[0].fields]
        if len(rest) % 2 != 0 or not rest:
            err("set", "set(h,'Prop',value,...) جفت "
                       "نام-مقدار می‌خواهد")
        pairs = []
        for i in range(0, len(rest), 2):
            name = text_of(rest[i])
            if name is None:
                err("set", "نام ویژگی متن است")
            pairs.append((name,
                          [rest[i + 1]] * len(handles)))
        return pairs

    def set1010(it, a):
        if not a:
            err("set", "set(h,'Prop',value) می‌خواهد")
        handles, is_gfx = classify(it, a[0])
        if not is_gfx:
            return ORIG["set"](it, a)
        if len(a) == 1:
            writable = None
            for h in handles:
                names = {p for p in known_props(it, h)
                         if p not in READONLY}
                writable = names if writable is None \
                    else writable & names
            ordered = [p for p in known_props(it, handles[0])
                       if p in writable]
            return CellArray([[p] for p in ordered])
        pairs = parse_set_pairs(it, handles, list(a[1:]))
        # validate every property name before writing anything
        canon = []
        for name, values in pairs:
            canon.append(
                ([canon_prop(it, h, name, "set")
                  for h in handles], values))
        # XData/YData together: lengths may change as a pair
        xy = {}
        for names, values in canon:
            if names[0] in ("XData", "YData"):
                xy[names[0]] = values
        done_xy = set()
        for names, values in canon:
            for i, h in enumerate(handles):
                if h["kind"] == "line" and \
                        names[i] in ("XData", "YData") and \
                        len(xy) == 2:
                    if i in done_xy:
                        continue
                    done_xy.add(i)
                    ax = axes_dict(it, h["fig"], h["panel"])
                    _xs, _ys, marker, line = \
                        ax["series"][h["index"]]
                    try:
                        xs = np.asarray(
                            as_array(xy["XData"][i]),
                            dtype=float).ravel()
                        ys = np.asarray(
                            as_array(xy["YData"][i]),
                            dtype=float).ravel()
                    except Exception:
                        err("set", "XData و YData بردار "
                                   "عددی‌اند")
                    if xs.size == 0 or xs.size != ys.size:
                        err("set", "طول XData و YData باید "
                                   "برابر و ناتهی باشد")
                    new = (xs, ys, marker, line)
                    ax["series"][h["index"]] = new
                    state(it)["cache"][("line", id(new))] = \
                        h["rec"]["seq"]
                    h["rec"]["tuple_ref"] = new
                    continue
                set_prop(it, h, names[i], values[i])
        return None

    # ------------------------------------------------ find family
    def children_of(it, h):
        kind = h["kind"]
        if kind == "root":
            return [{"kind": "figure", "fig": n,
                     "code": float(n)}
                    for n in sorted(figures(it))]
        if kind == "figure":
            fig = fig_of(it, h["fig"])
            return [{"kind": "axes", "fig": h["fig"],
                     "panel": p,
                     "code": axes_code(it, h["fig"], p)}
                    for p in range(len(fig["axes"]))]
        if kind == "axes":
            ax = axes_dict(it, h["fig"], h["panel"])
            kids = [{"kind": "line", "fig": h["fig"],
                     "panel": h["panel"], "index": i,
                     "code": line_code(it, h["fig"],
                                       h["panel"], i)}
                    for i in range(len(ax["series"]))]
            for field in ("title", "xlabel", "ylabel"):
                kids.append({
                    "kind": "text", "fig": h["fig"],
                    "panel": h["panel"], "field": field,
                    "code": text_code(it, h["fig"],
                                      h["panel"], field)})
            # line handles need their registry record attached
            for kid in kids:
                if kid["kind"] in ("line", "text"):
                    seq = int(kid["code"]) - _BASE
                    kid["rec"] = state(it)["recs"][seq]
            return kids
        return []

    def walk(it, root_h, depth, respect_hidden):
        show_hidden = state(it)["root"].get(
            "ShowHiddenHandles", "off") == "on"
        out = []

        def visit(h, dist):
            if respect_hidden and not show_hidden \
                    and h["kind"] != "root":
                try:
                    hv = get_prop(it, h, "HandleVisibility")
                except EvalError:
                    hv = "on"
                if hv == "off":
                    return
            out.append(h)
            if dist < depth:
                for kid in children_of(it, h):
                    visit(kid, dist + 1)
        visit(root_h, 0)
        return out

    def value_matches(it, h, name, want, regexp=False):
        props = known_props(it, h)
        canon = next((p for p in props
                      if p.lower() == name.lower()), None)
        if canon is None:
            # unambiguous prefix, as in set/get
            hits = [p for p in props
                    if p.lower().startswith(name.lower())]
            if len(hits) != 1:
                return False
            canon = hits[0]
        if canon == "Type":
            t = text_of(want)
            return t is not None and \
                t.strip().lower() == h["kind"]
        cur = get_prop(it, h, canon)
        want_text = text_of(want)
        if regexp:
            return isinstance(cur, str) and \
                want_text is not None and \
                re.search(want_text, cur) is not None
        if want_text is not None:
            if not isinstance(cur, str):
                return False
            if canon in ("Name", "Tag", "DisplayName",
                         "String"):
                return cur == want_text
            return cur.lower() == want_text.strip().lower()
        if isinstance(cur, str):
            return False
        try:
            a = np.asarray(as_array(cur), dtype=float)
            b = np.asarray(as_array(want), dtype=float)
        except Exception:
            return cur is want
        return a.shape == b.shape and \
            bool(np.allclose(a, b, equal_nan=True))

    _GFX_TYPES = {"root", "figure", "axes", "line", "text"}
    _GFX_PROPS = {p.lower() for props in PROPS.values()
                  for p in props}

    def parse_find(fname, args):
        """(parent_value_or_None, criteria, depth) where
        criteria is [(connector, kind, name, value)]."""
        args = list(args)
        parent = None
        if args:
            first = args[0]
            t = text_of(first)
            if t is None or t.strip().lower() in (
                    "-flat", "-depth", "-property", "-regexp",
                    "-and", "-or", "-not", "-xor"):
                if t is None:
                    parent = args.pop(0)
            # else: first arg is a property name, search root
        criteria = []
        depth = math.inf
        connector = "and"
        i = 0
        while i < len(args):
            t = text_of(args[i])
            if t is None:
                err(fname, "جفت ویژگی-مقدار لازم است")
            key = t.strip()
            low = key.lower()
            if low in ("-and", "-or", "-xor"):
                connector = low[1:]
                i += 1
                continue
            if low == "-not":
                connector = "not"
                i += 1
                continue
            if low == "-flat":
                depth = 1
                i += 1
                continue
            if low == "-depth":
                if i + 1 >= len(args):
                    err(fname, "-depth عدد می‌خواهد")
                try:
                    d = float(np.asarray(
                        as_array(args[i + 1]),
                        dtype=float).ravel()[0])
                except Exception:
                    err(fname, "-depth عدد می‌خواهد")
                depth = math.inf if math.isinf(d) else int(d)
                i += 2
                continue
            if low == "-property":
                if i + 1 >= len(args) or \
                        text_of(args[i + 1]) is None:
                    err(fname, "-property نام ویژگی می‌خواهد")
                criteria.append((connector, "property",
                                 text_of(args[i + 1]), None))
                connector = "and"
                i += 2
                continue
            if low == "-regexp":
                if i + 2 >= len(args) or \
                        text_of(args[i + 1]) is None or \
                        text_of(args[i + 2]) is None:
                    err(fname, "-regexp ویژگی و الگو می‌خواهد")
                criteria.append((connector, "regexp",
                                 text_of(args[i + 1]),
                                 text_of(args[i + 2])))
                connector = "and"
                i += 3
                continue
            if low.startswith("-"):
                err(fname, f"گزینهٔ ناشناخته: {key}")
            if i + 1 >= len(args):
                err(fname, "جفت ویژگی-مقدار لازم است")
            criteria.append((connector, "pair", key,
                             args[i + 1]))
            connector = "and"
            i += 2
        return parent, criteria, depth

    def criteria_are_graphics(criteria):
        for _conn, kind, name, value in criteria:
            if name.lower() == "type" and kind == "pair":
                t = text_of(value)
                if t is None or \
                        t.strip().lower() not in _GFX_TYPES:
                    return False
            elif name.lower() not in _GFX_PROPS:
                return False
        return True

    def find_graphics(it, fname, a, respect_hidden):
        """(handled, result). Not handled means the previous
        implementation (GUI registry / eye figures) owns it."""
        parent, criteria, depth = parse_find(fname, a)
        if parent is not None:
            if isinstance(parent, StructArray):
                return False, None, False
            handles, is_gfx = classify(it, parent)
            if not is_gfx:
                # a numeric parent that is no live figure or
                # handle: MATLAB errors, the old code faked
                # an empty result
                if type(parent) is np.ndarray and \
                        parent.size == 1 and \
                        parent.dtype.kind in "iuf":
                    err(fname, "دستگیرهٔ والد نامعتبر است")
                return False, None, False
            if len(handles) != 1:
                err(fname, "والد یک دستگیره است")
            root_h = handles[0]
            if root_h["kind"] == "ui":
                return False, None, False
        else:
            if not criteria_are_graphics(criteria):
                return False, None, False
            root_h = {"kind": "root", "code": 0.0}
        if parent is not None and criteria and \
                not criteria_are_graphics(criteria):
            return False, None, False
        objects = walk(it, root_h, depth, respect_hidden)
        if criteria:
            def matches(h):
                result = None
                for conn, kind, name, value in criteria:
                    if kind == "property":
                        hit = any(
                            p.lower() == name.lower()
                            for p in known_props(it, h))
                    elif kind == "regexp":
                        hit = value_matches(it, h, name, value,
                                            regexp=True)
                    else:
                        hit = value_matches(it, h, name, value)
                    if result is None:
                        result = not hit if conn == "not" \
                            else hit
                    elif conn == "or":
                        result = result or hit
                    elif conn == "xor":
                        result = bool(result) != bool(hit)
                    elif conn == "not":
                        result = result and not hit
                    else:
                        result = result and hit
                return bool(result)
            objects = [h for h in objects if matches(h)]
        # the root itself is included only when it was the
        # explicit parent (findall(0) includes 0, as MATLAB
        # includes the search root); a criteria search from
        # the root returns the matching objects only
        codes = [h["code"] for h in objects
                 if h["kind"] != "root" or parent is not None]
        # a root search without a graphics Type criterion may
        # be aimed at GUI objects (findobj('Tag',...) of step
        # 769, eye figures of step 725): when no graphics
        # object matches, the wrapper asks the delegate
        delegate_if_empty = root_h["kind"] == "root" and all(
            n.lower() != "type" or
            (text_of(v) is not None and
             text_of(v).strip().lower() == "figure")
            for _c, _k, n, v in criteria)
        return True, col(codes), delegate_if_empty

    # ------------------------------------------------------ plot
    _LINE_PROP_NAMES = {p.lower(): p for p in PROPS["line"]}

    def make_current(it, h):
        fig = fig_of(it, h["fig"])
        it.figure_number = h["fig"]
        fig["current"] = h["panel"]

    def plot1010(it, a):
        args = list(a)
        # plot(ax, ...) target form: only a scalar code or a
        # UIObject can be a target; a data vector must never
        # reach classify (its first element may coincide with
        # a figure number)
        if args and (isinstance(args[0], _mr.UIObject) or
                     (type(args[0]) is np.ndarray and
                      args[0].size == 1 and
                      args[0].dtype.kind in "iuf")):
            handles, is_gfx = classify(it, args[0])
            if is_gfx and len(handles) == 1 and \
                    handles[0]["kind"] == "axes":
                make_current(it, handles[0])
                args = args[1:]
        # trailing name-value pairs of documented line props
        pairs = []
        while len(args) >= 2:
            name = text_of(args[-2])
            if name is None:
                break
            key = name.strip().lower()
            if key == "parent":
                handles, is_gfx = classify(it, args[-1])
                if not is_gfx or len(handles) != 1 or \
                        handles[0]["kind"] != "axes":
                    err("plot", "'Parent' دستگیرهٔ محور است")
                make_current(it, handles[0])
                args = args[:-2]
                continue
            if key not in _LINE_PROP_NAMES:
                break
            pairs.append((_LINE_PROP_NAMES[key], args[-1]))
            args = args[:-2]
        pairs.reverse()
        before = set()
        for fig in figures(it).values():
            for ax in fig["axes"]:
                before.update(id(s) for s in ax["series"])
        ORIG["plot"](it, args)
        fig = fig_of(it, it.figure_number)
        panel = fig["current"]
        ax = fig["axes"][panel]
        codes = []
        for i, series in enumerate(ax["series"]):
            if id(series) not in before:
                codes.append(line_code(it, fig["number"],
                                       panel, i))
        if pairs:
            for code in codes:
                handles, _ = classify(
                    it, np.array([[code]], dtype=float))
                for name, value in pairs:
                    set_prop(it, handles[0], name, value)
        return col(codes)

    def subplot1010(it, a):
        pos = ORIG["subplot"](it, a)
        panel = int(float(np.asarray(pos, dtype=float)
                          .ravel()[0])) - 1
        return row([axes_code(it, it.figure_number, panel)])

    # ---------------- findall/findobj wrapper + loader shim
    # ext_compat1010 sorts before ext_compat725/769 in the
    # loader, and those two replace findall/findobj without
    # delegating, so a plain entry here would be dead. The
    # wrapper below is installed through an intercepting
    # BUILTINS dict (see module docstring): every later
    # assignment to these two names becomes the delegate.
    WRAPPED = {}

    def make_find_wrapper(fname, respect_hidden):
        cell = {"delegate": None}

        def delegate():
            # Gholam (step 1522): the lazy loader restores the
            # predecessor placeholder through BUILTINS before a
            # later owner registers; the intercept below used to
            # record that placeholder (chain position of this
            # very module) as the delegate, so the wrapper
            # called itself until the recursion guard fired
            # (witness: jitter 'Plot' then findall(0,'type',
            # 'figure')).  A missing or self-pointing delegate
            # resolves to the final chain owner instead, which
            # loads the legacy module on first use.
            d = cell["delegate"]
            lazy = getattr(_mr, "_EXT_LAZY", None)
            if lazy is not None:
                chain = lazy["chains"].get(fname, [])
                if chain and lazy["mods"][chain[-1]] != \
                        "ext_compat1010" and (
                        d is None or (
                            type(d).__name__ == "_LazyBuiltin"
                            and getattr(d, "_pos", None)
                            is not None
                            and d._pos < len(chain)
                            and lazy["mods"][chain[d._pos]]
                            == "ext_compat1010")):
                    d = _mr._LazyBuiltin(fname, len(chain) - 1)
                    cell["delegate"] = d
            return d

        def wrapper(it, a):
            handled, result, delegate_if_empty = \
                find_graphics(it, fname, a, respect_hidden)
            if handled:
                if result.size == 0 and delegate_if_empty \
                        and delegate() is not None:
                    legacy = delegate()(it, a)
                    legacy_size = getattr(legacy, "size", 0)
                    if legacy_size:
                        return legacy
                return result
            if delegate() is None:
                err(fname, "پیاده‌سازی پیشین در دسترس نیست")
            return delegate()(it, a)
        wrapper._gfx1010_cell = cell
        WRAPPED[fname] = {"fn": wrapper, "cell": cell}
        return wrapper

    findall1010 = make_find_wrapper("findall", False)
    findobj1010 = make_find_wrapper("findobj", True)

    HELP = {
        "findall": (
            "h = findall(gcf,'Type','line')\n"
            "همهٔ دستگیره‌های گرافیکی زیر والد (0 یعنی ریشه، "
            "بی والد جست‌وجو از ریشه) با جفت‌های ویژگی-مقدار، "
            "'-property' و '-depth' و '-flat' و '-regexp' و "
            "پیوندهای '-and'/'-or'/'-not'؛ دستگیرهٔ پنهان "
            "(HandleVisibility off) را نیز می‌آورد. نتیجه "
            "ستون کد دستگیره است.\n"
            "مثال: plot(1:3,[1 4 9]); "
            "h=findall(gcf,'Type','line'); s=numel(h);"),
        "findobj": (
            "h = findobj(gcf,'Type','line')\n"
            "چون findall، ولی دستگیرهٔ HandleVisibility "
            "'off' و زیرشاخه‌اش را نمی‌آورد مگر "
            "ShowHiddenHandles ریشه 'on' باشد؛ معیار GUI "
            "به پیاده‌سازی رابط کاربری واگذار می‌شود.\n"
            "مثال: plot(1:3,[1 4 9]); "
            "h=findobj('Type','line'); s=numel(h);"),
    }

    class _BuiltinsIntercept(dict):
        def __setitem__(self, key, value):
            slot = WRAPPED.get(key)
            if slot is not None and value is not slot["fn"]:
                # Gholam (step 1522): a lazy placeholder seat is
                # the loader restoring a predecessor, not a new
                # delegate; recording it made the wrapper call
                # itself (see delegate() above).
                if type(value).__name__ != "_LazyBuiltin":
                    slot["cell"]["delegate"] = value
                value = slot["fn"]
            dict.__setitem__(self, key, value)

    class _HelpIntercept(dict):
        def __setitem__(self, key, value):
            if key in HELP:
                value = HELP[key]
            dict.__setitem__(self, key, value)

    def initial_delegate(name, current):
        """Delegate for a find name already present at register
        time: the step-725/769 function, or its lazy
        placeholder; never this module's own placeholder."""
        if current is None:
            return None
        if type(current).__name__ == "_LazyBuiltin":
            lazy = getattr(_mr, "_EXT_LAZY", None)
            pos = getattr(current, "_pos", None)
            if lazy is not None and pos is not None:
                chain = lazy["chains"].get(name, [])
                if pos < len(chain) and chain[pos] != -1 and \
                        lazy["mods"][chain[pos]] == \
                        "ext_compat1010":
                    return _mr._LazyBuiltin(name, pos - 1) \
                        if pos > 0 else None
        return current

    def install_shim():
        # a new module global marks this module as side-effect
        # in the lazy registry index (replacing BUILTINS alone
        # is excluded from that detection in mr.py), so the
        # shim preloads at import in lazy mode too, before the
        # step-725/769 assignments it must intercept
        _mr._GFX1010_SHIM = True
        if not isinstance(_mr.BUILTINS, _BuiltinsIntercept):
            new = _BuiltinsIntercept()
            dict.update(new, _mr.BUILTINS)
            _mr.BUILTINS = new
        if not isinstance(_mr.BUILTIN_HELP, _HelpIntercept):
            new_help = _HelpIntercept()
            dict.update(new_help, _mr.BUILTIN_HELP)
            _mr.BUILTIN_HELP = new_help
        for name, slot in WRAPPED.items():
            current = _mr.BUILTINS.get(name)
            if current is not slot["fn"]:
                slot["cell"]["delegate"] = \
                    initial_delegate(name, current)
                dict.__setitem__(_mr.BUILTINS, name,
                                 slot["fn"])
            dict.__setitem__(_mr.BUILTIN_HELP, name,
                             HELP[name])

    install_shim()

    # ---------------------------------------------------- entries
    def entry(name, fn, note):
        help_text = ORIG_HELP.get(name)
        help_text = help_text + "\n" + note if help_text \
            else note
        return (fn, help_text,
                ORIG_ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, CAT))

    return {
        "set": entry(
            "set", set1010,
            "set(h,'Prop',value,...) روی دستگیرهٔ گرافیکی "
            "(figure و axes و line و text و ریشه 0) ویژگی "
            "واقعی می‌نشاند؛ set(h) نام ویژگی‌های نوشتنی و "
            "صورت سلولی و ساختاری نیز هست. ورودی غیرگرافیکی "
            "به رفتار پیشین (سامانهٔ خطی و GUI) واگذار "
            "می‌شود: h=figure('Name','x'); "
            "set(h,'Name','y');"),
        "get": entry(
            "get", get1010,
            "v = get(h,'Prop') و s = get(h) روی دستگیرهٔ "
            "گرافیکی؛ چند دستگیره سلول ستونی و "
            "get(h,{'P1','P2'}) سلول می‌دهد. ورودی "
            "غیرگرافیکی به رفتار پیشین واگذار می‌شود."),
        "findall": (findall1010, HELP["findall"], (-1, 1),
                    CAT),
        "findobj": (findobj1010, HELP["findobj"], (-1, 1),
                    CAT),
        "plot": entry(
            "plot", plot1010,
            "h = plot(x,y) دستگیرهٔ line برمی‌گرداند؛ "
            "plot(ax,x,y) و جفت‌های نام‌مقدار انتهایی چون "
            "plot(x,y,'LineWidth',2,'Color','r') و "
            "'Parent' نیز هست."),
        "subplot": entry(
            "subplot", subplot1010,
            "ax = subplot(m,n,p) دستگیرهٔ axes خانهٔ p را "
            "برمی‌گرداند."),
    }
