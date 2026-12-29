# پژوهش ژرف رقبای تراز — ۲۰۲۶-۱۲-۲۹

> قاعدهٔ این سند: هر عدد منبع دارد؛ هر عدد بی‌منبع «نامشخص» است. ادعای رقیب دربارهٔ رقیب دیگر، با برچسب «ادعای رقیب» آمده و حقیقت شمرده نمی‌شود. بنچمارک کهنه، کهنه نامیده می‌شود. اندازه‌گیری GitHub در همین روز (۲۰۲۶-۱۲-۲۹) با API عمومی یا صفحهٔ ردیابِ دارای تاریخ انجام شده است؛ هرجا API به سقف نرخ خورد، منبع جایگزین با تاریخش ذکر شده است.

## حکم کوتاه

- میدان واقعی تراز امروز سه لایه دارد: MATLAB (استاندارد پولی و Simulink)، Python/NumPy/SciPy (اکوسیستم عظیم و رایگان)، Julia (سرعت کامپایل‌شده)؛ و دو جایگزین مستقیمِ نحو MATLAB: Octave (زنده و سازگار) و Scilab (زنده و دارای Xcos). FreeMat مرده است: آخرین نسخهٔ پایدارش 4.2 در ۲۰۱۳ است.
- تراز در پوشش نام‌ها (۷٬۱۵۴ builtin) از نظر شمار، هم‌ردهٔ یک محیط کامل است؛ در جامعه (۱ ستاره، ۲ فورک) هنوز تقریباً هیچ است. فاصلهٔ اصلی تراز با رقبا تابع نیست؛ کاربر، اعتماد، نصبِ بی‌دردسر روی Windows و اثبات سرعت است — و هر چهار در این پژوهش برای تراز «نامشخص/اثبات‌نشده» ماندند، نه ادعای برتری.

## ۱) نسخه و آهنگ انتشار

| سامانه | نسخهٔ کنونی | تاریخ | آهنگ | منبع |
|---|---|---|---|---|
| MATLAB | R2026b | اعلام ۲۰۲۶-۰۹-۲۴؛ R2026a در ۲۰۲۶-۰۴-۲۷ | ۲ انتشار نام‌دار در سال (a بهار، b پاییز) | https://ch.mathworks.com/company/newsroom/press-releases.html |
| GNU Octave | 11.3.0 | ۲۰۲۶-۰۶-۰۱؛ 11.1.0 در ۲۰۲۶-۰۲-۲۰، 10.1.0 در ۲۰۲۵-۰۳-۲۵ | تقریباً ۱ نسخهٔ اصلی در سال + نقطه‌ای‌ها؛ 12.1 برای ۲۰۲۷-۰۲-۱۵ برنامه‌ریزی شده | https://wiki.octave.org/Release_History |
| Scilab | 2027.0.0 | ۲۰۲۶-۱۰-۱۵؛ 2026.1.0 در ۲۰۲۶-۰۵-۱۹ | معمولاً ۲ انتشار در سال، نام‌گذاری سال‌محور از ۲۰۲۳ | https://www.scilab.org/download |
| Julia | 1.13.6 پایدار؛ 1.10.14 LTS | 1.13.6 در ۲۰۲۶-۱۲-۲۸؛ 1.14.0-rc2 در ۲۰۲۶-۱۲-۲۷ | نسخهٔ فرعی تقریباً هر ۴–۵ ماه (ادعای endoflife.date) + پچ‌های پی‌درپی | https://julialang.org/downloads/ |
| NumPy | 2.6.0 | ۲۰۲۶-۱۲-۲۸؛ 2.5.5 در ۲۰۲۶-۱۱-۱۵ | چند انتشار در سال؛ نیازمند Python ≥3.12 در خط 2.5/2.6 | https://pypi.org/project/numpy |
| SciPy | 1.18.1 پایدار؛ 2.0.0rc1 آزمایشی | 1.18.1 در ۲۰۲۶-۰۸-۲۱؛ 1.18.0 در ۲۰۲۶-۰۶-۱۹؛ rc در ۲۰۲۶-۱۲-۲۰ | تقریباً ۲ خط اصلی در سال (1.17 در ژانویه، 1.18 در ژوئن ۲۰۲۶) | https://en.wikipedia.org/wiki/SciPy |
| FreeMat | 4.2 | ۲۰۱۳-۰۶-۳۰ | متوقف؛ بستهٔ Snap غیررسمی «دیگر نگهداری نمی‌شود» | https://en.wikipedia.org/wiki/FreeMat |
| **تراز** | **2.0.0a2 روی PyPI (آلفا)** | تاریخ دقیق انتشار در این پژوهش راستی‌آزمایی نشد: **نامشخص** | آهنگ عمومی **نامشخص**؛ توسعهٔ داخلی پیوسته است اما برای کاربر بیرونی آهنگ انتشار خوانا نیست | دادهٔ ورودی همین مأموریت؛ https://github.com/alirvzv/taraz |

