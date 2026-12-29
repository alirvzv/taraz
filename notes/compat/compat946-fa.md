# گام ۹۴۶ — سازگاری Simulink Design Optimization (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz943-fa.md در
ext_compat946.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از خانوادهٔ Simulink Design Optimization
(createSimulator و setEstimatedValues — دو ماندهٔ گام
۹۴۳ — و getParameterFromModel و getStateFromModel و
getValueFromModel و setValueInModel و
getModelDependencies و OptimizeOptions — شش نام مستند
دیگر همان خانواده؛ شش نام آخر در مستندات رسمی به صورت
sdo.getParameterFromModel و sdo.getStateFromModel و
sdo.getValueFromModel و sdo.setValueInModel و
sdo.getModelDependencies و sdo.OptimizeOptions آمده‌اند
و این‌جا نام برگ آن‌ها ساخته شد، چنان‌که در گام‌های
پیشین روش مستند شیء ساخته می‌شد؛ غیبت هر هشت نام پیش
از ساخت در برابر mr.BUILTINS با جمع کل ۶۹۸۰
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است و جمع پس از ساخت ۶۹۸۸
شد و دو نام مستند دیگر همان خانواده — Experiment از
sdo.Experiment و SimulationTest از sdo.SimulationTest
— صادقانه غایب ماندند و ساخته نشدند) و ۸ override
(هر ۸ نام گام ۹۴۳)؛ ثبت با glob خودکار ext_compat* پس
از ext_fuzz943، mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد. منبع رسمی نام‌ها و قراردادها (خوانده‌شده
در این گام): صفحهٔ طراحی کنترل در سیمولینک که نام‌های
sdo.getParameterFromModel و sdo.setValueInModel و
sdo.getValueFromModel و sdo.getModelDependencies و
sdo.OptimizeOptions را مستند می‌کند در
https://www.mathworks.com/help/releases/R2022b/sldo/control-design-in-simulink.html?s_tid=CRUX_lftnav
و صفحهٔ برآورد پارامتر و حالت آغازین مدل که
createSimulator و setEstimatedValues و
sdo.getParameterFromModel و sdo.Experiment را در کار
نشان می‌دهد در
https://uk.mathworks.com/help/sldo/ug/estimate-model-parameters-and-initial-states-code.html
و صفحهٔ sdo.SimulationTest که createSimulator آزمایش
را سازندهٔ آن می‌داند در
https://www.mathworks.com/help/sldo/ref/sdo.simulationtest.html?s_tid=ta_help_results
قراردادها: createSimulator از آزمایش، پیکربندی
شبیه‌سازی (sdo.SimulationTest) می‌سازد؛
setEstimatedValues آزمایش را با مقادیر برآوردشدهٔ
پارامتر به‌روز می‌کند؛ sdo.getParameterFromModel
متغیر طراحی بهینه‌سازی را از مدل می‌گیرد؛
sdo.getStateFromModel حالت آغازین برآورد را از مدل
سیمولینک می‌گیرد؛ sdo.getValueFromModel مقدار متغیر
طراحی را از مدل می‌گیرد؛ sdo.setValueInModel مقدار
متغیر طراحی را در مدل می‌نشاند؛
sdo.getModelDependencies فهرست وابستگی‌های فایل و مسیر
مدل را می‌دهد؛ sdo.OptimizeOptions مجموعهٔ گزینه‌های
بهینه‌سازی برای sdo.optimize است.
سبد فازینگ گام ۹۴۳ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۴۳ ماند. هیچ مدلی
بازگردانده یا شبیه‌سازی نشد، هیچ نیاز طراحی‌ای
ارزیابی نشد، هیچ استقراری پیکربندی و هیچ دادهٔ
آزمایشی به‌روز نشد، هیچ فضای پارامتری ترکیب یا
دستکاری نشد، هیچ پیکربندی شبیه‌سازی ساخته و هیچ مقدار
برآوردشده‌ای نشانده نشد، هیچ متغیر یا حالت یا مقدار یا
وابستگی‌ای از مدل گرفته و هیچ مقداری در مدل نشانده و
هیچ مجموعهٔ گزینه‌ای ساخته نشد و هیچ موفقیتی جعل نشد:
Launched و Connected و
HasSimulinkDesignOptimizationEngineAccess همیشه
صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد از
خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۴۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل یا شیء یا فضای پارامتر مستند و Launched صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: restore میدان HasRestoredModel صفرِ
صادقانه و شمار واقعیِ ورودی NumRestoredModelSets و
نشاندن سازگاری را دارد؛ هیچ پیکربندی یا مدلی به حالت
پیشین برنمی‌گردد و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: evalRequirement میدان
HasEvaluatedRequirement صفرِ صادقانه و شمار واقعیِ
ورودی NumEvaluatedRequirementSets و نشاندن سازگاری را
دارد؛ هیچ نیاز طراحی‌ای ارزیابی نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: prepareToDeploy و updateIOData میدان
HasPreparedDeployment و HasUpdatedIOData صفرِ صادقانه
و شمار واقعیِ ورودی NumPreparedDeploymentSets و
NumUpdatedIODataSets و نشاندن سازگاری را دارند؛ هیچ
استقراری پیکربندی و هیچ دادهٔ آزمایشی به‌روز نمی‌شود
و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: combine میدان
HasCombinedParameterSpaces صفرِ صادقانه و شمار واقعیِ
ورودی NumCombinedParameterSpaceSets و نشاندن سازگاری
را دارد؛ هیچ فضای پارامتری ترکیب نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: removeParameter میدان
HasRemovedParameter صفرِ صادقانه و شمار واقعیِ ورودی
NumRemovedParameterSets و نشاندن سازگاری را دارد؛ هیچ
پارامتری از فضای پارامتر برداشته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: setDistribution و setValues میدان
HasSetDistribution و HasSetValues صفرِ صادقانه و شمار
واقعیِ ورودی NumSetDistributionSets و NumSetValueSets
و نشاندن سازگاری را دارند؛ هیچ توزیع یا مقدار شبکه‌ای
نشانده نمی‌شود و آرگومان شیء فضای پارامتر و پارامتر و
مقدار مستند گرفته نمی‌شود و Launched صفر ماند و سنجاق
ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۴۳ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ دو نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور Simulink
Design Optimization واقعی برقرار نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام هدف
و شمار رکورد می‌گیرند؛ پیکربندی شبیه‌سازی ساخته
نمی‌شود، مقدار برآوردشده نشانده نمی‌شود، متغیر و حالت
و مقدار و وابستگی از مدل گرفته نمی‌شود، مقداری در مدل
نشانده نمی‌شود و مجموعهٔ گزینه ساخته نمی‌شود)، ساختن
نام برگ شش نام نقطه‌دار sdo.* به‌جای نام کامل
نقطه‌دار، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind و
Mode و Engine و HasCompatSimulinkDesignOptimization و
NumCompatSettings و TotalNumModels و NumNameValuePairs
و HasSimulinkDesignOptimizationEngineAccess و
HasRestoredModel و NumRestoredModelSets و
HasEvaluatedRequirement و NumEvaluatedRequirementSets و
HasPreparedDeployment و NumPreparedDeploymentSets و
HasUpdatedIOData و NumUpdatedIODataSets و
HasCombinedParameterSpaces و
NumCombinedParameterSpaceSets و HasRemovedParameter و
NumRemovedParameterSets و HasSetDistribution و
NumSetDistributionSets و HasSetValues و
NumSetValueSets و TargetNameLength و
NumCreatedSimulatorSets و HasCreatedSimulator و
SimulatorSetsCreated و NumSetEstimatedValueSets و
HasSetEstimatedValues و EstimatedValueSetsSet و
NumFetchedParameterSets و HasFetchedParameters و
ParameterSetsFetched و NumFetchedStateSets و
HasFetchedStates و StateSetsFetched و
NumFetchedValueSets و HasFetchedValues و
ValueSetsFetched و NumSetValueInModelSets و
HasSetValueInModel و ValueInModelSetsSet و
NumFetchedDependencySets و HasFetchedDependencies و
DependencySetsFetched و NumOptimizeOptionSets و
HasCreatedOptimizeOptions و OptimizeOptionSetsCreated و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz943 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۴۳ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۴۶ و ۱۹۴۶ و
۲۹۴۶، در برابر مرجع تحلیلی مستقل سبد گام ۹۴۳ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۴۳: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat946: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، بازگرداندن مدل، ارزیابی نیاز،
استقرار و دادهٔ آزمایش، ترکیب فضا، برداشتن پارامتر،
آرگومان مستند، مانده و مرز موتور) و test_fuzz943: ۱۳
تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و
۱۶ سنجاق.
