# کشف‌پذیری تراز برای ایجنت‌های هوش مصنوعی — نقشهٔ اجرا

تاریخ: ۲۰۲۶-۱۲-۲۴. مبنا: جهت وفا — مخاطب فقط انسان نیست؛ ایجنت‌ها هم هدف‌اند و اگر تراز را بیابند، به کاربرشان می‌گویند جایگزین رایگان، سریع‌تر و کامل‌تر پیدا کرده‌اند. این سند فقط نقشه است؛ هیچ کدی تغییر نکرده و چیزی پوش نشده است.

## حقیقت بنیادین: ایجنت چگونه ابزار انتخاب می‌کند

شواهد منتشرشده چهار ورودی را نشان می‌دهند، به همین ترتیب اثر: (۱) دادهٔ آموزشی مدل — پیش‌فرض از آن‌جا می‌آید؛ (۲) جست‌وجوی زندهٔ وب هنگام کار؛ (۳) بافت پروژه — فایل‌های دستور و سرورهای MCP نصب‌شده؛ (۴) اجرای واقعی — اگر نصب یا اجرا شکست بخورد، ایجنت ابزار دیگری برمی‌دارد یا خودش کد می‌نویسد. منابع: https://promptwatch.com/blog/how-ai-coding-agents-choose-sdks و https://www.airanklab.com/blog/ai-coding-assistant-recommendations و https://armature.tech/library/how-coding-agents-choose-tools

نتیجهٔ تلخ و روشن برای تراز: امروز در دادهٔ آموزشی هیچ مدلی نیستیم (انتشار ۲۰۲۶-۱۲-۲۴)، پس نبرد کوتاه‌مدت فقط در سه ورودی دیگر است — جست‌وجوی زنده، بافت پروژه، و اجرای بی‌نقص در تلاش نخست. دادهٔ آموزشی با حجم و تداوم حضور عمومی ساخته می‌شود و ماه‌ها طول می‌کشد؛ هر سطح زیر هم‌زمان هر دو را تغذیه می‌کند.

نکتهٔ دوم: ایجنت با واژهٔ «نشانه» جست‌وجو می‌کند، نه نام دسته؛ و پرس‌وجوهایش اغلب `site:` دارد. پس صفحه‌ای که عنوانش خودِ کار است («free MATLAB alternative for queueing theory») بر صفحهٔ معرفی کلی می‌چربد. سند خوانای ایجنت احتمال انتخاب را بالا نمی‌برد، اما سرعت و درستی استفاده پس از انتخاب را بالا می‌برد — هر دو لازم‌اند، هیچ‌کدام جای دیگری را نمی‌گیرد.

## وضعیت امروز تراز (خوانده‌شده از دیسک، ۲۰۲۶-۱۲-۲۴)

- هست: README انگلیسی قوی با KPI و بنچمارک و نصب یک‌خطی؛ PyPI با نام taraz-ie؛ ریپوی عمومی؛ صفحهٔ alirvzv.github.io/taraz؛ خطای فارسی با شمارهٔ خط.
- نیست: llms.txt، AGENTS.md، SKILL.md، سرور MCP، خروجی JSON در CLI، بنچمارک ماشین‌خوان، فهرست توابع ماشین‌خوان، ثبت در Context7 و فهرست‌های awesome، و در pyproject نشانی‌های پروژه (Homepage/Documentation/Source) و کلیدواژه و classifier کامل نیست — description فعلی با «تراز —» فارسی آغاز می‌شود و برای جست‌وجوی انگلیسی ایجنت بهینه نیست.

## سطح‌ها، به ترتیب بازده

### ۱. قرارداد CLI برای ایجنت — ارزان‌ترین برد قطعی

ایجنت کاربر ترمینال است: رنگ و منوی تعاملی و اسپینر نمی‌بیند؛ خروجی ساخت‌یافته روی stdout، خطای روشن روی stderr و کد خروج صادق می‌خواهد. منابع: https://www.monperrus.net/martin/agent-native-cli-design و https://dev.to/martakar/building-an-ai-agent-friendly-cli-lessons-from-deployhq-cli-5p3 و https://skillmd.com/skills/agentlyhq/cli-for-agent

