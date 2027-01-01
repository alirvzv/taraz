# لین ۶ — ممیزی جامعه/کشف‌پذیری، گام ۱۵۲۷

برنچ `dev/taraz-loop` چک شد و درخت آن لحظه پاک بود؛ کامیت و پوش نزدم،
`mr.py` و سطح‌های README دست نخوردند. ریموت و احراز `gh` نیست و پوش
تلاش نشد. عددهای مبنا: بیلتین ۷٬۵۲۹ (دادهٔ هماهنگ‌کننده، این گام دوباره
سنجیده نشد)، corpus48 برابر ۴۱/۴۸ (از `notes/corpus48/results-1526.json`
شمرده شد: ۷ کد غیرصفر)، هسته ۱٬۸۶۹.

## فایل‌های جامعه

- قالب‌ها (`.github/ISSUE_TEMPLATE/bug_report.md`، `feature_request.md`،
  `good_first_issue.md`، `config.yml` و `.github/pull_request_template.md`):
  با وضعیت فعلی می‌خوانند. عدد هستهٔ ۱٬۸۶۹ در قالب PR درست است؛ فیلد لین
  human-first/agent-ok، شاهد «انجام‌شده یعنی» و کلیم ۷روزه در قالب
  good-first هست؛ چک فورک/برنچ موضوعی و افشای هوش مصنوعی در قالب PR هست.
  نادرستی روشنی پیدا نشد. لینک `config.yml` به `blob/main/CONTRIBUTING.md`
  است؛ بی‌ریموت زنده بودنش و شاخهٔ پیش‌فرض عمومی قابل وریفای نیست و دست
  نخورد.
- `AGENTS.md`: قانون برنچ جدا (`dev/taraz-loop`، هرگز کامیت/پوش مستقیم به
  master/main)، اعتبار عمومی فقط Alireza Bozorgi و نام نبردن از دستیار
  هوش مصنوعی، قانون شاهد و لین‌ها سر جایشان‌اند. بخش corpus48 با دیسک
  می‌خواند: رانر `notes/corpus48/run48.py` هنوز `mr.py` را از مسیر هاردکد
  چک‌اوت نگه‌دارنده می‌خواند (خوانده و تأیید شد). عدد بیلتین/corpus در
  AGENTS نیست، پس ناسازگاری عددی ندارد.
- `CONTRIBUTING.md`: عدد هسته ۱٬۸۶۹ درست است. یک خلأ روشن اصلاح شد: قانون
  برنچ فقط در AGENTS و قالب PR بود و تازه‌وارد در خود CONTRIBUTING نمی‌دیدش؛
  گام ۵ حالا صریح می‌گوید PR از فورک/برنچ موضوعی، هرگز پوش مستقیم به
  master/main، و توسعهٔ نگه‌دارنده روی `dev/taraz-loop` است.
- پرچم برای هماهنگ‌کننده (فایل لین من نیست، دست نخورد): سربرگ
  `notes/corpus48/run48.py` نام دستیار و نام شخص دارد و با قانون اعتبار
  عمومی AGENTS («هیچ دستیار هوش مصنوعی به‌عنوان نویسنده نام برده نشود»)
  نمی‌خواند؛ پیش از پوش عمومی باید خنثی شود.

## ۱۴ پیش‌نویس ایشو (از `notes/community/step1525-fa.md`)

هر کدام با شاهد روی دیسک یا یادداشت گام‌های اخیر سنجیده شد. عنوان‌های
بهبودیافته و حکم آماده بودن:

1. آماده — `corpus48 runner: resolve mr.py relative to the repo, not a hardcoded maintainer path`
   شاهد: خط هاردکد مسیر در `run48.py` امروز خوانده شد. انجام‌شده یعنی رانر
   از کلونِ جای دیگر هم مفسر را پیدا کند. لین پیشنهادی: agent-ok.
2. آماده — `CI: discover tests/statistics guard suite (48 files currently unrun)`
   شاهد: `.github/workflows/test.yml` فقط compat/core/fuzz/phase/aot را
   دیسکاور می‌کند (خوانده شد)؛ شمار ۴۸ فایل از گام ۱۵۲۵ است و این گام
   دوباره شمرده نشد. لین: agent-ok.
