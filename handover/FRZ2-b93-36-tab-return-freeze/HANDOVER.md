# FRZ2: b93-36s lobby frame loop stops ("Tesselating block in world" + null JS trap), item it_c9b323bb

Written 2026-12-28, about 5:10 PM PST (start 2:42 PM, budget extended to 5:10 PM). `F` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FRZ2-b93-36-tab-return-freeze`, `H` = `...\webcraft-goal\handover`. JJ's log: `C:\Users\JJ\.kiro\crew\uploads\e8f6e958ca634657921ebbdfc7fdd2a3_webcraft-console-webcraft-v31-preview-b93-36s-lithium-20261228-1436-now.log`. Nothing written to the Desktop; b93-36s untouched. Only my own test browsers were started and closed.

## 1. Cause

**More Culling 1.9.2 (`moreculling-fabric-26.3-1.9.2.jar`, only in JJ's pack) reads a field that Webcraft's 26.3 port fills lazily.**

- Webcraft's port of `BlockBehaviour$BlockStateBase.initCache()` (javap, `H\B8-b93\eng93\engine-classes\port\...`) has `web263LazyCache`: it leaves `occlusionShapesByFace` unset and marks pending bit 8. The array is built only when `getFaceOcclusionShape(Direction)` is first called (`web263InitOcclusionFaces()`). Mojang's `initCache()` builds it at once.
- More Culling's `BlockStateBase_cullShapeMixin.moreculling$initCustomCullingShape()` copies the `@Shadow` field `occlusionShapesByFace` into `moreculling$cullingShapesByFace`. On Webcraft it copies `null`, and `moreculling$getFaceCullingShape(dir)` then does `aaload` on null.
- Full chain, read live with `F\tools\probe-compile.js` in run r6 (`F\logs\r6.console.log`, line `[FRZ2-diag2]` at 1192.1 s):
  `ReportedException: Tesselating block in world` <- `NullPointerException: Array access on null` at `BlockStateBase.moreculling$getFaceCullingShape` <- `CullingUtils.shouldDrawFace` <- `CullingUtils.shouldDrawSideCulling` <- `Block.handler$faf000$moreculling$customShouldDrawSide` <- `Block.shouldRenderFace` <- FRAPI `AltModelBlockRendererImpl.shouldCullFace` <- `VanillaBlockModelPartEncoder.emitQuads` <- ... <- `AltModelBlockRendererImpl.tesselateBlock` <- `SectionCompiler.redirect$...$fabric-renderer-api-v1$tesselateBlockProxy` <- `wrapOperation$...$obe$wrapRenderModel` <- `SectionCompiler.web263Compile`. 2 of 23 lobby sections failed that way (`SectionPos{190,4,103}`, `{190,4,105}`).
- Why every frame fails: `LevelRenderer.compileSections` compiles near sections with `RenderSection.compileSync` (no catch). The section stays dirty, so each frame throws again. On a PC the array is set, nothing throws.
- Why no `Caused by:` in JJ's log: `ReportedException` keeps its cause in the crash report and only overrides `getCause()`; the engine printer reads the `cause` field. The probe walks `getCause()`.
- **The tab hide is not the trigger.** In r6 the tab stayed in front and the lobby failed on its first frames (104.7 s, 2 s after `Lobby reveal`). In JJ's log the lobby screen opened at 205.795 s and the tab was hidden at 205.802 s, so his first lobby frames ran only after the tab came back (262 s): the same failure, seen after the return. Test runs never saw it because the old test pack has no More Culling. WebGL2 is not involved (CPU section compile).

**The null JS trap** (`Cannot use 'in' operator to search for 'Symbol(javaException)' in null`, JJ line 5239, r6 at 104.7 s): `js_all:runtime.js`. S17 recipe 500a stopped building the JS wrapper of every engine exception at throw time; after that `getJsException(t)` can be `null`, `b()` tests only `void 0===`, returns null and JS throws `null`; when that comes back into wasm, `h()` does `C in null`. It made the trap count reach 5/5 next to the Java failures.

## 2. Fix (fold-in)

1. **Port** `F\ports\FRZ2\FRZ2-ports.json` (reapply.py ports format, 1 entry, sha256 `36B36C7E...A8B8`, generator `F\tools\mkport.py`, class tool `F\tools\PortMoreCulling.java` with ASM 9.10.1). Original = the class from JJ's jar (3,748 bytes, sha256 `D3E11FEC...17DF`); ported 3,864 bytes (`F2B5A559...A16B`). The only change: `moreculling$initCustomCullingShape()` starts with `asState().getFaceOcclusionShape(Direction.DOWN)` (result dropped), the public 26.3 call that runs Webcraft's pending `web263InitOcclusionFaces()`. The mod then reads the same array as on a PC. No mixin, call or feature is switched off. Pass the dir as the **first** `--ports` dir (reapply keeps the first entry per original).
2. **Recipe 800** `F\recipes\800-FRZ2-null-js-throw.json` (3 entries on `js_all:runtime.js`, sha256 `99A6797F...E3E7`, generator `F\tools\mk800.py`), each `exact x1` on both pages: 800a `b()` and 800b `getJSException` treat a null wrapper like undefined and build the Java-exception wrapper (upstream TeaVM behaviour); 800c `h()` uses `C in e` only for objects/functions and wraps a null/primitive JS throw as a JS exception value, with one `[FRZ2]` warning the first time. Nothing is caught and dropped. Add `F\recipes` as a recipe dir after `B36S\inputs\r790`.

Builder: `F\tools\split-frz2.py b34 lithium|plain` (copy of B36S `split-b36.py`: + `F\recipes` last, + `F\ports\FRZ2` first, output `F\build`, tag `B93-37FRZ2`). Logs `F\logs\build-*.log`: ports 656 (b93-36s 655), 365 recipes, only skip `S1-023` as before, 800a/b/c `exact x1`, `syntax check: ok 12 scripts`, port line present once in the translator.

| page | sha256 |
|---|---|
| `F\build\webcraft-v31-preview-b93-37-frz2-lithium.html` (134,814,444 B) | `A3989AD3F478A13DE35BDBC0961C2D27F0DA47CE56F47A2836D97933B6AC35E7` |
| `F\build\webcraft-v31-preview-b93-37-frz2.html` (134,814,444 B) | `7CB989A2F09282D8184D2802580263AC8C2128E395E1450751F291B7BCF6712D` |

## 3. Repro and proof (run r6, one browser, slot 1 via `F\tools\locked.py --slot1-only`)

Harness `F\tools\p4-run.py` (T36 copy + `MODS_DIR`, `FRZ2_QUERY`, T36's minimise/freeze `bg` step). Test-only profile `F\prof-s2`, headed, `?webgl=1` (WebGL2 as in JJ's tab), JJ's pack `H\..\testpack-jj\mods` + stand-ins jar = `seeded 149 jars`. Full Console through CDP: `F\logs\r6.console.log` (sha256 `FF2060D9...0607`), steps `F\logs\r6.stdout`, shots `F\shots\r6-*.png`. Lithium fix and plain fix were opened in the same browser with `goto`.

| part | page | result |
|---|---|---|
| repro | b93-36s-lithium | `Lobby reveal: Wave` 102.5 s; `frame attempt 43 failed ... Tesselating block in world` 104.7 s + null trap; 9,699 failed-frame lines, 9 traps, `FRAME LOOP STOPPED ... after 55 presented frames and 9637 attempts` at 966.3 s. Probe: 2 of 23 sections throw the NPE above |
| p1 | b93-37-frz2-lithium | lobby screen 1681.9 s; probe-compile 225/225 sections ok; 60 s CDP freeze (`bg`, minimise left it `visible`, so `Page.setWebLifecycleState frozen`); 3-minute stay RAF 56-60/s, LAG1 55-60 canvas updates/s; probe after stay 225/225 ok. 0 failed frames, 0 traps, 0 `FRAME LOOP STOPPED`, 0 `[FRZ2]` null warnings |
| p2 | b93-37-frz2 (plain) | lobby screen 2043.8 s; 225/225 ok; 60 s CDP freeze, then 60 s hide emulation (`[B93-9] tab hidden` 2102.0 s, `tab visible again` 2162.0 s; rAF held + `visibilityState` hidden, `F\tools\hide60.step`); probe 225/225 ok; 3-minute stay RAF 55.7-59.9/s; probe 225/225 ok. 0 failed frames, 0 traps, 0 loop stops |

Earlier runs, for the record: r1-r3 (old pack 140 jars, b93-36s / b93-33s) never got a lobby: `Scene bundled:* did not load ... Function.apply(Object) is null` (NET5's item). r4 (b93-29, old pack) had a lobby; 2 emulated hides gave 0 failures (no More Culling in that pack). r5 (headed, blank tab in front) stayed `visible`, so it tested nothing. A real hidden tab was never reached under Playwright here: blank tab and window minimise both left `visibilityState` = `visible`; the proofs used the CDP freeze and the JS hide emulation instead.

## 4. Not checked, risks

- The port matches the class bytes of JJ's `moreculling-fabric-26.3-1.9.2.jar` from testpack-jj (PACK1 says same id/version as JJ's). Another More Culling build would not match and would fail as before.
- Other mods reading lazily filled `BlockStateBase` fields directly (not through the getters) would hit the same Webcraft difference; only More Culling does in JJ's pack (scan of its classes; other packs not scanned). A general engine-side fix (materialise the lazy cache on direct field access) would need an engine build.
- The ported class was checked with javap only (no JVM verifier run against Minecraft classes); it loaded and ran in both proof pages.
- JS heap went to 2.8 GB after my probe-compile runs (225 compiles from the console probe); it is the probe, not the game.
- Profiles `F\prof-s1`, `F\prof-s2` (0.9 GB) are test-only and can be deleted.
