# گام ۹۴۲ — سازگاری Simulink Test (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz939-fa.md در
ext_compat942.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از خانوادهٔ Simulink Test
(addSimulinkTestResults — ماندهٔ گام ۹۳۹ — و
createTestForComponent و createTestsFromModel و
copyTests و moveTests و getTestFiles و BaselineCriteria
و EquivalenceCriteria — هفت نام مستند دیگر همان
خانواده؛ هفت نام آخر در مستندات رسمی به صورت
sltest.testmanager.createTestForComponent و
sltest.testmanager.createTestsFromModel و
sltest.testmanager.copyTests و
sltest.testmanager.moveTests و
sltest.testmanager.getTestFiles و
sltest.testmanager.BaselineCriteria و
sltest.testmanager.EquivalenceCriteria آمده‌اند و
این‌جا نام برگ آن‌ها ساخته شد، چنان‌که در گام‌های
پیشین روش مستند شیء ساخته می‌شد؛ غیبت هر هشت نام پیش
از ساخت در برابر mr.BUILTINS با جمع کل ۶۹۶۴
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است و جمع پس از ساخت ۶۹۷۲
شد و دو نام مستند دیگر همان خانواده — SignalCriteria
از sltest.testmanager.SignalCriteria و CustomCriteria
از sltest.testmanager.CustomCriteria — صادقانه غایب
ماندند و ساخته نشدند) و ۸ override (هر ۸ نام گام
۹۳۹)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz939، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منبع رسمی نام‌ها و قراردادها (خوانده‌شده در این
گام): صفحهٔ اسکریپت‌های آزمون Simulink Test که هر
هشت نام تازه و دو نام مانده را مستند می‌کند در
https://www.mathworks.com/help/releases/R2023b/sltest/automation.html?s_tid=CRUX_topnav
قراردادها: addSimulinkTestResults فرستادن نتایج آزمون
به مدیر آزمون سیمولینک را فعال می‌کند؛
sltest.testmanager.createTestForComponent برای مدل یا
اجزای مدل کیس آزمون و هارنس آزمون می‌سازد؛
sltest.testmanager.createTestsFromModel از مدل کیس‌های
آزمون تولید می‌کند؛ sltest.testmanager.copyTests
کیس‌ها یا سوئیت‌های آزمون را به جای دیگر کپی می‌کند؛
sltest.testmanager.moveTests کیس‌ها یا سوئیت‌های آزمون
را به جای تازه می‌برد؛ sltest.testmanager.getTestFiles
فایل‌های آزمون باز در مدیر آزمون را می‌گیرد؛
sltest.testmanager.BaselineCriteria معیار خط مبنا را
می‌افزاید یا تغییر می‌دهد؛
sltest.testmanager.EquivalenceCriteria معیار هم‌ارزی
را می‌افزاید یا تغییر می‌دهد.
سبد فازینگ گام ۹۳۹ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۳۹ ماند. هیچ مدلی
بارگذاری یا شبیه‌سازی نشد، هیچ شیء ورودی یا پوشهٔ
موقتی ساخته نشد، هیچ داده‌ای سنجیده نشد، هیچ پوشش
مدلی گردآوری و هیچ نتیجه‌ای به مدیر آزمون فرستاده
نشد، هیچ کیس یا سوئیت یا هارنس یا معیاری ساخته یا
کپی یا جابه‌جا یا گرفته نشد و هیچ موفقیتی جعل نشد:
Launched و Connected و HasSimulinkTestEngineAccess
همیشه صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه
است: نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک
و NumCompatSettings شمار همان جفت بُعد و
TotalNumModels جمع NumModels اصلی و آن شمار) و
نام‌های تازه واقعاً روی ورودی حساب می‌شوند (شمارهای
طول نام هدف و رکورد از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۳۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل یا شیء یا پوشهٔ مستند و Launched صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: loadSystem میدان HasLoadedModel صفرِ
صادقانه و شمار واقعیِ ورودی NumLoadedModelSets و
نشاندن سازگاری را دارد؛ مدلی برای آزمون بارگذاری
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: createSimulationInput و
createTemporaryFolder میدان HasCreatedSimulationInput
و HasCreatedTemporaryFolder صفرِ صادقانه و شمار
واقعیِ ورودی NumCreatedSimulationInputSets و
NumCreatedTemporaryFolderSets و نشاندن سازگاری را
دارند؛ شیء ورودی شبیه‌سازی و پوشهٔ موقت ساخته نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: assumeSignalsMatch میدان
HasAssumedSignalsMatch صفرِ صادقانه و شمار واقعیِ
ورودی NumAssumedSignalMatchSets و نشاندن سازگاری را
دارد؛ هم‌ارزی هیچ دو مجموعه‌داده‌ای فرض نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: assertSignalsMatch میدان
HasAssertedSignalsMatch صفرِ صادقانه و شمار واقعیِ
ورودی NumAssertedSignalMatchSets و نشاندن سازگاری را
دارد؛ هم‌ارزی هیچ دو مجموعه‌داده‌ای ادعا نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: fatalAssertSignalsMatch میدان
HasFatalAssertedSignalsMatch صفرِ صادقانه و شمار
واقعیِ ورودی NumFatalAssertedSignalMatchSets و نشاندن
سازگاری را دارد؛ ادعای مرگباری بر داده‌ای نمی‌نشیند و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: verifySignalsMatch و addModelCoverage
میدان HasVerifiedSignalsMatch و
HasCollectedModelCoverage صفرِ صادقانه و شمار واقعیِ
ورودی NumVerifiedSignalMatchSets و
NumCollectedModelCoverageSets و نشاندن سازگاری را
دارند؛ هم‌ارزی‌ای راستی‌آزمایی و پوشش مدلی گردآوری
نمی‌شود و آرگومان مدل و داده و اجراکنندهٔ مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۳۹ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ دو نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور Simulink
Test واقعی برقرار نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ نتیجه‌ای فرستاده نمی‌شود،
کیس و هارنسی ساخته و تولید و کپی و جابه‌جا نمی‌شود،
فایل آزمونی گرفته نمی‌شود و معیاری افزوده یا تغییر
داده نمی‌شود)، ساختن نام برگ هفت نام نقطه‌دار
sltest.testmanager.* به‌جای نام کامل نقطه‌دار، تفسیر
Dim1 در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatSimulinkTest و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasSimulinkTestEngineAccess و HasLoadedModel و
NumLoadedModelSets و HasCreatedSimulationInput و
NumCreatedSimulationInputSets و
HasCreatedTemporaryFolder و
NumCreatedTemporaryFolderSets و HasAssumedSignalsMatch
و NumAssumedSignalMatchSets و HasAssertedSignalsMatch
و NumAssertedSignalMatchSets و
HasFatalAssertedSignalsMatch و
NumFatalAssertedSignalMatchSets و
HasVerifiedSignalsMatch و NumVerifiedSignalMatchSets و
HasCollectedModelCoverage و
NumCollectedModelCoverageSets و TargetNameLength و
NumPushedResultSets و HasPushedTestResults و
ResultSetsPushed و NumCreatedComponentTestSets و
HasCreatedComponentTests و ComponentTestSetsCreated و
NumGeneratedModelTestSets و HasGeneratedModelTests و
ModelTestSetsGenerated و NumCopiedTestSets و
HasCopiedTests و TestSetsCopied و NumMovedTestSets و
HasMovedTests و TestSetsMoved و NumFetchedTestFileSets
و HasFetchedTestFiles و TestFileSetsFetched و
NumBaselineCriteriaSets و HasModifiedBaselineCriteria
و BaselineCriteriaSetsModified و
NumEquivalenceCriteriaSets و
HasModifiedEquivalenceCriteria و
EquivalenceCriteriaSetsModified و TotalParams نام‌های
تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz939 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۳۹ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۴۲ و ۱۹۴۲ و
۲۹۴۲، در برابر مرجع تحلیلی مستقل سبد گام ۹۳۹ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۳۹: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat942: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، بارگذاری مدل، شیء ورودی و
پوشهٔ موقت، فرض هم‌ارزی، ادعای هم‌ارزی، ادعای
مرگبار، آرگومان مستند، مانده و مرز موتور) و
test_fuzz939: ۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو
۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
