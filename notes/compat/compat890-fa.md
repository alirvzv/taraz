# گام ۸۹۰ — سازگاری Phased Array System Toolbox (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz887-fa.md در
ext_compat890.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از ماندهٔ هشت‌نامی گام ۸۸۷ (stokes و rotpat
و polellip و polratio و polloss و polsignature و
local2globalcoord و global2localcoord؛ غیبت هر هشت
نام پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۷۵۶
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است و جمع پس از آن ۶۷۶۴ شد
و از ماندهٔ گام ۸۸۷ نامی نماند) و ۸ override (هر ۸
نام گام ۸۸۷)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz887، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (خوانده‌شده در گام ۸۸۷):
ردهٔ آنتن و میکروفون و مبدل سونار در
https://www.mathworks.com/help/releases/R2023a/phased/antenna-and-microphone-elements.html
و صفحهٔ stokes در
https://wwW.mathworks.com/help/phased/ref/stokes.html
و صفحهٔ local2globalcoord در
https://se.mathworks.com/help/phased/ref/local2globalcoord.html
سبد فازینگ گام ۸۸۷ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۸۷ ماند. هیچ سیگنال
یا الگوی تابش یا میدان قطبیده‌ای پردازش نشد، هیچ
تابع ابهام یا بردار هدایت داپلری محاسبه نشد، هیچ
الگویی تبدیل یا چرخانده نشد، هیچ پارامتر استوکس یا
بیضی یا نسبت یا تلفات یا امضای قطبشی محاسبه نشد، هیچ
مختصاتی تبدیل نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasArrayProcessing همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام آرایه و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۸۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه اندازهٔ تابع ابهام یا الگوی تابش یا بردار هدایت
مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: ambgfun و pambgfun میدان
HasAmbiguityFunction و HasPeriodicAmbiguityFunction
صفرِ صادقانه و شمار واقعیِ ورودی
NumAmbiguityFunctions و NumPeriodicAmbiguityFunctions
و نشاندن سازگاری را دارند؛ تابع ابهامی محاسبه نمی‌شود
و Launched صفر ماند و سنجاق ماند. D3 نیمه‌بسته:
azel2uvpat و uv2azelpat میدان HasAzElToUvPattern و
HasUvToAzElPattern صفرِ صادقانه و شمار واقعیِ ورودی
NumAzElToUvPatterns و NumUvToAzElPatterns و نشاندن
سازگاری را دارند؛ الگوی تابشی تبدیل نمی‌شود و
Connected صفر ماند و سنجاق ماند. D4 نیمه‌بسته:
azelcut2pat میدان HasAzElCutPattern صفرِ صادقانه و
شمار واقعیِ ورودی NumAzElCutPatterns و نشاندن
سازگاری را دارد؛ الگوی سه‌بعدی از برش‌ها ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: circpol2pol و pol2circpol میدان
HasCircularToLinearPolarization و
HasLinearToCircularPolarization صفرِ صادقانه و شمار
واقعیِ ورودی NumCircularToLinearPolarizations و
NumLinearToCircularPolarizations و نشاندن سازگاری را
دارند؛ نمایش میدان قطبیده‌ای تبدیل نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: dopsteeringvec میدان
HasDopplerSteeringVector صفرِ صادقانه و شمار واقعیِ
ورودی NumDopplerSteeringVectors و نشاندن سازگاری را
دارد؛ بردار هدایت داپلری محاسبه نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs صفرِ
صادقانه و نشاندن سازگاری را دارند؛ سیگنال یا الگوی
تابش یا میدان مستند را نمی‌گیرند و Launched صفر ماند
و سنجاق ماند.
D8 نیمه‌بسته: هر هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ از ماندهٔ گام ۸۸۷ نامی
نماند و هیچ پردازش آرایه‌ای واقعی‌ای شبیه‌سازی
نمی‌شود و Launched و Connected صفر ماندند و سنجاق
ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
آرایه و شمار رکورد می‌گیرند؛ پارامتر استوکسی محاسبه
نمی‌شود و الگویی چرخانده نمی‌شود و بیضی و نسبت و
تلفات و امضای قطبشی محاسبه نمی‌شود و مختصاتی تبدیل
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatModel و NumCompatSettings
و TotalNumModels و NumNameValuePairs و
HasArrayProcessing و HasAmbiguityFunction و
NumAmbiguityFunctions و HasPeriodicAmbiguityFunction
و NumPeriodicAmbiguityFunctions و HasAzElToUvPattern
و NumAzElToUvPatterns و HasUvToAzElPattern و
NumUvToAzElPatterns و HasAzElCutPattern و
NumAzElCutPatterns و HasCircularToLinearPolarization
و NumCircularToLinearPolarizations و
HasLinearToCircularPolarization و
NumLinearToCircularPolarizations و
HasDopplerSteeringVector و NumDopplerSteeringVectors
و ArrayNameLength و NumStokesVectors و
HasStokesVector و StokesVectorsComputed و
NumRotatedPatterns و HasRotatedPattern و
PatternsRotated و NumPolarizationEllipses و
HasPolarizationEllipse و
PolarizationEllipsesComputed و NumPolarizationRatios
و HasPolarizationRatio و PolarizationRatiosComputed
و NumPolarizationLosses و HasPolarizationLoss و
PolarizationLossesComputed و
NumPolarizationSignatures و HasPolarizationSignature
و PolarizationSignaturesComputed و
NumLocalToGlobalCoords و HasLocalToGlobalCoord و
LocalToGlobalCoordsConverted و NumGlobalToLocalCoords
و HasGlobalToLocalCoord و GlobalToLocalCoordsConverted
و TotalParams نام‌های تازه. هیچ معنای ساختگی
تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت
نیمه‌بسته‌اند.

هیچ پین test_fuzz887 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۸۷ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۹۰ و ۱۸۹۰ و
۲۸۹۰، در برابر مرجع تحلیلی مستقل سبد گام ۸۸۷ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۸۸۷: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat890: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، تابع ابهام، تبدیل الگو، ساخت
از برش‌ها، قطبش، بردار هدایت داپلر، نحو مستند، مانده
و مرز موتور) و test_fuzz887: ۱۳ تست (۵ سبز و ۸
سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
