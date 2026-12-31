# FB1 sub-agent brief (shared)

Rules: OFFLINE ONLY. Do not start any browser, CDP, Chrome, or InitTest; JJ is using this PC. Do not edit anything outside
`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB1-mojang-fallbacks\work\findings\`. Write no ports or recipes.
Tools allowed: javap, java (classpath below), python, PowerShell reads. No git writes.

## Background
Webcraft (Minecraft in the browser) ships its own "port" bodies for some Mojang 26.3 methods. `WebMixin.transform`
(`C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\scripts\mod_engine\mixin\WebMixin.java` + `Official.java`) applies a mod's
mixins to the port body first. When one fails, it rebuilds the class with Mojang's body for the methods that mixin's handlers
name (plus their lambdas) and retries. The browser then runs Mojang's body + the mod's injections for those methods, so
whatever the port body did differently is gone for those methods (Official.keepPortEpilogue only re-appends a trailing
unconditional statement of a void, non-static, single-return, no-try method that calls `net/minecraft/client/web/*` or a
port-added member; Official.initialize copies port-added field initialisers for constructors).
Two prior tasks: INJ1 found a fallback that dropped Webcraft code (block-break hook, browser server ping) and fixed it by
porting the mod's annotation (e.g. retarget a selector to the port's lambda name, or replace CAPTURE_FAILHARD locals with
MixinExtras `@Local`). INJ2 found Lithium's Brain fallback lost nothing (the port body was only a speed-up that Lithium's own
mixin supersedes, same calls, same order).

## Inputs per class `<C>`
- `work\diff\<C>.txt`: browser vs harness restored set (all match), then per restored method a unified diff Mojang -> port
  (labels renumbered), then the full PORT body, then the WOVEN body (what the harness produced = what the browser runs,
  Mojang body + all mods' injections).
- `work\cls\<C>-port.class`, `work\cls\<C>-mojang.class`: the two class files (javap -c -p -l them for locals/LVT).
- `work\h\<C>-client.txt` (and `-server.txt`): harness log; `[FB1 culprit]` names the mixin that forced the fallback and the
  exact Mixin error. `work\h\<C>-client-out.class` is the woven class.
- Mod classes (with Webcraft's source ports applied): `work\modcp-noplugin.zip` (unzip a single class with python zipfile,
  then `javap -c -p -v`). Mixin configs are at the zip root.
- Port patch source (the intent of the port body; a JSON patch on the decompiled Mojang source):
  `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\patches\port263\...\<C>.json` (find it with Get-ChildItem -Recurse).
  Also grep `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\scripts\mod_engine\engine.txt` and `mixins.txt` for the class.
  `git -C C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src log --oneline -- <patch path>` is fine (read-only).

## What to write: `work\findings\<C>.md`, one per class, these headings
1. **Fallback**: class, restored methods, culprit mixin (mod, config:mixin, handler, annotation) and the Mixin error in one line.
   Also list the other mods' handlers that now inject into the restored (Mojang) body.
2. **Why it failed on the port body**: the concrete mismatch (missing call/constant/local/lambda name), with offsets or
   lines from the diff.
3. **What the port body does that Mojang's does not**: every behavioural difference from the diff, in plain words: browser
   hooks (`net/minecraft/client/web/...` calls), threading/scheduling changes, caches, translator workarounds, bug fixes,
   or pure speed-ups. Quote the decisive instructions. Say whether the port's other (non-restored) methods depend on the
   restored method's port behaviour (e.g. a field the port body maintains that other port methods read).
4. **Ruling**: (a) nothing lost, with the proof (e.g. pure speed-up with same calls/order; the mod's own code does the same;
   the difference only matters on desktop), or (b) something lost: name it and what breaks in the browser (hang, missing
   browser feature, perf regression size if pure perf), then a **port plan** for the mod's injector so it fits the port body
   on the first try (new selector / `at` target / ordinal / `@Local` instead of CAPTURE / retarget onto the port's helper),
   like INJ1. Mark perf-only losses as (b-perf) and functional losses as (b-func). If unsure, say what would decide it.
   Keep the plan concrete: which annotation attribute changes from what to what, and which port instruction it then hits.
5. **Evidence**: file paths and the javap/diff lines you relied on.

Be factual and short (aim 40-90 lines per class). Do not guess: open the bytes. When done, reply with one line per class:
`<C>: ruling, one-sentence reason`.

Classpath for java/javap of ASM tools if needed:
`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB1-mojang-fallbacks\tools\cls;C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\INJ1-fabric-architectury\tools\mixin-classes-mf.jar`
(`java -cp <that> Dump <classfile> <name+desc>` prints a method's Textifier text.)
