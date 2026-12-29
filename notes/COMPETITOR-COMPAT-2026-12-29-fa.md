# تراز — شکاف سازگاری و کامل‌بودن در برابر رقیبان (اندازه‌گیری ۲۰۲۶-۱۲-۲۹)

این سند سه اندازه‌گیری است، نه ادعا: (الف) نرخ پاس اسکریپت واقعیِ دست‌نخورده،
(ب) ماتریس پوشش تول‌باکس‌های متلب با روش صریح، (ج) جاهایی که Octave و Scilab و
Julia از تراز کامل‌ترند. عددی که اندازه گرفته نشده، با برچسب «برآورد» آمده است.
نقطهٔ اندازه‌گیری: HEAD آغاز کار `fcfe947`، رجیستری توابع در لحظهٔ پروب
۷٬۱۷۰ نام (عدد عمومی README در همان لحظه ۷٬۱۳۸ بود؛ حلقهٔ توسعه در جریان بود).

## الف) نرخ پاس اسکریپت واقعی: ۴/۴۸ (۸٫۳٪)

### روش

- ۴۸ اسکریپت ورودی (نه فایل تابع) از ۸ مخزن عمومی گیت‌هاب، بی‌هیچ ویرایش،
  با `python3 mr.py <file>` در پوشهٔ خود اسکریپت، stdin بسته، سقف ۹۰ ثانیه.
  کد دیگران برای اندازه‌گیری است و به این مخزن نیامده است.
- «پاس» یعنی فقط خروج با کد ۰. درستی عددی خروجی سنجیده نشده است؛ اوراکل
  متلب در دست نبود. پس ۴/۴۸ سقف نرخ پاسِ واقعی است، نه کف آن.
- انتخاب: اسکریپت‌های درسی و تکلیفیِ رایج، نه کتابخانه‌های حرفه‌ای.
  سوگیری انتخاب به سود تراز نیست و به زیانش هم نیست؛ این همان کدی است که
  دانشجو روز نخست می‌آورد.

| منبع | حوزه | شمار | پاس |
|---|---|---:|---:|
| HuberNicolas/numerical-methods-uzh (MIT) | عددی، درس دانشگاه زوریخ | ۱۵ | ۰ |
| alokchoudhary05/Numerical-Methods-with-MATLAB (MIT) | عددی | ۱۱ | ۲ |
| semir-t/Image-Processing-in-Matlab (MIT) | تصویر | ۱۲ | ۰ |
| Aidin-Khalili/MATLAB-Image-Processing-Assignments (MIT) | تصویر، تکلیف | ۴ | ۲ |
| shoganaix/control-systems-and-automation | کنترل، آزمایشگاه UNED | ۳ | ۰ |
| konrad-wlodarczyk/butterworth-filter-analysis (MIT) | سیگنال | ۱ | ۰ |
| Gagandeep-25/MATLAB_DSP | سیگنال | ۱ | ۰ |
| Divyanshukumar2005/FIR-Filter-Design-Z-Transform (MIT) | سیگنال + نمادین | ۱ | ۰ |
| **جمع** | | **۴۸** | **۴ (۸٫۳٪)** |

در برابرش `samples/external/` خودمان ۱۴۱/۱۴۱ است؛ آن مجموعه را خودمان
چیده‌ایم و هر شکستش را بسته‌ایم. فاصلهٔ ۱۴۱/۱۴۱ و ۴/۴۸ همان فاصلهٔ
«کدِ نوشته‌شده برای تراز» و «کدِ نوشته‌شده برای متلب» است.

### رده‌های شکست، به ترتیب شمار (نخستین شکست هر اسکریپت)

