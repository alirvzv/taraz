# فازینگ ۱۰۹۴ — خانوادهٔ `table` و `timetable` (لاین ۲)

**عددها:** ۸٬۵۷۸ مورد، ۴۲ ناهمخوانی در ۲۰ کلاس نقص (D01 تا D20). بذر 10941094، اسکریپت `fuzz/fuzz1094.py`، نگهبان `tests/fuzz/test_fuzz1094.py` (۲۳ تست: ۳ سبز، ۲۰ شکست موردانتظار). جدول و جدول زمانی هر دو حاضر و غنی‌اند؛ یافتهٔ «نبودن» نیست.

## روش و شاهد

شاهد مستقل معنای مستند متلب است (صفحات MathWorks برای `table` و `timetable` و `sortrows` و خانوادهٔ join و `vartype` و `retime` و `synchronize` و `fillmissing` و `isregular` و `horzcat` و `issorted` و `isequal`)؛ چند گزارهٔ نامطمئن در همین اجرا با مستندات زنده وارسی شد و سه حدس نخستین من رد شد و سنجاق نشد: الحاق افقی نام تکراری در متلب نیز خطاست، پسوند `_Tleft`/`_Tright` در outerjoin درست است، و `ismissing(T)` آرایهٔ منطقی برمی‌گرداند نه جدول. دو لایه سنجش: (۱) پروب‌های مستند؛ (۲) مدل‌های تصادفی پایتونی — ۲۲۰ جدول `sortrows` (تساوی، NaN، جهت‌های آمیخته، پایداری)، ۱۶۰ جدول head/tail و نمایه‌سازی، ۱۶۰ جفت innerjoin/outerjoin با مقایسهٔ چندمجموعه‌ای، ۱۲۰ جدول `unique`، ۱۲۰ درون‌یابی `retime` خطی — که هر پنج مدل صفر ناهمخوانی دادند.

سنجیده نشد، چون اوراکل آفلاین نامطمئن یا وابسته به نسخه بود: حساب جدولی `sum(T)`، زمان سطر عددی در timetable، انتساب `TT.Properties.RowTimes`، `groupcounts(T)` بی‌گروه، ترتیب دقیق سطرهای innerjoin/outerjoin (چندمجموعه سنجیده شد؛ ترتیب join که از جدول چپ پیروی می‌کند سنجیده شد).

## آن‌چه آزموده شد و صفر ناهمخوانی داشت

- ساخت و شکل: `height`/`width`/`size`/`numel`/`isempty`، متغیر چندستونی یک متغیر شمرده می‌شود، نام ورودی و یکتاسازی نام تکراری ورودی (`a` و `a_1`)، نام نامعتبر به‌مثابه شناسه (`'1A'`)، حفظ کلاس `int32`/`single`/`string`/`cell`، خطای نام متغیر و نام سطر تکراری و ارتفاع ناهمسان، `exist` برابر ۵.
- head/tail: پیش‌فرض ۸ سطر، برش به ارتفاع، صفر سطر، خطای منفی، حفظ نام سطر.
- نمایه‌سازی و انتساب: `T.Var` و `T(rows,vars)` و `T{rows,vars}` و نام سطر و `end` و نمایهٔ منطقی و تکرار سطر، ساخت متغیر تازه با اسکالر گسترش‌یافته، حذف سطر و متغیر با `[]`، رشد با سطر گمشدهٔ NaN، معنای مقداری.
- `sortrows`: پایداری، NaN در صعودی آخر و در نزولی نخست، `MissingPlacement`، جهت جداگانهٔ هر متغیر، خروجی نمایه، مرتب‌سازی cellstr و string و categorical و logical و datetime.
- الحاق و مجموعه: vertcat با تطبیق نام متغیر در هر ترتیب، خطای نام تکراری در horzcat و ناهم‌نامی در vertcat، `unique` مرتب و `'stable'` و NaNهای جدا، `ismember`/`setdiff`/`intersect`/`union` سطری.
- joinها: innerjoin چندبه‌چند، outerjoin با پرکردن NaN و پسوند `_Tleft`/`_Tright` و `Type` چپ و نمایه‌های ileft/iright با صفر، خطای کلید تکراری راست و پوشش نداشتن کلید چپ در join، `LeftKeys`/`RightKeys`، خروجی نمایهٔ join.
- جابه‌جایی و تبدیل و گمشده: `removevars`/`renamevars`/`movevars`/`splitvars`/`mergevars` (نام پیش‌فرض `Var1` درست است)/`addvars` با Before، `convertvars` به string و categorical و با دستهٔ تابع، `vartype` در movevars و convertvars، `rmmissing` و `DataVariables`، `ismissing`، `standardizeMissing`، `groupsummary` با `GroupCount`، نام‌های `stack`، `table2array`/`array2table`/`struct2table`/`table2struct`.
- timetable: زمان سطر تکراری، `retime` خطی و `'regular'` با TimeStep، `synchronize` اشتراک، زیرنویس `timerange` و `withtol`، `table2timetable`/`timetable2table`، زمان datetime، حفظ کلاس در tail.

