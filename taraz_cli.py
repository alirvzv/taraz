#!/usr/bin/env python3
"""Light command-line entry for taraz (Plan-2 step 115).

--help, --version and bad-usage exits are answered here without
importing mr (the 84k-line interpreter plus 833 extension
modules) or numpy/scipy, so they return in milliseconds instead
of ~0.9 s. Every real command delegates to mr.main unchanged;
exit codes and output text match mr.main exactly (guarded by
test_startup115.py, which also keeps VERSION/USAGE in sync).
"""
import sys

VERSION = "2.0.0-alpha.2"

USAGE = """usage: taraz [<file.m> | build <file.m> [-o <prog>] | --repl | -e <code> | --warm -e <code> | serve | --help | --version]

تراز — جانشین متلب برای مهندسی صنایع
  taraz               محیط تعاملی (REPL)
  taraz file.m        اجرای اسکریپت
  taraz build file.m  ساخت باینری مستقل از پایتون (زیرمجموعهٔ عددی؛ -o نام خروجی)
  taraz -e "code"     اجرای یک‌خطی کد (هم‌معنای -batch)
  taraz --warm -e "code"  اجرای یک‌خطی روی دیمن گرم (شروع سرد یک بار؛ --warm-stop خاموشش می‌کند)
  taraz serve         دیمن گرم در پیش‌زمینه
  taraz --version     نسخه
  taraz --help        این راهنما"""


def main(argv):
    """Same contract as mr.main: 0 ok, 1 file/runtime error,
    2 bad usage. Only the paths that need no interpreter are
    answered here; everything else imports mr and delegates."""
    args = list(argv[1:])
    if args and args[0] in ("--help", "-h"):
        print(USAGE)
        return 0
    if args and args[0] in ("--version", "-v"):
        print(f"taraz {VERSION}")
        return 0
    if args and args[0] in ("--repl", "-i") and len(args) > 1:
        print(USAGE, file=sys.stderr)
        return 2
    if args and args[0] in ("-e", "--eval", "-batch") \
            and len(args) != 2:
        print(USAGE, file=sys.stderr)
        return 2
    if args and args[0].startswith("-") \
            and args[0] not in ("--repl", "-i", "--warm",
                                "--warm-stop", "--warm-status",
                                "-e", "--eval", "-batch"):
        print(USAGE, file=sys.stderr)
        return 2
    if len(args) > 1 and args[0] not in ("build", "serve", "--warm") \
            and not (args[0] in ("-e", "--eval", "-batch")
                     and len(args) == 2):
        print(USAGE, file=sys.stderr)
        return 2
    if args and args[0] == "serve":
        import taraz_daemon
        return taraz_daemon.main(["taraz_daemon"] + args)
    if args and args[0] in ("--warm-stop", "--warm-status"):
        if len(args) != 1:
            print(USAGE, file=sys.stderr)
            return 2
        import taraz_daemon
        if args[0] == "--warm-stop":
            print("daemon stopped" if taraz_daemon.stop_daemon()
                  else "no daemon running")
            return 0
        hello = taraz_daemon.daemon_status()
        if hello is None:
            print("no daemon running")
            return 1
        print(f"daemon pid={hello.get('pid')} "
              f"version={hello.get('version')} "
              f"mr_hash={str(hello.get('mr_hash'))[:12]}")
        return 0
    if args and args[0] == "--warm":
        rest = args[1:]
        if len(rest) == 2 and rest[0] in ("-e", "--eval", "-batch"):
            src = rest[1]
        elif len(rest) == 1 and not rest[0].startswith("-"):
            try:
                with open(rest[0], encoding="utf-8") as fh:
                    src = fh.read()
            except OSError:
                print(f"خطا: فایل پیدا نشد: {rest[0]}", file=sys.stderr)
                return 1
        else:
            print(USAGE, file=sys.stderr)
            return 2
        import taraz_daemon
        try:
            ok, out, err = taraz_daemon.eval_warm(src)
        except taraz_daemon.DaemonError as e:
            print(f"خطا: {e}", file=sys.stderr)
            return 1
        for line in out:
            print(line)
        if not ok:
            print(f"خطا: {err}", file=sys.stderr)
            return 1
        return 0
    from mr import main as _mr_main
    return _mr_main(argv)


def console_main():
    """Entry point for the installed `taraz` command."""
    sys.exit(main(sys.argv))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
