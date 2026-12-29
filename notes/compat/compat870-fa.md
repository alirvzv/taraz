# گام ۸۷۰ — سازگاری MATLAB Support Package for Android Sensors (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz867-fa.md در
ext_compat870.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (دو نام ماندهٔ گام ۸۶۷: readMobileSensorData
و readAudio، به‌همراه شش ویژگی مستند شیء mobiledev در
صفحات رسمی MathWorks: AccelerationSensorEnabled و
AngularVelocitySensorEnabled و MagneticSensorEnabled
و OrientationSensorEnabled و PositionSensorEnabled و
Logging؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۶۷۶ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و جمع پس از ساخت ۶۶۸۴ شد) و ۸ override (هر ۸ نام
گام ۸۶۷)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz867، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (خوانده‌شده ۲۰۲۶-۱۲-۲۸):
صفحهٔ گردآوری دادهٔ حسگر در
https://in.mathworks.com/help/matlabmobile/sensor-data-collection.html
و آموزش جریان دادهٔ حسگر در
https://au.mathworks.com/help/matlabmobile/ug/sensor-data-streaming-tutorial.html
و صفحهٔ readMobileSensorData در
https://www.mathworks.com/help/matlab/ref/readmobilesensordata.html
سبد فازینگ گام ۸۶۷ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۶۷ ماند. هیچ دستگاه
اندرویدی متصل یا فهرست نشد، هیچ حسگری خوانده یا فعال
نشد، هیچ دادهٔ لاگ‌شده‌ای برنگشت، هیچ لاگی دور ریخته
نشد، هیچ دادهٔ حسگر یا صوتی وارد نشد، هیچ لاگ‌گیری‌ای
آغاز نشد و هیچ سخت‌افزاری در کار نبود و هیچ موفقیتی
جعل نشد: Launched و Connected و HasHardware همیشه
صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (مقدار فعال‌سازی و شمارهای طول
نام و رکورد از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۶۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء دستگاه مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: mobiledev و mobiledevlist میدان
HasDevice و HasDeviceList صفرِ صادقانه و شمار واقعیِ
ورودی NumDevices و NumDeviceLists و نشاندن سازگاری
را دارند؛ دستگاهی متصل یا فهرست نمی‌شود و Launched
صفر ماند و سنجاق ماند. D3 نیمه‌بسته: accellog و
angvellog میدان HasAccelLog و HasAngVelLog صفرِ
صادقانه و شمار واقعیِ ورودی NumAccelLogs و
NumAngVelLogs و نشاندن سازگاری را دارند؛ دادهٔ
لاگ‌شده‌ای برنمی‌گردد و Connected صفر ماند و سنجاق
ماند. D4 نیمه‌بسته: magfieldlog و orientlog میدان
HasMagFieldLog و HasOrientLog صفرِ صادقانه و شمار
واقعیِ ورودی NumMagFieldLogs و NumOrientLogs و
نشاندن سازگاری را دارند؛ دادهٔ لاگ‌شده‌ای برنمی‌گردد
و Connected صفر ماند و سنجاق ماند. D5 نیمه‌بسته:
poslog میدان HasPosLog صفرِ صادقانه و شمار واقعیِ
ورودی NumPosLogs و نشاندن سازگاری را دارد؛ موقعیتی
خوانده نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: discardlogs میدان HasDiscard صفرِ
صادقانه و شمار واقعیِ ورودی NumDiscards و نشاندن
سازگاری را دارد؛ لاگی دور ریخته نمی‌شود و Connected
صفر ماند و سنجاق ماند. D7 نیمه‌بسته: هر ۸ نام میدان
NumNameValuePairs صفرِ صادقانه و نشاندن سازگاری را
دارند؛ شیء mobiledev مستند را نمی‌گیرند و Launched
صفر ماند و سنجاق ماند. D8 نیمه‌بسته: هشت نام مستند
ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ هشت ویژگی
مستند دیگر (InitialTimestamp و AvailableCameras و
Acceleration و AngularVelocity و MagneticField و
Orientation و Latitude و Longitude) در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ دستگاه یا
حسگر واقعی‌ای شبیه‌سازی نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (readMobileSensorData
و readAudio فقط نام دستگاه و شمار فایل می‌گیرند و
داده‌ای خوانده نمی‌شود؛ پنج ویژگی SensorEnabled و
Logging فقط نام دستگاه و مقدار صفر یا یک می‌گیرند و
حسگری فعال و لاگ‌گیری‌ای آغاز نمی‌شود)، تفسیر Dim1 در
هر هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasHardware و HasDevice و
NumDevices و HasDeviceList و NumDeviceLists و
HasAccelLog و NumAccelLogs و HasAngVelLog و
NumAngVelLogs و HasMagFieldLog و NumMagFieldLogs و
HasOrientLog و NumOrientLogs و HasPosLog و NumPosLogs
و HasDiscard و NumDiscards و DeviceNameLength و
NumFiles و HasSensorData و SensorDataRead و
NumAudioFiles و HasAudioData و AudioDataRead و
EnabledValue و HasSensor و SensorsEnabled و
LoggingValue و HasLogging و LoggingStarted و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz867 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۶۷ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۷۰
و ۱۸۷۰ و ۲۸۷۰، در برابر مرجع تحلیلی مستقل سبد گام
۸۶۷ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۶۷: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat870: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، اتصال دستگاه، لاگ شتاب و سرعت
زاویه‌ای، لاگ میدان مغناطیسی و جهت‌گیری، لاگ موقعیت،
دورریختن لاگ‌ها، نحو مستند، مانده و مرز موتور) و
test_fuzz867: ۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو
۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