## کلاس‌های نقص (۴۲ ناهمخوانی)

| کلاس | شمار | بازتولید کمینه | تراز | متلب |
|---|---|---|---|---|
| D01 گزینشگر vartype | ۳/۳ | `T(:,vartype('numeric'))` | خطا؛ در removevars نیز | زیرجدول متغیرهای عددی |
| D02 سازندهٔ Size/VariableTypes | ۳/۳ | `table('Size',[3 2],'VariableTypes',{'double','string'},'VariableNames',{'A','B'})` | خطا؛ `'Size'` متغیر می‌شود | جدول ۳×۲ پیش‌تخصیص‌یافته |
| D03 زمان سطر نامرتب | ۲/۲ | `timetable(seconds([1;0]),[20;10])` | خطا | پذیرفته؛ `sortrows(TT)` بر زمان سطر مرتب می‌کند |
| D04 مرتب‌سازی با نام سطر | ۲/۲ | `sortrows(T,'RowNames')` | خطا | مرتب بر نام سطرها |
| D05 fillmissing جدولی | ۳/۳ | `fillmissing(T,'previous')` | خطا | جدول پرشده |
| D06 روش تجمیعی retime | ۲/۲ | `retime(TT,'daily','sum')` | خطا | تجمیع روزانه |
| D07 isregular جدول زمانی | ۲/۲ | `isregular(TT)` | خطا | `true`/`false` |
| D08 join با نام سطر | ۳/۳ | `innerjoin(T,U)` با RowNames مشترک | join خطا، innerjoin متغیر راست را می‌اندازد، outerjoin ارتفاع ۴ به‌جای ۳ | کلید، برچسب سطرهاست |
| D09 دسترسی T.Variables | ۲/۲ | `y=T.Variables` | خطای خواندن؛ نوشتن متغیر عادی می‌سازد | محتوای جدول |
| D10 issorted جدولی | ۳/۳ | `issorted(T)` و `issorted(TT)` | خطا | `true`/`false` |
| D11 جدول تودرتو | ۲/۲ | `table(U,[3;4],'VariableNames',{'N','B'})` | خطا؛ `addvars(T,table(...))` نیز | متغیر جدولی پذیرفته |
| D12 تطبیق نام سطر در horzcat | ۲/۲ | `[T U]` با RowNames وارونه | موقعیتی، بی‌تطبیق؛ نام‌های ناهم‌پوشان نیز پذیرفته | تطبیق با نام سطر؛ ناهم‌پوشان خطا |
| D13 نام سطر تکراری در vertcat | ۱/۱ | `[T;U]` با نام سطر مشترک `b` | سکوت، نام تکراری می‌ماند | خطا |
| D14 زیرنویس زمان سطر | ۲/۲ | `TT(seconds(10),:)` | خطا | سطر آن زمان |
| D15 isequal جدولی | ۲/۲ | `isequal(T,U)` دو جدول یکسان | `0`؛ `isequaln` نیز | `1` |
| D16 ارتفاع جدول بی‌متغیر | ۲/۲ | `size(T(:,[]))` | `[0 0]` | `[2 0]` |
| D17 istabular | ۲/۲ | `istabular(T)` | تابع تعریف‌نشده | `true` |
| D18 synchronize منظم | ۱/۱ | `synchronize(TT,TT,'regular','TimeStep',seconds(5),'linear')` | خطا | شبکهٔ منظم ۵ثانیه‌ای |
| D19 پرکردن unstack | ۱/۱ | ترکیب گمشده در `unstack(T,'V','S')` | `0` | `NaN` |
| D20 کلید تهی 0×0 در join | ۲/۲ | `innerjoin(table([],[],...),R,'Keys','K')` | خطا؛ صورت `zeros(0,1)` درست کار می‌کند | جدول صفرسطری |

یادداشت رده‌ها: سنگین‌ترین‌ها D03 و D08 و D12 هستند، چون بی‌صدا یا با خطای گمراه‌کننده دادهٔ درست را خراب می‌کنند — D12 مقدارها را به سطر نادرست می‌چسباند و D03 راه مستند `sortrows(TT)` را دست‌نیافتنی می‌کند. D01 دو چهره دارد: `vartype` در movevars و convertvars کار می‌کند و فقط در زیرنویس و removevars می‌شکند، پس گزینشگر هست و سیم‌کشی‌اش ناقص است. D20 از مدل تصادفی درآمد: هر ۷۲ شکست join تصادفی از همین رده بود و با ستون تهی درست `zeros(0,1)` صفر شد.

اصلاح همه با لاین ۱ است؛ این لاین فقط یافت و سنجاق کرد: ۲۰ تست `expectedFailure` در نگهبان، تا با اصلاح هر رده به‌صورت unexpected success آشکار شود و برداشته شود.
