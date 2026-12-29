# گام ۸۸۲ — سازگاری Simulink Report Generator (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz879-fa.md در
ext_compat882.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (چهار نام ماندهٔ گام ۸۷۹:
getExportSimulinkSubSystems و
getExportStateflowDiagrams و createElementLink و
createElementTwoWayLink، به‌همراه چهار نام مستند دیگر
همان خانواده در صفحات رسمی MathWorks:
getExportStateflowCharts از روش‌های
slreportgen.webview.WebViewDocument و
EmbeddedWebViewDocument، و سه تابع ابزاری
slreportgen.utils در فهرست توابع Simulink Report
Generator: getSlSfHandle و isCommented و traceSignal؛
غیبت هر هشت نام پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۶۷۲۴ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است) و ۸
override (هر ۸ نام گام ۸۷۹)؛ ثبت با glob خودکار
ext_compat* پس از ext_fuzz879، mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد. منابع رسمی نام‌های تازه
(خوانده‌شده ۲۰۲۶-۱۲-۲۸): فهرست توابع Simulink Report
Generator در
https://in.mathworks.com/help/rptgenext/referencelist.html?type=function&s_tid=CRUX_topnav
و صفحهٔ slreportgen.webview.EmbeddedWebViewDocument در
https://www.mathworks.com/help/releases/R2022a/rptgenext/ug/slreportgen.webview.embeddedwebviewdocument-class.html
و صفحهٔ slreportgen.webview.WebViewDocument در
https://se.mathworks.com/help/rptgenext/ug/slreportgen.webview.webviewdocument-class.html
و صفحهٔ slreportgen.utils.traceSignal در
https://ch.mathworks.com/help/rptgenext/ug/slreportgen.utils.tracesignal.html
سبد فازینگ گام ۸۷۹ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۷۹ ماند. هیچ مدلی
بار نشد، هیچ گزارش یا وب‌نمایی تولید یا صادر نشد،
هیچ حفرهٔ گزارشی پر نشد، هیچ مسیر و دستهٔ نمودار یا
مدلی خوانده نشد، هیچ پیوند نمودار یا عنصری ساخته
نشد، هیچ شیء گزارشی برگردانده نشد، هیچ دستهٔ
Simulink یا Stateflow خوانده نشد، هیچ وضعیت
commented بررسی نشد، هیچ سیگنالی ردیابی نشد و هیچ
موفقیتی جعل نشد: Launched و Connected و
HasReportGeneration همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام مدل و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۷۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء مدل یا سند وب‌نمای مستند و Launched صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: slwebview میدان HasWebViewExport
صفرِ صادقانه و شمار واقعیِ ورودی NumWebViewExports و
نشاندن سازگاری را دارد؛ وب‌نمایی صادر نمی‌شود و
Launched صفر ماند و سنجاق ماند. D3 نیمه‌بسته:
fillslwebview و fill میدان HasWebViewDocument و
HasReportHole صفرِ صادقانه و شمار واقعیِ ورودی
NumWebViewDocuments و NumReportHoles و نشاندن
سازگاری را دارند؛ حفرهٔ گزارشی پر نمی‌شود و
Connected صفر ماند و سنجاق ماند. D4 نیمه‌بسته:
getExportDiagrams و getExportModels میدان
HasExportDiagram و HasExportModel صفرِ صادقانه و شمار
واقعیِ ورودی NumExportDiagrams و NumExportModels و
نشاندن سازگاری را دارند؛ مسیر و دسته‌ای خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: createDiagramLink میدان HasDiagramLink
صفرِ صادقانه و شمار واقعیِ ورودی NumDiagramLinks و
نشاندن سازگاری را دارد؛ پیوندی ساخته نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: createDiagramTwoWayLink و
getReportObject میدان HasDiagramTwoWayLink و
HasReportObject صفرِ صادقانه و شمار واقعیِ ورودی
NumDiagramTwoWayLinks و NumReportObjects و نشاندن
سازگاری را دارند؛ پیوند دوسویه و شیء گزارشی ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ مدل یا شیء
سند وب‌نمای مستند را نمی‌گیرند و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ سه نام مستند دیگر (getReporter و
hasNext و isMATLABFunction) در ماندهٔ برچسب‌خورده
ماندند و ساخته نشدند و هیچ تولید گزارش واقعی‌ای
شبیه‌سازی نمی‌شود و Launched و Connected صفر ماندند
و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
مدل و شمار رکورد می‌گیرند؛ مدلی بار نمی‌شود و گزارش
یا وب‌نمایی تولید یا صادر نمی‌شود و پیوندی ساخته
نمی‌شود و دسته‌ای خوانده نمی‌شود)، تفسیر Dim1 در هر
هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasReportGeneration و
HasWebViewExport و NumWebViewExports و
HasWebViewDocument و NumWebViewDocuments و
HasReportHole و NumReportHoles و HasExportDiagram و
NumExportDiagrams و HasExportModel و NumExportModels
و HasDiagramLink و NumDiagramLinks و
HasDiagramTwoWayLink و NumDiagramTwoWayLinks و
HasReportObject و NumReportObjects و ModelNameLength
و NumExportSimulinkSubSystems و
HasExportSimulinkSubSystem و
ExportSimulinkSubSystemsRead و
NumExportStateflowDiagrams و
HasExportStateflowDiagram و
ExportStateflowDiagramsRead و NumElementLinks و
HasElementLink و ElementLinksCreated و
NumElementTwoWayLinks و HasElementTwoWayLink و
ElementTwoWayLinksCreated و
NumExportStateflowCharts و HasExportStateflowChart و
ExportStateflowChartsRead و NumSlSfHandles و
HasSlSfHandle و SlSfHandlesRead و
NumCommentedObjects و HasCommentedObject و
CommentedObjectsChecked و NumTracedSignals و
HasTracedSignal و SignalsTraced و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz879 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۷۹ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۸۲ و ۱۸۸۲ و
۲۸۸۲، در برابر مرجع تحلیلی مستقل سبد گام ۸۷۹ و متن‌های
واقعی نوع و شیوه و موتور و شمارهای رجیستری سازگاری و
حساب واقعی نام‌های تازه و چک‌سام و صفرهای Launched و
Connected؛ بازاجرای سبد ۸۷۹: ۲۷۰ کیس و ۲۵٬۹۲۰ عنصر،
ناهمخوانی ۰.
نگهبان test_compat882: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، صدور وب‌نما، پرکردن حفره،
خواندن مسیر صدور، پیوند نمودار، پیوند دوسویه و شیء
گزارش، نحو مستند، مانده و مرز موتور) و test_fuzz879:
۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸
سبز و ۱۶ سنجاق.
