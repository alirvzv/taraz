# لین ۶ — ممیزی کشف‌پذیری ایجنت/مشارکت‌کننده، گام ۱۵۲۵

برنچ `dev/taraz-loop` وریفای شد؛ کامیت نزدم. فقط فایل‌های لین ۶ دست خورد:
`AGENTS.md`، `CONTRIBUTING.md`، قالب‌های `.github/` و همین یادداشت.
ریموت و احراز `gh` نیست؛ پوش و PR تلاش نشد.

## چی چک شد، با چه شاهدی

- قالب‌ها هستن و قابل استفاده‌ان: `.github/ISSUE_TEMPLATE/bug_report.md`
  (اسکریپت کمینه + «تراز چی کرد» + «انتظار چی بود» با نتیجهٔ
  MATLAB/Octave + محیط)، `feature_request.md`، `good_first_issue.md`،
  `config.yml` (لینک راهنمای مشارکت)، `.github/pull_request_template.md`
  (شاهد + افشای هوش مصنوعی + چک‌لیست تست هسته ۱٬۸۶۹تایی).
- `CONTRIBUTING.md`: فهرست خانواده‌های `ext/` با دیسک یکی است — ۱۰ خانواده:
  compat, data, financial, fuzz, globalopt, misc, phase, speed, statistics,
  wavelet (`ls ext/`). لینک کلون و ایشوها `alirvzv/taraz` است و با
  `pyproject.toml` یکی است؛ زنده بودنش بی‌ریموت قابل وریفای نیست.
  ارجاع «issue #25» برای سیاست لین‌ها هم بی‌ریموت قابل وریفای نیست.
- دستور تست مستند روی یک فایل واقعاً اجرا شد:
  `PYTHONPATH=tests/fuzz:tests/compat:tests/core:tests/phase:tests/speed:tests/aot python3 -m unittest tests.compat.test_guard1524`
  → ۵ تست، OK. هستهٔ کامل این گام مال هماهنگ‌کننده است، دوباره نراندم.
- `AGENTS.md` (ارتقایافته در گام ۱۵۲۴، لینک از `README.md:35` و
  `llms.txt:15`): قانون برنچ جدا، قانون شاهد و لین‌های human-first/agent-ok
  سر جایشان‌اند. مثال‌ها اجرا شدند: سنجهٔ سلامت
  `python3 -c "import mr; print(len(mr.BUILTINS))"` → 7528؛
  `taraz_cli.py -e "disp(eoq(10000, 50, 2))"` → 707.107؛
  `disp(mm1(8, 10))` → `0.8  4  3.2  0.5  0.4`؛ `--version` →
  `taraz 2.0.0-alpha.3`؛ `help eoq` جواب داد.
  `python3 check_release.py` → OK (نسخه 2.0.0-alpha.3، 7528 بیلتین).
- مسیرها و فرمان‌های corpus48 در `AGENTS.md` با دیسک می‌خوانند
  (`notes/corpus48/run48.py` + `manifest.json` هست) ولی خود رانر مسیر
  `mr.py` را از چک‌اوت نگه‌دارنده هاردکد کرده
  (`~/workspace/matlab-revival/mr.py`)؛ از کلونِ جای دیگر کار نمی‌کند.
- CI (`.github/workflows/test.yml`) فقط ۵ پوشهٔ تست را دیسکاور می‌کند:
  compat, core, fuzz, phase, aot. روی دیسک ۱۶ پوشهٔ تست هست؛ ۱۱ تای دیگر
  (از جمله statistics با ۴۸ فایل و speed با ۲۷ فایل) در CI نیستند.

## اصلاح‌های این گام (فقط فایل‌های لین ۶)

1. `AGENTS.md`: فرمان‌های وریفای `python` → `python3` (سه جا؛ با
   CONTRIBUTING و فرمان اجراشده یکی شد).
2. `AGENTS.md`: ۱۱ پوشهٔ تستی که CI نمی‌راند اسم برده شدند و صریح شد
   سبز بودن CI پوشششان نمی‌دهد.
