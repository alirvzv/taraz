# گام ۹۳۰ — سازگاری Vehicle Dynamics Blockset (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz927-fa.md در
ext_compat930.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از مانده‌های گام ۹۲۷ و صفحهٔ رسمی Vehicle
Scenarios همان خانواده (ASim3dActor و
ReadSimulation3DMessage و Sim3dRelease — سه ماندهٔ
گام ۹۲۷ — و Sim3dSetup و Sim3dStep و
StartSimulation3DMessageReader و
WriteSimulation3DMessage و copyExampleSim3dProject؛
غیبت هر هشت نام پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۶۹۱۶ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است و پنج نام
مستند دیگر همان خانواده —
StartSimulation3DMessageWriter و
StopSimulation3DMessageReader و
StopSimulation3DMessageWriter و tireManager و
summaryTable — صادقانه غایب ماندند و ساخته نشدند) و
۸ override (هر ۸ نام گام ۹۲۷)؛ ثبت با glob خودکار
ext_compat* پس از ext_fuzz927، mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد. منبع رسمی نام‌ها و
قراردادها (خوانده‌شده در این گام): صفحهٔ Vehicle
Scenarios در
https://www.mathworks.com/help/releases/r2026a/vdynblks/vehicle-scenarios.html?s_tid=CRUX_lftnav
قراردادها: ASim3dActor کلاس انتزاعی پایه برای
اکتورهای C++ یا بلوپرینت تعریف‌شدهٔ کاربر در Unreal
Engine است؛ ReadSimulation3DMessage با شیء پیام‌خوان
پیام را از مدل Simulink دریافت می‌کند؛ Sim3dRelease
روش C++ آزادسازی اکتور در شبیه‌سازی سه‌بعدی Unreal
Engine است؛ Sim3dSetup روش C++ برپایی اکتور در همان
شبیه‌سازی است؛ Sim3dStep روش C++ گام‌برداشتن اکتور
در همان شبیه‌سازی است؛
StartSimulation3DMessageReader شیء پیام‌خوان را در
Unreal Editor می‌سازد؛ WriteSimulation3DMessage با
شیء پیام‌نویس پیام را به مدل Simulink می‌فرستد؛
copyExampleSim3dProject فایل‌ها و افزونه‌های بستهٔ
پشتیبانی را به پوشه‌های مشخص کپی می‌کند.
سبد فازینگ گام ۹۲۷ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۲۷ ماند. هیچ سرویس
یا داده یا مدل تایری ساخته یا وارد یا تبدیل یا حذف
نشد، هیچ محاسبهٔ مدلی انجام نشد، هیچ برنامهٔ خودروی
مجازی یا اکتور یا پیام‌خوان یا پیام‌نویسی ساخته نشد،
هیچ پیامی خوانده یا نوشته نشد، هیچ فایلی کپی نشد و
هیچ موفقیتی جعل نشد: Launched و Connected و
HasVehicleDynamicsEngineAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۲۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه سرویس یا داده یا مدل یا برنامهٔ مستند و Launched
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: kncSuspension میدان
HasCreatedKnCService صفرِ صادقانه و شمار واقعیِ
ورودی NumCreatedKnCServices و نشاندن سازگاری را
دارد؛ سرویس پردازش دادهٔ تعلیق K و C ساخته نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: tireData و coordinateTransform و crop
میدان HasImportedTireData و
HasTransformedCoordinates و HasCroppedTireData صفرِ
صادقانه و شمار واقعیِ ورودی NumImportedTireDataSets
و NumTransformedCoordinateSets و
NumCroppedTireDataSets و نشاندن سازگاری را دارند؛
دادهٔ تایری وارد یا تبدیل مختصات یا حذف نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: tireModel میدان HasCreatedTireModel
صفرِ صادقانه و شمار واقعیِ ورودی
NumCreatedTireModels و نشاندن سازگاری را دارد؛ شیء
ابرکلاس مدل تایر ساخته نمی‌شود و Connected صفر ماند
و سنجاق ماند.
D5 نیمه‌بسته: compute میدان HasComputedTireResponse
صفرِ صادقانه و شمار واقعیِ ورودی
NumComputedTireResponses و نشاندن سازگاری را دارد؛
محاسبهٔ مدلی روی کانال‌های دادهٔ تایر انجام نمی‌شود
و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: convert میدان HasConvertedTireModel
صفرِ صادقانه و شمار واقعیِ ورودی
NumConvertedTireModels و نشاندن سازگاری را دارد؛
مدل تایری به نوع دیگری تبدیل نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: virtualVehicleComposer میدان
HasOpenedVirtualVehicleComposer صفرِ صادقانه و شمار
واقعیِ ورودی NumOpenedVirtualVehicleComposers و
میدان NumNameValuePairs صفرِ صادقانه و نشاندن
سازگاری را دارد؛ برنامهٔ خودروی مجازی باز نمی‌شود و
آرگومان شیء و فایل و دادهٔ اندازه‌گیری مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۲۷ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ پنج نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور دینامیک
خودروی واقعی برقرار نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ اکتوری تعریف یا برپا یا
گام‌برداشته یا آزاد نمی‌شود و پیام‌خوانی ساخته
نمی‌شود و پیامی خوانده یا نوشته نمی‌شود و فایلی کپی
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatVehicleDynamics و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasVehicleDynamicsEngineAccess و
HasCreatedKnCService و NumCreatedKnCServices و
HasImportedTireData و NumImportedTireDataSets و
HasTransformedCoordinates و
NumTransformedCoordinateSets و HasCroppedTireData و
NumCroppedTireDataSets و HasCreatedTireModel و
NumCreatedTireModels و HasComputedTireResponse و
NumComputedTireResponses و HasConvertedTireModel و
NumConvertedTireModels و
HasOpenedVirtualVehicleComposer و
NumOpenedVirtualVehicleComposers و TargetNameLength و
NumDefinedSim3dActors و HasDefinedSim3dActor و
Sim3dActorsDefined و NumReadSimulation3DMessages و
HasReadSimulation3DMessage و
Simulation3DMessagesRead و NumReleasedSim3dActors و
HasReleasedSim3dActor و Sim3dActorsReleased و
NumSetUpSim3dActors و HasSetUpSim3dActor و
Sim3dActorsSetUp و NumSteppedSim3dActors و
HasSteppedSim3dActor و Sim3dActorsStepped و
NumStartedMessageReaders و HasStartedMessageReader و
MessageReadersStarted و
NumWrittenSimulation3DMessages و
HasWrittenSimulation3DMessage و
Simulation3DMessagesWritten و NumCopiedSim3dProjects
و HasCopiedSim3dProject و Sim3dProjectsCopied و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz927 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۲۷ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۳۰ و ۱۹۳۰ و
۲۹۳۰، در برابر مرجع تحلیلی مستقل سبد گام ۹۲۷ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۲۷: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat930: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، سرویس K و C، دادهٔ تایر، مدل
تایر، محاسبه، تبدیل، آرگومان مستند، مانده و مرز
موتور) و test_fuzz927: ۱۳ تست (۵ سبز و ۸ سنجاق)؛
مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
