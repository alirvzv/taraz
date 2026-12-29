# گام ۹۷۹ — هستهٔ AVEVA PI Server Access (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای فهرست آغازین این گام پیش‌تر هسته شده
بودند یا در notes/ و PHASES-fa.md نشانی داشتند —
OPC UA و ThingSpeak و Database Toolbox و Text
Analytics و Parallel Computing و Instrument Control
و Data Acquisition و OPC Toolbox و Modbus و CAN و
XCP و DDS و ROS و Navigation و Sensor Fusion و
Phased Array و Antenna و RF و Mixed-Signal و
SerDes و LTE و 5G و WLAN و Bluetooth (grep در
notes/ و PHASES-fa.md). نامزد تازهٔ MQTT نیز
صادقانه سنجیده و رد شد: در Industrial
Communication Toolbox هفت نام سادهٔ مستند داشت
(mqttclient و subscribe و read و write و
unsubscribe و peek و flush) و تنها سه نام غایب بود
(mqttclient و unsubscribe و peek؛ subscribe و
read و write و flush حاضرند)، زیر آستانهٔ هشت.
خانواده‌های هسته‌شده در notes/fuzz/ و
notes/compat/ نیز بررسی شدند تا تکرار نشود. پس
خانوادهٔ تازه‌ای از مستندات رسمی MathWorks
برگزیده شد: AVEVA PI Server Access در Industrial
Communication Toolbox (دسترسی به PI Asset
Framework و PI Data Archive) که هرگز به‌عنوان
هسته ساخته نشده بود و در notes/ و PHASES-fa.md
هیچ نشانی از AVEVA و piclient و afclient نیست؛
بازشماری صفحهٔ مرجع رسمی آن نوزده نام سادهٔ مستند
یکتا داد: بخش PI Asset Framework دوازده نام
(afclient و listDatabases و selectDatabase و
findElementByName و findElementByPath و
findElementByTemplate و findAttributeByPath و
getRootElements و getChildren و getElement و
getParent و getAttributes) و بخش خواندن AF دو نام
دیگر (readHistory و listSupportedUnits، با read
مشترک) و بخش PI Data Archive پنج نام (piclient و
tags و read و write و viewer)؛ در مجموع نوزده نام
یکتا، و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۷۱۰۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است): چهارده نام غایب و پنج نام از پیش
حاضر (getChildren و getParent و read و write و
readHistory) بود، پس از آستانهٔ هشت گذشت. این گام
هشت نام غایب نخست را می‌سازد و شش نام سادهٔ مستند
غایب دیگر صادقانه مانده و ساخته‌نشده می‌مانند
(فهرست زیر)؛ نام‌های حاضر ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده
شد: afclient کلاینت PI Asset Framework می‌سازد؛
listDatabases پایگاه‌های دادهٔ موجود در سرور AF
متصل را فهرست می‌کند؛ selectDatabase کلاینت AF را
به پایگاه دادهٔ مشخص وصل می‌کند؛ getElement عنصر
والد ویژگی AF را برمی‌گرداند؛ getAttributes
ویژگی‌های عنصر AF را با نام می‌گیرد؛ piclient
کلاینت PI Data Archive می‌سازد؛ tags برچسب‌های PI
Data Archive را فهرست می‌کند؛ viewer دادهٔ PI
Data Archive را تصویر می‌کند.
موتور واقعی نیست: هیچ اتصالی به سرور AVEVA PI
ساخته نمی‌شود، هیچ پایگاه داده و عنصر و ویژگی و
برچسبی خوانده نمی‌شود و هیچ تصویری گشوده نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای
است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده شش
نام سادهٔ مستند غایب مانده است (فهرست زیر) و
نامزد ردشدهٔ این گام با شمارش ثبت است تا بازشماری
روش‌ها در آینده اصلاحش کند: MQTT با سه نام غایب.

فازینگ سه‌بذری (بذرهای ۹۷۹ و ۱۹۷۹ و ۲۹۷۹) در
اسکریپت fuzz/fuzz979_avevapi.py در برابر مرجع
مستقل اجرا شد: در هر کیس جفت‌بُعد تازه و بُعد دوم
تصادفی ساخته شد و هر هشت نام با کد نوع و بُعدها و
TotalParams و چک‌سام و شمارهای رجیستری سنجیده شد؛
مرجع فرم بستهٔ مستقل پایتون خالص است و ماژول ext
را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد.

## نام‌های افزوده (۸)

afclient، listDatabases، selectDatabase، getElement، getAttributes، piclient، tags، viewer.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۶): findElementByName و findElementByPath و findElementByTemplate و findAttributeByPath و getRootElements و listSupportedUnits.
از پیش حاضر (۵): getChildren و getParent و read و write و readHistory؛ ساخته نشدند.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در بررسی)

afclients و listDatabasess و selectDatabases و getElements و getAttributess و piclients و tagss و viewers و afclientx و listDatabasesx و selectDatabasex و getElementx؛ غیبتشان در بررسی این گام پین شد.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ کلاینت PI Asset Framework مستند ساخته نمی‌شود و Connected صفر است.
- D2: listDatabases فقط در رجیستری می‌نشیند و هیچ پایگاه دادهٔ AF خوانده نمی‌شود؛ Connected صفر است.
- D3: selectDatabase فقط در رجیستری می‌نشیند و هیچ اتصالی به پایگاه دادهٔ AF ساخته نمی‌شود؛ Connected صفر است.
- D4: getElement فقط در رجیستری می‌نشیند و هیچ عنصر والد ویژگی AF خوانده نمی‌شود؛ Connected صفر است.
- D5: getAttributes فقط در رجیستری می‌نشیند و هیچ ویژگی عنصر AF خوانده نمی‌شود؛ Launched صفر است.
- D6: piclient فقط در رجیستری می‌نشیند و هیچ کلاینت PI Data Archive ساخته نمی‌شود؛ توابع مستند شیء کلاینت PI می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D7: tags فقط در رجیستری می‌نشیند و هیچ برچسب PI Data Archive خوانده نمی‌شود؛ Launched صفر است.
- D8: (مرز واقعی موتور): viewer فقط در رجیستری می‌نشیند و هیچ دادهٔ PI تصویر نمی‌شود، شش نام سادهٔ مستند غایب دیگر صادقانه مانده‌اند و هیچ سرور AVEVA PI واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