3. `AGENTS.md`: محدودیت هاردکد بودن مسیر `mr.py` در رانر corpus48 ثبت شد
   تا ایجنت بیرونی نتیجهٔ نبودِ مفسر را «شکست پیکره» نخواند. خود رانر
   مال لین من نیست، دست نخورد.
4. `AGENTS.md`: فهرست سطح‌های همگام‌سازی عدد کامل شد — `README-fa.md`،
   `index.html` و `FUNCTIONS-en.md` (هنگام تغییر مجموعهٔ بیلتین) جا
   افتاده بودند؛ هر سه روی دیسک‌اند و در گام‌های ۱۵۲۳/۱۵۲۴ همگام شده‌اند.
5. `CONTRIBUTING.md`: اشارهٔ صریح به `AGENTS.md` برای ایجنت‌ها اضافه شد
   (قبلاً فقط README و llms به آن لینک می‌دادند) و فرمان اجرای گارد
   خانواده با همان `PYTHONPATH` سی‌آی آمد؛ قبلاً تازه‌وارد فقط فرمان
   هسته را می‌دید.
6. قالب `good_first_issue`: فیلد لین (human-first/agent-ok) اضافه شد —
   سیاست لین در CONTRIBUTING بود ولی قالب هیچ‌جا نمی‌پرسیدش؛ به‌علاوه
   فرمان چکِ «انجام‌شده یعنی» و یادآوری کلیم ۷روزه.
7. قالب `feature_request`: فیلد «فرم مستند دقیق» (امضای تابع) اضافه شد.
8. قالب `bug_report`: نسخهٔ MATLAB/Octave نتیجهٔ مورد انتظار خواسته شد.
9. قالب PR: چک گارد خانواده و چک «فورک/برنچ موضوعی، نه پوش مستقیم به
   master/main» اضافه شد.

## بزرگ‌ترین شکاف باقی‌مانده

حداقل ۱۲ ایشوی `good first issue` واقعی و محدوده‌دار روی گیت‌هاب:
**قابل وریفای نیست** — ریموت و احراز `gh` در این محیط نیست، پس نه شمار
ایشوها، نه لیبل‌ها، نه issue #25 و نه زنده بودن لینک‌های
`alirvzv/taraz` از اینجا ثابت نمی‌شود. فعالیت ساختگی هم نمی‌سازیم.
تا وقتی پوش و دسترسی گیت‌هاب برنگردد، مسیر «تازه‌وارد ایشو برمی‌دارد»
روی کاغذ کامل است ولی در عمل اثبات‌نشده.

## پیش‌نویس عنوان ایشوها (فقط همین‌جا، ساخته نشده‌اند)

هر کدام از شاهد روی دیسک یا لاگ گام‌های اخیر آمده؛ محدوده و لین را
نگه‌دارنده پیش از انتشار نهایی می‌کند:

1. `corpus48 runner: resolve mr.py relative to the repo, not a hardcoded maintainer path`
2. `CI: discover tests/statistics guard suite (48 files currently unrun)`
3. `CI: discover tests/speed, tests/wavelet, tests/control guard suites`
4. `compat713: ordinary test red at HEAD — diagnose and fix or re-pin with witness`
5. `compat733: ordinary test red at HEAD — diagnose and fix or re-pin with witness`
6. `compat1030: stale empty-shape pin — verify against reference and unpin`
7. `Chained cell assignment C{1}(2)=99 raises ParseError (step1524 differential probe)`
8. `Add one IE course workflow with independent witness script (samples/ie-course)`
9. `Translate one DOCS-fa.md section to English with runnable example`
10. `Help text: add runnable example to one builtin that lacks one`
11. `Stale-pin sweep: sample 50 expectedFailure pins, unpin any now passing`
12. `CONTRIBUTING: verify every documented command on a clean clone and report`
13. `samples/external: add one real MATLAB script with expected output`
14. `good-first-issue template: maintainer to label lane on each filed issue`
