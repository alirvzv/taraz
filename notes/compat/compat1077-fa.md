# گام ۱۰۷۷ — حفظ کلاس single در جبر خطی چگال (لاین ۱ سازگاری)

## نقص و شاهد

ردهٔ D1 فازینگ ۱۰۷۳ (`notes/fuzz/fuzz1073-fa.md`): بیست کیس،
همهٔ آن‌ها افتادن کلاس single به double در det/norm/trace/cond/
rcond/dot/cross/logm/schur/hess/null/orth/balance/normest/
condest و تقسیم آمیختهٔ single/double در هر دو ترتیب.
بازتولید کمینه: `class(det(single([2 0;0 3])))` → `'double'`؛
متلب و Octave 8.4.0 هر دو `'single'`.

شاهد، همان اسکریپت فازر با همان بذر، پیش و پس از اصلاح:
`fuzz/fuzz1073.py` از **۹۸۲ اجرا، ۳٬۷۰۷ کیس، ۲۹ ناهمخوانی**
به **۹۸۲ اجرا، ۳٬۷۰۷ کیس، ۹ ناهمخوانی** رسید؛ بخش single از
۲۰/۲۰ ناهمخوانی به ۰ رسید. نه ناهمخوانی مانده، D2
‏(polyeig تک‌خروجی، ۵) و D3 ‏(شیء decomposition، ۴) است؛
مال این لاین نیست و دست نخورد.

## اصلاح — فقط mr.py

پیاده‌سازی این توابع میان هسته و ماژول‌های ext پراکنده است و
چندتایی‌شان در long double یا SciPy حساب می‌کنند که float32 را
به float64 پهن می‌کند. پس کلاس در مرز builtin برگردانده شد،
فقط در mr.py:

- نقشهٔ `_SINGLE_PRESERVING`: برای هر builtin جایگاه ورودی‌هایی
  که کلاس singleشان چیره است و جایگاه خروجی‌هایی که double
  می‌مانند (exitflag در logm، شمار تکرار در normest). ورودی
  p/tol از نوع single چیره نیست: `norm([3 4],single(2))` در
  Octave ‏double است و همین‌جا نیز double ماند.
- پوشش `_single_preserving` در هر چهار مسیر نصب نشانده شد:
  جدول هسته پیش از بارگذاری ext، بارگذاری eager، placeholder
  تنبل و نصب تنبل؛ پوشش توانایی‌ناپذیر (idempotent) است و
  بیرون نقشه هیچ‌کاره. نکتهٔ اجرایی: روی `_LazyBuiltin` نباید
  getattr زد، چون `__getattr__` آن ماژول مالک را بارگذاری
  می‌کند؛ نخستین تلاش همین‌جا شکست خورد و اصلاح شد.
- تقسیم آمیخته در `_mldivide_nd`/`_mrdivide_nd` بسته شد، همان
  یک ورودی مشترک عملگر و builtinهای mldivide/mrdivide و
  صورت‌های page؛ صورت اسکالر `single(2)\[2;8]` و
  `[2 8]/single(2)` نیز single شد (Octave هم‌چنین).
- سه خویشاوند هم‌رده که فازر نیاورده بود و Octave پروب شد و
  به نقشه افزوده گشت: `inv(single(...))`،
  `kron(single(...),double)` و
  `linsolve(single(...),double)`؛ هر سه پیش از اصلاح double
  می‌دادند و اکنون single. در برابر، `rank(single(...))`
  شمار است و double ماند، چنان‌که Octave گفت.
- تلرانس بازسازی exitflag در logm نسبت به کلاس ورودی شد:
  1e-8 زیر دقت single است و هر logm از نوع single پرچم ۱
  می‌گرفت (خطای بازسازی سنجیده 3.0e-8 روی e·I، پرچم ۱ در
  برابر ۰ برای double)؛ اکنون برای ورودی single تلرانس
  50·eps(single) است و پرچم همان کیس ۰ شد.

مقدارها دست نخوردند؛ فقط ذخیره باریک می‌شود، چنان‌که تبدیل
single خود متلب بر عملوند double می‌کند. مختلط single به
complex64 می‌نشیند و norm مختلط single حقیقی single می‌ماند.

## نگهبان

`tests/compat/test_compat1077.py`: **۵۱ چک سبز**، در هر دو
حالت lazy و `TARAZ_EXT_EAGER=1` — هر بیست کیس D1 عیناً،
خویشاوندان افزوده، عامل‌های چندخروجی (schur/hess/balance/
condest هر دو خروجی single؛ exitflag و شمار تکرار double)،
مقدارها در کنار کلاس، مختلط، و پین‌های منفی (double در،
double برون؛ p از نوع single چیره نیست؛ rank double).
سوئیت هسته `test_mr.py` نیز سبز شد: **۱۸۶۷ تست، خروج ۰**.

سه پین expectedFailure ردهٔ D1 در `tests/fuzz/test_fuzz1073.py`
اکنون unexpected success می‌دهند (۱۲ تست: expected failures=2،
unexpected successes=3)؛ برداشتن پین‌ها با هماهنگ‌کننده است،
چون آن فایل مال لاین ۲ است.

## بازمانده‌های مجاور، سنجیده و دست‌نخورده

- خواندن متغیر اسکالر single پهن می‌شود: `n=single(3);
  class(n)` → `'double'` هرچند dtype در env ‏float32 است و
  `class(single(3))` و `n=single([3 4]); class(n)` هر دو
  `'single'`اند. نقص پیشینِ مسیر اسکالر است، بیرون D1.
- عملگرهای آمیختهٔ ابتدایی single را می‌اندازند:
  `single([1 2])+[3 4]` و `single(2)+3` و `sum(single([1 2]))`
  هر سه double. بیرون ردهٔ جبر خطی این گام است.
- `balance` سه‌خروجی `[S,P,B]` در تراز پشتیبانی نمی‌شود
  (خطای «۲ خروجی دارد»)؛ صورت دوخروجی single را نگه می‌دارد.
- `lsqminnorm` آمیختهٔ single/double سنجیده نشد، چون Octave
  این ماشین آن را ندارد و شاهدی برای افزودنش نبود؛ صورت
  single/single از پیش درست بود.
