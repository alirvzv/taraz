# گام ۹۸۶ — سازگاری Hyperspectral Imaging Library (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz983-fa.md در
ext_compat986.py نیمه‌بسته شدند. هشت نام مستند غایب
ماندهٔ گام ۹۸۳ گرفته شد (assignData و cropData و
selectBands و removeBands و resampleBands و colorize
و apply و denoiseNGMeet؛ غیبت هر هشت نام پیش از ساخت
در برابر mr.BUILTINS با جمع کل ۷۱۳۸ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است) و ۸ override (هر ۸ نام گام ۹۸۳)؛ ثبت
با glob خودکار ext_compat* پس از ext_fuzz983، mr.py
دست نخورد و وابستگی تازه‌ای افزوده نشد. از پنجاه‌وسه
ماندهٔ گام ۹۸۳ چهل‌وپنج نام سادهٔ مستند غایب دیگر
صادقانه مانده و ساخته‌نشده می‌مانند (sharpencnmf و
dn2radiance و dn2reflectance و radiance2Reflectance و
correctOOB و empiricalLine و fastInScene و flatField
و iarr و logResiduals و rrs و subtractDarkPixel و
sharc و smileMetric و reduceSmile و hyperpca و
hypermnf و inverseProjection و ppi و fippi و nfindr و
countEndmembersHFC و estimateAbundanceLS و
readEcostressSig و resampleSignature و
removeContinuum و sam و sid و jmsam و sidsam و ns3 و
spectralMatch و detectTarget و anomalyRX و
spectralIndices و customSpectralIndex و ndvi و
hyperslic و hyperseganchor و groundTruthSpectralImage
و changeFilePaths و selectLabelsByGroup و
selectLabelsByName و SpectralImageSource و
settingsDialog) و سه نام از پیش حاضر gather و merge
و run بازسازی نشدند. منبع رسمی نام‌ها و قراردادها
(خوانده‌شده در این گام): فهرست نام مانده از
notes/fuzz/fuzz983-fa.md و صفحهٔ رسمی MathWorks
«Hyperspectral Image Processing» که هر هشت نام تازه و
هر هشت نام override را مستند می‌کند در
https://se.mathworks.com/help/images/hyperspectral-image-processing.html
قراردادها: hypercube دادهٔ فراطیفی می‌خواند؛
imhypercube تصویر فراطیفی می‌خواند؛ geohypercube
تصویر فراطیفی با اطلاعات جغرافیایی می‌خواند؛
multicube دادهٔ چندطیفی می‌خواند؛ immulticube تصویر
چندطیفی می‌خواند؛ geomulticube تصویر چندطیفی با
اطلاعات جغرافیایی می‌خواند؛ enviwrite دادهٔ فراطیفی
را به قالب ENVI می‌نویسد؛ enviinfo فرادادهٔ فایل
سربرگ ENVI را می‌خواند؛ assignData دادهٔ تازه به
مکعب دادهٔ فراطیفی می‌نشاند؛ cropData ناحیه‌های مورد
علاقه را می‌بُرد؛ selectBands آگاهنده‌ترین باندها را
برمی‌گزیند؛ removeBands باندهای طیفی را از مکعب داده
حذف می‌کند؛ resampleBands باندها را به تفکیک یکنواخت
بازنمونه‌برداری می‌کند؛ colorize تصویر رنگی دادهٔ
فراطیفی را برآورد می‌کند؛ apply تابع را بر هر بلوک
تصویر طیفی اعمال می‌کند؛ denoiseNGMeet تصویر
فراطیفی را با روش non-local meets global نویززدایی
می‌کند.
سبد فازینگ گام ۹۸۳ عیناً حفظ شد و در بازاجرا ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد و
شمار آرگومان هر هشت override عین گام ۹۸۳ ماند. هیچ
فایل فراطیفی یا چندطیفی خوانده نشد، هیچ مکعب داده‌ای
ساخته نشد، هیچ فایل ENVI نوشته یا سربرگی خوانده نشد
و هیچ داده‌ای نشانده یا بریده و هیچ باندی گزیده یا
حذف یا بازنمونه‌برداری و هیچ تصویر رنگی برآورد و هیچ
تابعی بر بلوک اعمال و هیچ نویززدایی انجام نشد و هیچ
موفقیتی جعل نشد: Launched و Connected و
HasHyperspectralAccess همیشه صفرند. هستهٔ واقعی
رجیستری سازگاری درحافظه است: نشاندن‌ها واقعاً در آن
ذخیره می‌شوند (Stored یک و NumCompatSettings شمار
همان جفت بُعد و TotalNumModels جمع NumModels اصلی و
آن شمار) و نام‌های تازه واقعاً روی ورودی حساب
می‌شوند (شمارهای طول نام هدف و رکورد از خود داده)،
با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۸۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه دادهٔ فراطیفی خوانده‌شدهٔ مستند و Connected صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: imhypercube میدان
HasReadHyperspectralImage صفرِ صادقانه و شمار واقعیِ
ورودی NumImhypercubeSets و نشاندن سازگاری را دارد؛
هیچ تصویر فراطیفی خوانده نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D3 نیمه‌بسته: geohypercube میدان
HasReadGeospatialHyperspectralImage صفرِ صادقانه و
شمار واقعیِ ورودی NumGeohypercubeSets و نشاندن
سازگاری را دارد؛ هیچ تصویر فراطیفی جغرافیایی خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: multicube میدان
HasReadMultispectralData صفرِ صادقانه و شمار واقعیِ
ورودی NumMulticubeSets و نشاندن سازگاری را دارد؛
هیچ دادهٔ چندطیفی خوانده نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D5 نیمه‌بسته: immulticube میدان
HasReadMultispectralImage صفرِ صادقانه و شمار واقعیِ
ورودی NumImmulticubeSets و نشاندن سازگاری را دارد؛
هیچ تصویر چندطیفی خوانده نمی‌شود و Launched صفر ماند
و سنجاق ماند.
D6 نیمه‌بسته: geomulticube میدان
HasReadGeospatialMultispectralImage صفرِ صادقانه و
شمار واقعیِ ورودی NumGeomulticubeSets و نشاندن
سازگاری را دارد؛ هیچ تصویر چندطیفی جغرافیایی خوانده
نمی‌شود و آرگومان مستند مسیر فایل گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: enviwrite میدان HasWrittenEnviFile
صفرِ صادقانه و شمار واقعیِ ورودی NumEnviwriteSets و
نشاندن سازگاری را دارد؛ هیچ فایل ENVI نوشته نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: enviinfo میدان HasReadEnviHeader
صفرِ صادقانه و شمار واقعیِ ورودی NumEnviinfoSets و
نشاندن سازگاری را دارد و هشت نام مستند تازهٔ خانواده
ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ چهل‌وپنج
نام سادهٔ مستند غایب دیگر صادقانه مانده‌اند و سه نام
از پیش حاضر بازسازی نشدند و هیچ کتابخانهٔ
تصویربرداری فراطیفی واقعی در کار نیست و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ هیچ نشاندن داده و برش و
گزینش و حذف و بازنمونه‌برداری باند و برآورد رنگ و
اعمال بلوکی و نویززدایی انجام نمی‌شود)، تفسیر Dim1
در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasHyperspectralAccess و HasReadHyperspectralData و
NumHypercubeSets و HasReadHyperspectralImage و
NumImhypercubeSets و
HasReadGeospatialHyperspectralImage و
NumGeohypercubeSets و HasReadMultispectralData و
NumMulticubeSets و HasReadMultispectralImage و
NumImmulticubeSets و
HasReadGeospatialMultispectralImage و
NumGeomulticubeSets و HasWrittenEnviFile و
NumEnviwriteSets و HasReadEnviHeader و
NumEnviinfoSets و TargetNameLength و
NumAssignDataSets و HasAssignedData و
AssignDataSetsSet و NumCropDataSets و HasCroppedData
و CropDataSetsSet و NumSelectBandsSets و
HasSelectedBands و SelectBandsSetsSet و
NumRemoveBandsSets و HasRemovedBands و
RemoveBandsSetsSet و NumResampleBandsSets و
HasResampledBands و ResampleBandsSetsSet و
NumColorizeSets و HasColorized و ColorizeSetsSet و
NumApplySets و HasAppliedFunction و ApplySetsSet و
NumDenoiseNGMeetSets و HasDenoisedNGMeet و
DenoiseNGMeetSetsSet و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

اسکریپت فازینگ گام ۹۸۳ نیز پس از این overrideها
بازاجرا شد و سبز ماند (۲۷۰ کیس و ۲۵٬۹۲۰ عنصر و
ناهمخوانی ۰) و هیچ پینی برداشته نشد، چون هیچ‌یک
موفقیت غیرمنتظره نداد و صفرهای صادقانهٔ گام ۹۸۳
دست‌نخورده ماندند. فازینگ خود گام: ۱۸۰ کیس و
۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۸۶ و ۱۹۸۶ و
۲۹۸۶، در برابر مرجع تحلیلی مستقل سبد گام ۹۸۳ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۸۳: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat986: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، خواندن تصویر فراطیفی، خواندن
تصویر فراطیفی جغرافیایی، خواندن دادهٔ چندطیفی،
خواندن تصویر چندطیفی، خواندن تصویر چندطیفی
جغرافیایی، نوشتن ENVI، مانده و مرز موتور).
