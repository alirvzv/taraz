# گام ۱۴۸۲ — عمق fitcox: مدل CoxModel روی موتور coxphfit

<!-- غلام: یادداشت هماهنگ‌کنندهٔ گام ۱۴۸۲؛ عددها از اجرای
خودم روی همین درخت‌اند. -->

**شکاف:** یادداشت گام ۱۴۸۱ عمق `fitcox` را نام برده بود.
پروب پیش از اصلاح روی درخت ۱۴۸۱: `fitcox(X,T)` با «تابع
تعریف‌نشده: fitcox» خطا می‌داد و `help fitcox` هم ناشناخته
بود، با این‌که موتور `coxphfit` در گام ۱۴۸۱ کامل شده بود.
پیکرهٔ ثابت روی همین درخت ۱۴۴/۱۴۴ بود.

**معناشناسی مستند:** صفحه‌های مرجع MathWorks برای `fitcox`
و `CoxModel` در ۲۰۲۷-۰۱-۰۱ خوانده شدند. `coxMdl =
fitcox(X,T)` با X ماتریس پیش‌بین عددی و T بردار زمان یا
ماتریس دو ستونهٔ `[start stop]`؛ گزینه‌ها `Baseline`
(پیش‌فرض `mean(X)` برای پیوسته و صفر برای دسته‌ای)،
`CategoricalPredictors` ‏(`'all'` یا شاخص ستون یا بردار
منطقی، با k-1 متغیر مجازی و سطح اول مرجع و نام‌هایی مثل
`X1_1`)، `Censoring`، `Frequency`، `OptimizationOptions`،
`PredictorNames` (پیش‌فرض `{'X1','X2',...}`)،
`Stratification` و `Beta0`. سطر NaN در X یا T یا فرکانس
یا طبقه‌بندی حذف می‌شود. ویژگی‌های مدل: `Coefficients`
(جدول Beta و SE و zStat و pValue)،
`CoefficientCovariance`، `Baseline`، `Hazard`،
`LikelihoodRatioTestP`، `LogLikelihood`،
`NumCoefficients`، `NumObservations`، `PredictorNames`،
`Residuals` (جدول CoxSnell و Deviance و Martingale و
Schoenfeld و ScaledSchoenfeld و Score و ScaledScore)،
`ResponseName` ‏(`'T'`)، `StandardError` و
`Stratification`. به‌علاوه `hazardratio(coxMdl,X)` برابر
`exp((X-Baseline)*Beta)` با گزینهٔ `Baseline` و
`coefci(coxMdl[,alpha])` بازهٔ والد.

**اصلاح — `ext/statistics/ext_compat_stats1482.py` تازه**
(`mr.py` دست نخورد؛ بیرونی‌ترین wrapper آمار است): برازش
به موتور گام ۱۴۸۱ از راه `call_named` سپرده می‌شود تا دو
ورودی هیچ‌وقت عددی از هم جدا نشوند؛ این فایل فقط
متغیرهای مجازی دسته‌ای، Baseline پیش‌فرض مستند، کدگذاری
طبقه‌ها و ساخت مدل و دو تابع همراه را دارد. شمار بیلتین
۷٬۴۷۲ به ۷٬۴۷۵ رسید (`fitcox` و `hazardratio` و
`coefci`) و سطح‌ها همگام شدند: README و README-public و
README-fa و index.html و llms.txt و benchmarks.json و
pyproject.toml.

**شاهد پس از اصلاح:** نگهبان
`tests/statistics/test_vertical1482.py` ‏۸ تست سبز با
اوراکل مستقل از مسیر پیاده‌سازی: مثال مستند Octave
(b برابر ‎[-1.0423; 3.3745]‎ و logl برابر ‎-7.6974‎ از
راه fitcox)، Baseline پیش‌فرض `mean(X)`، hazardratio
دستی و در نقطهٔ Baseline برابر یک، coefci با
z جدول‌شدهٔ ۱٫۹۵۹۹۶۴، هم‌ارزی دسته‌ای ۰/۱ با ستون
پیوستهٔ ۰/۱ و Baseline دسته‌ای صفر، فروپاشی تک‌طبقه به
برازش ساده و سطح‌های Stratification، هویت
CoxSnell+Martingale برابر نشانگر رویداد، و خطاهای
نام‌بردار. پیکرهٔ ثابت ۱۴۴/۱۴۴ و مسیرهای داغ سرعت دست
نخوردند (`mr.py` بی‌تغییر).

**ماندهٔ صادقانه:** متلب روی این ماشین نیست؛ فرم جدولی و
فرمولی ورودی، ویژگی‌های Formula و VariableInfo و p
فرض خطرات متناسب، `survival` و `plotSurvival` و
`linhyptest` و `discardResiduals`، hazardratio روی مدل
دسته‌ای یا طبقه‌بندی‌شده (این‌جا خطای نام‌بردار)، ویژگی
Baseline در مدل طبقه‌بندی‌شده (ردیف کلی؛ Hazard را
Baseline هر طبقهٔ موتور می‌سازد) و متن دقیق خطاها فرض
ثبت‌شده یا شکاف نام‌برده‌اند، نه واقعیت وریفای‌شده.

**شکاف بعدی:** بازسنجی پختگی هفتگی و عمق بعدی خانوادهٔ
بقا (`survival` روی CoxModel یا `coxph` رزیدوال) پس از
سنجش. پوش روزانه ممکن نیست: کلون remote ندارد و gh
احراز نشده است.
