# گام ۱۵۲۵ — لاین ۲: تعمیر تست‌های قرمز compat713/733/1030

برنچ: `dev/taraz-loop` (چک شد). کد محصول دست نخورد؛ فقط سه فایل تست
و همین یادداشت. حکم کلی: 713 و 733 باگ واقعی کدند و قرمز ماندند؛
1030 دو پین کهنه داشت که اصلاح شد و یک باگ واقعی تازه در مسیر سلول
پیدا شد که پینش درست و قرمز شد.

## شمار پیش و پس

| فایل | پیش | پس |
|---|---|---|
| compat713 | ۲۱ تست: ۱۲ سبز، ۸ expectedFailure، ۱ خطا (`test_d5_blocks`) | همان؛ فقط کامنت علت بالای تست |
| compat733 | ۲۱ تست: ۱۰ سبز، ۹ expectedFailure، ۲ خطا (`test_d5_quality_resample_double`، `test_fuzz_three_seeds`) | همان؛ فقط کامنت علت بالای تست |
| compat1030 | اسکریپتی؛ پس از ۱۴ چک سبز روی نخستین چک all-false می‌ایستاد | هر ۱۷۱ چک جز «cell mask» سبز (شاهد: کپی موقت در `/tmp` با کنارگذاشتن فقط همان یک چک، `171 checks PASS`)؛ فایل داخل ریپو روی cell mask قرمز می‌ایستد |

## compat713 — باگ واقعی (b)، قرمز ماند

بازتولید کمینه:

```matlab
a=realp('a',-1); b=realp('b',3); M=genmat(a+b);
M.Blocks.a.Value=-3; s=getValue(M);
```

خطا: `opc.ua.QualityID: ویژگی 'Value' فقط‌خواندنی است` — یعنی دیسپچ
انتساب ویژگی به مسیر opc.ua.QualityID می‌خورد. صورت ساده‌تر هم همان
خطا را می‌دهد: `a=realp('a',-1); a.Value=-3;`. خواندن
`M.Blocks.a.Value` و `setBlockValue` درست کار می‌کنند.

اوراکل مستند: صفحهٔ genmat در MathWorks دقیقاً همین مثال را دارد —
«you can change the current value of `a` using: `M.Blocks.a.Value = -1;`»
و در مثال گام‌به‌گام `M.Blocks.a.Value = -3;` با نتیجهٔ
`double(M) = [1 0;0 -9]`.
https://au.mathworks.com/help/control/ref/genmat.html

پس تست درست است و کد خراب؛ assert ضعیف نشد. اصلاح با لاین ۱
(mr.py) است: انتساب `.Value` روی realp/Blocks نباید به گارد
فقط‌خواندنی opc.ua.QualityID برسد.

## compat733 — باگ واقعی (b)، قرمز ماند

بازتولید کمینه:

```matlab
opcreset; h=opchda('localhost','X'); connect(h);
d=readRaw(h,{'Triangle Waves.Real8'},739000,739000+10/86400);
r=resample(d,739000+[0 5 10]/86400);
```

خطا: `resample: x ماتریس عددی است`. خود d سالم است
(`class(d)` برابر `opc.hda.Data` و `double(d)` اندازهٔ 11×1 می‌دهد)
و resample عددی هم کار می‌کند؛ فقط ورودی opc دیگر پذیرفته نمی‌شود.
همین علت هر دو تست قرمز را می‌زند.

اوراکل مستند: فهرست توابع Industrial Communication Toolbox در بخش
Historical Data Access تابع `resample` را «Resample OPC HDA data
object to have defined timestamps» معرفی می‌کند.
https://www.Mathworks.com/help/icomm/referencelist.html?type=function&s_tid=CRUX_topnav

پس تست درست است؛ resample بعدی‌ها قرارداد را تنگ کرده و باید ورودی
opc.hda.Data را به پیاده‌سازی opc واگذار کند (لاین ۱ / ext).

## compat1030 — دو پین کهنه اصلاح شد (a) + یک باگ تازه (b)

### پین کهنهٔ ۱: شکل تهی all-false

پین قدیمی برای هر چهار حالت (0,1) می‌خواست («pre-1030 shape,
pinned»). کد اکنون جهت بردار را نگه می‌دارد و این درست است:
نمایهٔ منطقی جهت بردار ورودی را حفظ می‌کند، حتی وقتی نتیجه تهی است
(همان قاعدهٔ ثبت‌شده در ایشوی ۳۷ و notes/fuzz/fuzz1031-fa.md ردهٔ D2).
https://github.com/alirvzv/taraz/issues/37

اوراکل Octave روی همین ماشین، مستقل از کد تراز:

- `x=[10 20 30]; x([false false false])` → ‏1×0 (تراز هم 1×0)
- `x=[10;20;30]; x([false;false;false])` → ‏0×1 (تراز هم 0×1)
- `A=[1 2;3 4]; A(A>9)` → ‏0×1 (تراز هم 0×1)

پین به همین سه شکل اصلاح شد. حالت چهارم، `x=[10 20 30]; x(false)`،
در تراز 1×0 است و با قاعدهٔ جهت سازگار پین شد؛ Octave این‌جا 0×0
می‌دهد، پس این یکی شاهد Octave ندارد و فقط بر قاعدهٔ مستند جهت
تکیه دارد — اگر روزی شاهد MATLAB خلافش را نشان داد، همین یک چک
باید عوض شود. مرجع کند تصادفی داخل تست هم برای ردیف تهی 1×0 شد.

### پین کهنهٔ ۲: ماسک رشته

`s=["a" "b" "c"]; s([true false true])` در تراز (1,2) می‌دهد و پین
(2,1) کهنه بود؛ جهت ردیف برای رشته هم حفظ می‌شود، مثل عددی و منطقی
(هر دو در همان فایل (1,2) پین شده‌اند و سبزند). پین (1,2) شد.

### باگ تازه: ماسک سلول جهت را نگه نمی‌دارد

پشت شکست اول قایم بود و با سبزکردن بقیه دیده شد:

```matlab
C={10 20 30 40}; y=C([true false true false]); size(y)
```

تراز: `[2 1]`؛ Octave: ‏1×2. قاعدهٔ جهت بردار برای سلول هم هست و
صفحهٔ MathWorks برای دسترسی به سلول، نتیجهٔ نمایهٔ منطقی روی ماتریس
را ستونی می‌گوید (سازگار با همین قاعده: ماتریس ستون، بردار جهت
خودش). https://se.mathworks.com/help/matlab/matlab_prog/access-data-in-a-cell-array.html

پین سلول از (2,1) به (1,2) درست شد و فایل عمداً روی همین چک قرمز
است تا لاین ۱ مسیر سلول را اصلاح کند؛ assert ضعیف نشد. مشاهدهٔ
هم‌خانواده، بدون پین تازه: `C={10 20 30}; C([false false false])`
در تراز (0,0) و در Octave ‏1×0 است.

## وریفای نهایی

- `python3 -m unittest tests.compat.test_compat713` →
  `FAILED (errors=1, expected failures=8)` از ۲۱ تست (همان پیش).
- `python3 -m unittest tests.compat.test_compat733` →
  `FAILED (errors=2, expected failures=9)` از ۲۱ تست (همان پیش).
- `python3 tests/compat/test_compat1030.py` → روی `FAILED: cell mask`
  می‌ایستد؛ کپی `/tmp` با کنارگذاشتن فقط همان چک:
  `test_compat1030: 171 checks PASS`.
- هر سه بازتولید در پایان کار دوباره اجرا و هنوز همان خطا/شکل را
  دادند (mr.py در همین حین دست لاین‌های دیگر بود).
