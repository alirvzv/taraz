# گام ۱۲۸۲ — جامعه و کشف‌پذیری (لاین ۶)

تاریخ سنجش: ۲۰۲۶-۱۲-۳۰، ساعت ۲۳:۴۸ تهران، بر ریپوی
`alirvzv/taraz`. هیچ فایل محلی جز همین گزارش دست نخورد؛
هیچ کامیت، پوش، مرج یا ایشوی تازه‌ای انجام نشد و هیچ
فعالیت ساختگی‌ای در کار نبود.

## ۱. ابزار و احراز هویت

نخست `gh auth status` اجرا شد و پاسخ دقیق آن چنین بود:
«You are not logged into any GitHub hosts. To log in, run:
gh auth login» با کد خروج ۱. فرمان‌های `gh issue list` و
`gh pr list` نیز با پیام «To get started with GitHub CLI,
please run: gh auth login» و کد خروج ۴ متوقف شدند؛ پس
`gh` در این محیط احراز هویت ندارد و ساخت ایشو با آن ممکن
نیست. برای خواندن وضعیت واقعی، از کانکتور رسمی گیت‌هاب
(`list_issues` و `list_pull_requests`، فقط‌خواندنی) استفاده
شد و عددهای زیر از همان خوانش زنده است، نه از حافظه.

## ۲. حکم شمارش

| سنجه | اکنون | گام ۱۲۶۸ |
|---|---|---|
| ایشوی باز | **۳۳** | ۳۳ |
| PR باز | **۰** | ۰ |
| `help wanted` | ۲۵ | ۲۵ |
| `good first issue` | ۲۰ | ۲۰ |
| `bug` | ۱۳ | — |
| `human-first` | ۱۷ | — |
| `agent-ok` | ۶ | — |

**کف دوازده ایشوی محدوده‌دار برقرار است و نیازی به ساخت
ایشوی تازه نیست:** ۳۳ ایشوی باز هست، که ۲۵ تای آن‌ها
برچسب `help wanted` و ۲۰ تای آن‌ها برچسب
`good first issue` دارد و عنوان هر یک سطح و محدودهٔ
مشخصی را نام می‌برد. هر ۳۳ ایشو نویسنده‌اش `alirvzv` است
و تازه‌ترین `updated_at` همان #۴۹ در
`2026-12-30T17:56:44Z` است؛ پس از گام ۱۲۶۸ هیچ فعالیت
بیرونی تازه‌ای (ایشو، کامنت یا PR از بیرون) دیده نمی‌شود
و پاسخی بدهکار نیست.

## ۳. PRهای باز

**هیچ PR بازی نیست (۰).** از این رو داوری تک‌تک PR، بررسی
تعارض و شاهد تست موضوعی ندارد و چیزی برای مرج در صف
نیست؛ دستور ثابت مرج PR مفید بی‌پرسش در این دور مصداقی
نداشت. ریموت محلی نیز پیکربندی نشده است، چنان‌که در
مأموریت آمده بود.

## ۴. نگاشت شکاف‌های شناخته‌شده به ایشوهای موجود

- **FFT کوچک n=16 برابر ۵٫۲۵× NumPy** (گام ۱۲۸۰): ایشوی
  باز #۵ «FFT fast path» همین سطح را می‌گیرد، هرچند
  عنوانش شکاف اکتاو را نام می‌برد؛ عدد تازهٔ n=16 در
  عنوان یا بدنهٔ آن نیست و افزودنش کار هماهنگ‌کننده است،
  نه ایشوی دوم.
- **خواندن struct در برابر Julia** (گام ۱۲۸۰: ساخت و
  خواندن کامل ۶٫۱۸×): ایشوی باز #۴۱ سطح struct را
  می‌گیرد، اما عنوانش کهنه است («struct build is 84x») و
  شکاف کنونی خواندن را نشان نمی‌دهد؛ به‌روزرسانی عنوان
  یا کامنت وضعیت بر #۴۱ پیشنهاد می‌شود، نه ایشوی تازه.
- **قالب دودویی `.mat`**: ایشوی باز #۱۶ «load: read real
  MATLAB .mat files (v7 / v7.3)» همین شکاف است.
