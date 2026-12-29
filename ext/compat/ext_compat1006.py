# -*- coding: utf-8 -*-
"""گام ۱۰۰۶ — figure با جفت‌های نام‌مقدار (لاین ۱/۵، بازسنجی
نرخ ۴۸ اسکریپت واقعی ۲۰۲۶-۱۲-۲۹c).

شاهد: در بازسنجی notes/COMPETITOR-COMPAT-REMEASURE-2026-12-29c-fa.md
بزرگ‌ترین دستهٔ شکست دادهٔ نمایشی MathWorks بود (۱۴/۲۹) که حق
نشر دارد و ساخته نمی‌شود؛ دستهٔ بعدیِ قابل‌بستن با یک فایل ext،
figure('Name',...) بود: دو اسکریپت سیگنال
(MATLAB_DSP و FIR-Filter-Design) با «figure صفر یا یک ورودی
می‌خواهد» می‌مردند، چون هسته فقط figure و figure(n) را می‌شناخت.
در MATLAB و Octave قرارداد مستند این است:
figure('Name',txt,'NumberTitle','off',...) و
figure(n,'Name',txt) شکل تازه می‌سازد (یا شکل n را جاری می‌کند)
و ویژگی‌ها را می‌نشاند؛ نام ویژگی ناشناخته خطاست.

قرارداد این پیاده‌سازی:
- figure و figure(n): دقیقاً رفتار هسته (به تابع اصلی واگذار
  می‌شود، هیچ تغییری در معنای پیشین نیست).
- figure('Name',v,...) و figure(n,'Name',v,...): جفت‌های
  نام‌مقدار از فهرست ویژگی‌های مستند شکل پذیرفته و روی دیکشنری
  همان شکل (کلید props) ذخیره می‌شوند؛ شمارهٔ شکل برمی‌گردد.
- نام ویژگی ناشناخته، شمار فرد آرگومان، یا مقدار ناسازگار برای
  Name/NumberTitle/Visible خطای روشن EvalError است، نه سکوت.
محدودیت صادقانه: رندر متنی تراز عنوان پنجره ندارد، پس Name
ذخیره می‌شود ولی جایی چاپ نمی‌شود؛ get(h,'Name') هنوز از این
ذخیره نمی‌خواند (مسیر get هسته است و این لاین mr.py را دست
نمی‌زند).
mr.py دست نخورد؛ وابستگی تازه‌ای نیست.
"""

_KNOWN = {
    "name", "numbertitle", "position", "outerposition", "color",
    "visible", "menubar", "toolbar", "resize", "windowstyle",
    "units", "paperposition", "papersize", "paperorientation",
    "papertype", "inverthardcopy", "renderer", "tag", "userdata",
    "closerequestfcn", "keypressfcn", "windowbuttondownfcn",
    "windowbuttonmotionfcn", "windowbuttonupfcn", "sizechangedfcn",
    "dockingcontrols", "integerhandle", "handlevisibility",
    "hittest", "interruptible", "busyaction", "createfcn",
    "deletefcn", "buttondownfcn", "selected", "selectionhighlight",
    "uicontextmenu", "alphamap", "colormap", "currentaxes",
    "currentpoint", "pointer", "pointershapecdata",
    "pointershapehotspot", "windowstate", "theme", "icon",
}
_CANON = {k: k for k in _KNOWN}
for _k in ("name", "numbertitle", "position", "outerposition",
           "color", "visible", "menubar", "toolbar", "resize",
           "windowstyle", "units", "tag", "userdata"):
    _CANON[_k] = _k.capitalize() if _k != "numbertitle" else "NumberTitle"
_CANON["outerposition"] = "OuterPosition"
_CANON["menubar"] = "MenuBar"
_CANON["windowstyle"] = "WindowStyle"


def register(H):
    import mr as _mr

    EvalError = H["EvalError"]
    text_of = H["text_of"]
    ORIG = dict(_mr.BUILTINS)
    orig_figure = ORIG["figure"]

    def figure(it, a):
        if len(a) <= 1:
            return orig_figure(it, a)
        args = list(a)
        # optional leading figure number: figure(n, 'Name', v, ...)
        number = None
        first_text = text_of(args[0]) if args else None
        if first_text is None:
            head = orig_figure(it, [args[0]])  # validates + makes current
            number = int(float(head.flat[0]))
            args = args[1:]
        if len(args) % 2 != 0:
            raise EvalError(
                "figure: جفت‌های نام‌مقدار باید زوج باشند: "
                "figure('Name','عنوان','NumberTitle','off')")
        props = {}
        for i in range(0, len(args), 2):
            name = text_of(args[i])
            if name is None:
                raise EvalError("figure: نام ویژگی باید متن باشد")
            key = name.strip().lower()
            if key not in _KNOWN:
                raise EvalError(
                    "figure: ویژگی ناشناختهٔ شکل: '%s'" % name)
            value = args[i + 1]
            if key in ("name", "numbertitle", "visible", "menubar",
                       "toolbar", "resize", "windowstyle", "units"):
                vtext = text_of(value)
                if vtext is None:
                    raise EvalError(
                        "figure: مقدار '%s' باید متن باشد" % name)
                if key in ("numbertitle", "visible", "resize") \
                        and vtext.lower() not in ("on", "off"):
                    raise EvalError(
                        "figure: مقدار '%s' باید 'on' یا 'off' باشد"
                        % name)
                value = vtext
            props[_CANON.get(key, name)] = value
        if number is None:
            head = orig_figure(it, [])
            number = int(float(head.flat[0]))
        fig = it.figures[number]
        fig.setdefault("props", {}).update(props)
        if "Name" in props:
            fig["name"] = props["Name"]
        return head

    return {
        "figure": (
            figure,
            "figure  یا  figure(n)  یا  figure('Name','عنوان',...)\n"
            "شکل تازه می‌سازد یا شکل n را جاری می‌کند؛ جفت‌های "
            "نام‌مقدار مستند MATLAB (Name و NumberTitle و Position "
            "و Visible و جز آن) پذیرفته و روی شکل ذخیره می‌شوند. "
            "نام ویژگی ناشناخته خطاست. رندر متنی عنوان پنجره "
            "ندارد، پس Name چاپ نمی‌شود.\n"
            "مثال: figure('Name','پاسخ فرکانسی','NumberTitle','off')",
            (-1, 1), "نمودار متنی"),
    }
