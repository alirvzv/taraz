# گام ۸۲۹ — سازگاری HDL Verifier (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz826-fa.md در
ext_compat829.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (mvl2dec و notifyMatlabServer و hdlsimmatlab
و hdlsimmatlabsysobj و matlabcp و matlabtb و
vsimmatlab و vsimmatlabsysobj، از شانزده نام سادهٔ
مستند ساخته‌نشدهٔ کاتالوگ گام ۸۲۶؛ غیبت هر شانزده نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۵۱۳
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است —
هنگام بازاجرا ۶۵۲۹ بود و لاین موازی ext_fuzz830 نیز
حاضر است؛ افزودهٔ این فایل دقیقاً ۸ است) و ۸ override
(هر ۸ نام گام ۸۲۶)؛ ثبت با glob خودکار ext_compat*
پس از ext_fuzz826، mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد. منابع رسمی نام‌های تازه (خوانده‌شده
۲۰۲۶-۱۲-۲۸):
https://www.mathworks.com/help/releases/R2023a/
hdlverifier/matlab-cosimulation.html?s_tid=CRUX_lftnav
(فهرست MATLAB Cosimulation و شرح hdlsimmatlab و
hdlsimmatlabsysobj و vsimmatlab و vsimmatlabsysobj و
matlabcp و matlabtb و notifyMatlabServer)؛
https://in.mathworks.com/help/hdlverifier/
referencelist.html?type=function&category=
algorithm-verification&s_tid=CRUX_topnav (شرح
notifyMatlabServer و matlabcp و matlabtb)؛
https://www.mathworks.com/help/hdlverifier/ug/
set-up-matlab-hdl-simulator-connection.html (بارگذاری
نمونه با vsimmatlab یا hdlsimmatlab و اتصال با
matlabtb یا matlabcp)؛
https://ch.mathworks.com/help/hdlverifier/ref/
vsimmatlab.html (vsimmatlab instance در ModelSim)؛
http://in.mathworks.com/help/hdlverifier/ref/
vsimmatlabsysobj.html (همان برای شیء System و گزینهٔ
‎-socket)؛ و https://www.mathworks.com/help/releases/
R2023a/hdlverifier/ug/data-type-conversions.html
(mvl2dec بی‌علامت و mvl2dec(val,true) علامت‌دار، فقط
نویسه‌های ‎'0' و ‎'1').
سبد فازینگ گام ۸۲۶ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۲۶ ماند. هیچ
شبیه‌ساز HDL آغاز نشد، هیچ سروری برپا و هیچ اتصال و
بارگذاری و زمان‌بندی‌ای انجام نگردید و هیچ موفقیتی
جعل نشد: Launched و Connected همیشه صفرند. هستهٔ
واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها واقعاً
در آن ذخیره می‌شوند (Stored یک و NumCompatSettings
شمار همان جفت بُعد و TotalNumModels جمع NumModels
اصلی و آن شمار) و mvl2dec و dec2mvl واقعاً روی ورودی
حساب می‌شوند (DecimalValue و TruncatedValue و
BitCount از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۲۶ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Simulator متن واقعی شبیه‌ساز و شمارهای
رجیستری سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار
رجیستری‌اند نه شیء System یا دستهٔ آغاز یا بردار
نویسه‌ای مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: hdlcosim میدان HasSystemObject صفرِ
صادقانه و نشاندن در رجیستری سازگاری را دارد؛ شیء
HDLCosimulation با ویژگی‌های نام‌دار ساخته نمی‌شود و
Launched صفر ماند و سنجاق ماند. D3 نیمه‌بسته: vsim
و nclaunch و launchVCS میدان Simulator واقعی
(ModelSim و Xcelium و VCS) و HasSimulatorProcess
صفرِ صادقانه و نشاندن سازگاری را دارند؛ هیچ
شبیه‌سازی آغاز نمی‌شود و Launched صفر ماند و سنجاق
ماند. D4 نیمه‌بسته: hdldaemon میدان HasServer صفرِ
صادقانه و نشاندن سازگاری را دارد؛ سرور MATLAB روی
حافظهٔ مشترک یا سوکت برپا نمی‌شود و Connected صفر
ماند و سنجاق ماند. D5 نیمه‌بسته: pingHdlSim و
waitForHdlClient میدان‌های Timeout و EventID واقعیِ
ورودی و Blocked صفرِ صادقانه و نشاندن سازگاری را
دارند؛ بر رویداد شبیه‌ساز زنده نگه نمی‌دارند و
Connected صفر ماند و سنجاق ماند. D6 نیمه‌بسته:
dec2mvl میدان‌های Value و Width واقعی و
TruncatedValue و BitCount حساب‌شده از خود ورودی و
نشاندن سازگاری را دارد و mvl2dec مستندِ وارون آن
ساخته شد و واقعاً حساب می‌کند؛ بردار نویسه‌ای دودویی
برنمی‌گردد و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs صفرِ
صادقانه و نشاندن سازگاری را دارند؛ آغازگرهای مستند
گزینهٔ رشته‌ای و نام-مقدار نمی‌گیرند و Launched صفر
ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و mvl2dec واقعاً روی داده حساب می‌شود؛ هشت نام مستند
دیگر (breakHdlSim و cosimulationConfiguration و
hdlsimulink و tclHdlSim و vsimulink و filProgramFPGA
و cosimWizard و filWizard) در ماندهٔ برچسب‌خورده
ماندند و ساخته نشدند و هیچ هم‌شبیه‌سازی واقعی‌ای
انجام نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (mvl2dec فقط رشتهٔ ‎'0'
و ‎'1' و پرچم علامت اسکالر اختیاری می‌گیرد و عدد
دهدهی در DecimalValue می‌نشیند؛ notifyMatlabServer
فقط eventID و پورت اختیاری می‌گیرد و چیزی فرستاده
نمی‌گردد؛ hdlsimmatlab و hdlsimmatlabsysobj و
matlabcp و matlabtb و vsimmatlab و vsimmatlabsysobj
فقط نام نمونه و پورت اختیاری می‌گیرند و آرگومان‌های
خط فرمان شبیه‌ساز شبیه‌سازی نشد)، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Simulator و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasSystemObject و
HasSimulatorProcess و HasServer و Timeout و EventID
و Blocked و Value و Width و TruncatedValue و
BitCount و NumBits و Signed و DecimalValue و
UnsignedValue و Port و Sent و InstanceLength و
Loaded و Associated و Scheduled و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz826 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۲۶ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۵۹٬۲۲۰ عنصر، ناهمخوانی ۰، سه بذر ۸۲۹
و ۱۸۲۹ و ۲۸۲۹، در برابر مرجع تحلیلی مستقل سبد گام
۸۲۶ و متن‌های واقعی نوع و شیوه و شبیه‌ساز و شمارهای
رجیستری سازگاری و حساب واقعی تبدیل‌های mvl2dec و
dec2mvl و چک‌سام و صفرهای Launched و Connected؛
بازاجرای سبد ۸۲۶: ۲۷۰ کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی
۰.
نگهبان test_compat829: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، شیء hdlcosim، آغاز شبیه‌ساز،
سرور hdldaemon، نگه‌داشتن ping و wait، بردار
dec2mvl، نحو نام-مقدار، مانده و مرز موتور) و
test_fuzz826: ۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو
۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