| رده | شمار از ۴۴ شکست | نمونه |
|---|---:|---|
| نحو فرمانی `close all` | ۲۵ | `close all` ← «متغیر تعریف‌نشده: close»؛ در حالی که `close('all')` کار می‌کند و `clear all` و `hold on` و `grid on` و `format long` هم کار می‌کنند. `figure;` بی‌پرانتز هم می‌شکند. |
| کامنت بلوکی `%{ … %}` | ۱۵ | سربرگ هر ۱۵ اسکریپت UZH؛ متن درون کامنت چون کد خوانده می‌شود و در نخستین ویرگول می‌شکند. کمینهٔ بازتولید: `%{\nhello, world\n%}` ← «متغیر تعریف‌نشده: hello». |
| دادهٔ نمایشی متلب نیست | ۱ | `imread('cameraman.tif')`؛ همچنین در پروب جدا: `coins.png`، `load fisheriris`، `load penny` همه غایب‌اند. |
| مسیر مطلق ویندوزیِ خود اسکریپت | ۱ | `E:\Aidin-Computer\Desktop\...`؛ این یکی گناه تراز نیست و در مخرج مانده است تا عدد خوش‌ساخت نشود. |
| نحو فرمانی نمادین | ۱ | `syms x` ← «متغیر تعریف‌نشده: syms»؛ `syms('x')` می‌گذرد ولی `diff(sym('x')^2)` خروجی تهی می‌دهد. |
| معنای `plot` | ۱ | `plot` با سبک خط پیش از داده: «سبک خط باید پس از داده بیاید». |

حکم: دو ردهٔ نخست ۴۰/۴۴ شکست (۹۱٪) است و هر دو در سربرگ اسکریپت رخ
می‌دهند، پیش از آن‌که یک خط محاسبه اجرا شود. عمق عددی تراز در این
اندازه‌گیری اصلاً به آزمون نرسید؛ دروازهٔ ورود بسته است. این ارزان‌ترین
برد ممکن است: کامنت بلوکی و نحو فرمانیِ `close`/`figure` دو اصلاح
پارسرند و ۴۰ اسکریپت را به لایهٔ بعد می‌رسانند.

### لایهٔ دوم (تشخیصی، نه نرخ پاس)

برای دیدن لایهٔ بعد، همان ۴۸ اسکریپت با دو شیم مکانیکی در نسخهٔ کپی
اجرا شدند: حذف کامنت بلوکی و `close all` ← `close('all')`. این عدد
نرخ پاس نیست و نباید جای عدد اصلی بنشیند؛ فقط نشان می‌دهد پس از دو
اصلاح پارسر چه می‌ماند.

نتیجهٔ شیم‌دار: **۱۹/۴۸** (از ۴/۴۸). عددی‌ها از ۲/۲۶ به ۱۷/۲۶ رسیدند؛
تصویر همچنان ۲/۱۶ ماند. ۲۹ شکست لایهٔ دوم:

| ردهٔ لایهٔ دوم | شمار | نمونه |
|---|---:|---|
| دادهٔ نمایشی متلب نیست | ۱۲ | `cameraman.tif` ×۴، `coins.png` ×۶، `pout.tif`، `rice.png` |
| دادهٔ بیرونی/مسیر اسکریپت | ۴ | سه CSV کنترل در پوشهٔ `data/` خواهرِ `code/` (بی `addpath` در متلب هم یافت نمی‌شود) + مسیر مطلق ویندوزی |
| تایم‌اوت ۹۰ ثانیه | ۲ | دو اسکریپت درون‌یابی UZH؛ زیر بار سنگین ماشین سنجیده شد، کندی قطعی از آن نتیجه نمی‌شود |
| معنای حذف با `[]` | ۲ | حذف چندستونی در LU و decomposition |
| نحو `syms x` | ۲ | درس نمادین و پروژهٔ FIR |
| غلط تایپی نویسنده | ۲ | `tureval` به جای `trueval`؛ در متلب هم می‌شکند |
| تک‌موردها | ۵ | `rref` نیست، `semilogx` نیست، `figure;` بی‌پرانتز، `figure('Name',…)`، سبک خط `plot` |

خوانش: پس از دو اصلاح پارسر، گلوگاه بعدی دادهٔ نمایشی است (۱۲)، نه
محاسبه. هستهٔ عددیِ درسی پس از دروازه عمدتاً می‌گذرد (۱۷/۲۶، و از
۹ شکستش ۲ تایم‌اوتِ زیر بار و ۲ غلط نویسنده است).

