# گام ۸۳۳ — سازگاری Signal Integrity Toolbox (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz830-fa.md در
ext_compat833.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (هفت نام ماندهٔ گام ۸۳۰ یعنی
SignalIntegrityState و SignalIntegritySolutionSpace و
bathtub و makeWave و sndr و plotStateye و
plotAveragingResults، و نام هشتم مستند غایب
openSignalIntegrityKit، چون ماندهٔ گام ۸۳۰ فقط هفت نام
داشت؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۵۲۹ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است — هنگام بازاجرا ۶۵۳۷ بود؛
افزودهٔ این فایل دقیقاً ۸ است) و ۸ override (هر ۸ نام
گام ۸۳۰)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz830، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (خوانده‌شده ۲۰۲۶-۱۲-۲۸):
https://ch.mathworks.com/help/signal-integrity/
referencelist.html (فهرست Signal Integrity Toolbox و
شرح SignalIntegrityState و
SignalIntegritySolutionSpace و bathtub و makeWave و
sndr و plotStateye و plotAveragingResults)؛
https://jp.mathworks.com/help/signal-integrity/
referencelist.html?type=function&category=
serial-link-design&s_tid=CRUX_topnav (شیء حالت و فضای
جواب برگه و منحنی bathtub)؛
https://in.mathworks.com:443/help/releases/R2026b/
signal-integrity/signal-integrity-analysis.html
(تحلیل خط فرمان: tdr و sndr و makeWave و plotStateye
و plotAveragingResults)؛ و
https://www.mathworks.com/help/signal-integrity/ref/
opensignalintegritykit.html (openSignalIntegrityKit
کیت را دانلود و استخراج و در پوشهٔ پروژه باز می‌کند و
صورت بی‌آرگومان جدول کیت‌ها را برمی‌گرداند، از
R2021b).
سبد فازینگ گام ۸۳۰ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۳۰ ماند. هیچ پروژه
یا طراح پیوندی گشوده نشد، هیچ شبیه‌سازی SPICE یا
IBIS-AMI اجرا نگردید، هیچ فایل Touchstone خوانده نشد،
هیچ نموداری کشیده نشد و هیچ کیتی دانلود یا استخراج یا
باز نگردید و هیچ موفقیتی جعل نشد: Launched و
Connected همیشه صفرند. هستهٔ واقعی رجیستری سازگاری
درحافظه است: نشاندن‌ها واقعاً در آن ذخیره می‌شوند
(Stored یک و NumCompatSettings شمار همان جفت بُعد و
TotalNumModels جمع NumModels اصلی و آن شمار) و
bathtub و makeWave و sndr و plotStateye و
plotAveragingResults واقعاً روی ورودی حساب می‌شوند
(QFactor و BerApprox و NumSamples و MeanLevel و
SndrDb و EyeArea و AveragedSigma از خود داده)، با
Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۳۰ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء پروژه یا واسط یا برگه یا شبیه‌سازی یا موج یا
نتیجهٔ چشم و TDR مستند و Launched صفر ماند و سنجاق
ماند. D2 نیمه‌بسته: newSignalIntegrityProject میدان
HasProject صفرِ صادقانه و نشاندن در رجیستری سازگاری
را دارد؛ پروژهٔ پیوند سریال یا موازی ساخته نمی‌شود و
Launched صفر ماند و سنجاق ماند. D3 نیمه‌بسته:
SignalIntegrityProject و SignalIntegrityInterface و
SignalIntegritySheet میدان‌های HasProjectObject و
HasInterfaceObject و HasSheetObject صفرِ صادقانه و
نشاندن سازگاری را دارند؛ به دادهٔ پروژهٔ واقعی وصل
نیستند و Connected صفر ماند و سنجاق ماند. D4
نیمه‌بسته: SignalIntegritySimulation و
SignalIntegrityWaveform میدان‌های
HasSimulationObject و HasWaveformObject صفرِ صادقانه
و نشاندن سازگاری را دارند؛ جدول نتایج و موج واقعی
ندارند و Connected صفر ماند و سنجاق ماند. D5
نیمه‌بسته: estimateStateye میدان‌های
NumStepResponses و NumSamples واقعیِ ورودی و
HasStatisticalEye صفرِ صادقانه و نشاندن سازگاری را
دارد؛ چشم آماری از پاسخ‌های پله ساخته نمی‌شود و
Connected صفر ماند و سنجاق ماند. D6 نیمه‌بسته: tdr
میدان‌های NumPorts و NumSamples واقعیِ ورودی و
HasTouchstoneFile صفرِ صادقانه و نشاندن سازگاری را
دارد؛ پارامتر S یا فایل Touchstone خوانده نمی‌شود و
ناپیوستگی امپدانس مشخص نمی‌گردد و Connected صفر ماند
و سنجاق ماند. D7 نیمه‌بسته: هر ۸ نام میدان
NumNameValuePairs صفرِ صادقانه و نشاندن سازگاری را
دارند؛ سازنده‌های مستند نام پروژه و شیء والد و گزینهٔ
نام-مقدار نمی‌گیرند و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و bathtub و makeWave و sndr و plotStateye و
plotAveragingResults واقعاً روی داده حساب می‌شوند؛
هشت نام مستند دیگر (plotDataPattern و plotLPFR و
plotMPFR4 و plotSigmaNoise و plotVLik و
plotWaveResampled و plotInputs و validateWave) در
ماندهٔ برچسب‌خورده ماندند و ساخته نشدند و هیچ
شبیه‌سازی واقعی‌ای انجام نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (SignalIntegrityState و
SignalIntegritySolutionSpace فقط نام برگه و شمار
اختیاری می‌گیرند و شیء والد نمی‌گیرند؛ bathtub فقط
Sigma و Margin اسکالر می‌گیرد و BerApprox تقریب
تحلیلی گاوسی 0.5*erfc(Q/sqrt(2)) است نه منحنی مستند؛
makeWave فقط الگوی رشته‌ای ‎'0' و ‎'1' و
SamplesPerSymbol اختیاری می‌گیرد و موج برنمی‌گردد؛
sndr فقط توان سیگنال و توان نویز و اعوجاج می‌گیرد و
SndrDb ده برابر لگاریتم دهدهی نسبت آن‌هاست و شیء
مستند برنمی‌گردد؛ plotStateye فقط EyeHeight و
EyeWidth می‌گیرد و EyeArea حاصل‌ضرب آن‌هاست و
نموداری نیست؛ plotAveragingResults فقط NumAverages و
Sigma می‌گیرد و AveragedSigma برابر
Sigma/sqrt(NumAverages) است و نموداری نیست؛
openSignalIntegrityKit فقط نام کیت و پوشهٔ اختیاری
می‌گیرد و صورت بی‌آرگومان جدول کیت‌ها شبیه‌سازی نشد و
دانلود و استخراج و گشودنی نیست)، تفسیر Dim1 و Dim2
در estimateStateye و tdr به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasProject و HasProjectObject و
HasInterfaceObject و HasSheetObject و
HasSimulationObject و HasWaveformObject و
NumStepResponses و NumSamples و HasStatisticalEye و
NumPorts و HasTouchstoneFile و SheetNameLength و
StateIndex و HasStateObject و NumSolutions و
HasSolutionSpaceObject و Sigma و Margin و QFactor و
BerApprox و Plotted و NumSymbols و SamplesPerSymbol و
MeanLevel و HasWaveform و SignalPower و
NoiseDistortionPower و PowerRatio و SndrDb و
HasSndrObject و EyeHeight و EyeWidth و EyeArea و
AspectRatio و NumAverages و AveragedSigma و
VarianceReduction و KitNameLength و FolderLength و
Downloaded و Extracted و Opened و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz830 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۳۰ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۰٬۴۸۰ عنصر، ناهمخوانی ۰، سه بذر ۸۳۳
و ۱۸۳۳ و ۲۸۳۳، در برابر مرجع تحلیلی مستقل سبد گام
۸۳۰ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی bathtub و makeWave و
sndr و plotStateye و plotAveragingResults و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۳۰: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat833: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، پروژهٔ تازه، سلسله‌مراتب شیء،
شبیه‌سازی و موج، چشم آماری، TDR و Touchstone، نحو
نام-مقدار، مانده و مرز موتور) و test_fuzz830: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶
سنجاق.