3. آماده — `CI: add discover steps for tests/speed, tests/wavelet and tests/control; file any red suite as its own issue`
   شاهد: همان workflow. محدوده فقط افزودن گام‌ها و گزارش قرمزها، نه تعمیر
   همهٔ قرمزها در همین ایشو. لین: agent-ok.
4. آماده — `compat713 test_d5_blocks red at HEAD: Blocks property assignment hits opc.ua.QualityID read-only Value`
   شاهد: `notes/compat/step1524-lane6-fa.md`، اجرای جدا و خطای دقیق ثبت
   شده. انجام‌شده یعنی تست سبز با شاهد مرجع، یا پین دوباره با دلیل.
   لین: agent-ok. این گام دوباره اجرا نشد.
5. آماده — `compat733 red at HEAD: resample() rejects opc hda input (test_d5_quality_resample_double, test_fuzz_three_seeds)`
   شاهد: همان یادداشت گام ۱۵۲۴ با هر دو نام تست و خطا. لین: agent-ok.
   این گام دوباره اجرا نشد.
6. مشروط، آماده نیست — `compat1030: stale empty-shape pin — verify against reference and unpin`
   در پیش‌نویس شاهد مشخصی (نام تست، مقدار مرجع، خروجی فعلی) نیست؛ پیش از
   انتشار نگه‌دارنده باید آن سه را بچسباند، وگرنه عنوان قابل جست‌وجو هست
   ولی کار شاهددار نیست.
7. آماده — `Chained cell assignment C{1}(2)=99 raises ParseError`
   شاهد: پروب تفاضلی گام ۱۵۲۴ در پیش‌نویس. انجام‌شده یعنی انتساب کار کند
   و گارد تستش بماند. لین: agent-ok.
8. آماده — `Add one IE course workflow not already in samples/ie-course, with independent *_witness.py`
   شاهد: الگوی موجود روی دیسک (`.m` + `_witness.py` + یادداشت فارسی).
   موضوع تکراری نباشد؛ شاهد مستقل از خود اسکریپت حساب کند. لین:
   human-first.
9. آماده — `Translate one named DOCS-fa.md section to English with a runnable, verified example`
   نام بخش در کامنت کلیم مشخص شود تا دو نفر یک بخش را برندارند. لین:
   human-first.
10. آماده — `Help text: add a runnable example to one builtin whose help has none (name it in the claim comment)`
    شاهد: خروجی `help <name>` پیش و پس، و مثال واقعاً اجرا شود. لین:
    human-first.
11. آماده — `Stale-pin sweep: sample 50 expectedFailure pins, report unexpected successes, unpin only with a reference value`
    شاهد: فهرست نمونه و نتیجهٔ هر پین در PR. لین: agent-ok.
12. آماده — `CONTRIBUTING: run every documented command on a clean clone and report what breaks`
    شاهد: گزارش فرمان‌به‌فرمان با خروجی. لین: human-first.
13. آماده — `samples/external: add one own/permitted MATLAB-style script with expected output (no third-party copy)`
    شاهد: ساختار موجود `samples/external/<family>/` با `expected.json`.
    فقط اسکریپت خود مشارکت‌کننده یا دارای اجازه؛ کپی کد شخص ثالث نه.
    لین: human-first.
14. حذف از شمار — `good-first-issue template: maintainer to label lane on each filed issue`
    این کار نگه‌دارنده است، نه ایشوی مشارکت‌کننده؛ قالب هم از گام ۱۵۲۵ لین
    را می‌پرسد. به‌عنوان good-first منتشر نشود.

## حکم شمار

۱۲ ایشوی good-first واقعی، محدوده‌دار و شاهددار محلی آمادهٔ انتشار است
(شماره‌های ۱ تا ۵ و ۷ تا ۱۳ بالا)؛ یکی مشروط (۶) و یکی حذف‌شده (۱۴).
هیچ‌کدام روی گیت‌هاب ساخته نشده‌اند و فعالیت ساختگی هم ساخته نشد؛ انتشار
با برگشتن ریموت/دسترسی و فرمان نگه‌دارنده است. بزرگ‌ترین شکاف باقی‌مانده
همان است: مسیر تازه‌وارد روی کاغذ کامل است ولی روی گیت‌هاب اثبات‌نشده.
