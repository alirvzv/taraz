"""Step 1084 (speed lane): dense-hit strfind, vectorised.

Step 1074 closed the string-accumulation loop and left
``upper``+``strfind`` as the remainder of the step-1065
competitor workload ``s=''; for i=1:10000; s=[s 'x']; end;
u=upper(s); p=strfind(u,'XXXX');``. Profiled on current HEAD
(step 1084): the full workload is 2.70 ms CPU, loop+upper
alone 0.035 ms, upper alone 0.021 ms, strfind alone 2.70 ms,
strfind with no match 0.026 ms. The remainder is the
general path's per-hit Python loop in _cs41_strfind
(mr.py): 9,997 iterations of str.find + list.append +
float(), then np.array([hits]) -- ~260 ns per hit, so the
cost is proportional to the hit count, not the text length.
A sparse or no-match search is already a single C scan and
needs nothing.

This module patches one Interpreter method (the
ext_speed1058/1063/1074/1079 precedent; mr.py itself is not
touched, Lane 1 owns it): _call_named is wrapped so a
strfind call that is provably hit-dense is answered with a
vectorised overlapping search, and everything else
delegates whole to the captured predecessor. Patching
BUILTINS["strfind"] instead would not survive the lazy
registry (ext_compat373 owns a strfind wrapper in the chain
after this module in load order, and the final owner's lazy
install replaces any wrapper seated here), while an
Interpreter patch is a side-effect preload that stays
seated. The wrapper replicates _call_named's own shadowing
checks (nested function, frame locals, class, current-class
static method, user function, import, plain file on the
path -- the ClassObject method case cannot arise, both
arguments are exact str), so a user strfind still wins
exactly as before; only a call that would reach the builtin
is taken.

Taken, with MATLAB semantics kept exact: exactly two exact
str arguments, text at least _MIN_TEXT chars, pattern
1.._MAX_PAT chars, both ASCII, and a hit-density probe on
the first _PROBE chars proving the vectorised path wins.
The probe is one C str.count (non-overlapping) on the
prefix; estimated overlapping hit density is
count * len(pattern) / period / probe_len, where period is
the pattern's smallest self-overlap shift ('XXXX' -> 1,
'abcd' -> 4), and the call is taken only when that estimate
clears a break-even density that grows with pattern length
(the vectorised cost is one shifted byte-compare pass per
pattern char, the general cost ~260 ns per hit; measured
break-even hit density is ~(0.08*plen + 0.12)/259, and the
gate uses ~4x that). A text that is sparse in its prefix
but dense later delegates -- a missed gain, never a
regression; a sparse text pays only the bounded prefix
slice+count (a few microseconds) before delegating.

The search itself: bytes via encode('ascii') (byte offset
== char offset exactly when ASCII, which the encode proves;
a UnicodeEncodeError delegates), np.frombuffer views, and
the AND of the plen shifted equality masks, then
flatnonzero -> float64 1-based row, bit-identical to the
general path's np.array([hits], dtype=float) (positions are
exact in float64). Overlapping hits all count, as MATLAB
requires. The probe guarantees at least one hit, so the
empty-result shapes ([] 0x0, and ext_compat373's 0x0
logical for empty text) never arise here.

Delegated whole to the predecessor, so its exact result or
error stands: wrong argument count, requested outputs
other than one, cellstr/string-array/CharArray or any
non-exact-str input, empty text or pattern, pattern longer
than _MAX_PAT, text shorter than _MIN_TEXT, non-ASCII text
or pattern, prefix-sparse searches, and any shadowing of
the name strfind.

TARAZ_NO_SPEED1084=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1084_originals / mr._speed1084_patched so
fuzz/bench1084.py can interleave pre/post arms in one
process by swapping the one method on the class. The
durable fix belongs in mr.py (_cs41_strfind there); this
module then becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

# Below this text length the general path's per-hit loop
# costs at most ~1 ms even fully dense and the probe/shadow
# overhead is not worth paying on ordinary calls; the
# measured remainder is at 10,000 chars.
_MIN_TEXT = 4096
# The vectorised search runs one shifted compare pass per
# pattern char; past this length a non-periodic pattern can
# never be hit-dense enough to win, and a periodic one is
# left to the general path rather than guessed at.
_MAX_PAT = 64
# Prefix length for the density probe: bounded, so a sparse
# search pays only a slice plus one C count of this many
# chars before delegating.
_PROBE = 8192
# Minimum non-overlapping probe hits before the density
# estimate is trusted at all.
_MIN_PROBE_HITS = 8


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1084") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._call_named, "_speed1084", False):
        return {}
    prev_call = interp._call_named
    ORIGINALS.update({"_call_named": prev_call})

    def _shadowed(self):
        # _call_named's own resolution order, minus the
        # ClassObject method case (exact str arguments).
        if self._find_nested("strfind") is not None:
            return True
        if self._frames:
            if self._frames[-1].get("locals", {}).get(
                    "strfind") is not None:
                return True
            cur = self._current_class()
            if cur is not None and "strfind" in cur.methods \
                    and cur.methods["strfind"].static:
                return True
        if "strfind" in self.classes \
                or "strfind" in self.functions:
            return True
        if self._resolve_import("strfind") is not None:
            return True
        return self._find_plain_cached("strfind") is not None

    def _period(pat):
        # Smallest shift at which the pattern overlaps
        # itself consistently; len(pat) when it never does.
        for shift in range(1, len(pat)):
            if pat[shift:] == pat[:-shift]:
                return shift
        return len(pat)

    def _dense(text, pat):
        probe = text[:_PROBE]
        count = probe.count(pat)
        if count < _MIN_PROBE_HITS:
            return False
        # Estimated overlapping hits per char in the prefix.
        est = count * len(pat) / _period(pat) / len(probe)
        # ~4x the measured break-even density (see module
        # docstring); grows with pattern length because the
        # vectorised search pays one pass per pattern char.
        return est >= (len(pat) + 1.5) / 800.0

    def _search(text, pat):
        a = np.frombuffer(text.encode("ascii"),
                          dtype=np.uint8)
        p = np.frombuffer(pat.encode("ascii"),
                          dtype=np.uint8)
        if len(p) == 1:
            idx = np.flatnonzero(a == p[0])
        else:
            span = len(a) - len(p) + 1
            mask = a[:span] == p[0]
            for i in range(1, len(p)):
                mask &= a[i:i + span] == p[i]
            idx = np.flatnonzero(mask)
        return (idx.astype(float) + 1.0).reshape(1, -1)

    def call_named(self, name, args, requested=1):
        if name != "strfind" or len(args) != 2 \
                or requested != 1 \
                or self._nout_stack[-1] > 1:
            return prev_call(self, name, args, requested)
        text, pat = args
        if type(text) is not str or type(pat) is not str \
                or len(text) < _MIN_TEXT \
                or not 1 <= len(pat) <= _MAX_PAT \
                or len(pat) > len(text) \
                or not _dense(text, pat) \
                or _shadowed(self):
            return prev_call(self, name, args, requested)
        try:
            return _search(text, pat)
        except UnicodeEncodeError:
            return prev_call(self, name, args, requested)

    call_named._speed1084 = True
    PATCHED.update({"_call_named": call_named})
    interp._call_named = call_named
    _mr._speed1084_originals = ORIGINALS
    _mr._speed1084_patched = PATCHED
    return {}
