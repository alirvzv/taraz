# گام ۹۶۳ — هستهٔ Wireless Network Toolbox (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای نزدیک صف از آستانهٔ هشت نگذشتند:
Simulink Check یک، Wireless HDL Toolbox دو، MATLAB
Coder سه، Motor Control Blockset صفر و Simulink
Desktop Real-Time و Vision HDL Toolbox هر یک شش نام
سادهٔ مستند غایب (بازشماری گام ۹۴۳ و تأیید گام ۹۴۷) و
نامزدهای زیر آستانهٔ گام ۹۵۹ نیز بی‌بازشماری تازه
هسته نشدند: USRP Radio شش، BBC micro:bit دو، IVI
چهار و Kinect صفر نام غایب. نامزدهای تازهٔ این گام
نیز صادقانه سنجیده و رد شدند: Simulink Compiler با
پنج نام سادهٔ مستند یکتا (mcc و sim و deploytool و
exportToFMU و fetchJobs؛ بقیه نقطه‌ای‌اند) تنها دو
نام غایب داشت، MATLAB Web App Server با دوازده
فرمان خط‌تیره‌ای webapps صفر نام سادهٔ متلب داشت،
Simscape Fluids با دو نام سادهٔ مستند
(hydraulicToIsothermalLiquid و
hydraulicToIsothermalLiquidPostProcess) هر دو غایب
اما زیر آستانه بود، Simscape Driveline در فهرست
توابعش تنها مدخل نقطه‌ای sdlUtility.tirread داشت و
صفر نام ساده، MATLAB Support Package for USB
Webcams در بازشماری تازه با شش نام تنها یک نام غایب
(webcamlist) داشت و Trading Toolbox از R2021a در
Datafeed Toolbox ادغام شده است. خانواده‌های
هسته‌شده در notes/fuzz/ نیز بررسی شدند تا تکرار
نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: Wireless Network Toolbox که
هرگز به‌عنوان هسته ساخته نشده بود؛ بازشماری صفحات
رسمی دسته‌های آن (Wireless Network Modeling
دوازده نام و Standard-Compliant Network Modeling
دو نام؛ دسته‌های Get Started و Coexistence
Modeling و Mobile Ad Hoc Network Modeling و
Logging, Visualization, and Analysis فهرست تابع
ندارند) چهارده نام سادهٔ مستند یکتا داد، و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۷۰۵۲ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): هر چهارده نام
غایب و صفر نام از پیش حاضر بود، پس از آستانهٔ هشت
گذشت. این گام هشت نام غایب را می‌سازد و شش نام
مستند غایب دیگر صادقانه مانده و ساخته‌نشده
می‌مانند؛ نام حاضری نبود تا ساخته نشود. قرارداد هر
نام از مستندات رسمی MathWorks خوانده شد:
wirelessNetworkSimulator شبیه‌ساز شبکهٔ بی‌سیم است؛
networkTrafficOnOff مولد الگوی ترافیک کاربردی
On-Off است؛ networkTrafficVoIP مولد الگوی ترافیک
کاربردی VoIP است؛ networkTrafficVideoConference
مولد الگوی ترافیک کاربردی ویدئوکنفرانس است؛
networkTrafficFTP مولد الگوی ترافیک کاربردی FTP
است؛ networkTrafficFTPModel1 الگوی ترافیک کاربردی
مدل ۱ FTP را تولید می‌کند؛ nodeMobilityRandomWalk
مدل تحرک گام تصادفی دوبعدی را پیاده می‌کند؛
nodeMobilityRandomWaypoint مدل تحرک نقطهٔ مسیر
تصادفی را پیاده می‌کند.
موتور واقعی نیست: هیچ شبکهٔ بی‌سیمی شبیه‌سازی
نمی‌شود، هیچ الگوی ترافیکی تولید نمی‌شود و هیچ مدل
تحرکی پیاده یا اجرا نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درون‌حافظه‌ای است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored
یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams
و Checksum از ورودی‌ها با فرم بسته بازمحاسبه
می‌شوند، با Simulated یک. این مرز در D1 تا D8 ثبت
است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده شش
نام مستند غایب مانده است (فهرست زیر) و نامزدهای
ردشدهٔ این گام با شمارشان ثبت‌اند تا بازشماری
روش‌ها در آینده اصلاحشان کند: Simulink Compiler با
دو نام غایب، Simscape Fluids با دو نام غایب، USB
Webcams با یک نام غایب و MATLAB Web App Server و
Simscape Driveline هر یک با صفر نام سادهٔ مستند؛ و
نامزدهای ردشدهٔ صف (Simulink Desktop Real-Time و
Vision HDL Toolbox با شش نام سادهٔ غایب نزدیک‌ترین
بی‌هسته‌ها و Motor Control Blockset با صفر نام
سادهٔ مستند) همچنان بی‌هسته‌اند.

