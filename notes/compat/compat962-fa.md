# گام ۹۶۲ — سازگاری Visual Inspection (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz959-fa.md در
ext_compat962.py نیمه‌بسته شدند. از چهارده نام مستند
غایب ماندهٔ گام ۹۵۹، ۸ نام تازهٔ مستند رسمی MathWorks
گرفته شد (anomalyMap و percentileNormalizer و
anomalyMapOverlay و viewAnomalyDetectionResults و
anomalyThreshold و evaluateAnomalyDetection و
anomalyDetectionMetrics و uicaliper؛ غیبت هر هشت نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۷۰۴۴
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است و جمع پس از ساخت ۷۰۵۲
شد و شش نام مستند ماندهٔ دیگر همان خانواده —
fitangle و uitsquare و uifitangle و uifitcircle و
snap و showmatches — صادقانه غایب ماندند و ساخته
نشدند) و ۸ override (هر ۸ نام گام ۹۵۹)؛ ثبت با glob
خودکار ext_compat* پس از ext_fuzz959، mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد. منبع رسمی نام‌ها و
قراردادها (خوانده‌شده در این گام): فهرست نام‌های
مانده از notes/fuzz/fuzz959-fa.md و صفحه‌های رسمی
MathWorks «Getting Started with Anomaly Detection
Using Deep Learning» که anomalyThreshold و
evaluateAnomalyDetection و anomalyDetectionMetrics و
anomalyMapOverlay و viewAnomalyDetectionResults را
مستند می‌کند در
https://www.mathworks.com/help/releases/R2023a/vision/ug/getting-started-with-anomaly-detection-using-deep-learning.html
و صفحهٔ رسمی anomalyMap در
https://www.mathworks.com/help/releases/R2022b/vision/ref/fcddanomalydetector.anomalymap.html
و صفحهٔ رسمی percentileNormalizer در
https://de.mathworks.com/help/vision/ref/percentilenormalizer.html
و صفحهٔ رسمی anomalyThreshold در
https://www.mathworks.com/help/releases/R2022b/vision/ref/anomalythreshold.html
و صفحهٔ رسمی uicaliper در
https://in.mathworks.com:443/help/releases/R2026b/visual-inspection/ref/uicaliper.html
قراردادها: anomalyMap نقشهٔ امتیاز ناهنجاری
پیکسل‌به‌پیکسل را برای تصویر آزمون پیش‌بینی می‌کند؛
percentileNormalizer نرمال‌ساز صدکی نقشهٔ ناهنجاری را
از آمار صدکی تصویرهای نرمال می‌سازد؛
anomalyMapOverlay نقشهٔ امتیاز ناهنجاری را چون نقشهٔ
گرمایی بر تصویر می‌نشاند؛ viewAnomalyDetectionResults
شکل تعاملی نتیجه‌های طبقه‌بندی و نقشه‌های امتیاز
سراسر مجموعه داده را نمایش می‌دهد؛ anomalyThreshold
آستانهٔ بهینهٔ ناهنجاری را از امتیازها و برچسب‌ها
حساب می‌کند؛ evaluateAnomalyDetection کیفیت
نتیجه‌های آشکارسازی ناهنجاری را با سنجه‌هایی چون
ماتریس درهم‌ریختگی و دقت میانگین می‌سنجد؛
anomalyDetectionMetrics سنجه‌های ارزیابی را نگه
می‌دارد؛ uicaliper ابزار کولیس را بر شیء تصویر
می‌نشاند تا فاصله‌ها تعاملی سنجیده شوند.
سبد فازینگ گام ۹۵۹ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۵۹ ماند. هیچ شبکهٔ
یادگیری عمیقی ساخته یا آموزش داده نشد، هیچ
ناهنجاری‌ای آشکار نشد، هیچ فاصله یا دایره‌ای در
تصویری سنجیده نشد، هیچ مدل شکلی ساخته و هیچ نمونه‌ای
مکان‌یابی نشد، هیچ نقشه یا آستانه یا سنجه‌ای حساب و
هیچ شکل یا ابزار تعاملی‌ای گشوده نشد و هیچ موفقیتی
جعل نشد: Launched و Connected و
HasVisualInspectionAccess همیشه صفرند. هستهٔ واقعی
رجیستری سازگاری درحافظه است: نشاندن‌ها واقعاً در آن
ذخیره می‌شوند (Stored یک و NumCompatSettings شمار
همان جفت بُعد و TotalNumModels جمع NumModels اصلی و
آن شمار) و نام‌های تازه واقعاً روی ورودی حساب می‌شوند
(شمارهای طول نام هدف و رکورد از خود داده)، با
Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۵۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه آشکارساز ناهنجاری Student-Teacher مستند و
Connected صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: fastFlowAnomalyDetector میدان
HasCreatedFastFlowDetector صفرِ صادقانه و شمار واقعیِ
ورودی NumFastFlowSets و نشاندن سازگاری را دارد؛ هیچ
شبکهٔ FastFlow ساخته یا آموزش داده نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: patchCoreAnomalyDetector میدان
HasCreatedPatchCoreDetector صفرِ صادقانه و شمار
واقعیِ ورودی NumPatchCoreSets و نشاندن سازگاری را
دارد؛ هیچ شبکهٔ PatchCore ساخته یا آموزش داده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: fcddAnomalyDetector میدان
HasCreatedFcddDetector صفرِ صادقانه و شمار واقعیِ
ورودی NumFcddSets و نشاندن سازگاری را دارد؛ هیچ
شبکهٔ FCDD ساخته یا آموزش داده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: caliper میدان
HasMeasuredCaliperDistance صفرِ صادقانه و شمار
واقعیِ ورودی NumCaliperSets و نشاندن سازگاری را
دارد؛ هیچ فاصله‌ای در دادهٔ تصویر سنجیده نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: fitcircle میدان HasMeasuredFitCircle
صفرِ صادقانه و شمار واقعیِ ورودی NumFitCircleSets و
نشاندن سازگاری را دارد؛ هیچ دایره‌ای در تصویری
سنجیده نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: shapemodel میدان HasCreatedShapeModel
صفرِ صادقانه و شمار واقعیِ ورودی NumShapeModelSets و
نشاندن سازگاری را دارد؛ هیچ مدل شکل‌مبنایی برای
مکان‌یابی شیء ساخته نمی‌شود و آرگومان‌های مستند
تصویر و گزینه گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: matchshape میدان
HasMatchedShapeInstances صفرِ صادقانه و شمار واقعیِ
ورودی NumMatchShapeSets و نشاندن سازگاری را دارد و
هشت نام مستند ماندهٔ خانواده ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ شش نام مستند ماندهٔ دیگر صادقانه غایب
ماندند و هیچ موتور بازرسی بصری واقعی در کار نیست و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام هدف
و شمار رکورد می‌گیرند؛ هیچ نقشه یا آستانه یا سنجه‌ای
حساب و هیچ ابزار تعاملی‌ای گشوده نمی‌شود)، تفسیر
Dim1 در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasVisualInspectionAccess و
HasCreatedStudentTeacherDetector و NumStudentTeacherSets و
HasCreatedFastFlowDetector و NumFastFlowSets و
HasCreatedPatchCoreDetector و NumPatchCoreSets و
HasCreatedFcddDetector و NumFcddSets و
HasMeasuredCaliperDistance و NumCaliperSets و
HasMeasuredFitCircle و NumFitCircleSets و
HasCreatedShapeModel و NumShapeModelSets و
HasMatchedShapeInstances و NumMatchShapeSets و
TargetNameLength و NumAnomalyMapSets و
HasPredictedAnomalyMap و AnomalyMapSetsSet و
NumPercentileNormalizerSets و
HasCreatedPercentileNormalizer و
PercentileNormalizerSetsSet و NumAnomalyMapOverlaySets و
HasCreatedAnomalyMapOverlay و AnomalyMapOverlaySetsSet و
NumViewAnomalyResultsSets و
HasViewedAnomalyDetectionResults و
ViewAnomalyResultsSetsSet و NumAnomalyThresholdSets و
HasComputedAnomalyThreshold و AnomalyThresholdSetsSet و
NumEvaluateAnomalySets و HasEvaluatedAnomalyDetection و
EvaluateAnomalySetsSet و NumAnomalyMetricsSets و
HasCreatedAnomalyDetectionMetrics و
AnomalyMetricsSetsSet و NumUiCaliperSets و
HasCreatedUiCaliper و UiCaliperSetsSet و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz959 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۵۹ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۶۲ و ۱۹۶۲ و
۲۹۶۲، در برابر مرجع تحلیلی مستقل سبد گام ۹۵۹ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۵۹: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat962: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، ساخت شبکهٔ FastFlow، ساخت شبکهٔ
PatchCore، ساخت شبکهٔ FCDD، سنجش فاصله با کولیس،
سنجش دایره، ساخت مدل شکل، مانده و مرز موتور) و
test_fuzz959: ۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو
۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
