# گام ۱۵۲۴ — لاین ۱: پیکره و سازگاری (فقط شواهد، بدون ویرایش کد)

برنچ چک شد: `dev/taraz-loop` (نه master/main). هیچ فایل کدی دست نخورد؛
تنها همین یادداشت نوشته شد. خروجی خام پیکره در `/tmp/results-1524-lane1.json`
است تا فایل تازه‌ای در ریپو ساخته نشود.

## ۱) corpus48 — بازاجرا

فرمان:

```
cd ~/workspace/matlab-revival
python3 notes/corpus48/run48.py /tmp/results-1524-lane1.json
```

رانر: `notes/corpus48/run48.py`، مانیفست `notes/corpus48/manifest.json`
(۴۸ فایل)، خود پیکره بیرون ریپو در `~/workspace/.tmp/taraz-corpus48`
(پیش‌فرض `TARAZ_CORPUS48`)، هر اسکریپت با `python3 mr.py <file>` و
stdin بسته و تایم‌اوت ۹۰ ثانیه، ۴ نخ.

نتیجه: **PASS 41/48** — دقیقاً همان ۴۱ قبلی؛ کد خروج تک‌تک ۴۸ فایل با
`notes/corpus48/results-1523.json` یکسان است (مقایسهٔ ماشینی:
identical codes = True). پس شکاف تازه‌ای از پیکره نیامد و هیچ گذر
قبلی هم نشکسته.

### ۷ شکست — هر ۷ غیرشکاف (وریفای‌شده در منبع)

| فایل | خطا | حکم |
|---|---|---|
| `Numerical-Methods-with-MATLAB/Programs/Lec_7_newton_forward_diff.m` خط ۳۷ | `input:` ورودی تمام شد (EOF) | غیرشکاف: اسکریپت تعاملی است (`X = input('Enter the value of X = ')`) و رانر stdin را می‌بندد؛ در MATLAB بی‌ورودی هم همین است |
| `Numerical-Methods-with-MATLAB/Programs/Lec_8_Gauss_Legendre_Quadrature.m` خط ۲۰ | متغیر تعریف‌نشده `tureval` | غیرشکاف: تایپوی خود منبع است؛ خط ۹ `trueval` تعریف و خط ۲۰ `tureval` خوانده می‌شود؛ MATLAB هم خطا می‌دهد |
| `Numerical-Methods-with-MATLAB/Programs/Lec_8_trapezoidal_rule.m` خط ۴۴ | متغیر تعریف‌نشده `tureval` | غیرشکاف: همان تایپو؛ خط ۴۳ `trueval = cos(1) - cos(2)` و خط ۴۴ `tureval` |
| `MATLAB-Image-Processing-Assignments/Assignment5/Assignment5.m` خط ۱۷ | `imread` مسیر مطلق ویندوزی `E:\Aidin-Computer\...images.jpg` یافت نشد | غیرشکاف: مسیر مطلق ماشین نویسنده و فایل همراهش نیست |
| `control-systems-and-automation/practices/FAa-08/code/FAa08_MATLAB.m` خط ۸ | `readmatrix: FAa-08_Waveform.csv` پیدا نشد | غیرشکاف: پوشهٔ code فقط دو فایل .m دارد، CSV در چک‌اوت نیست |
| `control-systems-and-automation/practices/FBa-08/code/FBa08_MATLAB.m` خط ۸ | `readmatrix: FBa-08_Waveform.csv` پیدا نشد | غیرشکاف: همان، CSV نیست |
| `control-systems-and-automation/practices/FCa-16/code/FCa16_MATLAB.m` خط ۸ | `readmatrix: FCa-16_Waveform.csv` پیدا نشد | غیرشکاف: همان، CSV نیست |

جمع: ۴۱ گذر + ۷ غیرشکاف = ۴۸؛ شکاف واقعی باز از پیکره: **۰**.

## ۲) اسکات شکاف کوچک کنار aoctool/multcompare

### شکاف: `multcompare` روی stats خروجی `aoctool` خطا می‌دهد

مستند MathWorks (صفحهٔ multcompare، R2026b): ساختار stats ورودی
multcompare می‌تواند از anova1، anova2، anovan، **aoctool**، friedman
یا kruskalwallis بیاید؛ و گزینهٔ `Estimate` برای aoctool سه مقدار
دارد: `"slope"`، `"intercept"`، `"pmm"` (میانگین حاشیه‌ای جمعیتی).
اگر مدل شیب جدا نداشته باشد `"slope"` مجاز نیست و اگر عرض از مبدأ
جدا نداشته باشد هیچ مقایسه‌ای ممکن نیست. خروجی c ماتریس p×6 است
(دو شاخص گروه، کران پایین، برآورد اختلاف، کران بالا، p) و خروجی دوم
m برآوردها و خطای معیارشان است. منبع:
https://nl.mathworks.com/help/stats/multcompare.html

شاهد در تراز (HEAD گام ۱۵۲۳، برنچ dev/taraz-loop):

```
python3 mr.py -e "[h,a,c,s]=aoctool([0;1;2;0;1;2],[1;2;4;3;4;4],[1;1;1;2;2;2],0.05,'','','','off'); m=multcompare(s,'Display','off'); disp(m)"
```

