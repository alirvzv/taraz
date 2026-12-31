#!/usr/bin/env python3
"""Warm daemon for taraz (Plan-2 step 1001, spark-1000 backlog).

Cold start is taraz's largest measured competitor gap (25-33x Octave,
2026-12-29): every short CLI call pays the full interpreter import.
This module is the opt-in cure measured in notes/SPARK-1000-fa.md:
one daemon process imports mr once and serves short eval requests
over a Unix socket; the client is stdlib-only and never imports mr.

Contract (protocol v1, JSON lines over a Unix socket, never TCP):
  client -> {"op": "hello"}            daemon -> {v, version, mr_hash, pid}
  client -> {"op": "eval", "src": ..., "cwd": ...}
                                       daemon -> {ok, out: [lines], err}
  client -> {"op": "shutdown"}         daemon -> {ok: true}, then exits

Each eval gets a fresh Interpreter (mr.run_source constructs one), so
batch semantics hold and no workspace state leaks between requests.
Evals are serialized with a lock: mr thread-safety is unproven.
The socket lives in a 0700 directory and is chmod 0600 (same user
only). A daemon whose mr.py hash no longer matches the client's
mr.py is shut down and replaced, so an upgrade never serves stale
code. The daemon exits after an idle timeout (default 1800 s).
"""
import hashlib
import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time

PROTOCOL = 1
DEFAULT_IDLE_TIMEOUT = 1800.0
DEFAULT_EVAL_TIMEOUT = 120.0
# Resource caps: the socket is same-user only, but a runaway
# client must not be able to OOM the daemon or starve it with
# connection threads.  Requests are JSON lines; one line is one
# request, so the byte cap bounds memory per connection.
MAX_REQUEST_BYTES = int(
    os.environ.get("TARAZ_DAEMON_MAX_REQUEST_BYTES", 1 << 24))
MAX_CONNECTIONS = 64
MAX_OUTPUT_CHARS = 1 << 24


def socket_path():
    """Daemon socket path: $TARAZ_DAEMON_SOCK wins (tests, isolation),
    else $XDG_RUNTIME_DIR, else ~/.cache/taraz."""
    override = os.environ.get("TARAZ_DAEMON_SOCK")
    if override:
        return override
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    if runtime and os.path.isdir(runtime):
        return os.path.join(runtime, f"taraz-{os.getuid()}.sock")
    base = os.path.join(os.path.expanduser("~"), ".cache", "taraz")
    return os.path.join(base, "daemon.sock")