- **رده‌های نقص fuzz1277** (۷٬۰۵۳ مورد، ۵۰۰ ناهمخوانی در
  پنج ردهٔ D01 تا D05، بذر 12771277، یادداشت
  `notes/fuzz/fuzz1277-fa.md`): در عنوان هیچ ایشوی بازی
  نیست و نامزد واقعی بعدی است؛ متن آماده‌اش در بخش ۵
  آمده است، اما ساخته نشد، چون شرط مأموریت (کمتر از
  دوازده ایشو) برقرار نیست و `gh` نیز احراز هویت ندارد.
- **جریان `rng`**: در عنوان هیچ ایشوی بازی نیست؛ چون در
  این لاین سنجش تازه‌ای از آن خوانده نشد، متنی برایش
  ساخته نمی‌شود تا عدد یا ادعای بی‌شاهد وارد ایشو نشود.

## ۵. متن آمادهٔ نامزد بعدی (ساخته‌نشده)

عنوان پیشنهادی: «Logical/bitwise family: 500 fuzz
mismatches / 7,053 cases in 5 classes (any ignores NaN,
char input rejected, logical(complex) accepted, typename
and 'like' array construction, extra arguments silently
accepted)» با برچسب‌های `bug` و `help wanted` و
`good first issue`. بدنه باید هر پنج رده را با شمار و
بازتولید کمینهٔ یادداشت fuzz1277 بیاورد و معیار پذیرشش
چنین باشد: همان اسکریپت با بذر 12771277 روی `main`
عمومی هر پنج رده را صفر کند، ۶٬۴۹۲ مورد سبز پسرفت نکند،
پین نگهبان `tests/fuzz/test_fuzz1277.py` برداشته شود و
سوئیت هسته سبز بماند. ساخت آن تنها وقتی رواست که یا کف
دوازده ایشو تهدید شود یا هماهنگ‌کننده صریح بخواهد و
احراز هویت `gh` یا مسیر کانکتور برای ساخت تأیید شود.

## ۶. فهرست ایشوهای باز، با سن و عنوان

سن از لحظهٔ سنجش (۲۳:۴۸ تهران) حساب شده است.

