# گام ۸۸۳ — هستهٔ Predictive Maintenance Toolbox (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای ماندهٔ فهرست fuzz867 به ترتیب سنجیده شدند و
شش نامزد نخست صادقانه رد شدند، چون هیچ‌یک به آستانهٔ
هشت نام سادهٔ مستند غایب نرسید: Apple iOS Sensors
دوازده نام سادهٔ مستند رسمی دارد (mobiledev و
mobiledevlist و accellog و angvellog و magfieldlog و
orientlog و poslog و discardlogs و readMobileSensorData
و readAudio و camera و snapshot) که هر دوازده از پیش
حاضرند (هستهٔ Android Sensors گام ۸۶۷ و سازگاری
گام ۸۷۰)، پس شمار غایبش صفر است؛ LEGO MINDSTORMS NXT
مرجع تابع سادهٔ رسمی MathWorks ندارد و پشتیبانی آن
Simulinkی است (جعبه‌ابزار RWTH شخص ثالث است)، پس
شمارش صفر است؛ Arduino Hardware هسته‌اش از پیش ساخته
شده و هر سیزده نام بررسی‌شده‌اش (arduino و
configurePin و writeDigitalPin و readDigitalPin و
writePWMVoltage و readVoltage و writePWMDutyCycle و
scanI2CBus و device و servo و ultrasonic و
readTemperature و readHumidity) حاضر است، پس شمار
غایبش صفر است؛ ARM Cortex-A نام سادهٔ مستند ندارد و
تنها دو نام فضای‌نامی codertarget.arm_cortex_a.runQemu
و codertarget.arm_cortex_a.stopQemu را دارد، پس شمار
ساده‌اش صفر است؛ Altera SoC تنها یک نام سادهٔ مستند
دارد (alterasoclib) و بقیه بلوک Simulink است، پس
شمار غایبش یک است؛ و Xilinx Zynq تنها یک نام سادهٔ
ویژه دارد (zynqlib) و بقیهٔ نام‌هایش از SoC Blockset
و HDL Coder عمومی‌اند، پس شمار غایب ویژه‌اش یک است.
نامزد بعدی، Predictive Maintenance Toolbox، در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید، پس
نامزدهای بعدی (Trading Toolbox و OPC Toolbox و
Simulink Desktop Real-Time و Phased Array System
Toolbox، هر چهار صفرذکر) لازم نشدند و به پس از این
گام موکول ماندند. بازشماری نام‌های مستند رسمی
MathWorks چهل‌وچهار نام ساده داد و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۷۳۲ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است): بیست‌ودو نام غایب بودند و
بیست‌ودو نام از پیش حاضر بودند. این گام هشت نام هسته
را می‌سازد و چهارده نام مستند دیگر غایب و در مانده
است و ساخته نشد: findSimilar و diagnosticFeatures و
meanDifferenceModel و rpmtrack و rainflow و pkurtosis
و pentropy و modalfrf و reliabilitySurvivalModel و
monotonicity و prognosability و trendability و
saveRULModelForCoder و loadRULModelForCoder. قرارداد
هر نام از مستندات رسمی MathWorks خوانده شد:
simulationEnsembleDatastore دادهٔ ensemble شبیه‌سازی
را برای مدیریت و پردازش نگه می‌دارد؛
hashSimilarityModel مدل شباهت ویژگی هش‌شده برای
برآورد عمر مفید باقی‌مانده است؛ pairwiseSimilarityModel
مدل شباهت زوجی برای برآورد عمر مفید باقی‌مانده است؛
residualSimilarityModel مدل شباهت مانده برای برآورد
عمر مفید باقی‌مانده است؛ exponentialDegradationModel
مدل تخریب نمایی برای برآورد عمر مفید باقی‌مانده است؛
linearDegradationModel مدل تخریب خطی برای برآورد عمر
مفید باقی‌مانده است؛ covariateSurvivalModel مدل بقای
مخاطرهٔ متناسب برای برآورد عمر مفید باقی‌مانده است؛ و
predictRUL عمر مفید باقی‌ماندهٔ یک جزء آزمایشی را
برآورد می‌کند. موتور واقعی نیست: هیچ دادهٔ ensembleای
خوانده نمی‌شود، هیچ مدلی برازش نمی‌شود، هیچ عمر مفیدی
پیش‌بینی نمی‌شود و Launched و Connected همیشه صفرند و
هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py
است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ گردآوری دادهٔ حسگر در
https://in.mathworks.com/help/matlabmobile/sensor-data-collection.html
و مدل‌های پیش‌بینی عمر مفید باقی‌مانده در
https://se.mathworks.com/help/releases/R2022b/predmaint/predict-remaining-useful-life.html
و predictRUL در
https://www.mathworks.com/help/releases/R2021b/predmaint/ref/lineardegradationmodel.predictrul.html
و شاخص‌های وضعیت در خط فرمان در
https://www.mathworks.com/help/releases/R2023b/predmaint/identify-condition-indicators-at-the-command-line-1.html?s_tid=CRUX_lftnav
و مدل‌سازی Altera SoC در
https://Se.mathworks.com/help/ecoder/modeling-alterasoc.html
و فهرست توابع SoC Blockset در
https://au.mathworks.com/help/soc/referencelist.html
و آغاز کار ARM Cortex-A در
https://in.mathworks.com/help/ecoder/armcortexa/ug/getting-started-with-arm-cortex-a-support-package.html