## ب) ماتریس پوشش تول‌باکس

### روش و مرز صداقت آن

مخرجِ «شمار کل توابع مستند هر تول‌باکس» از MathWorks به صورت یک عدد
رسمی منتشر نمی‌شود و این سند عددی برایش نمی‌سازد. به جایش برای هر
تول‌باکس مجموعه‌ای نماینده از توابع مستند و پرکاربرد آن (۱۳ تا ۴۹ نام،
از مستندات همان تول‌باکس) برداشته و حضور نام در رجیستری تراز
(۷٬۱۷۰ نام) شمرده شد. «حضور» سقف پوشش است، نه پوشش: نامِ حاضر ممکن
است معنای کم‌عمق داشته باشد (نمونهٔ اثبات‌شده: Symbolic با حضور
۹۴٫۶٪ ولی `syms x` شکسته و مشتق تهی). ستون آخر بازهٔ برآوردیِ پوشش
واقعی است: حضور، کاسته‌شده به سبب (۱) دم بلند توابع بیرون از مجموعهٔ
نماینده، (۲) سطح اپ و GUI و متد شیء، (۳) عمق معنای نیازموده. بازه
برآورد است و با پروب معنایی تک‌تک توابع باید جایگزین شود.

| تول‌باکس متلب | حضور در مجموعهٔ نماینده | غایب‌های نام‌دار | بازهٔ برآوردی پوشش واقعی |
|---|---:|---|---:|
| Signal Processing | ۳۴/۴۰ (۸۵٪) | `designfilt`, `lowpass`, `highpass`, `bandpass`, `pspectrum`, `findchangepts` | ۵۵–۷۵٪ |
| Image Processing | ۴۱/۴۲ (۹۷٫۶٪) | `imshow` (+ دادهٔ نمایشی) | ۶۰–۸۰٪ |
| Statistics & Machine Learning | ۴۴/۴۵ (۹۷٫۸٪) | `fitrensemble` | ۵۵–۷۵٪ |
| Optimization | ۱۹/۲۳ (۸۲٫۶٪) | سطح مسئله‌محور: `optimproblem`, `optimvar`, `optimconstr` | ۵۰–۷۰٪ |
| Global Optimization | ۱۱/۱۳ (۸۴٫۶٪) | `psoptimset` و خویشان | ۴۵–۶۵٪ |
| Control System | ۴۷/۴۹ (۹۵٫۹٪) | اپ‌ها: `sisotool`, `rltool` | ۶۰–۸۰٪ |
| Curve Fitting | ۲۸/۲۹ (۹۶٫۶٪) | اپ `cftool` | ۵۵–۷۵٪ |
| Symbolic Math | ۳۵/۳۷ (۹۴٫۶٪) | `divergence`, `curl`؛ و نحو `syms x` شکسته | ۱۰–۳۰٪ |
| PDE | ۹/۲۲ (۴۰٫۹٪) | `assembleFEMatrices`, `pdeplot`, `applyBoundaryCondition`, `geometryFromMesh` و ۹ تای دیگر | ۱۵–۳۰٪ |
| Financial | ۳۰/۳۵ (۸۵٫۷٪) | `pv`, `fv`, `pmt`, `rate`, `nper` | ۵۰–۷۰٪ |
| Econometrics | ۲۱/۲۷ (۷۷٫۸٪) | `aic`, `bic`, `irf`, `fevd` | ۳۵–۵۵٪ |
| Deep Learning | ۱۲/۲۵ (۴۸٪) | `trainnet`, لایه‌های `convolution2dLayer`/`lstmLayer`/`gruLayer`, `analyzeNetwork`, ONNX | ۱۰–۲۵٪ |
| Wavelet | ۲۷/۲۷ (۱۰۰٪) | — در مجموعهٔ نماینده | ۵۰–۷۰٪ |
| Communications | ۳۲/۳۳ (۹۷٪) | فضای نام `comm.*` | ۵۵–۷۵٪ |
| Mapping | ۱۱/۲۲ (۵۰٪) | `geoplot`, `geoshow`, `shaperead`, `geotiffread`, `projcrs` | ۲۰–۳۵٪ |
| Text Analytics | ۱۵/۲۰ (۷۵٪) | `fastTextWordEmbedding`, `sentimentScores`, `fitcbow` | ۳۰–۵۰٪ |
| Audio | ۱۳/۲۱ (۶۱٫۹٪) | `sound`, `audiorecorder`, `speech2text`, `classifySound` | ۲۵–۴۵٪ |
| Robotics System | ۱۵/۱۹ (۷۸٫۹٪) | `manipulatorRRT`, `stateEstimatorPF` | ۳۰–۵۰٪ |
| Computer Vision | ۱۲/۱۷ (۷۰٫۶٪) | `disparitySGM`, `opticalFlowFarneback/LK`, `estimateGeometricTransform2D` | ۳۰–۵۰٪ |
| Parallel Computing | ۱۸/۲۰ (۹۰٪) | `spmd`؛ `parfor` سریالی و `gpuArray` برگشت CPU است (COMPAT D17) | ۲۰–۴۰٪ |

