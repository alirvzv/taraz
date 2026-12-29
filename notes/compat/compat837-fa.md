# گام ۸۳۷ — سازگاری Simscape Battery (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz834-fa.md در
ext_compat837.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از شانزده نام ماندهٔ گام ۸۳۴ (Cell و
ParallelAssembly و Module و ModuleAssembly و Pack و
CellModelBlock و CylindricalGeometry و
PouchGeometry؛ غیبت هر شانزده نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۵۴۵ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است — هنگام بازاجرا ۶۵۵۳ بود؛
افزودهٔ این فایل دقیقاً ۸ است) و ۸ override (هر ۸ نام
گام ۸۳۴)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz834، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (از کاتالوگ گام ۸۳۴،
خوانده‌شده ۲۰۲۶-۱۲-۲۸): صفحهٔ Battery Pack Modeling
(اشیای Cell تا Pack و CellModelBlock و توابع
buildBattery و modify*) در
https://www.mathworks.com/help/releases/R2023b/simscape-battery/create-battery-pack.html
و مثال رسمی ساخت پک در
http://in.mathworks.com/help/simscape-battery/ug/build-battery-pack.html
و مثال سلول استوانه‌ای در
https://uk.mathworks.com/help/simscape-battery/ug/build-battery-pack-from-cylindrical-cells.html
و مثال سلول منشوری در
https://uk.mathworks.com/help/simscape-battery/ug/build-battery-pack-grid-application.html
و صفحهٔ PouchGeometry در
https://www.mathworks.com/help/simscape-battery/ref/simscape.battery.builder.pouchgeometry.html
سبد فازینگ گام ۸۳۴ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۳۴ ماند. هیچ شیء
هندسه یا سلول یا مجموعه یا ماژول یا پکی ساخته نشد،
هیچ مدل Simscape یا کتابخانهٔ بلوکی تولید نگردید و
هیچ شبیه‌سازی الکتروشیمیایی یا حرارتی اجرا نشد و هیچ
موفقیتی جعل نشد: Launched و Connected همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و
TotalNumModels جمع NumModels اصلی و آن شمار) و
نام‌های تازه واقعاً روی ورودی حساب می‌شوند
(EnergyWh و TotalCapacityAh و ModuleVoltage و
TotalVoltage و PackVoltage و Volume و SurfaceArea و
Area و Perimeter از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۳۴ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء هندسه یا سلول یا مجموعه یا ماژول یا پک مستند
و Launched صفر ماند و سنجاق ماند. D2 نیمه‌بسته: سه
تابع battery*Geometry میدان HasGeometryObject
صفرِ صادقانه و نشاندن سازگاری را دارند؛ شیء
CylindricalGeometry یا PouchGeometry یا
PrismaticGeometry ساخته نمی‌شود و Launched صفر ماند
و سنجاق ماند. D3 نیمه‌بسته: batteryCell و
batteryParallelAssembly میدان‌های HasCellObject و
HasParallelAssemblyObject صفرِ صادقانه و شمار واقعیِ
ورودی NumCells و نشاندن سازگاری را دارند؛ به هندسه
یا سلول واقعی وصل نیستند و Connected صفر ماند و
سنجاق ماند. D4 نیمه‌بسته: batteryModule و
batteryModuleAssembly میدان‌های HasModuleObject و
HasModuleAssemblyObject صفرِ صادقانه و شمارهای
واقعیِ ورودی NumSeries و NumModules و نشاندن
سازگاری را دارند؛ ماژول و مجموعهٔ واقعی ندارند و
Connected صفر ماند و سنجاق ماند. D5 نیمه‌بسته:
batteryPack میدان HasPackObject صفرِ صادقانه و شمار
واقعیِ ورودی NumModuleAssemblies و نشاندن سازگاری
را دارد؛ شیء Pack از مجموعه‌های ماژول ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند. D6
نیمه‌بسته: batteryPack میدان‌های HasSimscapeLibrary
و SimulationRun صفرِ صادقانه و نشاندن سازگاری را
دارد؛ هیچ مدل Simscape یا کتابخانهٔ بلوکی ساخته
نمی‌شود و شبیه‌سازی الکتروشیمیایی یا حرارتی اجرا
نمی‌گردد و Connected صفر ماند و سنجاق ماند. D7
نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ سازنده‌های
مستند شیء هندسه و سلول و ماژول و شمار و گزینهٔ
نام-مقدار نمی‌گیرند و Launched صفر ماند و سنجاق
ماند. D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ هشت نام مستند دیگر
(PrismaticGeometry و BatteryChart و buildBattery و
modifyCell و modifyParallelAssembly و modifyModule و
modifyModuleAssembly و modifyBattery) در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ شبیه‌سازی
واقعی‌ای انجام نمی‌شود و Launched و Connected صفر
ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (Cell فقط ظرفیت
آمپرساعت و ولتاژ نامی می‌گیرد و EnergyWh حاصل‌ضرب
آن‌هاست و شیء سلول برنمی‌گردد؛ ParallelAssembly فقط
شمار سلول و ظرفیت هر سلول می‌گیرد و TotalCapacityAh
حاصل‌ضرب آن‌هاست؛ Module فقط شمار سری و ولتاژ هر
مجموعهٔ موازی می‌گیرد و ModuleVoltage حاصل‌ضرب
آن‌هاست؛ ModuleAssembly فقط شمار ماژول و ولتاژ هر
ماژول می‌گیرد و TotalVoltage حاصل‌ضرب آن‌هاست؛
Pack فقط شمار مجموعهٔ ماژول و ولتاژ هر مجموعه
می‌گیرد و PackVoltage حاصل‌ضرب آن‌هاست؛
CellModelBlock فقط نام بلوک و شمار اختیاری می‌گیرد
و بلوک یا مدلی ساخته نمی‌شود؛ CylindricalGeometry
فقط شعاع و ارتفاع می‌گیرد و Volume و SurfaceArea
فرم بستهٔ استوانه‌اند و شیء هندسه نیست؛
PouchGeometry فقط طول و عرض می‌گیرد و Area و
Perimeter فرم بستهٔ مستطیل‌اند و شیء هندسه نیست)،
تفسیر Dim1 در batteryParallelAssembly و
batteryModule و batteryModuleAssembly و batteryPack
به‌صورت شمارهای ورودی، و میدان‌های شبیه‌سازی
Message و Kind و Mode و Engine و HasCompatModel و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasGeometryObject و
HasCellObject و HasParallelAssemblyObject و
NumCells و HasModuleObject و NumSeries و
HasModuleAssemblyObject و NumModules و HasPackObject
و NumModuleAssemblies و HasSimscapeLibrary و
SimulationRun و CapacityAh و NominalVoltage و
EnergyWh و CellCapacityAh و TotalCapacityAh و
AssemblyVoltage و ModuleVoltage و
ModuleVoltageInput و TotalVoltage و
NumModuleAssembliesInput و PackVoltage و
BlockNameLength و NumBlocks و HasBlockObject و
ModelGenerated و Radius و Height و Volume و
SurfaceArea و Length و Width و Area و Perimeter و
TotalParams نام‌های تازه. هیچ معنای ساختگی
تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت
نیمه‌بسته‌اند.

هیچ پین test_fuzz834 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۳۴ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۰٬۸۴۰ عنصر، ناهمخوانی ۰، سه بذر ۸۳۷
و ۱۸۳۷ و ۲۸۳۷، در برابر مرجع تحلیلی مستقل سبد گام
۸۳۴ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۳۴: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat837: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، شیءهای هندسه، سلول و مجموعهٔ
موازی، ماژول و مجموعهٔ ماژول، شیء پک، کتابخانهٔ
Simscape، نحو نام-مقدار، مانده و مرز موتور) و
test_fuzz834: ۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو
۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
