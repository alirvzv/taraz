# فازینگ ۱۰۸۹ — خانوادهٔ `containers.Map` و `dictionary` (لاین ۲)

**عددها:** ۴٬۶۱۸ مورد، ۳۰ ناهمخوانی در ۱۲ کلاس نقص (D01 تا D12). بذر 10891089، اسکریپت `fuzz/fuzz1089.py`، نگهبان `tests/fuzz/test_fuzz1089.py` (۱۶ تست: ۴ سبز، ۱۲ شکست موردانتظار). این خانواده هرگز موضوع فازینگ نبوده است؛ در یادداشت‌های فاز پیشین فقط نامش آمده (۵۷۸ و ۸۹۵). `categorical` گام ۳۵۸ و `datetime` گام ۱۰۵۷ سنجیده شده بودند، پس کنار گذاشته شدند.

## روش و شاهد

شاهد مستقل معنای مستند متلب است (صفحات MathWorks برای `containers.Map` و `dictionary` و توابع پیرامونشان). دو لایه سنجش: (۱) پروب‌های مستند، هر رفتار یک مورد؛ (۲) ۲۰۰ توالی عملیات تصادفی بذردار (درج، به‌روزرسانی، حذف، `isKey`، شمارش، `keys`/`values`) در برابر مدل پایتونی معنای مستند — Map کلیدحرفی با کلید مرتب، dictionary رشته‌ای با ترتیب درج، dictionary عددی و Map عددی — که هر چهار مدل صفر ناهمخوانی دادند.

سنجیده نشد، چون اوراکل آفلاین نامطمئن بود: `remove` کلید گمشده (در هر دو سکوت است)، شکل خروجی `d(keyArray)` و `isKey(d,keyArray)` (ترتیب سنجیده شد، شکل نه)، کلید آرایهٔ رشته‌ای در `containers.Map` (تراز `KeyType` را `char` و `keys` را سلول می‌دهد)، کلید تکراری سازنده (آخرین مقدار می‌ماند)، دسترسی نقطه‌ای `m.keys` و `d.keys`.

## آن‌چه آزموده شد و صفر ناهمخوانی داشت

- Map: مرتب‌سازی کلید حرفی (`A` پیش از `a`، `a10` پیش از `a2`) و عددی، `values(m,keySet)` با ترتیب خواسته‌شده، معنای دسته‌ای (handle)، `Count`/`length`/`isempty`/`size`/`numel`/`class`/`KeyType`، `ValueType` تهی `'any'` و درج ناهمگون در Map تهی، `remove` تکی و سلولی، `isKey` تکی و سلولی با کلاس `logical`، خطای کلید گمشده و کلید `NaN`، `isequal` دو Map جدا نادرست، `exist` برابر ۸.
- dictionary: ترتیب درج و ماندن جای کلید هنگام به‌روزرسانی و رفتن به انتها پس از حذف و درج دوباره، معنای مقداری (value semantics)، `keys`/`values` ستونی، `entries` با ستون‌های `Key`/`Value`، کلید `datetime` و `categorical`، `configureDictionary` و `isConfigured`، پیکربندی با نخستین انتساب، خطای کلید `NaN` و نوع ناشناخته و مقدار ناهم‌نوع، ذخیرهٔ مقدار `NaN`، `exist` برابر ۵.

## کلاس‌های نقص (۳۰ ناهمخوانی)

| کلاس | شمار | بازتولید کمینه | تراز | متلب |
|---|---|---|---|---|
| D01 کلید گمشده در dictionary | ۴/۴ | `d=dictionary(["a";"b"],[1;2]); d("zz")` | خطا | `NaN` (مقدار گمشده) |
| D02 انتساب missing | ۲/۲ | `d("a")=missing; numEntries(d)` | خطا (double) یا سکوت بی‌اثر (string) | حذف مدخل، شمار ۱ |
| D03 نحو جفتی dictionary | ۳/۳ | `dictionary("a",1,"b",2)` | خطا | dictionary دو مدخلی |
| D04 کلید char در dictionary | ۲/۲ | `d=dictionary('a',1); class(keys(d))` | `'cell'` | `'string'` |
| D05 ValueType پیش‌فرض Map | ۳/۳ | `m=containers.Map({'a','b'},{1,2}); m.ValueType` | `'double'` و رد درج ناهمگون | `'any'` |
| D06 values با UniformValues | ۳/۳ | `class(values(m))` با `'UniformValues',true` | `'cell'` | `'double'`/`'logical'` |
| D07 KeyType صحیح و single در Map | ۵/۵ | `containers.Map('KeyType','int32',...)` | خطا | پذیرفته |
| D08 تابع ساختگی lookup | ۱/۱ | `exist('lookup')` | `5` | `0` |
| D09 isequal دو dictionary | ۲/۲ | `isequal(dictionary(["a"],[1]),dictionary(["a"],[1]))` | `0` | `1` |
| D10 کلید logical در dictionary | ۲/۲ | `d=dictionary([true;false],[1;2]); d(true)` | خطا؛ کلیدها double شده‌اند | `1` |
| D11 حفظ single در dictionary | ۲/۲ | `class(keys(dictionary(single([1;2]),[10;20])))` | `'double'` | `'single'` |
| D12 مقدار categorical | ۱/۱ | `dictionary(["a";"b"],categorical({'x';'y'}))` | خطای ناهم‌شماری | dictionary دو مدخلی |

یادداشت رده‌ها: D01 سنگین‌ترین است، چون قرارداد اصلی dictionary در برابر Map همین است — Map خطا می‌دهد، dictionary مقدار گمشده برمی‌گرداند — و پیام خطای تراز کاربر را به `lookup(d,key,fallback)` می‌فرستد که تابع ساختگی D08 است و در متلب نیست. D02 دو چهره دارد: مقدار double خطا می‌گیرد و مقدار string بی‌صدا هیچ نمی‌کند، چون `missing` خودش رشته است. D05 فقط وقتی رخ می‌دهد که Map با مقدار سلولی ساخته شود؛ Map تهی درست `'any'` می‌ماند.

یادداشت گذرا: در نخستین پروب این گام، `keys(m)` روی Map کلیدعددی دو بار `IndexError` پایتونی داد، اما پس از آن در ۳۰۰ مورد تصادفی کلیدعددی، ۲۰ تکرار همان بازتولید و بازپخش کامل توالی پروب، هرگز بازتولید نشد؛ سنجاق نشد و فقط ثبت است.

اصلاح همه با لاین ۱ در `mr.py` است؛ این لاین فقط یافت و سنجاق کرد: ۱۲ تست `expectedFailure` در نگهبان، تا با اصلاح هر رده به‌صورت unexpected success آشکار شود و برداشته شود. ترتیب پیشنهادی اصلاح در `ext/fuzz/ext_fuzz1089.py` است.
