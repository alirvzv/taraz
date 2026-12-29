# گام ۹۳۸ — سازگاری GPU Coder (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz935-fa.md در
ext_compat938.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از خانوادهٔ GPU Coder
(gpuPerformanceAnalyzer و gpuprofile و
freeUnusedMemory — سه ماندهٔ گام ۹۳۵ — و gpucoderSetup
و checkGpuInstall و gpuConfig و DeepLearningConfig و
loadDeepLearningNetwork — پنج نام مستند دیگر همان
خانواده؛ چهار نام آخر در مستندات رسمی به صورت
coder.checkGpuInstall و coder.gpuConfig و
coder.DeepLearningConfig و
coder.loadDeepLearningNetwork آمده‌اند و این‌جا نام برگ
آن‌ها ساخته شد، چنان‌که در گام‌های پیشین روش مستند
شیء ساخته می‌شد؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۹۵۶ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و جمع پس از ساخت ۶۹۶۴ شد و دو نام مستند دیگر
همان خانواده — gpuEnvConfig از coder.gpuEnvConfig و
CuDNNConfig از coder.CuDNNConfig — صادقانه غایب
ماندند و ساخته نشدند) و ۸ override (هر ۸ نام گام
۹۳۵)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz935، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منبع‌های رسمی نام‌ها و قراردادها (خوانده‌شده در
این گام): صفحهٔ gpuPerformanceAnalyzer در
https://in.mathworks.com/help/gpucoder/ref/gpuperformanceanalyzer.html
و صفحهٔ پروفایل توابع MEX ساخته‌شده که gpuprofile را
مستند می‌کند در
https://au.mathworks.com/help/gpucoder/ug/profile-generated-cuda-mex-functions-using-performance-analyzer.html
و صفحهٔ مدیر حافظهٔ GPU که freeUnusedMemory را مستند
می‌کند در
https://la.mathworks.com/help/gpucoder/ug/gpu-memory-allocation-and-minimization.html
و صفحهٔ gpucoderSetup در
https://au.mathworks.com/help/gpucoder/ref/gpucodersetup-app.html
و صفحهٔ coder.checkGpuInstall در
https://uk.mathworks.com/help/gpucoder/ref/coder.checkgpuinstall.html
و فهرست توابع GPU Coder که coder.gpuConfig و
coder.DeepLearningConfig و
coder.loadDeepLearningNetwork را مستند می‌کند در
https://WWW.mathworks.com/help/gpucoder/referencelist.html?type=function
قراردادها: gpuPerformanceAnalyzer کد GPU ساخته‌شده را
برای تابع ورودی می‌سازد و کارایی‌اش را با پروفایل
اجرا تحلیل می‌کند؛ gpuprofile پروفایلر GPU را برای
توابع MEX ساخته‌شده روشن و خاموش و گزارشش را باز
می‌کند؛ freeUnusedMemory حافظهٔ رزروشدهٔ مدیر حافظهٔ
مشترک GPU را آزاد می‌کند؛ gpucoderSetup برنامهٔ بررسی
و تنظیم محیط ساخت کد GPU را باز می‌کند؛
coder.checkGpuInstall محیط ساخت کد GPU را راستی‌آزمایی
می‌کند؛ coder.gpuConfig پیکربندی ساخت کد GPU
می‌سازد؛ coder.DeepLearningConfig پیکربندی ساخت کد
یادگیری عمیق می‌سازد؛ coder.loadDeepLearningNetwork
مدل شبکهٔ یادگیری عمیق را بار می‌کند.
سبد فازینگ گام ۹۳۵ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۳۵ ماند. هیچ کد C
یا C++ یا CUDA ساخته نشد، هیچ برنامه‌ای باز نشد، هیچ
حافظهٔ GPU پرسیده یا پروفایل یا آزاد نشد، هیچ شیء
نیم‌دقت یا کرنل یا شبکه یا پیکربندی‌ای ساخته یا بار
یا تحلیل نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasGpuCoderEngineAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۳۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه کد یا برنامه یا شیء مستند و Launched صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: codegen میدان HasGeneratedCode صفرِ
صادقانه و شمار واقعیِ ورودی NumGeneratedCodeSets و
نشاندن سازگاری را دارد؛ کد C یا C++ از کد متلب ساخته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: gpucoder و cudaMemoryManager میدان
HasOpenedGpuCoderApp و HasQueriedGpuMemory صفرِ
صادقانه و شمار واقعیِ ورودی NumOpenedGpuCoderAppSets
و NumQueriedGpuMemorySets و نشاندن سازگاری را دارند؛
برنامه‌ای باز و مصرف حافظهٔ GPU پرسیده نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: half میدان HasBuiltHalfObjects صفرِ
صادقانه و شمار واقعیِ ورودی NumBuiltHalfObjectSets و
نشاندن سازگاری را دارد؛ شیء عددی نیم‌دقت ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: selectdata میدان
HasSelectedDataSlices صفرِ صادقانه و شمار واقعیِ
ورودی NumSelectedDataSliceSets و نشاندن سازگاری را
دارد؛ برش آرایه‌ای گزیده و کد CUDA ساخته نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: stencilfun میدان
HasGeneratedStencilCode صفرِ صادقانه و شمار واقعیِ
ورودی NumGeneratedStencilCodeSets و نشاندن سازگاری را
دارد؛ کد CUDA برای توابع استنسیل ساخته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: analyzeNetworkForCodegen و cnncodegen
میدان HasAnalyzedNetworks و HasGeneratedCnnCode صفرِ
صادقانه و شمار واقعیِ ورودی NumAnalyzedNetworkSets و
NumGeneratedCnnCodeSets و نشاندن سازگاری را دارند؛
شبکهٔ یادگیری عمیقی تحلیل و برای آن کد ساخته نمی‌شود
و آرگومان کد و شبکه و آرایهٔ مستند گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۳۵ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ دو نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور GPU Coder
یا CUDA واقعی برقرار نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ کارایی تحلیل و پروفایل
گرفته نمی‌شود، حافظه‌ای آزاد نمی‌شود، برنامهٔ تنظیم
باز نمی‌شود، محیطی بررسی نمی‌شود و پیکربندی یا
شبکه‌ای ساخته یا بار نمی‌شود)، ساختن نام برگ چهار نام
نقطه‌دار coder.* به‌جای نام کامل نقطه‌دار، تفسیر Dim1
در هر هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatGpuCoder و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasGpuCoderEngineAccess و HasGeneratedCode و
NumGeneratedCodeSets و HasOpenedGpuCoderApp و
NumOpenedGpuCoderAppSets و HasQueriedGpuMemory و
NumQueriedGpuMemorySets و HasBuiltHalfObjects و
NumBuiltHalfObjectSets و HasSelectedDataSlices و
NumSelectedDataSliceSets و HasGeneratedStencilCode و
NumGeneratedStencilCodeSets و HasAnalyzedNetworks و
NumAnalyzedNetworkSets و HasGeneratedCnnCode و
NumGeneratedCnnCodeSets و TargetNameLength و
NumAnalyzedPerformanceSets و HasAnalyzedPerformance و
PerformanceSetsAnalyzed و NumProfiledGpuSets و
HasProfiledGpu و GpuSetsProfiled و NumFreedMemorySets
و HasFreedUnusedMemory و MemorySetsFreed و
NumSetupAppSets و HasOpenedSetupApp و
SetupAppSetsOpened و NumCheckedInstallSets و
HasCheckedGpuInstall و InstallSetsChecked و
NumCreatedGpuConfigs و HasCreatedGpuConfig و
GpuConfigsCreated و NumCreatedDeepLearningConfigs و
HasCreatedDeepLearningConfig و
DeepLearningConfigsCreated و NumLoadedNetworks و
HasLoadedDeepLearningNetwork و NetworksLoaded و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz935 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۳۵ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۳۸ و ۱۹۳۸ و
۲۹۳۸، در برابر مرجع تحلیلی مستقل سبد گام ۹۳۵ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۳۵: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat938: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، ساخت کد، برنامه و حافظه، شیء
نیم‌دقت، گزینش برش، کد استنسیل، آرگومان مستند،
مانده و مرز موتور) و test_fuzz935: ۱۳ تست (۵ سبز و ۸
سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
