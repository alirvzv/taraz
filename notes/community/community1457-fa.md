<!-- Gholam: lane6 community/agent-discoverability audit step1457; surfaces read-only, coordinator syncs -->
# جامعه و کشف‌پذیری ایجنت — گام ۱۴۵۷

تاریخ: ۲۰۲۶-۱۲-۳۱. فقط خواندنی از روی دیسک؛ هیچ سطح عمومی و کد ویرایش نشد، پوش/ایشو/PR ساخته نشد، کامیت نشد. HEAD هنگام چک: `cb367a9` (step1446-1451)، درخت پاک. عدد جاری مبنا: بیلتین ۷٬۴۳۹، پیکره 144/144، هسته ۱٬۸۶۸، ‏sum ‏1.17-1.20x NumPy (گام ۱۴۴۸)، ‏fft16 ‏1.68-1.71x NumPy (گام ۱۴۵۰). مبنای مقایسه: موردهای باز `notes/community/community1451-fa.md`.

## حکم کوتاه

- **sum بسته شد:** رقم 1.17-1.20x گام ۱۴۴۸ در هر چهار سطح هست: `README.md:132`، `README-public.md:154`، `llms.txt:98`، `index.html:134` ‏(~1.2×) و `benchmarks.json:1164` هم ثبتش کرده. رقم‌های 1.25-1.41x و 1.45-1.48x فقط تاریخچه با شمارهٔ گام‌اند.
- **fft حالا یک گام عقب است:** بازسنجی مستقل رقیب که گام ۱۴۵۱ بدهکار بود در گام ۱۴۵۰ انجام شد و 1.68-1.71x خواند (`benchmarks.json:1164`)، ولی هر چهار سطح هنوز رقم جاری را 1.64-1.68x گام ۱۴۴۲ می‌گویند. سینک دقیقش پایین است. قید شاهد: عدد مطلق تراز بهتر شده (3.56-3.66 ← 3.40-3.47 us) و نسبت بدتر خوانده شده، یعنی اختلاف از بازوی NumPy جلسه است، نه پسرفت تراز؛ جایگزین‌ها باید هر دو را با شمارهٔ گام نگه دارند.
- **تیترها سینک‌اند:** بیلتین ۷٬۴۳۹ در `README.md:23,51,66,103,128`، `README-public.md:64,72,116,150`، `llms.txt:30`، `benchmarks.json:451,453`، `index.html:7,74,111,118`، `pyproject.toml:8`؛ پیکره 144/144 در `README.md:17,69`، `README-public.md:19,75`، `llms.txt:36`، `benchmarks.json:471`، `index.html:121`؛ هسته ۱٬۸۶۸ در `README.md:15,67,134,145`، `README-public.md:17,73,155`، `llms.txt:34`، `benchmarks.json:457-459`، `index.html:7,75,119,139`. در `DOCS-fa.md` عدد تیتر نیست. رقم ۷٬۴۳۸ فقط تاریخچهٔ گام‌دار در `benchmarks.json:1162-1165` است.
- بقیهٔ موردهای باز گام ۱۴۵۱ (دوگانگی 20/48، منشأ llms.txt، تاریخچهٔ عقب‌مانده، ادعای مثال کمک، گرد کردن) هنوز بازند؛ پایین دانه‌دانه با حکم و جایگزین دقیق آمده‌اند.

## ریموت و احراز و پوش

- `git remote -v`: خروجی خالی — هیچ ریموتی نیست؛ پوش از این ماشین ناممکن است.
- `gh auth status`: ‏`You are not logged into any GitHub hosts.` — احراز نشده؛ لاگین تلاش نشد.
- شمار زندهٔ ایشو/PR وریفای‌پذیر نیست و عددی برایش ساخته نشد؛ فعالیت ساختگی هم ساخته نشد. آخرین شمار وریفای‌شدهٔ ثبت‌شده گام ۱۳۳۴ است: ۳۳ ایشوی باز، ۰ PR (`notes/community/community1334-fa.md`)؛ کف ۱۲ ایشوی واقعی محدوده‌دار روی کاغذ برقرار است.

