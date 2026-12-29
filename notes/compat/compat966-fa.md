# گام ۹۶۶ — سازگاری Wireless Network (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz963-fa.md در
ext_compat966.py نیمه‌بسته شدند. شش نام مستند غایب
ماندهٔ گام ۹۶۳ همه گرفته شد
(nodeMobilityConstantVelocity و wirelessPacket و
nodePositionRandom و nodePositionGrid و nrGNB و nrUE)
و برای رسیدن به هشت نام تازه، دو نام مستند دیگر همان
خانواده از صفحهٔ رسمی MathWorks «Modeling and
Analysis of Wireless Networks» افزوده شد
(wirelessNetworkViewer و wirelessNetworkEventTracer؛
غیبت هر هشت نام پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۷۰۶۰ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است و جمع پس
از ساخت ۷۰۶۸ شد و دو نام مستند دیگر همان صفحه —
wirelessTrafficViewer و wirelessIQLogger — صادقانه
غایب ماندند و ساخته نشدند) و ۸ override (هر ۸ نام
گام ۹۶۳)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz963، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منبع رسمی نام‌ها و قراردادها (خوانده‌شده در این
گام): فهرست نام‌های مانده از notes/fuzz/fuzz963-fa.md
و صفحهٔ رسمی MathWorks «Wireless Network Modeling» که
nodeMobilityConstantVelocity و wirelessPacket و
nodePositionRandom و nodePositionGrid را مستند می‌کند
در
https://www.mathworks.com/help/wireless-network/modeling-and-simulating-wireless-network.html
و صفحهٔ رسمی «Modeling and Analysis of Wireless
Networks» که nrGNB و nrUE را گره‌های استاندارد
(جعبه‌ابزار 5G) و wirelessNetworkViewer و
wirelessNetworkEventTracer و دو نام ماندهٔ
wirelessTrafficViewer و wirelessIQLogger را مستند
می‌کند در
https://www.mathworks.com/help/wireless-network/ug/modeling-and-analysis-of-wireless-networks.html
قراردادها: nodeMobilityConstantVelocity مدل تحرک سرعت
ثابت را پیاده می‌کند؛ wirelessPacket ساختار بستهٔ
بی‌سیم خالی می‌سازد؛ nodePositionRandom موقعیت‌های
تصادفی گره تولید می‌کند؛ nodePositionGrid موقعیت
گره‌ها را در شبکهٔ مستطیلی تولید می‌کند؛ nrGNB و
nrUE گره‌های استاندارد (جعبه‌ابزار 5G) مدل‌سازی
شبکهٔ بی‌سیم‌اند؛ wirelessNetworkViewer گره‌های
شبکهٔ بی‌سیم را همراه تحرکشان نمایش می‌دهد؛
wirelessNetworkEventTracer رویدادهای شبکه چون ارسال
و دریافت بسته را برای تحلیل بعدی ثبت می‌کند.
سبد فازینگ گام ۹۶۳ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۶۳ ماند. هیچ شبکهٔ
بی‌سیمی شبیه‌سازی نشد، هیچ الگوی ترافیکی تولید نشد،
هیچ مدل تحرکی پیاده یا اجرا نشد، هیچ بسته یا گرهٔ
استانداردی ساخته نشد، هیچ موقعیتی تولید و هیچ
رویدادی ثبت و هیچ نمایشی گشوده نشد و هیچ موفقیتی
جعل نشد: Launched و Connected و
HasWirelessNetworkAccess همیشه صفرند. هستهٔ واقعی
رجیستری سازگاری درحافظه است: نشاندن‌ها واقعاً در آن
ذخیره می‌شوند (Stored یک و NumCompatSettings شمار
همان جفت بُعد و TotalNumModels جمع NumModels اصلی و
آن شمار) و نام‌های تازه واقعاً روی ورودی حساب می‌شوند
(شمارهای طول نام هدف و رکورد از خود داده)، با
Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۶۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شبیه‌ساز شبکهٔ بی‌سیم مستند و Connected صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: networkTrafficOnOff میدان
HasGeneratedOnOffTraffic صفرِ صادقانه و شمار واقعیِ
ورودی NumOnOffTrafficSets و نشاندن سازگاری را دارد؛
هیچ الگوی ترافیک On-Off تولید نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: networkTrafficVoIP میدان
HasGeneratedVoIPTraffic صفرِ صادقانه و شمار واقعیِ
ورودی NumVoIPTrafficSets و نشاندن سازگاری را دارد؛
هیچ الگوی ترافیک VoIP تولید نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: networkTrafficVideoConference میدان
HasGeneratedVideoConferenceTraffic صفرِ صادقانه و
شمار واقعیِ ورودی NumVideoConferenceTrafficSets و
نشاندن سازگاری را دارد؛ هیچ الگوی ترافیک
ویدئوکنفرانس تولید نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: networkTrafficFTP میدان
HasGeneratedFTPTraffic صفرِ صادقانه و شمار واقعیِ
ورودی NumFTPTrafficSets و نشاندن سازگاری را دارد؛
هیچ الگوی ترافیک FTP تولید نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D6 نیمه‌بسته: networkTrafficFTPModel1 میدان
HasGeneratedFTPModel1Traffic صفرِ صادقانه و شمار
واقعیِ ورودی NumFTPModel1TrafficSets و نشاندن
سازگاری را دارد؛ هیچ الگوی ترافیک مدل ۱ FTP تولید
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: nodeMobilityRandomWalk میدان
HasImplementedRandomWalkMobility صفرِ صادقانه و شمار
واقعیِ ورودی NumRandomWalkSets و نشاندن سازگاری را
دارد؛ هیچ مدل تحرک گام تصادفی دوبعدی پیاده نمی‌شود و
آرگومان‌های مستند گزینه‌های مدل و ترافیک گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: nodeMobilityRandomWaypoint میدان
HasImplementedRandomWaypointMobility صفرِ صادقانه و
شمار واقعیِ ورودی NumRandomWaypointSets و نشاندن
سازگاری را دارد و هشت نام مستند تازهٔ خانواده ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ دو نام مستند دیگر
صادقانه غایب ماندند و هیچ موتور شبکهٔ بی‌سیم واقعی
در کار نیست و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام هدف
و شمار رکورد می‌گیرند؛ هیچ بسته یا گره‌ای ساخته، هیچ
موقعیتی تولید و هیچ رویدادی ثبت و هیچ نمایشی گشوده
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatStreaming و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasWirelessNetworkAccess و
HasSimulatedWirelessNetwork و NumWirelessSimulatorSets و
HasGeneratedOnOffTraffic و NumOnOffTrafficSets و
HasGeneratedVoIPTraffic و NumVoIPTrafficSets و
HasGeneratedVideoConferenceTraffic و
NumVideoConferenceTrafficSets و HasGeneratedFTPTraffic و
NumFTPTrafficSets و HasGeneratedFTPModel1Traffic و
NumFTPModel1TrafficSets و
HasImplementedRandomWalkMobility و NumRandomWalkSets و
HasImplementedRandomWaypointMobility و
NumRandomWaypointSets و TargetNameLength و
NumConstantVelocitySets و
HasImplementedConstantVelocityMobility و
ConstantVelocitySetsSet و NumWirelessPacketSets و
HasCreatedWirelessPacket و WirelessPacketSetsSet و
NumNodePositionRandomSets و
HasGeneratedRandomNodePositions و
NodePositionRandomSetsSet و NumNodePositionGridSets و
HasGeneratedGridNodePositions و
NodePositionGridSetsSet و NumNrGNBSets و
HasCreatedNrGNB و NrGNBSetsSet و NumNrUESets و
HasCreatedNrUE و NrUESetsSet و
NumWirelessNetworkViewerSets و HasViewedWirelessNetwork و
WirelessNetworkViewerSetsSet و
NumWirelessEventTracerSets و
HasTracedWirelessNetworkEvents و
WirelessEventTracerSetsSet و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz963 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۶۳ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۶۶ و ۱۹۶۶ و
۲۹۶۶، در برابر مرجع تحلیلی مستقل سبد گام ۹۶۳ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۶۳: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat966: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، تولید ترافیک On-Off، تولید
ترافیک VoIP، تولید ترافیک ویدئوکنفرانس، تولید ترافیک
FTP، تولید ترافیک مدل ۱ FTP، پیاده‌سازی تحرک گام
تصادفی، مانده و مرز موتور) و test_fuzz963: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶
سنجاق.
