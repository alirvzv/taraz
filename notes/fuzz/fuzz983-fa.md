# گام ۹۸۳ — هستهٔ Hyperspectral Imaging Library (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای فهرست آغازین این گام پیش‌تر هسته شده
بودند — Simulink Real-Time گام ۷۹۸ و HDL Coder
گام ۶۷۸ و Fixed-Point Designer گام‌های ۴۹۴ و ۶۷۴ و
Simulink Coverage گام ۷۳۴ و Requirements Toolbox
گام ۸۱۰ و System Composer گام ۸۹۹ و Polyspace
گام ۷۸۶ و Embedded Coder گام ۸۰۲ و AUTOSAR
Blockset گام ۸۹۵ و Vehicle Network Toolbox گام
۵۵۸ و Instrument Control Toolbox گام ۶۸۶ (عنوان
یادداشت‌های notes/fuzz/ و notes/compat/). سه
نامزد تازه نیز صادقانه سنجیده و رد شدند: MATLAB
Support Package for Ryze Tello Drones با بیست‌ودو
نام سادهٔ مستند و تنها سه نام غایب (ryze و
ryzelist و ryzesetup؛ نوزده نام دیگر حاضرند)؛
Simulink Coder Support Package for BBC micro:bit
با نوزده نام سادهٔ مستند و تنها دو نام غایب
(microbit و clearLED؛ هفده نام دیگر حاضرند)؛ و
MATLAB Web App Server با دوازده نام مستند
خط‌تیره‌دار (webapps-*) و صفر نام سادهٔ قابل ثبت.
خانواده‌های هسته‌شده در notes/fuzz/ و
notes/compat/ نیز بررسی شدند تا تکرار نشود. پس
خانوادهٔ تازه‌ای از مستندات رسمی MathWorks
برگزیده شد: Hyperspectral Imaging Library for
Image Processing Toolbox (پردازش تصویر فراطیفی و
چندطیفی) که هرگز به‌عنوان هسته ساخته نشده بود و
در notes/ و PHASES-fa.md هیچ نشانی از
Hyperspectral و hypercube نیست؛ بازشماری صفحهٔ
مرجع رسمی آن شصت‌وچهار نام سادهٔ مستند یکتا داد:
خواندن و نوشتن نه نام (hypercube و imhypercube و
geohypercube و multicube و immulticube و
geomulticube و enviwrite و enviinfo و gather) و
گزینش ROI دو نام (assignData و cropData) و
گزینش و حذف و بازنمونه‌برداری باند سه نام
(selectBands و removeBands و resampleBands) و
تبدیل رنگ یک نام (colorize) و پردازش بلوکی یک
نام (apply) و پالایش دو نام (denoiseNGMeet و
sharpencnmf) و کالیبراسیون رادیومتریک سه نام
(dn2radiance و dn2reflectance و
radiance2Reflectance) و تصحیح جوی نه نام
(correctOOB و empiricalLine و fastInScene و
flatField و iarr و logResiduals و rrs و
subtractDarkPixel و sharc) و تصحیح طیفی دو نام
(smileMetric و reduceSmile) و کاهش بُعد سه نام
(hyperpca و hypermnf و inverseProjection) و
جداسازی طیفی پنج نام (ppi و fippi و nfindr و
countEndmembersHFC و estimateAbundanceLS) و
تطبیق طیفی و آشکارسازی چهارده نام
(readEcostressSig و resampleSignature و
removeContinuum و sam و sid و jmsam و sidsam و
ns3 و spectralMatch و detectTarget و anomalyRX و
spectralIndices و customSpectralIndex و ndvi) و
قطعه‌بندی دو نام (hyperslic و hyperseganchor) و
برچسب‌گذاری هشت نام ساده (groundTruthSpectralImage
و changeFilePaths و merge و selectLabelsByGroup و
selectLabelsByName و SpectralImageSource و
settingsDialog و run، با یک نام فضای‌نامی
hyperspectral.labeler.AutomationAlgorithm که ساده
نیست و شمرده نشد)؛ در مجموع شصت‌وچهار نام یکتا، و
پیش از ساخت در برابر mr.BUILTINS راستی‌آزمایی شد
(جمع کل هنگام بررسی ۷۱۳۰ بود و با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است):
شصت‌ویک نام غایب و سه نام از پیش حاضر (gather و
merge و run) بود، پس از آستانهٔ هشت گذشت. این گام
هشت نام غایب نخست را می‌سازد و پنجاه‌وسه نام سادهٔ
مستند غایب دیگر صادقانه مانده و ساخته‌نشده
می‌مانند (فهرست زیر)؛ نام‌های حاضر ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده
شد: hypercube دادهٔ فراطیفی می‌خواند؛ imhypercube
تصویر فراطیفی می‌خواند؛ geohypercube تصویر فراطیفی
با اطلاعات جغرافیایی می‌خواند؛ multicube دادهٔ
چندطیفی می‌خواند؛ immulticube تصویر چندطیفی
می‌خواند؛ geomulticube تصویر چندطیفی با اطلاعات
جغرافیایی می‌خواند؛ enviwrite دادهٔ فراطیفی را به
قالب ENVI می‌نویسد؛ enviinfo فرادادهٔ فایل سربرگ
ENVI را می‌خواند.
موتور واقعی نیست: هیچ فایل فراطیفی یا چندطیفی
خوانده نمی‌شود، هیچ مکعب داده‌ای ساخته نمی‌شود و
هیچ فایل ENVI نوشته یا سربرگی خوانده نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای
است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده
پنجاه‌وسه نام سادهٔ مستند غایب مانده است (فهرست
زیر) و نامزدهای ردشدهٔ این گام با شمارش ثبت‌اند تا
بازشماری روش‌ها در آینده اصلاحشان کند: Ryze Tello
با سه نام غایب و BBC micro:bit با دو نام غایب و
MATLAB Web App Server با صفر نام ساده.