## ۲) مجوز و قیمت

| سامانه | مجوز | قیمت (دلار آمریکا، پیش از مالیات) | منبع |
|---|---|---|---|
| MATLAB | اختصاصی | Standard Individual: ‏۱٬۰۵۰/سال یا ۲٬۶۲۵ دائمی؛ Academic Individual: ‏۳۳۰/سال یا ۵۵۰ دائمی؛ Student Suite: ‏۱۱۹/سال؛ Home Suite: ‏۱۶۵/سال؛ Startup Suite (با ۹۰+ افزونه): ۴٬۲۳۵/سال؛ Simulink جدا: ۱٬۵۸۵/سال یا ۳٬۹۶۵ دائمی؛ MATLAB Online پایه: رایگان، ۲۰ ساعت/ماه. قیمت ایران/تحریم: **نامشخص** و در عمل دسترس‌پذیری قانونی خود مسئله است | https://www.mathworks.com/content/dam/mathworks/price-lists/north-america-standard.pdf ؛ https://www.mathworks.com/content/dam/mathworks/price-lists/north-america-academic.pdf |
| GNU Octave | GPL-3.0 | رایگان | API GitHub همین روز: https://github.com/gnu-octave/octave |
| Scilab | GPL v2.0 (پیش‌تر CeCILL) | رایگان؛ خدمات حرفه‌ای جدا و قیمتش **نامشخص** | https://www.scilab.org/download |
| Julia | MIT | رایگان | https://github.com/JuliaLang/julia |
| NumPy/SciPy | BSD-3-Clause (NumPy با اجزای دیگر) | رایگان | http://exa.ai/exapedia/python-math-libraries |
| FreeMat | GPL (نسخه‌های کهنه MIT) | رایگان، اما بی‌نگهدار | https://freemat.sourceforge.net/ |
| **تراز** | **MIT** | **رایگان** | pyproject.toml مخزن؛ API GitHub همین روز |

نکتهٔ ضدتوهم: «رایگان» برای هر پنج رقیب آزاد یکسان است؛ تراز با رایگان بودن متمایز نمی‌شود. تمایز MATLAB قیمت نیست، انباشت تولباکس و Simulink و پشتیبانی و اعتماد صنعتی است؛ هزینه‌اش هم فقط پایه نیست: MATLAB ‏۱٬۰۵۰ + Simulink ‏۱٬۵۸۵ در سال، پیش از هر تولباکس تخصصی (همان فهرست قیمت MathWorks).

## ۳) پوشش: تولباکس، بسته، تابع

