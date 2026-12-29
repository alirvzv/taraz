# گام ۸۹۱ — هستهٔ MATLAB Coder Support Package for NVIDIA Jetson and NVIDIA DRIVE Platforms (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای تازه به ترتیب سنجیده شدند و شش نامزد
صادقانه رد شدند: Model-Based Calibration Toolbox
چهارده نام سادهٔ مستند بررسی‌شده دارد (fitlookupn و
calibratepmsm و xregstatsmodel و mbcproject و
mbcrunner و نه نام روشی AddConstraint و Augment و
ConstrainedGenerate و AddFilter و AddVariable و
CopyData و AddDesign و CreateData و CreateTestplan)
که هر چهارده غایب‌اند، پس شمار غایبش چهارده و زیر
آستانهٔ شانزده است؛ SoC Blockset هفت نام سادهٔ مستند
دارد (socModelAnalyzer و socFunctionAnalyzer و
socAlgorithmAnalyzerReport و socExportReferenceDesign
و socTaskSchedulability و socCreateModel و
socModelBuilder) و با چهار نام بستهٔ پشتیبانی AMD
یعنی fpga و jtagchain و xilinxsoc و zynqlib یازده
نام بررسی‌شده و هر یازده غایب است، پس شمار غایبش
یازده است؛ Spreadsheet Link ده نام سادهٔ مستند دارد
(mlappendmatrix و mlauto و mlclose و mldelete و
mlgetmatrix و mlgetvar و mlputmatrix و mlputvar و
mlstartdir و mluse) که هر ده غایب‌اند، پس شمار
غایبش ده است؛ Simulink Design Optimization شانزده
نام سادهٔ مستند بررسی‌شده دارد که دوازده نام حاضر و
تنها چهار نام prepareToDeploy و updateIOData و
restore و evalRequirement غایب است و بقیهٔ API آن
sdo.* نقطه‌دار است، پس شمار غایبش چهار است؛ Simscape
Multibody چهار نام سادهٔ مستند دارد (smnew و sm_lib
و smimport و smexportonshape) که هر چهار غایب‌اند،
پس شمار غایبش چهار است؛ و Motor Control Blockset
شش نام مستند بررسی‌شده‌اش همه mcb.* نقطه‌دارند
(mcb.generateMotorLUT و mcb.PMSMMaxSpeed و
mcb.PMSMRatedTorque و mcb.PMSMSpeeds و
mcb.calcPMSMVdVq و mcb.updatePMSMLdLqFluxPM) و نام
ساده‌اش صفر است. نامزد بعدی، MATLAB Coder Support
Package for NVIDIA Jetson and NVIDIA DRIVE Platforms،
در PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید.
بازشماری نام‌های سادهٔ مستند رسمی MathWorks در صفحهٔ
استقرار روی سخت‌افزار NVIDIA سی‌وپنج نام داد و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۶۷۶۴ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): بیست نام غایب
بودند و پانزده نام از پیش حاضر بودند. این گام هشت
نام هسته را می‌سازد و دوازده نام مستند دیگر غایب و
در مانده است و ساخته نشد: play و image و
getL4TVersion و getPdkorSdkVersion و
getDisplayEnvironment و setDisplayEnvironment و
runExecutable و workspaceDir و setPILTimeout و
modbus و codegen و drive. قرارداد هر نام از مستندات
رسمی MathWorks خوانده شد: jetson اتصال به سخت‌افزار
NVIDIA Jetson می‌سازد؛ audiocapture اتصال میان
دستگاه ورودی صوتی و سخت‌افزار NVIDIA است؛
audioplayer اتصال میان دستگاه خروجی صوتی و سخت‌افزار
NVIDIA است؛ imageDisplay شیء نمایش NVIDIA است؛
velodynelidar اتصال به حسگر Velodyne LiDAR است؛
getCameraList فهرست دوربین‌های موجود روی سخت‌افزار
NVIDIA را می‌دهد؛ listAudioDevices فهرست دستگاه‌های
صوتی موجود روی سخت‌افزار NVIDIA را می‌دهد؛ و
updatePeripheralInfo فهرست پیرامونی‌های متصل به
سخت‌افزار هدف را پویش و به‌روز می‌کند. موتور واقعی
نیست: هیچ سخت‌افزار Jetson یا DRIVE یا دوربین یا
دستگاه صوتی یا لایداری وصل نمی‌شود، هیچ اجرایی روی
هدف راه نمی‌افتد و Launched و Connected همیشه صفرند
و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

