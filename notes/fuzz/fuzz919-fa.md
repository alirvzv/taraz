# گام ۹۱۹ — هستهٔ Deep Learning HDL Toolbox (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای صف گام ۹۱۵ به ترتیب بازشمرده شدند و
کنار رفتند: Simulink Design Optimization با پنج نام
سادهٔ مستند که چهار نامش غایب است (setup حاضر و
restore و evalRequirement و prepareToDeploy و
updateIOData غایب؛ بقیه sdo.* نقطه‌دار)؛ Motor
Control Blockset با صفر نام سادهٔ مستند (فقط بلوک)؛
GPU Coder با هشت نام سادهٔ مستند و هر هشت غایب
(codegen و gpucoder و cudaMemoryManager و half و
selectdata و stencilfun و analyzeNetworkForCodegen و
cnncodegen) که از آستانهٔ هشت نمی‌گذرد و مانده‌ای
نمی‌گذارد؛ Simulink Check با یک نام سادهٔ مستند
غایب (modeladvisor؛ بقیه Advisor.* و ModelAdvisor.*
نقطه‌دار)؛ Simulink Test با هشت نام سادهٔ روشی
مستند که هفت نامش غایب و simulate حاضر است
(loadSystem و createTemporaryFolder و
createSimulationInput و assumeSignalsMatch و
assertSignalsMatch و fatalAssertSignalsMatch و
verifySignalsMatch غایب)؛ و Vision HDL Toolbox با
چهار نام سادهٔ مستند غایب (pixelcontrolstruct و
pixelcontrolsignals و getparamfromfrm2pix و
visionhdllib؛ بقیه visionhdl.* نقطه‌دار و بلوک).
نامزد بعدی، Deep Learning HDL Toolbox، هرگز
به‌عنوان هسته ساخته نشده بود (در گام ۸۵۱ نقطه‌دار و
بلوکی رد شده بود) و بازشماری نام‌های سادهٔ مستند آن
در صفحه‌های رسمی MathWorks — استقرار شبکه روی FPGA،
سفارشی‌سازی پردازندهٔ یادگیری عمیق، کوانتیزاسیون
INT8 و یکپارچه‌سازی سامانهٔ هستهٔ IP — سی‌وسه نام
داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۸۶۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): بیست‌ونه نام غایب و چهار نام از پیش حاضر
بودند (compile و predict و release و quantize)، پس
از آستانهٔ هشت گذشت و برداشت پیشین «نقطه‌دار و
بلوکی» با این بازشماری روش‌ها اصلاح شد. این گام
هشت نام هسته را می‌سازد و بیست‌ویک نام مستند دیگر
غایب و در مانده است و ساخته نشد: loadInfoFromPlugin
و saveBitstreamInfoFile و getStatusRegisterList و
readStatusRegister و getExpectedPaddedInputData و
getUnpaddedOutputData و buildCalibrationBitstream و
deployCalibrationBitstream و
optimizeConfigurationForNetwork و getModuleProperty و
setModuleProperty و openCustomLayerModel و
registerCustomLayer و verifyCustomLayerModel و
prepareNetwork و calibrate و validate و
getInt8ToSingleConversionExponent و
getSingleToInt8ConversionExponent و resetState و
predictAndUpdateState. قرارداد هر نام از مستندات
رسمی MathWorks خوانده شد: dlquantizer شبکهٔ
یادگیری عمیق آموزش‌دیده را به نوع دادهٔ صحیح
هشت‌بیتی مقیاس‌شده کوانتیزه می‌کند؛
dlquantizationOptions گزینه‌های کوانتیزاسیون شبکهٔ
آموزش‌دیده را می‌سازد؛ deploy شبکهٔ عصبی مشخص را
روی برد FPGA مقصد مستقر می‌کند؛ activations نتیجهٔ
لایه‌های میانی شبکهٔ مستقرشده را می‌گیرد؛
validateConnection اتصال SSH و بیت‌استریم
مستقرشده را راستی‌آزمایی می‌کند؛ getBuildInfo
بهره‌برداری منابع بیت‌استریم را می‌گیرد؛
estimatePerformance تأخیر لایه‌به‌لایهٔ شبکه را
برآورد می‌کند؛ و estimateResources منابع لازم
پیکربندی بیت‌استریم سفارشی را برمی‌گرداند. موتور
واقعی نیست: هیچ شبکه‌ای کوانتیزه یا روی FPGA مستقر
نمی‌شود، هیچ اتصال SSH یا بیت‌استریمی در کار نیست،
هیچ فعال‌سازی یا برآوردی از سخت‌افزار خوانده
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری
این فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