| سامانه | شمار پوشش | تعریف شمار (مقایسهٔ مستقیم ممنوع) | منبع |
|---|---|---|---|
| MATLAB | ۹۰+ محصول افزونه در Startup Suite؛ صفحهٔ قیمت «بیش از ۹۰ افزونه» | محصول رسمی پولی، هرکدام جدا مجوز می‌خواهد | https://www.16idc.com/en-us/provider-detail/matlab.html |
| GNU Octave | شمار کل بسته‌ها در این دور از صفحهٔ رسمی استخراج نشد: **نامشخص**؛ فهرست زندهٔ بسته‌ها (control، communications، statistics، image، symbolic و…) با به‌روزرسانی‌های دسامبر ۲۰۲۶ وجود دارد | بستهٔ جامعه‌ای Octave Packages | https://gnu-octave.github.io/packages/ |
| Scilab | ۳۳۰ تولباکس در ATOMS («330 toolboxes found») | ماژول ATOMS؛ کیفیت و تازگی یکدست نیست، برخی از ۲۰۱۲–۲۰۱۸ | https://atoms.scilab.org/ |
| Julia | رسمی: «بیش از ۱۲٬۰۰۰ بستهٔ ثبت‌شده در General»؛ کاتالوگ juliapackages: ‏۱۶٬۹۲۱ UUID ثبت‌شده و ۴۵٬۲۹۵ هویت کاتالوگی | دو تعریف متفاوت؛ عدد رسمی محافظه‌کارانه‌تر است | https://julialang.org/community/packages/index.html ؛ https://www.juliapackages.com/coverage |
| NumPy/SciPy | SciPy: زیرماژول‌های cluster, constants, fft, integrate, interpolate, linalg, optimize, signal, sparse, spatial, special, stats و…؛ پیرامونش PyPI با ۹۷۷٬۴۹۰ پروژه (۲۰۲۶-۱۲-۲۳، نقل از صفحهٔ زندهٔ PyPI) | PyPI اکوسیستم Python است، نه «تولباکس SciPy»؛ مقایسه با ۹۰ تولباکس MATLAB قیاس مع‌الفارق است اما برای کاربر واقعی همان انبوهی در دسترس است | https://scipy.github.io/devdocs/reference/ ؛ https://gumbel.dev/reference/research-25-pain-points-package-management |
| FreeMat | ادعای خود پروژه: «تقریباً ۹۵٪ ویژگی‌های MATLAB (آماری ساختگی)» — خودشان ساختگی بودنش را نوشته‌اند؛ شمار تابع: **نامشخص** | ادعای بی‌پشتوانه، استفاده نشود | https://freemat.sourceforge.net/ |
| **تراز** | **۷٬۱۵۴ builtin؛ هسته ۱٬۸۶۷ تست سبز** | شمار نام/تابع داخلی، نه بستهٔ بیرونی؛ با «۹۰ تولباکس» و «۱۲٬۰۰۰ بسته» هم‌جنس نیست | دادهٔ ورودی همین مأموریت |

دانلود ماهانه (نشانهٔ کشش، نه کاربر): NumPy حدود ۱٫۱ میلیارد و SciPy حدود ۳۹۲٫۱ میلیون در ماه (نوامبر ۲۰۲۶، بیشترش CI و نصب خودکار است، نه انسان) — http://exa.ai/exapedia/python-math-libraries . برای تراز، شمار دانلود PyPI در این پژوهش گرفته نشد: **نامشخص**.

## ۴) جامعه (اندازه‌گیری ۲۰۲۶-۱۲-۲۹)

| سامانه | GitHub ستاره/فورک | مشارکت‌کننده | انجمن/نشانهٔ فعالیت | منبع |
|---|---|---|---|---|
| Julia | ۴۹٬۳۵۱ / ۵٬۹۳۶ (API همین روز) | ۱٬۷۴۳ کل؛ ۱۸۶ فعال در ۱۲ ماه گذشته | Discourse فعال؛ نظرسنجی کاربر ۲۰۲۵: ۷۲۱ پاسخ؛ MIT News: «بیش از ۱ میلیون کاربر» (ادعای نهادی، روش شمارش **نامشخص**) | https://github.com/JuliaLang/julia ؛ https://julialang.org/assets/2025-julia-user-developer-survey.pdf ؛ https://news.mit.edu/2026/how-mit-research-project-became-global-programming-language-0831 |
| NumPy | ۳۳٬۷۹۷ / ۱۳٬۱۸۵ (۲۰۲۶-۱۲-۲۹) | **نامشخص** در این دور | — | https://gitnova.dev/en/r/numpy/numpy |
| SciPy | ۱۵٬۳۷۲ / ۶٬۳۱۵ (خزش همین روز) | حدود ۴۲۰ نگهدارنده/مشارکت‌کننده در گزارش Snyk (تعریفش روشن نیست) | — | https://github.com/scipy/scipy ؛ https://security.snyk.io/package/pip/scipy |
| GNU Octave | ۷۰۶ / ۱۱۳ (API همین روز) — **آینهٔ GitHub است، خانهٔ اصلی Mercurial/Savannah؛ ستاره کم‌برآورد است** | **نامشخص** | Discourse انجمن اصلی؛ جلسهٔ توسعه‌دهندگان ۲۰۲۶-۱۲-۲۲ مستند است | https://github.com/gnu-octave/octave ؛ https://www.octave.org/support |
| Scilab | ۴۰۸ / ۹۴ (API همین روز) — خانهٔ اصلی GitLab است؛ ستاره کم‌برآورد است | **نامشخص** | Discourse سایلب؛ ادعای ثانویهٔ «حدود ۱۰۰٬۰۰۰ دانلود/ماه» راستی‌آزمایی نشد | https://en.wikipedia.org/wiki/Scilab |
| MATLAB | مخزن عمومی ندارد: **نامشخص** | **نامشخص** | MATLAB Central/File Exchange زنده است؛ شمار کل ارسال‌ها در این دور استخراج نشد: **نامشخص** | https://www.mathworks.com/matlabcentral/fileexchange/ |
| FreeMat | **نامشخص** | **نامشخص** | بی‌نگهدار از ۲۰۱۳ | https://snapcraft.io/install/freemat-unofficial/manjaro |
| **تراز** | **۱ / ۲ (API همین روز)؛ ۳ issue باز** | **۲ PR بیرونی ادغام‌شده** | انجمن: **نامشخص/نداردِ اثبات‌شده** | https://github.com/alirvzv/taraz |

