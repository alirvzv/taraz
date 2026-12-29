# گام ۸۲۵ — سازگاری Econometrics Toolbox (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz822-fa.md در
ext_compat825.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (mixsemiconjugateblm و msVAR و lagmatrix و
price2ret و ret2price و gctest و lmctest و
sampleroptions، از چهارده نام سادهٔ مستند ساخته‌نشدهٔ
کاتالوگ گام ۸۲۲؛ غیبت هر چهارده نام پیش از ساخت در
برابر mr.BUILTINS با جمع کل ۶۴۹۷ راستی‌آزمایی شد و جمع
با لاین‌های موازی در حرکت است — هنگام بازاجرا ۶۵۱۳ بود
و لاین موازی ext_fuzz826 نیز حاضر است؛ افزودهٔ این
فایل دقیقاً ۸ است) و ۸ override (هر ۸ نام گام ۸۲۲)؛
ثبت با glob خودکار ext_compat* پس از ext_fuzz822،
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد. منابع
رسمی نام‌های تازه (خوانده‌شده ۲۰۲۶-۱۲-۲۸):
https://in.mathworks.com/help/econ/msvar.html
(ترکیب مستند msVAR(mc,mdl) و ویژگی‌های NumStates و
NumSeries)؛ https://uk.mathworks.com/help/econ/
sampleroptions.html (پیش‌فرض Slice و مقادیر slice و
metropolis و hmc و Width مثبت و VerbosityLevel)؛
صفحهٔ gctest در mathworks.com (gctest(Y1,Y2) آزمون
علیت گرنجر بلوکی)؛ https://au.mathworks.com/help/
econ/specification-testing-1.html (lmctest آزمون
ایستایی Leybourne-McCabe و gctest)؛ یادداشت انتشار
Econometrics در mathworks.com (lagmatrix و price2ret
و ret2price)؛ و https://au.mathworks.com/help/econ/
empiricalblm.html (BetaDraws و Sigma2Draws).
سبد فازینگ گام ۸۲۲ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۲۲ ماند. هیچ
پارامتری برآورد نشد، هیچ آزمونی انجام نگردید و هیچ
پیش‌بینی و نمونه‌گیری پسینی گرفته نشد و هیچ موفقیتی
جعل نشد: Estimated و Forecasted همیشه صفرند. هستهٔ
واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها واقعاً
در آن ذخیره می‌شوند (Stored یک و NumCompatSettings
شمار همان جفت بُعد و TotalNumModels جمع NumModels
اصلی و آن شمار) و lagmatrix و price2ret و ret2price
واقعاً روی ورودی حساب می‌شوند (LagSum و ReturnSum و
FinalPrice از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۲۲ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و PriorKind متن واقعی
پیشین و شمارهای رجیستری سازگاری دارند؛ تک‌خروجی‌ها
همچنان ساختار رجیستری‌اند نه شیء مدل مستند با
ویژگی‌های نام‌دار و Estimated صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: varm میدان‌های NumSeries و P واقعیِ
ورودی و نشاندن در رجیستری سازگاری را دارد؛ برآورد
درست‌نمایی بیشینه با estimate انجام نمی‌شود و
Estimated صفر ماند و سنجاق ماند. D3 نیمه‌بسته:
bayesvarm و normalbvarm میدان‌های NumSeries و P و
PriorKind واقعی (Diffuse و NormalConjugate) و نشاندن
سازگاری را دارند؛ ابرپارامتر پیشین و نمونه‌گیری
پسینی ندارند و Estimated صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: سازنده‌های BLM میدان‌های NumPredictors
و BetaDim واقعیِ ورودی و PriorKind و نشاندن سازگاری
را دارند؛ ویژگی‌های پیشین Mu و V و A و B ندارند و
Estimated صفر ماند و سنجاق ماند. D5 نیمه‌بسته:
empiricalblm میدان‌های NumBetaDraws و
NumSigma2Draws صفرِ صادقانه و نشاندن سازگاری را
دارد؛ BetaDraws و Sigma2Draws مستند گرفته نمی‌شوند
و Estimated صفر ماند و سنجاق ماند. D6 نیمه‌بسته:
customblm میدان HasLogPDF صفرِ صادقانه و نشاندن
سازگاری را دارد و sampleroptions مستندِ نمونه‌گیر آن
ساخته شد؛ دسته‌تابع LogPDF گرفته نمی‌شود و Estimated
صفر ماند و سنجاق ماند. D7 نیمه‌بسته: هر ۸ نام میدان
NumForecasts صفرِ صادقانه و نشاندن سازگاری را دارند؛
هیچ پیش‌بینی و شبیه‌سازی با تابع‌های شیئی انجام
نمی‌شود و Forecasted صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و lagmatrix و price2ret و ret2price واقعاً روی داده
حساب می‌شوند؛ شش نام مستند دیگر (tsVAR و threshold و
recreg و i10test و jcontest و fitrepanel) در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ برآورد
واقعی‌ای انجام نمی‌شود و Estimated و Forecasted صفر
ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (mixsemiconjugateblm
با NumPredictors برابر الگوی BLMهای گام ۸۲۲ است؛
msVAR به‌جای ترکیب مستند msVAR(mc,mdl) سه اسکالر
NumStates و NumSeries و NumLags می‌گیرد؛ lagmatrix
فقط وقفهٔ اسکالر مثبت کوچک‌تر از شمار سطرها می‌گیرد
و ماتریس وقفه‌دار برنمی‌گردد؛ price2ret فقط بردار
قیمت و روش اختیاری Continuous و Periodic و Simple
می‌گیرد و بردار بازده برنمی‌گردد؛ ret2price فقط
بردار بازده و StartPrice و روش اختیاری می‌گیرد و
بردار قیمت برنمی‌گردد؛ gctest فقط دو بردار هم‌طول
می‌گیرد و آزمون و p-value ندارد؛ lmctest فقط یک
بردار می‌گیرد و آزمون ندارد؛ sampleroptions فقط
جفت‌های Sampler و Width و VerbosityLevel اسکالر را
می‌گیرد)، و میدان‌های شبیه‌سازی Message و Kind و
PriorKind و HasCompatModel و NumCompatSettings و
TotalNumModels و NumForecasts و NumBetaDraws و
NumSigma2Draws و HasLogPDF و LagSum و DataSum و
NumNaN و ReturnSum و FirstReturn و LastReturn و
FinalPrice و CauseMean و EffectMean و SeriesMean و
Tested و HasWidth و TotalParams نام‌های تازه. هیچ
معنای ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته
نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz822 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۲۲ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۵۸٬۱۴۰ عنصر، ناهمخوانی ۰، سه بذر ۸۲۵
و ۱۸۲۵ و ۲۸۲۵، در برابر مرجع تحلیلی مستقل سبد گام
۸۲۲ و متن‌های واقعی نوع و پیشین و شمارهای رجیستری
سازگاری و حساب واقعی وقفه و بازده و قیمت پایانی و
چک‌سام و صفرهای Estimated و Forecasted؛ بازاجرای سبد
۸۲۲: ۲۷۰ کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat825: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، برآورد VAR، پسین Bayesian VAR،
پیشین‌های BLM، نمونه‌های empiricalblm، دسته‌تابع
customblm، پیش‌بینی و شبیه‌سازی، مانده و مرز موتور)
و test_fuzz822: ۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر
دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
