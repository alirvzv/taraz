# گام ۹۳۱ — هستهٔ Powertrain Blockset (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزد نخست صف، Powertrain Blockset، هرگز به‌عنوان
هسته ساخته نشده بود؛ در گام ۷۲۶ با آستانهٔ کهنهٔ بیست
نام رد شده بود و در گام ۷۷۰ در گروه بلاک‌ست‌های
Motor/Powertrain/Vehicle/Aerospace سه نام ساده برایش
شمرده شده بود. بازشماری نام‌های سادهٔ مستند آن در
صفحهٔ رسمی MathWorks «Vehicle Dynamics and Scenarios»
از Powertrain Blockset — توابع MDF و دیتااستور MDF —
به‌همراه virtualVehicleComposer بیست نام داد و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۶۹۱۶ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): چهارده نام غایب
و شش نام از پیش حاضر بودند (read و readall و preview
و reset و hasdata و virtualVehicleComposer)، پس از
آستانهٔ هشت گذشت و برداشت پیشین «کم‌نام ساده» با این
بازشماری روش‌ها اصلاح شد. این گام هشت نام هسته را
می‌سازد و شش نام مستند دیگر غایب و در مانده است و
ساخته نشد: mdf و channelList و saveAttachment و
mdfDatastore و partition و numpartitions. نامزدهای
بعدی صف نیاز به بازشماری نیافتند چون نخستین نامزد
گذشت، اما وضعیتشان در notes جست‌وجو شد: Automated
Driving Toolbox هستهٔ گام ۵۶۲، Robotics System
Toolbox گام ۵۴۲، UAV Toolbox گام ۵۵۴، Navigation
Toolbox گام ۵۳۸، Sensor Fusion and Tracking Toolbox
گام‌های ۴۶۲ و ۷۰۶، Antenna Toolbox گام‌های ۵۱۴ و
۷۱۸، RF Toolbox گام‌های ۴۳۰ و ۵۱۸، Phased Array
System Toolbox گام ۸۸۷، Mixed-Signal Blockset گام
۸۳۸، SerDes Toolbox گام ۷۲۲، Signal Integrity
Toolbox گام ۸۳۰، Battery (Simscape Battery) گام ۸۳۴،
Simulink Fault Analyzer گام ۸۴۲ و Requirements
Toolbox گام ۸۱۰ همگی پیش‌تر هسته شده‌اند و Motor
Control Blockset در گام ۸۹۱ با شش نام مستند همه
mcb.* نقطه‌دار و صفر نام ساده ثبت شده است. قرارداد هر
نام از مستندات رسمی MathWorks خوانده شد: mdfInfo به
فرادادهٔ فایل MDF دسترسی می‌دهد یا آن را می‌سازد؛
mdfChannelGroupInfo فرادادهٔ گروه کانال و
mdfChannelInfo فرادادهٔ کانال را از فایل MDF می‌گیرد؛
mdfRead دادهٔ کانال را از فایل MDF می‌خواند؛
mdfSaveAttachment فایل‌های پیوست جاسازی‌شده را از
فایل MDF ذخیره می‌کند؛ mdfSort فایل MDF را بر پایهٔ
استانداردهای ASAM مرتب می‌کند؛ mdfFinalize فایل MDF
را بر پایهٔ استانداردهای ASAM نهایی می‌کند؛ و
mdfVisualize دادهٔ کانال فایل MDF را نمایش می‌دهد.
موتور واقعی نیست: هیچ فایل MDF خوانده یا نوشته یا
مرتب یا نهایی نمی‌شود، هیچ فراداده یا دادهٔ کانالی
گرفته نمی‌شود، هیچ پیوستی ذخیره و هیچ نمایشی انجام
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

نامزدهای بعدی برای گام‌های بعد: مانده‌های همین
خانواده (شش نام بالا) برای نیمهٔ بعدی؛ و نامزدهای
ردشدهٔ این گام با شمارشان ثبت‌اند تا بازشماری روش‌ها
در آینده اصلاحشان کند: چهارده نامزد بعدی صف هسته‌شان
پیش‌تر ساخته شده است و Motor Control Blockset با
صفر نام سادهٔ مستند نزدیک‌ترینِ بی‌هسته است.

فازینگ سه‌بذری (بذرهای ۹۳۱ و ۱۹۳۱ و ۲۹۳۱) در برابر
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

mdfInfo، mdfChannelGroupInfo، mdfChannelInfo، mdfRead، mdfSaveAttachment، mdfSort، mdfFinalize، mdfVisualize.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۶): mdf و channelList و saveAttachment و mdfDatastore و partition و numpartitions.
از پیش حاضر (۶): read و readall و preview و reset و hasdata و virtualVehicleComposer.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

mdfInfos و mdfChannelGroupInfos و mdfChannelInfos و mdfReads و mdfSaveAttachments و mdfSorts و mdfFinalizes و mdfVisualizes و mdfInfoo و mdfReadd و mdfSortt و mdfVisualizee؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ فراداده یا دادهٔ
  مستند فایل MDF برنمی‌گردد و Launched صفر است.
- D2: mdfInfo فقط در رجیستری می‌نشیند و هیچ فرادادهٔ
  فایل MDF دسترسی یا ساخته نمی‌شود؛ Launched صفر است.
- D3: mdfChannelGroupInfo و mdfChannelInfo فقط در
  رجیستری می‌نشینند و هیچ فرادادهٔ گروه کانال یا
  کانالی گرفته نمی‌شود؛ Launched صفر است.
- D4: mdfRead فقط در رجیستری می‌نشیند و هیچ دادهٔ
  کانالی از فایل MDF خوانده نمی‌شود؛ Connected صفر
  است.
- D5: mdfSaveAttachment فقط در رجیستری می‌نشیند و
  هیچ پیوست جاسازی‌شده‌ای ذخیره نمی‌شود؛ Connected
  صفر است.
- D6: mdfSort و mdfFinalize فقط در رجیستری می‌نشینند
  و هیچ فایل MDF بر پایهٔ ASAM مرتب یا نهایی
  نمی‌شود؛ Launched صفر است.
- D7: mdfVisualize فقط در رجیستری می‌نشیند و هیچ
  دادهٔ کانالی نمایش داده نمی‌شود؛ توابع مستند فایل و
  کانال می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): شش نام مستند مانده ساخته
  نشدند و هیچ موتور Powertrain یا MDF واقعی در کار
  نیست؛ Launched صفر است و صادقانه غایب‌اند.
