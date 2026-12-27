# B90: our Webcraft fixes on beta.90, preview b90-1 (item it_4a93d798)

Written 2026-12-26 about 8:20 PM PST. `N` = this folder, `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90`. Static work only: no browser, no Gradle, no test slot.

## Output

| what | path | check |
|---|---|---|
| **Preview b90-1** | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-1.html` (134,663,972 bytes, sha256 `67ae72ed...`) | 138 recipes, all exact/fuzzy x1 (or the count the recipe asks for); 572 ports; syntax check ok on 9 scripts; `node --check` rc 0 on every extracted script; version 26.3.3-beta.90; Webcraft's own unsupported-mod check refuses only iris, sodium, sodium-extra, sspb |
| **Lithium variant** | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-1-lithium.html` (134,665,332 bytes, sha256 `72AD43D2...`) | b90-1 + E10's 097 (`webcraft-E\recipes-b88\097-early-ctor-weave.b88.json`, exact x1 on beta.90); 139 recipes ok |
| Notes for JJ | `C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-1-WHAT-TO-TEST.txt` | opens with clearing `minecraft.webmods.engineTries`, what upstream's OneClient support changes, then the b88-3 checklist |
| Stock beta.90 | `N\build\stock-b90-ota.html` (sha256 `EDB06535...`) | from the signed OTA manifest (version 26.3.3-beta.90; Ed25519 signature verified with the release's `webcraft-ota-pubkey`, `tools\verify_manifest.mjs`); all 15 chunks sha256-checked (`tools\fetch90.py`); chunks changed vs beta.88: p-boot, p-engine, p-engine-wasm, p-jvm, p-ppmd, p-rest, p-wasm |
| Recipes / ports | `N\p1\recipes` (54 files), `N\p1\ports` (15 folders); `N\p1L` = the same + 097 | build: `python N\p1\build.py N\build\stock-b90-ota.html <out>` (log `N\p1\build.log`) |
| Full sort table | `N\recipe-sort-table.md` (141 rows, made by `tools\sort_table.py`) | |

Updater: D's 020 applies (`updater-no-inplace` fuzzy, beta.90 renamed the function `D` -> `C`; the old static checker looks for `function D(){return!1;` and prints False on beta.90, but the edit is in: `function C(){return!1;try{...`). `updater-no-check` and `ota-boot-override-off` exact.

Upstream read: `B88-beta88\src` branch `b90` = 7b25873; diffs `N\build\pr154.diff`, `pr151.diff`, `pr150.diff`, readable beta.90 translator `N\build\b90-translator.js`.

## Sort table (step 2)

Summary for the b88-3 set (136 recipe ids): **127 still needed and apply unchanged**, 3 done upstream and dropped, 1 merged with upstream, 2 re-anchored, 1 re-bound, 2 still needed with one id dropped. New in b90-1: A13 192 (beta.90 form), A14 193 and 194, and my 195 (two merges with #154). Ports: all kept except one D v29 entry (below). Every row: `N\recipe-sort-table.md`.

### Done by upstream (dropped)

| ours | upstream line that does the same |
|---|---|
| C2 `c2-ctor-wrapop-2` (static-call wrapper descriptor) | #154 37be6ff: `desc=old.descriptor.slice(0,-2)+(isStaticCall?"":"L"+call.owner+";")+call.descriptor.slice(1); u.wrapper={id,isStatic:!!isStaticCall,...}` |
| C2 `c2-ctor-wrapop-3` (operand method without receiver) | #154: `operandMethod(...,isStaticCall)`: `out=creation?[0x01,0x59]:isStaticCall?[]:[0x19,args]` |
| C2 `c2-ctor-wrapop-5` (call args without receiver) | #154: `w.fn(rt,w.isStatic?[self,...a,...params]:[self,...a,receiver,...params])` |
| recipe 161 id `ca-weblite-java-objc-bridge` (OneConfig's nested objc bridge) | #154: `ENGINE_NATIVE_OPTIONAL_BASE_RE` and Modrinth's `NATIVE_OPTIONAL_BASE_RE` gain `jcocoa`, so OneConfig is no longer flagged (checked on stock beta.90). The other 12 ids of 161 are still flagged on stock beta.90 (polyplus, eos, smartsearch x2, spark, macos-input-fixes x2, c2me natives-math, voicechat) and stay |
| D v29 port "OneConfig utils: annotation values read through the annotation element methods (no JDK AnnotationInvocationHandler)" | #154 adds `sun/reflect/annotation/AnnotationInvocationHandler` with `memberValues` (and annotation proxies expose it), `AccessibleObject.override`, and `MethodHandles.Lookup.IMPL_LOOKUP`, which is what OneConfig's own code reads. OneConfig's original class now runs |

### Clashes with upstream (re-anchored or merged so both run)

| ours | upstream | what was done |
|---|---|---|
| C2 `c2-ctor-wrapop-1` | #154 rewrote the same ctor @WrapOperation check: virtual + static calls, void only, handler called by invokevirtual | **merged** into upstream's check: also interface calls (185), a private handler (invokespecial 183) and non-void returns (upstream's `endsWith(")V")` became the call's own return type). C2's `wrapop-4` (return opcode by type) still applies unchanged |
| D `tr-mixin-cache-keys` | #150 48b8235 declares the keys with `let` and adds a runtime stamp from the Webcraft version | re-anchored (`var|let`). Still needed: upstream's stamp changes with the version, not with our recipes and ports |
| X4 `x4-text2speech-mixin-bytes` | #151 c76008b adds `madeClassBytes` (synthesised LWJGL class bytes) after `classBytes` | re-anchored after both |
| A6 094 | beta.90 renamed ACC_ABSTRACT (`Jo` -> `Yo`; `Jo` is now another function) | bind added |
| **E9 kept meshes (070/095/096) vs #154 `KeptMeshes.capture` no-op** | #154: "Keep capture() a no-op so meshes stay on the standard GuiRenderer path" (deletes PolyCompose's `capture` from methodDefs, `methods[capture]=function(){}`) | **195a** removes that no-op, so PolyCompose's own `capture()` runs and E9's 070/095/096 draw the kept meshes (the path that drew the card in E9-k1). Reason: JJ's rule allows no no-op bodies, and E9's route makes the mod's own code work |
| **stand-in jar vs #154 natives** | #154 registers JS natives for `java/awt/Component`, `Cursor`, `event/KeyEvent`, `Toolkit`, `org/lwjgl/stb/STBTruetype`, `STBTTFontinfo`. Natives win class lookup (`_resolveClassNoInit`: a native that is not `fallbackOnly` comes before defined classes) | **195b** marks those 6 natives `fallbackOnly`. With the stand-in jar loaded, its Java classes replace them through the translator's own fallback path (`defineClass`: `replacedFallbackNatives`); without the jar, upstream's natives serve. Reason: the stand-ins are fuller (KeyEvent constructors and `InputEvent` parent, Component state; STB kerning, glyph boxes and shapes, where upstream returns 0 or null: `stbtt_GetGlyphKernAdvance` 0, `stbtt_GetGlyphShape` null, `stbtt_Rasterize` empty) |

### E-096 vs #154 (A14's note: "may draw twice")

They do not do the same job, and they cannot both draw a kept mesh:
- #154 does not route draws. Its only GuiRenderer/PolyCompose change is the `KeptMeshes.capture` no-op: no mesh is ever kept, so PolyCompose builds every mesh again each frame and the normal path draws it once.
- E-096 routes the GuiRenderer port's `executeDrawRange(...,boolean)` through the mixin-changed `executeDrawRange`/`executeDraw`, so `Mixin_GuiRendererKeptMeshes.drawKept` draws the meshes that `capture()` kept.
- With the no-op, `drawKept` has nothing to draw. Without it (195a), the meshes are kept and drawn once by `drawKept` and skipped by the vertex build. Either way each mesh is drawn once.
- **Kept: E-096 with PolyCompose's real `capture()`** (195a). Upstream's no-op is removed, not E-096, because the no-op switches part of PolyCompose off.

### Still needed (unchanged)

Everything else in the b88-3 set: D v29 hooks, 020 updater off, C2 ctor/gameconfig, E 030 (live, dust fix) / 032 / 033 / 070 / 095 / 096, A2 040/050/060/080, B3 zip view, C3 047, S1-S6 speed recipes, A3 092, A6 094, A4 093, S5 160, 161 (12 ids), M1 120, A8 170, A12 191, and the 22 U1 fixes (W3 java.lang.foreign, B3/B4/B5 Async Logger and Cubes Without Borders, B3 Polytone shims, X2/X3 members, X2/X4 narrator, X4 PolyNametag). #154, #151 and #150 touch none of their anchors or the jobs they do. Ports (O1 Overflow Animations, A2/A7/A8, C6 Polydium, U1 B5/B4/X4/X3/X2/W3, D) replace mod class bytes for 26.3 API changes; upstream ports no mod classes, so they all stay (except the one D entry above). Note for the owners: #154's OverflowAnimations support is the static-call @WrapOperation change above, and its Freelook support is not a mod-class port either; O1's ports still do their own 26.3 work.

## Added in b90-1

| recipe | from | on beta.90 |
|---|---|---|
| 192 A13 per-page start-failure count | `handover\A13-b88-3-startup-failure\192-A13-engine-tries-per-page.beta90.json` (the beta.90 form; the beta.88 one is not used) | exact x1 |
| 193 A14 accessor re-add every 0.5 s | `handover\A14-b88-3-betterscreens\193-A14-accessor-readd-fast.beta88.json` | exact x1 on top of 030-live |
| 194 A14 E-095 keeps constructors | `handover\A14-b88-3-betterscreens\194-A14-e095-keep-constructors.beta88.json` | exact x1 on top of 095 |
| 195 B90 merges (195a, 195b) | `N\tools\mk195.py` (numbered 195 so it does not clash with A14's 193) | exact x1 each |

Each A14/A13 file had a UTF-8 BOM; my copies are the same text without it.

## Open

- **A15 reload-loop fix** (JJ: preview 3 "keeps reloading"): not in this copy. It goes in when `handover\A15-reload-loop\` names it; then b90-1 and -lithium are rebuilt and the notes' reload section updated.
- Not checked: no browser run of anything here. Highest-risk changes: 195b (stand-in classes now replace upstream's natives) and 195a (kept-mesh capture running again on beta.90); A14 193/194 and A13 192 were written for b88-3 and checked here only statically.
- Source branch: `b88-source` is still on beta.88; moving it to beta.90 is a later step (A11's pack fold waits for the source build too).
