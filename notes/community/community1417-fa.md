<!-- Gholam: lane6 community/agent-discoverability audit step1417; surfaces read-only, coordinator syncs -->
# جامعه و کشف‌پذیری ایجنت — گام ۱۴۱۷

تاریخ: ۲۰۲۶-۱۲-۳۱. فقط خواندنی؛ هیچ سطح عمومی ویرایش نشد، پوش/ایشو/PR ساخته نشد، کامیت نشد. HEAD هنگام شروع: `4a128e6` (step1409-1411)، درخت تمیز (`## master`).

## ریموت و احراز

- `git remote -v`: خروجی خالی، exit 0 — هیچ ریموتی نیست؛ پوش ناممکن است.
- `gh auth status`: ‏`You are not logged into any GitHub hosts.`، exit 1 — احراز نشده.

## نام Muse و اعتبار عمومی

- در هر شش سطح (`README.md`، `README-public.md`، `index.html`، `llms.txt`، `benchmarks.json`، `pyproject.toml`) هیچ اشاره‌ای به Muse یا Anthropic یا Jameh نیست (grep بی‌حساسیت به بزرگی حروف).
- اعتبار فقط Alireza Bozorgi است: `README.md:157`، `README-public.md:162`، `index.html:162`، `llms.txt:13`، `pyproject.toml:10`. در `benchmarks.json` اصلاً نام نویسنده‌ای نیست.
- نکته برای هماهنگ‌کننده: کامنت داخلی «Gholam» در سطح عمومی هست — `index.html:133`، `pyproject.toml:10` و `pyproject.toml:23`. Muse نیست، ولی در سورس عمومی دیده می‌شود.

## عددهای هم‌خوان

- بیلتین ۷٬۴۳۶ در همه: `README.md:23,51,66,103,128`؛ `README-public.md:64,72,116,150`؛ `index.html:7,74,111,118`؛ `llms.txt:30`؛ `benchmarks.json:453` (`"value": 7436`)؛ `pyproject.toml:8`.
- پیکرهٔ بیرونی 144/144 در همهٔ سطوح حاملش: `README.md:17,69`؛ `README-public.md:19,75`؛ `index.html:121`؛ `llms.txt:36`؛ `benchmarks.json:471`. (`pyproject.toml` این عدد را ندارد.)
- هسته ۱٬۸۶۸ و NIST ‏58/58 هم‌خوان‌اند: `README.md:67-68`، `README-public.md:73-74`، `index.html:75-76,119-120`، `llms.txt:34-36`، `benchmarks.json:459,465`.
- FFT کوچک n=16 ‏2.69-2.77x NumPy (گام ۱۴۱۱) در `README.md:132`، `README-public.md:154` و `llms.txt:97` یکی است.
- نسخه: PyPI ‏2.0.0a2 (`README.md:30,131`، `README-public.md:33`، `llms.txt:25`) و `pyproject.toml:7` ‏`2.0.0-alpha.3` آمادهٔ منتشرنشده — `llms.txt:25-26` همین را صریح می‌گوید؛ ناسازگاری نیست.

## کهنگی‌ها (دقیق، برای سینک هماهنگ‌کننده)

1. **index.html نقشهٔ راه کهنه است**: `index.html:134-135` ‏sum ‏`~2.6×` (گام ۱۳۹۸) و FFT ‏`~2.5×` (گام ۱۴۰۴)؛ عدد جاری هر دو سطح README ‏sum ‏2.66-2.71x و FFT ‏2.69-2.77x (گام ۱۴۱۱) است (`README.md:132`، `README-public.md:154`). کامنت `index.html:133` هم می‌گوید «step1407 … (sum/FFT steps 1396/1398)» که با متن خودش (۱۴۰۴) هم نمی‌خواند.
2. **llms.txt در sum کهنه است**: `llms.txt:98-99` ‏`2.52-2.62x … (step 1398)` در برابر 2.66-2.71x گام ۱۴۱۱ در READMEها. FFT آن به‌روز است (`llms.txt:97`).
3. **benchmarks.json بازسنجی گام ۱۴۱۱ را اصلاً ندارد**: هیچ ورودی 1411/2.66/2.69 در فایل نیست. KPIها مقدار درست دارند ولی منشأشان کهنه است: بیلتین «re-counted coordinator step 1385 … surfaces trued step 1392» (`benchmarks.json:451`) و هسته/پیکره «coordinator re-run step 1370» (`benchmarks.json:457`)، در حالی که `llms.txt:34-37` سبز بودن تا گام ۱۳۹۳ و بازاجرای هماهنگ‌کننده را می‌گوید.
4. **benchmarks.json در اسکریپت واقعی کهنه است**: `benchmarks.json:477` ‏`"value": "20/48"` و توضیح `benchmarks.json:663` ‏«20/48 … corpus has not been re-measured since»؛ ولی `README.md:132` و `llms.txt:47-51` ‏27/48 گام ۱۳۶۸ را (با قید درخت موازی) گزارش می‌کنند. `llms.txt:722` هم هنوز «20/48 passed … 2026-12-29» را به‌عنوان رقم جاری می‌آورد و با `llms.txt:47-51` خودش ناسازگار است.
5. **ادعای مثال کمک در README-public قوی‌تر از بقیه است**: `README-public.md:64` ‏«Help with a runnable example per function ✅ 7,436» و `:72` ‏«every one ships help text with a runnable example» و `:116`؛ ولی `README.md:66` و `index.html:74,111` می‌گویند مثال برای «most» است. یکی از دو روایت باید اصلاح شود (روایت محتاطانه‌تر README/index است).
6. **سرعت حلقهٔ داغ گرد شده**: `README.md:52,72` ‏417x در برابر `README-public.md:53,78,86` و `index.html:77,94` ‏≈400× — گرد کردن سازگار است، ولی عدد یکسان نیست.
7. **استارت سرد دو سنجهٔ متفاوت با یک نام**: `README.md:71` ‏«about 376 ms CPU» برای `taraz -e "disp(1+1)"` در برابر `README-public.md:77` ‏«31–55 ms» برای `taraz --version` — هر دو برچسب «Cold start» دارند؛ خوانندهٔ سطحی ناسازگار می‌بیندشان.

## حکم

پوش و فعالیت بیرونی همچنان ناممکن (بی‌ریموتی + gh احرازنشده) و هیچ فعالیت ساختگی ساخته نشد. سطح‌ها در بیلتین/پیکره/هسته هم‌خوان‌اند؛ سینک هماهنگ‌کننده باید موارد ۱ تا ۵ بالا را ببندد، اول `index.html:134-135` و `llms.txt:98`.
