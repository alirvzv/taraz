# گام ۱۰۰۷ — خانوادهٔ تجمعی و پنجرهٔ متحرک (لاین مسئله‌یابی)

## گزینش حوزه و شاهد

عنوان‌های `notes/fuzz/` بررسی شد: درون‌یابی گام ۲۹۸، FFT گام ۳۰۲ و
تاریخ و مدت گام ۳۵۴ پوشش دارند؛ از خانوادهٔ تجمعی
(`cumsum`/`cumprod`/`cummax`/`cummin`) و پنجرهٔ متحرک (`movmean` تا
`movvar`) هیچ یادداشتی نیست و جست‌وجوی `movmean`/`cummax` در
`notes/fuzz/` تهی است. پس همین خانواده برگزیده شد.

شاهد: `fuzz/fuzz1007.py`، بذر 1007007، ۹۰۰ مورد تصادفی در برابر
اوراکل مستقل پایتون خالص از معنای مستند متلب (اکتاو روی ماشین نیست؛
عددش ساخته نشد). بردار و ماتریس با NaN و Inf، هر دو بعد، جهت
`forward`/`reverse`، پرچم `omitnan`/`includenan`، پنجرهٔ فرد و زوج و
`[kb kf]`، هر چهار رفتار انتها (`shrink`/`fill`/عددی/`discard`) و
وزن `movstd`/`movvar` سنجیده شد. نگهبان:
`tests/fuzz/test_fuzz1007.py` — ۹ تست، OK با ۶ expectedFailure.

## نتیجه: ۲۴ ناهمخوانی در دو ردهٔ نقص

### D1 — `cumsum`/`cumprod` با `omitnan` در جای NaN، NaN می‌نشاند (۱۸ مورد)

معنای مستند (مثال رسمی MathWorks در صفحهٔ cumsum): NaN نادیده گرفته
می‌شود، در جای آن جمعِ جاری می‌نشیند و NaN پیشرو ۰ می‌دهد. تراز در
جای NaN مقدار NaN می‌گذارد، هرچند ادامهٔ جمع درست است:

```matlab
cumsum([1 NaN 3],'omitnan')   % تراز [1 NaN 4]، درست [1 1 4]
cumsum([NaN 1 2],'omitnan')   % تراز [NaN 1 3]، درست [0 1 3]
cumprod([2 NaN 3],'omitnan')  % تراز [2 NaN 6]، درست [2 2 6]
cumprod([NaN 2 3],'omitnan')  % تراز [NaN 2 6]، درست [1 2 6]
```

### D2 — `movmax`/`movmin` با `includenan` و انتهای `fill`، NaN پرکننده را نادیده می‌گیرد (۶ مورد)

```matlab
movmin([1 2 3],3,'includenan','Endpoints','fill')
% تراز [1 1 2]، درست [NaN 1 NaN]
movmax([3],5,'includenan','Endpoints','fill')
% تراز [3]، درست [NaN]
```

`movmean` همان ترکیب را درست اجرا می‌کند و `movmax` با NaN درون
داده زیر `includenan` نیز NaN می‌دهد؛ نقص فقط در NaN پرکنندهٔ
انتهاست.

هر دو رده نقص هسته‌اند و در `mr.py` می‌نشینند؛ لاین ۲ آن را دست
نمی‌زند. هر شش بازتولید کمینه با expectedFailure سنجاق شده و
ایشو-آماده است: «cumsum/cumprod omitnan: NaN position must carry
running total (identity when leading)» و «movmax/movmin includenan
ignores Endpoints fill NaN».

## آن‌چه سبز ثابت شد

جهت و بعد و خروجی شاخص `cummax`/`cummin` (نخستین جای اکسترمم)،
مرکز پنجرهٔ زوج، هر چهار رفتار انتها در `movmean`، پیش‌فرض‌های
NaN هر دو خانواده، پنجرهٔ تمام‌NaN زیر `omitnan` (`movsum` صفر و
`movmean` NaN) و وزن‌های `movstd`/`movvar`. یک ابهام مستند ثبت
می‌شود و نقص شمرده نشد: انحراف معیار تک‌عنصر Inf در تراز NaN است؛
مستندات «اسکالر صفر است» را بی‌قید می‌گوید ولی فرمول NaN می‌دهد،
پس اوراکل فرمول را گرفت.
