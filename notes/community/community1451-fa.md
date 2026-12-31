<!-- Gholam: lane6 community/agent-discoverability audit step1451; surfaces read-only, coordinator syncs -->
# جامعه و کشف‌پذیری ایجنت — گام ۱۴۵۱

تاریخ: ۲۰۲۶-۱۲-۳۱. فقط خواندنی از روی دیسک؛ هیچ سطح عمومی و کد ویرایش نشد، پوش/ایشو/PR ساخته نشد، کامیت نشد. HEAD هنگام چک: `a267a05` (step1440-1445)، درخت پاک. عدد جاری مبنا: بیلتین ۷٬۴۳۸، پیکره 144/144، هسته ۱٬۸۶۸، ‏fft16 ‏1.64-1.68x NumPy (گام ۱۴۴۲)، ‏sum ‏1.45-1.48x NumPy (گام ۱۴۴۴). مبنای مقایسه: فهرست سینک `notes/community/community1445-fa.md`.

## حکم کوتاه

- **fft سینک شده است:** رقم جاری 1.64-1.68x گام ۱۴۴۲ در هر چهار سطح حاملش هست (پایین). مورد ۱ گام ۱۴۴۵ (کامنت `index.html:133`) هم بسته شده و حالا «step1442 gap numbers synced (sum step1435, FFT step1442)» است.
- **sum کهنه است، در هر چهار سطح:** هر چهار سطح هنوز رقم جاری را 1.25-1.41x گام ۱۴۳۵ می‌گویند، درحالی‌که گام ۱۴۴۴ صریح نوشته این نسبت با بازوی NumPy امروز بازتولید نمی‌شود و «نباید سطح عمومی روش بمونه» (`notes/competitor/competitor1444-fa.md:87`). سینک دقیقش بخش بعدی است.
- بقیهٔ موردهای گام ۱۴۴۵ (دوگانگی 20/48، منشأ و تاریخچهٔ llms.txt، ادعای مثال کمک README-public، گرد کردن حلقهٔ داغ/استارت سرد) هنوز بازند؛ پایین با خط و جایگزین دقیق آمده‌اند.

## ریموت و احراز و پوش

- `git remote -v`: خروجی خالی — هیچ ریموتی نیست؛ پوش از این ماشین ناممکن است.
- `gh auth status`: ‏`You are not logged into any GitHub hosts.` — احراز نشده؛ لاگین تلاش نشد.
- شمار زندهٔ ایشو/PR وریفای‌پذیر نیست و عددی برایش ساخته نشد؛ فعالیت ساختگی هم ساخته نشد. آخرین شمار وریفای‌شدهٔ ثبت‌شده گام ۱۳۳۴ است: ۳۳ ایشوی باز، ۰ PR (`notes/community/community1334-fa.md`)؛ پس کف ۱۲ ایشوی واقعی محدوده‌دار روی کاغذ برقرار است و ایشوی تازه لازم نیست.

## نام Muse و اعتبار عمومی

- در هر هفت سطح (`README.md`، `README-public.md`، `llms.txt`، `benchmarks.json`، `index.html`، `pyproject.toml`، `DOCS-fa.md`) اشارهٔ واژه‌ای به Muse و Anthropic و Jameh صفر است (grep با مرز واژه).
- اعتبار فقط Alireza Bozorgi است: `README.md:157`، `README-public.md:162`، `llms.txt:13`، `index.html:162`، `pyproject.toml:10`. در `benchmarks.json` و `DOCS-fa.md` نام نویسنده‌ای نیست.
- کامنت داخلی «Gholam» در سورس عمومی دیده می‌شود: `index.html:133`، `pyproject.toml:10` و `pyproject.toml:23`. Muse نیست؛ طبق قانون کامنت وفا عمدی است، فقط ثبت شد.

## عددهای تیتر: هم‌خوان‌اند

- بیلتین ۷٬۴۳۸: `README.md:23,51,66,103,128`، `README-public.md:64,72,116,150`، `index.html:7,74,111,118`، `llms.txt:30`، `benchmarks.json:451` (مقدار 7438 خط ۴۵۳)، `pyproject.toml:8`. در `DOCS-fa.md` عدد تیتر نیست (نه کهنه، نه تازه).
- پیکره 144/144: `README.md:17` (بج) و `:69` ‏(144 / 144)، `README-public.md:19` (بج) و `:75`، `index.html:121` ‏(144 / 144)، `llms.txt:36`، `benchmarks.json:471`. در `pyproject.toml` و `DOCS-fa.md` نیست.
- هسته ۱٬۸۶۸: `README.md:15` (بج)، `:67,134,145`، `README-public.md:17` (بج)، `:73,155`، `index.html:7,75,119,139`، `llms.txt:34`، `benchmarks.json:457-459`. در `pyproject.toml` و `DOCS-fa.md` نیست.