حکم: شکاف جامعه سه تا چهار مرتبهٔ بزرگی است (۱ در برابر ۱۵٬۰۰۰ تا ۴۹٬۰۰۰ ستاره). این با تابع بیشتر بسته نمی‌شود؛ با کاربر واقعی، نصب آسان و پاسخ‌گویی بسته می‌شود.

## ۵) سکوها، حجم نصب، شروع

| سامانه | Windows | Linux/macOS | حجم | شروع/تأخیر نخستین اجرا | منبع |
|---|---|---|---|---|---|
| MATLAB R2026b | Windows 11/10 (22H2) x86-64؛ ARM با شبیه‌سازی | Ubuntu/Debian/RHEL/SLES؛ macOS فقط Apple Silicon (Intel حذف شده) | فقط MATLAB ‏۴٫۶GB، معمول ۵–۸GB، همهٔ محصولات ۲۵GB (Windows)؛ RAM حداقل ۸GB | بنچمارک شخص ثالثِ رقیب (R2023b، ‏i5-10600K، ‏Windows 11): دسکتاپ گرم ۳٫۹۰ ثانیه، سرد ۲۴٫۳ ثانیه — ادعای رقیب، نه اندازه‌گیری ما | https://la.mathworks.com/support/requirements/matlab-system-requirements.html ؛ https://github.com/campuslivre/matlivre |
| GNU Octave 11.3 | بله، ۶۴بیتی | بله؛ macOS از راه Homebrew/MacPorts (نصب‌کنندهٔ مستقیم رسمی **نامشخص**) | در این دور راستی‌آزمایی نشد: **نامشخص** | **نامشخص** | https://wiki.octave.org/Release_History |
| Scilab 2027 | Windows x86-64؛ ARM64 آزمایشی | Linux ‏tar.xz؛ macOS ‏Intel و ARM64 | نصب‌کنندهٔ Windows ‏۳۳۷٫۱MB (گزارش شخص ثالث از فایل رسمی) | **نامشخص** | https://www.scilab.org/download ؛ https://exeatlas.com/en/download/scilab/ |
| Julia 1.13 | Windows 10+ x86-64، Tier 1 | Linux و macOS (Intel و Apple Silicon) Tier 1؛ FreeBSD Tier 2 | **نامشخص** در این دور | «time to first plot» مسئلهٔ شناخته‌شده؛ 1.13 پیش‌کامپایل بسته‌ها را حدود ۳۰٪ سریع‌تر از 1.12 اعلام کرده (نقل از اعلامیه)؛ شروع REPL حدود ۰٫۴ ثانیه در یک وبلاگ فنی ۲۰۲۱ (کهنه) | https://julialang.org/downloads/support/ ؛ https://lwn.net/Articles/856819/ |
| NumPy/SciPy | wheel آمادهٔ Windows (از جمله ARM64) | wheel برای Linux/macOS | wheel نمونهٔ NumPy حدود ۱۱–۱۷MB بسته به سکو؛ SciPy **نامشخص**؛ Python و بقیهٔ پشته جدا حساب می‌شود | import و شروع Python: **نامشخص** در این دور | https://pypi.org/project/numpy |
| FreeMat 4.2 | Windows کهنه (Win32/MinGW)؛ کارکرد روی Windows 11 **نامشخص/اثبات‌نشده** | Linux و Mac OS X کهنه | Snap ‏۱۱۶٫۶MB | **نامشخص** | https://freemat.sourceforge.net/ ؛ https://snapupdates.popey.com/snap/freemat-unofficial |
| **تراز** | **نامشخص/اثبات‌نشده در این پژوهش** (شاهد Windows در دادهٔ ورودی نیست) | Python ≥3.10 با وابستگی numpy و scipy | **نامشخص** | **نامشخص** (اندازه‌گیری این دور انجام نشد) | pyproject.toml مخزن |