نامزدهای بعدی برای گام‌های بعد: مانده‌های همین
خانواده (بیست‌ویک نام بالا) برای نیمهٔ بعدی؛ و
نامزدهای ردشدهٔ این گام با شمارشان ثبت‌اند تا
بازشماری روش‌ها در آینده اصلاحشان کند: GPU Coder با
هشت نام سادهٔ غایب و Simulink Test با هفت نام غایب
نزدیک‌ترین‌ها به آستانه‌اند.

فازینگ سه‌بذری (بذرهای ۹۱۹ و ۱۹۱۹ و ۲۹۱۹) در برابر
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

dlquantizer، dlquantizationOptions، deploy، activations، validateConnection، getBuildInfo، estimatePerformance، estimateResources.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۲۱): loadInfoFromPlugin و saveBitstreamInfoFile و getStatusRegisterList و readStatusRegister و getExpectedPaddedInputData و getUnpaddedOutputData و buildCalibrationBitstream و deployCalibrationBitstream و optimizeConfigurationForNetwork و getModuleProperty و setModuleProperty و openCustomLayerModel و registerCustomLayer و verifyCustomLayerModel و prepareNetwork و calibrate و validate و getInt8ToSingleConversionExponent و getSingleToInt8ConversionExponent و resetState و predictAndUpdateState.
از پیش حاضر (۴): compile و predict و release و quantize.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

dlquantizers و dlquantizationOptionss و deploys و activationss و validateConnections و getBuildInfos و estimatePerformances و estimateResourcess و dlQuantizer و deployy و validateconnection و getbuildinfo؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شبکه یا گزینهٔ
  مستند برنمی‌گردد و Launched صفر است.
- D2: dlquantizer و dlquantizationOptions فقط در
  رجیستری می‌نشینند و هیچ شبکه‌ای کوانتیزه نمی‌شود؛
  Launched صفر است.
- D3: deploy فقط در رجیستری می‌نشیند و هیچ شبکه‌ای
  روی برد FPGA مستقر نمی‌شود؛ Connected صفر است.
- D4: activations فقط در رجیستری می‌نشیند و هیچ
  نتیجهٔ لایهٔ میانی خوانده نمی‌شود؛ Connected صفر
  است.
- D5: validateConnection فقط در رجیستری می‌نشیند و
  هیچ اتصال SSH یا بیت‌استریمی راستی‌آزمایی نمی‌شود؛
  Connected صفر است.
- D6: getBuildInfo فقط در رجیستری می‌نشیند و هیچ
  بهره‌برداری منبعی از بیت‌استریم خوانده نمی‌شود؛
  Launched صفر است.
- D7: estimatePerformance و estimateResources فقط
  در رجیستری می‌نشینند و هیچ تأخیر یا منبعی برآورد
  نمی‌شود؛ Launched صفر است. توابع مستند شیء گردش‌کار
  و شبکه و پیکربندی می‌گیرند، نه دو بُعد تحلیلی.
- D8 (مرز واقعی موتور): بیست‌ویک نام مستند مانده
  ساخته نشدند و هیچ استقرار FPGA واقعی در کار نیست؛
  Launched صفر است و صادقانه غایب‌اند.
