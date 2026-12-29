# گام ۹۲۲ — سازگاری Deep Learning HDL Toolbox (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz919-fa.md در
ext_compat922.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از مانده‌های گام ۹۱۹
(loadInfoFromPlugin و saveBitstreamInfoFile و
getStatusRegisterList و readStatusRegister و
getExpectedPaddedInputData و getUnpaddedOutputData و
buildCalibrationBitstream و
deployCalibrationBitstream؛ غیبت هر هشت نام پیش از ساخت
در برابر mr.BUILTINS با جمع کل ۶۸۸۴ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است و سیزده نام مستند دیگر ماندهٔ گام ۹۱۹ —
optimizeConfigurationForNetwork و getModuleProperty و
setModuleProperty و openCustomLayerModel و
registerCustomLayer و verifyCustomLayerModel و
prepareNetwork و calibrate و validate و
getInt8ToSingleConversionExponent و
getSingleToInt8ConversionExponent و resetState و
predictAndUpdateState — صادقانه غایب ماندند و ساخته
نشدند) و ۸ override (هر ۸ نام گام ۹۱۹)؛ ثبت با glob
خودکار ext_compat* پس از ext_fuzz919، mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد. منابع رسمی نام‌ها و
قراردادها (خوانده‌شده در این گام): فهرست یکپارچه‌سازی
سامانهٔ هستهٔ IP در
https://in.mathworks.com/help/deep-learning-hdl/system-integration.html
و getExpectedPaddedInputData در
https://www.mathworks.com/help/releases/R2023b/deep-learning-hdl/ref/dlhdl.processor.getexpectedpaddedinputdata.html
و یادداشت‌های انتشار در
https://www.mathworks.com/help/releases/r2025a/pdf_doc/deep-learning-hdl/rn.pdf
قراردادها: loadInfoFromPlugin اطلاعات بیت‌استریم را با
فایل‌های افزونهٔ برد و طراحی مرجع بارگذاری و به‌روز
می‌کند؛ saveBitstreamInfoFile فایل MAT بیت‌استریم را
با اطلاعات شیء بیت‌استریم به‌روز می‌کند؛
getStatusRegisterList نام و شرح رجیسترهای وضعیت
اشکال‌زدایی را می‌گیرد؛ readStatusRegister رجیسترهای
وضعیت اشکال‌زدایی را می‌خواند؛
getExpectedPaddedInputData دادهٔ ورودی هستهٔ IP
پردازندهٔ یادگیری عمیق را پد می‌کند؛
getUnpaddedOutputData پد دادهٔ خروجی همان هسته را
برمی‌دارد؛ buildCalibrationBitstream بیت‌استریم
کالیبراسیون ویژهٔ برد را می‌سازد؛
deployCalibrationBitstream بیت‌استریم کالیبراسیون را
مستقر و دادهٔ کالیبراسیون برد را می‌گیرد.
سبد فازینگ گام ۹۱۹ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۱۹ ماند. هیچ شبکه‌ای
کوانتیزه یا روی FPGA مستقر نشد، هیچ اتصال SSH یا
بیت‌استریمی در کار نیست، هیچ فعال‌سازی یا برآوردی از
سخت‌افزار خوانده نشد و هیچ موفقیتی جعل نشد: Launched
و Connected و HasFPGAAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۱۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شبکه یا گزینهٔ مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: dlquantizer و dlquantizationOptions
میدان HasQuantizedNetwork و
HasCreatedQuantizationOptions صفرِ صادقانه و شمار
واقعیِ ورودی NumQuantizedNetworks و
NumQuantizationOptionSets و نشاندن سازگاری را دارند؛
شبکه‌ای کوانتیزه نمی‌شود و Launched صفر ماند و سنجاق
ماند.
D3 نیمه‌بسته: deploy میدان HasDeployedNetwork
صفرِ صادقانه و شمار واقعیِ ورودی NumDeployedNetworks
و نشاندن سازگاری را دارد؛ شبکه‌ای روی برد FPGA
مستقر نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: activations میدان
HasRetrievedActivations صفرِ صادقانه و شمار واقعیِ
ورودی NumRetrievedActivations و نشاندن سازگاری را
دارد؛ نتیجهٔ لایهٔ میانی خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: validateConnection میدان
HasValidatedConnection صفرِ صادقانه و شمار واقعیِ
ورودی NumValidatedConnections و نشاندن سازگاری را
دارد؛ اتصال SSH یا بیت‌استریمی راستی‌آزمایی نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: getBuildInfo میدان
HasRetrievedBuildInfo صفرِ صادقانه و شمار واقعیِ
ورودی NumRetrievedBuildInfos و نشاندن سازگاری را
دارد؛ بهره‌برداری منبعی از بیت‌استریم خوانده نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: estimatePerformance و
estimateResources میدان HasEstimatedPerformance و
HasEstimatedResources صفرِ صادقانه و شمار واقعیِ
ورودی NumPerformanceEstimates و NumResourceEstimates
و نشاندن سازگاری را دارند و هر ۸ نام میدان
NumNameValuePairs صفرِ صادقانه دارند؛ تأخیر یا منبعی
برآورد نمی‌شود و آرگومان شیء گردش‌کار و شبکه و
پیکربندی مستند گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ماندهٔ گام ۹۱۹ ساخته شد
و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ سیزده نام مستند
دیگر صادقانه غایب ماندند و هیچ استقرار FPGA واقعی
برقرار نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ اطلاعات افزونه‌ای بارگذاری
نمی‌شود و فایل MATی نوشته نمی‌شود و رجیستری خوانده
نمی‌شود و داده‌ای پد یا بی‌پد نمی‌شود و بیت‌استریم
کالیبراسیونی ساخته یا مستقر نمی‌شود)، تفسیر Dim1 در
هر هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatDeepLearningHDL و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasFPGAAccess و
HasQuantizedNetwork و NumQuantizedNetworks و
HasCreatedQuantizationOptions و
NumQuantizationOptionSets و HasDeployedNetwork و
NumDeployedNetworks و HasRetrievedActivations و
NumRetrievedActivations و HasValidatedConnection و
NumValidatedConnections و HasRetrievedBuildInfo و
NumRetrievedBuildInfos و HasEstimatedPerformance و
NumPerformanceEstimates و HasEstimatedResources و
NumResourceEstimates و TargetNameLength و
NumLoadedPluginInfos و HasLoadedPluginInfo و
PluginInfosLoaded و NumSavedBitstreamInfoFiles و
HasSavedBitstreamInfoFile و BitstreamInfoFilesSaved و
NumStatusRegisterLists و HasStatusRegisterList و
StatusRegisterListsRetrieved و NumReadStatusRegisters
و HasReadStatusRegister و StatusRegistersRead و
NumPaddedInputData و HasPaddedInputData و
InputDataPadded و NumUnpaddedOutputData و
HasUnpaddedOutputData و OutputDataUnpadded و
NumBuiltCalibrationBitstreams و
HasBuiltCalibrationBitstream و
CalibrationBitstreamsBuilt و
NumDeployedCalibrationBitstreams و
HasDeployedCalibrationBitstream و
CalibrationBitstreamsDeployed و TotalParams نام‌های
تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz919 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۱۹ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۲۲ و ۱۹۲۲ و
۲۹۲۲، در برابر مرجع تحلیلی مستقل سبد گام ۹۱۹ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۱۹: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat922: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، کوانتیزاسیون، استقرار،
فعال‌سازی، راستی‌آزمایی اتصال، اطلاعات ساخت، برآورد،
مانده و مرز موتور) و test_fuzz919: ۱۳ تست (۵ سبز و ۸
سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