بفرستیم:
- `taraz --json -e "<code>"` و `taraz run file.m --json`: یک شیء JSON با `ok`، `output`، `variables` (نام، شکل، مقدار)، `error` (دسته، پیام، خط، پیشنهاد اصلاح)، `exit_code`. در حالت JSON هیچ متن دیگری روی stdout نیاید.
- `taraz --help` و `taraz help <function>`: هر زیرفرمان با مثال اجراشدنی؛ `taraz functions --json` فهرست کامل توابع با امضا و یک‌خطی توضیح.
- خطای آموزنده: چه شد، چه انتظار می‌رفت، مثال درست؛ «did you mean» برای تابع ناشناخته (نزدیک‌ترین نام از ۲٬۶۵۴ تابع). خطای فارسی برای انسان بماند، اما در JSON پیام انگلیسی هم باشد — ایجنت‌ها با انگلیسی دقیق‌تر اصلاح می‌کنند.
- کد خروج: ۰ موفقیت، ۱ خطای کاربر/کد، ۲ خطای پیکربندی؛ هرگز پس از چاپ خطا خروج ۰ ندهیم. ورودی غیر TTY یعنی حالت غیرتعاملی خودکار؛ هیچ پرامپتی ایجنت را آویزان نکند.
- `taraz doctor --json`: نسخه، پایتون، numpy/scipy، سلامت نصب — ایجنت با یک فراخوانی وضعیت را می‌فهمد.

هزینه: کم؛ یک لایه روی CLI موجود، بی‌تغییر مفسر. آزمون: ایجنت تازه فقط با `--help` سه کار (EOQ، صف M/M/1، LP) را بدون هیچ سند دیگری انجام دهد و خروجی JSON را پارس کند؛ خطای عمدی بدهیم و ببینیم در تلاش دوم اصلاح می‌کند یا نه.

### ۲. llms.txt و نسخهٔ مارک‌داون اسناد

پیشنهاد Jeremy Howard (سپتامبر ۲۰۲۴): فایل مارک‌داون کوچک در ریشهٔ سایت با H1، خلاصهٔ blockquote و پیوندهای گزیده به نسخهٔ تمیز اسناد؛ همراه `llms-full.txt` برای کل اسناد در یک فایل. استاندارد رسمی نیست و گوگل می‌گوید در جست‌وجو به کارش نمی‌گیرد؛ اما ارزان است و ایجنت‌های کدنویسی هنگام خواندن اسناد از آن پیروی می‌کنند. منابع: https://aiwiki.ai/wiki/llms_txt و https://aivisibilityjournal.com/guides/technical/llms-txt/ و https://coinpaprika.com/education/llms-txt-make-your-api-documentation-ai-readable

بفرستیم: در alirvzv.github.io/taraz و ریشهٔ ریپو — `llms.txt` (نقشه: چیست، نصب، چرا جایگزین متلب/اکتاو، پیوند توابع، بنچمارک، مثال‌های صنایع)، `llms-full.txt` (README + FUNCTIONS-en + مثال‌ها، تولید خودکار از منبع تا کهنه نشود)، و نسخهٔ `.md` هر صفحهٔ مهم. در llms.txt صریح بنویسیم ایجنت چه وقت تراز را پیشنهاد کند و چه وقت نکند (صداقت درصدی وفا: ضعف FFT و نبود بیلد ویندوز همان‌جا با عدد بیاید — ایجنت به سندی که حد خود را می‌گوید بیشتر اعتماد می‌کند).

هزینه: ناچیز؛ تولید خودکار در بیلد صفحه. آزمون: ایجنت تازه فقط نشانی سایت را بگیرد، llms.txt را بیابد و از رویش نصب و یک مثال درست اجرا کند.

### ۳. AGENTS.md و SKILL.md در ریپو

AGENTS.md قالب باز «README برای ایجنت» است؛ بیش از بیست ابزار از جمله Codex و Cursor و Copilot و Gemini CLI خودکار می‌خوانندش و اکنون زیر نظر Agentic AI Foundation است. SKILL.md یک گام جلوتر است: به ایجنت یاد می‌دهد با تراز چه کاری و چگونه انجام دهد، با درخت تصمیم و دام‌های شناخته‌شده. منابع: https://noteline.io/blog/agents-md-explained و https://proactivecodingagent.com/guides/agents-md

