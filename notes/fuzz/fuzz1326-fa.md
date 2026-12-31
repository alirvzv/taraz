# فازینگ ۱۳۲۶ — رشته و متن، گذر بستن (لاین ۴)

**عددها:** اجرای عین `fuzz/fuzz1320.py` (همان بذر 13201320،
۱٬۹۵۹ مورد): نقص‌ها ۷۱۵ ← ۵۹۸. سه رده بسته شد، هر سه در
`ext/fuzz/` و بی‌دست‌زدن به `mr.py`: ‏D02 ‏۴۵←۰، ‏D15 ‏۳۶←۰،
‏D16 ‏۳۶←۰ (جمع ۱۱۷). بخش سبز ۱٬۱۸۰ مورد همچنان صفر
ناهمخوانی و O01 نامطمئن اوراکل همچنان ۵۰ از ۶۴ است؛ عنصرهای
سنجیده ۳٬۳۸۹←۳٬۷۴۲ شد چون موردهای بسته حالا به‌جای خطا مقدار
می‌دهند و عنصرعنصر سنجیده می‌شوند. اسکریپت `fuzz/fuzz1326.py`
(اجرای عین ۱۳۲۰ + گسترش)، نگهبان `tests/fuzz/test_fuzz1326.py`
(۷ تست: ۴ سبز، ۳ شکست موردانتظار P01) و در نگهبان ۱۳۲۰ سه تست
D02 و D15 و D16 از شکست موردانتظار درآمدند (۲۵ تست، ۱۶ شکست
موردانتظار). نام تازه ۱۱ تا: builtinها ۷٬۴۰۱←۷٬۴۱۲ در لحظهٔ
این اجرا (هماهنگ‌کننده بازبشمارد، لاین‌های موازی هم درخت را
دست می‌زنند).

قاعدهٔ این گذر: اصلاح فقط جایی نشست که مالکش `ext/fuzz/` است
یا نام غایب است و مالک ندارد؛ ثبت `ext_fuzz` اجازهٔ override
نام موجود ندارد و `mr.py` مال لاین سازگاری است. بقیهٔ رده‌ها
دقیق پین ماندند و مالک هر یک پایین نام برده شده است.

## بسته‌شده‌ها

- **D02 (۴۵←۰)** — نه سازندهٔ غایب `pattern` در
  `ext/fuzz/ext_fuzz1326.py` افزوده شدند:
  `characterListPattern` (با `n` و `min,max`)،
  `asManyOfPattern`، `optionalPattern`، `lookAheadBoundary`،
  `lookBehindBoundary`، `textBoundary`، `lineBoundary`،
  `regexpPattern` و `caseSensitivePattern`؛ به‌علاوهٔ
  `caseInsensitivePattern` که در فهرست D02 نبود ولی همان‌قدر
  غایب بود. `class` آن‌ها `'pattern'` است و در
  `contains`/`count`/`extract`/`erase`/`replace`/`split`/
  `startsWith`/`endsWith`/`matches` و
  `insertBefore`/`insertAfter` کار می‌کنند؛ ورودی سازنده‌ها
  pattern موجود `ext_compat1217` هم می‌تواند باشد
  (`asManyOfPattern(digitsPattern,2,3)`).
  `lookBehindBoundary(digitsPattern)` با بازنویسی هم‌ارز
  وجودی کار می‌کند (`X+` در نگاه‌به‌عقب با `X` و `X{m,n}` با
  `X{m}` هم‌ارز است). **بدهی صریح:** این pattern نوع دوم است،
  جدا از `PatternObject` در `ext_compat1217`؛ یکپارچه‌سازی
  با لاین سازگاری است و رهگیری `call_named` این ماژول فقط
  رفتار نوع تازه را فعال می‌کند.
- **D15 (۳۶←۰)** — ‏`%q` در `textscan`، در مالکش
  `ext/fuzz/ext_fuzz374.py`: regex تبدیل جدا برای textscan
  (قالب `fscanf` دست نخورد) و توکنایز نقل‌قول‌آگاه فقط وقتی
  قالب `%q` دارد، پس توکنایز موجود `%s` عوض نشده است. رشتهٔ
  نقل‌قول‌دار با فاصله و جداکنندهٔ درونش یک خانه می‌شود و
  نقل‌قول‌ها برداشته می‌شوند.
- **D16 (۳۶←۰)** — `textwrap` در `ext/fuzz/ext_fuzz1326.py`
  افزوده شد: ورودی سلول‌رشته‌ای یا آرایهٔ رشته‌ای، خروجی
  ستونی همان نوع، شکست حریصانه روی فاصله و پاراگراف‌های
  جداشده با خط تازه جدا شکسته می‌شوند.

## گسترش (۲۴۸ مورد سبز، ۲۴ پین تازه)

- E01 ‏(۱۴۰): سازنده‌ها عمیق‌تر — شمار دقیق و بازه‌ای
  `characterListPattern`، `asManyOfPattern` دقیق و بازه‌ای
  روی سازندهٔ تازه، `optionalPattern` با تهی، مرزهای
  نگاه‌به‌جلو/عقب و متن و خط (شمارش آغاز خط در متن چندخطی)،
  `regexpPattern`، حساسیت حروف هر دو سو، `class`/`isa` هر
  سازنده، و کاربرد در `erase`/`replace`/`insertBefore`/`split`.