## ۶) سرعت: ادعا، روش، سخت‌افزار

- **Julia**: میکروبنچمارک رسمی قدیمی روی Xeon E7-8850 تک‌هسته‌ای، زمان نسبی به C=1.0: ‏fib جولیا ۰٫۹۱ در برابر MATLAB ‏۱۹۹۲ و Octave ‏۳۲۱۲؛ ولی rand_mat_mul هر سه نزدیک ۱٫۰–۳٫۴ است — یعنی حلقهٔ اسکالر زمین جولیاست، جبر خطیِ BLAS زمین همه. نسخه‌ها کهنه‌اند (Julia 0.2، ‏MATLAB R2012a، ‏Octave 3.6.4 در آن جدول) و برای حکم امروز کافی نیستند؛ فقط جهت را نشان می‌دهند. https://raw.githubusercontent.com/Ivo-Balbaert/julialang.github.com/master/index.md
- **Octave**: JIT آزمایشی LLVM در 3.8 آمد و در ۲۰۲۱ از درخت حذف شد؛ مفسر مانده است. ادعای رقیب (RunMat): حلقه‌محور ۱۰ تا ۱۰۰ برابر کندتر از MATLAB/Julia. نمونهٔ منفرد در وبلاگ MathWorks: همان مسئلهٔ دینامیک آشوبناک MATLAB R2025b ‏۰٫۵ ثانیه، Python/NumPy ‏۳٫۳ ثانیه، Octave 8.4 ‏۱۰ ثانیه (سخت‌افزار و تکرارپذیری **نامشخص**). کد برداری‌شدهٔ BLAS‌محور این شکاف را ندارد. https://runmat.com/blog/matlab-vs-octave ؛ https://www.mathworks.com/matlabcentral/discussions/ai/888245-prototyping-matlab-code-in-claude-s-container-with-octave
- **MATLAB**: JIT دارد؛ در همان نمونهٔ بالا ۶٫۶ برابر Python و ۲۰ برابر Octave بود. بنچمارک ۱۲ موردیِ رقیب (MatLivre، ‏i5-10600K، ‏Windows 11، ‏MATLAB R2023b در برابر Octave 11.3 و Scilab 2025.0): میانگین هندسی Octave و Scilab هر دو ۸۳ برابر کندتر از آن رقیب و MATLAB ‏۵٫۵ برابر کندتر — مجموعه کوچک و به سود کامپایل حلقهٔ سازنده‌اش است؛ عدد را حکم عمومی نکنید. https://github.com/campuslivre/matlivre
- **Scilab**: بنچمارک مستقل تازه و معتبر در این دور یافت نشد: **نامشخص**، جز همان ادعای رقیب بالا و گزارش دانشگاهی ۲۰۱۱/۲۰۱۲ (Tara، ‏MATLAB R2011a، ‏FreeMat 4.0، ‏Scilab 5.3.1) که Scilab و FreeMat را در اندازه و کارایی مسئله محدود یافت — کهنه است. http://profs.scienze.univr.it/~caliari/pdf/octave.pdf
- **NumPy/SciPy**: سرعت از BLAS و کد کامپایل‌شدهٔ زیرین می‌آید؛ حلقهٔ خالص Python کند است (همان جدول جولیا: fib پایتون ۳۰٫۴ برابر C). «Python کند است» و «NumPy سریع است» هر دو، بسته به شکل کد، درست‌اند.
- **FreeMat**: JIT و BLAS در فهرست ویژگی‌اش هست؛ اندازه‌گیری معتبر تازه: **نامشخص**. https://www.linuxlinks.com/FreeMat/
- **تراز**: در این پژوهش هیچ بنچمارک هم‌شرایطی با رقبا اجرا نشد: سرعت نسبی **نامشخص**. هر ادعای «سریع‌تر از X» بدون جدول روش/سخت‌افزار/نسخه، طبق قاعدهٔ همین سند ممنوع است.

## ۷) نمودار، GUI و معادل Simulink