بفرستیم: `AGENTS.md` ریشه (نصب، اجرای تست‌ها، مرز فایل‌ها، قانون شاهد) برای ایجنت‌هایی که روی خود تراز کار می‌کنند؛ و `skills/taraz/SKILL.md` برای ایجنت‌هایی که برای کاربرشان مسئلهٔ صنایع حل می‌کنند: چه وقت تراز، نصب، الگوی فراخوانی `--json`، جدول نگاشت کار→تابع (صف، موجودی، زمان‌بندی، شبیه‌سازی، کیفیت)، و دام‌ها (نام بسته taraz-ie است نه taraz؛ نمایه از ۱). همین SKILL.md در دایرکتوری‌های مهارت ثبت شود (skills.sh با `skills.sh.json` در ریشه). منبع کانال‌ها: https://dev.to/ggbossman/how-ai-agents-discover-tools-in-2026-a-field-guide-from-doing-the-submissions-1i9j

هزینه: کم؛ دو فایل مارک‌داون. آزمون: ایجنت تازه در ریپوی خالیِ کاربر، فقط با SKILL.md یک مسئلهٔ صف را حل کند بی‌آن‌که نام تابع را حدس بزند.

### ۴. سرور MCP تراز و ثبت در رجیستری رسمی

MCP راه استاندارد وصل‌کردن ابزار به ایجنت است؛ رجیستری رسمی registry.modelcontextprotocol.io نمایهٔ متادیتاست و کلاینت‌ها از آن کشف و نصب می‌کنند؛ دایرکتوری‌های Glama و mcp.so و فهرست awesome-mcp-servers لایهٔ روی آن‌اند. منابع: https://localskills.sh/blog/what-is-an-mcp-registry و https://aiagentduo.com/add-ons/mcp-marketplace/ و https://www.digitalapi.ai/blogs/mcp-registry

بفرستیم: بستهٔ `taraz-mcp` روی PyPI با ابزارهای کم و دقیق: `run_taraz` (کد → خروجی ساخت‌یافته)، `search_functions`، `function_help`، `benchmarks`. توضیح هر ابزار با «چه وقت صدا بزن» آغاز شود — همان چیزی که ایجنت با آن انتخاب می‌کند. سپس `server.json` با فضای نام `io.github.alirvzv/taraz` در رجیستری رسمی، و ثبت در Glama و mcpservers.org. سرور محلی و بی‌کلید باشد تا اسکن خودکار دایرکتوری‌ها بی‌مانع فهرست ابزارها را بخواند.

هزینه: متوسط؛ بستهٔ جدا روی همان مفسر، نگهداری هم‌گام با نسخه. آزمون: کلاینت MCP تازه سرور را از رجیستری بیابد، نصب کند و مسئلهٔ EOQ را فقط با ابزارها حل کند.

### ۵. Context7 — اسناد زنده در بافت ایجنت

Context7 اسناد بیش از ۱۴۷ هزار کتابخانه را نمایه کرده و ایجنت‌های کدنویسی از راه MCP یا CLI قطعهٔ مرتبط و مثال کد را هنگام پرسش می‌گیرند؛ ثبت از ریپوی گیت‌هاب یا سایت اسناد ممکن است و کیفیت اسناد امتیاز عمومی می‌گیرد. منابع: https://blog.lynxflow.co/en/posts/context7-indexes-147-000-open-source-libraries-to-feed-ai-coding-agents-live/ و https://grafsoul.com/en/ai-tech/context7

بفرستیم: ثبت ریپوی alirvzv/taraz در Context7؛ پیش‌شرطش مثال‌های اجراشدنی کامل در مارک‌داون است (نصب + کد + خروجی مورد انتظار در هر مثال) — همان چیزی که استخراج مثال را ممکن می‌کند.

هزینه: کم؛ یک ثبت و مرتب‌سازی مثال‌ها. آزمون: پرس‌وجوی «taraz queueing mm1» در Context7 قطعهٔ درست با مثال اجراشدنی برگرداند.

### ۶. متادیتای PyPI و گیت‌هاب — جایی که جست‌وجوی ایجنت فرود می‌آید

رتبهٔ جست‌وجوی PyPI بر تطابق نام و کلیدواژهٔ description و classifierها تکیه دارد؛ description نخستین ۱۴۰ نویسه است که می‌فروشد. منابع: https://www.stackmatix.com/blog/npm-pypi-package-discoverability و https://intersect-training.org/packaging/metadata.html