منابع رسمی MathWorks: صفحهٔ استقرار روی سخت‌افزار
NVIDIA در
https://www.mathworks.com/help/coder/deploy-to-nvidia-hardware.html?s_tid=CRUX_lftnav
و صفحهٔ استقرار GPU Coder در
https://www.mathworks.com/help/releases/R2023b/gpucoder/deployment.html?s_tid=CRUX_lftnav
و مشخصه‌یابی غیرخطی Motor Control Blockset در
https://www.mathworks.com/help/mcb/nonlinear-characterization.html
و فهرست توابع SoC Blockset در
https://au.mathworks.com/help/soc/referencelist.html
و فهرست توابع خودروسازی Model-Based Calibration
Toolbox در
https://au.mathworks.com/help/releases/R2024a/overview/referencelist.html?category=automotive&s_tid=CRUX_topnav&type=function
و واردکردن مدل Simscape Multibody در
https://www.mathworks.com/help/releases/R2023a/sm/cad-import.html
و فهرست توابع Simulink Design Optimization در
https://ww2.mathworks.cn/help/releases/R2022a/sldo/referencelist.html?type=function&listtype=cat&category=index&blocktype=all&capability=&s_tid=CRUX_topnav

فازینگ سه‌بذری (بذرهای ۸۹۱ و ۱۸۹۱ و ۲۸۹۱) در برابر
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

jetson، audiocapture، audioplayer، imageDisplay،
velodynelidar، getCameraList، listAudioDevices،
updatePeripheralInfo.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱۲): play و image و getL4TVersion
و getPdkorSdkVersion و getDisplayEnvironment و
setDisplayEnvironment و runExecutable و workspaceDir
و setPILTimeout و modbus و codegen و drive.
از پیش حاضر (۱۵): capture و camera و snapshot و read
و start و webcam و getFile و openShell و system و
write و scanI2CBus و i2cdev و readRegister و
writeRegister و packNGo.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

jetsons و audiocaptures و audioplayers و
velodynelidars و Jetson و Audiocapture و Audioplayer
و ImageDisplay و Velodynelidar و GetCameraList و
ListAudioDevices و UpdatePeripheralInfo؛ غیبتشان در
تست نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ اتصال مستند به
  سخت‌افزار NVIDIA یا پیرامونی برنمی‌گردد و Launched
  صفر است.
- D2: jetson فقط در رجیستری می‌نشیند و اتصالی به
  سخت‌افزار Jetson ساخته نمی‌شود؛ Launched صفر است.
- D3: audiocapture و audioplayer فقط در رجیستری
  می‌نشینند و دستگاه صوتی‌ای وصل نمی‌شود؛ Connected
  صفر است.
- D4: imageDisplay فقط در رجیستری می‌نشیند و شیء
  نمایش NVIDIA ساخته نمی‌شود؛ Connected صفر است.
- D5: velodynelidar فقط در رجیستری می‌نشیند و حسگر
  Velodyne LiDAR وصل نمی‌شود؛ Connected صفر است.
- D6: getCameraList و listAudioDevices و
  updatePeripheralInfo فقط در رجیستری می‌نشینند و
  پیرامونی واقعی‌ای پویش نمی‌شود؛ Connected صفر است.
- D7: توابع مستند نشانی سخت‌افزار و آرگومان پیرامونی
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): دوازده نام مستند play و
  image و getL4TVersion و getPdkorSdkVersion و
  getDisplayEnvironment و setDisplayEnvironment و
  runExecutable و workspaceDir و setPILTimeout و
  modbus و codegen و drive ساخته نشدند و هیچ
  سخت‌افزاری شبیه‌سازی نمی‌شود؛ Launched صفر است و
  صادقانه غایب‌اند.
