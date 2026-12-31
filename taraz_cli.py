#!/usr/bin/env python3
"""Light command-line entry for taraz (Plan-2 step 115).

--help, --version and bad-usage exits are answered here without
importing mr (the 84k-line interpreter plus 833 extension
modules) or numpy/scipy, so they return in milliseconds instead
of ~0.9 s. Every real command delegates to mr.main unchanged;
exit codes and output text match mr.main exactly (guarded by
test_startup115.py, which also keeps VERSION/USAGE in sync).

Step 1278 (startup): the delegation imports mr with the cyclic
gc suspended and gc.freeze()s the import heap before handing
over, so later collections (and interpreter shutdown) never
rescan the ~million import-time objects. Measured same-script
A/B on disp(1+1): 454.9 ms CPU median before, 387.2 ms after.
TARAZ_NO_GC_FREEZE=1 restores the plain import (guarded by
tests/aot/test_aot1278.py).
"""
import os
import sys

try:
    from taraz_version import VERSION
except Exception:  # keep in sync: check_release.py
    VERSION = "2.0.0-alpha.3"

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
    return _import_mr_main()(argv)


def _import_mr_main():
    """Import mr.main, freezing the import heap (step 1278).

    Importing mr builds the interpreter tables, the lazy ext
    registry (6,412 names) and preloads the side-effect ext
    modules; that heap lives for the whole process, yet the
    cyclic gc rescans it on every full collection triggered
    after import and again at shutdown. Suspending gc during
    the import and gc.freeze()ing right after moves those
    objects to the permanent generation: collections during
    the run then scan only objects the run itself created.
    Refcounting is untouched, so ordinary lifetimes do not
    change; import-time garbage cycles, if any, stay for the
    process life instead of being collected (bounded, and
    they are process-lifetime tables in practice).

    Only a fresh import is frozen: when mr is already loaded
    (in-process callers, tests) the host heap is left alone.
    The host's prior gc enabled/disabled state is restored.
    TARAZ_NO_GC_FREEZE=1 opts out entirely.
    """
    if "mr" in sys.modules or \
            os.environ.get("TARAZ_NO_GC_FREEZE") == "1":
        from mr import main as _mr_main
        return _mr_main
    import gc
    was_enabled = gc.isenabled()
    gc.disable()
    try:
        from mr import main as _mr_main
    except BaseException:
        if was_enabled:
            gc.enable()
        raise
    gc.freeze()
    if was_enabled:
        gc.enable()
    return _mr_main


def console_main():
    """Entry point for the installed `taraz` command."""
    sys.exit(main(sys.argv))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