## fft: سینک است، با یک قید شاهد

- رقم جاری 1.64-1.68x گام ۱۴۴۲ (تراز 3.56-3.66 us) در `README.md:132`، `README-public.md:154`، `llms.txt:97` و `index.html:135` ‏(~1.65×) یکی است؛ رقم‌های پیشین (1.91-2.02x گام ۱۴۳۵، 2.03-2.09x گام ۱۴۲۱) فقط تاریخچه با شمارهٔ گام‌اند. `benchmarks.json:1164` ‏(steps_1440_1445) هم 2.10-2.16x ← 1.64-1.68x را ثبت کرده و رقم 2.11-2.15x گام ۱۴۴۴ را درست با برچسب pre-1442 آورده است؛ فیلد «جاری» جداگانه‌ای برای fft در benchmarks.json نیست که کهنه باشد.
- **قید شاهد:** رقم 1.64-1.68x فقط از بنچ A/B خود لاین سرعت گام ۱۴۴۲ آمده (`notes/speed/speed1442-fa.md`)؛ بازسنجی مستقل رقیب بعد از ۱۴۴۲ هنوز نیست (گام ۱۴۴۴ پیش از ۱۴۴۲ و روی HEAD ‏`c40ee63` بود). تا آن بازسنجی، رقم با برچسب گام ۱۴۴۲ بماند و قطعیِ نهایی خوانده نشود.

## sum: کهنه است — سینک دقیق هماهنگ‌کننده

شاهد تازه دوتاست و هر دو یک بازه می‌دهند: گام ۱۴۴۴ تراز 5.14-5.21 us در برابر NumPy ‏3.53-3.56 us، نسبت **1.45-1.48x**؛ و کنترل sum گام ۱۴۴۲ بعد از کرنل fft هم 5.18-5.32 us در برابر 3.59-3.67 us، نسبت 1.43-1.48x، با کنترل تخت (پسرفت نکرده). عدد مطلق تراز از گام ۱۴۳۵ تکان نخورده (5.16-5.23 us)؛ اختلاف نسبت از سریع‌تر بودن بازوی NumPy این جلسه‌هاست (3.53-3.56 در برابر 3.71-4.12 us جلسهٔ ۱۴۳۵)، نه پسرفت تراز. قرارداد دقت هم یکی نیست: تراز longdouble، ‏NumPy ‏float64.

**قید شاهد (عدد تمیز یگانه وجود ندارد):** نسبت sum به جلسهٔ سنجش حساس است؛ جایگزین‌ها باید شمارهٔ گام و عدد مطلق و قید دقت را با خود داشته باشند و رقم 1.45-1.48x نباید به‌عنوان پسرفت یا رقم یخ‌زده خوانده شود.

