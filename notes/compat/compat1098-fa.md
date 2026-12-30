# گام ۱۰۹۸ — بستن رده‌های table/timetable فازینگ ۱۰۹۴

لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰. مالکیت: فقط
`ext/compat/ext_compat1098.py` (تازه)،
`tests/compat/test_compat1098.py` (تازه)، همین یادداشت، و
برگرداندن پین‌های `tests/fuzz/test_fuzz1094.py`. `mr.py`
دست نخورد (لاین سرعت مالکش بود)؛ هیچ کلاسی به تغییر mr.py
نیاز نداشت. کامیت با هماهنگ‌کننده است.

## شاهد

همان اسکریپت `fuzz/fuzz1094.py` با همان بذر 10941094، پیش
و پس روی همین ماشین:

- پیش: ۸٬۵۷۸ مورد، ۴۲ ناهمخوانی، ۲۰ کلاس.
- پس: ۸٬۵۷۸ مورد، ۸ ناهمخوانی، ۵ کلاس — هر ۸ مورد
  اوراکل‌نادرستِ ردشده‌اند (زیر)، نه نقص باز.

شمار تابع‌ها: ۷٬۱۸۵ پیش از این گام؛ این گام فقط `istabular`
را افزود (+۱). شمار زندهٔ درخت هنگام تحویل ۷٬۱۸۷ بود چون
لاین موازی هم‌زمان یک تابع دیگر افزوده بود.

## داوری

سند MathWorks در همین اجرا خوانده شد؛ Octave/Julia روی این
ماشین نیست و عددی از آن‌ها ساخته نشد.

بسته‌شده (نقص واقعی، ۱۷ کلاس؛ D01 و D08 و D10 و D11 بخشی):
D01 زیرنویس `T(:,vartype(...))` و `T{:,vartype(...)}` با
تشخیص نوع درست بر پایهٔ dtype؛ D02 سازندهٔ
`table/timetable('Size',[m n],'VariableTypes',{...})` با
گزینه‌های VariableNames و DimensionNames و RowNames و
RowTimes و StartTime+TimeStep و SampleRate و متادیتا؛ D03
زمان سطر نامرتب timetable (سند: مرتب بودن لازم نیست) و
`sortrows(TT)`؛ D04 `sortrows(T,'RowNames')` و نام بُعد سطر
در vars، با جهت هر کلید و MissingPlacement و خروجی شاخص؛
D05 `fillmissing` روی table/timetable با DataVariables و
خروجی TF جدولی و SamplePoints از زمان سطرها؛ D06 تجمیع
retime (mean/sum/prod/min/max/count/firstvalue/lastvalue و
دستگیرهٔ تابع) و گام‌های ازپیش‌تعریف‌شدهٔ secondly تا yearly
و `'regular'` با TimeStep/SampleRate و IncludedEdge و
fillwithconstant و spline/pchip/makima؛ D07
`isregular(TT)`؛ D08 صورت مستند `'Keys','Row'` (و
LeftKeys/RightKeys) در innerjoin/outerjoin/join؛ D09 خواندن
و نوشتن `T.Variables` (متغیری به نام Variables مقدم است)؛
D11 متغیر جدولی تودرتو در سازنده و addvars؛ D12 تطبیق نام
سطر در horzcat، خطای نام‌های ناهم‌پوشان، و حفظ timetable
در الحاق افقی (تطبیق زمان سطرها با بازچینی) و عمودی؛ D13
خطای نام سطر تکراری در vertcat؛ D14 زیرنویس زمان سطر
`TT(seconds(10),:)` و `TT(datetime(...),:)` با تطبیق دقیق
و خطا در نبودن؛ D15 `isequal/isequaln` جدولی (نام متغیر و
سطر و بُعد و زمان سطر و محتوا)؛ D16 ارتفاع زیرجدول
بی‌متغیر (`size(T(:,[]))` برابر [2 0]، removevars همه و
head/tail هم)؛ D17 `istabular`؛ D19 ترکیب گمشدهٔ unstack
با NaN (نه صفر)؛ D20 کلید تهی 0x0 در joinها.

