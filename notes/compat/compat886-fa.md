# گام ۸۸۶ — سازگاری Predictive Maintenance Toolbox (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz883-fa.md در
ext_compat886.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از ماندهٔ چهارده‌نامی گام ۸۸۳ (findSimilar و
diagnosticFeatures و meanDifferenceModel و rpmtrack و
rainflow و pkurtosis و pentropy و modalfrf؛ غیبت هر
هشت نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۶۷۴۰ راستی‌آزمایی شد — در mr.py و PHASES-fa.md و
DOCS-fa.md نیز غایب‌اند و در ext/ فقط در فهرست ماندهٔ
docstring گام ۸۸۳ آمده‌اند — و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است) و ۸
override (هر ۸ نام گام ۸۸۳)؛ ثبت با glob خودکار
ext_compat* پس از ext_fuzz883، mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد. منابع رسمی نام‌های تازه
(خوانده‌شده در گام ۸۸۳): فهرست توابع Predictive
Maintenance Toolbox و صفحهٔ مدل‌های پیش‌بینی عمر مفید
باقی‌مانده در
https://se.mathworks.com/help/releases/R2022b/predmaint/predict-remaining-useful-life.html
و شاخص‌های وضعیت در خط فرمان در
https://www.mathworks.com/help/releases/R2023b/predmaint/identify-condition-indicators-at-the-command-line-1.html?s_tid=CRUX_lftnav
سبد فازینگ گام ۸۸۳ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۸۳ ماند. هیچ دادهٔ
ensembleای خوانده نشد، هیچ مدل شباهت یا تخریب یا
بقایی برازش نشد، هیچ عمر مفیدی برآورد نشد، هیچ عضو
مشابهی یافته نشد، هیچ ویژگی تشخیصی استخراج نشد، هیچ
سرعت چرخشی ردیابی نشد، هیچ چرخهٔ rainflow شمرده نشد،
هیچ کرتوزیس یا آنتروپی طیفی و هیچ پاسخ فرکانسی
مودالی محاسبه نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasRULEstimation همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام مدل و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۸۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء datastore یا مدل عمر مفید مستند و Launched صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: simulationEnsembleDatastore میدان
HasEnsembleData صفرِ صادقانه و شمار واقعیِ ورودی
NumEnsembleMembers و نشاندن سازگاری را دارد؛ دادهٔ
ensembleای خوانده نمی‌شود و Launched صفر ماند و سنجاق
ماند. D3 نیمه‌بسته: hashSimilarityModel و
pairwiseSimilarityModel میدان HasHashSimilarityModel
و HasPairwiseSimilarityModel صفرِ صادقانه و شمار
واقعیِ ورودی NumHashSimilarityModels و
NumPairwiseSimilarityModels و نشاندن سازگاری را
دارند؛ مدل شباهتی برازش نمی‌شود و Connected صفر ماند
و سنجاق ماند. D4 نیمه‌بسته: residualSimilarityModel
و exponentialDegradationModel میدان
HasResidualSimilarityModel و
HasExponentialDegradationModel صفرِ صادقانه و شمار
واقعیِ ورودی NumResidualSimilarityModels و
NumExponentialDegradationModels و نشاندن سازگاری را
دارند؛ مدلی برازش نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: linearDegradationModel میدان
HasLinearDegradationModel صفرِ صادقانه و شمار واقعیِ
ورودی NumLinearDegradationModels و نشاندن سازگاری را
دارد؛ مدل تخریبی برازش نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D6 نیمه‌بسته: covariateSurvivalModel و predictRUL
میدان HasCovariateSurvivalModel و HasRULPrediction
صفرِ صادقانه و شمار واقعیِ ورودی
NumCovariateSurvivalModels و NumRULPredictions و
نشاندن سازگاری را دارند؛ عمر مفیدی برآورد نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ دادهٔ
ensemble یا شیء مدل مستند را نمی‌گیرند و Launched صفر
ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ شش نام مستند دیگر
(reliabilitySurvivalModel و monotonicity و
prognosability و trendability و saveRULModelForCoder
و loadRULModelForCoder) در ماندهٔ برچسب‌خورده ماندند
و ساخته نشدند و هیچ برآورد عمر مفید واقعی‌ای
شبیه‌سازی نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
مدل و شمار رکورد می‌گیرند؛ داده‌ای خوانده نمی‌شود و
عضوی یافته نمی‌شود و ویژگی‌ای استخراج نمی‌شود و مدلی
برازش نمی‌شود و سرعتی ردیابی نمی‌شود و چرخه‌ای شمرده
نمی‌شود و کرتوزیس و آنتروپی و پاسخ فرکانسی محاسبه
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatModel و NumCompatSettings
و TotalNumModels و NumNameValuePairs و
HasRULEstimation و HasEnsembleData و
NumEnsembleMembers و HasHashSimilarityModel و
NumHashSimilarityModels و HasPairwiseSimilarityModel
و NumPairwiseSimilarityModels و
HasResidualSimilarityModel و
NumResidualSimilarityModels و
HasExponentialDegradationModel و
NumExponentialDegradationModels و
HasLinearDegradationModel و
NumLinearDegradationModels و
HasCovariateSurvivalModel و
NumCovariateSurvivalModels و HasRULPrediction و
NumRULPredictions و ModelNameLength و
NumSimilarMembers و HasSimilarMember و
SimilarMembersFound و NumDiagnosticFeatures و
HasDiagnosticFeature و DiagnosticFeaturesExtracted و
NumMeanDifferenceModels و HasMeanDifferenceModel و
MeanDifferenceModelsFitted و NumRpmTracks و
HasRpmTrack و RpmTracksComputed و NumRainflowCycles
و HasRainflowCycle و RainflowCyclesCounted و
NumPkurtosisValues و HasPkurtosisValue و
PkurtosisValuesComputed و NumPentropyValues و
HasPentropyValue و PentropyValuesComputed و
NumModalFrfs و HasModalFrf و ModalFrfsComputed و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz883 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۸۳ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۸۶ و ۱۸۸۶ و
۲۸۸۶، در برابر مرجع تحلیلی مستقل سبد گام ۸۸۳ و متن‌های
واقعی نوع و شیوه و موتور و شمارهای رجیستری سازگاری و
حساب واقعی نام‌های تازه و چک‌سام و صفرهای Launched و
Connected؛ بازاجرای سبد ۸۸۳: ۲۷۰ کیس و ۲۵٬۹۲۰ عنصر،
ناهمخوانی ۰.
نگهبان test_compat886: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، datastore ensemble، مدل‌های
شباهت، مدل مانده و نمایی، تخریب خطی، بقای هم‌متغیر و
پیش‌بینی عمر مفید، نحو مستند، مانده و مرز موتور) و
test_fuzz883: ۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو
۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