| سامانه | نمودار/GUI | معادل Simulink | منبع |
|---|---|---|---|
| MATLAB | دسکتاپ کامل، Live Editor، App Designer | خود Simulink + Simscape و تولید کد | https://www.16idc.com/en-us/provider-detail/matlab.html |
| GNU Octave | GUI دسکتاپ و نمودار 2D/3D سازگار با نحو MATLAB | ندارد؛ راه فرعی هم‌شبیه‌سازی با Xcos سایلب با نسخه‌های کهنهٔ مشخص (Scilab 5.5.2) مستند است | https://wiki.octave.org/wiki/index.php?title=Sci_cosim&oldid=10382 |
| Scilab | محیط دسکتاپ، SciNotes؛ در 2027 ویرایشگر وب‌محور و دیباگر و دستیار AI در SciNotes | **Xcos** — نزدیک‌ترین معادل آزاد Simulink؛ کتابخانهٔ بلوک و تولید کدش کوچک‌تر/ضعیف‌تر از Simulink گزارش شده و مدل .slx مستقیم باز نمی‌شود | https://en.wikipedia.org/wiki/Scilab ؛ https://opensourcealternative.dev/tools/scilab/ |
| Julia | REPL + Pluto/Jupyter؛ نمودار با بسته‌ها (Plots و…) | معادل یکپارچهٔ بلوک‌دیاگرامی هم‌ردهٔ Simulink: **نامشخص/نداردِ اثبات‌شده** در این دور | https://en.wikipedia.org/wiki/Julia_(programming_language) |
| NumPy/SciPy | نمودار با Matplotlib و GUI با پشتهٔ Python؛ محیط یکپارچهٔ واحد ندارد | ندارد | https://scipy.github.io/devdocs/reference/ |
| FreeMat | نمودار 2D/3D و OpenGL و VTK؛ ساخت GUI/ویجت در فهرست «پشتیبانی‌نشده»ی خودش | ندارد | https://freemat.sourceforge.net/ |
| **تراز** | در این پژوهش اثبات نشد: **نامشخص** | **نامشخص/نداردِ اثبات‌شده** | — |

## ۸) ضعف‌های شناخته‌شده

- **MATLAB**: قیمت انباشتهٔ تولباکس‌ها؛ کد برای گیرنده هم مجوز می‌خواهد؛ حجم ۵–۲۵GB و شروع کند (ادعای رقیب بالا)؛ حذف macOS اینتلی در R2026؛ وابستگی به فعال‌سازی و حساب MathWorks.
- **Octave**: بی JIT و بی GPU؛ سازگاری ناقص با MATLAB تازه (مثلاً `arguments` و جای تابع محلی در اسکریپت، طبق وبلاگ MathWorks)؛ تولباکس‌های تخصصی MATLAB را ندارد؛ Simulink ندارد.
- **Scilab**: نحو و نام تابع‌ها با MATLAB یکی نیست و مهاجرت بازنویسی می‌خواهد؛ Xcos کوچک‌تر از Simulink؛ اکوسیستم ATOMS ناهمگون و بخشی کهنه؛ جامعهٔ GitHub کوچک (خانهٔ اصلی GitLab است و شمار واقعی کاربر **نامشخص**).
- **Julia**: تأخیر نخستین اجرا/نخستین نمودار؛ نظرسنجی ۲۰۲۴: ۶۴٪ «کاربر جولیا در حوزه‌ام کم است» را مشکل اصلی غیرفنی دانستند و فقط ۱۶٪ کاربرد تولیدیِ حیاتی گزارش کردند (نقل مقالهٔ arXiv از نظرسنجی)؛ بسته‌ها از PyPI کمترند و حوزه‌های باریک ممکن است wrapper بخواهند. https://arxiv.org/pdf/2410.10908
- **NumPy/SciPy**: زبان MATLAB نیست؛ نمایه از صفر، نحو متفاوت و بازنویسی لازم؛ محیط یکپارچه و Simulink ندارد؛ مونتاژ پشته (ویرایشگر، نوت‌بوک، نمودار) بر عهدهٔ کاربر است.
- **FreeMat**: از ۲۰۱۳ بی‌نسخه و بی‌نگهدار؛ نصب روی سکوی امروز اثبات‌نشده؛ تابع‌های گمشده حتی در آزمون ۲۰۱۱ (kron، ‏pcg، ‏mesh).
- **تراز**: آلفا؛ ۱ ستاره و ۲ فورک؛ کاربر واقعی اثبات‌شده در این پژوهش: **نامشخص**؛ Windows، حجم، شروع، سرعت نسبی، GUI و معادل Simulink همه **نامشخص**. این‌ها ضعف قطعی نیستند؛ خلأ شاهدند و تا شاهد نیاید، ادعای برتری در آن محورها ممنوع است.