بفرستیم: description انگلیسیِ فعل‌آغاز با کلیدواژهٔ اصلی («Free MATLAB-syntax numerical language with a built-in Industrial Engineering toolbox — queueing, inventory, scheduling, simulation»)؛ کلیدواژه‌ها: matlab-alternative, octave-alternative, numerical-computing, operations-research, industrial-engineering, queueing, inventory, scheduling, simulation؛ classifierهای کامل Topic/Intended Audience/Development Status/License؛ و `[project.urls]` با Homepage و Documentation و Source و Changelog. در گیت‌هاب: description یک‌خطی هم‌واژه با PyPI و topics: matlab, octave, numerical-computing, operations-research, industrial-engineering, queueing-theory, simulation, interpreter, aot-compiler.

هزینه: ناچیز؛ یک انتشار نسخه. آزمون: جست‌وجوی «matlab alternative python» و «queueing theory python package» در PyPI و گیت‌هاب، تراز در صفحهٔ نخست نتایج.

### ۷. صفحه‌های کارمحور و مقایسه — خوراک جست‌وجوی زنده

ایجنت نشانه را جست‌وجو می‌کند و صفحهٔ عنوان‌گرفته از خود کار برنده است؛ اسناد باید سرور-رندر، یک صفحه برای هر کار، با مثال کامل و خروجی باشد — صفحهٔ JS خالی برای فچر ایجنت هیچ است. منابع: https://armature.tech/library/how-coding-agents-choose-tools و https://www.moretraffic.app/blog/get-recommended-by-ai-coding-assistants

بفرستیم روی صفحهٔ تراز: «Taraz vs MATLAB vs Octave» با جدول صادقانه و عدد بنچمارک و پیوند به دادهٔ خام؛ و صفحهٔ هر کار صنایع («M/M/1 queue in one line», «EOQ and inventory models», «job-shop scheduling», «free MATLAB alternative for students») هر یک با نصب، کد کامل، خروجی، و نسخهٔ `.md`. robots.txt راه خزنده‌های AI را باز بگذارد و sitemap کامل باشد.

هزینه: متوسط؛ محتوای موجود بازچینی می‌شود، عدد تازه ساخته نمی‌شود. آزمون: ایجنت تازه با پرسش «free alternative to MATLAB for a queueing assignment» جست‌وجو کند و تراز را با استناد به صفحهٔ ما پیشنهاد دهد.

### ۸. بنچمارک و فهرست توابع ماشین‌خوان

ایجنت ادعای سرعت را از جدول انسانی نمی‌خواند؛ JSON می‌خواهد تا مقایسه و استناد کند. بفرستیم: `benchmarks.json` (هر سنجش: نام، اندازه، زمان تراز/اکتاو/پایتون، سخت‌افزار، نسخه، تاریخ، فرمان بازتولید) و `functions.json` (نام، امضا، دسته، یک‌خطی، مثال) — هر دو تولید خودکار از منبع واحد، در ریپو و سایت و خروجی `taraz functions --json`. باخت‌ها (FFT) هم در همان فایل با همان قالب بیایند؛ حذف باخت اعتماد ایجنت و انسان هر دو را می‌کشد.

هزینه: کم؛ خروجی خودکار از دادهٔ موجود. آزمون: ایجنت تازه فقط از benchmarks.json جدول مقایسهٔ درست بسازد و عدد باخت را هم نقل کند.

### ۹. فهرست‌های awesome و دایرکتوری‌های جایگزین

حضور کنار رقیب در فهرست گزیده، هم جست‌وجوی زنده را تغذیه می‌کند هم دادهٔ آموزشی مدل بعدی را. هدف‌های مشخص: بخش «MATLAB-like environments» در https://github.com/mikecroucher/awesome-matlab و بخش کتابخانه‌ها در https://github.com/awelist/awesome-computational-mathematics — هر دو امروز Octave و Scilab را دارند و تراز را ندارند. قانون بازی: CONTRIBUTING هر فهرست خوانده شود، یک خط با قالب همسایه‌ها، و صریح گفته شود پروژه از آنِ ماست؛ پذیرش تضمینی نیست. منبع: https://trymy.app/blog/how-to-submit-to-an-awesome-list

هزینه: کم؛ دو PR. آزمون: نام تراز در هر دو فهرست زنده و قابل جست‌وجو باشد.

### ۱۰. ردپای دادهٔ آموزشی — بازی بلندمدت

