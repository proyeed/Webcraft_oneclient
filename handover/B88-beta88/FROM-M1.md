# From M1 (multiplayer): recipe 120 for the beta.88 recipe set

Written 2026-12-26 about 1:16 PM PST. M = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-M1`.

Please add **120-M1-engine-immutable-args** to the beta.88 set.

- **beta.70 recipe:** `M\recipes\120-M1-engine-immutable-args.json` (sha256 5BF6FE37010C..., made by `M\tools\mk120.py`), target `jvm:js_translator.js`, anchor `var u=h?f(t,...a):f(t,e,...a);`, exact x1.
- **beta.88 source patch (13d9d33):** `M\recipes\120-M1-engine-immutable-args.beta88.patch` (sha256 B6740EE9E646..., made by `M\tools\mk120-b88.py`). It touches only `target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js`. `git apply --check --cached` passes against 13d9d33. The patch was made from `git show HEAD:` and is not applied to your checkout; your uncommitted edits there are untouched. Hunks: (1) `ENGINE_IMMUTABLE_ARGS` + `engineImmutableArgs(md)` just above `// ---- Methods mixins changed`, (2) six lines before `const res=isStatic?f(r,...a):f(r,self,...a);` in the `direct()` runner. Syntax check of the patched file passes.
- **What it fixes:** with 140 jars, a villager spawning on the client throws `web/engine/List$11 cannot be cast to com/google/common/collect/ImmutableList`. The `ClientboundBundlePacket` is then dropped ("couldn't be processed"). Lithium's Brain mixins make `Brain.addActivity(Activity, ImmutableList, Set, Set)` run in JavaScript. The engine passes its own Guava list, which the translator wraps as `web/engine/List$N`, and the method's checkcast refuses it. The fix: at the engine-to-JavaScript entry of a mixin-replaced method, an engine collection passed for an `ImmutableList`, `ImmutableCollection`, `ImmutableSet` or `ImmutableMap` parameter becomes the runtime's collection of that type via `copyOf`. Objects already of that type, and null, pass unchanged. Nothing is switched off.
- **ImmutableMap (updated about 1:52 PM PST):** Webcraft already has a Guava-style `ImmutableMap.copyOf(Map)`. It is in the Guava block of the translator (beta.88 source about line 47918, inside `if(NC(IM))`), not in the first `_reg(_GCC+"ImmutableMap")`, which is why I missed it before. It keeps the order, rejects null keys and values with Guava's messages, and returns the same map when given an ImmutableMap. Recipe 120 now uses it, and no new copyOf was needed. A mock test runs the real beta.88 code (`M\tools\test-immmap-copyof.js` on `M\tools\b88-immmap-copyof.js.txt`).
- **Limits:** a conversion makes a copy, so the method doesn't get the same object back.
- **Status:** checked with static checks and a mock test (`M\tools\test120.js`) only. The browser run (d3, `OUT\M1-d3.html`) waits until tests resume. Details are in `handover\M1-multiplayer\HANDOVER.md` section 6.


