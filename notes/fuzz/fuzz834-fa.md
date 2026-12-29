# گام ۸۳۴ — هستهٔ Simscape Battery (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای صفرذکر صادقانه رد شدند: Statistics and
Machine Learning Toolbox در PHASES-fa.md و DOCS-fa.md
صفر بار آمده، اما نام‌های هسته‌اش چون fitlm و kmeans و
fitctree از پیش حاضرند؛ Predictive Maintenance Toolbox
صفر بار آمده، اما هسته‌اش در گام ۵۳۰ زیر نام Predictive
Maintenance ساخته شد و bearingFaultBands و
diagnosticFeatureDesigner حاضرند؛ Global Optimization
Toolbox صفر بار آمده، اما در گام ۵۰۲ ساخته شد و ga و
particleswarm حاضرند؛ MATLAB Coder صفر بار آمده، اما
تنها سه نام سادهٔ مستند دارد (coder و codegen و
coderTypeEditor) و بقیه coder.* نقطه‌دارند؛ و Deep
Learning HDL Toolbox صفر بار آمده، اما کلاس‌های
هسته‌اش dlhdl.* نقطه‌دارند و نام‌های ساده‌اش روش‌های
شیءند. در برابر، Simscape Battery در هر دو فایل صفر
بار آمده و هرگز ساخته نشده بود. از مستندات رسمی
MathWorks بیست‌وچهار نام سادهٔ مستند شمرده و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۶۵۲۹ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هر بیست‌وچهار نام غایب
بود. این گام هشت تابع ساخت سریع battery* را می‌سازد و
شانزده نام مستند دیگر غایب و در مانده‌اند و ساخته
نشدند: Cell و ParallelAssembly و Module و
ModuleAssembly و Pack و CellModelBlock و
CylindricalGeometry و PouchGeometry و
PrismaticGeometry و BatteryChart و buildBattery و
modifyCell و modifyParallelAssembly و modifyModule و
modifyModuleAssembly و modifyBattery. قرارداد هر نام
از مستندات رسمی MathWorks خوانده شد:
batteryCylindricalGeometry هندسهٔ استوانه‌ای و
batteryPouchGeometry هندسهٔ کیسه‌ای و
batteryPrismaticGeometry هندسهٔ منشوری سلول را
می‌سازند؛ batteryCell از هندسه سلول الکتروشیمیایی و
batteryParallelAssembly از سلول مجموعهٔ موازی و
batteryModule از مجموعهٔ موازی ماژول سری و
batteryModuleAssembly از ماژول‌ها مجموعهٔ ماژول و
batteryPack از مجموعه‌های ماژول پک باتری را می‌سازند.
موتور واقعی نیست: هیچ شیء هندسه یا سلول یا پکی ساخته
نمی‌شود، هیچ مدل Simscape یا کتابخانه‌ای تولید
نمی‌شود و هیچ شبیه‌سازی الکتروشیمیایی یا حرارتی اجرا
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه
است: هر نام با دو بُعد تحلیلی در رجیستری این فرایند
ذخیره می‌شود (Stored یک و NumModels شمار رکوردهای
همان جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py
است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ Battery Pack Modeling
(اشیای Cell تا Pack و CellModelBlock و توابع
buildBattery و modify*) در
https://www.mathworks.com/help/releases/R2023b/simscape-battery/create-battery-pack.html
و مثال رسمی ساخت پک (توابع batteryPouchGeometry و
batteryCell و batteryParallelAssembly و batteryModule
و batteryModuleAssembly و batteryPack) در
http://in.mathworks.com/help/simscape-battery/ug/build-battery-pack.html
و مثال سلول استوانه‌ای (batteryCylindricalGeometry و
batteryCell) در
https://uk.mathworks.com/help/simscape-battery/ug/build-battery-pack-from-cylindrical-cells.html
و مثال سلول منشوری (batteryPrismaticGeometry) در
https://uk.mathworks.com/help/simscape-battery/ug/build-battery-pack-grid-application.html
و صفحهٔ PouchGeometry (تابع batteryPouchGeometry از
R2024a) در
https://www.mathworks.com/help/simscape-battery/ref/simscape.battery.builder.pouchgeometry.html

فازینگ سه‌بذری (بذرهای ۸۳۴ و ۱۸۳۴ و ۲۸۳۴) در برابر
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

batteryCylindricalGeometry، batteryPouchGeometry،
batteryPrismaticGeometry، batteryCell،
batteryParallelAssembly، batteryModule،
batteryModuleAssembly، batteryPack.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

batteryCylindricalGeometries و
batteryPouchGeometries و batteryPrismaticGeometries و
batteryCells و batteryParallelAssemblies و
batteryModules و batteryModuleAssemblies و
batteryPacks و batterycell و BatteryCell و BatteryPack
و batterypack؛ غیبتشان در تست نگهبان پین شده است.
نام‌های مستند ساخته‌نشده (شانزده نام Cell و
ParallelAssembly و Module و ModuleAssembly و Pack و
CellModelBlock و CylindricalGeometry و PouchGeometry
و PrismaticGeometry و BatteryChart و buildBattery و
modifyCell و modifyParallelAssembly و modifyModule و
modifyModuleAssembly و modifyBattery) در مانده
می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء هندسه یا
  سلول یا مجموعه یا ماژول یا پک مستند برنمی‌گردد و
  Launched صفر است.
- D2: سه تابع battery*Geometry فقط در رجیستری
  می‌نشینند و شیء CylindricalGeometry یا
  PouchGeometry یا PrismaticGeometry ساخته نمی‌شود؛
  Launched صفر است.
- D3: batteryCell و batteryParallelAssembly فقط در
  رجیستری می‌نشینند و به هندسه یا سلول واقعی وصل
  نیستند؛ Connected صفر است.
- D4: batteryModule و batteryModuleAssembly فقط در
  رجیستری می‌نشینند و ماژول و مجموعهٔ واقعی ندارند؛
  Connected صفر است.
- D5: batteryPack فقط در رجیستری می‌نشیند و شیء Pack
  از مجموعه‌های ماژول ساخته نمی‌شود؛ Connected صفر
  است.
- D6: هیچ مدل Simscape یا کتابخانهٔ بلوکی از پک
  ساخته نمی‌شود و شبیه‌سازی الکتروشیمیایی یا حرارتی
  اجرا نمی‌گردد؛ Connected صفر است.
- D7: سازنده‌های مستند شیء هندسه و سلول و ماژول و
  شمار و گزینهٔ نام-مقدار می‌گیرند، نه دو بُعد
  تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): شانزده نام مستند Cell و
  ParallelAssembly و Module و ModuleAssembly و Pack و
  CellModelBlock و CylindricalGeometry و
  PouchGeometry و PrismaticGeometry و BatteryChart و
  buildBattery و modifyCell و modifyParallelAssembly
  و modifyModule و modifyModuleAssembly و
  modifyBattery ساخته نشدند و هیچ شبیه‌سازی واقعی‌ای
  انجام نمی‌شود؛ Launched صفر است و هیچ‌یک
  شبیه‌سازی نشدند و صادقانه غایب‌اند.