فازینگ سه‌بذری (بذرهای ۸۸۳ و ۱۸۸۳ و ۲۸۸۳) در برابر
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

simulationEnsembleDatastore، hashSimilarityModel،
pairwiseSimilarityModel، residualSimilarityModel،
exponentialDegradationModel، linearDegradationModel،
covariateSurvivalModel، predictRUL.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱۴): findSimilar و
diagnosticFeatures و meanDifferenceModel و rpmtrack و
rainflow و pkurtosis و pentropy و modalfrf و
reliabilitySurvivalModel و monotonicity و
prognosability و trendability و saveRULModelForCoder و
loadRULModelForCoder.
از پیش حاضر (۲۲): fileEnsembleDatastore و tsa و
tsadifference و tsaregular و tsaresidual و ordertrack
و envspectrum و orderspectrum و bearingFaultBands و
gearMeshFaultBands و faultBands و faultBandMetrics و
gearConditionMetrics و phaseSpaceReconstruction و
lyapunovExponent و approximateEntropy و
correlationDimension و tachorpm و spectralKurtosis و
spectralEntropy و compare و fit.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

simulationEnsembleDatastores و hashSimilarityModels و
pairwiseSimilarityModels و residualSimilarityModels و
exponentialDegradationModels و linearDegradationModels
و covariateSurvivalModels و predictRULs و
SimulationEnsembleDatastore و HashSimilarityModel و
PredictRUL و predictRul؛ غیبتشان در تست نگهبان پین
شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء datastore یا
  مدل عمر مفید مستند برنمی‌گردد و Launched صفر است.
- D2: simulationEnsembleDatastore فقط در رجیستری
  می‌نشیند و دادهٔ ensembleای خوانده نمی‌شود؛
  Launched صفر است.
- D3: hashSimilarityModel و pairwiseSimilarityModel
  فقط در رجیستری می‌نشینند و مدل شباهتی برازش
  نمی‌شود؛ Connected صفر است.
- D4: residualSimilarityModel و
  exponentialDegradationModel فقط در رجیستری می‌نشینند
  و مدلی برازش نمی‌شود؛ Connected صفر است.
- D5: linearDegradationModel فقط در رجیستری می‌نشیند
  و مدل تخریبی برازش نمی‌شود؛ Connected صفر است.
- D6: covariateSurvivalModel و predictRUL فقط در
  رجیستری می‌نشینند و عمر مفیدی برآورد نمی‌شود؛
  Connected صفر است.
- D7: توابع مستند دادهٔ ensemble یا شیء مدل می‌گیرند،
  نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): چهارده نام مستند findSimilar
  و diagnosticFeatures و meanDifferenceModel و
  rpmtrack و rainflow و pkurtosis و pentropy و
  modalfrf و reliabilitySurvivalModel و monotonicity و
  prognosability و trendability و saveRULModelForCoder
  و loadRULModelForCoder ساخته نشدند و هیچ برآورد عمر
  مفیدی شبیه‌سازی نمی‌شود؛ Launched صفر است و صادقانه
  غایب‌اند.
