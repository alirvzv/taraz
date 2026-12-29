# گام ۹۷۴ — سازگاری TI mmWave Radar (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz971-fa.md در
ext_compat974.py نیمه‌بسته شدند. یک نام مستند غایب
ماندهٔ گام ۹۷۱ گرفته شد (hasData) و برای رسیدن به
هشت نام تازه، هفت نام مستند دیگر همان خانواده از
صفحه‌های رسمی MathWorks افزوده شد:
updateProcessingChain از دو صفحهٔ دستهٔ رسمی و شش
نام ویژگی مستند اشیای mmWaveRadar و dca1000 و
dca1000FileReader همان بستهٔ پشتیبانی (ConfigPort و
DataPort و ConfigFile و RecordLocation و
NumDataCubes و CurrentPosition؛ الگوی نام ویژگی گام
۹۵۸؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۷۰۹۲ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و جمع پس از ساخت ۷۱۰۰ شد و هشت نام ویژگی مستند
دیگر همان اشیاء — RecordFilePrefix و RecordDuration
و MaxFileSize و ProcessingChain و UpdateRate و
RangeResolution و NumSubframes و FramePeriodicity —
صادقانه غایب ماندند و ساخته نشدند) و ۸ override
(هر ۸ نام گام ۹۷۱)؛ ثبت با glob خودکار ext_compat*
پس از ext_fuzz971، mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد. منبع رسمی نام‌ها و قراردادها
(خوانده‌شده در این گام): فهرست نام مانده از
notes/fuzz/fuzz971-fa.md و صفحهٔ رسمی MathWorks
«Connectivity to TI mmWave Radar Sensor EVMs» که
mmWaveRadar و mmWaveRadarSetup و sendCommand و
updateProcessingChain را مستند می‌کند در
https://www.mathworks.com/help/radar/get-started-ti-mmwaveradar.html
و صفحهٔ رسمی «Connectivity to TI mmWave Radar and
DCA1000EVM to Capture Raw ADC Data» که dca1000 و
startRecording و stopRecording و isRecording و
updateProcessingChain و dca1000FileReader و hasData
را مستند می‌کند در
https://www.mathworks.com/help/radar/connectivity-dca1000evm.html
و صفحهٔ رسمی mmWaveRadar که ویژگی‌های ConfigPort و
DataPort و ConfigFile و هشت نام ماندهٔ ویژگی را
مستند می‌کند در
https://www.mathworks.com/help/radar/ref/mmwaveradar-system-object.html
و صفحهٔ رسمی dca1000 که ویژگی‌های ConfigPort و
ConfigFile و RecordLocation و نام‌های ماندهٔ
RecordFilePrefix و RecordDuration و MaxFileSize و
ProcessingChain و NumSubframes و FramePeriodicity را
مستند می‌کند در
https://www.mathworks.com/help/radar/ref/dca1000-system-object.html
و صفحهٔ رسمی dca1000FileReader که ویژگی‌های
RecordLocation و ConfigFile و RecordFilePrefix و
NumDataCubes و CurrentPosition و تابع‌های read و
hasData را مستند می‌کند در
https://www.mathworks.com/help/radar/ref/dca1000filereader-system-object.html
و صفحهٔ رسمی hasData در
https://www.mathworks.com/help/radar/ref/dca1000.hasdata.html
قراردادها: mmWaveRadar به حسگرهای رادار mmWave شرکت
Texas Instruments وصل می‌شود و آشکارسازی اشیا و
سنجش‌های دیگر را می‌خواند؛ mmWaveRadarSetup
صفحه‌های راه‌اندازی سخت‌افزار برای پیکربندی
حسگرهای رادار mmWave شرکت TI را باز می‌کند؛
sendCommand فرمان سریال خام به رادار mmWave شرکت
TI می‌فرستد؛ dca1000 به حسگر رادار mmWave شرکت TI
و DCA1000EVM وصل می‌شود تا دادهٔ خام ADC بگیرد؛
startRecording دادهٔ خام ADC رادار mmWave شرکت TI
را با DCA1000EVM می‌خواند و در فایل‌های رایانهٔ
میزبان ثبت می‌کند؛ stopRecording ثبت دادهٔ خام ADC
رادار mmWave شرکت TI با DCA1000EVM را متوقف
می‌کند؛ isRecording وضعیت ثبت دادهٔ خام ADC (دادهٔ
IQ) را وارسی می‌کند؛ dca1000FileReader شیء
خوانندهٔ فایل برای خواندن دادهٔ IQ به‌صورت مکعب‌های
دادهٔ رادار از فایل‌های دودویی است؛ hasData وارسی
می‌کند که مکعب دادهٔ راداری برای خواندن با شیء
dca1000FileReader در دسترس است؛
updateProcessingChain صفحه‌های راه‌اندازی
سخت‌افزار را برای به‌روزرسانی زنجیرهٔ پردازش سیگنال
حسگر رادار TI AWR2944EVM باز می‌کند؛ ConfigPort نام
درگاه سریالی است که پیکربندی و باینری را به حسگر
می‌رساند؛ DataPort نام درگاه سریالی است که دادهٔ
رادار از آن دریافت می‌شود؛ ConfigFile نام و مسیر
فایل پیکربندی (.cfg) است که پیکربندی و تنظیم‌های
دستگاه را نگه می‌دارد؛ RecordLocation پوشهٔ روی
رایانهٔ میزبان است که دادهٔ IQ ثبت‌شده در آن ذخیره
می‌شود و برای dca1000FileReader مکان ثبت‌هاست؛
NumDataCubes شمار کل مکعب‌های دادهٔ رادار در همهٔ
فایل‌های مکان ثبت است؛ CurrentPosition نمایه‌ای است
که خواندن مکعب دادهٔ رادار از آن آغاز می‌شود.
سبد فازینگ گام ۹۷۱ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۷۱ ماند. هیچ حسگر
راداری وصل نشد، هیچ صفحهٔ راه‌اندازی سخت‌افزاری باز
نشد، هیچ فرمان سریال خامی فرستاده نشد، هیچ دادهٔ
ADC گرفته یا ثبت نشد، هیچ ثبتی آغاز یا متوقف نشد،
هیچ وضعیت ثبت یا دسترسی داده‌ای وارسی نشد، هیچ
فایل IQ خوانده نشد، هیچ زنجیرهٔ پردازشی به‌روز نشد
و هیچ ویژگی‌ای بر سخت‌افزار واقعی نشانده نشد و هیچ
موفقیتی جعل نشد: Launched و Connected و
HasMmWaveRadarAccess همیشه صفرند. هستهٔ واقعی
رجیستری سازگاری درحافظه است: نشاندن‌ها واقعاً در آن
ذخیره می‌شوند (Stored یک و NumCompatSettings شمار
همان جفت بُعد و TotalNumModels جمع NumModels اصلی
و آن شمار) و نام‌های تازه واقعاً روی ورودی حساب
می‌شوند (شمارهای طول نام هدف و رکورد از خود داده)،
با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۷۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال حسگر رادار mmWave مستند و Connected
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: mmWaveRadarSetup میدان
HasLaunchedHardwareSetup صفرِ صادقانه و شمار واقعیِ
ورودی NumMmWaveRadarSetupSets و نشاندن سازگاری را
دارد؛ هیچ صفحهٔ راه‌اندازی سخت‌افزاری باز نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: sendCommand میدان
HasSentRawSerialCommand صفرِ صادقانه و شمار واقعیِ
ورودی NumSendCommandSets و نشاندن سازگاری را دارد؛
هیچ فرمان سریال خامی فرستاده نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: dca1000 میدان HasConnectedDca1000
صفرِ صادقانه و شمار واقعیِ ورودی NumDca1000Sets و
نشاندن سازگاری را دارد؛ هیچ اتصالی به DCA1000EVM و
هیچ گرفتن دادهٔ خام ADC در کار نیست و Connected صفر
ماند و سنجاق ماند.
D5 نیمه‌بسته: startRecording میدان
HasStartedRecording صفرِ صادقانه و شمار واقعیِ ورودی
NumStartRecordingSets و نشاندن سازگاری را دارد؛ هیچ
ثبتی از دادهٔ خام ADC آغاز نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D6 نیمه‌بسته: stopRecording میدان
HasStoppedRecording صفرِ صادقانه و شمار واقعیِ ورودی
NumStopRecordingSets و نشاندن سازگاری را دارد؛ هیچ
ثبتی متوقف نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: isRecording میدان
HasCheckedRecordingStatus صفرِ صادقانه و شمار واقعیِ
ورودی NumIsRecordingSets و نشاندن سازگاری را دارد؛
هیچ وضعیت ثبتی وارسی نمی‌شود و آرگومان مستند شیء
dca1000 گرفته نمی‌شود و Launched صفر ماند و سنجاق
ماند.
D8 نیمه‌بسته: dca1000FileReader میدان
HasReadIqDataCube صفرِ صادقانه و شمار واقعیِ ورودی
NumDca1000FileReaderSets و نشاندن سازگاری را دارد و
هشت نام مستند تازهٔ خانواده ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ هشت نام ویژگی مستند دیگر صادقانه غایب
ماندند و هیچ حسگر رادار واقعی در کار نیست و Launched
و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ هیچ وارسی داده،
به‌روزرسانی زنجیرهٔ پردازش یا نشاندن ویژگی‌ای انجام
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatStreaming و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasMmWaveRadarAccess و
HasConnectedMmWaveSensor و NumMmWaveRadarSets و
HasLaunchedHardwareSetup و NumMmWaveRadarSetupSets و
HasSentRawSerialCommand و NumSendCommandSets و
HasConnectedDca1000 و NumDca1000Sets و
HasStartedRecording و NumStartRecordingSets و
HasStoppedRecording و NumStopRecordingSets و
HasCheckedRecordingStatus و NumIsRecordingSets و
HasReadIqDataCube و NumDca1000FileReaderSets و
TargetNameLength و NumHasDataSets و
HasCheckedDataAvailability و HasDataSetsSet و
NumUpdateProcessingChainSets و
HasUpdatedProcessingChain و
UpdateProcessingChainSetsSet و NumConfigPortSets و
HasSetConfigPort و ConfigPortSetsSet و
NumDataPortSets و HasSetDataPort و DataPortSetsSet و
NumConfigFileSets و HasSetConfigFile و
ConfigFileSetsSet و NumRecordLocationSets و
HasSetRecordLocation و RecordLocationSetsSet و
NumNumDataCubesSets و HasReadNumDataCubes و
NumDataCubesSetsSet و NumCurrentPositionSets و
HasReadCurrentPosition و CurrentPositionSetsSet و
TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

برای گام ۹۷۱ نگهبان test_fuzz971 در tests/fuzz/
نیست (فقط اسکریپت سبد fuzz971_ti_mmwave_radar.py
هست) و هیچ پینی برداشته نشد، چون هیچ‌یک موفقیت
غیرمنتظره نداد و صفرهای صادقانهٔ گام ۹۷۱ دست‌نخورده
ماندند. فازینگ خود گام: ۱۸۰ کیس و ۶۳٬۳۶۰ عنصر،
ناهمخوانی ۰، سه بذر ۹۷۴ و ۱۹۷۴ و ۲۹۷۴، در برابر
مرجع تحلیلی مستقل سبد گام ۹۷۱ و متن‌های واقعی نوع و
شیوه و موتور و شمارهای رجیستری سازگاری و حساب واقعی
نام‌های تازه و چک‌سام و صفرهای Launched و Connected؛
بازاجرای سبد ۹۷۱: ۲۷۰ کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی
۰.
نگهبان test_compat974: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، باز شدن صفحهٔ راه‌اندازی
سخت‌افزار، فرستادن فرمان سریال خام، اتصال
DCA1000EVM، آغاز ثبت، توقف ثبت، وارسی وضعیت ثبت،
مانده و مرز موتور).