فازینگ سه‌بذری (بذرهای ۹۶۳ و ۱۹۶۳ و ۲۹۶۳) در
اسکریپت fuzz/fuzz963_wireless_network.py و در تست
نگهبان در برابر مرجع مستقل اجرا شد: در هر کیس
جفت‌بُعد تازه و بُعد دوم تصادفی ساخته شد و هر هشت
نام با کد نوع و بُعدها و TotalParams و چک‌سام و
شمارهای رجیستری سنجیده شد؛ مرجع فرم بستهٔ مستقل
پایتون خالص است و ماژول ext را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد. تست نگهبان ۱۳ تست دارد:
۵ سبز و ۸ expectedFailure برای D1 تا D8.

## نام‌های افزوده (۸)

wirelessNetworkSimulator، networkTrafficOnOff، networkTrafficVoIP، networkTrafficVideoConference، networkTrafficFTP، networkTrafficFTPModel1، nodeMobilityRandomWalk، nodeMobilityRandomWaypoint.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۶): nodeMobilityConstantVelocity و wirelessPacket و nodePositionRandom و nodePositionGrid و nrGNB و nrUE.
از پیش حاضر (۰): هیچ‌کدام؛ هر چهارده نام مستند غایب بود.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

wirelessNetworkSimulators و networkTrafficOnOffs و networkTrafficVoIPs و networkTrafficVideoConferences و networkTrafficFTPs و networkTrafficFTPModel1s و nodeMobilityRandomWalks و nodeMobilityRandomWaypoints و networkTrafficFTPx و networkTrafficFTPModel1x و nodeMobilityRandomWalkx و nodeMobilityRandomWaypointx؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شبیه‌ساز شبکهٔ بی‌سیم مستند ساخته نمی‌شود و Connected صفر است.
- D2: networkTrafficOnOff فقط در رجیستری می‌نشیند و هیچ الگوی ترافیک On-Off تولید نمی‌شود؛ Connected صفر است.
- D3: networkTrafficVoIP فقط در رجیستری می‌نشیند و هیچ الگوی ترافیک VoIP تولید نمی‌شود؛ Connected صفر است.
- D4: networkTrafficVideoConference فقط در رجیستری می‌نشیند و هیچ الگوی ترافیک ویدئوکنفرانس تولید نمی‌شود؛ Connected صفر است.
- D5: networkTrafficFTP فقط در رجیستری می‌نشیند و هیچ الگوی ترافیک FTP تولید نمی‌شود؛ Launched صفر است.
- D6: networkTrafficFTPModel1 فقط در رجیستری می‌نشیند و هیچ الگوی ترافیک مدل ۱ FTP تولید نمی‌شود؛ Launched صفر است.
- D7: nodeMobilityRandomWalk فقط در رجیستری می‌نشیند و هیچ مدل تحرک گام تصادفی دوبعدی پیاده نمی‌شود؛ توابع مستند گزینه‌های مدل و ترافیک می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8: (مرز واقعی موتور): nodeMobilityRandomWaypoint فقط در رجیستری می‌نشیند و هیچ مدل تحرک نقطهٔ مسیر تصادفی پیاده نمی‌شود، شش نام مستند غایب دیگر صادقانه مانده‌اند و هیچ موتور شبکهٔ بی‌سیم واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
