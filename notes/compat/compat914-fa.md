# گام ۹۱۴ — سازگاری SoC Blockset (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz911-fa.md در
ext_compat914.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (هفت ماندهٔ گام ۹۱۱:
socWriteSDCardImage و socHardwareUsage و socTaskTimes و socHardwareBoard و socIPCore و socModelCreator و soc_blockset_profile،
به‌علاوهٔ socMemoryProfiler، نام مستند رسمی دیگر SoC
Blockset — بازیابی و نمایش دادهٔ کارایی حافظه؛ غیبت
هر هشت نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۶۸۵۲ راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است و شش نام مستند
socAXIManager و socFileReader و xilinxsoclib و socAXIMaster و zynqlib و xilinxsoc
صادقانه غایب ماندند و ساخته نشدند) و ۸ override (هر
۸ نام گام ۹۱۱)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz911، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌ها و قراردادها (خوانده‌شده در این
گام و گام ۹۱۱): فهرست توابع SoC Blockset در
https://au.mathworks.com/help/soc/referencelist.html
و صفحهٔ Processor Software در
https://www.mathworks.com/help/soc/processor-software.html
و socWriteSDCardImage در
https://se.mathworks.com/help/soc/ref/socwritesdcardimage.html
و socHardwareUsage در
https://uk.mathworks.com/help/soc/ref/sochardwareusage.html
و socModelCreator در
https://se.mathworks.com/help/soc/ref/socmodelcreator.html
و صفحهٔ Analyze Performance on Device در
https://www.mathworks.com/help/releases/R2021a/soc/analyze_performance_on_soc_device.html
قراردادها: socWriteSDCardImage فایل‌های تصویر کارت SD
ویژهٔ برد را در محل کارت SD میزبان می‌نویسد؛
socHardwareUsage آمار استفاده از هستهٔ پردازنده را از
اجرای ضبط‌شدهٔ Simulation Data Inspector تولید
می‌کند؛ socTaskTimes هیستوگرام مدت وظیفه‌ها را از
اجرای ضبط‌شده رسم می‌کند؛ socHardwareBoard اتصال به
برد سخت‌افزاری SoC است؛ socIPCore شیئی نمایندهٔ
هستهٔ IP در حال اجرا روی برد FPGA می‌سازد؛
socModelCreator ابزار ساخت مدل SoC بر پایهٔ طرح مرجع
برگزیده است؛ soc_blockset_profile پروفایل سامانه‌های
SoC Blockset است؛ socMemoryProfiler دادهٔ کارایی
حافظه را بازیابی و نمایش می‌دهد.
سبد فازینگ گام ۹۱۱ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۱۱ ماند. هیچ مدلی
تحلیل یا ساخته یا روی بردی اجرا نشد، هیچ گزارش یا
طرح مرجعی صادر نشد، هیچ تصویر کارت SD نوشته نشد،
هیچ آماری تولید یا هیستوگرامی رسم نشد و هیچ اتصال
بردی یا شیء هستهٔ IP یا پروفایلی ساخته نشد و هیچ
موفقیتی جعل نشد: Launched و Connected و HasSoCAccess
همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۱۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل یا گزارش مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: socModelAnalyzer و socFunctionAnalyzer
میدان HasModelOperationEstimate و HasFunctionOperationEstimate
صفرِ صادقانه و شمار واقعیِ ورودی
NumModelOperationEstimates و NumFunctionOperationEstimates
و نشاندن سازگاری را دارند؛ شمار عملیاتی برآورد
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: socAlgorithmAnalyzerReport میدان
HasOpenedAlgorithmReport صفرِ صادقانه و شمار واقعیِ
ورودی NumOpenedAlgorithmReports و نشاندن سازگاری را
دارد؛ گزارشی باز نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D4 نیمه‌بسته: socExportReferenceDesign میدان
HasExportedReferenceDesign صفرِ صادقانه و شمار
واقعیِ ورودی NumExportedReferenceDesigns و نشاندن
سازگاری را دارد؛ طرح مرجعی صادر نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: socTaskSchedulability میدان
HasTaskSchedulabilityResult صفرِ صادقانه و شمار
واقعیِ ورودی NumTaskSchedulabilityResults و نشاندن
سازگاری را دارد؛ زمان‌بندی‌پذیری‌ای سنجیده نمی‌شود
و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: socCreateModel میدان
HasCreatedSkeletonModel صفرِ صادقانه و شمار واقعیِ
ورودی NumCreatedSkeletonModels و نشاندن سازگاری را
دارد؛ مدل اسکلتی ساخته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D7 نیمه‌بسته: socModelBuilder و socSDCardImage
میدان HasBuiltBoardModel و HasSDCardImagePath صفرِ
صادقانه و شمار واقعیِ ورودی NumBuiltBoardModels و
NumSDCardImagePaths و نشاندن سازگاری را دارند و هر ۸
نام میدان NumNameValuePairs صفرِ صادقانه دارند؛ چیزی
روی برد ساخته یا اجرا نمی‌شود و مسیر تصویر کارت SD
داده نمی‌شود و آرگومان مدل و تابع و برد مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند (هفت ماندهٔ گام ۹۱۱ و
socMemoryProfiler) ساخته شد و نشاننده‌های تازه
واقعاً در رجیستری سازگاری می‌نشینند و روی داده حساب
می‌شوند؛ شش نام مستند socAXIManager و socFileReader
و xilinxsoclib و socAXIMaster و zynqlib و xilinxsoc
صادقانه غایب ماندند و هیچ مدل SoC شبیه‌سازی نمی‌شود
و Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ تصویر کارت SD نوشته
نمی‌شود و آمار استفاده تولید نمی‌شود و هیستوگرام رسم
نمی‌شود و اتصال برد گشوده نمی‌شود و شیء هستهٔ IP
ساخته نمی‌شود و مدل SoC ساخته نمی‌شود و پروفایل
بارگذاری نمی‌شود و دادهٔ کارایی حافظه بازیابی
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatSoC و NumCompatSettings و TotalNumModels و NumNameValuePairs و HasSoCAccess و HasModelOperationEstimate و NumModelOperationEstimates و HasFunctionOperationEstimate و NumFunctionOperationEstimates و HasOpenedAlgorithmReport و NumOpenedAlgorithmReports و HasExportedReferenceDesign و NumExportedReferenceDesigns و HasTaskSchedulabilityResult و NumTaskSchedulabilityResults و HasCreatedSkeletonModel و NumCreatedSkeletonModels و HasBuiltBoardModel و NumBuiltBoardModels و HasSDCardImagePath و NumSDCardImagePaths و TargetNameLength و NumWrittenSDCardImages و HasWrittenSDCardImage و SDCardImagesWritten و NumHardwareUsageReports و HasHardwareUsageReport و HardwareUsageReportsGenerated و NumTaskTimeHistograms و HasTaskTimeHistogram و TaskTimeHistogramsPlotted و NumHardwareBoardConnections و HasHardwareBoardConnection و HardwareBoardConnectionsOpened و NumIPCoreObjects و HasIPCoreObject و IPCoreObjectsCreated و NumCreatedSoCModels و HasCreatedSoCModel و SoCModelsCreated و NumSoCBlocksetProfiles و HasSoCBlocksetProfile و SoCBlocksetProfilesLoaded و NumMemoryProfiles و HasMemoryProfile و MemoryProfilesRetrieved و TotalParams نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر
هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz911 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۱۱ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۱۴ و ۱۹۱۴ و
۲۹۱۴، در برابر مرجع تحلیلی مستقل سبد گام ۹۱۱ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۱۱: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat914: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، برآورد شمار عملیات، گزارش
تحلیل، طرح مرجع، زمان‌بندی‌پذیری، ساخت مدل، اجرای
بردی، مانده و مرز موتور) و test_fuzz911: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و
۱۶ سنجاق.
