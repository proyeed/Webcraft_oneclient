# L3: A4/097 double field initializers, and the b93-6 build (item it_c24b03e6)

Written 2026-12-27, about 11:55 AM PST. `L3` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\L3-b93-6`. Static only: no browser run.

## 1. Step 1: does 097's woven constructor run A4's field initializers a second time? **Yes.** Fixed by recipe 230.

Code, read from the built plain translator `L2\dumpP\jvm_js_translator.js.js` (b93 plain + S7 + L2):
- **A4** (inside recipe 030, `[mods] A4: mixin field initializers on early-defined classes`): for every target `t` and each mixin `mx` whose `<init>()V` starts with `aload_0; invokespecial Object.<init>`, it compiles that constructor without the super call as `webcraft$mixinFieldInit`. It then registers it as
  `const key="__mxInit_"+mx,run=function(e,o){if(o&&!o[key]){o[key]=!0;try{fn(e,[o])}...}}; (d._mixinFieldInits||(d._mixinFieldInits=[])).push(run)`.
  The guard `o["__mxInit_"+mx]` is per object, but only A4's own run checks it.
- **Who runs A4's list** (recipe 032): the engine-view constructor wrapper `function W(a){B.call(this,a);var l=...W._c();for(...)l[k](z,this)}`. It runs `_mixinFieldInits` of the whole class chain each time an engine object's JS view is created. The JS-class allocator (`if(s._mixinFieldInits&&s._mixinFieldInits.length)...h.push(v)`) does the same for JS-allocated objects.
- **097** puts Mixin's woven constructor in `methodDefs` and calls `E.redirect(t,keys)`. From then on the engine's constructor slot runs the woven body for every new object of `t`, and for subclass objects through their super call. Mixin writes each mixin's field initializers into every target constructor that calls `super(...)`. That is Mixin's initialiser injection; I did not run it here. So the woven body sets the same fields again. Nothing in the woven body looks at A4's `__mxInit_` guard.
- So on a class that is both in A4's list and woven by 097, each new object runs those initializers twice: once by A4, when its view is made, and once in the woven constructor. On a normal PC Mixin runs them once.
- **Which classes:** any `t` that 097 weaves and that has a mixin with field initializers. In the plain run chk5, A4 registered 267 such entries on the client and 104 on the server. The log shows only the first 40 per side, so the overlap is only fully known at run time. From the visible part: `Window<-WindowExt` (097 weaves Window for Cubes Without Borders' `WindowMixin`) and `ServerChunkCache<-ServerChunkCacheMixin` x3 (097 weaves ServerChunkCache for ServerCore's `servercore$onInit`). PathfindingContext is not affected: Lithium's mixin has no fields.

**Fix: `L3\recipes\230-L3-early-field-inits-once.json`** (2 entries, `jvm:js_translator.js`). It follows Mixin: the woven constructor owns the initializers of its class's mixins.
| id | change |
|---|---|
| `L3-097-own-woven-field-inits` | after `const hooked=E.redirect(t,keys);`: if every constructor 097 handed over was taken (`hooked===keys.length`), record `globalThis.__wcE10Woven.set(t, new Set(V.mixinsTargeting(t)))` |
| `L3-A4-skip-inits-the-woven-ctor-runs` | at the start of A4's `run`: if `__wcE10Woven.get(t)` has `mx`, return without running. The woven constructor runs that initializer. Prints once per mixin: `[L3-230] <class>: field initializers of <mixin> run in Mixin's woven constructor (recipe 097), not a second time here` |

Nothing is dropped:
- A4 still runs for every class 097 does not weave, for mixins outside the woven set, and for classes where an engine hook was not taken (`hooked<keys.length`).
- 097 still weaves the full constructor.

Order: after 097 and L1's 220 in each copy (section 3 lines). The anchors exist only after 097 is in.

Offline check: `L3\tools\t230.js` on the real built text (L2's plain dump), output `L3\replay\t230.txt`, ALL PASS:
- both anchors found x1, and the patched translator parses;
- A4's real `run` function, cut from the patched text:
  - class not woven: initializer runs 1 time per object (a second call is a no-op);
  - class woven: 0 runs from A4;
  - another mixin on the woven class that is not in the set: 1 run;
  - one `[L3-230]` line;
- L1's `replay097.js` on the patched file: ALL PASS, and it shows `__wcE10Woven` = PathfindingContext -> {PathfindingContextMixin, PathfindingContextAccessor}.

shortcut: an object of a woven class that was constructed with Mojang's constructor before 097 took the hook, and whose view is made only afterwards, now gets no A4 initializer. 097 takes hooks right after Mixin arms, before Minecraft's own constructor runs, so no such object should exist. If an `[E-010]` line ever comes from the 10 s re-check (late hand-over), upgrade to marking objects in the woven constructor instead.

## 2. Build b93-6 (done about 11:50 AM PST)

Commands (from `handover`):
- plain: `B90_TAG=B93-6 python B93-3\tools\build93_3.py B93-3\recipes C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-6.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes`
- Lithium: `B90_TAG=B93-6L python B93-3\tools\build93_3.py B93-3\recipesL C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-6-lithium.html S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes L3-b93-6\recipes`

These are b93-5's inputs (S8 section 4), plus L2 in the plain copy and 230 in both.

| | b93-6 | b93-6-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-6.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-6-lithium.html` |
| bytes | 134,967,465 | 134,967,469 |
| sha256 | `E9FEE20BD6F5AF63CF9B33A8D1C63E838373DD9F8AA8403A191B52EEDD0331CC` | `C2F6C265E8B572DD58247D56DB9F2BE9668B39851FC0D3E55BB9D469380DDBE2` |
| build rc | 0 | 0 |
| recipes ok / FAIL / skip | 164 / 0 / 1 (`S1-023`, same as b93-5) | 164 / 0 / 1 (same) |
| 097 | `exact x1` (L2's beta.93 form) | `fuzzy x1` (B93-3's beta.88 form, as before) |
| L1 220 (3) | all `exact x1` | all `exact x1` |
| L3 230 (2) | both `exact x1` | both `exact x1` |
| S8-213 | `exact x1` | `exact x1` |
| ports | 643 | 643 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| log | `L3\p6\build.log` | `L3\p6L\build.log` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-6-WHAT-TO-TEST.txt` (30,802 bytes, sha256 `92BA54D0BB741F4E6C9D3AFB17E9C8D38E3299BB9BF09E2F736A3F2ECBD989A0`). Its first check covers the `[E-010]` lines (both copies, PathfindingContext plus any other class) and the `[L3-230]` lines. b93-5's checklist follows unchanged.

## 3. For whoever builds next

- Plain set order: `B93-3\recipes`, `S7`, `S8`, `L2\recipes`, `L3\recipes`.
- Lithium set order: `B93-3\recipesL`, `S7`, `L1\recipes`, `S8`, `L3\recipes`.
- Never both L1 and L2 in one copy: 097 would apply twice.

## 4. Untested

- No browser run of b93-6.
- No log yet shows `[E-010]` or `[L3-230]` lines, the engine running a constructor handed over late, or the start-up saving.
- That Mixin's woven constructor holds the mixins' field initializers is Mixin's standard behaviour, but it was not shown on these classes' real woven bytes offline (no Sponge Mixin run).
- The exact list of classes in both 097's and A4's sets is known only at run time (A4's log is cut at 40 entries).
- The shortcut in section 1 (objects built before the hand-over).
