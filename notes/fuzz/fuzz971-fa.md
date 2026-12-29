# گام ۹۷۱ — هستهٔ Radar Toolbox Support Package for Texas Instruments mmWave Radar Sensors (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای این گام صادقانه سنجیده و رد شدند: همهٔ
جعبه‌ابزارهای نامزدِ فهرست آغازین پیش‌تر هسته شده
بودند — MATLAB Coder تنها سه نام سادهٔ غایب داشت
(بازشماری گام‌های ۹۴۳ و ۹۶۳؛ codegen و
analyzeNetworkForCodegen حاضرند) و Simulink Coder
گام ۸۷۵ و Embedded Coder گام ۸۰۲ و HDL Coder گام
۶۷۸ و Fixed-Point Designer گام‌های ۴۹۴ و ۶۷۴ و
SimBiology گام ۷۳۸ و Bioinformatics گام‌های ۴۵۴ و
۵۸۲ و Aerospace گام‌های ۴۲۲ و ۵۹۸ و Mapping
گام‌های ۴۲۶ و ۴۷۸ و ۵۹۰ و Navigation گام ۵۳۸ و
Robotics System گام‌های ۴۳۴ و ۵۴۲ و UAV گام ۵۵۴ و
Automated Driving گام ۵۶۲ و Lidar گام‌های ۴۶۶ و
۵۷۴ و Radar گام ۷۰۲ و Phased Array گام‌های ۴۷۰ و
۴۹۸ و ۸۸۷ و Antenna گام‌های ۵۱۴ و ۷۱۸ و RF
گام‌های ۴۳۰ و ۵۱۸ و Mixed-Signal Blockset گام ۸۳۸
و SerDes ماندهٔ گام ۷۲۲ هسته شده بودند (grep در
notes/fuzz/ و PHASES-fa.md). نامزدهای تازهٔ این
گام نیز سنجیده و رد شدند: Deep Learning Toolbox
Converter for ONNX Model Format با پنج نام تابعی
سادهٔ مستند (importNetworkFromONNX و
importONNXFunction و exportONNXNetwork و دو نام
کهنهٔ importONNXNetwork و importONNXLayers) و یک
شیء ONNXParameters، هر شش غایب اما زیر آستانه بود؛
هم‌نشینی Gazebo در Robotics System Toolbox هفت نام
تابعی سادهٔ مستند داشت (gzinit و gzjoint و gzlink و
gzmodel و gzworld و gazebogenmsg و
packageGazeboPlugin) هر هفت غایب، اما نام هشتم
robotgazebolib نام کتابخانهٔ بلوک است نه مرجع تابع،
پس زیر آستانه ماند؛ و Image Acquisition Toolbox
Support Package for GigE Vision Hardware با هفت نام
سادهٔ مستند تنها سه نام غایب داشت (gigecamlist و
gigecam و executeCommand؛ commands و snapshot و
preview و closepreview حاضرند). خانواده‌های
هسته‌شده در notes/fuzz/ و notes/compat/ نیز بررسی
شدند تا تکرار نشود. پس خانوادهٔ تازه‌ای از
مستندات رسمی MathWorks برگزیده شد: Radar Toolbox
Support Package for Texas Instruments mmWave Radar
Sensors که هرگز به‌عنوان هسته ساخته نشده بود و در
notes/fuzz/ و notes/compat/ و PHASES-fa.md هیچ
نشانی از mmWave یا dca1000 نیست؛ بازشماری دو صفحهٔ
رسمی دستهٔ آن چهارده نام سادهٔ مستند یکتا داد:
Connectivity to TI mmWave Radar Sensor Evaluation
Modules شش نام و Connectivity to TI mmWave Radar
and DCA1000EVM to Capture Raw ADC Data ده نام، با
دو نام مشترک (mmWaveRadarSetup و release در هر دو
دسته آمده‌اند و flush و release و info و step و
read از پیش حاضرند)؛ در مجموع چهارده نام یکتا، و
پیش از ساخت در برابر mr.BUILTINS راستی‌آزمایی شد
(جمع کل هنگام بررسی ۷۰۸۴ بود و با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است): نه
نام غایب و پنج نام از پیش حاضر بود، پس از آستانهٔ
هشت گذشت. این گام هشت نام غایب را می‌سازد و یک
نام سادهٔ مستند غایب دیگر (hasData) صادقانه مانده
و ساخته‌نشده می‌ماند؛ پنج نام حاضر ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده
شد: mmWaveRadar به حسگرهای رادار mmWave شرکت
Texas Instruments وصل می‌شود و آشکارسازی اشیا و
سنجش‌های دیگر را می‌خواند؛ mmWaveRadarSetup
صفحه‌های راه‌اندازی سخت‌افزار برای پیکربندی
حسگرهای رادار mmWave شرکت TI را باز می‌کند؛
sendCommand فرمان سریال خام به رادار mmWave شرکت
TI می‌فرستد؛ dca1000 به حسگر رادار mmWave شرکت TI
و DCA1000EVM وصل می‌شود تا دادهٔ خام ADC بگیرد؛
startRecording دادهٔ خام ADC رادار mmWave شرکت TI
را با DCA1000EVM می‌خواند و در فایل‌های رایانهٔ
میزبان ثبت می‌کند؛ stopRecording ثبت دادهٔ خام
ADC رادار mmWave شرکت TI با DCA1000EVM را متوقف
می‌کند؛ isRecording وضعیت ثبت دادهٔ خام ADC
(دادهٔ IQ) را وارسی می‌کند؛ dca1000FileReader شیء
خوانندهٔ فایل برای خواندن دادهٔ IQ به‌صورت مکعب‌های
دادهٔ رادار از فایل‌های دودویی است.
موتور واقعی نیست: هیچ حسگر راداری وصل نمی‌شود،
هیچ فرمانی فرستاده نمی‌شود، هیچ دادهٔ ADC گرفته یا
ثبت نمی‌شود و هیچ فایلی خوانده نمی‌شود و Launched
و Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛
هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای است: هر
نام با دو بُعد تحلیلی در رجیستری این فرایند ذخیره
می‌شود (Stored یک و NumModels شمار رکوردهای همان
جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1
تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده یک
نام سادهٔ مستند غایب مانده است (hasData، فهرست
زیر) و نامزدهای ردشدهٔ این گام با شمارشان ثبت‌اند
تا بازشماری روش‌ها در آینده اصلاحشان کند: ONNX
Converter با شش نام غایب، Gazebo با هفت نام تابعی
غایب و یک نام کتابخانهٔ بلوک، GigE Vision با سه
نام غایب و MATLAB Coder با سه نام غایب.

فازینگ سه‌بذری (بذرهای ۹۷۱ و ۱۹۷۱ و ۲۹۷۱) در
اسکریپت fuzz/fuzz971_ti_mmwave_radar.py در برابر
مرجع مستقل اجرا شد: در هر کیس جفت‌بُعد تازه و بُعد
دوم تصادفی ساخته شد و هر هشت نام با کد نوع و
بُعدها و TotalParams و چک‌سام و شمارهای رجیستری
سنجیده شد؛ مرجع فرم بستهٔ مستقل پایتون خالص است و
ماژول ext را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد.

## نام‌های افزوده (۸)

mmWaveRadar، mmWaveRadarSetup، sendCommand، dca1000، startRecording، stopRecording، isRecording، dca1000FileReader.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱): hasData.
از پیش حاضر (۵): flush و release و info و step و read؛ ساخته نشدند.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در بررسی)