## ۹) کاربران از MATLAB به کجا می‌روند و چرا

شاهد نظرسنجیِ مستقیمِ «مهاجران MATLAB» در این دور یافت نشد؛ آنچه هست، سه دسته شاهد غیرمستقیم است و باید همان‌گونه خوانده شود:

1. **چرا ترک می‌کنند** (جمع‌بندی‌های ۲۰۲۶ با قیمت رسمی): هزینهٔ مجوز و انباشت تولباکس (پایه ۱٬۰۵۰ + Simulink ‏۱٬۵۸۵ در سال)، نیاز گیرندهٔ کد به مجوز، سقف MATLAB Online رایگان (۲۰ ساعت/ماه)، و Python-محور بودن کتابخانه‌های تازهٔ ML و داده. https://julius.ai/articles/matlab-alternatives ؛ https://www.codersarts.com/tasks/convert-matlab-research-code-to-python
2. **به کجا**: Octave برای اجرای همان فایل‌های .m با کمترین بازنویسی؛ Python/NumPy/SciPy برای ماندن درازمدت و اکوسیستم و استخدام؛ Julia برای سرعت و گریز از «مسئلهٔ دو زبان» (نمونهٔ اولیه در MATLAB و بازنویسی در C)؛ Scilab/Xcos وقتی نمودار بلوکی لازم است. https://www.itserva.com/blog/matlab-alternatives/
3. **نشانهٔ نظرسنجی**: در نظرسنجی کاربران Julia در ۲۰۲۵ (۷۲۱ پاسخ، جذب از کانال‌های خود جولیا — نمونه نمایندهٔ بازار نیست) استفادهٔ منظم از MATLAB در میان پاسخ‌دهندگان رو به کاهش گزارش شده و برنامهٔ سال بعد هم کمتر است؛ درصد دقیق از متن استخراج‌شده خوانا نبود: **نامشخص**. https://julialang.org/assets/2025-julia-user-developer-survey.pdf

درصدهای آمادهٔ اینترنتی مانند «۸۵–۹۰٪ اسکریپت‌ها در Octave بی‌تغییر اجرا می‌شوند» در این دور منبع روش‌دار نداشتند و به‌عنوان عدد پذیرفته نشدند: **نامشخص**.

## ۱۰) نامشخص‌ها (فهرست صریح)

- شمار کل بسته‌های Octave؛ شمار مشارکت‌کنندهٔ Octave و Scilab و NumPy؛ شمار کل کاربران MATLAB و ارسال‌های File Exchange؛ دانلود ماهانهٔ Scilab و تراز.
- حجم نصب و زمان شروع Octave و Julia؛ حجم SciPy؛ سرعت مستقل تازهٔ Scilab و FreeMat؛ سرعت نسبی تراز با هر رقیب.
- Windows، GUI، نمودار و معادل Simulink برای تراز؛ تاریخ دقیق انتشار 2.0.0a2.
- قیمت و دسترس‌پذیری قانونی MATLAB در ایران؛ درصد دقیق مهاجرت از MATLAB و مقصدها.

## نتیجه برای تراز

رقبای زنده یا پول و اعتماد دارند (MATLAB)، یا اکوسیستم (Python)، یا سرعت کامپایل‌شده (Julia)، یا سازگاری نحو (Octave)، یا Xcos (Scilab). تراز امروز روی کاغذِ همین سند فقط دو دارایی اثبات‌شده دارد: ۷٬۱۵۴ builtin با ۱٬۸۶۷ تست سبز، و رایگان و MIT بودن — دومی را چهار رقیب دیگر هم دارند. محور برنده‌شدن، تابعِ بیشتر نیست؛ شاهد است: نصب Windows بی‌دردسر، بنچمارک هم‌شرایط با روش و سخت‌افزار، و نخستین کاربر واقعی. تا آن سه نیاید، هر مقایسه‌ای که تراز را جلو بیندازد توهم است.
