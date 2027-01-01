# گام ۱۵۲۴ — لاین ۶: جاروی پین compat698–760

برنچ: `dev/taraz-loop` (چک شد). تست‌ها دست نخوردند؛ فقط این یادداشت نوشته شد.

## روش
بلوک بعدی بعد از compat697: فایل‌های موجود در بازهٔ تقریبی ۶۹۸–۷۶۰ یعنی
compat701, 705, 709, 713, 717, 721, 725, 729, 733, 737, 741, 745, 749, 753, 757
(۱۵ فایل). هر فایل با unittest روی ران‌تایم فعلی اجرا شد
(`PYTHONPATH=.:tests/fuzz:tests/compat`، چون compat737/741/745/749 از
`test_fuzz734/738/742/746` ایمپورت می‌کنند). پین کهنهٔ expectedFailure یعنی
unexpected success؛ ادعای غیبت کهنه یعنی نامی در REJECTED/UNBUILT که حالا در
`mr.BUILTINS` هست. سه فایل قرمز جدا و در پروسهٔ تازه دوباره اجرا شدند تا
وابستگی به ترتیب رد شود.

## نتیجهٔ پین‌ها: ۱۱۷ پین، ۰ کهنهٔ expectedFailure
مجموع: ۲۸۲ تست اجرا، ۱۱۷ expected failure، ۰ unexpected success.
یعنی هیچ پین expectedFailureای در این بلوک الان پاس نمی‌شود؛ بدهی پین
1473 سر جایش می‌ماند و از این بلوک چیزی بلند نمی‌شود.

| فایل | تست | پین (expectedFailure) | unexpected success |
|---|---|---|---|
| compat701 | 19 | 8 | 0 |
| compat705 | 13 | 8 | 0 |
| compat709 | 13 | 8 | 0 |
| compat713 | 21 | 8 | 0 |
| compat717 | 18 | 6 | 0 |
| compat721 | 20 | 8 | 0 |
| compat725 | 19 | 8 | 0 |
| compat729 | 19 | 8 | 0 |
| compat733 | 21 | 9 | 0 |
| compat737 | 17 | 6 | 0 |
| compat741 | 18 | 6 | 0 |
| compat745 | 21 | 9 | 0 |
| compat749 | 20 | 8 | 0 |
| compat753 | 21 | 8 | 0 |
| compat757 | 22 | 9 | 0 |

## ولی ۱ ادعای غیبت کهنه + ۳ تست عادی قرمز پیدا شد (پین نیستند)
این‌ها expectedFailure نیستند، تست عادی‌اند و در HEAD قرمزند؛ هر سه در
پروسهٔ جدا هم تکرار شدند:

1. **compat749 `test_rejected_absent` — ادعای غیبت کهنه.**
   از REJECTED+UNBUILT (۱۲+۸ نام) دو نام حالا در `mr.BUILTINS` هستند:
   `readColor` و `writeRead` (در گام‌های بعدی ساخته شده‌اند؛ هر دو در
   `ext/compat/ext_compat862.py` و `ext_compat874.py` و فازهای ۸۵۹/۸۷۱/۸۷۵
   دیده می‌شوند). بقیهٔ ۱۸ نام هنوز غایب‌اند. اصلاحش مثل جاروی گام ۱۵۲۲:
   این دو نام از UNBUILT برداشته شوند (این لاین تست را دست نزد).
   شاهد: اجرای جدا `Ran 20 tests … FAILED (failures=1, expected failures=8)`
   و چک مستقیم `[n for n in REJECTED+UNBUILT if n in mr.BUILTINS]`
   برابر `['readColor', 'writeRead']`.
2. **compat713 `test_d5_blocks` — خطا.**
   `mr.EvalError: خط 1: opc.ua.QualityID: ویژگی 'Value' فقط‌خواندنی است`
   روی انتساب `M.Blocks.a.Value=-3` (genmat/realp). یعنی دیسپچ انتساب
   ویژگی روی Blocks به مسیر opc.ua.QualityID می‌خورد؛ رگرسیون از extهای
   بعدی، نه پین کهنه. شاهد جدا: `Ran 21 … FAILED (errors=1, expected failures=8)`.
3. **compat733 `test_d5_quality_resample_double` و `test_fuzz_three_seeds` — خطا.**
   هر دو: `mr.EvalError: خط 1: resample: x ماتریس عددی است` روی
   `resample(d, …)` با d از نوع opc hda. یعنی resample بعدی‌ها ورودی
   غیرعددی opc را دیگر قبول نمی‌کند؛ رگرسیون/تنگ‌شدن قرارداد.
   شاهد جدا: `Ran 21 … FAILED (errors=2, expected failures=9)`.

بقیهٔ ۱۲ فایل کاملاً سبزند (فقط expected failureهای خودشان).

## جامعه / ایشو / PR
- `git remote -v` خالی است: کلون ریموت ندارد.
- `gh` نصب است ولی احراز نشده: «You are not logged into any GitHub hosts».
- پس ایشوها و PRهای گیت‌هاب از این ماشین قابل چک نیستند (نه شمار، نه
  good-first-issue، نه PR باز) و پوش هم ممکن نیست. این همان وضعیت
  گام‌های ۱۵۲۱–۱۵۲۳ است؛ تغییری نکرده.

## جمع‌بندی عددی
- بلوک جاروشده: compat701–757 (۱۵ فایل، ۲۸۲ تست).
- پین expectedFailure: ۱۱۷، کهنه (unexpected success): ۰.
- ادعای غیبت کهنه: ۱ تست (۲ نام: readColor، writeRead در compat749).
- تست عادی قرمز دیگر: ۳ تست در ۲ فایل (compat713 ×۱، compat733 ×۲).
- بدهی پین: 1473 → 1473 (از این بلوک چیزی کم نمی‌شود؛ اصلاح compat749
  بدهی پین را کم نمی‌کند، فقط تست قرمز را سبز می‌کند).
- بلوک بعدی جارو: compat761 به بعد.