خوانش درست جدول: پهنای نام‌ها بزرگ است و در چند خانواده (تصویر، آمار،
کنترل، موجک، مخابرات) به سطح متلب نزدیک می‌شود؛ ژرفا و سطح اپ/شیء
جایی است که فاصله می‌ماند. سه خانوادهٔ آشکارا عقب: Symbolic (نام هست،
زبان نیست)، PDE و Deep Learning و Mapping (نام هم نیست).

## ج) کجا رقیبان کامل‌ترند

| سطح | Octave | Scilab | Julia | تراز |
|---|---|---|---|---|
| بسته و اکوسیستم | Forge و فهرست بستهٔ رسمی؛ signal/image/control/statistics/optim و ده‌ها بستهٔ دیگر، نصب با `pkg` | ATOMS؛ ماژول‌های تصویر، موجک، بهینه‌سازی و جز آن | بیش از ۱۲٬۰۰۰ بستهٔ ثبت‌شده در General registry | یک بستهٔ PyPI؛ مدیر بسته و رجیستری افزونه ندارد |
| نمودار | موتور گرافیکی واقعی (Qt/gnuplot)، شکل تعاملی | پنجرهٔ گرافیکی کامل، دوبعدی و سه‌بعدی | Plots و Makie؛ خروجی انتشاراتی و تعاملی | ASCII و SVG؛ `gcf` شماره است نه شیء (COMPAT D04)، `imshow` نیست |
| GUI و ویرایشگر | دسکتاپ با ویرایشگر و دیباگر و مرورگر فضای کاری | SciNotes، مرورگر متغیر، دیباگر | VS Code و Pluto؛ IDE یکپارچهٔ خودش را ندارد ولی اکوسیستمش دارد | REPL متنی؛ `uifigure` در پروب «متغیر تعریف‌نشده» داد، App Designer نیست |
| معادل Simulink | ندارد | Xcos: ویرایشگر بلوکیِ همراه، معادل آزاد Simulink | ModelingToolkit: مدل‌سازی معادله‌ای علی/غیرعلی، بی ویرایشگر بلوکی بالغ | ندارد؛ فایل `.slx` خوانده نمی‌شود |
| MEX و افزونهٔ بومی | `mkoctfile --mex` و فایل `.oct`؛ C/C++/Fortran | گیت‌وی C/Fortran/Java با `ilib_build` و `link` | فراخوانی مستقیم C/Fortran، PackageCompiler | `mexext` نیست؛ راه بومی‌اش `taraz build` برای زیرمجموعهٔ عددی خود زبان است، نه MEX متلب |
| نمادین | بستهٔ symbolic بر پایهٔ SymPy | ماژول‌های نمادین ATOMS | Symbolics.jl و ModelingToolkit | نام‌ها حاضر، نحو `syms x` و عمق مشتق غایب |
| دادهٔ نمایشی و مثال آماده | داده و مثال همراه بسته‌ها | دموهای همراه | بسته‌های داده در رجیستری | `cameraman.tif` و `fisheriris` و `penny` غایب |
| بلوغ و کاربر واقعی | دهه‌ها، کاربر و پاسخ آماده در وب | دهه‌ها، پشتیبانی صنعتی | اکوسیستم بزرگ و رو به رشد | کاربر واقعیِ بیرونی هنوز صفرِ اثبات‌شده |

