# گام ۱۵۱۳ — ترمیم انتشار ذخیره‌سازی اسپارس

شاهد: نگهبان `tests/fuzz/test_fuzz1099.py` دو FAIL واقعی داشت
(`issparse(sum(S))` و `issparse(isfinite(S))` هر دو نادرست) و
یک پین کهنهٔ `onenormest` (در گام ۱۴۴۱ اضافه شده بود).

علت ریشه‌ای دو تا بود، نه یکی:

۱. `ext/misc/ext_compat1210.py` هر هفت کاهش اسپارس
(sum/prod/mean/max/min/any/all) را با رهگیر call_named پر
می‌کرد، بر پایهٔ فرضی که خودش برچسب «فرض مستند» زده بود.
سند MathWorks (Sparse Matrix Operations) صریح می‌گوید توابع
ستونی مثل max و sum بردار اسپارس برمی‌گردانند و Octave 8.4
روی همین ماشین هر هفت را اسپارس می‌دهد. densify حذف شد؛
بخش sprandsym همان فایل (D10) ماند.

۲. رهگیر call_named در `ext_compat1109` برای isfinite/isinf
پیش از رهگیر نگه‌دارندهٔ اسپارس گام ۱۱۰۴ می‌ایستاد و نتیجه
پر می‌شد. پیچش اسپارس حالا در هسته است
(`_compat_builtin` در mr.py) تا هر دو مسیر درست باشند.

هم‌خانواده: `cumprod` اسپارس هم پر بود (cumsum فقط از
ext_compat262 اسپارس می‌ماند)؛ پیچش در `_cum_builtin` هسته
نشست و هر دو را می‌گیرد.

پین‌های برگشته: D08 در fuzz1099 و تست متناظر compat1104
(exist از ۰ به ۵، چون onenormest گام ۱۴۴۱ آمد) و ادعاهای
ذخیره‌سازی test_compat1210 از full به sparse برگشت.

محور بعدی از اسکاوت‌های همین اجرا: particleswarm بی‌کران
(صورت مستند `particleswarm(fun,nvars)` و کران خالی/Inf و
خروجی پنجم points و InitialSwarmSpan) و بعد anovan
name-value (مدل پیش‌فرض linear و group سلولی و خروجی
terms) و capability با بردار specs.
