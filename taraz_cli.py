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

VERSION = "2.0.0-alpha.1"

USAGE = """usage: taraz [<file.m> | build <file.m> [-o <prog>] | --repl | -e <code> | --help | --version]

تراز — جانشین متلب برای مهندسی صنایع
  taraz               محیط تعاملی (REPL)
  taraz file.m        اجرای اسکریپت
  taraz build file.m  ساخت باینری مستقل از پایتون (زیرمجموعهٔ عددی؛ -o نام خروجی)
  taraz -e "code"     اجرای یک‌خطی کد (هم‌معنای -batch)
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
            and args[0] not in ("--repl", "-i",
                                "-e", "--eval", "-batch"):
        print(USAGE, file=sys.stderr)
        return 2
    if len(args) > 1 and args[0] != "build" \
            and not (args[0] in ("-e", "--eval", "-batch")
                     and len(args) == 2):
        print(USAGE, file=sys.stderr)
        return 2
    from mr import main as _mr_main
    return _mr_main(argv)


def console_main():
    """Entry point for the installed `taraz` command."""
    sys.exit(main(sys.argv))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