فازینگ سه‌بذری (بذرهای ۹۸۳ و ۱۹۸۳ و ۲۹۸۳) در
اسکریپت fuzz/fuzz983_hyperspectral.py در برابر
مرجع مستقل اجرا شد: در هر کیس جفت‌بُعد تازه و بُعد
دوم تصادفی ساخته شد و هر هشت نام با کد نوع و بُعدها
و TotalParams و چک‌سام و شمارهای رجیستری سنجیده
شد؛ مرجع فرم بستهٔ مستقل پایتون خالص است و ماژول
ext را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد.

## نام‌های افزوده (۸)

hypercube, imhypercube, geohypercube, multicube, immulticube, geomulticube, enviwrite, enviinfo.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۵۳): assignData و cropData و selectBands و removeBands و resampleBands و colorize و apply و denoiseNGMeet و sharpencnmf و dn2radiance و dn2reflectance و radiance2Reflectance و correctOOB و empiricalLine و fastInScene و flatField و iarr و logResiduals و rrs و subtractDarkPixel و sharc و smileMetric و reduceSmile و hyperpca و hypermnf و inverseProjection و ppi و fippi و nfindr و countEndmembersHFC و estimateAbundanceLS و readEcostressSig و resampleSignature و removeContinuum و sam و sid و jmsam و sidsam و ns3 و spectralMatch و detectTarget و anomalyRX و spectralIndices و customSpectralIndex و ndvi و hyperslic و hyperseganchor و groundTruthSpectralImage و changeFilePaths و selectLabelsByGroup و selectLabelsByName و SpectralImageSource و settingsDialog.
از پیش حاضر (۳): gather و merge و run؛ ساخته نشدند.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در بررسی)

hypercubes و imhypercubes و geohypercubes و multicubes و immulticubes و geomulticubes و enviwrites و enviinfos و hypercubex و imhypercubex و geohypercubex و multicubex؛ غیبتشان در بررسی این گام پین شد.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ دادهٔ فراطیفی مستند خوانده نمی‌شود و Connected صفر است.
- D2: imhypercube فقط در رجیستری می‌نشیند و هیچ تصویر فراطیفی خوانده نمی‌شود؛ Connected صفر است.
- D3: geohypercube فقط در رجیستری می‌نشیند و هیچ تصویر فراطیفی جغرافیایی خوانده نمی‌شود؛ Connected صفر است.
- D4: multicube فقط در رجیستری می‌نشیند و هیچ دادهٔ چندطیفی خوانده نمی‌شود؛ Connected صفر است.
- D5: immulticube فقط در رجیستری می‌نشیند و هیچ تصویر چندطیفی خوانده نمی‌شود؛ Launched صفر است.
- D6: geomulticube فقط در رجیستری می‌نشیند و هیچ تصویر چندطیفی جغرافیایی خوانده نمی‌شود؛ توابع مستند مسیر فایل می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D7: enviwrite فقط در رجیستری می‌نشیند و هیچ فایل ENVI نوشته نمی‌شود؛ Launched صفر است.
- D8: (مرز واقعی موتور): enviinfo فقط در رجیستری می‌نشیند و هیچ سربرگ ENVI خوانده نمی‌شود، پنجاه‌وسه نام سادهٔ مستند غایب دیگر صادقانه مانده‌اند و هیچ کتابخانهٔ تصویربرداری فراطیفی واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