mmWaveRadars و mmWaveRadarSetups و sendCommands و dca1000s و startRecordings و stopRecordings و isRecordings و dca1000FileReaders و mmWaveRadarx و mmWaveRadarSetupx و sendCommandx و dca1000x؛ غیبتشان در بررسی این گام پین شد.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء اتصال حسگر رادار mmWave مستند ساخته نمی‌شود و Connected صفر است.
- D2: mmWaveRadarSetup فقط در رجیستری می‌نشیند و هیچ صفحهٔ راه‌اندازی سخت‌افزاری باز نمی‌شود؛ Launched صفر است.
- D3: sendCommand فقط در رجیستری می‌نشیند و هیچ فرمان سریال خامی فرستاده نمی‌شود؛ Connected صفر است.
- D4: dca1000 فقط در رجیستری می‌نشیند و هیچ اتصالی به DCA1000EVM و هیچ گرفتن دادهٔ خام ADC در کار نیست؛ Connected صفر است.
- D5: startRecording فقط در رجیستری می‌نشیند و هیچ ثبتی از دادهٔ خام ADC آغاز نمی‌شود؛ Launched صفر است.
- D6: stopRecording فقط در رجیستری می‌نشیند و هیچ ثبتی متوقف نمی‌شود؛ Launched صفر است.
- D7: isRecording فقط در رجیستری می‌نشیند و هیچ وضعیت ثبتی وارسی نمی‌شود؛ توابع مستند شیء dca1000 می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8: (مرز واقعی موتور): dca1000FileReader فقط در رجیستری می‌نشیند و هیچ فایل IQ خوانده نمی‌شود، یک نام سادهٔ مستند غایب دیگر (hasData) صادقانه مانده است و هیچ حسگر رادار واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