- E02 ‏(۶۰): ‏`%q` عمیق‌تر — با `Delimiter` و جداکنندهٔ درون
  نقل‌قول، `%q` میانی قالب، `%*q` سرکوب‌شده، نقل‌قول تهی،
  آمیخته با `%s`.
- E03 ‏(۴۸): `textwrap` سلولی و رشته‌ای و چندعنصری و پهنای
  بزرگ‌تر از متن.
- P01 ‏(۲۴/۲۴ ناکام، در ۷۱۵ شمرده نشده): تیزکردن پین‌ها —
  ترکیب pattern با متن (`"a"+digitsPattern`، هر ۴)، ترکیب
  سازندهٔ تازه با `+` ‏(۴)، مرز سازندهٔ تازه در
  `extractBefore` ‏(۴)، `wildcardPattern(2)` ‏(۴) و
  `wildcardPattern(1)` ‏(۴) که مستندند ولی
  `ext_compat1217` ورودی را رد می‌کند، و `maskedPattern`
  غایب (۴) که در فهرست D02 نبود.

## پین‌مانده‌ها با مالک (۵۹۸)

| رده | پیش | پس | مالک |
|---|---|---|---|
| D01 ترکیب `pattern` با `+` و `\|` | ۴۰ | ۴۰ | عملگر ساختار در `mr.py` + `PatternObject` در `ext/compat/ext_compat1217.py` |
| D03 مرز pattern در استخراج و `strip` | ۴۲ | ۴۲ | `ext/phase/ext_phase367_extract.py`، `ext/compat/ext_compat217.py`، `strip` در `mr.py` |
| D04 `extractBetween` فقط نخستین | ۴۰ | ۴۰ | `ext/phase/ext_phase367_extract.py` |
| D05 تبدیل درون سلول/ساختار/جدول | ۴۲ | ۴۲ | `ext/compat/ext_compat217.py` |
| D06 `fillmissing` رشته‌ای | ۳۶ | ۳۶ | `ext/phase/ext_phase576_fillmissing.py` + `ext/compat/ext_compat1098.py` |
| D07 `mode` رشته‌ای | ۳۶ | ۳۶ | `mr.py` |
| D08 خروجی چندگانهٔ `regexp` بی‌گزینه | ۴۰ | ۴۰ | `mr.py` |
| D09 جایگزینی پویای `regexprep` | ۳۶ | ۳۶ | `mr.py` |
| D10 جفت‌کردن `compose` چندآرگومانی | ۴۰ | ۴۰ | `ext/compat/ext_compat217.py` |
| D11 نمایهٔ آکولادی رشته | ۳۶ | ۳۶ | `mr.py` |
| D12 سطرهای ماتریس نویسه‌ای `base2dec` و خویشان | ۳۶ | ۳۶ | `base2dec` در `ext/compat/ext_compat385.py`، `hex2dec`/`bin2dec` در `mr.py` |
| D13 `strfind` اسکالر سلولی | ۳۶ | ۳۶ | `mr.py` |
| D14 اسکن‌ست `sscanf` | ۳۶ | ۳۶ | `mr.py` |
| D17 فروپاشی سطر نخست ماتریس نویسه‌ای | ۴۲ | ۴۲ | `reverse` در `ext/phase/ext_phase367_extract.py`، `upper`/`lower` در `ext/compat/ext_compat461.py`، `sprintf` در `ext/compat/ext_compat1088.py`، `strtrim`/`deblank`/`strlength` در `mr.py` |
| D18 `wildcardPattern` صفر-یا-بیشتر | ۳۶ | ۳۶ | `ext/compat/ext_compat1217.py` (`.*` به‌جای تک‌نویسه، و `wildcardPattern(n)` رد می‌شود) |
| D19 `sscanf` فقط-`%s` نویسه‌ای | ۲۴ | ۲۴ | `mr.py` |

سنگین‌ترین پین‌ها D03 و D05 و D17 هر یک ۴۲ و پس از آن D01 و
D04 و D08 و D10 هر یک ۴۰ است. گام بعدی لاین سازگاری از همین
جدول است؛ D18 ارزان‌ترین است (یک regex و پذیرفتن `n` در
`ext_compat1217`) و D01 با D03 و یکپارچه‌سازی دو نوع pattern
یک بسته‌اند.

## ادعانشده‌ها

شکستن واژهٔ بلندتر از پهنا در `textwrap` (واژه سالم می‌ماند و
خط از پهنا می‌گذرد)، نحو بازه در `characterListPattern`،
معناشناسی `maskedPattern` فراتر از بودنش، گزینهٔ `IgnoreCase`
با pattern تازه، و `extract`/`split` با pattern روی آرایهٔ
رشته‌ای غیراسکالر ادعا نشدند. متن خطاها و قالب نمایش هم نه.