خروجی: exit 1 و خطا «multcompare: stats باید means یا colmeans داشته
باشد (خروجی anova1 یا anova2)». صورت `'Estimate','slope'` هم همان.
خود aoctool درست کار می‌کند: intercepts = [0.833333; 3.16667]،
slopes = [1.5; 0.5]، s = 0.408248، df = 2، model = 5. این شکاف در
خود `ext/statistics/ext_statistics1523.py` هم صریح ثبت شده:
«multcompare does not yet consume an aoctool stats structure».

دو تکهٔ کار کوچک لازم است:

1. stats فعلی aoctool فقط source/gnames/n/s/df/model/intercepts/
   slopes دارد؛ کوواریانس ندارد، پس multcompare از روی آن به‌تنهایی
   خطای معیار اختلاف را نمی‌تواند بسازد. در MATLAB همین stats
   فیلدهای `slopecov`، `intercov`، `pmm` و `pmmcov` هم دارد
   (گزارش کاربر در MATLAB Answers با stats واقعی aoctool). پس
   `ext/statistics/ext_statistics1523.py` باید این چهار فیلد را از
   همان ماتریس کوواریانس برازش (`cov = mse * inv(X'X)` که همین حالا
   حساب می‌شود) اضافه کند: pmm یعنی خط هر گروه در میانگین کلی x.
2. یک override تازهٔ multcompare به الگوی `ext/compat/ext_compat1522.py`
   (anovan) که فقط وقتی `stats.source` برابر `'aoctool'` است وارد شود
   و بقیه را به پیاده‌سازی پیشین واگذار کند؛ Estimate سه‌گانه،
   Alpha/CType/Display موجود، و خطای نام‌دار برای slope در مدل
   بدون شیب جدا و برای مدل بدون عرض از مبدأ جدا.

### اوراکل دستی (همان دادهٔ گارد ۱۵۲۳)

x = [0,1,2] برای هر دو گروه، y1 = [1,2,4]، y2 = [3,4,4]، مدل
separate lines. خط‌ها: گروه ۱: 5/6 + 3x/2؛ گروه ۲: 19/6 + x/2.
SSE = 1/3، df = 2، MSE = 1/6، s = 0.4082482905. میانگین کلی x برابر
۱ است، پس pmm گروه‌ها 5/6+3/2 = 7/3 = 2.333333 و 19/6+1/2 = 11/3 =
3.666667.

کوواریانس هر گروه (OLS جدا، Sxx = 2، xbar = 1، n = 3):
Var(intercept) = MSE*(1/3 + 1/2) = 5/36، Var(slope) = MSE/2 = 1/12،
Cov = -MSE*1/2 = -1/12، پس Var(pmm) = 5/36 + 1/12 - 2/12 = 1/18.
گروه‌ها مستقل‌اند، پس واریانس اختلاف جمع دو واریانس است:

| Estimate | برآوردها | SE هر برآورد (ستون ۲ m) | اختلاف ۱-۲ | SE اختلاف |
|---|---|---|---|---|
| pmm | 7/3 ، 11/3 | sqrt(1/18) = 0.2357022604 | -4/3 = -1.3333333333 | 1/3 = 0.3333333333 |
| intercept | 5/6 ، 19/6 | sqrt(5/36) = 0.3726779962 | -7/3 = -2.3333333333 | sqrt(5/18) = 0.5270462767 |
| slope | 3/2 ، 1/2 | sqrt(1/12) = 0.2886751346 | 1 | sqrt(1/6) = 0.4082482905 |

با k = 2 گروه، Tukey HSD دقیقاً همان t دوطرفه است:
q(0.95, 2, 2)/sqrt(2) = t(0.975, 2) = 4.3026527297 (با SciPy
`studentized_range` و `t` هر دو چک شد). پس ردیف c در آلفای ۰٫۰۵:

- pmm: `[1 2 -2.7675509099 -1.3333333333 0.1008842432 0.0571909584]`
- intercept: `[1 2 -4.6010304345 -2.3333333333 -0.0656362322 0.0474206556]`
- slope: `[1 2 -0.7565506214 1 2.7565506214 0.1339745962]`

(p همان p دوطرفهٔ t با df=2 است؛ برای k=2 با Tukey یکی می‌شود.)

نکتهٔ باز برای پیاده‌ساز: مقدار پیش‌فرض Estimate برای aoctool در
صفحهٔ فعلی multcompare صریح نیامده؛ حدس مستندنما pmm است ولی پیش از
قفل‌کردن در تست باید با منبع دوم چک شود یا پیش‌فرض با برچسب فرض
ثبت شود. بقیهٔ اوراکل بالا به پیش‌فرض وابسته نیست چون هر سه Estimate
صریح داده می‌شوند.

### ردشده‌ها در همین اسکات (غیرشکاف یا بزرگ)

- multcompare روی stats هر پنج منبع دیگر (anova1، anova2، anovan،
  kruskalwallis، friedman) همین حالا کار می‌کند؛ نمونهٔ هرکدام اجرا
  شد و عدد برگرداند.
- `stepwiseglm` و `fitglme` تعریف‌نشده‌اند (exist = 0) ولی هر دو
  بزرگ‌اند؛ fitglme در گام ۱۵۲۳ صریح رد شده و stepwiseglm کار
  یک‌گامی کوچک نیست.
- `manova1` و `vartestn` با ترتیب درست آرگومان کار می‌کنند
  (manova1(X,group) و vartestn(x,group))؛ خطای اولیهٔ اسکات از
  جابه‌جایی آرگومان خودم بود، نه شکاف.
