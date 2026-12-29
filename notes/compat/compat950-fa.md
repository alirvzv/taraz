# گام ۹۵۰ — سازگاری RoadRunner (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz947-fa.md در
ext_compat950.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از مانده‌های خانوادهٔ RoadRunner گام ۹۴۷
(status و getAPIPort و getCoSimPort و
changeWorldSettings و openScenario و saveScenario و
exportCustomFormat و importScenario؛ غیبت هر هشت نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۹۹۶
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است و جمع پس از ساخت ۷۰۰۴
شد و هفت نام مستند دیگر همان خانواده — exportScenario
و exportActorTrajectoryToCSV و setCameraMode و
prepareSimulation و createSimulation و
simulateScenario و exportVideo — صادقانه غایب ماندند و
ساخته نشدند؛ close از پیش حاضر بود و
roadrunner.connect نقطه‌دار ساخته نشد) و ۸ override
(هر ۸ نام گام ۹۴۷)؛ ثبت با glob خودکار ext_compat* پس
از ext_fuzz947، mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد. منبع رسمی نام‌ها و قراردادها (خوانده‌شده
در این گام): صفحهٔ رسمی MathWorks «MATLAB Functions
for Scene and Scenario Management» که هر هشت نام را
مستند می‌کند در
https://nl.mathworks.com/help/driving/programmatic-scene-and-scenario-interaction.html?s_tid=CRUX_lftnav
قراردادها: status وضعیت کنونی RoadRunner را می‌گیرد؛
getAPIPort شمارهٔ درگاه سرور API برنامهٔ RoadRunner را
می‌گیرد؛ getCoSimPort شمارهٔ درگاه سرور API برنامهٔ
RoadRunner Scenario را می‌گیرد؛ changeWorldSettings
تنظیم‌های جهان صحنهٔ فعال را دگرگون می‌کند؛
openScenario سناریویی را در RoadRunner Scenario
می‌گشاید؛ saveScenario سناریویی را در RoadRunner
Scenario ذخیره می‌کند؛ exportCustomFormat صحنه یا
سناریوی RoadRunner را با پیکربندی صادر سفارشی صادر
می‌کند؛ importScenario پرونده‌ای را به RoadRunner
Scenario وارد می‌کند.
سبد فازینگ گام ۹۴۷ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۴۷ ماند. هیچ
برنامه‌ای آغاز نشد، هیچ صحنه‌ای ساخته یا گشوده یا
ذخیره یا وارد یا صادر نشد، هیچ سناریویی ساخته یا
گشوده یا ذخیره یا وارد نشد، هیچ وضعیتی گرفته نشد،
هیچ شمارهٔ درگاهی گرفته نشد، هیچ تنظیم جهانی دگرگون
نشد و هیچ صادر سفارشی‌ای انجام نشد و هیچ موفقیتی جعل
نشد: Launched و Connected و HasRoadRunnerEngineAccess
همیشه صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد از
خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۴۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء roadrunner یا صحنه یا سناریوی مستند و Launched
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: roadrunnerSetup میدان
HasStartedInteractively صفرِ صادقانه و شمار واقعیِ
ورودی NumInteractiveStartSets و نشاندن سازگاری را
دارد؛ هیچ برنامهٔ RoadRunnerای به صورت تعاملی آغاز
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: newScene میدان HasCreatedScene صفرِ
صادقانه و شمار واقعیِ ورودی NumCreatedSceneSets و
نشاندن سازگاری را دارد؛ هیچ صحنه‌ای ساخته نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: openScene میدان HasOpenedScene صفرِ
صادقانه و شمار واقعیِ ورودی NumOpenedSceneSets و
نشاندن سازگاری را دارد؛ هیچ صحنه‌ای گشوده نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: saveScene میدان HasSavedScene صفرِ
صادقانه و شمار واقعیِ ورودی NumSavedSceneSets و
نشاندن سازگاری را دارد؛ هیچ صحنه‌ای ذخیره نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: importScene میدان HasImportedScene
صفرِ صادقانه و شمار واقعیِ ورودی
NumImportedSceneSets و نشاندن سازگاری را دارد؛ هیچ
صحنه‌ای وارد نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: exportScene میدان HasExportedScene
صفرِ صادقانه و شمار واقعیِ ورودی
NumExportedSceneSets و نشاندن سازگاری را دارد؛ هیچ
صحنه‌ای صادر نمی‌شود و آرگومان شیء roadrunner و مسیر
پوشه و پروندهٔ مستند گرفته نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ماندهٔ گام ۹۴۷ ساخته شد
و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ هفت نام مستند دیگر
صادقانه غایب ماندند و هیچ موتور RoadRunner واقعی
برقرار نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام هدف
و شمار رکورد می‌گیرند؛ وضعیتی گرفته نمی‌شود، شمارهٔ
درگاهی گرفته نمی‌شود، تنظیم جهانی دگرگون نمی‌شود،
سناریویی گشوده یا ذخیره یا وارد نمی‌شود و صادر سفارشی
انجام نمی‌شود)، تفسیر Dim1 در هر هشت override
به‌صورت شمارهای ورودی، و میدان‌های شبیه‌سازی Message
و Kind و Mode و Engine و HasCompatRoadRunner و
NumCompatSettings و TotalNumModels و NumNameValuePairs
و HasRoadRunnerEngineAccess و HasStartedApplication و
NumStartedApplicationSets و HasStartedInteractively و
NumInteractiveStartSets و HasCreatedScene و
NumCreatedSceneSets و HasOpenedScene و
NumOpenedSceneSets و HasSavedScene و NumSavedSceneSets
و HasImportedScene و NumImportedSceneSets و
HasExportedScene و NumExportedSceneSets و
HasCreatedScenario و NumCreatedScenarioSets و
TargetNameLength و NumStatusSets و HasFetchedStatus و
StatusSetsFetched و NumAPIPortSets و HasFetchedAPIPort
و APIPortSetsFetched و NumCoSimPortSets و
HasFetchedCoSimPort و CoSimPortSetsFetched و
NumWorldSettingSets و HasChangedWorldSettings و
WorldSettingSetsChanged و NumOpenedScenarioSets و
HasOpenedScenario و ScenarioSetsOpened و
NumSavedScenarioSets و HasSavedScenario و
ScenarioSetsSaved و NumCustomExportSets و
HasExportedCustomFormat و CustomExportSetsDone و
NumImportedScenarioSets و HasImportedScenario و
ScenarioSetsImported و TotalParams نام‌های تازه. هیچ
معنای ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته
نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz947 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۴۷ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۵۰ و ۱۹۵۰ و
۲۹۵۰، در برابر مرجع تحلیلی مستقل سبد گام ۹۴۷ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۴۷: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat950: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، آغاز تعاملی، ساخت صحنه، گشودن
صحنه، ذخیرهٔ صحنه، وارد کردن صحنه، صادر کردن صحنه،
مانده و مرز موتور) و test_fuzz947: ۱۳ تست (۵ سبز و ۸
سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
