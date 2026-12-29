# گام ۸۷۹ — هستهٔ Simulink Report Generator (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای فهرست ماندهٔ fuzz875 به ترتیب سنجیده شدند و
سه نامزد نخست صادقانه رد شدند، چون هیچ‌یک به آستانهٔ
هشت نام سادهٔ مستند غایب نرسید، هرچند هر سه با نام
دقیق در PHASES-fa.md و DOCS-fa.md صفر بار آمده بودند:
IEC Certification Kit کیت اسناد و احراز صلاحیت ابزار
است (قالب و گواهی و مجموعهٔ اعتبارسنجی) و مرجع تابع
سادهٔ رسمی ندارد، پس شمار نام سادهٔ مستندش صفر است؛
DO Qualification Kit نیز مجموعهٔ اسناد و کیس تست و
رویه است و تابع سادهٔ مستند عمومی ندارد (توابع داخلی
hRptEval آن بی‌سندند)، پس شمارش صفر است؛ و Polyspace
Bug Finder چهار نام سادهٔ مستند در مرجع رسمی دارد
(polyspaceBugFinder و polyspaceArtifact و
polyspaceBugFinderServer و polyspace_report) که سه
نام نخست در هستهٔ Polyspace گام‌های ۷۸۶ و ۷۸۹ ساخته
شده‌اند و تنها polyspace_report غایب است، پس شمار
غایبش یک است. نامزد بعدی، Simulink Report Generator،
در هر دو سند صفر بار آمده و هرگز به‌عنوان هسته ساخته
نشده بود (MATLAB Report Generator گام ۷۸۲ محصولی دیگر
است) و به آستانه رسید، پس نامزد بعدی لازم نشد و به
پس از این گام موکول ماند: Apple iOS Sensors. هیچ نامی
از Simulink Coder گام ۸۷۵ (switchTarget و
setDataDefault و setInport و setOutport و rsimgetrtp
و rsimsetrtpparam و getModelVariantControl و
setModelVariantControl و ماندهٔ آن) در این گام ساخته
نمی‌شود. بازشماری رده‌های وب‌نما و گزارش وب‌نمای
جاسازی‌شدهٔ صفحهٔ رسمی MathWorks سیزده نام سادهٔ
مستند داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۷۰۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): دوازده نام غایب بودند و یک نام از پیش حاضر بود.
این گام هشت نام هسته را می‌سازد و چهار نام مستند دیگر
غایب و در مانده است و ساخته نشد:
getExportSimulinkSubSystems و
getExportStateflowDiagrams و createElementLink و
createElementTwoWayLink. قرارداد هر نام از مستندات
رسمی MathWorks خوانده شد: slwebview مدل‌های Simulink
را به وب‌نما صادر می‌کند؛ fillslwebview وب‌نما را
می‌سازد و در سند HTML می‌نشاند؛ fill حفره‌های گزارش
را پر می‌کند؛ getExportDiagrams نام مسیرها و دسته‌های
نمودارهای آمادهٔ صدور را می‌دهد؛ getExportModels
مسیرها و دسته‌های مدل‌های آمادهٔ صدور را می‌دهد؛
createDiagramLink پیوند گزارش وب‌نمای جاسازی‌شده را
می‌سازد؛ createDiagramTwoWayLink پیوند و لنگر دوسویه
در همان گزارش می‌سازد؛ و getReportObject شیء گزارش
گزارش وب‌نمای جاسازی‌شده را برمی‌گرداند. موتور واقعی
نیست: هیچ مدلی بار نمی‌شود، هیچ گزارش یا وب‌نمایی
تولید یا صادر نمی‌شود و Launched و Connected همیشه
صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType شمار
همان نوع برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با Simulated
یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: فهرست توابع Simulink Report
Generator در
https://in.mathworks.com/help/rptgenext/referencelist.html?type=function&s_tid=CRUX_topnav
و سند وب‌نمای جاسازی‌شده در
https://www.mathworks.com/help/releases/R2022a/rptgenext/ug/slreportgen.webview.embeddedwebviewdocument-class.html
و slwebview در
https://UK.mathworks.com/help/releases/R2023b/rptgenext/ug/slwebview.html
و فهرست توابع Polyspace Bug Finder در
https://ch.mathworks.com/help/bugfinder/referencelist.html
و IEC Certification Kit در
https://ch.mathworks.com/products/iec-61508.html
و DO Qualification Kit در
https://www.mathworks.com/products/do-178.html

فازینگ سه‌بذری (بذرهای ۸۷۹ و ۱۸۷۹ و ۲۸۷۹) در برابر
مرجع مستقل در تست اجرا شد: در هر کیس جفت‌بُعد تازه و
بُعد دوم تصادفی ساخته شد و هر هشت نام با کد نوع و
بُعدها و TotalParams و چک‌سام و شمارهای رجیستری سنجیده
شد؛ مرجع فرم بستهٔ مستقل پایتون خالص است. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد. تست نگهبان ۱۳ تست دارد:
۵ سبز و ۸ expectedFailure برای D1 تا D8.

## نام‌های افزوده (۸)

slwebview، fillslwebview، fill، getExportDiagrams،
getExportModels، createDiagramLink،
createDiagramTwoWayLink، getReportObject.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۴): getExportSimulinkSubSystems و
getExportStateflowDiagrams و createElementLink و
createElementTwoWayLink.
از پیش حاضر (۱): append.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

slwebviews و fillslwebviews و fills و getExportDiagram
و getExportModel و createDiagramLinks و
createDiagramTwoWayLinks و getReportObjects و Slwebview
و Fillslwebview و GetExportDiagrams و
CreateDiagramLink؛ غیبتشان در تست نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء مدل یا سند
  وب‌نمای مستند برنمی‌گردد و Launched صفر است.
- D2: slwebview فقط در رجیستری می‌نشیند و وب‌نمایی
  صادر نمی‌شود؛ Launched صفر است.
- D3: fillslwebview و fill فقط در رجیستری می‌نشینند و
  حفرهٔ گزارشی پر نمی‌شود؛ Connected صفر است.
- D4: getExportDiagrams و getExportModels فقط در
  رجیستری می‌نشینند و مسیر و دسته‌ای خوانده نمی‌شود؛
  Connected صفر است.
- D5: createDiagramLink فقط در رجیستری می‌نشیند و
  پیوندی ساخته نمی‌شود؛ Connected صفر است.
- D6: createDiagramTwoWayLink و getReportObject فقط
  در رجیستری می‌نشینند و پیوند دوسویه و شیء گزارشی
  ساخته نمی‌شود؛ Connected صفر است.
- D7: توابع مستند مدل یا شیء سند وب‌نما می‌گیرند، نه
  دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): چهار نام مستند
  getExportSimulinkSubSystems و
  getExportStateflowDiagrams و createElementLink و
  createElementTwoWayLink ساخته نشدند و هیچ تولید
  گزارشی شبیه‌سازی نمی‌شود؛ Launched صفر است و
  صادقانه غایب‌اند.