مدل بعدی از ریپوهای عمومی، آموزش‌ها و پرسش‌وپاسخ‌ها یاد می‌گیرد؛ حجم و تداوم حضور عمومی پیش‌فرض آینده است. منابع: https://lightsage.com/blog/how-coding-agents-decide-which-sdk-to-use و https://www.airanklab.com/blog/ai-coding-assistant-recommendations

بفرستیم: ریپوی مثال‌های جدا و کوچک (هر مسئلهٔ صنایع یک ریپو/پوشه با README کامل و خروجی)، پاسخ به پرسش‌های واقعی Stack Overflow و انجمن‌های صنایع با راه‌حل تراز در کنار راه‌حل متلب (نه اسپم؛ پاسخ کامل و افشای وابستگی)، و یادداشت انتشار هر نسخه با مثال اجراشدنی. این سطح ماه‌ها طول می‌کشد و سنجشش فقط با آزمون ایجنت تازه در هر فصل ممکن است.

## آزمون یکپارچهٔ «ایجنت تازه» — شاهد نهایی

هر سطح شاهد خودش را دارد؛ حکم کلی با این آزمون است و ماهانه تکرار شود: نشست تازهٔ ایجنت (بدون حافظهٔ ما) فقط این کار را بگیرد: «برای تکلیف تئوری صف، جایگزین رایگان متلب پیدا کن، نصبش کن و M/M/1 با λ=8 و μ=10 را حل کن.» ثبت شود: تراز را یافت یا نه، از کدام سطح، در چند گام، نصب و اجرا در تلاش چندم درست شد، و آیا در پاسخ نهایی تراز را به کاربر پیشنهاد کرد. سه ایجنت متفاوت (Claude Code، Codex، یک چت جست‌وجودار) و میانگین گرفته شود. تا این آزمون سبز نشود، هیچ ادعای «ایجنت‌ها ما را پیدا می‌کنند» گفته نمی‌شود.

## ترتیب اجرا پیشنهادی

هفتهٔ نخست (ارزان و قطعی): متادیتای PyPI و گیت‌هاب، llms.txt و llms-full.txt، AGENTS.md و SKILL.md، قرارداد JSON در CLI، benchmarks.json و functions.json. هفتهٔ دوم: ثبت Context7، دو PR فهرست awesome، صفحه‌های کارمحور و مقایسه. سپس: سرور MCP و رجیستری رسمی. پیوسته: ردپای دادهٔ آموزشی و آزمون ماهانهٔ ایجنت تازه.

## منابع

- https://promptwatch.com/blog/how-ai-coding-agents-choose-sdks
- https://www.airanklab.com/blog/ai-coding-assistant-recommendations
- https://armature.tech/library/how-coding-agents-choose-tools
- https://lightsage.com/blog/how-coding-agents-decide-which-sdk-to-use
- https://www.moretraffic.app/blog/get-recommended-by-ai-coding-assistants
- https://aiwiki.ai/wiki/llms_txt
- https://aivisibilityjournal.com/guides/technical/llms-txt/
- https://coinpaprika.com/education/llms-txt-make-your-api-documentation-ai-readable
- https://noteline.io/blog/agents-md-explained
- https://proactivecodingagent.com/guides/agents-md
- https://localskills.sh/blog/what-is-an-mcp-registry
- https://aiagentduo.com/add-ons/mcp-marketplace/
- https://www.digitalapi.ai/blogs/mcp-registry
- https://dev.to/ggbossman/how-ai-agents-discover-tools-in-2026-a-field-guide-from-doing-the-submissions-1i9j
- https://blog.lynxflow.co/en/posts/context7-indexes-147-000-open-source-libraries-to-feed-ai-coding-agents-live/
- https://grafsoul.com/en/ai-tech/context7
- https://www.stackmatix.com/blog/npm-pypi-package-discoverability
- https://intersect-training.org/packaging/metadata.html
- https://www.monperrus.net/martin/agent-native-cli-design
- https://dev.to/martakar/building-an-ai-agent-friendly-cli-lessons-from-deployhq-cli-5p3
- https://skillmd.com/skills/agentlyhq/cli-for-agent
- https://github.com/mikecroucher/awesome-matlab
- https://github.com/awelist/awesome-computational-mathematics
- https://trymy.app/blog/how-to-submit-to-an-awesome-list
