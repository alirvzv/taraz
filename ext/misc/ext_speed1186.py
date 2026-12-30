"""Step 1186 (speed lane): clear of plain names without
constructing a fresh Interpreter.

Profiling the struct-build bench form (clear st; for
i=1:2000; st(i).x=i; st(i).y=2*i; end;) after step 1179
split it into the fused dict/view build (~0.72 ms, the
representation floor step 1179 named) and `clear st`
itself (~0.30 ms of the ~1.77 ms whole, measured
same-session). Inside Interpreter._clear_names, the
plain-names path ends with

    fresh = Interpreter().env
    for name in _CONSTANTS:
        dict.setdefault(self.env, name, fresh[name])

-- a whole Interpreter construction (~0.18 ms: RNG
seeding, urandom, path/regex work) on every clear, only
to read back the nine constant arrays. It also builds
_root_values() unconditionally, although
_destroy_candidates returns [] at once when no candidate
is a CleanupObject or handle ClassObject.

This module wraps Interpreter._clear_names above the
whole ext_speed chain (load order is by basename,
ext_compat last; no other ext module wraps _clear_names
-- checked this step) and takes exactly the plain-names
form: a non-empty list/tuple of str names, no '-except',
and (when vars_only is false) not the special forms
['all'], ['import'], ['functions'], ['classes'] or a
leading 'global'. It first peeks at the would-be
candidates -- env values for the names present, plus
persistent-store values when vars_only is false -- and
delegates whole to the captured predecessor, environment
pristine, if any candidate is a CleanupObject or a
handle ClassObject (the only values _destroy_candidates
can act on, per Interpreter._candidate_ids), or if the
form is anything else. On the taken path it mutates
exactly as the core plain-names branch does (dict.pop on
env, classes.pop, persistent store pop, in the same
order), then restores missing constants from a cached
template -- built lazily on first use from one fresh
Interpreter().env, copied per restore so no two envs
ever share a constant array, as the core's fresh
construction guaranteed -- and skips the root scan whose
result the core would discard. Output state is
bit-identical: same env contents (shape, dtype, raw
bytes), same classes/persistents effects, same errors
(none on this path, as in core).

Maintenance constraint, same class as steps
1141/1148/1167/1172/1179: if core _clear_names grows a
new effect on the plain-names path, this layer must be
re-audited, because it replicates that branch.

TARAZ_NO_SPEED1186=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1186_originals / mr._speed1186_patched so
fuzz/bench1186.py can interleave pre/post arms in one
process; the pre arm is exactly the behaviour before
this step. When mr.py caches its constants template,
this module becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

_SPECIAL = (["all"], ["import"], ["functions"], ["classes"])
_TEMPLATE = [None]


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1186") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._clear_names, "_speed1186", False):
        return {}
    prev_clear = interp._clear_names
    ORIGINALS.update({"_clear_names": prev_clear})

    _CleanupObject = _mr.CleanupObject
    _ClassObject = _mr.ClassObject

    def _template():
        tmpl = _TEMPLATE[0]
        if tmpl is None:
            fresh = interp().env
            tmpl = {name: fresh[name]
                    for name in _mr._CONSTANTS}
            _TEMPLATE[0] = tmpl
        return tmpl

    def clear_names(self, names, vars_only=False):
        # -- form gate: plain names only, else delegate --
        if type(names) not in (list, tuple) or not names \
                or not all(type(n) is str for n in names) \
                or "-except" in names:
            return prev_clear(self, names,
                              vars_only=vars_only)
        names = list(names)
        if not vars_only and (names in _SPECIAL
                              or names[0] == "global"):
            return prev_clear(self, names,
                              vars_only=vars_only)
        env = self.env
        # -- peek at candidates; delegate pristine if any
        # could be destroyed (cleanup / handle object) --
        for name in names:
            if dict.__contains__(env, name):
                v = dict.__getitem__(env, name)
                if isinstance(v, _CleanupObject) or (
                        isinstance(v, _ClassObject)
                        and v.cls.handle):
                    return prev_clear(self, names,
                                      vars_only=vars_only)
            if not vars_only:
                store = self._persistents.get(("fn", name))
                if store:
                    for v in store.values():
                        if isinstance(v, _CleanupObject) or (
                                isinstance(v, _ClassObject)
                                and v.cls.handle):
                            return prev_clear(
                                self, names,
                                vars_only=vars_only)
        # -- core plain-names branch, verbatim effects --
        for name in names:
            if dict.__contains__(env, name):
                dict.pop(env, name)
            if not vars_only:
                self.classes.pop(name, None)
                self._persistents.pop(("fn", name), None)
        tmpl = _template()
        for name, value in tmpl.items():
            if not dict.__contains__(env, name):
                dict.__setitem__(env, name, np.array(value))
        # no candidate can be destroyed, so core's
        # _destroy_candidates would return [] here

    clear_names._speed1186 = True
    PATCHED.update({"_clear_names": clear_names})
    interp._clear_names = clear_names
    _mr._speed1186_originals = ORIGINALS
    _mr._speed1186_patched = PATCHED
    return {}