| شماره | سن | برچسب‌ها | عنوان |
|---|---|---|---|
| #49 | 2 ساعت و 21 دقیقه | bug, help wanted, good first issue | Image-processing family: 664 fuzz mismatches / 3,996 cases in 15 classes (graydist cost model, imresize kernel weights, bwmorph skel/bothat/branchpoints/fill, strel periodicline/isflat/translate, 16 absent names, imhistmatch uint8, bwboundaries hole, edge empty threshold, rgb2ind n/tol, centerCropWindow2d fields, regionprops Feret/Circularity, iradon outputSize, entropyfilt class, ind2rgb integer off-by-one, symmetric padding) — remaining-classes tracker, fixes in flight locally |
| #48 | 4 ساعت و 11 دقیقه | bug, help wanted, good first issue | Linear-algebra family: 126 fuzz mismatches / 1,898 cases in 7 classes (vecnorm/sylvester/onenormest absent, extra outputs rejected, sparse qr/lu/chol forms rejected, condest(A,t), funm Jordan derivative, ldl indefinite, lscov weights inverted) |
| #47 | 5 ساعت و 5 دقیقه | bug, help wanted, good first issue | Interpolation family: 120 fuzz mismatches / 1,746 cases in 4 classes (v5cubic extrapolates, Inf query NaN under extrap, NaN in v poisons pchip/makima, natural neighbor at hull boundary) |
| #46 | 6 ساعت و 26 دقیقه | bug, help wanted, good first issue | Polynomial family: 130 fuzz mismatches / 1,270 cases in 4 classes (polyval at Inf, polyeig single-output, mpoles missing, compan degree-0) |
| #45 | 7 ساعت و 25 دقیقه | help wanted | Re-measure the real-script pass rate: 20/48 is stale since step 1034 and predates the synthetic demo data |
| #44 | 7 ساعت و 26 دقیقه | help wanted, good first issue | Distribution-object surface: 2,138 fuzz mismatches / 1,710 cases (makedist/fitdist coverage, Triangular order, Loglogistic/Stable) |
| #43 | 7 ساعت و 26 دقیقه | help wanted, good first issue | Wavelet surface: 1,611 fuzz mismatches / 2,890 cases in 21 classes (periodic idwt reconstruction first) |
| #42 | 7 ساعت و 26 دقیقه | help wanted | Supervised-ML and clustering remainder: 539 + 394 fuzz mismatches after predict/gmdistribution dispatch |
| #41 | 7 ساعت و 26 دقیقه | help wanted | Columnar StructArray storage in mr.py (struct build is 84x the Julia native equivalent) |
| #40 | 1 روز و 3 ساعت | bug, help wanted, good first issue, human-first | fprintf without a trailing newline still ends the line; consecutive fprintf calls should continue it |
| #39 | 1 روز و 3 ساعت | bug, help wanted, good first issue, human-first | Indexing with Inf leaks a raw Python OverflowError instead of EvalError |
| #38 | 1 روز و 3 ساعت | bug, help wanted, good first issue, human-first | Multi-output find on a row vector returns columns, should preserve row orientation |
| #36 | 1 روز و 3 ساعت | bug, help wanted, human-first | Trailing singleton subscript errors: A(2,1,1) on a 2-D matrix should return A(2,1) |
| #35 | 1 روز و 3 ساعت | bug, help wanted, good first issue, human-first | bin2dec/hex2dec/base2dec error on a multi-row char matrix |
| #34 | 1 روز و 3 ساعت | bug, help wanted, good first issue, human-first | bit* functions accept single input; documented data types exclude single |
| #33 | 1 روز و 3 ساعت | bug, help wanted, good first issue, human-first | bitset rejects value V other than 0/1; documented: nonzero means set |
| #32 | 1 روز و 3 ساعت | bug, help wanted, good first issue, human-first | dec2bin edges: negative, fractional and minDigits=0 inputs error instead of documented results |
| #31 | 1 روز و 3 ساعت | bug, help wanted, human-first | dec2bin/dec2hex/dec2base on an array return a cell column, not a char matrix |
| #25 | 1 روز و 8 ساعت | documentation | Contribution lanes: human-first (reserved for people) and agent-ok (disclosure required) |
| #24 | 1 روز و 8 ساعت | enhancement, help wanted, human-first | findchangepts: change-point detection for a signal (absent) |
| #23 | 1 روز و 8 ساعت | enhancement, good first issue, human-first | CI: run the core test suite on every push and pull request |
| #22 | 1 روز و 8 ساعت | enhancement, good first issue, human-first | Undefined function error: add a did-you-mean suggestion (help already has one) |
| #16 | 1 روز و 9 ساعت | enhancement, help wanted, agent-ok | load: read real MATLAB .mat files (v7 / v7.3) |
| #15 | 1 روز و 9 ساعت | enhancement, help wanted, agent-ok | Startup time: real script launch 0.82-1.17 s, drive it down |
| #14 | 1 روز و 9 ساعت | enhancement, help wanted, agent-ok | Signal Processing: designfilt / lowpass / highpass / bandpass / pspectrum (absent) |
| #13 | 1 روز و 9 ساعت | enhancement, help wanted, agent-ok | imread: TIFF reader for user files (gray 8-bit, uncompressed + PackBits) |
| #12 | 1 روز و 9 ساعت | enhancement, good first issue, human-first | figure property pairs: figure('Name',...) and friends |
| #11 | 1 روز و 9 ساعت | enhancement, good first issue, human-first | semilogx / semilogy / loglog: log-scale plots (absent) |
| #9 | 1 روز و 9 ساعت | enhancement, good first issue, human-first | imshow / imfinfo: display and inspect images (absent) |
| #8 | 1 روز و 10 ساعت | enhancement, help wanted, agent-ok | Demo data: lawful substitutes for cameraman.tif / coins.png / pout.tif / rice.png + imread path search |
| #5 | 2 روز و 10 ساعت | enhancement, help wanted, agent-ok | FFT fast path: close the measured gap to Octave |
| #4 | 2 روز و 10 ساعت | documentation, good first issue, human-first | Docs: translate one DOCS-fa.md section to English |
| #3 | 2 روز و 10 ساعت | enhancement, good first issue, human-first | Add an IE course workflow with an independent witness |

## ۷. فایل این لاین

- `notes/community/community1282-fa.md` (همین گزارش)
