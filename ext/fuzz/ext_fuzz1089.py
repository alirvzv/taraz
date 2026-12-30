"""گام ۱۰۸۹ — یادداشت پیاده‌سازی فازینگ containers.Map و dictionary.

این فایل ماژول اجرایی نیست؛ سند تصمیم‌های لاین ۲ برای لاین ۱ است تا
اصلاح هر ردهٔ نقص در mr.py از روی آن انجام شود. شاهد: fuzz/fuzz1089.py
(بذر 10891089)، ۴٬۶۱۸ مورد، ۳۰ ناهمخوانی در ۱۲ ردهٔ D01 تا D12؛
نگهبان tests/fuzz/test_fuzz1089.py هر ۱۲ رده را expectedFailure
سنجاق کرده است.

ترتیب پیشنهادی اصلاح (سنگین‌ترین نخست):
- D01 و D02 با هم: جست‌وجوی کلید گمشده در dictionary باید مقدار
  گمشدهٔ نوع مقدار را برگرداند (double ‏NaN، string ‏<missing>،
  logical ‏false، categorical تعریف‌نشده، datetime ‏NaT) و انتساب
  missing باید مدخل را حذف کند. اکنون اولی خطاست و دومی برای
  مقدار double خطا و برای مقدار string سکوت بی‌اثر است.
- D05: ValueType پیش‌فرض containers.Map با مقدارهای سلولی 'any'
  بماند؛ استنتاج نوع فقط با 'UniformValues',true. اکنون مقدار
  عددی سلولی ValueType را double می‌کند و درج ناهمگون را رد می‌کند،
  درحالی‌که Map تهی درست 'any' است.
- D06: با 'UniformValues',true خروجی values(m) آرایهٔ نوع مقدار
  باشد، نه سلول.
- D03 و D04: نحو جفتی dictionary(k1,v1,...,kN,vN) و تبدیل کلید
  char به string در سازنده.
- D07: KeyTypeهای single/int32/int64/uint32/uint64 در Map.
- D10 و D11: حفظ نوع کلید logical و single و مقدار single در
  dictionary (اکنون هر سه double می‌شوند).
- D12: مقدار categorical در سازندهٔ dictionary (اکنون شمارش
  مقدارها آن را ناهم‌شمار می‌بیند).
- D09: isequal دو dictionary برابر.
- D08: حذف تابع ساختگی lookup و ارجاع پیام‌های خطای dictionary
  به آن؛ متلب چنین تابعی ندارد و پس از D01 نیازی هم نیست.

سنجیده نشد (اوراکل آفلاین نامطمئن): remove کلید گمشده (در هر دو
سکوت است)، شکل خروجی d(keyArray) و isKey(d,keyArray) (ترتیب
سنجیده شد، شکل نه)، کلید رشته‌ای در containers.Map، کلید تکراری
سازنده (آخرین می‌ماند)، دسترسی نقطه‌ای m.keys و d.keys.

یادداشت گذرا: در نخستین پروب این گام، keys(m) روی Map کلیدعددی دو
بار IndexError پایتونی داد، اما پس از آن در ۳۰۰ مورد تصادفی و ۲۰
تکرار همان بازتولید و بازپخش توالی پروب، هرگز بازتولید نشد؛
سنجاق نشد و فقط این‌جا ثبت است.
"""


def register(H):
    # Lane 2 notes only: no new builtins, nothing registered.
    return {}
