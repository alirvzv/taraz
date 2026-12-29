# گام ۹۱۵ — هستهٔ Spreadsheet Link (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

خانوادهٔ تازهٔ بعدی از نامزدهای ثبت‌شده در یادداشت
۹۱۱ برداشته شد: Spreadsheet Link با سیزده نام سادهٔ
مستند غایب شمرده شده بود — MLPutMatrix و MLPutVar و
MLGetMatrix و MLGetVar و MLPutRanges و MLEvalString و
MLGetFigure و MatlabRequest و MLAppendMatrix و MLOpen
و MLClose و MLDeleteMatrix و MLShowMatlabErrors؛ پیش
از ساخت غیبت هر سیزده نام در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۸۵۲ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است) و هر سیزده غایب بودند؛ اشاره‌های متنی پیشین
در یادداشت‌های نامزدی گام‌های قبلی، حضور در BUILTINS
نیست. این گام هشت نام هسته را می‌سازد و پنج نام
مستند دیگر غایب و در مانده است و ساخته نشد:
MLAppendMatrix و MLOpen و MLClose و MLDeleteMatrix و
MLShowMatlabErrors. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: MLPutMatrix دادهٔ ماتریس MATLAB
را در محدوده‌ای از کاربرگ Excel می‌نویسد؛ MLPutVar
متغیر MATLAB را به Excel می‌فرستد؛ MLGetMatrix دادهٔ
محدودهٔ کاربرگ را به‌صورت ماتریس MATLAB می‌خواند؛
MLGetVar متغیر را از Excel به MATLAB می‌آورد؛
MLPutRanges محدوده‌های داده را در کاربرگ می‌نویسد؛
MLEvalString رشتهٔ فرمان MATLAB را از Excel اجرا
می‌کند؛ MLGetFigure شکل MATLAB را در کاربرگ Excel
می‌نشاند؛ و MatlabRequest درخواست اجرای MATLAB را از
سوی Excel ثبت می‌کند. موتور واقعی نیست: هیچ اتصال
Excel واقعی برقرار نمی‌شود، هیچ داده‌ای خوانده یا
نوشته نمی‌شود، هیچ فرمانی اجرا و هیچ شکلی نشانده
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

نامزدهای بعدی ثبت‌شده در یادداشت ۹۱۱ که هنوز
نرسیده‌اند: Simulink Design Optimization با پنج نام
سادهٔ مستند که چهار نامش غایب است (setup حاضر و
restore و evalRequirement و prepareToDeploy و
updateIOData غایب؛ بقیه نام‌های نقطه‌دار sdo.*) و
Motor Control Blockset با صفر نام سادهٔ مستند (فقط
بلوک)؛ و مانده‌های SoC Blockset از گام ۹۱۱ (هفت نام
غایب: socWriteSDCardImage و socHardwareUsage و
socTaskTimes و socHardwareBoard و socIPCore و
socModelCreator و soc_blockset_profile) و مانده‌های
همین خانواده (پنج نام بالا) برای نیمهٔ بعدی.

فازینگ سه‌بذری (بذرهای ۹۱۵ و ۱۹۱۵ و ۲۹۱۵) در برابر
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

MLPutMatrix، MLPutVar، MLGetMatrix، MLGetVar، MLPutRanges، MLEvalString، MLGetFigure، MatlabRequest.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۵): MLAppendMatrix و MLOpen و MLClose و MLDeleteMatrix و MLShowMatlabErrors.
از پیش حاضر (۰): هیچ‌یک از سیزده نام ساده حاضر نبود.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

MLPutMatrixs و MLPutVars و MLGetMatrixs و MLGetVars و MLPutRangess و MLEvalStrings و mlPutMatrix و mlPutVar و mlGetMatrix و mlGetVar و mlPutRanges و mlEvalString؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ داده یا متغیر
  مستند برنمی‌گردد و Launched صفر است.
- D2: MLPutMatrix و MLPutVar فقط در رجیستری
  می‌نشینند و هیچ ماتریس یا متغیری در Excel نوشته
  نمی‌شود؛ Launched صفر است.
- D3: MLGetMatrix فقط در رجیستری می‌نشیند و هیچ
  داده‌ای از کاربرگ خوانده نمی‌شود؛ Connected صفر
  است.
- D4: MLGetVar فقط در رجیستری می‌نشیند و هیچ
  متغیری از Excel آورده نمی‌شود؛ Connected صفر است.
- D5: MLPutRanges فقط در رجیستری می‌نشیند و هیچ
  محدوده‌ای در کاربرگ نوشته نمی‌شود؛ Connected صفر
  است.
- D6: MLEvalString فقط در رجیستری می‌نشیند و هیچ
  رشتهٔ فرمانی اجرا نمی‌شود؛ Launched صفر است.
- D7: MLGetFigure و MatlabRequest فقط در رجیستری
  می‌نشینند و هیچ شکلی در کاربرگ نشانده نمی‌شود و
  هیچ درخواست اجرایی به Excel نمی‌رسد؛ Launched صفر
  است. توابع مستند نام متغیر و محدوده و رشتهٔ فرمان
  می‌گیرند، نه دو بُعد تحلیلی.
- D8 (مرز واقعی موتور): پنج نام مستند
  MLAppendMatrix و MLOpen و MLClose و MLDeleteMatrix
  و MLShowMatlabErrors ساخته نشدند و هیچ اتصال Excel
  واقعی برقرار نمی‌شود؛ Launched صفر است و صادقانه
  غایب‌اند.
