<!-- Gholam: lane6 community/agent-discoverability audit step1424; surfaces read-only, coordinator syncs -->
# جامعه و کشف‌پذیری ایجنت — گام ۱۴۲۴

تاریخ: ۲۰۲۶-۱۲-۳۱. فقط خواندنی؛ هیچ سطح عمومی ویرایش نشد، پوش/ایشو/PR ساخته نشد، کامیت نشد. HEAD هنگام چک: `2276897` (step1412-1418). درخت هنگام شروع تمیز بود؛ حین چک فایل موازی `fuzz/competitor1423.py` ظاهر شد، دست نخورد.

## ریموت و احراز

- `git remote -v`: خروجی خالی، exit 0 — هیچ ریموتی نیست؛ پوش ناممکن است.
- `gh auth status`: ‏`You are not logged into any GitHub hosts.`، exit 1 — احراز نشده؛ لاگین تلاش نشد.
- شمار ایشو/PR این اجرا وریفای‌پذیر نیست و عددی برایش ساخته نشد.

## نام Muse و اعتبار عمومی

- در هر شش سطح (`README.md`، `README-public.md`، `index.html`، `llms.txt`، `benchmarks.json`، `pyproject.toml`) شمار اشاره به Muse صفر است (grep بی‌حساسیت به بزرگی حروف، هر فایل `:0`). Anthropic و Jameh هم در این شش سطح نیستند.
- اعتبار فقط Alireza Bozorgi است: `README.md:157`، `README-public.md:162`، `index.html:162`، `llms.txt:13`، `pyproject.toml:10`. در `benchmarks.json` نام نویسنده‌ای نیست. بیرون از شش سطح هم `CITATION.cff:6-7` و `LICENSE:3` همین نام‌اند.
- نکتهٔ تکراری برای هماهنگ‌کننده: کامنت داخلی «Gholam» در سورس عمومی هست — `index.html:133`، `pyproject.toml:10` و `pyproject.toml:23`. Muse نیست، ولی دیده می‌شود.

## عددهای هم‌خوان با عدد جاری

عدد جاری مبنا: بیلتین ۷٬۴۳۷، پیکره 144/144، ‏sum ‏2.01-2.02x NumPy، ‏fft16 ‏2.57-2.58x NumPy.

- بیلتین ۷٬۴۳۷ در همه: `README.md:23,51,66,103,128`؛ `README-public.md:64,72,116,150`؛ `index.html:7,74,111,118`؛ `llms.txt:30`؛ `benchmarks.json:451,453` (`"value": 7437`)؛ `pyproject.toml:8`.
- پیکرهٔ بیرونی 144/144 در سطوح حاملش: `README.md:17,69`؛ `README-public.md:19,75`؛ `index.html:121`؛ `llms.txt:36`؛ `benchmarks.json:471` (`"value": "144/144"`). ‏`pyproject.toml` این عدد را ندارد.
- ‏sum ‏2.01-2.02x و fft16 ‏2.57-2.58x دقیق در `README.md:132`، `README-public.md:154` و `llms.txt:97-98` یکی است. `index.html:134-135` همان‌ها را گرد می‌گوید (`~2.0×` و `~2.6×`، گام ۱۴۱۴) — کهنه نیست، فقط دقیق نیست. `pyproject.toml` این دو عدد را ندارد.
- هسته ۱٬۸۶۸ هم‌خوان است: `README.md:67`، `README-public.md:73`، `index.html:7,75,119`، `llms.txt:34`، `benchmarks.json:457-459`.

## کهنگی‌ها (دقیق، برای سینک هماهنگ‌کننده)

1. **benchmarks.json سنجهٔ گام ۱۴۱۴ را اصلاً ندارد**: grep ‏`2.01-2.02` و `2.57-2.58` در `benchmarks.json` صفر نتیجه دارد، در حالی که هر سه سطح README/README-public/llms آن را دارند (خط‌های بالا). آخرین بلوک تاریخی فایل `steps_1364_1369_2026_12_31` است و تازه‌ترین fft16 ثبت‌شده‌اش `benchmarks.json:1158` ‏`FFT n=16 6.15-6.16x NumPy` (گام ۱۳۶۸) است. این بزرگ‌ترین شکاف سینک است: llms.txt:34 می‌گوید روش در benchmarks.json است، ولی عدد جاری آن‌جا نیست.
2. **منشأ عددها در llms.txt کهنه است، خود عددها درست‌اند**: `llms.txt:30-32` می‌گوید بیلتین «re-counted coordinator step 1385 after `types` landed step 1364»؛ منشأ درست طبق `benchmarks.json:451` بازشماری گام ۱۴۱۸ پس از regstats گام ۱۴۱۳ است. `llms.txt:34-36` هم سبز بودن هسته را «still green through step 1393» می‌گوید و برای 144/144 فقط «coordinator re-run» بی‌شمارهٔ گام دارد.
3. **تاریخچهٔ llms.txt در گام ۱۳۶۲ ایستاده**: آخرین ورودی `llms.txt:1020-1025` (step 1356/1362، با بیلتین ۷٬۴۳۱ در خط ۱۰۲۴) است؛ گام‌های ۱۳۶۳ تا ۱۴۲۳ در تاریخچه نیستند. همین برای benchmarks.json (مورد ۱). عددهای تیتر درست‌اند، دفتر عقب است.
4. **benchmarks.json در اسکریپت واقعی هنوز 20/48 است**: `benchmarks.json:475,477` ‏`"value": "20/48"` با «corpus has not been re-measured since» و `benchmarks.json:663` همان روایت؛ ولی `README.md:132` و `llms.txt:47-51` ‏27/48 گام ۱۳۶۸ را با قید درخت موازی گزارش می‌کنند. `llms.txt:721` هم هنوز «20/48 passed exit-0 in the 2026-12-29 re-measure» را رقم جاری می‌آورد و با `llms.txt:47-51` خودش نمی‌خواند. (از گام ۱۴۱۷ باز مانده.)
5. **ادعای مثال کمک در README-public قوی‌تر از بقیه است**: `README-public.md:64` ‏«Help with a runnable example per function ✅ 7,437» و `:72` ‏«every one ships help text with a runnable example» و `:116`؛ ولی `README.md:66` و `index.html:74,111` و `llms.txt:1032` می‌گویند مثال برای «most» است. یکی از دو روایت باید اصلاح شود؛ روایت محتاطانه‌تر سه سطح دیگر است. (از گام ۱۴۱۷ باز مانده.)
6. **عدد یکسان نیست، گرد کردن است**: حلقهٔ داغ `README.md:52,72` ‏417x در برابر `README-public.md:53,78,86` و `index.html:77,94` ‏≈400×؛ و «Cold start» با دو سنجهٔ متفاوت: `README.md:71` ‏«about 376 ms CPU» برای `taraz -e "disp(1+1)"` در برابر `README-public.md:77` ‏«31–55 ms» برای `taraz --version`. خوانندهٔ سطحی ناسازگار می‌بیندشان. (از گام ۱۴۱۷ باز مانده.)

## حکم

پوش و فعالیت بیرونی همچنان ناممکن (بی‌ریموتی + gh احرازنشده) و هیچ فعالیت ساختگی ساخته نشد. تیتر هر شش سطح با عدد جاری (۷٬۴۳۷ / 144/144 / 2.01-2.02x / 2.57-2.58x) هم‌خوان است و Muse در هیچ سطح عمومی نیست و اعتبار فقط Alireza Bozorgi است. سینک هماهنگ‌کننده اول مورد ۱ (ورودی گام ۱۴۱۴ در benchmarks.json) و بعد ۲ تا ۴ را ببندد.
