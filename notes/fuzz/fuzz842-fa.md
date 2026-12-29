# گام ۸۴۲ — هستهٔ Simulink Fault Analyzer (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای داده‌شده صادقانه سنجیده و رد شدند: Antenna
Toolbox در PHASES-fa.md دو بار (گام‌های ۵۱۴ و ۷۱۸)،
Phased Array چهار بار، Radar Toolbox یک بار (گام ۷۰۲)،
Sensor Fusion سه بار، Robotics System یک بار (گام
۵۴۲)، UAV Toolbox یک بار (گام ۵۵۴) و Automated Driving
دو بار آمده‌اند و هسته‌شان ساخته شده است؛ Powertrain
Blockset یک بار آمده و در گام ۷۲۶ صادقانه رد شده بود
(کمتر از بیست نام سادهٔ مستند، بقیه بلاک سیمولینک)؛ RF
Blockset در هر دو فایل صفر بار آمده، اما تنها نام سادهٔ
مستندش rfsystem است و بقیهٔ API آن بلاک سیمولینک یا
توابع عمومی سیمولینک (open_system و مانند آن) است و به
هشت نمی‌رسد؛ و Vehicle Dynamics Blockset نیز صفر بار
آمده، اما تنها چهار نام سادهٔ مستند دارد (kncSuspension
و tireData و tireModel و virtualVehicleComposer) و
بقیه بلاک یا روش شیء است. نامزدهای صفرذکر دیگر نیز رد
شدند: Simulink Check (API آن Advisor.* و ModelAdvisor.*
و slmetric.* نقطه‌دار است و تنها سه نام سادهٔ
modeladvisor و metricsdashboard و modelDesignDashboard
دارد)، Aerospace Blockset (نام‌هایش Aero.trajectory.*
و sim3d.* نقطه‌دار و بقیه بلاک است) و Simulink Design
Optimization (API آن sdo.* نقطه‌دار است). در برابر،
Simulink Fault Analyzer در PHASES-fa.md و DOCS-fa.md
صفر بار آمده و هرگز ساخته نشده بود. از مستندات رسمی
MathWorks بیست‌ودو نام سادهٔ مستند شمرده و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۵۶۹ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هر بیست‌ودو نام غایب
بود. این گام هشت کلاس هسته را می‌سازد و چهارده نام
مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
ChangeInformation و CellReference و DocumentFlag و
FailureModelParameters و توابع شیء addBehavior و
deleteBehavior و getAssociatedModel و getBehavior و
getFaultInfoFile و getFaultModel و getSymbols و
getTriggeredFaults و openBehavior و activate. قرارداد
هر نام از مستندات رسمی MathWorks خوانده شد: Fault خطا
در مدل می‌سازد یا تغییر می‌دهد و Conditional شرط
می‌سازد یا تغییر می‌دهد؛ Symbol نماد شرط‌هاست و CutSet
برش درخت خطاست؛ Spreadsheet و SpreadsheetCell و
SpreadsheetRow صفحه و سلول و ردیف تحلیل ایمنی‌اند و
FailureModel مدل خرابی درخت خطاست. موتور واقعی نیست:
هیچ خطایی به مدلی افزوده نمی‌شود، هیچ تزریق خطا یا
شبیه‌سازی‌ای انجام نمی‌شود، هیچ درخت خطا یا صفحهٔ
تحلیل ایمنی واقعی ساخته نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و NumModels
شمار رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از ورودی‌ها با
فرم بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز
در D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py
در mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

منابع رسمی MathWorks: نمایهٔ توابع Simulink Fault
Analyzer (مدل‌سازی خطا و شبیه‌سازی خطا و تحلیل ایمنی)
در
https://in.mathworks.com/help/fault-analyzer/referencelist.html?type=function&category=get-started-with-fault-analyzer&s_tid=CRUX_topnav
و فهرست توابع افزودنی (کلاس‌های Fault و Conditional و
Symbol و CutSet و ChangeInformation و CellReference و
DocumentFlag و Spreadsheet و SpreadsheetCell و
SpreadsheetRow و FailureModel و FailureModelParameters
و توابع شیء) در
https://www.mathworks.com/add-ons/FA/
و صفحهٔ Fault (ساخت یا تغییر خطا در مدل و توابع شیء
addBehavior و deleteBehavior و getAssociatedModel و
getBehavior و getFaultInfoFile و getFaultModel و
openBehavior و activate) در
https://nl.mathworks.com/help/simscape/ref/simulink.fault.fault.html

فازینگ سه‌بذری (بذرهای ۸۴۲ و ۱۸۴۲ و ۲۸۴۲) در برابر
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

Fault، Conditional، Symbol، CutSet، Spreadsheet،
SpreadsheetCell، SpreadsheetRow، FailureModel.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

Faults و Conditionals و Symbols و CutSets و
Spreadsheets و SpreadsheetCells و SpreadsheetRows و
FailureModels و fault و conditional و symbol و
spreadsheet؛ غیبتشان در تست نگهبان پین شده است.
نام‌های مستند ساخته‌نشده (چهارده نام ChangeInformation
و CellReference و DocumentFlag و FailureModelParameters
و addBehavior و deleteBehavior و getAssociatedModel و
getBehavior و getFaultInfoFile و getFaultModel و
getSymbols و getTriggeredFaults و openBehavior و
activate) در مانده می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء خطا یا شرط یا
  صفحهٔ مستند برنمی‌گردد و Launched صفر است.
- D2: Fault فقط در رجیستری می‌نشیند و خطایی به عنصر
  مدلی افزوده نمی‌شود؛ Launched صفر است.
- D3: Conditional و Symbol فقط در رجیستری می‌نشینند و
  شرط ماشه یا نمادی تعریف نمی‌شود؛ Connected صفر است.
- D4: CutSet و FailureModel فقط در رجیستری می‌نشینند
  و درخت خطایی تحلیل نمی‌شود؛ Connected صفر است.
- D5: سه نام Spreadsheet* فقط در رجیستری می‌نشینند و
  صفحهٔ تحلیل ایمنی FMEA یا FHA ساخته نمی‌شود؛
  Connected صفر است.
- D6: هیچ تزریق خطا یا شبیه‌سازی خطایی روی مدلی اجرا
  نمی‌شود؛ Connected صفر است.
- D7: کلاس‌های مستند مسیر عنصر مدل و نام و ویژگی
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): چهارده نام مستند
  ChangeInformation و CellReference و DocumentFlag و
  FailureModelParameters و addBehavior و deleteBehavior
  و getAssociatedModel و getBehavior و getFaultInfoFile
  و getFaultModel و getSymbols و getTriggeredFaults و
  openBehavior و activate ساخته نشدند و هیچ شبیه‌سازی
  واقعی‌ای انجام نمی‌شود؛ Launched صفر است و هیچ‌یک
  شبیه‌سازی نشدند و صادقانه غایب‌اند.
