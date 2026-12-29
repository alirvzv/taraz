# گام ۸۹۴ — سازگاری MATLAB Coder Support Package for NVIDIA Jetson and NVIDIA DRIVE Platforms (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz891-fa.md در
ext_compat894.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از ماندهٔ دوازده‌نامی گام ۸۹۱ (play و image
و getL4TVersion و getPdkorSdkVersion و
getDisplayEnvironment و setDisplayEnvironment و
runExecutable و workspaceDir؛ غیبت هر دوازده نام مانده
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۷۷۲
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است و جمع پس از آن ۶۷۸۰ شد
و چهار نام setPILTimeout و modbus و codegen و drive
از ماندهٔ گام ۸۹۱ صادقانه غایب ماندند و ساخته نشدند)
و ۸ override (هر ۸ نام گام ۸۹۱)؛ ثبت با glob خودکار
ext_compat* پس از ext_fuzz891، mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد. منبع رسمی نام‌های تازه
(خوانده‌شده در گام ۸۹۱): صفحهٔ استقرار روی سخت‌افزار
NVIDIA در
https://www.mathworks.com/help/coder/deploy-to-nvidia-hardware.html?s_tid=CRUX_lftnav
سبد فازینگ گام ۸۹۱ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۹۱ ماند. هیچ
سخت‌افزار Jetson یا DRIVE یا دوربین یا دستگاه صوتی یا
نمایشگر یا حسگر Velodyne LiDAR وصل نشد، هیچ اجرایی
روی هدف راه نیفتاد، هیچ پیرامونی‌ای پویش نشد، هیچ
نسخه یا محیط نمایشی خوانده یا نشانده نشد، هیچ تصویری
نمایش داده نشد، هیچ پخشی انجام نشد و هیچ موفقیتی
جعل نشد: Launched و Connected و HasHardwareAccess
همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۹۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه اتصال سخت‌افزار یا پیرامونی مستند و Launched صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: jetson میدان HasJetsonConnection
صفرِ صادقانه و شمار واقعیِ ورودی
NumJetsonConnections و نشاندن سازگاری را دارد؛
اتصالی به سخت‌افزار Jetson ساخته نمی‌شود و Launched
صفر ماند و سنجاق ماند. D3 نیمه‌بسته: audiocapture
و audioplayer میدان HasAudioCaptureConnection و
HasAudioPlayerConnection صفرِ صادقانه و شمار
واقعیِ ورودی NumAudioCaptureConnections و
NumAudioPlayerConnections و نشاندن سازگاری را دارند؛
دستگاه صوتی‌ای وصل نمی‌شود و Connected صفر ماند و
سنجاق ماند. D4 نیمه‌بسته: imageDisplay میدان
HasImageDisplay صفرِ صادقانه و شمار واقعیِ ورودی
NumImageDisplays و نشاندن سازگاری را دارد؛ شیء
نمایش NVIDIA ساخته نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: velodynelidar میدان
HasVelodyneLidarConnection صفرِ صادقانه و شمار
واقعیِ ورودی NumVelodyneLidarConnections و نشاندن
سازگاری را دارد؛ حسگر Velodyne LiDAR وصل نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: getCameraList و listAudioDevices و
updatePeripheralInfo میدان HasCameraList و
HasAudioDeviceList و HasPeripheralInfo صفرِ
صادقانه و شمار واقعیِ ورودی NumCameraLists و
NumAudioDeviceLists و NumPeripheralInfoUpdates و
نشاندن سازگاری را دارند؛ پیرامونی واقعی‌ای پویش
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ نشانی
سخت‌افزار و آرگومان پیرامونی مستند را نمی‌گیرند و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ چهار نام
setPILTimeout و modbus و codegen و drive صادقانه
غایب ماندند و هیچ سخت‌افزاری شبیه‌سازی نمی‌شود و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ پخشی انجام نمی‌شود و
تصویری نمایش داده نمی‌شود و نسخه‌ای خوانده نمی‌شود و
محیط نمایشی خوانده یا نشانده نمی‌شود و اجرایی روی
هدف راه نمی‌افتد و پوشهٔ کاری‌ای خوانده نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Engine و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasHardwareAccess و HasJetsonConnection و
NumJetsonConnections و HasAudioCaptureConnection و
NumAudioCaptureConnections و
HasAudioPlayerConnection و
NumAudioPlayerConnections و HasImageDisplay و
NumImageDisplays و HasVelodyneLidarConnection و
NumVelodyneLidarConnections و HasCameraList و
NumCameraLists و HasAudioDeviceList و
NumAudioDeviceLists و HasPeripheralInfo و
NumPeripheralInfoUpdates و TargetNameLength و
NumPlaybacks و HasPlayback و PlaybacksPerformed و
NumImages و HasImage و ImagesDisplayed و
NumL4TVersions و HasL4TVersion و L4TVersionsRead و
NumPdkorSdkVersions و HasPdkorSdkVersion و
PdkorSdkVersionsRead و NumDisplayEnvironments و
HasDisplayEnvironment و DisplayEnvironmentsRead و
NumDisplayEnvironmentSettings و
HasDisplayEnvironmentSetting و
DisplayEnvironmentsSet و NumExecutables و
HasExecutable و ExecutablesRun و NumWorkspaceDirs و
HasWorkspaceDir و WorkspaceDirsRead و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz891 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۹۱ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۹۴ و ۱۸۹۴ و
۲۸۹۴، در برابر مرجع تحلیلی مستقل سبد گام ۸۹۱ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۸۹۱: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat894: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، اتصال Jetson، دستگاه صوتی، شیء
نمایش، حسگر Velodyne، پویش پیرامونی، نحو مستند،
مانده و مرز موتور) و test_fuzz891: ۱۳ تست (۵ سبز و ۸
سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
