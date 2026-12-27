# B93-9: b93-7-lithium went red, restarted at pass 1 and froze after an alt-tab (item it_796d0e0c)

Written 2026-12-27, about 12:30 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-9-alttab`. Static only: no browser run. Sources: beta.93 git `ace3e3b`, files copied to `...\handover\B93-7\WebMain93.java.txt`, `WebMods93.java.txt` and `src93-translator.js`.

## 1. Which suspect the code supports

**Suspect 2 (WebGL context loss on tab switch): supported. It explains "red, no Mojang logo" and "pass 1 again".**
- `WebMain.java` line 413: `installGlContextLossGuard(canvas, () -> glContextLost = true, () -> WebMods.reloadForGpuRecovery(null));`
- Lines 1018-1053 (the guard, a `@JSBody`):
  - On `webglcontextlost` it calls `preventDefault()`, sets `glContextLost` and logs `[26.3-web] WebGL2 context lost (background tab / GPU reset); awaiting restore`.
  - On `webglcontextrestored`, or 5 s/3 s after the tab is visible again without a restore, `triggerRecovery` logs `... reloading to rebuild GPU resources` and calls `restored()`, which is `reloadForGpuRecovery`.
- `WebMods.java` lines 5578-5584: `reloadForGpuRecovery` -> `reloadNow()` -> `Reload` reloads the page. That is the restart at pass 1.
- While the context is lost, `pumpFrame` (lines 745-750) stops drawing, and `backgroundWorkWanted` (1093) stops the loading work. Every GPU texture, the Mojang logo included, is gone with the context. That fits a plain red screen with no logo.
- Chrome may take a background tab's WebGL context when GPU memory is tight. A 140-mod load holds a lot of it.
- This guard is the same in beta.90: `git diff 7b25873 ace3e3b -- WebMain.java` touches only the WebGPU pacer and frame budget. So the reload itself is old behaviour.

**What is new in beta.93 and makes it worse: the blame.**
- Any exception escaping the modded start while the context is lost goes to `engineRecoverFromFailure`. A GL object created on a lost context is null, so a later Java NPE is likely.
- Those exceptions come from `js_boot_main.js`: "Preparing mods" (offset ~56.9k), the `main()` catch (~63.4k), and "modded startup failed; recovering" (~71.0k).
- In beta.93, recovery names a culprit jar and switches it off: one-launch session `set[jar]=false`, and also `persistDisabledModInStore` -> `disabled=<jar>` in state.txt. See B93-7 HANDOVER section 2.
- B93-7's recipe 240 keeps a jar blamed on the same build switched off. So one alt-tab could leave a healthy mod off on b93-7, and that alone could stop the lobby (or a mod that needs it).

**Suspect 1 (a start watchdog that counts hidden time): not supported.**
- No watchdog timer in beta.93 counts a hidden tab as a hang.
- #162's guard (`ENGINE_RELOAD_COUNT_KEY`, `ENGINE_RELOAD_MAX=2`, 180 s window, src93 88777-88830) only counts recovery reloads after a real exception.
- `engineTries` (max 3) counts starts that do not reach the title. A GPU reload adds one, and 3 in a row means a start without mods.
- Boot slot 4's start-up `requestAnimationFrame` shim falls back to plain rAF while `document.hidden`, so a hidden tab just pauses, as a minimized desktop game would.

**Suspect 3 (a half-written IndexedDB or options state after the reload): not supported.**
- options.txt is a localStorage key (`mc:/options.txt`, S8/S9): one synchronous write.
- state.txt (beta.93's writer and 240's rewrite) and the Mixin cache are each written in one IndexedDB transaction, which commits or aborts as a whole. The v16 per-class cache entries are made to be resumed.
- No path found where a reload in pass 2 leaves state that freezes the next start.

**The freeze after the restart: cause not found statically.** JJ's Console is from the run, not from the frozen page. Candidates:
- the context lost again on the new page (Chrome refuses new contexts after repeated GPU resets);
- a jar left off for that launch by a beta.93 blame.

b93-9 logs both (section 3), and the checklist asks for the last 40 lines when it freezes.

## 2. JJ's Console error (AnalyzerException at instruction 208)

**Not the cause of the reload or the freeze.**
- The same error, `org.objectweb.asm.tree.analysis.AnalyzerException: Error at instruction 208: Cannot invoke .../ClassInfo.isInterface()Z on null`, with the same stack, is in every good 140-jar run that reached the OneClient lobby:
  - `CHK-b90-5\logs\chk5.console.log` at 19.4 s and again at 399.4 s after F5 (verdict pass);
  - `CHK-b90-4\logs\chk1`, `LO1\logs\lo5*/lo6`, `P90-4\logs\r1..r9` and `R010\logs\r1..r10`.
- Sponge's `Locals.generateLocalVariableTable` catches the AnalyzerException, prints it and goes on. No "left out" or "failed" line follows it in those logs.
- So it did not make beta.93 blame a jar. A blame always comes with a `... failed to load - restarting without it` line and a `[mods]` held line.

**Target (from the logs and jars):** class `net/minecraft/client/gui/render/GuiRenderer`.
- In every log the next line is `[E-095] net/minecraft/client/gui/render/GuiRenderer.executeDrawRange$mixinextras$wrapped$101 ...` (chk5 at 21.9 s, lo6 at 21.2 s, r10 at 21.3 s, r3 at 20.0 s).
- The only MixinExtras `@Local` inside a wrapper into `GuiRenderer` in the pack (`B\tools\findlocal.py GuiRenderer`) is Fabric API's `fabric-rendering-v1` `GuiRendererMixin.fixNonQuadIndexing`:
  - `@WrapOperation` on `RenderPass.setIndexBuffer` in `executeDraw`;
  - `@Local GuiRendererDrawAccessor` (a Fabric accessor interface on `GuiRenderer$Draw`).
- Sodium's and Voice Chat's nested copies are not loaded (Sodium is refused; Voice Chat's is an older duplicate).
- Other mixins with code in `executeDraw` / `executeDrawRange` apply in the same pass: Chatting `GuiRendererMixin`, PolyCompose `Mixin_GuiRendererKeptMeshes` (`@Inject polycompose$drawKept(@Coerce Object, RenderPass, CallbackInfo)`, `@WrapMethod polycompose$splitForGlass`) and Polydium `MixinGlDrawSetupDedup`. Their handler calls are already in the method when Fabric's `@Local` makes Sponge analyze it.

**Type:** not pinned statically.
- Every type the unmodified 26.3 `executeDraw` uses has class bytes in the engine (`B8-b93\eng93\engine-classes`: all renderpearl buffers/commands/pipeline/textures types, `StagedVertexBuffer*`, `GuiRenderer$Draw`, `ScreenRectangle`, `TextureSetup`).
- So the unresolvable type comes from an earlier mixin's handler call or from the accessor interface. Instruction index 208 is an ASM node index (labels and frames count), not a byte offset.
- Showing it needs Sponge's own `ClassInfo.forName` in a run. Recipe 250 part 3 logs every class Mixin's host was asked for and could not supply, `[B93-9] Mixin asked for class bytes of <class> and none exist here`, so the line just before the AnalyzerException names it.
- The real port, an engine class or bytes that ClassInfo can read for that type, follows from that one line. I did not guess it.

## 3. Fix: `B\recipes\250-B93-9-no-blame-for-background-tab-gl-loss.json`

`jvm:js_translator.js`, 3 entries, sha256 `29799036830885EA904EDB4FF7501FE0CC313761DB100E48AE13A6EF3AF15B1D`, generator `B\tools\mk250.py`.

| id | anchor | what |
|---|---|---|
| `B93-9-watch-tab-and-gl-context` | B93-7's `(function(S){try{var g=globalThis,ls=g.localStorage,doc=g.document;if(!ls\|\|!doc)return;` (runs on the main thread when the engine reads the mod list, before compiling) | Capture-phase listeners on `visibilitychange`, `webglcontextlost` and `webglcontextrestored`. These events do not bubble, but window capture listeners see them. Keeps `globalThis.__b939` with times. Logs `[B93-9] tab hidden / visible again at T s`, `[B93-9] WebGL context lost at T s while the tab was in the background / visible` and `... restored`. |
| `B93-9-no-blame-after-gl-loss` | `engineRecoverFromFailure:function(e,t,a){` | If the failure comes while the context is lost, within 90 s of a loss, within 30 s of a restore, while the tab is hidden or within 10 s of it coming back, no jar is blamed. Nothing is written to state.txt or to the one-launch session, and 240 marks nothing. The return is `{action:"reload",persisted:true,filename:null,failedMods:{},persistPromise:Promise.resolve(false)}`, so `js_boot_main` still reloads, as Webcraft's own GPU recovery does, with every mod on. Logs `[B93-9] <stage> failed while <reason>; no mod is blamed or switched off, the page reloads with every mod: <error>`. Any other failure goes to beta.93's recovery unchanged. |
| `B93-9-log-missing-mixin-class-bytes` | the Mixin host's `classBytes` method (`q.addMethod(K,"classBytes",...)`) | Logs each class name the host has no bytes for, once each, at most 300, JDK names skipped. Return values are unchanged. Diagnostic for section 2. |

- Webcraft's watchdogs and recovery all stay in place.
- The GPU guard is not changed. It is compiled into the engine glue and is not one of the scripts recipes reach. Reloading after a real context loss is still how Webcraft rebuilds GPU resources, so a page reload after an alt-tab that loses the context still happens.
- `shortcut:` a real mod failure that happens while the tab is hidden is retried without blame. A repeat on a visible tab is blamed as before; `engineTries` (max 3) bounds the loop. Upgrade by asking the engine for the context state if Webcraft adds an API.

Offline tests:
- `B\tools\t250.js`, run on the pieces cut from the BUILT translators: `B\t250-x9.txt` and `B\t250-x9L.txt`, **ALL PASS**. Covered:
  - a normal failure goes to beta.93's recovery;
  - a hidden tab counts as a glitch;
  - a loss followed by a failure: reload, no jar named, nothing persisted, and `js_boot_main`'s own reload condition holds;
  - 95 s later, blame works normally again;
  - the log lines;
  - the class-bytes logger returns the same values.
- `B93-7\tools\t240.js` on b93-9-lithium (`B\t240-x9L.txt`): every behaviour check passes. Its "replacement present x1" check fails as expected, because 250 now inserts its watcher between 240's anchor and 240's code.

## 4. Builds (about 12:27 PM PST)

S10's countdown (recipe 215, hand-over accepted) is included in its hand-over's order, after B93-7.
- plain: `B90_TAG=B93-9 python B93-3\tools\build93_3.py B93-3\recipes C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-9.html S7-b93-startup\recipes S8-b93-one-reload\recipes L2-early-ctor-plain\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes`
- Lithium: `B90_TAG=B93-9L python B93-3\tools\build93_3.py B93-3\recipesL C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-9-lithium.html S7-b93-startup\recipes L1-lithium-blockinfo\recipes S8-b93-one-reload\recipes L3-b93-6\recipes S9-b93-join-reload\recipes B93-7\recipes S10-countdown\recipes B93-9-alttab\recipes`

| | b93-9 | b93-9-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-9.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-9-lithium.html` |
| bytes | 134,974,309 | 134,974,309 |
| sha256 | `123CA665550CDF5D297CD3E3F7F0F691F46208A5005C995B812C8443451153D8` | `FC69E933834B8BB2F97A2B52DFF440EDC118CC9F936A1740BE2BFE9D21B0CF6E` |
| build rc | 0 | 0 |
| recipes ok / FAIL / skip | 174 / 0 / 1 (`S1-023`, as before) | 174 / 0 / 1 |
| new | 250 x3 `exact x1`; S10-215 funcs x1, hook x2, note x1 | same |
| ports | 643 | 643 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| log | `B\p9\build.log` | `B\p9L\build.log` |

- The b93-7 and b93-8 files were not touched.
- Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-9-WHAT-TO-TEST.txt` (76,927 bytes, sha256 `8447F8ABF1D7E7D77F65C0A3AE9FCC3918295044D2D5946DF0E127343D670087`).
  - First check: alt-tab for 30 s in pass 1 and in pass 2, say what is seen on return, and copy the `B93-9` and `WebGL2` lines.
  - If it freezes, copy the last 40 lines. After the menu, copy B93-7's `state.txt off` and `lobby check` lines. Then one run without alt-tab.
  - Second check: the class-bytes lines before the AnalyzerException.
  - Then b93-8's and b93-7's checklists.

## 5. Untested

- No browser run. Not shown: that Chrome lost the context in JJ's run (his pasted Console has no `WebGL2 context lost` line in the part forwarded), the capture listeners firing for the engine's canvas, or the frozen page's cause.
- On b93-7, a jar may already have been switched off by the alt-tab failure. Because b93-9 is a new build, 240 gives such a jar one more start there, and the `[B93-7] state.txt turns off` line names it.
- The AnalyzerException's class is open until the `[B93-9] Mixin asked for class bytes ...` lines are seen. The real port for it is the next step after that.