1. `README.md:132` — تکهٔ «ready-vector sum about 1.25-1.41x slower than NumPy warmed (step 1435 seat dispatch, 5.16-5.23 us;» شود:
   «ready-vector sum about 1.45-1.48x slower than NumPy warmed (step 1444 competitor re-measure, Taraz 5.14-5.21 us vs NumPy 3.53-3.56 us; the step-1435 reading of 1.25-1.41x used a slower NumPy arm, 3.71-4.12 us, and is superseded;» — بقیهٔ زنجیرهٔ تاریخچهٔ همان خط (1428/1437/1414/1411/1388 و قید long-double) سر جایش بماند.
2. `README-public.md:154` — «Ready-vector sum about 1.25-1.41x slower than NumPy warmed (step 1435)» شود:
   «Ready-vector sum about 1.45-1.48x slower than NumPy warmed (step 1444, Taraz 5.14-5.21 us; long-double vs NumPy float64)».
3. `llms.txt:98` — «Ready-vector sum: about 1.25-1.41x slower than NumPy warmed (step 1435 seat dispatch, 5.16-5.23 us; step 1428 fastcall read 1.56-1.57x, verified step 1437)» شود:
   «Ready-vector sum: about 1.45-1.48x slower than NumPy warmed (step 1444 competitor re-measure, Taraz 5.14-5.21 us vs NumPy 3.53-3.56 us; step 1435 read 1.25-1.41x with a slower NumPy arm, 3.71-4.12 us, superseded; step 1428 fastcall read 1.56-1.57x, verified step 1437; Taraz accumulates long-double, NumPy float64)».
4. `index.html:134-135` — «Ready-vector sum ~1.3× NumPy warmed (step 1435)» شود «Ready-vector sum ~1.5× NumPy warmed (step 1444)»، و کامنت `index.html:133` شود «step1444/1442 gap numbers synced (sum step1444, FFT step1442)».
5. `benchmarks.json` — فیلد جاری sum ندارد؛ `steps_1440_1445` خط ۱۱۶۴ رقم 1.45-1.48x را ثبت کرده و `steps_1433_1439` خط ۱۱۶۳ رقم 1.25-1.41x را به‌عنوان تاریخچهٔ گام ۱۴۳۵ درست نگه داشته است. تغییری لازم نیست.

## کهنگی‌های بازمانده از گام ۱۴۴۵ (دقیق، برای سینک هماهنگ‌کننده)

1. **دوگانگی 20/48 و 27/48 هنوز باز است:** `benchmarks.json:475-477` ورودی شمارش را با `"value": "20/48"` (گام ۱۰۰۶) رقم جاری نشان می‌دهد، متنش می‌گوید «corpus not re-measured since» و `benchmarks.json:663` و `llms.txt:721` همان 20/48 را بی‌قید می‌آورند؛ ولی `README.md:132` و `llms.txt:47-51` ‏27/48 گام ۱۳۶۸ را با قید درخت موازی/ناپاک گزارش می‌کنند. سینک: به هر سه جای `benchmarks.json:475` (متن method)، `benchmarks.json:663` و `llms.txt:721` افزوده شود: «Step 1368 re-ran the same 48 scripts and read 27/48 on a dirty parallel tree, not a clean HEAD; a clean-HEAD re-measure is still owed (issue #45).» مقدار `"20/48"` عوض نشود؛ **شاهد تمیز برای 27/48 وجود ندارد** و رقم تازه‌ای ساخته نشود.
2. **منشأ عددها در llms.txt کهنه است، خود عددها درست‌اند:** `llms.txt:30-31` بیلتین را «re-counted coordinator step 1385» می‌گوید درحالی‌که `benchmarks.json:451` بازشماری گام ۱۴۳۲ است — شود «re-counted coordinator step 1432». ‏`llms.txt:34-35` هسته را «still green through step 1393» می‌گوید — شود «still green through step 1445 (HEAD a267a05)» (شاهد: پیام کامیت HEAD، core 1868). ‏`llms.txt:36` برای 144/144 شمارهٔ گام ندارد — «coordinator re-run» شود «coordinator re-run step 1432» تا با `benchmarks.json:457` یکی شود، یا گام اجرای تازهٔ هماهنگ‌کننده بنشیند.
3. **تاریخچهٔ llms.txt در گام ۱۳۶۲ ایستاده:** آخرین ورودی `llms.txt:1020-1025` (step 1356/1362) است؛ گام‌های ۱۳۶۳ تا ۱۴۴۵ در تاریخچه نیستند. در benchmarks.json هم `steps_1419_1425` (خط ۱۱۶۱)، `steps_1426_1432` (۱۱۶۲)، `steps_1433_1439` (۱۱۶۳) و `steps_1440_1445` (۱۱۶۴) داخل بلوک `steps_1364_1369_2026_12_31` لانه کرده‌اند و برای گام‌های ۱۳۷۰ تا ۱۴۱۸ بلوکی نیست. تیترها درست‌اند، دفتر عقب است؛ متن جایگزین آماده‌ای این‌جا نیست، هماهنگ‌کننده خلاصهٔ گام‌ها را از روی کامیت‌ها بنویسد.
4. **ادعای مثال کمک در README-public قوی‌تر از بقیه است:** `README-public.md:64` ‏«Help with a runnable example per function ✅ 7,438»، ‏`:72` ‏«every one ships help text with a runnable example» و `:116` ‏«help with a runnable example, for all 7,438 builtins»؛ ولی `README.md:66` و `index.html:74,111` و `llms.txt:1032` می‌گویند مثال برای «most» است. **شاهدی برای مثالِ هر ۷٬۴۳۸ تا در دست نیست**؛ روایت محتاطانه بنشیند: خط ۶۴ شود «Help text per function, example for most | ✅ 7,438 builtins»، خط ۷۲ شود «help text for every one, a runnable example for most»، خط ۱۱۶ شود «help text for all 7,438 builtins, example for most». این سطح README پی‌پای هم هست (`pyproject.toml:9`)، پس ادعای قوی‌ترش مستقیم به پی‌پای می‌رود.
5. **گرد کردن و سنجهٔ متفاوت (کم‌اولویت، عددی عوض نشود):** حلقهٔ داغ `README.md:52,72` ‏417x در برابر `README-public.md:53,78,86` و `index.html:77,94` ‏≈400×؛ استارت سرد `README.md:71` ‏«about 376 ms CPU» برای `taraz -e "disp(1+1)"` در برابر `README-public.md:77` ‏«31–55 ms» برای `taraz --version`. هر دو برچسب سنجه دارند و شاهد تازه‌ای برای یکدست‌کردنشان نیست؛ اگر سینک شد فقط برچسب `README-public.md:77` شود «Cold start (--version only)» تا خوانندهٔ سطحی گمراه نشود.

## کشف‌پذیری ایجنت

- llms.txt کامل است و چیزی اختراع نشده: نصب `pip install taraz-ie`، فرمان `taraz`، دو مثال با خروجی دقیق (`llms.txt:17-25`)، قید PyPI ‏2.0.0a2 در برابر repo آمادهٔ 2.0.0-alpha.3 (`pyproject.toml:7` هم همان) و نبود باینری مستقل، Python 3.10+ و NumPy/SciPy، بخش «How an agent should verify» و لینک‌های README/benchmarks/DOCS-fa/OR-EXAMPLES/MIGRATION/COMPAT/FUNCTIONS-en/Issues/PyPI/Site (خط‌های ۱۰۳۹-۱۰۵۶)؛ کهنگی FUNCTIONS-en ‏(۲٬۶۹۱ تابع) صریح افشا شده است.
- `DOCS-fa.md` عدد تیتر و نام نویسنده ندارد و با بقیه ناسازگار نیست؛ چیزی برای سینک ندارد.

## ایشوها: کف ۱۲ برقرار است، فهرست محلی است

- آخرین وریفای ثبت‌شده گام ۱۳۳۴: ۳۳ ایشوی باز، ۰ PR؛ `.github/ISSUE_TEMPLATE/` سه قالب دارد (bug_report، feature_request، good_first_issue). شمار زنده از این ماشین وریفای‌پذیر نیست (بی‌ریموتی + gh احرازنشده)؛ کف ۱۲ روی کاغذ برقرار است.
- **روی دیسک بسته/کهنه، بعد از پوش و با احراز بسته یا به‌روز شوند:** #35 (X14/X15 گام‌های ۱۴۲۶-۱۴۳۲ بسته شد)، #46 (هر شش رده گام ۱۲۹۷ بسته شد)، #49 (عنوان کهنه؛ تا گام ۱۳۵۵ به ۱۴ ← ۰ رسید)، #5 (عنوان «FFT gap to Octave» کهنه؛ رقم کنونی fft16 ‏1.64-1.68x NumPy گام ۱۴۴۲ است و Octave برای این سنجه سنجیده نشده)، #41 (رقم 84x عنوان کهنه؛ خواندن struct اسکالر 2.34-2.36 us و برداری 1.48-1.50 us گام ۱۴۴۴)، #45 (بازسنجی HEAD تمیز 27/48 هنوز بدهکار است؛ باز بماند)، #8 (نیمه‌بسته؛ rice.png هنوز جایگزین ندارد)، #12 (احتمالاً بسته‌شدنی، فقط یک فرم از روی دیسک وریفای شده).

## حکم

پوش و فعالیت بیرونی همچنان ناممکن (بی‌ریموتی + gh احرازنشده) و هیچ فعالیت ساختگی ساخته نشد. تیتر هر سطح با عدد جاری (۷٬۴۳۸ / 144/144 / ۱٬۸۶۸) هم‌خوان است، Muse/Anthropic/Jameh در هیچ سطح عمومی نیست و اعتبار فقط Alireza Bozorgi است. fft با رقم 1.64-1.68x گام ۱۴۴۲ سینک شده ولی بازسنجی مستقل رقیب بعد از ۱۴۴۲ بدهکار است. **تنها کهنگی عددی جاری sum است: هر چهار سطح (`README.md:132`، `README-public.md:154`، `llms.txt:98`، `index.html:134-135`) هنوز 1.25-1.41x گام ۱۴۳۵ را رقم جاری می‌گویند و باید به 1.45-1.48x گام ۱۴۴۴ با عدد مطلق 5.14-5.21 us و قید دقت بروند**؛ نسبت به جلسه حساس است و شاهد یخ‌زده‌ای ندارد. بعد از آن به ترتیب: دوگانگی 20/48 (`benchmarks.json:475,663` و `llms.txt:721`، بی‌تغییر مقدار)، منشأ llms.txt (خط‌های ۳۰-۳۶)، ادعای مثال کمک README-public (خط‌های ۶۴، ۷۲، ۱۱۶)، تاریخچهٔ عقب‌ماندهٔ llms.txt. کف ۱۲ ایشو با ۳۳ ایشوی بازِ آخرین وریفای (گام ۱۳۳۴) برقرار است.