def mr_hash():
    """sha256 of the mr.py beside this module (the code the daemon
    would serve). ~14 ms for the 4.2 MB file; paid by the client so
    a stale daemon is detected before any eval."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "mr.py")
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- server
def serve(sock_path=None, idle_timeout=DEFAULT_IDLE_TIMEOUT):
    """Run the daemon in the foreground. Imports mr once."""
    sock_path = sock_path or socket_path()
    parent = os.path.dirname(os.path.abspath(sock_path))
    os.makedirs(parent, mode=0o700, exist_ok=True)
    try:
        os.chmod(parent, 0o700)
    except OSError:
        pass
    # The one expensive import, paid once. Step 1278: suspend
    # the cyclic gc across it and freeze the import heap, as
    # taraz_cli does, so collections between evals scan only
    # eval-created objects, never the interpreter tables.
    # TARAZ_NO_GC_FREEZE=1 opts out.
    if "mr" in sys.modules or \
            os.environ.get("TARAZ_NO_GC_FREEZE") == "1":
        import mr
    else:
        import gc
        _was_enabled = gc.isenabled()
        gc.disable()
        try:
            import mr
        except BaseException:
            if _was_enabled:
                gc.enable()
            raise
        gc.freeze()
        if _was_enabled:
            gc.enable()

    if os.path.exists(sock_path):
        os.unlink(sock_path)
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(sock_path)
    os.chmod(sock_path, 0o600)
    srv.listen(8)
    srv.settimeout(1.0)
    eval_lock = threading.Lock()
    state = {"last": time.monotonic(), "stop": False}
    hello = {"v": PROTOCOL, "version": mr.VERSION,
             "mr_hash": mr_hash(), "pid": os.getpid()}

    active = {"n": 0}
    active_lock = threading.Lock()

    def handle(conn):
        with active_lock:
            active["n"] += 1
        f = conn.makefile("rwb")
        try:
            while True:
                line = f.readline(MAX_REQUEST_BYTES + 1)
                if not line:
                    break
                if len(line) > MAX_REQUEST_BYTES:
                    if not line.endswith(b"\n"):
                        # Drain the rest of the oversized line
                        # (bounded) so the error response below is
                        # readable instead of racing a reset while
                        # the client is still sending.
                        drained = 0
                        while drained < 4 * MAX_REQUEST_BYTES:
                            chunk = f.readline(MAX_REQUEST_BYTES + 1)
                            if not chunk or chunk.endswith(b"\n"):
                                break
                            drained += len(chunk)
                    resp = {"ok": False, "out": [],
                            "err": f"bad request: exceeds "
                                   f"{MAX_REQUEST_BYTES} bytes"}
                    f.write((json.dumps(resp) + "\n").encode())
                    f.flush()
                    break
                state["last"] = time.monotonic()
                try:
                    req = json.loads(line)
                except ValueError:
                    resp = {"ok": False, "out": [],
                            "err": "bad request: not JSON"}
                    f.write((json.dumps(resp) + "\n").encode())
                    f.flush()
                    continue
                op = req.get("op")
                if op == "hello":
                    resp = dict(hello, ok=True)
                elif op == "shutdown":
                    resp = {"ok": True}
                    state["stop"] = True
                elif op == "eval":
                    with eval_lock:
                        resp = _eval(mr, req)
                else:
                    resp = {"ok": False, "out": [],
                            "err": f"bad request: unknown op {op!r}"}
                f.write((json.dumps(resp) + "\n").encode())
                f.flush()
                if state["stop"]:
                    break
        except (OSError, ValueError):
            pass
        finally:
            with active_lock:
                active["n"] -= 1
            try:
                f.close()
            except OSError:
                pass
            conn.close()

    try:
        while not state["stop"]:
            if time.monotonic() - state["last"] > idle_timeout:
                break
            try:
                conn, _ = srv.accept()
            except socket.timeout:
                continue
            with active_lock:
                busy = active["n"] >= MAX_CONNECTIONS
            if busy:
                conn.close()
                continue
            threading.Thread(target=handle, args=(conn,),
                             daemon=True).start()
    finally:
        srv.close()
        try:
            os.unlink(sock_path)
        except OSError:
            pass
    return 0


def _capped_output(lines):
    """Eval output lines capped at MAX_OUTPUT_CHARS in total,
    so a verbose script cannot balloon the JSON reply."""
    out, total = [], 0
    for line in lines:
        text = str(line)
        total += len(text) + 1
        if total > MAX_OUTPUT_CHARS:
            out.append("... (daemon output truncated)")
            break
        out.append(text)
    return out


def _eval(mr, req):
    src = req.get("src", "")
    cwd = req.get("cwd") or None
    old_cwd = os.getcwd()
    try:
        if cwd:
            os.chdir(cwd)
        interp = mr.run_source(src)
        return {"ok": True, "out": _capped_output(interp.output),
                "err": ""}
    except SystemExit as e:  # exit/quit in user code must not kill us
        return {"ok": False, "out": [],
                "err": f"exit called in daemon eval (code {e.code!r}); "
                       "use a cold call for exit"}
    except BaseException as e:  # user error: daemon survives
        out = getattr(e, "output", []) or []
        return {"ok": False, "out": _capped_output(out),
                "err": f"{type(e).__name__}: {e}"}
    finally:
        try:
            os.chdir(old_cwd)
        except OSError:
            pass


# ---------------------------------------------------------------- client
class DaemonError(Exception):
    pass


def _request(sock_path, req, timeout):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        s.connect(sock_path)
        f = s.makefile("rwb")
        f.write((json.dumps(req) + "\n").encode())
        f.flush()
        line = f.readline()
        f.close()
    if not line:
        raise DaemonError("daemon closed the connection without reply")
    return json.loads(line)


def _hello(sock_path, timeout=5.0):
    return _request(sock_path, {"op": "hello"}, timeout)


def _spawn(sock_path):
    """Start a detached daemon for sock_path and wait until it
    answers hello. The daemon is this same module, so an installed
    client spawns the installed daemon."""
    parent = os.path.dirname(os.path.abspath(sock_path))
    os.makedirs(parent, mode=0o700, exist_ok=True)
    log_path = os.path.join(parent, "daemon.log")
    env = dict(os.environ, TARAZ_DAEMON_SOCK=sock_path)
    with open(log_path, "ab") as log:
        subprocess.Popen(
            [sys.executable, "-m", "taraz_daemon", "serve"],
            stdin=subprocess.DEVNULL, stdout=log, stderr=log,
            env=env, start_new_session=True,
            cwd=os.path.dirname(os.path.abspath(__file__)))
    deadline = time.monotonic() + 60.0
    while time.monotonic() < deadline:
        try:
            return _hello(sock_path, timeout=2.0)
        except (OSError, DaemonError, ValueError):
            time.sleep(0.05)
    raise DaemonError(f"daemon did not start within 60 s; see {log_path}")


def ensure_daemon(sock_path=None):
    """Return (sock_path, hello) for a live daemon serving the
    current mr.py, starting or replacing it as needed."""
    sock_path = sock_path or socket_path()
    want = mr_hash()
    try:
        hello = _hello(sock_path)
    except (OSError, DaemonError, ValueError):
        hello = None
    if hello is not None:
        if hello.get("v") == PROTOCOL and hello.get("mr_hash") == want:
            return sock_path, hello
        # Stale code or protocol: shut it down, then spawn fresh.
        try:
            _request(sock_path, {"op": "shutdown"}, timeout=5.0)
        except (OSError, DaemonError, ValueError):
            pid = hello.get("pid")
            if pid:
                try:
                    os.kill(pid, signal.SIGTERM)
                except OSError:
                    pass
        for _ in range(100):
            if not os.path.exists(sock_path):
                break
            time.sleep(0.05)
    return sock_path, _spawn(sock_path)


def eval_warm(src, cwd=None, timeout=DEFAULT_EVAL_TIMEOUT,
              sock_path=None):
    """Eval src on the warm daemon. Returns (ok, out_lines, err).
    On timeout the daemon is killed (a hung eval blocks every later
    request) and DaemonError is raised; the next call respawns."""
    sock_path, hello = ensure_daemon(sock_path)
    try:
        resp = _request(sock_path,
                        {"op": "eval", "src": src,
                         "cwd": cwd or os.getcwd()},
                        timeout=timeout)
    except socket.timeout:
        pid = hello.get("pid")
        if pid:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        # do not leave the stale socket for the next spawn to trip on
        try:
            os.unlink(sock_path)
        except OSError:
            pass
        raise DaemonError(
            f"warm eval timed out after {timeout:g} s; daemon killed, "
            "next warm call respawns it") from None
    return resp.get("ok", False), resp.get("out", []), resp.get("err", "")


def stop_daemon(sock_path=None):
    """Shut the daemon down. Returns True if one was running."""
    sock_path = sock_path or socket_path()
    try:
        _request(sock_path, {"op": "shutdown"}, timeout=5.0)
        return True
    except (OSError, DaemonError, ValueError):
        return False


def daemon_status(sock_path=None):
    """Hello dict of the running daemon, or None."""
    sock_path = sock_path or socket_path()
    try:
        return _hello(sock_path)
    except (OSError, DaemonError, ValueError):
        return None


def main(argv):
    args = list(argv[1:])
    if args and args[0] == "serve":
        idle = DEFAULT_IDLE_TIMEOUT
        rest = args[1:]
        if rest[:1] == ["--idle-timeout"] and len(rest) == 2:
            idle = float(rest[1])
        elif rest:
            print("usage: taraz_daemon serve [--idle-timeout SECONDS]",
                  file=sys.stderr)
            return 2
        return serve(idle_timeout=idle)
    print("usage: taraz_daemon serve [--idle-timeout SECONDS]",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