## نام Muse و اعتبار عمومی

- در هر هفت سطح (`README.md`، `README-public.md`، `llms.txt`، `benchmarks.json`، `index.html`، `pyproject.toml`، `DOCS-fa.md`) اشارهٔ واژه‌ای به Muse و Anthropic و Jameh صفر است (grep با مرز واژه).
- اعتبار فقط Alireza Bozorgi است: `README.md:157`، `README-public.md:162`، `llms.txt:13`، `index.html:162`، `pyproject.toml:10`. در `benchmarks.json` و `DOCS-fa.md` نام نویسنده‌ای نیست.
- کامنت داخلی «Gholam» در سورس عمومی: `index.html:133`، `pyproject.toml:10,23`. Muse نیست؛ طبق قانون کامنت وفا عمدی است، فقط ثبت شد.

## fft: کهنه است — سینک دقیق هماهنگ‌کننده (۴ سطح + ۱ کامنت)

1. `README.md:132` — تکهٔ «small FFT about 1.64-1.68x slower than NumPy at n=16 (step 1442 C dispatch kernel, 3.56-3.66 us;» شود:
   «small FFT about 1.68-1.71x slower than NumPy at n=16 (step 1450 competitor verification, 3.40-3.47 us; step 1442 C dispatch kernel read 1.64-1.68x, 3.56-3.66 us;» — بقیهٔ زنجیرهٔ تاریخچهٔ همان خط سر جایش بماند.
2. `README-public.md:154` — «small FFT about 1.64-1.68x slower than NumPy at n=16 (step 1442)» شود:
   «small FFT about 1.68-1.71x slower than NumPy at n=16 (step 1450)».
3. `llms.txt:97` — «step 1442 C dispatch kernel: about 1.64-1.68x NumPy at n=16 (3.56-3.66 us).» شود:
   «step 1442 C dispatch kernel: about 1.64-1.68x NumPy at n=16 (3.56-3.66 us); step 1450 competitor verification: about 1.68-1.71x NumPy at n=16 (3.40-3.47 us).»
4. `index.html:135` — «small-FFT dispatch ~1.65× NumPy at n=16 (step 1442)» شود «small-FFT dispatch ~1.7× NumPy at n=16 (step 1450)»، و کامنت `index.html:133` شود «Gholam: gap numbers synced (sum step1448, FFT step1450)».
5. `benchmarks.json` — فیلد جاری fft ندارد و `steps_1446_1451` خط ۱۱۶۴ رقم 1.68-1.71x گام ۱۴۵۰ را ثبت کرده است. تغییری لازم نیست.

## حکم موردهای باز گام ۱۴۵۱

1. **sum کهنه (مورد اصلی ۱۴۵۱): بسته.** هر چهار سطح به 1.17-1.20x گام ۱۴۴۸ رفتند (خط‌ها بالا)؛ حتی از جایگزین پیشنهادی ۱۴۵۱ (1.45-1.48x گام ۱۴۴۴) هم جلوترند چون کرنل گام ۱۴۴۸ بعدش نشست.
2. **قید شاهد fft (بازسنجی مستقل بعد از ۱۴۴۲ بدهکار بود): بسته، ولی سینک تازه ساخت.** گام ۱۴۵۰ همان بازسنجی است؛ حالا سطح‌ها باید به رقمش بروند (بخش بالا).
3. **دوگانگی 20/48 و 27/48: هنوز باز، بی‌تغییر.** `benchmarks.json:475` (متن method) و `:477` ‏(`"value": "20/48"`) و `benchmarks.json:663` و `llms.txt:721` هنوز 20/48 را بی‌قید می‌آورند و می‌گویند «corpus not re-measured since»؛ ولی `README.md:132` و `llms.txt:47-51` ‏27/48 گام ۱۳۶۸ را با قید درخت موازی/ناپاک گزارش می‌کنند. سینک: به هر سه جای `benchmarks.json:475`، `benchmarks.json:663` و `llms.txt:721` افزوده شود: «Step 1368 re-ran the same 48 scripts and read 27/48 on a dirty parallel tree, not a clean HEAD; a clean-HEAD re-measure is still owed (issue #45).» مقدار `"20/48"` عوض نشود؛ شاهد تمیز برای 27/48 وجود ندارد و رقم تازه‌ای ساخته نشود.
4. **منشأ عددها در llms.txt: نیمه‌بسته.** بیلتین درست شد: `llms.txt:30-31` حالا «re-counted coordinator step 1451» است. ولی `llms.txt:34-35` هسته را «still green through step 1445» می‌گوید — شود «still green through step 1451 (HEAD cb367a9)». ‏`llms.txt:36-37` برای 144/144 شمارهٔ گام ندارد («coordinator re-run» بی‌گام) — شود «coordinator re-run step 1451». برای هم‌خوانی، `benchmarks.json:457` هم منشأ هسته/پیکره را «coordinator re-run step 1432» می‌گوید — شود «coordinator re-run step 1451» (مقدارها درست‌اند، فقط منشأ کهنه است).
5. **تاریخچهٔ عقب‌مانده: هنوز باز و یک گام عقب‌تر.** آخرین ورودی تاریخچهٔ llms.txt هنوز `llms.txt:1020-1025` (step 1356/1362) است؛ گام‌های ۱۳۶۳ تا ۱۴۵۱ در تاریخچه نیستند. در benchmarks.json هم `steps_1419_1425` ‏(۱۱۶۱)، `steps_1426_1432` ‏(۱۱۶۲)، `steps_1433_1439` ‏(۱۱۶۳)، `steps_1446_1451` ‏(۱۱۶۴) و `steps_1440_1445` ‏(۱۱۶۵) داخل بلوک `steps_1364_1369_2026_12_31` لانه کرده‌اند، برای گام‌های ۱۳۷۰ تا ۱۴۱۸ بلوکی نیست و ترتیب دو بلوک آخر هم برعکس است (۱۴۴۶-۱۴۵۱ پیش از ۱۴۴۰-۱۴۴۵). تیترها درست‌اند، دفتر عقب است؛ متن جایگزین آماده‌ای این‌جا نیست، هماهنگ‌کننده خلاصهٔ گام‌ها را از روی کامیت‌ها بنویسد و بلوک‌ها را از لانه بیرون بیاورد.
6. **ادعای مثال کمک در README-public: هنوز باز، بی‌تغییر.** `README-public.md:64` ‏«Help with a runnable example per function ✅ 7,439 builtins»، ‏`:72` ‏«every one ships help text with a runnable example» و `:116` ‏«help with a runnable example, for all 7,439 builtins»؛ ولی `README.md:66` و `index.html:74,111` و `llms.txt:1032` می‌گویند مثال برای «most» است. شاهدی برای مثالِ هر ۷٬۴۳۹ تا در دست نیست؛ روایت محتاطانه بنشیند: خط ۶۴ شود «Help text per function, example for most | ✅ 7,439 builtins»، خط ۷۲ شود «help text for every one, a runnable example for most»، خط ۱۱۶ شود «help text for all 7,439 builtins, example for most». این سطح README پی‌پای هم هست (`pyproject.toml:9`)، پس ادعای قوی‌ترش مستقیم به پی‌پای می‌رود.
7. **گرد کردن و سنجهٔ متفاوت: هنوز باز، کم‌اولویت، عددی عوض نشود.** حلقهٔ داغ `README.md:52,72` ‏417x در برابر `README-public.md:53,78,86` و `index.html:77,94` ‏≈400×؛ استارت سرد `README.md:71` ‏«about 376 ms CPU» برای `taraz -e "disp(1+1)"` در برابر `README-public.md:77` ‏«31–55 ms» برای `taraz --version`. هر دو برچسب سنجه دارند و شاهد تازه‌ای برای یکدست‌کردنشان نیست؛ اگر سینک شد فقط برچسب `README-public.md:77` شود «Cold start (--version only)».
8. **ایشوهای روی دیسک بسته/کهنه: هنوز باز، وریفای زنده ناممکن.** بی‌ریموتی + gh احرازنشده یعنی هیچ‌کدام از این ماشین بسته یا چک نمی‌شوند و فهرست گام ۱۴۵۱ سر جایش می‌ماند: #35، #46، #49، #41 بسته/کهنه روی دیسک، #45 (بازسنجی HEAD تمیز 27/48) باز بماند، #8 نیمه‌بسته، #12 احتمالاً بسته‌شدنی. فقط #5 به‌روز می‌شود: رقم کنونی fft16 ‏1.68-1.71x NumPy گام ۱۴۵۰ است (نه 1.64-1.68x) و Octave برای این سنجه سنجیده نشده.

## کشف‌پذیری ایجنت (llms.txt)

- کامل است و چیزی اختراع نشده: نصب `pip install taraz-ie` ‏(`llms.txt:18`)، فرمان `taraz` و دو مثال با خروجی دقیق (`llms.txt:19-20`)، نقطه‌های ورود `taraz build` ‏(`llms.txt:8`) و `help <name>` ‏(`llms.txt:1031-1032`)، عدد پیکره 144/144 ‏(`llms.txt:36`)، بیلتین ۷٬۴۳۹ ‏(`llms.txt:30`)، هسته ۱٬۸۶۸ ‏(`llms.txt:34`)، لایسنس MIT و اعتبار Alireza Bozorgi ‏(`llms.txt:3,13`)، قید PyPI ‏2.0.0a2 در برابر repo آمادهٔ 2.0.0-alpha.3 و نبود باینری مستقل (`llms.txt:22-25`، `pyproject.toml:7` هم همان)، Python 3.10+ و NumPy/SciPy ‏(`llms.txt:22`)، بخش «How an agent should verify» ‏(`llms.txt:1027-1036`) و لینک‌های README/benchmarks/DOCS-fa/OR-EXAMPLES/MIGRATION/COMPAT/FUNCTIONS-en/Issues/PyPI/Site ‏(`llms.txt:1037-1056`)؛ کهنگی FUNCTIONS-en ‏(۲٬۶۹۱ تابع) صریح افشا شده است.
- `DOCS-fa.md` عدد تیتر و نام نویسنده ندارد و با بقیه ناسازگار نیست؛ چیزی برای سینک ندارد.

## حکم

پوش و فعالیت بیرونی همچنان ناممکن (بی‌ریموتی + gh احرازنشده) و هیچ فعالیت ساختگی ساخته نشد. تیتر هر سطح با عدد جاری (۷٬۴۳۹ / 144/144 / ۱٬۸۶۸) هم‌خوان است، sum به 1.17-1.20x گام ۱۴۴۸ سینک شده، Muse/Anthropic/Jameh در هیچ سطح عمومی نیست و اعتبار فقط Alireza Bozorgi است. **تنها کهنگی عددی جاری fft است: هر چهار سطح (`README.md:132`، `README-public.md:154`، `llms.txt:97`، `index.html:135` + کامنت `:133`) هنوز 1.64-1.68x گام ۱۴۴۲ را رقم جاری می‌گویند و باید به 1.68-1.71x گام ۱۴۵۰ با عدد مطلق 3.40-3.47 us بروند**؛ نسبت به جلسه حساس است و عدد مطلق تراز بهتر شده، پسرفت خوانده نشود. بعد از آن به ترتیب: دوگانگی 20/48 (`benchmarks.json:475,663` و `llms.txt:721`، بی‌تغییر مقدار)، منشأ llms.txt و benchmarks.json (`llms.txt:34-37`، `benchmarks.json:457`)، ادعای مثال کمک README-public (خط‌های ۶۴، ۷۲، ۱۱۶)، تاریخچهٔ عقب‌ماندهٔ llms.txt و لانه‌کردن بلوک‌های benchmarks.json. کف ۱۲ ایشو با ۳۳ ایشوی بازِ آخرین وریفای (گام ۱۳۳۴) برقرار است.