جایی که تراز جلو است و این جدول نباید پنهانش کند: جعبه‌ابزار مهندسی
صنایع درون زبان، راهنمای فارسی هر تابع، و باینری بومی از اسکریپت.
هیچ‌یک از سه رقیب این سه را با هم ندارند. ولی این برتری وقتی دیده
می‌شود که اسکریپت کاربر از دروازهٔ سربرگ بگذرد؛ امروز در ۴۰/۴۸ نمی‌گذرد.

## ترتیب بستن شکاف، به شاهد همین سند

1. کامنت بلوکی `%{ %}` و نحو فرمانی `close`/`figure` — ۴۰ شکست از ۴۴.
2. دادهٔ نمایشی رایج (`cameraman.tif`, `coins.png`, `fisheriris` و
   خویشان) یا پیام خطای راهنما با جایگزین آزاد.
3. `imshow` و نمایش تصویر در حد SVG/ASCII موجود؛ و تک‌تابع‌های پایهٔ
   غایبِ دیده‌شده در لایهٔ دوم: `rref`، `semilogx`، `figure('Name',…)`،
   حذف چندستونی با `[]`.
4. نحو `syms x` و عمق نمادین، یا اعلام صریح در COMPAT که نمادین
   هنوز زبان نیست (D09 همین را می‌گوید؛ رجیستری خلافش را القا می‌کند).
5. سطح مسئله‌محور Optimization و `designfilt`/`lowpass` خانوادهٔ سیگنال.
6. پروب معنایی تک‌تک توابع نماینده تا بازه‌های بخش ب عدد اندازه‌گرفته شوند.

## منابع

- مخزن‌های کورپوس: github.com/HuberNicolas/numerical-methods-uzh،
  github.com/alokchoudhary05/Numerical-Methods-with-MATLAB،
  github.com/semir-t/Image-Processing-in-Matlab،
  github.com/Aidin-Khalili/MATLAB-Image-Processing-Assignments،
  github.com/shoganaix/control-systems-and-automation،
  github.com/konrad-wlodarczyk/butterworth-filter-analysis،
  github.com/Gagandeep-25/MATLAB_DSP،
  github.com/Divyanshukumar2005/FIR-Filter-Design-Z-Transform
- مستندات تول‌باکس MathWorks (مجموعه‌های نماینده از آن‌ها):
  https://se.mathworks.com/help/signal/index.html و فهرست‌های مرجع همان
  مستندات برای هر تول‌باکس.
- Octave: https://wiki.octave.org/wiki/index.php?title=Category:Packages&oldid=14603
  و https://docs.octave.org/v4.2.2/Getting-Started-with-Mex_002dFiles.html
  و https://octave.sourceforge.io/signal/overview.html
- Scilab: https://en.wikipedia.org/wiki/Scilab (Xcos و ATOMS) و
  https://help.scilab.org/doc/5.5.0/en_US/section_7a12058a0f7c72ecf828d6e5e3f66b9b.html
- Julia: https://julialang.org/community/packages/index.html (بیش از
  ۱۲٬۰۰۰ بستهٔ ثبت‌شده) و https://docs.sciml.ai/ModelingToolkit/ و
  https://docs.sciml.ai/Overview/dev/comparisons/matlab/
- درون مخزن: `COMPAT-fa.md` (D04 نمودار، D09 نمادین، D17 موازی/GPU)،
  `samples/run_external.py` (۱۴۱ نمونهٔ داخلی).
