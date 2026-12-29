# گام ۸۶۶ — سازگاری MATLAB Support Package for Parrot Drones (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz863-fa.md در
ext_compat866.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (هفت نام ماندهٔ گام ۸۶۳: moveback و
movedown و moveleft و moveright و moveup و snapshot و
closePreview، به‌همراه نام هشتم BatteryLevel، ویژگی
مستند شیء parrot در صفحهٔ رسمی parrot؛ غیبت هر هشت
نام پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۶۶۰
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است) و ۸ override (هر ۸ نام
گام ۸۶۳)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz863، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (از کاتالوگ گام ۸۶۳،
خوانده‌شده ۲۰۲۶-۱۲-۲۸): صفحهٔ نمای کلی بسته در
https://se.mathworks.com/help/matlab/parrotio.html?s_tid=CRUX_lftnav
و صفحهٔ ناوبری پهپاد در
https://uk.mathworks.com/help/matlab/parrotio-drone-navigation.html
و صفحهٔ تصویربرداری در
https://se.mathworks.com/help/matlab/parrotio-drone-camera-image-acquisition.html
و صفحهٔ parrot در
https://se.mathworks.com/help/matlab/supportpkg/parrot.html
سبد فازینگ گام ۸۶۳ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۶۳ ماند. هیچ پهپادی
متصل نشد، هیچ پروازی رخ نداد، هیچ برخاستن و فرود و
پایانی انجام نشد، هیچ پهپادی حرکت یا چرخش نکرد، هیچ
ارتفاعی خوانده نشد، هیچ دوربین FPVای گشوده نشد، هیچ
تصویری گرفته نشد، هیچ پیش‌نمایشی بسته نشد، هیچ درصد
باتری‌ای خوانده نشد و هیچ سخت‌افزاری در کار نبود و
هیچ موفقیتی جعل نشد: Launched و Connected و
HasHardware همیشه صفرند. هستهٔ واقعی رجیستری
سازگاری درحافظه است: نشاندن‌ها واقعاً در آن ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار همان جفت
بُعد و TotalNumModels جمع NumModels اصلی و آن شمار)
و نام‌های تازه واقعاً روی ورودی حساب می‌شوند
(BatteryPercent و شمارهای طول نام و رکورد از خود
داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۶۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال پهپاد مستند و Launched صفر ماند و سنجاق
ماند. D2 نیمه‌بسته: parrot میدان HasDrone صفرِ
صادقانه و شمار واقعیِ ورودی NumDrones و نشاندن
سازگاری را دارد؛ پهپادی متصل نمی‌شود و Launched صفر
ماند و سنجاق ماند. D3 نیمه‌بسته: takeoff و land و
abort میدان HasFlight صفرِ صادقانه و شمار واقعیِ
ورودی NumTakeoffs و NumLandings و NumAborts و نشاندن
سازگاری را دارند؛ پروازی رخ نمی‌دهد و Connected صفر
ماند و سنجاق ماند. D4 نیمه‌بسته: moveforward و turn
میدان HasMovement صفرِ صادقانه و شمار واقعیِ ورودی
NumMoves و NumTurns و نشاندن سازگاری را دارند؛
پهپادی حرکت نمی‌کند و Connected صفر ماند و سنجاق
ماند. D5 نیمه‌بسته: readHeight میدان HasHeightValue
صفرِ صادقانه و شمار واقعیِ ورودی NumReads و نشاندن
سازگاری را دارد؛ ارتفاعی خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند. D6 نیمه‌بسته: camera میدان
HasCamera صفرِ صادقانه و شمار واقعیِ ورودی NumCameras
و نشاندن سازگاری را دارد؛ دوربین FPV گشوده نمی‌شود و
Connected صفر ماند و سنجاق ماند. D7 نیمه‌بسته: هر ۸
نام میدان NumNameValuePairs صفرِ صادقانه و نشاندن
سازگاری را دارند؛ شیء پهپاد و مدت یا زاویهٔ اختیاری
مستند را نمی‌گیرند و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ چهار ویژگی مستند دیگر (Name و ID و
State و AvailableCameras) در ماندهٔ برچسب‌خورده ماندند
و ساخته نشدند و هیچ پهپاد یا پرواز یا دوربین واقعی‌ای
شبیه‌سازی نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (moveback و movedown و
moveleft و moveright و moveup فقط نام پهپاد و شمار
حرکت می‌گیرند و پهپادی حرکت نمی‌کند؛ snapshot فقط نام
پهپاد و شمار تصویر می‌گیرد و تصویری گرفته نمی‌شود؛
closePreview فقط نام پهپاد و شمار بستن می‌گیرد و
پیش‌نمایشی بسته نمی‌شود؛ BatteryLevel فقط نام پهپاد و
درصد باتری می‌گیرد و باتری‌ای خوانده نمی‌شود)، تفسیر
Dim1 در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasHardware و HasDrone و NumDrones
و HasFlight و NumTakeoffs و NumLandings و NumAborts و
HasMovement و NumMoves و NumTurns و HasHeightValue و
NumReads و HasCamera و NumCameras و DroneNameLength و
MovesMade و NumSnapshots و HasImage و ImagesAcquired و
NumCloses و HasPreview و PreviewsClosed و
BatteryPercent و HasBatteryLevel و BatteryLevelsRead و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz863 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۶۳ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۶۶
و ۱۸۶۶ و ۲۸۶۶، در برابر مرجع تحلیلی مستقل سبد گام
۸۶۳ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۶۳: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat866: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، اتصال پهپاد، پرواز، ناوبری،
خوانش ارتفاع، دوربین، نحو مستند، مانده و مرز موتور) و
test_fuzz863: ۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو
۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