ردشده (اوراکل نادرست؛ رفتار مستند نگه داشته و در نگهبان
سنجاق شد، ۸ ناهمخوانی بازمانده):
- D01 در removevars (۱): سند نوع vars را string و char و
  cell و pattern و numeric و logical می‌داند؛ vartype در آن
  نیست (برخلاف movevars/convertvars). همچنان خطاست.
- D08 صورت پیش‌فرض (۳): کلید پیش‌فرض متغیرهای هم‌نام است،
  نه نام سطر؛ نام سطر فقط با `'Keys','Row'`.
- D10 جدول ساده (۲): سند issorted نوع ورودی را timetable
  می‌داند و table در فهرست نیست؛ برای جدول issortedrows
  هست. `issorted(TT)` بسته شد، `issorted(T)` خطاست.
- D11 در addvars (۱): ورودی جدولی یک متغیر تودرتو می‌شود
  (Var3) و دسترسی درست `.Var3.C` است، نه `.C`.
- D18 (۱): ترتیب مستند
  `synchronize(TT1,TT2,'regular',method,'TimeStep',dt)` است
  و نام تکراری Var1_1/Var1_2 می‌شود؛ صورت فازینگ خطاست.

## سازوکار

ext_compat1098 در ترتیب بارگذاری الفبایی پیش از
ext_compat181 تا 996 می‌نشیند، پس override بازگشتی برای
نام‌های مالکِ آن ماژول‌ها (innerjoin و outerjoin و unstack
و horzcat و vertcat و synchronize و table و timetable) کار
نمی‌کند؛ اصلاح‌ها پچ روی helperهای mr.py و متدهای
Interpreter و رهگیری call_named و eval_call و exec_lassign
در همان فایل‌اند. نکتهٔ اثبات‌شده: تعریف دوم `_assign_path`
در ext_compat361 فیلد تکی را بی‌واگذاری متغیر می‌نویسد، پس
نوشتن `T.Variables` یک سطح بالاتر در exec_lassign گرفته شد.

محدودیت‌های صادقانه: تجمیع retime مقدار گمشده را در
mean/sum/prod/min/max پخش می‌کند و count شمار مقدارهای
نامفقود bin است؛ bin تهی برای sum صفر و prod یک و count
صفر و بقیه گمشده است. firstvalue/lastvalue مقدار سطر
نخست/واپسین bin است حتی اگر گمشده باشد. در fillmissing
جدولی، نوع‌های بیرون از عددی و datetime و duration و
string و categorical و cellstr دست‌نخورده می‌مانند. وابستگی
تازه جز numpy نیست؛ scipy فقط از مسیر lazy موجود برای
spline/pchip/makima.

## آزمون‌ها

- `tests/compat/test_compat1098.py`: ۲۵ آزمون، سبز.
- `tests/fuzz/test_fuzz1094.py`: ۲۳ آزمون، سبز؛ هر ۲۰ پین
  expectedFailure برگشت و سه آزمون صورت ردشده (D08 و D10 و
  D18) رفتار مستند را ادعا می‌کنند.
- مجموعهٔ کامل core اجرا نشد (با هماهنگ‌کننده است).

## تعارض بیرون از مالکیت

`tests/compat/test_compat213.py` خط ۴۶۸
(`test_vartype_errors`) هنوز ادعا می‌کند زیرنویس vartype
خطا می‌دهد؛ اکنون کار می‌کند و آن آزمون یک شکست دارد.
هماهنگ‌کننده به‌روزش کند (سربرگ همان فایل و دلیل رد
MergeAsTable در mergevars نیز کهنه شده‌اند؛ نمایش جدول
تودرتو با disp سنجیده شد و نریخت).
