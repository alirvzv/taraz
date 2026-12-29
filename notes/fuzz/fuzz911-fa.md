# گام ۹۱۱ — هستهٔ SoC Blockset (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای داده‌شده به ترتیب بازشمرده شدند و نخستین
نامزد، SoC Blockset، از آستانهٔ هشت گذشت: بازشماری
نام‌های سادهٔ مستند آن در صفحه‌های رسمی MathWorks —
صفحهٔ System on Chip، صفحهٔ Processor Software،
فهرست توابع SoC Blockset و یادداشت‌های انتشار —
پانزده نام ساده داد: socModelAnalyzer و
socFunctionAnalyzer و socAlgorithmAnalyzerReport و
socExportReferenceDesign و socTaskSchedulability و
socCreateModel و socModelBuilder و socSDCardImage و
socWriteSDCardImage و socHardwareUsage و socTaskTimes
و socHardwareBoard و socIPCore و socModelCreator و
soc_blockset_profile؛ پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۸۴۴ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ
این فایل دقیقاً ۸ است) و هر پانزده غایب بودند؛
اشاره‌های متنی پیشین به برخی نام‌ها در یادداشت‌های
نامزدی گام‌های قبلی، حضور در BUILTINS نیست. نوبت به
Spreadsheet Link با سیزده نام سادهٔ مستند غایب
(MLPutMatrix و MLPutVar و MLGetMatrix و MLGetVar و
MLPutRanges و MLEvalString و MLGetFigure و
MatlabRequest و MLAppendMatrix و MLOpen و MLClose و
MLDeleteMatrix و MLShowMatlabErrors) و Simulink
Design Optimization با پنج نام سادهٔ مستند که چهار
نامش غایب بود (setup حاضر و restore و evalRequirement
و prepareToDeploy و updateIOData غایب؛ بقیه نام‌های
نقطه‌دار sdo.*) و Motor Control Blockset با صفر نام
سادهٔ مستند (فقط بلوک) نرسید. این گام هشت نام هسته
را می‌سازد و هفت نام مستند دیگر غایب و در مانده است
و ساخته نشد: socWriteSDCardImage و socHardwareUsage
و socTaskTimes و socHardwareBoard و socIPCore و
socModelCreator و soc_blockset_profile. قرارداد هر
نام از مستندات رسمی MathWorks خوانده شد:
socModelAnalyzer شمار عملیات مدل Simulink را برآورد
می‌کند؛ socFunctionAnalyzer شمار عملیات تابع MATLAB
را برآورد می‌کند؛ socAlgorithmAnalyzerReport گزارش
تحلیل الگوریتم را باز می‌کند؛ socExportReferenceDesign
طرح مرجع سفارشی را برای HDL Workflow Advisor صادر
می‌کند؛ socTaskSchedulability زمان‌بندی‌پذیری مجموعهٔ
وظیفه‌ها را برای تخصیص هسته تعیین می‌کند؛
socCreateModel مدل اسکلتی SoC Blockset برای مجموعهٔ
وظیفه می‌سازد؛ socModelBuilder مدل SoC را روی
بردهای SoC و FPGA می‌سازد و بارگذاری و اجرا می‌کند؛
و socSDCardImage مسیر تصویر کارت SD را می‌دهد.
موتور واقعی نیست: هیچ مدلی تحلیل یا ساخته یا روی
بردی اجرا نمی‌شود، هیچ گزارش یا طرحی صادر نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است: هر نام
با دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند،
با Simulated یک. این مرز در D1 تا D8 ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛ mr.py
دست نخورد و وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ System on Chip در
https://Www.Mathworks.com/help/releases/R2023b/soc/system-on-chip-soc.html?s_tid=CRUX_lftnav
و صفحهٔ Processor Software در
https://www.mathworks.com/help/soc/processor-software.html
و فهرست توابع SoC Blockset در
https://au.mathworks.com/help/soc/referencelist.html
و یادداشت‌های انتشار در
https://nl.mathworks.com/help/soc/release-notes-R2021b.html?s_tid=answers_rc2-3_p6_undefined

فازینگ سه‌بذری (بذرهای ۹۱۱ و ۱۹۱۱ و ۲۹۱۱) در برابر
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

socModelAnalyzer، socFunctionAnalyzer، socAlgorithmAnalyzerReport، socExportReferenceDesign، socTaskSchedulability، socCreateModel، socModelBuilder، socSDCardImage.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۷): socWriteSDCardImage و socHardwareUsage و socTaskTimes و socHardwareBoard و socIPCore و socModelCreator و soc_blockset_profile.
از پیش حاضر (۰): هیچ‌یک از پانزده نام ساده حاضر نبود.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

socModelAnalyzers و socFunctionAnalyzers و socAlgorithmAnalyzerReports و socExportReferenceDesigns و socTaskSchedulabilitys و socCreateModels و SocModelAnalyzer و SocFunctionAnalyzer و SocAlgorithmAnalyzerReport و SocExportReferenceDesign و SocTaskSchedulability و SocCreateModel؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ مدل یا گزارش
  مستند برنمی‌گردد و Launched صفر است.
- D2: socModelAnalyzer و socFunctionAnalyzer فقط در
  رجیستری می‌نشینند و شمار عملیاتی برآورد نمی‌شود؛
  Launched صفر است.
- D3: socAlgorithmAnalyzerReport فقط در رجیستری
  می‌نشیند و گزارشی باز نمی‌شود؛ Connected صفر است.
- D4: socExportReferenceDesign فقط در رجیستری
  می‌نشیند و طرح مرجعی صادر نمی‌شود؛ Connected صفر
  است.
- D5: socTaskSchedulability فقط در رجیستری می‌نشیند
  و زمان‌بندی‌پذیری‌ای سنجیده نمی‌شود؛ Connected صفر
  است.
- D6: socCreateModel فقط در رجیستری می‌نشیند و مدل
  اسکلتی ساخته نمی‌شود؛ Launched صفر است.
- D7: socModelBuilder و socSDCardImage فقط در
  رجیستری می‌نشینند و چیزی روی برد ساخته یا اجرا
  نمی‌شود و مسیر تصویر کارت SD داده نمی‌شود؛
  Launched صفر است. توابع مستند آرگومان مدل و تابع و
  برد می‌گیرند، نه دو بُعد تحلیلی.
- D8 (مرز واقعی موتور): هفت نام مستند
  socWriteSDCardImage و socHardwareUsage و
  socTaskTimes و socHardwareBoard و socIPCore و
  socModelCreator و soc_blockset_profile ساخته نشدند
  و هیچ مدل SoC شبیه‌سازی نمی‌شود؛ Launched صفر است
  و صادقانه غایب‌اند.
